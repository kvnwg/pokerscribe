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

/// `floored_row` of `tilt.rs`, written out.
fn floored(row: &[f64], floor: f64) -> Vec<f64> {
    let sum: f64 = row.iter().map(|p| p.max(0.0)).sum();
    let n = row.len() as f64;
    row.iter()
        .map(|&p| (1.0 - floor) * if sum > 0.0 { p.max(0.0) / sum } else { 1.0 / n } + floor / n)
        .collect()
}

/// L3's model ranges and restricted rows (DESIGN 5.2, 5.3) on the same table, at decisions
/// of random hands:
///
/// - at θ = 0 the model's probability of the action taken ([`Observer6::tilted_probs`]) is
///   the floored blueprint's, averaged over the readings an observation keeps, as the
///   blueprint reads them (its readings, its stored strategy at each hand's raw bucket);
/// - at θ = 0 the rows at a node of a solve's tree ([`Observer6::node_rows`]) are the
///   floored blueprint's over every reading of the state, each action read as the mapping
///   reads it and an action added off the menu given nothing before the floor;
/// - at any θ each bucket's row sums to 1 and every probability is in [0, 1];
/// - the evidence at a class ([`oppmodel::PlayerModel::evidence`]) is the prior's on an
///   empty model (the population's mean, the levels' τ² summed, no sample), and after
///   hands has a sample and a smaller spread at classes that were observed.
#[test]
fn model_rows_are_the_floored_blueprint_at_theta_zero() {
    use oppmodel::{situation_of, ClassRead, FEATURES};
    let n = 3;
    let bp = blueprint(n, 40, if cfg!(debug_assertions) { 300 } else { 3_000 });
    let env = Environment::simulator();
    let mut observer = Observer6::new(&bp, &env);
    let bucketer = bp.game().bucketer();
    let mut store = Store::new(Format::SixMax, ModelConfig::default());
    let player = store.add_player();
    let empty = store.snapshot(player);
    let floor = empty.floor as f64;
    let zero = ClassRead { theta: [0.0; FEATURES], w: 1.0 };
    let mut rng = Rng::new(907);
    let (mut probs_checked, mut rows_checked, mut extras, mut classes) = (0, 0, 0, Vec::new());
    let mut obs = HandObs::default();
    let mut sc = Scratch::new();
    for index in 0..60 {
        let state = hand(&bp, n, &mut rng, index, index % 2 == 0);
        let config = Config::new(
            state.starting_stacks(),
            state.small_blind(),
            state.big_blind(),
            state.ante(),
            state.button(),
        )
        .unwrap();
        let mut replay = State::new(&config, *state.deal()).unwrap();
        for m in state.history() {
            let public = PublicState::new(&replay);
            let street = replay.street();
            let board = &state.board()[..street.board_len()];
            let nb = observer.num_buckets(street);
            let strength: Vec<f32> = (0..nb).map(|b| (b as f32 + 0.5) / nb as f32).collect();
            let theta: [f32; FEATURES] = std::array::from_fn(|_| (rng.below(2001) as f32 - 1000.0) / 500.0);
            let tilted = ClassRead { theta, w: 0.7 };
            // The probability of the action taken.
            let readings: Vec<_> = bp
                .mapped_readings_of(&public, m.action)
                .into_iter()
                .filter(|r| bp.game().tree().actions(r.node).count() >= 2)
                .collect();
            let got = observer.tilted_probs(&empty, &zero, &public, m.action, &strength);
            assert_eq!(got.is_some(), !readings.is_empty(), "{:?}", m.action);
            if let Some(got) = got {
                let total: f64 = readings.iter().map(|r| r.prob).sum();
                for i in (0..1326).step_by(41) {
                    let hole = lbr::range::combo_cards(i);
                    if replay.board().iter().any(|c| hole.contains(c)) {
                        continue;
                    }
                    let raw = bucketer.bucket(hole, board);
                    let b = observer.bucket(hole, board) as usize;
                    let want: f64 = readings
                        .iter()
                        .map(|r| {
                            let row = floored(&bp.strategy(r.node, raw), floor);
                            r.prob / total * r.taken.iter().map(|&(i, w)| w * row[i]).sum::<f64>()
                        })
                        .sum();
                    assert!((got[b] - want).abs() < 1e-5, "{} {want}", got[b]);
                    probs_checked += 1;
                }
                let any = observer.tilted_probs(&empty, &tilted, &public, m.action, &strength).unwrap();
                assert!(any.iter().all(|&p| (0.0..=1.0 + 1e-9).contains(&p)), "{any:?}");
            }
            // The rows at a node: the legal actions, a raise between the ends added off the menu.
            let legal = replay.legal_actions();
            let mut actions = Vec::new();
            let mut extra = Vec::new();
            if legal.fold {
                actions.push(Action::Fold);
                extra.push(false);
            }
            actions.push(if legal.check { Action::Check } else { Action::Call });
            extra.push(false);
            if let Some(r) = legal.raise {
                actions.push(Action::RaiseTo(r.min_to));
                extra.push(false);
                if r.max_to > r.min_to + 1 {
                    actions.push(Action::RaiseTo((r.min_to + r.max_to) / 2));
                    extra.push(true);
                    extras += 1;
                }
                if r.max_to > r.min_to {
                    actions.push(Action::RaiseTo(r.max_to));
                    extra.push(false);
                }
            }
            let na = actions.len();
            let points = bp.decision_points_mapped(&public);
            let rows = observer.node_rows(&empty, &zero, &public, &actions, &extra, &strength);
            assert_eq!(rows.is_some(), !points.is_empty());
            if let Some(rows) = rows {
                assert_eq!(rows.len(), nb * na);
                let total: f64 = points.iter().map(|p| p.1).sum();
                let taken: Vec<_> = actions
                    .iter()
                    .zip(&extra)
                    .map(|(&a, &x)| if x { Vec::new() } else { bp.mapped_readings_of(&public, a) })
                    .collect();
                for i in (0..1326).step_by(53) {
                    let hole = lbr::range::combo_cards(i);
                    if replay.board().iter().any(|c| hole.contains(c)) {
                        continue;
                    }
                    let raw = bucketer.bucket(hole, board);
                    let b = observer.bucket(hole, board) as usize;
                    let mut want = vec![0.0; na];
                    for &(node, prob) in &points {
                        let sigma = bp.strategy(node, raw);
                        let row: Vec<f64> = taken
                            .iter()
                            .map(|readings| {
                                readings
                                    .iter()
                                    .find(|r| r.node == node)
                                    .map_or(0.0, |r| r.taken.iter().map(|&(i, w)| w * sigma[i]).sum())
                            })
                            .collect();
                        for (w, f) in want.iter_mut().zip(floored(&row, floor)) {
                            *w += prob / total * f;
                        }
                    }
                    for a in 0..na {
                        assert!((rows[b * na + a] as f64 - want[a]).abs() < 1e-5, "{actions:?} {a} {rows:?} {want:?}");
                    }
                    rows_checked += 1;
                }
                let any = observer.node_rows(&empty, &tilted, &public, &actions, &extra, &strength).unwrap();
                for row in any.chunks_exact(na) {
                    let sum: f32 = row.iter().sum();
                    assert!((sum - 1.0).abs() < 1e-4 && row.iter().all(|&p| (0.0..=1.0).contains(&p)), "{row:?}");
                }
            }
            classes.push(situation_of(&replay, Format::SixMax).path(Format::SixMax));
            replay.apply(m.action).unwrap();
        }
        for opp in 1..n {
            observer.observe(&state, 0, opp, &mut obs);
            if !obs.decisions.is_empty() {
                store.update(player, &obs, &mut sc);
            }
        }
    }
    // The evidence: the prior's on the empty model, a sample after the hands.
    let after = store.snapshot(player);
    let mut sampled = 0;
    for path in &classes {
        let e = empty.evidence(path);
        let levels = 5 + path.l5.is_some() as usize;
        let prior: f64 = empty.tau2[..levels].iter().map(|&t| t as f64).sum();
        assert_eq!(e.n_eff, 0.0);
        for f in 0..FEATURES {
            assert_eq!(e.mean[f], empty.population[f] as f64);
            assert!((e.sd[f] - prior.sqrt()).abs() < 1e-9, "{e:?}");
        }
        let a = after.evidence(path);
        if a.n_eff > 0.0 {
            sampled += 1;
            assert!((0..FEATURES).all(|f| a.sd[f] < e.sd[f]), "{a:?} {e:?}");
        }
    }
    assert!(
        probs_checked > 2_000 && rows_checked > 2_000 && extras > 100 && sampled > 200,
        "probs {probs_checked}, rows {rows_checked}, extras {extras}, sampled {sampled}"
    );
}
