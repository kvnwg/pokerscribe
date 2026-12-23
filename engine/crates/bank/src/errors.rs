//! The three abstraction errors of ROADMAP S0.3 at a spot, each as the EV loss at the
//! decision of a "student" solve that differs from the reference in that one abstraction
//! only, everything else held fixed (`docs/research/runs/s0/s0_3/PREREG.md`):
//!
//! - **Card buckets**: the spot solved as the reference is (the same tree, menu, ranges and
//!   iterations), but with the hands of each player tied by their bucket on the decision's
//!   board in the current round (the blueprint's k200 tables; later rounds exact), scored in
//!   the exact game: the student's play at the decision against the reference's values.
//!   Two-player spots tie hands in `subgame` ([`subgame::Ties`]); three-way rivers solve with
//!   the multiway solver's bucket keys for the root's round.
//! - **Bet menu**: the spot solved with the blueprint's menu (Route L's and Mark 3's
//!   `six-lean` after the flop) at every decision of both players, exact hands, scored
//!   against the rich reference menu. The reference values the menu's own sizes as
//!   themselves at the decision, so the student's actions are the reference's.
//! - **Off-tree translation**: at a spot where the hero faces a bet or raise off the menu,
//!   the hand solved again with that bet replaced by each menu size the blueprint reads it
//!   as (exact hands, the rich menu, the same ranges), the hero's answer to each translated
//!   back to the real bet (fold, call, a raise as the same share of the pot after calling,
//!   all in as all in), mixed by the reading's chances, and scored against the reference
//!   solved with the real size. Two readings: Mark 3's (the pseudo-harmonic mapping over the
//!   menu's raises, all in among them) and Route L's (`never-all-in+near-all-in`), both from
//!   the same solves.
//!
//! Every student runs the reference's iterations `N` and is scored at `N / 2` and `N`: its
//! loss is the one at `N`, and the change between the two is its own convergence bar. The
//! reference's teacher error (its NashConv over the pot) and value drift are measured apart
//! (`crate::reference`); a student loss under the larger of the teacher error and twice the
//! value drift is "not resolved" (ROADMAP S0.3).
//!
//! Also from the reference alone, with no solve (decision-local bounds, S0's and S1b.0's
//! measures): the best play tied by bucket at the decision (`bucket_bound`, over every action;
//! `bucket_bound_menu`, over the menu's, `crate::bucket`'s), and the menu's gap
//! (`menu_bound`, `crate::menu`'s).

use std::collections::{BTreeMap, HashMap};
use std::sync::Arc;
use std::time::Instant;

use abstract_game::{map_size, pot_fraction, Bucketer, Offers, TableMenus};
use blueprint::commits;
use nlhe::{Action, Card, State, Street};
use search::multi::{
    BucketHands, DepthRule, ExactHands, LaterHands, MultiFix, MultiSettings, MultiSolve, MultiSpot,
    RootKeys,
};
use search::street::{legalize, tolerance, Extra};
use serde::{Deserialize, Serialize};
use subgame::Ties;

use crate::evloss::{loss, read_action};
use crate::reference::{
    checked_weights, decision_raises, menus, on_threads, solve_with, solver_for, two_player_game,
    two_player_menus, Settings, TwoPlayerGame, RIVER_MULTI,
};
use crate::spot::{hand_name, parse_action, round_to, Reference, Replay, Spot};

/// A spot's place in the strata and what the errors need to know of it.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
pub struct Attributes {
    /// `turn` or `river`.
    pub street: String,
    /// Players in the hand at the decision.
    pub players: usize,
    /// The pot before the flop: `limped` (no raise), `raised` (one) or `3bet` (two or more).
    pub pot: String,
    /// `on`: the hero faces no bet, or a bet on the blueprint's menu where it was made (all
    /// in, or within `search::street::tolerance` of a menu size); `off`: a bet off it.
    pub status: String,
    pub facing: bool,
    /// The bet faced, as a share of the pot after calling it where it was made.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub faced: Option<f64>,
    /// `{street letter}{players}-{pot}-{status}`, e.g. `r2-raised-off`.
    pub stratum: String,
}

/// The pot type of a hand by its raises before the flop.
pub fn pot_type(at: &State) -> &'static str {
    let raises = at
        .history()
        .iter()
        .filter(|m| m.street == Street::Preflop && matches!(m.action, Action::RaiseTo(_)))
        .count();
    match raises {
        0 => "limped",
        1 => "raised",
        _ => "3bet",
    }
}

/// The bet or raise the hero faces at a spot's decision.
#[derive(Clone, Debug)]
pub struct Faced {
    /// Its place among the street's actions before the decision.
    pub index: usize,
    /// The state where it was made (made-up cards).
    pub before: State,
    pub to: u32,
    /// The blueprint menu's raises there, in chips, ascending.
    pub menu_raises: Vec<u32>,
    /// Within the tolerance of one of them (all in among them when the menu has it).
    pub on_menu: bool,
}

/// The blueprint menu's raises at `before` (in chips, ascending), and whether a raise to `to`
/// there is within the tolerance (`search::street::tolerance`) of one of them.
pub fn menu_raises(before: &State, to: u32, menu: &dyn Offers) -> (Vec<u32>, bool) {
    let mut offered = Vec::new();
    menu.offer(before, &mut offered);
    let mut raises: Vec<u32> = offered
        .iter()
        .filter_map(|a| match a {
            Action::RaiseTo(x) => Some(*x),
            _ => None,
        })
        .collect();
    raises.sort_unstable();
    raises.dedup();
    let tol = tolerance(before);
    let on_menu = raises.iter().any(|&y| y.abs_diff(to) <= tol);
    (raises, on_menu)
}

/// The raise the hero faces at the decision (the street's last), with the blueprint's menu
/// where it was made, read on the real state: holding everything else fixed, the abstract
/// pot is the real one.
pub fn faced_raise(replay: &Replay, menu: &dyn Offers) -> Option<Faced> {
    let at = &replay.at;
    let seat = at.current_player()?;
    if at.max_bet() <= at.bets()[seat] {
        return None;
    }
    let index = replay
        .prefix
        .iter()
        .rposition(|a| matches!(a, Action::RaiseTo(_)))?;
    let mut before = replay.start.clone();
    for &a in &replay.prefix[..index] {
        before.apply(a).ok()?;
    }
    let Action::RaiseTo(to) = replay.prefix[index] else {
        unreachable!("a raise")
    };
    let (menu_raises, on_menu) = menu_raises(&before, to, menu);
    Some(Faced {
        index,
        before,
        to,
        menu_raises,
        on_menu,
    })
}

fn attributes_of(at: &State, faced: Option<(&State, u32)>, menu: &dyn Offers) -> Attributes {
    let street = if at.street() == Street::Turn {
        "turn"
    } else {
        "river"
    };
    let players = at.active_mask().count_ones() as usize;
    let pot = pot_type(at);
    let on = faced.is_none_or(|(before, to)| menu_raises(before, to, menu).1);
    let status = if on { "on" } else { "off" };
    let seat = at.current_player().expect("someone acts");
    Attributes {
        street: street.into(),
        players,
        pot: pot.into(),
        status: status.into(),
        facing: at.max_bet() > at.bets()[seat],
        faced: faced.map(|(before, to)| round_to(pot_fraction(before, to), 4)),
        stratum: format!("{}{players}-{pot}-{status}", &street[..1]),
    }
}

/// A spot's [`Attributes`].
pub fn attributes(replay: &Replay, menu: &dyn Offers) -> Attributes {
    let faced = faced_raise(replay, menu);
    attributes_of(&replay.at, faced.as_ref().map(|f| (&f.before, f.to)), menu)
}

/// The [`Attributes`] of a decision on the turn or the river at `at`, in play: `states[i]`
/// the real state before move `i` of its history (the harvest's tally of every decision,
/// for the strata's frequencies).
pub fn attributes_in_play(states: &[State], at: &State, menu: &dyn Offers) -> Attributes {
    let seat = at.current_player().expect("someone acts");
    let history = at.history();
    let faced = if at.max_bet() > at.bets()[seat] {
        history
            .iter()
            .rposition(|m| m.street == at.street() && matches!(m.action, Action::RaiseTo(_)))
            .map(|i| {
                let Action::RaiseTo(to) = history[i].action else {
                    unreachable!("a raise")
                };
                (&states[i], to)
            })
    } else {
        None
    };
    attributes_of(at, faced, menu)
}

/// A rule of reading an off-menu raise (blueprint's `ReadRules`).
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct Rules {
    pub name: &'static str,
    pub never_all_in: bool,
    pub near_all_in: bool,
}

/// Mark 3's reading (the default rules) and Route L's (`never-all-in+near-all-in`).
pub const RULES: [Rules; 2] = [
    Rules {
        name: "mark3",
        never_all_in: false,
        near_all_in: false,
    },
    Rules {
        name: "route-l",
        never_all_in: true,
        near_all_in: true,
    },
];

/// How the blueprint reads the faced raise under `rules` (`TableBlueprint::read` on the
/// real state): the menu raises it is read as, each with its chance. Empty when the menu
/// has no raise there (the blueprint is then off its tree).
pub fn reading(f: &Faced, rules: Rules) -> Vec<(u32, f64)> {
    let raises = &f.menu_raises;
    let Some(&last) = raises.last() else {
        return Vec::new();
    };
    let before = &f.before;
    let max_to = before.legal_actions().raise.map(|r| r.max_to);
    let real_all_in = max_to == Some(f.to);
    let near = rules.near_all_in
        && raises.len() > 1
        && pot_fraction(before, f.to) > pot_fraction(before, raises[raises.len() - 2])
        && commits(before, f.to);
    if (real_all_in || near) && max_to == Some(last) {
        return vec![(last, 1.0)];
    }
    let list: &[u32] = if rules.never_all_in && max_to == Some(last) && raises.len() > 1 {
        &raises[..raises.len() - 1]
    } else {
        raises
    };
    let sizes: Vec<f64> = list.iter().map(|&y| pot_fraction(before, y)).collect();
    let m = map_size(&sizes, pot_fraction(before, f.to));
    if m.lower == m.upper {
        vec![(list[m.lower], 1.0)]
    } else {
        vec![(list[m.lower], m.p_lower), (list[m.upper], 1.0 - m.p_lower)]
    }
}

/// A student solve's play at the decision, scored against the reference.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
pub struct Student {
    /// The EV loss of its play at the decision (its `N` iterations), in big blinds and over
    /// the pot.
    pub loss_bb: f64,
    pub loss: f64,
    /// |loss at N - loss at N/2| over the pot: its own convergence bar.
    pub change: f64,
    pub iterations: u64,
    pub seconds: f64,
    /// The chance its play went to a raise the reference has only further than the
    /// tolerance (valued at the nearest).
    pub mapped: f64,
}

/// One menu size the faced raise is read as, and the answer to it.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
pub struct Neighbor {
    pub to: u32,
    /// As a share of the pot after calling it, where the raise was made.
    pub size: f64,
    pub student: Student,
}

/// A rule's reading and the loss of its mapped answer.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
pub struct RuleLoss {
    /// Each neighbor's chance (`to` in chips).
    pub reading: Vec<(u32, f64)>,
    pub loss_bb: f64,
    pub loss: f64,
    pub change: f64,
}

/// The translation error at a spot facing an off-menu raise.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
pub struct Translation {
    /// The real raise as a share of the pot after calling it.
    pub size: f64,
    pub neighbors: Vec<Neighbor>,
    /// By rule ([`RULES`]).
    pub rules: BTreeMap<String, RuleLoss>,
    /// The loss of the better neighbor alone: what the best reading between these menu
    /// sizes could do.
    pub best_bb: f64,
    pub best: f64,
}

/// The abstraction errors at one spot.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
pub struct SpotErrors {
    pub id: String,
    /// The harvest's class (how the agent's own tree read the hand).
    pub class: String,
    pub attributes: Attributes,
    pub pot_bb: f64,
    /// The hero's hands in the reference, and each other player's.
    pub hands: usize,
    pub others: Vec<usize>,
    pub solver: String,
    pub teacher_error: f64,
    pub value_drift: f64,
    /// The reference's own play's loss over the pot.
    pub reference_loss: f64,
    pub reference_iterations: u64,
    pub reference_seconds: f64,
    pub bucket: Option<Student>,
    pub menu: Option<Student>,
    pub translation: Option<Translation>,
    /// Decision-local bounds from the reference alone (module doc), over the pot.
    pub bucket_bound: f64,
    pub bucket_bound_menu: f64,
    pub menu_bound: f64,
    /// The hero's buckets at the decision.
    pub buckets: usize,
    /// The recorded play's loss over the pot (the agent the spot was found with).
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub recorded: Option<f64>,
    /// Every solve's seconds, the reference's included.
    pub seconds: f64,
}

impl SpotErrors {
    /// The larger of the teacher error and twice the value drift: a student loss under it is
    /// not resolved.
    pub fn floor(&self) -> f64 {
        self.teacher_error.max(2.0 * self.value_drift)
    }
}

/// What the measurement needs besides the spot.
pub struct Context {
    /// The reference's settings (the bank's).
    pub settings: Settings,
    /// The blueprint's menu.
    pub menu: TableMenus,
    /// The blueprint's bucket tables (`blueprint::Buckets`; any bucketing in tests).
    pub buckets: Arc<dyn Bucketer + Send + Sync>,
    /// Measure only these errors (`bucket`, `menu`, `translation`); all when empty.
    pub only: Vec<String>,
    /// The turn references' largest iteration count, in place of `settings.max_iterations`
    /// on the turn (S0.3's amendment 1: full-range turns can run to 20,000 iterations, hours
    /// a spot; the teacher error is measured exactly either way).
    pub turn_max_iterations: Option<u32>,
}

impl Context {
    fn wants(&self, what: &str) -> bool {
        self.only.is_empty() || self.only.iter().any(|w| w == what)
    }
}

/// A raise `a` at `from` as the same raise at `to`: all in as all in, any other as the same
/// share of the pot after calling; fold, check and call as they are (made legal at `to`).
pub fn translate_action(from: &State, to: &State, a: Action) -> Action {
    match a {
        Action::RaiseTo(r) => {
            let Some(legal) = to.legal_actions().raise else {
                return legalize(to, a);
            };
            if from.legal_actions().raise.map(|x| x.max_to) == Some(r) {
                return Action::RaiseTo(legal.max_to);
            }
            let f = pot_fraction(from, r);
            let seat = to.current_player().expect("someone acts");
            let after_call = (to.pot() + to.max_bet() - to.bets()[seat]) as f64;
            legalize(
                to,
                Action::RaiseTo((to.max_bet() as f64 + f * after_call).round() as u32),
            )
        }
        other => legalize(to, other),
    }
}

/// A student's row (its chances over its `actions` at `from`) read onto the reference's
/// `ref_actions` at `at` (translated first when the student's decision is another state).
/// Returns the chance read onto a raise further than the tolerance.
fn onto_reference(
    at: &State,
    ref_actions: &[Action],
    from: &State,
    actions: &[Action],
    row: &[f64],
    translate: bool,
    out: &mut [f64],
) -> Result<f64, String> {
    out.fill(0.0);
    let total: f64 = row.iter().sum();
    if total <= 0.0 {
        return Err("a row with no chance".into());
    }
    let mut mapped = 0.0;
    for (j, &p) in row.iter().enumerate() {
        if p <= 0.0 {
            continue;
        }
        let a = if translate {
            translate_action(from, at, actions[j])
        } else {
            actions[j]
        };
        let (i, far) = read_action(at, ref_actions, a)
            .ok_or_else(|| format!("{a} is not an action of the reference"))?;
        out[i] += p / total;
        if far {
            mapped += p / total;
        }
    }
    Ok(mapped)
}

/// A student's row at the decision for a hand by name (its chances over its actions).
type RowFn<'a> = dyn Fn(&str, &mut Vec<f64>) -> Result<(), String> + 'a;

/// A student's play at the decision for each of the reference's hands: `row(hand name)` gives
/// its chances over `actions` at `from`. Its loss in big blinds and its mapped chance.
fn score(
    reference: &Reference,
    at: &State,
    ref_actions: &[Action],
    from: &State,
    actions: &[Action],
    translate: bool,
    row: &RowFn,
) -> Result<(f64, f64), String> {
    let mut rows = Vec::with_capacity(reference.hands.len());
    let mut mapped = 0.0;
    let mut student = Vec::new();
    for h in &reference.hands {
        row(&h.hand, &mut student)?;
        let mut out = vec![0.0; ref_actions.len()];
        mapped += h.p
            * onto_reference(
                at,
                ref_actions,
                from,
                actions,
                &student,
                translate,
                &mut out,
            )?;
        rows.push(out);
    }
    Ok((loss(reference, &rows), mapped))
}

/// A two-player student: `g` solved `n` iterations (with `ties`), scored at `n / 2` and `n`.
#[allow(clippy::too_many_arguments)]
fn subgame_student(
    g: &TwoPlayerGame,
    ties: Option<Ties>,
    n: u32,
    threads: usize,
    reference: &Reference,
    at: &State,
    ref_actions: &[Action],
    translate: bool,
) -> Result<(Student, Vec<f64>), String> {
    let t0 = Instant::now();
    let index: HashMap<String, usize> = g.game.combos[g.hero]
        .iter()
        .enumerate()
        .map(|(i, c)| {
            let [a, b] = c.indices();
            (hand_name(lbr::combo_index(a, b)), i)
        })
        .collect();
    let node = g.ids[g.node];
    let n = n.max(2);
    let losses = on_threads(threads, |parallel| {
        let mut solver = subgame::Solver::new(&g.game);
        solver.parallel = parallel;
        if let Some(t) = ties {
            solver.set_ties(t);
        }
        let mut out = Vec::new();
        for stop in [n / 2, n] {
            while solver.iterations < stop {
                solver.iterate();
            }
            let strategy = solver.average();
            let row = |hand: &str, r: &mut Vec<f64>| -> Result<(), String> {
                let i = *index
                    .get(hand)
                    .ok_or_else(|| format!("{hand} is not dealt in the student"))?;
                r.clear();
                r.extend_from_slice(strategy.row(&g.game, node, i));
                Ok(())
            };
            out.push(score(
                reference,
                at,
                ref_actions,
                &g.at,
                &g.actions,
                translate,
                &row,
            )?);
        }
        Ok(out)
    })?;
    Ok(student(&losses, n as u64, t0, reference.pot_bb))
}

fn student(losses: &[(f64, f64)], n: u64, t0: Instant, pot_bb: f64) -> (Student, Vec<f64>) {
    let (half, full) = (losses[0], losses[1]);
    (
        Student {
            loss_bb: round_to(full.0, 6),
            loss: round_to(full.0 / pot_bb, 6),
            change: round_to((full.0 - half.0).abs() / pot_bb, 6),
            iterations: n,
            seconds: round_to(t0.elapsed().as_secs_f64(), 2),
            mapped: round_to(full.1, 6),
        },
        vec![half.0, full.0],
    )
}

/// A three-way student: the multiway solver from `at` with `offers` (and `raises` added at
/// the root), `later` and `keys` for the hands, `n` iterations, scored at `n / 2` and `n`.
#[allow(clippy::too_many_arguments)]
fn multi_student<L: LaterHands>(
    at: &State,
    board: &[Card],
    weights: &[Option<Vec<f64>>],
    offers: &dyn Offers,
    raises: &[Action],
    later: L,
    keys: RootKeys,
    n: u64,
    settings: &Settings,
    reference: &Reference,
    real_at: &State,
    ref_actions: &[Action],
    translate: bool,
) -> Result<(Student, Vec<f64>), String> {
    let t0 = Instant::now();
    let extras: Vec<Extra> = raises
        .iter()
        .map(|&a| Extra {
            path: Vec::new(),
            action: legalize(at, a),
        })
        .collect();
    let ranges: Vec<Option<&[f64]>> = weights.iter().map(|w| w.as_deref()).collect();
    let spot = MultiSpot {
        start: at,
        board,
        ranges,
        extras: &extras,
        depth: DepthRule::END,
        rollout: None,
        frozen: &[],
    };
    let ms = MultiSettings {
        iterations: 0,
        batch: 1024,
        threads: settings.threads,
        seed: 1,
        linear_until: Some(u64::MAX),
        prune: settings.prune,
    };
    let fix = MultiFix {
        keys,
        ..MultiFix::default()
    };
    let mut solve = MultiSolve::new_with(&spot, offers, later, &ms, &fix).map_err(|e| e.0)?;
    let alone = solve.game().players().len() == 1;
    let actions: Vec<Action> = solve.tree().actions(0).collect();
    let n = n.max(2048);
    let mut losses = Vec::new();
    for stop in [n / 2, n] {
        solve.run(stop.saturating_sub(solve.iterations()));
        let s = &solve;
        let row = |hand: &str, r: &mut Vec<f64>| -> Result<(), String> {
            let c = crate::spot::parse_hand(hand)?;
            r.clear();
            r.resize(actions.len(), 0.0);
            if alone {
                s.current(0, c, r)
            } else {
                s.average(0, c, r)
            }
            Ok(())
        };
        losses.push(score(
            reference,
            real_at,
            ref_actions,
            at,
            &actions,
            translate,
            &row,
        )?);
    }
    Ok(student(&losses, solve.iterations(), t0, reference.pot_bb))
}

/// The tied best play at the decision: sum over buckets of the best action's summed p q, over
/// the actions of `keep`; and the untied best. In big blinds.
fn tied_bound(reference: &Reference, bucket_of: &[u64], keep: &[bool]) -> f64 {
    let mut sums: BTreeMap<u64, Vec<f64>> = BTreeMap::new();
    let mut exact = 0.0;
    for (h, &b) in reference.hands.iter().zip(bucket_of) {
        exact += h.p
            * h.q
                .iter()
                .zip(keep)
                .filter(|(_, &k)| k)
                .map(|(q, _)| *q)
                .fold(f64::NEG_INFINITY, f64::max);
        let row = sums.entry(b).or_insert_with(|| vec![0.0; h.q.len()]);
        for (a, q) in h.q.iter().enumerate() {
            row[a] += h.p * q;
        }
    }
    let tied: f64 = sums
        .values()
        .map(|row| {
            row.iter()
                .zip(keep)
                .filter(|(_, &k)| k)
                .map(|(x, _)| *x)
                .fold(f64::NEG_INFINITY, f64::max)
        })
        .sum();
    (exact - tied).max(0.0)
}

/// The groups of a two-player game's combos by their bucket on `board`.
fn ties_for(g: &TwoPlayerGame, buckets: &dyn Bucketer, board: &[Card]) -> Ties {
    let nodes: Vec<usize> = g
        .tree
        .nodes
        .iter()
        .enumerate()
        .filter(|(_, n)| matches!(n.kind, search::street::Kind::Decision { .. }))
        .map(|(i, _)| g.ids[i])
        .filter(|&id| g.game.frozen_at(id).is_none())
        .collect();
    let group = [0, 1].map(|p| {
        g.game.combos[p]
            .iter()
            .map(|c| {
                let [a, b] = c.indices();
                buckets.bucket([a, b], board) as u32
            })
            .collect()
    });
    let weight = [0, 1].map(|p| g.game.weights[p].clone());
    Ties {
        nodes,
        group,
        weight,
    }
}

/// The street's actions before the decision with the faced raise read as `to`, and the
/// decision's state after them (made-up cards).
fn mapped_line(replay: &Replay, faced: &Faced, to: u32) -> Result<(Vec<Action>, State), String> {
    let mut prefix = replay.prefix.clone();
    prefix[faced.index] = Action::RaiseTo(to);
    let mut at = replay.start.clone();
    for (i, a) in prefix.iter_mut().enumerate() {
        *a = legalize(&at, *a);
        at.apply(*a)
            .map_err(|e| format!("the mapped line's action {i}: {e}"))?;
    }
    Ok((prefix, at))
}

/// Measures the abstraction errors at `spot` (it needs no reference: it solves its own, the
/// bank's with the blueprint menu's sizes valued at the decision). Returns the errors and
/// the reference.
pub fn measure(spot: &Spot, ctx: &Context) -> Result<(SpotErrors, Reference), String> {
    let t0 = Instant::now();
    let replay = spot.replay()?;
    let weights = checked_weights(spot, &replay)?;
    let solver = solver_for(&replay)?;
    let attributes = attributes(&replay, &ctx.menu);
    let at = &replay.at;
    let board = &replay.board;
    let mut offered = Vec::new();
    ctx.menu.offer(at, &mut offered);
    let mut settings = ctx.settings.clone();
    if let (Street::Turn, Some(m)) = (at.street(), ctx.turn_max_iterations) {
        settings.max_iterations = m;
    }
    let reference = solve_with(spot, &settings, &offered)?;
    let ref_actions: Vec<Action> = reference
        .actions
        .iter()
        .map(|s| parse_action(s))
        .collect::<Result<_, _>>()?;
    // The menu's actions among the reference's.
    let mut on_menu = vec![false; ref_actions.len()];
    for &a in &offered {
        let (i, far) = read_action(at, &ref_actions, a)
            .ok_or_else(|| format!("{}: the menu's {a} is not valued", spot.id))?;
        if far {
            return Err(format!("{}: the menu's {a} is valued only near", spot.id));
        }
        on_menu[i] = true;
    }
    let all = vec![true; ref_actions.len()];
    let bucket_of: Vec<u64> = reference
        .hands
        .iter()
        .map(|h| {
            let hole = lbr::combo_cards(crate::spot::parse_hand(&h.hand).expect("named"));
            ctx.buckets.bucket(hole, board)
        })
        .collect();
    let buckets = {
        let mut b = bucket_of.clone();
        b.sort_unstable();
        b.dedup();
        b.len()
    };
    let pot = reference.pot_bb;
    let bucket_bound = tied_bound(&reference, &bucket_of, &all) / pot;
    let bucket_bound_menu = tied_bound(&reference, &bucket_of, &on_menu) / pot;
    let menu_bound = reference
        .hands
        .iter()
        .map(|h| {
            let best = h.q.iter().copied().fold(f64::NEG_INFINITY, f64::max);
            let best_menu =
                h.q.iter()
                    .zip(&on_menu)
                    .filter(|(_, &m)| m)
                    .map(|(q, _)| *q)
                    .fold(f64::NEG_INFINITY, f64::max);
            h.p * (best - best_menu).max(0.0)
        })
        .sum::<f64>()
        / pot;
    let n = reference.iterations;
    let street = at.street();
    let threads = if solver == "subgame" && street == Street::River {
        1
    } else {
        ctx.settings.threads
    };
    let faced = faced_raise(&replay, &ctx.menu).filter(|f| !f.on_menu);
    let mut bucket = None;
    let mut menu = None;
    let mut translation = None;
    if solver == "subgame" {
        let (rich, _) = two_player_menus(street);
        let mut raises = crate::reference::spot_raises(spot, at)?;
        crate::reference::add_raises(&mut raises, at, &offered);
        if ctx.wants("bucket") {
            let g = two_player_game(
                &spot.id,
                spot.hero,
                &replay.start,
                &replay.prefix,
                board,
                &weights,
                ctx.settings.prune,
                &rich,
                &raises,
            )?;
            let ties = ties_for(&g, ctx.buckets.as_ref(), board);
            bucket = Some(
                subgame_student(
                    &g,
                    Some(ties),
                    n as u32,
                    threads,
                    &reference,
                    at,
                    &ref_actions,
                    false,
                )?
                .0,
            );
        }
        if ctx.wants("menu") {
            let g = two_player_game(
                &spot.id,
                spot.hero,
                &replay.start,
                &replay.prefix,
                board,
                &weights,
                ctx.settings.prune,
                &ctx.menu,
                &[],
            )?;
            menu = Some(
                subgame_student(
                    &g,
                    None,
                    n as u32,
                    threads,
                    &reference,
                    at,
                    &ref_actions,
                    false,
                )?
                .0,
            );
        }
        if let (Some(f), true) = (&faced, ctx.wants("translation")) {
            translation = translate(f, &reference, |to| {
                let (prefix, mapped_at) = mapped_line(&replay, f, to)?;
                let raises = decision_raises(&mapped_at);
                let g = two_player_game(
                    &spot.id,
                    spot.hero,
                    &replay.start,
                    &prefix,
                    board,
                    &weights,
                    ctx.settings.prune,
                    &rich,
                    &raises,
                )?;
                subgame_student(
                    &g,
                    None,
                    n as u32,
                    threads,
                    &reference,
                    at,
                    &ref_actions,
                    true,
                )
            })?;
        }
    } else {
        let rich = menus(&[(Street::River, RIVER_MULTI)]);
        let mut raises = crate::reference::spot_raises(spot, at)?;
        crate::reference::add_raises(&mut raises, at, &offered);
        if ctx.wants("bucket") {
            bucket = Some(
                multi_student(
                    at,
                    board,
                    &weights,
                    &rich,
                    &raises,
                    BucketHands(ctx.buckets.clone()),
                    RootKeys::Bucket,
                    n,
                    &ctx.settings,
                    &reference,
                    at,
                    &ref_actions,
                    false,
                )?
                .0,
            );
        }
        if ctx.wants("menu") {
            menu = Some(
                multi_student(
                    at,
                    board,
                    &weights,
                    &ctx.menu,
                    &[],
                    ExactHands,
                    RootKeys::Exact,
                    n,
                    &ctx.settings,
                    &reference,
                    at,
                    &ref_actions,
                    false,
                )?
                .0,
            );
        }
        if let (Some(f), true) = (&faced, ctx.wants("translation")) {
            translation = translate(f, &reference, |to| {
                let (_, mapped_at) = mapped_line(&replay, f, to)?;
                let raises = decision_raises(&mapped_at);
                multi_student(
                    &mapped_at,
                    board,
                    &weights,
                    &rich,
                    &raises,
                    ExactHands,
                    RootKeys::Exact,
                    n,
                    &ctx.settings,
                    &reference,
                    at,
                    &ref_actions,
                    true,
                )
            })?;
        }
    }
    let recorded = spot.recorded.as_ref().and_then(|_| {
        let mut s = spot.clone();
        s.reference = Some(reference.clone());
        crate::recorded_loss(&s).ok().map(|l| round_to(l.share, 6))
    });
    let others = spot
        .ranges
        .iter()
        .filter(|r| r.seat != spot.hero)
        .map(|r| r.weights.len())
        .collect();
    let errors = SpotErrors {
        id: spot.id.clone(),
        class: spot.class.name().into(),
        attributes,
        pot_bb: pot,
        hands: reference.hands.len(),
        others,
        solver: solver.into(),
        teacher_error: reference.teacher_error,
        value_drift: reference.value_drift,
        reference_loss: round_to(crate::reference_loss(&reference) / pot, 6),
        reference_iterations: reference.iterations,
        reference_seconds: reference.seconds,
        bucket,
        menu,
        translation,
        bucket_bound: round_to(bucket_bound, 6),
        bucket_bound_menu: round_to(bucket_bound_menu, 6),
        menu_bound: round_to(menu_bound, 6),
        buckets,
        recorded,
        seconds: round_to(t0.elapsed().as_secs_f64(), 2),
    };
    Ok((errors, reference))
}

/// The translation error: every neighbor any rule reads the faced raise as, solved once by
/// `solve_at(to)` (the student's play and its losses at N/2 and N), mixed by each rule.
fn translate(
    f: &Faced,
    reference: &Reference,
    solve_at: impl Fn(u32) -> Result<(Student, Vec<f64>), String>,
) -> Result<Option<Translation>, String> {
    let readings: Vec<(Rules, Vec<(u32, f64)>)> =
        RULES.iter().map(|&r| (r, reading(f, r))).collect();
    if readings.iter().any(|(_, r)| r.is_empty()) {
        return Ok(None);
    }
    let mut tos: Vec<u32> = readings
        .iter()
        .flat_map(|(_, r)| r.iter().map(|&(to, _)| to))
        .collect();
    tos.sort_unstable();
    tos.dedup();
    let mut neighbors = Vec::new();
    let mut losses: HashMap<u32, Vec<f64>> = HashMap::new();
    for &to in &tos {
        let (s, l) = solve_at(to)?;
        losses.insert(to, l);
        neighbors.push(Neighbor {
            to,
            size: round_to(pot_fraction(&f.before, to), 4),
            student: s,
        });
    }
    let pot = reference.pot_bb;
    let mut rules = BTreeMap::new();
    for (r, read) in &readings {
        let at = |k: usize| read.iter().map(|&(to, p)| p * losses[&to][k]).sum::<f64>();
        let (half, full) = (at(0), at(1));
        rules.insert(
            r.name.to_string(),
            RuleLoss {
                reading: read.iter().map(|&(to, p)| (to, round_to(p, 6))).collect(),
                loss_bb: round_to(full, 6),
                loss: round_to(full / pot, 6),
                change: round_to((full - half).abs() / pot, 6),
            },
        );
    }
    let best = neighbors
        .iter()
        .map(|n| n.student.loss_bb)
        .fold(f64::INFINITY, f64::min);
    Ok(Some(Translation {
        size: round_to(pot_fraction(&f.before, f.to), 4),
        neighbors,
        rules,
        best_bb: round_to(best, 6),
        best: round_to(best / pot, 6),
    }))
}

/// A mean and its standard error (over spots: the sample's spread over the root of its count;
/// none for fewer than two).
#[derive(Clone, Copy, Debug, Default, PartialEq, Serialize, Deserialize)]
pub struct Mean {
    pub n: usize,
    pub mean: f64,
    pub se: f64,
}

impl Mean {
    pub fn of(xs: &[f64]) -> Mean {
        let n = xs.len();
        if n == 0 {
            return Mean::default();
        }
        let mean = xs.iter().sum::<f64>() / n as f64;
        let se = if n > 1 {
            let var = xs.iter().map(|x| (x - mean).powi(2)).sum::<f64>() / (n - 1) as f64;
            (var / n as f64).sqrt()
        } else {
            0.0
        };
        Mean { n, mean, se }
    }
}

/// One error in one stratum (or all of them): its loss over the pot and in big blinds, how
/// many spots resolve it (loss over the floor), and the floor's mean.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
pub struct ErrorSummary {
    pub share: Mean,
    pub bb: Mean,
    pub resolved: usize,
    pub floor: Mean,
    /// The student's own convergence bar (|loss at N - loss at N/2| over the pot).
    pub change: Mean,
    /// The mean is resolved: its lower 2-SE bound is above the floor's mean.
    pub mean_resolved: bool,
    /// With the harvest's tally: the stratum's decisions a hundred hands times its mean in
    /// big blinds, and the SE the same way.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub bb_per_100: Option<Mean>,
}

/// The errors of one stratum.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
pub struct StratumSummary {
    pub stratum: String,
    pub spots: usize,
    /// The blueprint's decisions of the stratum a hundred hands (with the tally).
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub per_100: Option<f64>,
    pub pot_bb: Mean,
    pub teacher_error: Mean,
    pub value_drift: Mean,
    pub reference_loss: Mean,
    /// By error: `bucket`, `menu`, `translation-mark3`, `translation-route-l`,
    /// `translation-best`.
    pub errors: BTreeMap<String, ErrorSummary>,
    /// The decision-local bounds' means over the pot.
    pub bucket_bound: Mean,
    pub menu_bound: Mean,
    /// Paired differences in big blinds a decision, `A - B` by name ([`PAIRS`]): over the
    /// spots with both where both are measured, A's alone (or minus B's) where only one is.
    /// With the tally, `pairs_per_100` the same in bb/100.
    pub pairs: BTreeMap<String, Mean>,
    #[serde(default, skip_serializing_if = "BTreeMap::is_empty")]
    pub pairs_per_100: BTreeMap<String, Mean>,
}

/// The paired comparisons of the summary: each error against each other.
pub const PAIRS: [(&str, &str); 5] = [
    ("bucket", "menu"),
    ("translation-route-l", "bucket"),
    ("translation-route-l", "menu"),
    ("translation-mark3", "bucket"),
    ("translation-mark3", "menu"),
];

type Pick = fn(&SpotErrors) -> Option<(f64, f64, f64)>;

/// Each error's (share of the pot, big blinds, change) at a spot, by name.
const PICKS: [(&str, Pick); 5] = [
    ("bucket", |s| {
        s.bucket.as_ref().map(|x| (x.loss, x.loss_bb, x.change))
    }),
    ("menu", |s| s.menu.as_ref().map(|x| (x.loss, x.loss_bb, x.change))),
    ("translation-mark3", |s| {
        let t = s.translation.as_ref()?;
        t.rules.get("mark3").map(|r| (r.loss, r.loss_bb, r.change))
    }),
    ("translation-route-l", |s| {
        let t = s.translation.as_ref()?;
        t.rules.get("route-l").map(|r| (r.loss, r.loss_bb, r.change))
    }),
    ("translation-best", |s| {
        let t = s.translation.as_ref()?;
        Some((t.best, t.best_bb, 0.0))
    }),
];

fn pick(name: &str) -> Pick {
    PICKS.iter().find(|(n, _)| *n == name).expect("a named error").1
}

/// The errors of every stratum of `results`; `per_100[stratum]` the blueprint's decisions of
/// each a hundred hands, for the bb/100 figures.
pub fn summarize(
    results: &[SpotErrors],
    per_100: Option<&BTreeMap<String, f64>>,
) -> Vec<StratumSummary> {
    let mut by: BTreeMap<String, Vec<&SpotErrors>> = BTreeMap::new();
    for r in results {
        by.entry(r.attributes.stratum.clone()).or_default().push(r);
    }
    let mut out = Vec::new();
    for (stratum, spots) in &by {
        let freq = per_100.and_then(|m| m.get(stratum).copied());
        let m = |f: &dyn Fn(&SpotErrors) -> f64| {
            Mean::of(&spots.iter().map(|s| f(s)).collect::<Vec<_>>())
        };
        let mut errors = BTreeMap::new();
        for (name, pick) in PICKS {
            let got: Vec<(&SpotErrors, (f64, f64, f64))> = spots
                .iter()
                .filter_map(|s| pick(s).map(|x| (*s, x)))
                .collect();
            if got.is_empty() {
                continue;
            }
            let share = Mean::of(&got.iter().map(|(_, x)| x.0).collect::<Vec<_>>());
            let bb = Mean::of(&got.iter().map(|(_, x)| x.1).collect::<Vec<_>>());
            let floor = Mean::of(&got.iter().map(|(s, _)| s.floor()).collect::<Vec<_>>());
            let change = Mean::of(&got.iter().map(|(_, x)| x.2).collect::<Vec<_>>());
            let resolved = got.iter().filter(|(s, x)| x.0 > s.floor()).count();
            // Translation errors are met only facing an off-menu bet: every spot of an `off`
            // stratum faces one, so its frequency is the stratum's.
            let bb_per_100 = freq.map(|f| Mean {
                n: bb.n,
                mean: f * bb.mean,
                se: f * bb.se,
            });
            errors.insert(
                name.to_string(),
                ErrorSummary {
                    share,
                    bb,
                    resolved,
                    floor,
                    change,
                    mean_resolved: share.n > 1 && share.mean - 2.0 * share.se > floor.mean,
                    bb_per_100,
                },
            );
        }
        let mut pairs = BTreeMap::new();
        let mut pairs_per_100 = BTreeMap::new();
        for (a, b) in PAIRS {
            let (pa, pb) = (pick(a), pick(b));
            let both: Vec<f64> = spots
                .iter()
                .filter_map(|s| Some(pa(s)?.1 - pb(s)?.1))
                .collect();
            let d = if !both.is_empty() {
                Mean::of(&both)
            } else {
                let only_a: Vec<f64> = spots.iter().filter_map(|s| Some(pa(s)?.1)).collect();
                let only_b: Vec<f64> = spots.iter().filter_map(|s| Some(-pb(s)?.1)).collect();
                match (only_a.is_empty(), only_b.is_empty()) {
                    (false, _) => Mean::of(&only_a),
                    (true, false) => Mean::of(&only_b),
                    (true, true) => continue,
                }
            };
            let name = format!("{a} - {b}");
            if let Some(f) = freq {
                pairs_per_100.insert(
                    name.clone(),
                    Mean {
                        n: d.n,
                        mean: f * d.mean,
                        se: f * d.se,
                    },
                );
            }
            pairs.insert(name, d);
        }
        out.push(StratumSummary {
            stratum: stratum.clone(),
            spots: spots.len(),
            per_100: freq,
            pot_bb: m(&|s| s.pot_bb),
            teacher_error: m(&|s| s.teacher_error),
            value_drift: m(&|s| s.value_drift),
            reference_loss: m(&|s| s.reference_loss),
            errors,
            bucket_bound: m(&|s| s.bucket_bound),
            menu_bound: m(&|s| s.menu_bound),
            pairs,
            pairs_per_100,
        });
    }
    out
}

/// The strata's bb/100 added up, error by error: the sum of the means and the root of the
/// sum of the squared SEs (the strata are sampled apart). Strata with no figure add nothing.
pub fn totals(strata: &[StratumSummary]) -> BTreeMap<String, Mean> {
    let mut out: BTreeMap<String, Mean> = BTreeMap::new();
    let mut add = |name: &str, b: Mean| {
        let t = out.entry(name.to_string()).or_default();
        t.n += b.n;
        t.mean += b.mean;
        t.se = (t.se.powi(2) + b.se.powi(2)).sqrt();
    };
    for s in strata {
        for (name, e) in &s.errors {
            if let Some(b) = e.bb_per_100 {
                add(name, b);
            }
        }
        for (name, &b) in &s.pairs_per_100 {
            add(name, b);
        }
    }
    out
}
