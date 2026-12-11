//! Observer6 (L3, DESIGN 4.2) on a small trained three-seat table, over random hands with
//! raises of any size, every pair of observer and opponent:
//!
//! - every decision of the opponent is kept, off the tree (no reading reads it) or forced
//!   (every reading has one action), and nothing else (this menu has no decision point with
//!   one action, so none is forced here);
//! - for every kept decision and every hand the opponent could hold, the likelihood under σ*
//!   that the parts give (their weights times σ* at the hand's bucket, in strength order) is
//!   the blueprint's own: its readings' probabilities, renormalized over those with two
//!   actions or more, times the weights the action is read with, times its stored strategy
//!   at the hand's raw bucket;
//! - a decision read one way is F2's plain decision: the node's actions as kinds, σ* rows
//!   in strength order, the action's edge as the one taken;
//! - the combos are every hand not ruled out by what the observer saw (its cards, the board,
//!   hands a showdown turned up), the shown hand exactly at a forced showdown;
//! - the hands go into a six-max store without a skip.

use abstract_game::{preflop_class, Bucketer, Card, Menus, Size, Street, TableGame, TableMenus};
use blueprint::{StrategyFile, TableBlueprint};
use cfr::{Mccfr, MccfrConfig, Rng, Sampling, Solver};
use lbr::PublicState;
use nlhe::{Action, Config, Deal, State};
use oppmodel::{ActionKind, Environment, Format, HandObs, ModelConfig, Observer6, Scratch, Store};

/// The 169 starting hands, then the category of the best hand on the board.
#[derive(Clone, Copy, Debug, Default)]
struct Category;

impl Bucketer for Category {
    fn num_buckets(&self, street: Street) -> u64 {
        if street == Street::Preflop {
            169
        } else {
            9
        }
    }

    fn bucket(&self, hole: [Card; 2], board: &[Card]) -> u64 {
        if board.is_empty() {
            return preflop_class(hole) as u64;
        }
        let cards: Vec<eval::Card> = hole
            .iter()
            .chain(board)
            .map(|&c| eval::Card::from_index(c).unwrap())
            .collect();
        eval::eval(&cards).category() as u64
    }
}

fn table(players: usize, stack_bb: u32) -> TableGame<Category> {
    use Size::*;
    let menus = TableMenus::from_menus(&Menus {
        streets: [
            vec![vec![Times(3.0), AllIn], vec![AllIn]],
            vec![vec![Pot(0.75), AllIn], vec![AllIn]],
            vec![vec![Pot(1.0), AllIn], vec![AllIn]],
            vec![vec![AllIn]],
        ],
        limp: true,
    });
    TableGame::new(players, stack_bb, &menus, Category, 1 << 22).unwrap()
}

fn blueprint(players: usize, stack_bb: u32, iterations: u64) -> TableBlueprint<Category> {
    let mut solver = Mccfr::new(table(players, stack_bb), MccfrConfig::new(Sampling::External, 5));
    solver.run(iterations);
    let file = StrategyFile::from_table_solver(&solver, None, None, 0.0).file;
    TableBlueprint::new(table(players, stack_bb), file).unwrap()
}

fn deal(rng: &mut Rng, count: usize) -> Vec<Card> {
    let mut deck: Vec<Card> = (0..52).collect();
    for i in 0..count {
        let j = i + rng.below(52 - i);
        deck.swap(i, j);
    }
    deck.truncate(count);
    deck
}

fn random_action(state: &State, rng: &mut Rng) -> Action {
    let legal = state.legal_actions();
    loop {
        match rng.below(4) {
            0 if legal.fold => return Action::Fold,
            1 if legal.check => return Action::Check,
            1 if legal.call.is_some() => return Action::Call,
            2 | 3 => {
                if let Some(r) = legal.raise {
                    let to = match rng.below(3) {
                        0 => r.min_to,
                        1 => r.max_to,
                        _ => r.min_to + rng.below((r.max_to - r.min_to + 1) as usize) as u32,
                    };
                    return Action::RaiseTo(to);
                }
            }
            _ => {}
        }
    }
}

/// The finished hand: random actions, or the blueprint's own play where `own` is set.
fn hand(bp: &TableBlueprint<Category>, n: usize, rng: &mut Rng, index: usize, own: bool) -> State {
    let cards = deal(rng, 2 * n + 5);
    let hole: Vec<[Card; 2]> = (0..n).map(|k| [cards[2 * k], cards[2 * k + 1]]).collect();
    let board: [Card; 5] = cards[2 * n..].try_into().unwrap();
    let stack = [4_000, 6_000][index % 2];
    let config = Config::new(&vec![stack; n], 50, 100, 0, index % n).unwrap();
    let mut state = State::new(&config, Deal::new(&hole, board).unwrap()).unwrap();
    while let Some(seat) = state.current_player() {
        let action = if own {
            use lbr::Strategy;
            let mut probs = lbr::ActionProbs::new();
            bp.action_probs(&PublicState::new(&state), state.hole_cards(seat), &mut probs);
            let p: Vec<f64> = probs.as_slice().iter().map(|x| x.1).collect();
            probs.as_slice()[rng.sample(&p)].0
        } else {
            random_action(&state, rng)
        };
        state.apply(action).unwrap();
    }
    state
}

#[test]
fn observer6_reads_every_decision_as_the_blueprint_does() {
    let n = 3;
    let bp = blueprint(n, 40, if cfg!(debug_assertions) { 300 } else { 3_000 });
    let env = Environment::simulator();
    let mut observer = Observer6::new(&bp, &env);
    let bucketer = bp.game().bucketer();
    let mut store = Store::new(Format::SixMax, ModelConfig::default());
    let player = store.add_player();
    let mut sc = Scratch::new();
    let mut rng = Rng::new(71);
    let mut obs = HandObs::default();
    let (mut kept, mut read_ways, mut off_tree, mut forced, mut plain_checked, mut shown) = (0, 0, 0, 0, 0, 0);
    for index in 0..240 {
        let state = hand(&bp, n, &mut rng, index, index % 3 == 0);
        for me in 0..n {
            for opp in (0..n).filter(|&s| s != me) {
                let info = observer.observe(&state, me, opp, &mut obs);
                let acted = state.history().iter().filter(|m| m.seat as usize == opp).count();
                assert_eq!(info.decisions, acted);
                assert_eq!(info.decisions, obs.decisions.len() + info.off_tree + info.forced, "{info:?}");
                kept += obs.decisions.len();
                read_ways += info.read_ways;
                off_tree += info.off_tree;
                forced += info.forced;
                // The combos: every hand not ruled out by the cards seen.
                let showdown = state.is_terminal() && state.active_mask().count_ones() >= 2;
                let mut known: Vec<Card> = state.hole_cards(me).to_vec();
                known.extend_from_slice(state.board());
                if showdown {
                    for s in (0..n).filter(|&s| s != me && s != opp && !state.is_folded(s)) {
                        known.extend(state.hole_cards(s));
                    }
                }
                if !obs.decisions.is_empty() || (showdown && !state.is_folded(opp)) {
                    let left = 52 - known.len();
                    assert_eq!(obs.combos.len(), left * (left - 1) / 2);
                    assert!(obs.combos.iter().all(|c| !known.contains(&c.cards[0]) && !known.contains(&c.cards[1])));
                }
                match obs.shown {
                    Some(c) => {
                        assert!(showdown && !state.is_folded(opp));
                        let mut h = state.hole_cards(opp);
                        h.sort();
                        assert_eq!(obs.combos[c as usize].cards, h);
                        shown += 1;
                    }
                    None => assert!(!(showdown && !state.is_folded(opp)) || obs.combos.is_empty()),
                }
                // Each kept decision against the blueprint, replaying the hand.
                let config = Config::new(
                    state.starting_stacks(),
                    state.small_blind(),
                    state.big_blind(),
                    state.ante(),
                    state.button(),
                )
                .unwrap();
                let mut replay = State::new(&config, *state.deal()).unwrap();
                let mut t = 0;
                for m in state.history() {
                    if m.seat as usize == opp {
                        let public = PublicState::new(&replay);
                        let readings: Vec<_> = bp
                            .mapped_readings_of(&public, m.action)
                            .into_iter()
                            .filter(|r| bp.game().tree().actions(r.node).count() >= 2)
                            .collect();
                        if !readings.is_empty() {
                            let d = obs.decisions[t];
                            t += 1;
                            let street = replay.street();
                            let board = &state.board()[..street.board_len()];
                            let total: f64 = readings.iter().map(|r| r.prob).sum();
                            for c in obs.combos.iter().step_by(37) {
                                let raw = bucketer.bucket(c.cards, board);
                                let want: f64 = readings
                                    .iter()
                                    .map(|r| {
                                        let sigma = bp.strategy(r.node, raw);
                                        r.prob / total * r.taken.iter().map(|&(i, w)| w * sigma[i]).sum::<f64>()
                                    })
                                    .sum();
                                let b = c.bucket[street.index()] as usize;
                                let got: f64 = if d.parts == 0 {
                                    let na = d.actions as usize;
                                    obs.sigma_of(&d)[b * na + d.taken as usize] as f64
                                } else {
                                    obs.parts_of(&d)
                                        .iter()
                                        .map(|p| {
                                            let na = p.actions as usize;
                                            let at = p.sigma_at as usize + b * na + p.taken as usize;
                                            p.weight * obs.sigma[at] as f64
                                        })
                                        .sum()
                                };
                                assert!((got - want).abs() < 1e-6, "{got} {want} {d:?}");
                            }
                            // Read one way: F2's plain decision.
                            if let [r] = readings.as_slice() {
                                if let [(i, _)] = r.taken.as_slice() {
                                    assert_eq!(d.parts, 0);
                                    let actions: Vec<Action> = bp.game().tree().actions(r.node).collect();
                                    assert_eq!(d.actions as usize, actions.len());
                                    assert_eq!(d.taken as usize, *i);
                                    let kinds = obs.actions_of(&d);
                                    for (k, a) in kinds.iter().zip(&actions) {
                                        let same = match (k, a) {
                                            (ActionKind::Fold, Action::Fold) => true,
                                            (ActionKind::Passive, Action::Check | Action::Call) => true,
                                            (ActionKind::Raise { .. }, Action::RaiseTo(_)) => true,
                                            _ => false,
                                        };
                                        assert!(same, "{kinds:?} {actions:?}");
                                    }
                                    plain_checked += 1;
                                }
                            }
                        }
                    }
                    replay.apply(m.action).unwrap();
                }
                assert_eq!(t, obs.decisions.len());
                if !obs.decisions.is_empty() {
                    let up = store.update(player, &obs, &mut sc);
                    assert!(!up.skipped && up.log_lik_after.is_finite(), "{up:?}");
                }
            }
        }
    }
    assert!(
        kept > 1_200 && read_ways > 60 && off_tree > 200 && plain_checked > 1_000 && shown > 300,
        "kept {kept}, read ways {read_ways}, off tree {off_tree}, forced {forced}, plain {plain_checked}, shown {shown}"
    );
}
