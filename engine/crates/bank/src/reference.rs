//! The reference solve of a spot (ROADMAP S0.3): the real state at the decision, the ranges
//! every seat holds there, exact hands, a rich menu, and the value of each action at the
//! decision for every hand of the seat to act, every later decision by the solve.
//!
//! - **Two players** (both in the hand when the street started), turn or river: `subgame`
//!   (exact CFR, the river cards walked exactly on a turn), on the street tree of the
//!   search (`search::street`), from the start of the street with the street's actions
//!   before the decision frozen as they were played, each by every hand (the ranges given
//!   are the ones at the decision, so freezing the path changes nothing in them). The rest of
//!   the street, and the river of a turn spot, are solved.
//! - **Three players on the river** (or two after a third folded on the river): the multiway
//!   solver (`search::multi`, Linear MCCFR) from the decision itself with the ladder's richest
//!   river menu (R1), the iterations doubled until the exact NashConv (`multi::exact`) is
//!   under the target or the last stage is reached.
//!
//! At the decision itself the seat to act is also offered raises of 0.33, 0.5, 0.75, 1, 1.5
//! and 2 times the pot after calling, and all in, so a size the agent plays is close to one
//! the reference values. Values are in big blinds won from the decision on.
//!
//! Both solvers run in stages and stop only when the values at the decision have settled
//! too ([`value_drift`] between the last two stages under half of `loss_precision`), not
//! only the NashConv: the value of an action the whole range never plays (calling where
//! the equilibrium folds or shoves, a size it never bets) converges far more slowly than
//! the NashConv shows, and those are the values a mistake is measured with.

use std::collections::HashMap;
use std::time::Instant;

use abstract_game::{Menus, Offers};
use lbr::{card_mask, NUM_COMBOS};
use nlhe::{Action, State, Street};
use search::multi::ladder::lists;
use search::multi::{
    exact, root_actions, DepthRule, ExactHands, MultiPolicy, MultiSettings, MultiSolve, MultiSpot,
};
use search::solve::live_combos;
use search::street::{find_action, legalize, pot_seats, to_subgame, Extra, Kind, StreetTree};
use subgame::exploit::{root_values, Policy};

use crate::spot::{action_token, hand_name, round_to, HandValues, Reference, Replay, Spot};

/// The share of the pot after calling the seat to act may also raise by at the decision.
pub const DECISION_SIZES: [f64; 6] = [0.33, 0.5, 0.75, 1.0, 1.5, 2.0];

/// Two-player river menus: first bets, first raises, then.
pub const RIVER_2P: &str = "0.25,0.33,0.5,0.66,0.75,1,1.5,2,a/0.5,0.75,1,a/0.75,a/a";
/// Two-player turn menus: the turn, and the river after it.
pub const TURN_2P: &str = "0.33,0.66,1,1.5,a/0.75,a/a";
pub const RIVER_AFTER_TURN_2P: &str = "0.33,0.66,1,a/0.75,a/a";
/// The multiway river menu (the ladder's R1).
pub const RIVER_MULTI: &str = "0.33,0.66,1,a/0.75,a/a";

/// How references are solved.
#[derive(Clone, Debug)]
pub struct Settings {
    /// `subgame`'s target exploitability (half the NashConv), a share of the pot at the
    /// start of the street, on the river and the turn. The river's is far tighter than its
    /// NashConv alone needs: the value of an action a hand doesn't play (a mistake's value)
    /// converges much more slowly than the NashConv (`tests/keys.rs`; answer key r21 at
    /// 5e-4: a planted mistake's loss off by 0.85% of the pot with a NashConv of 0.09%;
    /// at 5e-5, by 0.08%), and two-player river solves take milliseconds.
    pub river_target: f64,
    pub turn_target: f64,
    pub max_iterations: u32,
    /// The two-player solve's stages: twice the target, the target, then the target halved
    /// at most this many times.
    pub max_halvings: u32,
    /// The multiway solver's stages (total iterations, at least two), and its NashConv
    /// target as a share of the pot at the decision.
    pub multi_stages: Vec<u64>,
    pub multi_target: f64,
    /// The precision asked of the values at the decision, a share of the pot: a solve stops
    /// at the first stage (past the NashConv target) where twice the value drift since the
    /// stage before is under it, or at its last stage.
    pub loss_precision: f64,
    /// Hands under this share of a range's largest weight are left out of the solve.
    pub prune: f64,
    pub threads: usize,
}

impl Default for Settings {
    fn default() -> Settings {
        Settings {
            river_target: 0.00005,
            turn_target: 0.001,
            max_iterations: 20_000,
            max_halvings: 4,
            multi_stages: vec![
                4_000_000,
                8_000_000,
                16_000_000,
                32_000_000,
                64_000_000,
                128_000_000,
            ],
            multi_target: 0.004,
            loss_precision: 0.001,
            prune: 1e-4,
            threads: 4,
        }
    }
}

/// The tolerance of a spot from its teacher error (ROADMAP S0.3): the larger of 0.5% of the
/// pot and twice the teacher error.
pub fn tolerance(teacher_error: f64) -> f64 {
    (2.0 * teacher_error).max(0.005)
}

pub fn menus(street_lists: &[(Street, &str)]) -> Menus {
    let mut m = Menus {
        streets: [vec![], vec![], vec![], vec![]],
        limp: false,
    };
    for &(s, spec) in street_lists {
        m.streets[s as usize] = lists(spec);
    }
    m
}

/// The raises added at the decision ([`DECISION_SIZES`] and all in), legal and once each.
pub fn decision_raises(at: &State) -> Vec<Action> {
    let legal = at.legal_actions();
    let Some(r) = legal.raise else {
        return Vec::new();
    };
    let seat = at.current_player().expect("someone acts");
    let to_call = at.max_bet() - at.bets()[seat];
    let after_call = (at.pot() + to_call) as f64;
    let mut out = Vec::new();
    for share in DECISION_SIZES {
        let to = (at.max_bet() as f64 + share * after_call).round() as u32;
        let a = Action::RaiseTo(to.clamp(r.min_to, r.max_to));
        if !out.contains(&a) {
            out.push(a);
        }
    }
    if !out.contains(&Action::RaiseTo(r.max_to)) {
        out.push(Action::RaiseTo(r.max_to));
    }
    out
}

/// The raises the reference values at `spot`'s decision: [`decision_raises`], and the raises
/// of the menu the spot was found with (`Spot::menu`, the blueprint's own sizes there), so
/// that a menu's size is valued as itself and never read as the nearest.
pub fn spot_raises(spot: &Spot, at: &State) -> Result<Vec<Action>, String> {
    let mut out = decision_raises(at);
    for token in spot.menu.iter().flatten() {
        let a = legalize(at, crate::spot::parse_action(token)?);
        if matches!(a, Action::RaiseTo(_)) && !out.contains(&a) {
            out.push(a);
        }
    }
    Ok(out)
}

/// Which solver a spot takes, or why it can't be solved.
pub fn solver_for(replay: &Replay) -> Result<&'static str, String> {
    let street = replay.at.street();
    let at_start = replay.start.active_mask().count_ones();
    let now = replay.at.active_mask().count_ones();
    match street {
        Street::River if at_start == 2 => Ok("subgame"),
        Street::River if now <= 3 => Ok("multi"),
        Street::Turn if at_start == 2 => Ok("subgame"),
        _ => Err(format!(
            "no reference for {now} players on the {street:?} ({at_start} at its start)"
        )),
    }
}

/// Solves `spot`'s reference.
pub fn solve(spot: &Spot, settings: &Settings) -> Result<Reference, String> {
    solve_with(spot, settings, &[])
}

/// [`solve`] with `extra` raises valued at the decision as well (each legalized, once): the
/// abstraction errors (`crate::errors`) add the blueprint's menu there, so each of its sizes
/// is valued as itself. With none it is [`solve`].
pub fn solve_with(spot: &Spot, settings: &Settings, extra: &[Action]) -> Result<Reference, String> {
    let replay = spot.replay()?;
    let weights = checked_weights(spot, &replay)?;
    let mut raises = spot_raises(spot, &replay.at)?;
    add_raises(&mut raises, &replay.at, extra);
    match solver_for(&replay)? {
        "subgame" => two_player(spot, &replay, &weights, settings, &raises),
        _ => multiway(spot, &replay, &weights, settings, &raises),
    }
}

/// The spot's ranges, checked against the hand: a range for every seat in it and none other.
pub fn checked_weights(spot: &Spot, replay: &Replay) -> Result<Vec<Option<Vec<f64>>>, String> {
    let weights = spot.weights()?;
    for seat in 0..replay.config.num_players() {
        let in_hand = !replay.at.is_folded(seat);
        if in_hand != weights[seat].is_some() {
            return Err(format!(
                "{}: seat {seat}'s range and the hand disagree",
                spot.id
            ));
        }
    }
    Ok(weights)
}

/// Adds the raises of `extra` (legalized at `at`) that `raises` doesn't have yet, in order.
pub fn add_raises(raises: &mut Vec<Action>, at: &State, extra: &[Action]) {
    for &a in extra {
        let a = legalize(at, a);
        if matches!(a, Action::RaiseTo(_)) && !raises.contains(&a) {
            raises.push(a);
        }
    }
}

/// The policy of a solution with one node's action forced for every combo.
struct Forced<'a> {
    base: &'a subgame::Strategy,
    node: usize,
    action: usize,
    actions: usize,
}

impl Policy for Forced<'_> {
    fn probs(&self, node: usize, out: &mut [f64]) {
        if node == self.node {
            out.fill(0.0);
            for row in out.chunks_exact_mut(self.actions) {
                row[self.action] = 1.0;
            }
        } else {
            self.base.probs(node, out);
        }
    }
}

/// The value drift between two solves' values at the same decision (hands matched by name),
/// a share of the pot (`pot` in the values' unit): the chance-weighted mean, over the hands,
/// of the largest change of one of the hand's action values. An EV loss (best value less the
/// value of the play) measured against one is within twice it of the loss against the other,
/// whatever the play.
pub fn value_drift(now: &[HandValues], before: &[HandValues], pot: f64) -> f64 {
    let before: HashMap<&str, &HandValues> = before.iter().map(|h| (h.hand.as_str(), h)).collect();
    now.iter()
        .map(|h| {
            let b = before
                .get(h.hand.as_str())
                .expect("the same decision deals the same hands");
            let largest =
                h.q.iter()
                    .zip(&b.q)
                    .map(|(x, y)| (x - y).abs())
                    .fold(0.0, f64::max);
            h.p * largest
        })
        .sum::<f64>()
        / pot
}

/// A two-player solve as the bank runs it.
pub struct Staged {
    pub strategy: subgame::Strategy,
    pub iterations: u32,
    /// The average strategy's exploitability (half its NashConv), a share of the pot at the
    /// spot's start.
    pub exploitability: f64,
    /// [`subgame_hands`] at the decision.
    pub hands: Vec<HandValues>,
    /// [`value_drift`] since the stage before.
    pub drift: f64,
}

/// Solves `game` in stages, each to an exploitability target (checked as `subgame::solve`
/// checks it, so the stage at `target` ends where `subgame::solve` would): twice `target`,
/// then `target`, then half the last, until twice the value drift at decision `node` since
/// the stage before is under `settings.loss_precision`, `settings.max_halvings` halvings
/// were made or `settings.max_iterations` were run. `node`, `player`, `spent`, `unit` and
/// `parallel` are [`subgame_hands`]'s; `pot` is the pot at the decision in `unit`s. An error
/// when not even the first stage's target is reached.
#[allow(clippy::too_many_arguments)]
pub fn staged_subgame(
    game: &subgame::Game,
    target: f64,
    settings: &Settings,
    node: usize,
    player: usize,
    spent: f64,
    unit: f64,
    pot: f64,
    parallel: bool,
) -> Result<Staged, String> {
    let mut solver = subgame::Solver::new(game);
    solver.parallel = parallel;
    // subgame::solve's checks: after 8 iterations, then at gaps of an eighth.
    let mut next_check = 8;
    let mut stage_target = 2.0 * target;
    let floor = target / 2f64.powi(settings.max_halvings as i32);
    let mut before: Option<Vec<HandValues>> = None;
    loop {
        let mut last = None;
        while solver.iterations < settings.max_iterations {
            solver.iterate();
            last = None;
            if solver.iterations >= next_check {
                next_check = solver.iterations + (solver.iterations / 8).max(4);
                let e = solver.exploitability();
                last = Some(e);
                if e <= stage_target {
                    break;
                }
            }
        }
        let exploitability = last.unwrap_or_else(|| solver.exploitability());
        let maxed = solver.iterations >= settings.max_iterations;
        let strategy = solver.average();
        let hands = subgame_hands(game, &strategy, node, player, spent, unit, parallel);
        match &before {
            None if maxed && exploitability > stage_target => {
                return Err(format!(
                    "exploitability {:.5} after {} iterations, over twice the target {target}",
                    exploitability, solver.iterations
                ))
            }
            None => {}
            Some(b) => {
                let drift = value_drift(&hands, b, pot);
                let settled = stage_target <= target && 2.0 * drift <= settings.loss_precision;
                if settled || stage_target <= floor || maxed {
                    return Ok(Staged {
                        strategy,
                        iterations: solver.iterations,
                        exploitability,
                        hands,
                        drift,
                    });
                }
            }
        }
        before = Some(hands);
        stage_target /= 2.0;
    }
}

/// Each hand's chance and action values at decision `node` of a subgame `game`, for the
/// `player` acting there, every other decision by `strategy` (a frozen one its own): what
/// the hand wins from the decision on, in units of `unit` chips (`spent`: what the player
/// put in on the spot before the decision, which subgame's values count as spent), and its
/// chance given the other player's range. Hands that meet no hand of the other's are left
/// out. The answer keys' checks use it on TexasSolver's spots as the bank does on its own.
pub fn subgame_hands(
    game: &subgame::Game,
    strategy: &subgame::Strategy,
    node: usize,
    player: usize,
    spent: f64,
    unit: f64,
    parallel: bool,
) -> Vec<HandValues> {
    let k = game.tree.nodes[node].actions().len();
    let combos = &game.combos[player];
    let mut mass = vec![0.0; combos.len()];
    game.meets(player, &game.weights[1 - player], &mut mass);
    let values: Vec<Vec<f64>> = (0..k)
        .map(|a| {
            let forced = Forced {
                base: strategy,
                node,
                action: a,
                actions: k,
            };
            root_values(game, &forced, player, parallel)
        })
        .collect();
    combos
        .iter()
        .enumerate()
        .filter(|&(i, _)| mass[i] > 0.0)
        .map(|(i, c)| {
            let [a, b] = c.indices();
            HandValues {
                hand: hand_name(lbr::combo_index(a, b)),
                p: game.weights[player][i] * mass[i] / game.total,
                q: (0..k)
                    .map(|j| (values[j][i] / mass[i] + spent) / unit)
                    .collect(),
                play: strategy.row(game, node, i).to_vec(),
            }
        })
        .collect()
}

/// A two-player spot's subgame as the bank builds it: the street from its start, the
/// street's actions before the decision frozen as played, the river after a turn.
pub struct TwoPlayerGame {
    pub tree: StreetTree,
    /// Each node of `tree` in `game`'s tree.
    pub ids: Vec<usize>,
    pub game: subgame::Game,
    /// The decision's node in `tree`.
    pub node: usize,
    /// The hero's subgame player (0 out of position).
    pub hero: usize,
    /// What the hero put in on the street before the decision, in chips.
    pub spent: f64,
    /// The big blind in chips, and the pot at the decision in big blinds.
    pub bb: f64,
    pub pot_bb: f64,
    /// The actions at the decision.
    pub actions: Vec<Action>,
    /// The state at the decision (made-up cards).
    pub at: State,
}

/// Builds a two-player subgame: `start` at the start of the street (a pot of two),
/// `prefix` the street's actions before the decision (frozen as played, each by every hand),
/// `board` the street's board, `weights` every seat's range at the decision (the ranges
/// given are the ones at the decision, so freezing the path changes nothing in them),
/// `offers` the menus at every decision of the street and of the river after a turn, and
/// `raises` the actions added at the decision. Hands under `prune` of a range's largest
/// weight are left out.
#[allow(clippy::too_many_arguments)]
pub fn two_player_game(
    id: &str,
    hero_seat: usize,
    start: &State,
    prefix: &[Action],
    board: &[nlhe::Card],
    weights: &[Option<Vec<f64>>],
    prune: f64,
    offers: &dyn Offers,
    raises: &[Action],
) -> Result<TwoPlayerGame, String> {
    let street = start.street();
    let bb = start.big_blind() as f64;
    let seats = pot_seats(start);
    let hero = if hero_seat == seats[0] { 0 } else { 1 };
    let mut extras: Vec<Extra> = prefix
        .iter()
        .enumerate()
        .map(|(i, &a)| Extra {
            path: prefix[..i].to_vec(),
            action: a,
        })
        .collect();
    extras.extend(raises.iter().map(|&a| Extra {
        path: prefix.to_vec(),
        action: a,
    }));
    let tree = StreetTree::build(start, offers, &extras);
    let node = tree
        .walk(prefix)
        .map_err(|k| format!("{id}: the street's action {k} is not in the tree"))?;
    let rivers: Vec<Option<StreetTree>> = if street == Street::Turn {
        tree.nodes
            .iter()
            .map(|n| matches!(n.kind, Kind::End).then(|| StreetTree::build(&n.state, offers, &[])))
            .collect()
    } else {
        Vec::new()
    };
    let converted = to_subgame(&tree, &rivers, board);
    let mask = card_mask(board);
    let live = [0, 1].map(|p| {
        live_combos(
            weights[seats[p]].as_ref().expect("in the hand"),
            mask,
            prune,
        )
    });
    if live.iter().any(|(c, _)| c.is_empty()) {
        return Err(format!("{id}: a range is empty on the board"));
    }
    let sub = subgame::Spot {
        id: id.to_string(),
        street: if street == Street::Turn {
            subgame::Street::Turn
        } else {
            subgame::Street::River
        },
        board: board.iter().map(|&c| search::cards::eval_card(c)).collect(),
        pot: start.pot() as f64,
        stacks: [
            start.stacks()[seats[0]] as f64,
            start.stacks()[seats[1]] as f64,
        ],
        max_raises: 0,
        sizes: std::array::from_fn(|_| subgame::spot::BetSizes {
            bets: Vec::new(),
            raises: Vec::new(),
            allin: false,
        }),
        river_sizes: None,
        ranges: [0, 1].map(|p| {
            live[p]
                .0
                .iter()
                .zip(&live[p].1)
                .map(|(&c, &w)| (search::cards::subgame_combo(c), w))
                .collect()
        }),
        expected: Vec::new(),
        sha256: String::new(),
    };
    let mut game = subgame::Game::with_tree(sub, converted.tree).map_err(|e| e.0)?;
    for i in 0..prefix.len() {
        let id = tree.walk(&prefix[..i]).expect("a prefix of a walked line");
        let Kind::Decision {
            player, actions, ..
        } = &tree.nodes[id].kind
        else {
            unreachable!("the line goes through decisions")
        };
        let j = find_action(&tree.nodes[id].state, actions, prefix[i]).expect("walked");
        let k = actions.len();
        let mut probs = vec![0.0; live[*player].0.len() * k];
        for row in probs.chunks_exact_mut(k) {
            row[j] = 1.0;
        }
        game.freeze(converted.ids[id], probs);
    }
    let Kind::Decision { actions, .. } = &tree.nodes[node].kind else {
        return Err(format!("{id}: the decision is not a decision of the tree"));
    };
    let actions = actions.clone();
    let at = tree.nodes[node].state.clone();
    let spent = (at.committed()[hero_seat] - start.committed()[hero_seat]) as f64;
    let pot_bb = at.pot() as f64 / bb;
    Ok(TwoPlayerGame {
        ids: converted.ids,
        tree,
        game,
        node,
        hero,
        spent,
        bb,
        pot_bb,
        actions,
        at,
    })
}

/// The two-player reference menus of a street, and their name.
pub fn two_player_menus(street: Street) -> (Menus, String) {
    match street {
        Street::River => (
            menus(&[(Street::River, RIVER_2P)]),
            format!("river {RIVER_2P}"),
        ),
        _ => (
            menus(&[
                (Street::Turn, TURN_2P),
                (Street::River, RIVER_AFTER_TURN_2P),
            ]),
            format!("turn {TURN_2P}; river {RIVER_AFTER_TURN_2P}"),
        ),
    }
}

/// Runs `f` on a pool of `threads` threads (with `true`: the turn's rivers in parallel), or
/// on this thread alone (`false`) when `threads` is 1.
pub fn on_threads<T: Send>(
    threads: usize,
    f: impl FnOnce(bool) -> Result<T, String> + Send,
) -> Result<T, String> {
    if threads > 1 {
        let pool = rayon::ThreadPoolBuilder::new()
            .num_threads(threads)
            .build()
            .map_err(|e| e.to_string())?;
        pool.install(|| f(true))
    } else {
        f(false)
    }
}

fn two_player(
    spot: &Spot,
    replay: &Replay,
    weights: &[Option<Vec<f64>>],
    settings: &Settings,
    raises: &[Action],
) -> Result<Reference, String> {
    let t0 = Instant::now();
    let (start, at, prefix, board) = (&replay.start, &replay.at, &replay.prefix, &replay.board);
    let street = at.street();
    let (menu, menu_name) = two_player_menus(street);
    let g = two_player_game(
        &spot.id,
        spot.hero,
        start,
        prefix,
        board,
        weights,
        settings.prune,
        &menu,
        raises,
    )?;
    let threads = if street == Street::Turn {
        settings.threads
    } else {
        1
    };
    // What the hero put in on the street before the decision: subgame's values count it as
    // spent, the bank's start at the decision.
    let target = if street == Street::Turn {
        settings.turn_target
    } else {
        settings.river_target
    };
    let staged = on_threads(threads, |parallel| {
        staged_subgame(
            &g.game,
            target,
            settings,
            g.ids[g.node],
            g.hero,
            g.spent,
            g.bb,
            g.pot_bb,
            parallel,
        )
    })
    .map_err(|e| format!("{}: {e}", spot.id))?;
    let nash_conv = 2.0 * staged.exploitability * start.pot() as f64 / g.bb;
    let teacher = nash_conv / g.pot_bb;
    let menu_name = format!(
        "{menu_name}; at the decision also {}",
        sizes_name(raises, at)
    );
    Ok(finish(
        Reference {
            solver: "subgame".into(),
            menu: menu_name,
            iterations: staged.iterations as u64,
            seconds: t0.elapsed().as_secs_f64(),
            pot_bb: g.pot_bb,
            nash_conv_bb: nash_conv,
            teacher_error: teacher,
            tolerance: tolerance(teacher),
            value_drift: staged.drift,
            actions: g.actions.iter().map(|&a| action_token(a)).collect(),
            hands: staged.hands,
            pruned: 0.0,
        },
        weights[spot.hero].as_ref().expect("in the hand"),
        board,
    ))
}

fn multiway(
    spot: &Spot,
    replay: &Replay,
    weights: &[Option<Vec<f64>>],
    settings: &Settings,
    raises: &[Action],
) -> Result<Reference, String> {
    let t0 = Instant::now();
    let (at, board) = (&replay.at, &replay.board);
    let bb = replay.config.big_blind() as f64;
    let menu = menus(&[(Street::River, RIVER_MULTI)]);
    let extras: Vec<Extra> = raises
        .iter()
        .map(|&a| Extra {
            path: Vec::new(),
            action: legalize(at, a),
        })
        .collect();
    let ranges: Vec<Option<&[f64]>> = weights.iter().map(|w| w.as_deref()).collect();
    let multi_spot = MultiSpot {
        start: at,
        board,
        ranges,
        extras: &extras,
        depth: DepthRule::END,
        rollout: None,
        frozen: &[],
    };
    let mut ms = MultiSettings {
        iterations: 0,
        batch: 1024,
        threads: settings.threads,
        seed: 1,
        linear_until: Some(u64::MAX),
        prune: settings.prune,
    };
    ms.iterations = 0;
    if settings.multi_stages.len() < 2 {
        return Err("the multiway solve needs two stages to measure its value drift".into());
    }
    let mut solve = MultiSolve::new(&multi_spot, &menu, ExactHands, &ms)
        .map_err(|e| format!("{}: {}", spot.id, e.0))?;
    let pot_bb = at.pot() as f64 / bb;
    let mut before: Option<Vec<HandValues>> = None;
    let mut result = None;
    // External sampling builds a player's average strategy while another player traverses,
    // so where the hero is the only one left to decide (the others all in) its average
    // stayed uniform until PR #133: there the current strategy (regret matching) is the
    // solve's answer, as the bank's references were made (after the fix both are).
    let alone = solve.game().players().len() == 1;
    for (i, &stage) in settings.multi_stages.iter().enumerate() {
        solve.run(stage.saturating_sub(solve.iterations()));
        let solve = &solve;
        let policy = move |node: u32, combo: usize, out: &mut [f64]| {
            if alone {
                solve.current(node, combo, out)
            } else {
                solve.average(node, combo, out)
            }
        };
        let report = exact(solve.game(), &policy);
        let ra = root_actions(solve.game(), &policy);
        let k = solve.tree().num_actions(0);
        let total: f64 = (0..NUM_COMBOS).map(|c| ra.weights[c] * ra.mass[c]).sum();
        let mut row = vec![0.0; k];
        let hands: Vec<HandValues> = (0..NUM_COMBOS)
            .filter(|&c| ra.weights[c] > 0.0 && ra.mass[c] > 0.0)
            .map(|c| {
                policy.probs(0, c, &mut row);
                HandValues {
                    hand: hand_name(c),
                    p: ra.weights[c] * ra.mass[c] / total,
                    q: (0..k).map(|a| ra.values[a][c] / ra.mass[c] / bb).collect(),
                    play: row.clone(),
                }
            })
            .collect();
        if let Some(b) = &before {
            let drift = value_drift(&hands, b, pot_bb);
            let settled = report.nash_conv_share() <= settings.multi_target
                && 2.0 * drift <= settings.loss_precision;
            if settled || i + 1 == settings.multi_stages.len() {
                result = Some((report, hands, drift));
                break;
            }
        }
        before = Some(hands);
    }
    let (report, hands, drift) = result.expect("the last stage ends the loop");
    let actions: Vec<Action> = solve.tree().actions(0).collect();
    let nash_conv = report.nash_conv() / bb;
    let teacher = nash_conv / pot_bb;
    Ok(finish(
        Reference {
            solver: "multi".into(),
            menu: format!(
                "river {RIVER_MULTI} (R1); at the decision also {}",
                sizes_name(raises, at)
            ),
            iterations: solve.iterations(),
            seconds: t0.elapsed().as_secs_f64(),
            pot_bb,
            nash_conv_bb: nash_conv,
            teacher_error: teacher,
            tolerance: tolerance(teacher),
            value_drift: drift,
            actions: actions.iter().map(|&a| action_token(a)).collect(),
            hands,
            pruned: 0.0,
        },
        weights[spot.hero].as_ref().expect("in the hand"),
        board,
    ))
}

/// The share of the hero's range the solve left out, and the figures rounded as stored.
fn finish(mut r: Reference, hero: &[f64], board: &[nlhe::Card]) -> Reference {
    let mask = card_mask(board);
    let total: f64 = (0..NUM_COMBOS)
        .filter(|&c| !search::cards::blocked(c, mask))
        .map(|c| hero[c])
        .sum();
    let kept: f64 = r
        .hands
        .iter()
        .map(|h| hero[crate::spot::parse_hand(&h.hand).expect("named here")])
        .sum();
    r.pruned = round_to(1.0 - kept / total, 9).max(0.0);
    r.seconds = round_to(r.seconds, 2);
    r.pot_bb = round_to(r.pot_bb, 4);
    r.nash_conv_bb = round_to(r.nash_conv_bb, 6);
    r.teacher_error = round_to(r.teacher_error, 6);
    r.tolerance = tolerance(r.teacher_error);
    r.value_drift = round_to(r.value_drift, 6);
    for h in &mut r.hands {
        h.p = round_to(h.p, 9);
        for q in &mut h.q {
            *q = round_to(*q, 4);
        }
        for x in &mut h.play {
            *x = round_to(*x, 4);
        }
    }
    r
}

/// The decision's added raises as shares of the pot after calling ("0.33,0.5,...,a").
fn sizes_name(raises: &[Action], at: &State) -> String {
    let seat = at.current_player().expect("someone acts");
    let to_call = at.max_bet() - at.bets()[seat];
    let after_call = (at.pot() + to_call) as f64;
    let max_to = at.legal_actions().raise.map(|r| r.max_to);
    raises
        .iter()
        .map(|a| match a {
            Action::RaiseTo(x) if Some(*x) == max_to => "a".to_string(),
            Action::RaiseTo(x) => {
                format!("{:.2}", (*x as f64 - at.max_bet() as f64) / after_call)
            }
            _ => unreachable!("raises only"),
        })
        .collect::<Vec<_>>()
        .join(",")
}
