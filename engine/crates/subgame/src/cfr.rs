//! Discounted CFR (Brown and Sandholm 2019; alpha 1.5, beta 0, gamma 2) over all combos
//! at once, with the players updated in turn: the same method, discounts and update order
//! as `app/solver/cfr.py`. The two give the same strategy iteration for iteration, up to
//! rounding, until a combo has two actions worth exactly the same; there the last bit of
//! rounding picks the action and the runs part (the README has the comparison).
//!
//! Regrets and strategy sums are stored `[node][combo][action]`. One update of a player
//! is one walk of the tree: on the way down the opponent's reach (range weight, times its
//! current strategy, times the chance of the river card) and the player's own reach are
//! carried along; every end of the hand is valued for all of the player's combos in one
//! pass (`game.rs`); on the way back up the player's nodes turn action values into
//! regrets.
//!
//! On a turn spot the river cards are independent of each other, so with more than one
//! thread an update is done in three steps: a walk of the turn's few nodes that only notes
//! the reaches where the river is dealt; every river card in parallel, each one walking
//! its own branches under all of those places; and the turn's nodes again, now with the
//! values of the rivers known. Each card owns its slices of the storage and the cards'
//! values are added in card order, so a run gives the same numbers with any number of
//! threads.

use std::time::Instant;

use rayon::prelude::*;

use crate::door::{door_share, AtDoor};
use crate::exploit::{
    exploitability_share, restricted_exploitability_share, strategy_values, Policy, Strategy,
};
use crate::game::Game;
use crate::tree::{NodeId, NodeKind};
use crate::warm::{WarmRegrets, WarmStart};

pub const DCFR_ALPHA: f64 = 1.5;
pub const DCFR_BETA: f64 = 0.0;
pub const DCFR_GAMMA: f64 = 2.0;

/// The rule that updates the regrets and weighs each iteration in the average strategy
/// (A3(b) of `docs/research/IDEAS.md`). Every rule keeps the players' updates in turn and
/// hands back the average strategy (or the last iteration's, `Play::Final`). The default is
/// [`Method::DCFR`], the solver as it always was; the others are switches, off until judged.
///
/// - `alpha`: before iteration `t` adds its regrets, old positive regrets are multiplied
///   by `(t-1)^alpha / ((t-1)^alpha + 1)`. `None` keeps them whole.
/// - `beta`: the same for old negative regrets (only without `floor`, where there are any).
/// - `gamma`: iteration `t` weighs `t^gamma` in the average strategy.
/// - `floor`: regrets are floored at 0 after every update, as in CFR+.
/// - `predictive`: the strategy played is regret matching on the regrets plus a prediction
///   of the next iteration's regrets, the last iteration's instantaneous regrets
///   (predictive regret matching, Farina, Kroer and Sandholm 2021). Costs one more array
///   the size of the regrets.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Method {
    pub alpha: Option<f64>,
    pub beta: Option<f64>,
    pub gamma: f64,
    pub floor: bool,
    pub predictive: bool,
}

impl Method {
    /// Discounted CFR (Brown and Sandholm 2019) with alpha 1.5, beta 0, gamma 2: the
    /// default, as `app/solver/cfr.py`.
    pub const DCFR: Method = Method {
        alpha: Some(DCFR_ALPHA),
        beta: Some(DCFR_BETA),
        gamma: DCFR_GAMMA,
        floor: false,
        predictive: false,
    };
    /// DCFR+ (AutoCFR, Xu et al. 2022): DCFR's discount of positive regrets, regrets
    /// floored at 0, iteration `t` weighing `t^4`.
    pub const DCFR_PLUS: Method = Method {
        alpha: Some(1.5),
        beta: None,
        gamma: 4.0,
        floor: true,
        predictive: false,
    };
    /// Predictive CFR+ (Farina, Kroer and Sandholm 2021): regrets floored at 0, no
    /// discount, predictive regret matching, quadratic averaging.
    pub const PCFR_PLUS: Method = Method {
        alpha: None,
        beta: None,
        gamma: 2.0,
        floor: true,
        predictive: true,
    };
    /// PDCFR+ (Xu et al. 2024): PCFR+ with a discount of positive regrets, alpha 2.3 and
    /// gamma 5.
    pub const PDCFR_PLUS: Method = Method {
        alpha: Some(2.3),
        beta: None,
        gamma: 5.0,
        floor: true,
        predictive: true,
    };

    /// A rule by name, `dcfr`, `dcfr+`, `pcfr+` or `pdcfr+`, optionally followed by
    /// parameters that replace the named rule's: `dcfr+:alpha=2,gamma=3`, `pcfr+:alpha=1.5`
    /// (`alpha=none` for no discount).
    pub fn named(text: &str) -> Result<Method, String> {
        let (name, params) = match text.split_once(':') {
            Some((n, p)) => (n, Some(p)),
            None => (text, None),
        };
        let mut m = match name {
            "dcfr" => Method::DCFR,
            "dcfr+" => Method::DCFR_PLUS,
            "pcfr+" => Method::PCFR_PLUS,
            "pdcfr+" => Method::PDCFR_PLUS,
            _ => return Err(format!("unknown method {name:?}: dcfr, dcfr+, pcfr+ or pdcfr+")),
        };
        for param in params.into_iter().flat_map(|p| p.split(',')) {
            let (key, value) = param
                .split_once('=')
                .ok_or_else(|| format!("{param:?}: give a parameter as name=value"))?;
            let number = |v: &str| -> Result<Option<f64>, String> {
                if v == "none" {
                    return Ok(None);
                }
                match v.parse::<f64>() {
                    Ok(x) if x.is_finite() && x >= 0.0 => Ok(Some(x)),
                    _ => Err(format!("{key}={v:?}: a number, 0 or more, or none")),
                }
            };
            match key {
                "alpha" => m.alpha = number(value)?,
                "beta" => m.beta = number(value)?,
                "gamma" => {
                    m.gamma = number(value)?.ok_or_else(|| "gamma needs a number".to_string())?
                }
                _ => return Err(format!("unknown parameter {key:?}: alpha, beta or gamma")),
            }
        }
        Ok(m)
    }

    /// The family's name: `dcfr`, `dcfr+`, `pcfr+` or `pdcfr+` (the parameters aside).
    pub fn family(&self) -> &'static str {
        match (self.floor, self.predictive, self.alpha.is_some()) {
            (false, _, _) => "dcfr",
            (true, false, _) => "dcfr+",
            (true, true, false) => "pcfr+",
            (true, true, true) => "pdcfr+",
        }
    }

    /// What old (positive, negative) regrets are multiplied by on iteration `t` (both 1 on
    /// the first iteration). For the default this is the arithmetic the solver always did.
    fn keep(&self, iteration: u32) -> (f64, f64) {
        if iteration <= 1 {
            return (1.0, 1.0);
        }
        let s = (iteration - 1) as f64;
        let discount = |e: Option<f64>| match e {
            Some(e) => {
                let a = s.powf(e);
                a / (a + 1.0)
            }
            None => 1.0,
        };
        (discount(self.alpha), discount(self.beta))
    }
}

impl Default for Method {
    fn default() -> Method {
        Method::DCFR
    }
}

/// How the solver stores its regrets, strategy sums and predictions (A3(a) of
/// `docs/research/IDEAS.md`). The arithmetic is f64 either way; f32 halves the memory the
/// solver walks over on every iteration. F64 is the default, the solver as it always was;
/// F32 is a switch, off until judged.
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq)]
pub enum Precision {
    #[default]
    F64,
    F32,
}

impl Precision {
    pub fn named(name: &str) -> Option<Precision> {
        match name {
            "f64" => Some(Precision::F64),
            "f32" => Some(Precision::F32),
            _ => None,
        }
    }

    pub fn name(&self) -> &'static str {
        match self {
            Precision::F64 => "f64",
            Precision::F32 => "f32",
        }
    }
}

/// A number the solver stores: read as f64, written from f64.
pub trait Store: Copy + Default + Send + Sync + std::fmt::Debug + 'static {
    fn get(self) -> f64;
    fn put(x: f64) -> Self;
}

impl Store for f64 {
    #[inline(always)]
    fn get(self) -> f64 {
        self
    }
    #[inline(always)]
    fn put(x: f64) -> f64 {
        x
    }
}

impl Store for f32 {
    #[inline(always)]
    fn get(self) -> f64 {
        self as f64
    }
    #[inline(always)]
    fn put(x: f64) -> f32 {
        x as f32
    }
}

/// What the solver keeps for one decision node, all laid out `[action][combo]`, so that the
/// loops over the node's combos run over contiguous memory (and vectorize). `prediction`
/// (the last iteration's instantaneous regrets) is empty unless the method is predictive.
///
/// `matched` is the node's current strategy as last worked out by regret matching (empty at
/// a frozen node). A node's regrets and prediction change only in its own player's update,
/// and the two players' updates take turns, so the strategy the other player's update
/// matched at the node is still the current one when the node's own update comes: it is
/// read back instead of matched again (`Solver::fresh`), the same numbers to the last bit
/// for half the regret matching.
#[derive(Clone, Debug, Default)]
struct NodeData<F: Store> {
    regret: Vec<F>,
    strategy_sum: Vec<F>,
    prediction: Vec<F>,
    matched: Vec<f64>,
}

/// The current strategy at a node, `[action][combo]`: regret matching on the regrets, plus
/// the prediction for a predictive method (`prediction` empty otherwise). `totals` is work
/// space, one per combo.
fn current<F: Store>(
    regret: &[F],
    prediction: &[F],
    k: usize,
    out: &mut [f64],
    totals: &mut [f64],
) {
    if prediction.is_empty() {
        regret_match(regret, None, k, out, totals);
    } else {
        regret_match(regret, Some(prediction), k, out, totals);
    }
}

impl<F: Store> NodeData<F> {
    /// The current strategy at the node, `[action][combo]` (worked out afresh).
    fn current(&self, k: usize, out: &mut [f64], totals: &mut [f64]) {
        current(&self.regret, &self.prediction, k, out, totals);
    }
}

/// Work space for one level of the walk. `sigma` and `action_values` are `[action][combo]`.
struct Level {
    sigma: Vec<f64>,
    reach: Vec<f64>,
    action_values: Vec<f64>,
    values: Vec<f64>,
    totals: Vec<f64>,
}

fn levels(game: &Game, depth: usize) -> Vec<Level> {
    let n = game.n(0).max(game.n(1));
    let k = game
        .tree
        .nodes
        .iter()
        .map(|node| node.actions().len())
        .max()
        .unwrap_or(1);
    (0..depth)
        .map(|_| Level {
            sigma: vec![0.0; n * k],
            reach: vec![0.0; n],
            action_values: vec![0.0; n * k],
            values: vec![0.0; n],
            totals: vec![0.0; n],
        })
        .collect()
}

/// Regret matching: each action in proportion to its positive regret (plus the prediction,
/// when there is one), evenly when none is positive. `regret`, `prediction` and `out` are
/// `[action][combo]`; `totals` is work space, one per combo. Each combo's total is added up
/// over the actions in order from 0.0, as it always was, so the strategy is the same to the
/// last bit whatever the layout.
fn regret_match<F: Store>(
    regret: &[F],
    prediction: Option<&[F]>,
    k: usize,
    out: &mut [f64],
    totals: &mut [f64],
) {
    let n = regret.len() / k;
    let totals = &mut totals[..n];
    let out = &mut out[..n * k];
    totals.fill(0.0);
    for a in 0..k {
        let r = &regret[a * n..(a + 1) * n];
        let y = &mut out[a * n..(a + 1) * n];
        match prediction {
            None => {
                for ((y, x), t) in y.iter_mut().zip(r).zip(totals.iter_mut()) {
                    *y = x.get().max(0.0);
                    *t += *y;
                }
            }
            Some(m) => {
                let m = &m[a * n..(a + 1) * n];
                for (((y, x), p), t) in y.iter_mut().zip(r).zip(m).zip(totals.iter_mut()) {
                    *y = (x.get() + p.get()).max(0.0);
                    *t += *y;
                }
            }
        }
    }
    let even = 1.0 / k as f64;
    for a in 0..k {
        let y = &mut out[a * n..(a + 1) * n];
        for (y, &t) in y.iter_mut().zip(totals.iter()) {
            *y = if t > 0.0 { *y / t } else { even };
        }
    }
}

/// Regret matching over the moves that a hand has ([`Game::bar`]): what the barred ones got goes to the others in proportion, evenly if those have nothing.
fn without(barred: &[bool], k: usize, cols: &mut [f64]) {
    let n = cols.len() / k;
    for (h, row) in barred.chunks_exact(k).enumerate() {
        if !row.contains(&true) {
            continue;
        }
        let (mut sum, mut left) = (0.0, 0);
        for a in (0..k).filter(|&a| !row[a]) {
            sum += cols[a * n + h];
            left += 1;
        }
        for a in 0..k {
            cols[a * n + h] = if row[a] { 0.0 } else if sum > 1e-300 { cols[a * n + h] / sum } else { 1.0 / left as f64 };
        }
    }
}

/// `[combo][action]` to `[action][combo]` (`n` combos, `k` actions).
fn to_action_major(rows: &[f64], k: usize, out: &mut [f64]) {
    let n = rows.len() / k;
    for (h, row) in rows.chunks_exact(k).enumerate() {
        for (a, &x) in row.iter().enumerate() {
            out[a * n + h] = x;
        }
    }
}

/// `[action][combo]` to `[combo][action]`.
fn to_combo_major(cols: &[f64], k: usize, out: &mut [f64]) {
    let n = cols.len() / k;
    for (h, row) in out[..n * k].chunks_exact_mut(k).enumerate() {
        for (a, y) in row.iter_mut().enumerate() {
            *y = cols[a * n + h];
        }
    }
}

/// What is known at one chance node between the steps of a parallel update.
#[derive(Clone, Debug, Default)]
struct Dealt {
    opp_reach: Vec<f64>,
    own_reach: Vec<f64>,
    values: Vec<f64>,
}

/// What a walk does where the river is dealt.
enum Rivers<'s> {
    /// Walks the river cards one after another, there and then.
    Inline,
    /// Only notes the reaches (and updates nothing on the way back up).
    Note(&'s mut [Dealt]),
    /// Takes the values worked out since.
    Known(&'s [Dealt]),
}

/// One player's update on iteration `t`.
struct Update<'a> {
    game: &'a Game,
    player: usize,
    /// Weight of this iteration in the average strategy: `t ^ gamma`.
    weight: f64,
    /// What old positive and negative regrets are multiplied by (1 on the first iteration).
    keep_positive: f64,
    keep_negative: f64,
    /// Floor regrets at 0 after the update (the CFR+ family).
    floor: bool,
    /// Levels of work space a river branch needs.
    river_depth: usize,
    /// For each player, whether the strategy matched at every one of its nodes
    /// (`NodeData::matched`) is still its current one, to be read instead of matched again.
    fresh: [bool; 2],
}

impl Update<'_> {
    /// Walks the subtree of `id`, whose storage is `data` (`data[0]` is the node's own).
    /// Writes the value of the node for every combo of the player into `out`.
    #[allow(clippy::too_many_arguments)]
    fn walk<F: Store>(
        &self,
        id: NodeId,
        data: &mut [NodeData<F>],
        opp_reach: &[f64],
        own_reach: &[f64],
        out: &mut [f64],
        scratch: &mut [Level],
        rivers: &mut Rivers,
    ) {
        let game = self.game;
        let node = &game.tree.nodes[id];
        match &node.kind {
            NodeKind::Fold { .. } | NodeKind::Showdown => {
                game.terminal_values(node, self.player, opp_reach, out);
            }
            NodeKind::Decision {
                player,
                actions,
                children,
            } => {
                let k = actions.len();
                let (me, below) = data.split_first_mut().expect("storage for the node");
                let (level, deeper) = scratch.split_first_mut().expect("a level per depth");
                let Level {
                    sigma,
                    reach,
                    action_values,
                    values,
                    totals,
                } = level;
                let NodeData {
                    regret,
                    strategy_sum,
                    prediction,
                    matched,
                } = me;
                // `sigma` and `action_values` are `[action][combo]`
                let m = game.n(*player);
                let frozen = game.frozen_at(id);
                // `sigma` is what the node plays; at a restricted node, `free` is the part the
                // solver learns. A restricted node plays p · fixed + (1 - p) · free, the free
                // part regret matching's (L3's data-biased response): the mixture is made in
                // the level's work space, the free part is the node's matched strategy. A node
                // is frozen or restricted, never both (`Game::restrict`).
                let (sigma, free): (&[f64], Option<&[f64]>) = match frozen {
                    Some(fixed) => {
                        let sigma = &mut sigma[..m * k];
                        to_action_major(fixed, k, sigma);
                        (sigma, None)
                    }
                    None => {
                        if !self.fresh[*player] {
                            current(regret, prediction, k, matched, totals);
                            if let Some(barred) = game.barred_at(id) {
                                without(barred, k, matched);
                            }
                        }
                        match game.restricted_at(id) {
                            None => (matched, None),
                            Some((p, fixed)) => {
                                let mixture = &mut sigma[..m * k];
                                to_action_major(fixed, k, mixture);
                                for (s, &f) in mixture.iter_mut().zip(matched.iter()) {
                                    *s = p * *s + (1.0 - p) * f;
                                }
                                (mixture, Some(matched))
                            }
                        }
                    }
                };
                // where a child's subtree sits in `below`
                let slice = |child: NodeId| {
                    let start = child - id - 1;
                    start..start + game.tree.nodes[child].size
                };
                if *player == self.player {
                    let n = out.len();
                    let reach = &mut reach[..n];
                    for (a, &child) in children.iter().enumerate() {
                        let s = &sigma[a * n..(a + 1) * n];
                        for ((r, &o), &p) in reach.iter_mut().zip(own_reach).zip(s) {
                            *r = o * p;
                        }
                        let child_out = &mut action_values[a * n..(a + 1) * n];
                        self.walk(
                            child,
                            &mut below[slice(child)],
                            opp_reach,
                            reach,
                            child_out,
                            deeper,
                            rivers,
                        );
                    }
                    if matches!(rivers, Rivers::Note(_)) {
                        return; // the values aren't known yet
                    }
                    if frozen.is_some() {
                        // Part of the game: valued, never updated.
                        for h in 0..n {
                            out[h] = (0..k)
                                .map(|a| sigma[a * n + h] * action_values[a * n + h])
                                .sum();
                        }
                        return;
                    }
                    // Each combo's value, added up over the actions in order from 0.0.
                    out.fill(0.0);
                    for a in 0..k {
                        let s = &sigma[a * n..(a + 1) * n];
                        let q = &action_values[a * n..(a + 1) * n];
                        for ((v, &p), &x) in out.iter_mut().zip(s).zip(q) {
                            *v += p * x;
                        }
                    }
                    // At a restricted node the regrets are the free part's: each action's
                    // value less the free strategy's (not the mixture's, which would shift
                    // every action's regret alike, and regret matching isn't invariant to
                    // that), and the average is the free part's. The value passed up stays
                    // the mixture's, in `out`.
                    let (played, baseline): (&[f64], &[f64]) = match free {
                        Some(free) => {
                            let v_free = &mut values[..n];
                            v_free.fill(0.0);
                            for a in 0..k {
                                let f = &free[a * n..(a + 1) * n];
                                let q = &action_values[a * n..(a + 1) * n];
                                for ((v, &p), &x) in v_free.iter_mut().zip(f).zip(q) {
                                    *v += p * x;
                                }
                            }
                            (free, &*v_free)
                        }
                        None => (&*sigma, &*out),
                    };
                    // The weight of each combo's strategy in the average.
                    for (w, &o) in reach.iter_mut().zip(own_reach) {
                        *w = self.weight * o;
                    }
                    let predictive = !prediction.is_empty();
                    for a in 0..k {
                        let range = a * n..(a + 1) * n;
                        let s = &played[range.clone()];
                        let q = &action_values[range.clone()];
                        let sums = &mut strategy_sum[range.clone()];
                        let regret = &mut regret[range.clone()];
                        for (((sum, &p), &w), (r, (&x, &v))) in sums
                            .iter_mut()
                            .zip(s)
                            .zip(reach.iter())
                            .zip(regret.iter_mut().zip(q.iter().zip(baseline.iter())))
                        {
                            *sum = F::put(sum.get() + w * p);
                            let old = r.get();
                            if !self.floor {
                                // Discounted CFR: the solver as it always was.
                                let kept = old * if old > 0.0 {
                                    self.keep_positive
                                } else {
                                    self.keep_negative
                                };
                                *r = F::put(kept + (x - v));
                            } else {
                                // The CFR+ family: regrets are never negative.
                                *r = F::put((old * self.keep_positive + (x - v)).max(0.0));
                            }
                        }
                        if predictive {
                            for ((m, &x), &v) in
                                prediction[range].iter_mut().zip(q).zip(baseline.iter())
                            {
                                *m = F::put(x - v);
                            }
                        }
                    }
                } else {
                    let reach = &mut reach[..opp_reach.len()];
                    let values = &mut values[..out.len()];
                    for (a, &child) in children.iter().enumerate() {
                        let s = &sigma[a * m..(a + 1) * m];
                        for ((r, &o), &p) in reach.iter_mut().zip(opp_reach).zip(s) {
                            *r = o * p;
                        }
                        if a == 0 {
                            self.walk(
                                child,
                                &mut below[slice(child)],
                                reach,
                                own_reach,
                                out,
                                deeper,
                                rivers,
                            );
                        } else {
                            self.walk(
                                child,
                                &mut below[slice(child)],
                                reach,
                                own_reach,
                                values,
                                deeper,
                                rivers,
                            );
                            for (o, v) in out.iter_mut().zip(values.iter()) {
                                *o += v;
                            }
                        }
                    }
                }
            }
            NodeKind::Chance { children, .. } => match rivers {
                Rivers::Note(dealt) => {
                    let d = &mut dealt[game.tree.chance_index(id)];
                    d.opp_reach.clear();
                    d.opp_reach.extend_from_slice(opp_reach);
                    d.own_reach.clear();
                    d.own_reach.extend_from_slice(own_reach);
                }
                Rivers::Known(dealt) => {
                    out.copy_from_slice(&dealt[game.tree.chance_index(id)].values)
                }
                Rivers::Inline => {
                    let (_, mut below) = data.split_first_mut().expect("storage for the node");
                    let (level, deeper) = scratch.split_first_mut().expect("a level per depth");
                    let reach = &mut level.reach[..opp_reach.len()];
                    let values = &mut level.values[..out.len()];
                    out.fill(0.0);
                    for &child in children {
                        let (branch, rest) = below.split_at_mut(game.tree.nodes[child].size);
                        below = rest;
                        self.deal(child, opp_reach, reach);
                        self.walk(
                            child,
                            branch,
                            reach,
                            own_reach,
                            values,
                            deeper,
                            &mut Rivers::Inline,
                        );
                        for (o, v) in out.iter_mut().zip(values.iter()) {
                            *o += v;
                        }
                    }
                }
            },
        }
    }

    /// The opponent's reach after the river card of branch `child`: the combos that hold
    /// the card are gone, the others are weighed by the chance of the card.
    fn deal(&self, child: NodeId, opp_reach: &[f64], reach: &mut [f64]) {
        let game = self.game;
        let runout = &game.runouts[game.tree.nodes[child].runout.expect("a dealt river")];
        for ((r, o), alive) in reach
            .iter_mut()
            .zip(opp_reach)
            .zip(&runout.alive[1 - self.player])
        {
            *r = o * alive * game.chance_weight;
        }
    }

    /// Every river card in parallel: each walks its branch under every chance node, with
    /// the reaches noted there, and the values are added up card by card.
    fn rivers<F: Store>(&self, data: &mut [NodeData<F>], dealt: &mut [Dealt]) {
        let game = self.game;
        let nodes = &game.tree.nodes;
        let n = game.n(self.player);
        // Hand each river card its branches: (chance node, branch root, the branch's storage).
        let mut per_card: Vec<Vec<(usize, NodeId, &mut [NodeData<F>])>> = (0..game.runouts.len())
            .map(|_| Vec::with_capacity(dealt.len()))
            .collect();
        let mut rest = data;
        let mut at = 0;
        for (index, &chance) in game.tree.chance_nodes.iter().enumerate() {
            for &child in nodes[chance].children() {
                let size = nodes[child].size;
                let (_, tail) = std::mem::take(&mut rest).split_at_mut(child - at);
                let (branch, tail) = tail.split_at_mut(size);
                per_card[nodes[child].runout.expect("a dealt river")].push((index, child, branch));
                rest = tail;
                at = child + size;
            }
        }
        let noted: &[Dealt] = dealt;
        let values: Vec<Vec<f64>> = per_card
            .into_par_iter()
            .map_init(
                || {
                    (
                        levels(game, self.river_depth),
                        vec![0.0; game.n(1 - self.player)],
                    )
                },
                |(scratch, reach), branches| {
                    let mut values = vec![0.0; noted.len() * n];
                    for (index, child, branch) in branches {
                        let d = &noted[index];
                        let out = &mut values[index * n..(index + 1) * n];
                        self.deal(child, &d.opp_reach, reach);
                        self.walk(
                            child,
                            branch,
                            reach,
                            &d.own_reach,
                            out,
                            scratch,
                            &mut Rivers::Inline,
                        );
                    }
                    values
                },
            )
            .collect();
        for (index, d) in dealt.iter_mut().enumerate() {
            d.values.clear();
            d.values.resize(n, 0.0);
            for card in &values {
                for (o, v) in d.values.iter_mut().zip(&card[index * n..(index + 1) * n]) {
                    *o += v;
                }
            }
        }
    }
}

/// Hands tied in groups at some decision nodes: a card abstraction inside the solve (ROADMAP
/// S0.3's card-bucket error, `engine/crates/bank`). After each player's update, at each of
/// `nodes` where that player acts, every combo of a group gets the group's regrets weighted by
/// `weight`, so the combos of a group play alike there. Each group then learns as one
/// information set of the abstract game would: its regret is the weighted sum of its combos'
/// counterfactual regrets (stored as the weighted mean, which regret matching and the
/// discounts read the same way, both being unchanged by a positive scale). The counterfactual
/// values of the solver leave a combo's own range weight out, so `weight` is the range weight:
/// the chance the subgame's root deals the combo. A combo's own reach at a node is the product
/// of its own earlier strategies from the root, the same for every combo of a group at tied
/// nodes, so the average strategies of a group agree there too. Groups of one combo are left
/// as they are (a solve whose groups are all single is the untied solve, to the bit).
#[derive(Clone, Debug)]
pub struct Ties {
    /// The decision nodes where the ties hold (not frozen, not restricted).
    pub nodes: Vec<NodeId>,
    /// For each player, each combo's group, in `game.combos[player]`'s order.
    pub group: [Vec<u32>; 2],
    /// For each player, each combo's weight in its group (its range weight).
    pub weight: [Vec<f64>; 2],
}

impl Ties {
    /// The groups of `player` with two combos or more, each a list of its combos.
    fn shared(&self, player: usize) -> Vec<Vec<usize>> {
        let n = self.group[player]
            .iter()
            .copied()
            .max()
            .map_or(0, |g| g as usize + 1);
        let mut groups: Vec<Vec<usize>> = vec![Vec::new(); n];
        for (combo, &g) in self.group[player].iter().enumerate() {
            groups[g as usize].push(combo);
        }
        groups.retain(|g| g.len() > 1);
        groups
    }
}

/// Sets every combo of each group in `groups` to the group's mean of `rows` (laid out
/// `[action][combo]`, `n` combos), weighted by `weight`.
fn tie_rows<F: Store>(rows: &mut [F], n: usize, groups: &[Vec<usize>], weight: &[f64]) {
    if rows.is_empty() {
        return;
    }
    for col in rows.chunks_exact_mut(n) {
        for g in groups {
            let mut total = 0.0;
            let mut sum = 0.0;
            for &c in g {
                total += weight[c];
                sum += weight[c] * col[c].get();
            }
            if total <= 0.0 {
                continue;
            }
            let mean = F::put(sum / total);
            for &c in g {
                col[c] = mean;
            }
        }
    }
}

/// The solver's state for one spot. `iterate()` runs one iteration (both players); the
/// average strategy and its exploitability can be asked at any time.
pub struct Solver<'a, F: Store = f64> {
    game: &'a Game,
    data: Vec<NodeData<F>>,
    scratch: Vec<Level>,
    root_values: [Vec<f64>; 2],
    ones: [Vec<f64>; 2],
    dealt: Vec<Dealt>,
    depth: usize,
    pub iterations: u32,
    /// Walk the river cards of a turn spot on the current rayon pool.
    pub parallel: bool,
    method: Method,
    /// For each player, whether the strategy matched at each of its nodes
    /// (`NodeData::matched`) is its current one: true after the other player's update
    /// (which matched it everywhere and changed none of these nodes), false after the
    /// player's own (which changed them) and whenever the regrets are set some other way.
    fresh: [bool; 2],
    /// Read the strategy matched in the other player's update instead of matching it again
    /// (`fresh`). On by default; off, every node is matched on every walk, as it always
    /// was, which gives the same numbers to the last bit (the tests compare the two).
    pub reuse: bool,
    /// Hands tied in groups ([`Ties`], [`Solver::set_ties`]); none by default, and with none
    /// the solve is as it always was.
    ties: Option<(Ties, [Vec<Vec<usize>>; 2])>,
    /// The choice at the game's door ([`Game::door`]); without a door the solve is as it always was.
    at_door: Option<AtDoor>,
}

impl<'a> Solver<'a> {
    /// A solver with the default method, Discounted CFR, and f64 storage.
    pub fn new(game: &'a Game) -> Solver<'a> {
        Solver::with_method(game, Method::default())
    }

    /// A solver with the update rule `method` and f64 storage.
    pub fn with_method(game: &'a Game, method: Method) -> Solver<'a> {
        Solver::<f64>::stored(game, method)
    }
}

impl<'a, F: Store> Solver<'a, F> {
    /// A solver with the update rule `method`, storing its numbers as `F`.
    pub fn stored(game: &'a Game, method: Method) -> Solver<'a, F> {
        let data = game
            .tree
            .nodes
            .iter()
            .enumerate()
            .map(|(id, node)| match node.player() {
                Some(p) => {
                    let len = game.n(p) * node.actions().len();
                    NodeData {
                        regret: vec![F::default(); len],
                        strategy_sum: vec![F::default(); len],
                        prediction: if method.predictive {
                            vec![F::default(); len]
                        } else {
                            Vec::new()
                        },
                        matched: if game.frozen_at(id).is_none() {
                            vec![0.0; len]
                        } else {
                            Vec::new()
                        },
                    }
                }
                None => NodeData::default(),
            })
            .collect();
        let depth = game.tree.depth();
        Solver {
            game,
            data,
            scratch: levels(game, depth),
            root_values: [vec![0.0; game.n(0)], vec![0.0; game.n(1)]],
            ones: [vec![1.0; game.n(0)], vec![1.0; game.n(1)]],
            dealt: vec![Dealt::default(); game.tree.chance_nodes.len()],
            depth,
            iterations: 0,
            parallel: false,
            method,
            fresh: [false; 2],
            reuse: true,
            ties: None,
            at_door: game.door.as_ref().map(|d| AtDoor::new(d, &game.weights[d.player])),
        }
    }

    /// Ties hands in groups at some nodes ([`Ties`]) from the first iteration on. Panics after
    /// an iteration, when a group list or weight list doesn't have a combo's length, or when a
    /// node is not a decision, is frozen or is restricted.
    pub fn set_ties(&mut self, ties: Ties) {
        assert_eq!(
            self.iterations, 0,
            "ties are set before the first iteration"
        );
        for p in 0..2 {
            assert_eq!(
                ties.group[p].len(),
                self.game.n(p),
                "a group for every combo"
            );
            assert_eq!(
                ties.weight[p].len(),
                self.game.n(p),
                "a weight for every combo"
            );
        }
        for &node in &ties.nodes {
            assert!(
                self.game.tree.nodes[node].player().is_some(),
                "node {node} is not a decision"
            );
            assert!(
                self.game.frozen_at(node).is_none() && self.game.restricted_at(node).is_none(),
                "node {node} is frozen or restricted"
            );
        }
        let shared = [ties.shared(0), ties.shared(1)];
        self.ties = Some((ties, shared));
    }

    /// [`Ties`] after `player`'s update: its tied nodes' regrets (and prediction) set to
    /// their groups' means.
    fn tie(&mut self, player: usize) {
        let Some((ties, shared)) = &self.ties else {
            return;
        };
        let n = self.game.n(player);
        for &node in &ties.nodes {
            if self.game.tree.nodes[node].player() != Some(player) {
                continue;
            }
            let d = &mut self.data[node];
            tie_rows(&mut d.regret, n, &shared[player], &ties.weight[player]);
            tie_rows(&mut d.prediction, n, &shared[player], &ties.weight[player]);
        }
    }

    pub fn game(&self) -> &'a Game {
        self.game
    }

    pub fn method(&self) -> Method {
        self.method
    }

    /// One iteration: OOP's update, then IP's against OOP's new strategy.
    pub fn iterate(&mut self) {
        self.iterations += 1;
        let t = self.iterations as f64;
        let (keep_positive, keep_negative) = self.method.keep(self.iterations);
        for player in 0..2 {
            let update = Update {
                game: self.game,
                player,
                weight: t.powf(self.method.gamma),
                keep_positive,
                keep_negative,
                floor: self.method.floor,
                river_depth: self.depth, // a river branch is never deeper than the whole tree
                fresh: [false; 2],       // set by `run`
            };
            self.run(&update);
            self.tie(player);
            if let (Some(door), Some(at)) = (&self.game.door, &mut self.at_door) {
                if door.player == player {
                    let (range, values) = (&self.game.weights[player], &self.root_values[player]);
                    at.update(door, range, values, update.weight, (keep_positive, keep_negative), self.method.floor);
                }
            }
        }
    }

    /// One player's update: a walk of the whole tree (on a turn spot with `parallel`, the
    /// turn's nodes, every river card at once, then the turn's nodes again). Every node is
    /// walked, so afterwards the other player's matched strategies are all current, and the
    /// player's own, now updated, are not.
    fn run(&mut self, update: &Update) {
        let fresh = if self.reuse { self.fresh } else { [false; 2] };
        let update = &Update { fresh, ..*update };
        self.walk_all(update);
        self.fresh[1 - update.player] = true;
        self.fresh[update.player] = false;
    }

    fn walk_all(&mut self, update: &Update) {
        let game = self.game;
        let player = update.player;
        let (mut opp_reach, mut own_reach) = (&game.weights[1 - player], &self.ones[player]);
        if let (Some(door), Some(at)) = (&game.door, &self.at_door) {
            // Hands come in through the door in some iterations and not in others, so their own reach starts there.
            match door.player == player {
                true => own_reach = &at.reach,
                false => opp_reach = &at.reach,
            }
        }
        let out = &mut self.root_values[player];
        if self.parallel && !self.dealt.is_empty() {
            let mut note = Rivers::Note(&mut self.dealt);
            update.walk(
                0,
                &mut self.data,
                opp_reach,
                own_reach,
                out,
                &mut self.scratch,
                &mut note,
            );
            update.rivers(&mut self.data, &mut self.dealt);
            let mut known = Rivers::Known(&self.dealt);
            update.walk(
                0,
                &mut self.data,
                opp_reach,
                own_reach,
                out,
                &mut self.scratch,
                &mut known,
            );
        } else {
            update.walk(
                0,
                &mut self.data,
                opp_reach,
                own_reach,
                out,
                &mut self.scratch,
                &mut Rivers::Inline,
            );
        }
    }

    /// Starts the solve from a strategy σ instead of from nothing (A3(c) of
    /// `docs/research/IDEAS.md`), as Brown and Sandholm's strategy-based warm start (2016):
    /// the solver is set as if σ had been played for `warm.iterations` iterations, `T`,
    /// with the same values each time. At each node σ covers, the strategy sum is the sum
    /// of those `T` iterations' weights times the player's reach under σ times σ, and the
    /// regrets are `T` times σ's instantaneous regrets against the other player's σ
    /// (floored at 0 for the CFR+ family; a predictive method's prediction is σ's
    /// instantaneous regrets, or nothing with [`WarmRegrets::Strategy`], so that the first
    /// iteration plays σ). The nodes σ doesn't cover start from nothing (they play
    /// evenly while σ's values are worked out). The iteration count starts at `T`, so the
    /// discounts and weights carry on from there. Costs about one iteration.
    ///
    /// Panics when called after an iteration, or when a strategy doesn't fit its node.
    pub fn warm_start(&mut self, warm: &WarmStart) {
        assert_eq!(self.iterations, 0, "a warm start comes before the first iteration");
        let t = warm.iterations;
        if t == 0 {
            return;
        }
        let game = self.game;
        let nodes = &game.tree.nodes;
        // The nodes σ covers (and the solver updates): their regrets are set to σ, so that
        // regret matching plays σ while its values are worked out.
        // A restricted node is never covered: its free part starts from nothing (a warm
        // strategy is a whole strategy, not the free part of a mixture).
        let covered: Vec<bool> = (0..nodes.len())
            .map(|id| {
                nodes[id].player().is_some()
                    && game.frozen_at(id).is_none()
                    && game.restricted_at(id).is_none()
                    && warm.probs.get(id).is_some_and(|p| !p.is_empty())
            })
            .collect();
        // σ where it is known, evenly elsewhere (regrets 0): at every node, or only at one
        // player's.
        let play_sigma = |data: &mut [NodeData<F>], player: Option<usize>| {
            for (id, node) in nodes.iter().enumerate() {
                let Some(owner) = node.player() else { continue };
                if player.is_some_and(|p| p != owner) || game.frozen_at(id).is_some() {
                    continue;
                }
                let d = &mut data[id];
                d.prediction.iter_mut().for_each(|m| *m = F::default());
                if !covered[id] {
                    d.regret.iter_mut().for_each(|r| *r = F::default());
                    continue;
                }
                let p = &warm.probs[id];
                assert_eq!(
                    p.len(),
                    d.regret.len(),
                    "node {id}: a warm strategy has one row per combo and one entry per action"
                );
                let mut cols = vec![0.0; p.len()];
                to_action_major(p, node.actions().len(), &mut cols);
                for (r, &x) in d.regret.iter_mut().zip(&cols) {
                    *r = F::put(x);
                }
            }
        };
        play_sigma(&mut self.data, None);
        // The regrets are set here, not by an update: nothing matched before is current.
        self.fresh = [false; 2];
        // σ's instantaneous regrets, both players against σ: an update that keeps nothing
        // of the old regrets leaves them in the regrets, and adds the weight of `T`
        // iterations to the strategy sums. OOP's are put aside, and σ played again, while
        // IP's are worked out.
        let weight: f64 = (1..=t)
            .map(|s| (s as f64).powf(self.method.gamma))
            .sum();
        let depth = self.depth;
        let probe = |player| Update {
            game,
            player,
            weight,
            keep_positive: 0.0,
            keep_negative: 0.0,
            floor: false,
            river_depth: depth,
            fresh: [false; 2], // set by `run`
        };
        self.run(&probe(0));
        let oop: Vec<(Vec<F>, Vec<F>)> = self
            .data
            .iter()
            .zip(nodes)
            .map(|(d, node)| match node.player() {
                Some(0) => (d.regret.clone(), d.prediction.clone()),
                _ => (Vec::new(), Vec::new()),
            })
            .collect();
        play_sigma(&mut self.data, Some(0));
        self.fresh = [false; 2];
        self.run(&probe(1));
        for (id, (regret, prediction)) in oop.into_iter().enumerate() {
            if nodes[id].player() == Some(0) {
                self.data[id].regret = regret;
                self.data[id].prediction = prediction;
            }
        }
        // T times the instantaneous regrets where σ is known; nothing elsewhere.
        let scale = t as f64;
        for (id, d) in self.data.iter_mut().enumerate() {
            if nodes[id].player().is_none() || game.frozen_at(id).is_some() {
                continue;
            }
            if !warm.average {
                d.strategy_sum.iter_mut().for_each(|s| *s = F::default());
            }
            if covered[id] {
                let k = nodes[id].actions().len();
                let n = d.regret.len() / k;
                let sigma = &warm.probs[id];
                for h in 0..n {
                    let rho: f64 = (0..k).map(|a| d.regret[a * n + h].get().abs()).sum();
                    for a in 0..k {
                        let r = d.regret[a * n + h].get();
                        let s = sigma[h * k + a];
                        let x = match warm.regrets {
                            WarmRegrets::Values => scale * r,
                            WarmRegrets::Strategy(lambda) if s > 0.0 => lambda * scale * rho * s,
                            WarmRegrets::Strategy(_) => scale * r,
                            WarmRegrets::Transfer(c) => c * warm.carried[id][h * k + a],
                        };
                        d.regret[a * n + h] = F::put(if self.method.floor { x.max(0.0) } else { x });
                    }
                }
                // Played on its own, the prediction would turn the first strategy away from
                // σ: the strategy form starts it at nothing, as a cold solve does.
                if matches!(warm.regrets, WarmRegrets::Strategy(_)) {
                    d.prediction.iter_mut().for_each(|m| *m = F::default());
                }
            } else {
                d.regret.iter_mut().for_each(|r| *r = F::default());
                d.strategy_sum.iter_mut().for_each(|s| *s = F::default());
                d.prediction.iter_mut().for_each(|m| *m = F::default());
            }
        }
        self.fresh = [false; 2];
        self.iterations = if warm.count { t } else { 0 };
    }

    /// The regrets at every decision node, `[combo][action]` (empty elsewhere): what a
    /// warm start that carries them over needs ([`WarmStart::transferred`]).
    pub fn regrets(&self) -> Vec<Vec<f64>> {
        self.game
            .tree
            .nodes
            .iter()
            .zip(&self.data)
            .map(|(node, d)| {
                let k = node.actions().len();
                if node.player().is_none() || k == 0 {
                    return Vec::new();
                }
                let cols: Vec<f64> = d.regret.iter().map(|r| r.get()).collect();
                let mut out = vec![0.0; cols.len()];
                to_combo_major(&cols, k, &mut out);
                out
            })
            .collect()
    }

    /// The average strategy at every decision node. A combo that never reached a node by
    /// its own choices has no average there: it gets the current strategy.
    pub fn average(&self) -> Strategy {
        let probs = self
            .game
            .tree
            .nodes
            .iter()
            .enumerate()
            .map(|(id, node)| match node.player() {
                Some(_) => {
                    let mut out = vec![0.0; self.data[id].regret.len()];
                    self.probs(id, &mut out);
                    out
                }
                None => Vec::new(),
            })
            .collect();
        Strategy { probs }
    }

    /// The current strategy at every decision node: the last iteration's regrets, matched
    /// (frozen nodes keep their fixed strategy; a restricted node gives the mixture,
    /// `p · fixed + (1 - p) · free`).
    pub fn current(&self) -> Strategy {
        let probs = self
            .game
            .tree
            .nodes
            .iter()
            .enumerate()
            .map(|(id, node)| match node.player() {
                Some(_) => {
                    let mut out = vec![0.0; self.data[id].regret.len()];
                    match self.game.frozen_at(id) {
                        Some(fixed) => out.copy_from_slice(fixed),
                        None => {
                            let k = node.actions().len();
                            let mut cols = vec![0.0; out.len()];
                            let mut totals = vec![0.0; out.len() / k];
                            self.data[id].current(k, &mut cols, &mut totals);
                            if let Some(barred) = self.game.barred_at(id) {
                                without(barred, k, &mut cols);
                            }
                            to_combo_major(&cols, k, &mut out);
                            if let Some((p, fixed)) = self.game.restricted_at(id) {
                                mix(p, fixed, &mut out);
                            }
                        }
                    }
                    out
                }
                None => Vec::new(),
            })
            .collect();
        Strategy { probs }
    }

    /// Exploitability of the average strategy, as a share of the pot (with a rake, half its
    /// NashConv: `exploit.rs`). In a game with restricted nodes, the restricted measure: how
    /// far the solve is from the restricted game's equilibrium, the player at a restricted
    /// node best-responding only with its free part ([`restricted_exploitability_share`]).
    /// In a game with a door, how far the solve is from that game's equilibrium ([`door_share`]).
    pub fn exploitability(&self) -> f64 {
        match &self.at_door {
            Some(at) => door_share(self.game, self, &at.average(), self.parallel),
            None => convergence_share(self.game, self, self.parallel),
        }
    }

    /// What (OOP, IP) win, in chips per hand, when both play the average strategy.
    pub fn values(&self) -> [f64; 2] {
        strategy_values(self.game, self, self.parallel)
    }
}

/// `p · fixed + (1 - p) · row`, in place, for `[combo][action]` rows.
fn mix(p: f64, fixed: &[f64], rows: &mut [f64]) {
    for (y, &f) in rows.iter_mut().zip(fixed) {
        *y = p * f + (1.0 - p) * *y;
    }
}

/// The solver's convergence measure: [`exploitability_share`], or in a game with restricted
/// nodes [`restricted_exploitability_share`].
fn convergence_share<P: Policy + ?Sized>(game: &Game, policy: &P, parallel: bool) -> f64 {
    if game.has_restriction() {
        restricted_exploitability_share(game, policy, parallel)
    } else {
        exploitability_share(game, policy, parallel)
    }
}

/// The running average strategy, read straight from the solver's sums. At a restricted node
/// the free part's average, mixed with the fixed rows: the strategy the player follows in
/// the restricted game.
impl<F: Store> Policy for Solver<'_, F> {
    fn probs(&self, node: NodeId, out: &mut [f64]) {
        if let Some(fixed) = self.game.frozen_at(node) {
            out.copy_from_slice(fixed);
            return;
        }
        self.free_average(node, out);
        if let Some((p, fixed)) = self.game.restricted_at(node) {
            mix(p, fixed, out);
        }
    }
}

impl<F: Store> Solver<'_, F> {
    /// The average of the strategy the solver learns at `node` (at a restricted node, the
    /// free part's), `[combo][action]`.
    fn free_average(&self, node: NodeId, out: &mut [f64]) {
        let data = &self.data[node];
        let k = self.game.tree.nodes[node].actions().len();
        let n = data.regret.len() / k;
        let mut cols = vec![0.0; n * k];
        let mut totals = vec![0.0; n];
        data.current(k, &mut cols, &mut totals);
        // A hand that never got here plays by its regrets, and those know nothing of the moves it doesn't have.
        if let Some(barred) = self.game.barred_at(node) {
            without(barred, k, &mut cols);
        }
        to_combo_major(&cols, k, out);
        // The strategy sums, one combo's actions side by side, as they always were added up.
        let mut sum = vec![0.0; k];
        for (h, s) in out.chunks_exact_mut(k).enumerate() {
            for (a, x) in sum.iter_mut().enumerate() {
                *x = data.strategy_sum[a * n + h].get();
            }
            let total: f64 = sum.iter().sum();
            if total > 0.0 {
                for (y, x) in s.iter_mut().zip(&sum) {
                    *y = x / total;
                }
            }
        }
    }
}

/// Which strategy a solve hands back: the average over the iterations (the one CFR's
/// guarantees are about), or the last iteration's current strategy (as Pluribus plays).
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq)]
pub enum Play {
    #[default]
    Average,
    Final,
}

/// When to stop. The first of the three that is reached ends the solve; at least one
/// iteration always runs.
#[derive(Clone, Debug, PartialEq)]
pub struct SolveConfig {
    /// Stop when the average strategy's exploitability is at or under this share of the
    /// pot (0.002 is 0.2%). 0 turns the target off.
    pub target_exploitability: f64,
    pub max_iterations: Option<u32>,
    pub time_ms: Option<f64>,
    /// Threads for the river cards of a turn spot. 1 walks them one after another.
    pub threads: usize,
    /// The update rule; Discounted CFR by default.
    pub method: Method,
    /// How regrets and strategy sums are stored; f64 by default.
    pub precision: Precision,
}

impl Default for SolveConfig {
    fn default() -> SolveConfig {
        SolveConfig {
            target_exploitability: 0.002,
            max_iterations: Some(10_000),
            time_ms: None,
            threads: 1,
            method: Method::DCFR,
            precision: Precision::F64,
        }
    }
}

/// A solved spot.
#[derive(Clone, Debug)]
pub struct Solution {
    /// The average strategy (the last iteration's with [`Play::Final`]).
    pub strategy: Strategy,
    /// With [`Play::Final`]: the average strategy beside it.
    pub average: Option<Strategy>,
    pub iterations: u32,
    /// From the start of the solve to the finished strategy, the solver's own tables and
    /// every exploitability check included.
    pub elapsed_ms: f64,
    /// Exploitability of `strategy`, as a share of the pot. With a rake, half its NashConv
    /// ([`Solution::nash_conv`]): the same measure, as a zero-sum game's NashConv is twice
    /// its exploitability. In a game with restricted nodes, the restricted measure (the
    /// distance from the restricted game's equilibrium, `exploit.rs`); what an unrestricted
    /// opponent could take is [`crate::exploit::exploitability`] of `strategy`.
    pub exploitability: f64,
    /// (iteration, exploitability in percent of the pot) at every check.
    pub trace: Vec<(u32, f64)>,
    /// The exploitability is at or under the target.
    pub converged: bool,
    /// What (OOP, IP) win, in chips per hand, when both play `strategy`. They add up to the
    /// pot less the rake the strategy pays.
    pub values: [f64; 2],
}

impl Solution {
    /// NashConv of `strategy` as a share of the pot: the sum of both players' best-response
    /// gains, twice `exploitability`.
    pub fn nash_conv(&self) -> f64 {
        2.0 * self.exploitability
    }
}

/// The first iteration the exploitability is checked on, and how the gap to the next
/// check grows. A check costs about as much as an iteration.
const FIRST_CHECK: u32 = 8;

fn next_check_after(iteration: u32) -> u32 {
    iteration + (iteration / 8).max(4)
}

/// Solves a game on the current thread (and, when `config.threads` is over 1 on a turn
/// spot, on a rayon pool of that many threads).
///
/// Panics when the config sets no limit at all: the solve would never end.
pub fn solve(game: &Game, config: &SolveConfig) -> Solution {
    solve_as(game, config, Play::Average)
}

/// [`solve`], handing back the average strategy or the last iteration's. The stop is the
/// same either way (the average's exploitability against the target); the exploitability,
/// values and trace's last entry are those of the strategy handed back.
pub fn solve_as(game: &Game, config: &SolveConfig, play: Play) -> Solution {
    solve_warm(game, config, play, None)
}

/// [`solve_as`], started from `warm` when one is given ([`Solver::warm_start`], A3(c)).
/// The iterations counted (against `max_iterations`, in the trace and in the solution)
/// are the ones run, not the ones the warm start counts for; a warm solve checks its
/// exploitability after its first iteration (the warm strategy may already be close), then
/// as a cold one does. Without `warm` it is [`solve_as`] exactly.
pub fn solve_warm(
    game: &Game,
    config: &SolveConfig,
    play: Play,
    warm: Option<&WarmStart>,
) -> Solution {
    assert!(
        config.target_exploitability > 0.0
            || config.max_iterations.is_some()
            || config.time_ms.is_some(),
        "give a target exploitability, max_iterations or a time budget"
    );
    assert!(
        game.door.is_none() || (play == Play::Average && warm.is_none()),
        "a game with a door is solved from nothing, for the average strategy"
    );
    if config.threads > 1 && game.is_turn() {
        if let Ok(pool) = rayon::ThreadPoolBuilder::new()
            .num_threads(config.threads)
            .build()
        {
            return pool.install(|| solve_here(game, config, true, play, warm));
        }
    }
    solve_here(game, config, false, play, warm)
}

fn solve_here(
    game: &Game,
    config: &SolveConfig,
    parallel: bool,
    play: Play,
    warm: Option<&WarmStart>,
) -> Solution {
    match config.precision {
        Precision::F64 => solve_stored::<f64>(game, config, parallel, play, warm),
        Precision::F32 => solve_stored::<f32>(game, config, parallel, play, warm),
    }
}

fn solve_stored<F: Store>(
    game: &Game,
    config: &SolveConfig,
    parallel: bool,
    play: Play,
    warm: Option<&WarmStart>,
) -> Solution {
    let start = Instant::now();
    let ms = |since: Instant| since.elapsed().as_secs_f64() * 1000.0;
    let mut solver = Solver::<F>::stored(game, config.method);
    solver.parallel = parallel;
    let mut next_check = FIRST_CHECK;
    if let Some(w) = warm.filter(|w| w.iterations > 0) {
        solver.warm_start(w);
        next_check = 1;
    }
    // Iterations run in this solve (a cold solve's iteration count).
    let skip = solver.iterations;
    let ran = |s: &Solver<F>| s.iterations - skip;
    let target = config.target_exploitability;
    let mut trace = Vec::new();
    let mut spent_iterating = 0.0;
    let mut last: Option<f64>;
    loop {
        let t0 = Instant::now();
        solver.iterate();
        spent_iterating += ms(t0);
        last = None;
        if config.max_iterations.is_some_and(|m| ran(&solver) >= m) {
            break;
        }
        if target > 0.0 && ran(&solver) >= next_check {
            next_check = next_check_after(ran(&solver));
            let e = solver.exploitability();
            trace.push((ran(&solver), 100.0 * e));
            last = Some(e);
            if e <= target {
                break;
            }
        }
        // Another iteration, then the last check (about one more), must still fit.
        if let Some(budget) = config.time_ms {
            if ms(start) + 3.0 * spent_iterating / ran(&solver) as f64 > budget {
                break;
            }
        }
    }
    if play == Play::Final {
        let strategy = solver.current();
        let exploitability = convergence_share(game, &strategy, parallel);
        trace.push((ran(&solver), 100.0 * exploitability));
        let values = strategy_values(game, &strategy, parallel);
        return Solution {
            strategy,
            average: Some(solver.average()),
            iterations: ran(&solver),
            elapsed_ms: ms(start),
            exploitability,
            trace,
            converged: target > 0.0 && exploitability <= target,
            values,
        };
    }
    let exploitability = last.unwrap_or_else(|| {
        let e = solver.exploitability();
        trace.push((ran(&solver), 100.0 * e));
        e
    });
    let strategy = solver.average();
    let elapsed_ms = ms(start);
    Solution {
        strategy,
        average: None,
        iterations: ran(&solver),
        elapsed_ms,
        exploitability,
        trace,
        converged: target > 0.0 && exploitability <= target,
        values: solver.values(),
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::game::tests::wide_spot;
    use crate::tree::Action;

    #[test]
    fn methods_are_read_by_name_with_their_parameters() {
        assert_eq!(Method::named("dcfr"), Ok(Method::DCFR));
        assert_eq!(Method::default(), Method::DCFR);
        assert_eq!(Method::named("dcfr+"), Ok(Method::DCFR_PLUS));
        assert_eq!(Method::named("pcfr+"), Ok(Method::PCFR_PLUS));
        assert_eq!(Method::named("pdcfr+"), Ok(Method::PDCFR_PLUS));
        let m = Method::named("dcfr+:alpha=2,gamma=3").unwrap();
        assert_eq!((m.alpha, m.gamma, m.floor), (Some(2.0), 3.0, true));
        assert_eq!(Method::named("pdcfr+:alpha=none").unwrap().family(), "pcfr+");
        assert_eq!(Method::named("pcfr+:alpha=1").unwrap().family(), "pdcfr+");
        for (m, family) in [
            (Method::DCFR, "dcfr"),
            (Method::DCFR_PLUS, "dcfr+"),
            (Method::PCFR_PLUS, "pcfr+"),
            (Method::PDCFR_PLUS, "pdcfr+"),
        ] {
            assert_eq!(m.family(), family);
        }
        for bad in ["cfr", "dcfr+:alpha", "dcfr:gamma=none", "dcfr:alpha=-1", "dcfr:delta=1"] {
            assert!(Method::named(bad).is_err(), "{bad}");
        }
    }

    /// The default's discounts are the arithmetic the solver always did.
    #[test]
    fn the_default_discounts_are_the_old_ones_bit_for_bit() {
        for iteration in 1..=20_000u32 {
            let t = iteration as f64;
            let old = if iteration > 1 {
                let (a, b) = ((t - 1.0).powf(DCFR_ALPHA), (t - 1.0).powf(DCFR_BETA));
                (a / (a + 1.0), b / (b + 1.0))
            } else {
                (1.0, 1.0)
            };
            let new = Method::DCFR.keep(iteration);
            assert_eq!(old.0.to_bits(), new.0.to_bits(), "{iteration}");
            assert_eq!(old.1.to_bits(), new.1.to_bits(), "{iteration}");
        }
        assert_eq!(Method::PCFR_PLUS.keep(50), (1.0, 1.0));
    }

    /// The CFR+ family never holds a negative regret, plain DCFR does; a predictive rule
    /// keeps the last iteration's instantaneous regrets and plays on them.
    #[test]
    fn floored_rules_hold_no_negative_regret_and_predictive_ones_play_on_the_prediction() {
        for street in ["river", "turn"] {
            let game = Game::new(wide_spot(street)).unwrap();
            for method in [
                Method::DCFR,
                Method::DCFR_PLUS,
                Method::PCFR_PLUS,
                Method::PDCFR_PLUS,
            ] {
                let mut solver = Solver::with_method(&game, method);
                for _ in 0..12 {
                    solver.iterate();
                }
                let regrets = solver.data.iter().flat_map(|d| d.regret.iter());
                let negative = regrets.filter(|&&r| r < 0.0).count();
                assert_eq!(negative == 0, method.floor, "{street} {method:?}");
                let predicted = solver
                    .data
                    .iter()
                    .filter(|d| !d.regret.is_empty())
                    .all(|d| d.prediction.len() == d.regret.len());
                assert_eq!(predicted, method.predictive, "{street} {method:?}");
                // the current strategy is regret matching on regret + prediction
                let current = solver.current();
                for (id, node) in game.tree.nodes.iter().enumerate() {
                    let Some(_) = node.player() else { continue };
                    let d = &solver.data[id];
                    let k = node.actions().len();
                    let mut cols = vec![0.0; d.regret.len()];
                    let mut totals = vec![0.0; d.regret.len() / k];
                    if method.predictive {
                        let sum: Vec<f64> =
                            d.regret.iter().zip(&d.prediction).map(|(r, m)| r + m).collect();
                        regret_match(&sum, None, k, &mut cols, &mut totals);
                    } else {
                        regret_match(&d.regret, None, k, &mut cols, &mut totals);
                    }
                    let mut want = vec![0.0; d.regret.len()];
                    to_combo_major(&cols, k, &mut want);
                    assert_eq!(current.probs[id], want, "{street} {method:?}");
                }
                // and the exploitability falls
                let early = solver.exploitability();
                for _ in 0..100 {
                    solver.iterate();
                }
                assert!(solver.exploitability() < early, "{street} {method:?}");
            }
        }
    }

    fn config(target: f64) -> SolveConfig {
        SolveConfig {
            target_exploitability: target,
            max_iterations: Some(2_000),
            ..SolveConfig::default()
        }
    }

    /// A warm start counting for 0 iterations, or none, is the cold solve to the last bit.
    #[test]
    fn a_warm_start_of_no_iterations_is_the_cold_solve() {
        let game = Game::new(wide_spot("river")).unwrap();
        let cold = solve(&game, &config(0.005));
        let some = solve(&game, &config(0.02));
        let zero = WarmStart::mapped(&game, &some.strategy, &game, 0);
        for warm in [None, Some(&zero)] {
            let s = solve_warm(&game, &config(0.005), Play::Average, warm);
            assert_eq!(s.iterations, cold.iterations);
            assert_eq!(s.trace, cold.trace);
            assert_eq!(s.strategy.probs, cold.strategy.probs);
        }
    }

    /// Carried over to the same game, a strategy is itself. Brown and Sandholm's warm start
    /// sets the average to it and the iteration count to `T`; the default one plays it
    /// (regret matching gives it back) and starts the count at 0. Neither leaves a
    /// negative regret for the CFR+ family.
    #[test]
    fn a_warm_start_plays_or_averages_its_strategy() {
        for street in ["river", "turn"] {
            let game = Game::new(wide_spot(street)).unwrap();
            let some = solve(&game, &config(0.01));
            let warm = WarmStart::mapped(&game, &some.strategy, &game, 25);
            for (id, node) in game.tree.nodes.iter().enumerate() {
                match node.player() {
                    Some(_) => assert_eq!(warm.probs[id], some.strategy.probs[id], "{street} {id}"),
                    None => assert!(warm.probs[id].is_empty()),
                }
            }
            let brown = WarmStart {
                regrets: WarmRegrets::Values,
                average: true,
                count: true,
                ..warm.clone()
            };
            let k = game.tree.nodes[0].actions().len();
            for method in [Method::DCFR, Method::DCFR_PLUS, Method::PCFR_PLUS] {
                let mut solver = Solver::with_method(&game, method);
                solver.warm_start(&brown);
                assert_eq!(solver.iterations, 25);
                let average = solver.average();
                for (a, b) in average.probs[0].iter().zip(&some.strategy.probs[0]) {
                    assert!((a - b).abs() < 1e-12, "{street} {method:?}: {a} {b}");
                }
                let floored = |s: &Solver| s.data.iter().all(|d| d.regret.iter().all(|&r| r >= 0.0));
                assert!(!method.floor || floored(&solver), "{street} {method:?}");

                let mut solver = Solver::with_method(&game, method);
                solver.warm_start(&warm);
                assert_eq!(solver.iterations, 0);
                let current = solver.current();
                let rows = current.probs[0].chunks_exact(k).zip(some.strategy.probs[0].chunks_exact(k));
                for (now, sigma) in rows {
                    if sigma.iter().all(|&p| p > 0.0) {
                        let even = now.iter().all(|&p| p == 1.0 / k as f64);
                        let same = now.iter().zip(sigma).all(|(a, b)| (a - b).abs() < 1e-9);
                        assert!(same || even, "{street} {method:?}: {now:?} {sigma:?}");
                    }
                }
                assert!(!method.floor || floored(&solver), "{street} {method:?}");
            }
        }
    }

    /// Started from a good strategy of the same game, a solve to a target takes fewer
    /// iterations than a cold one, and gets there.
    #[test]
    fn a_warm_start_from_a_good_strategy_needs_fewer_iterations() {
        for street in ["river", "turn"] {
            let game = Game::new(wide_spot(street)).unwrap();
            let before = solve(&game, &config(0.003));
            let warm = WarmStart::mapped(&game, &before.strategy, &game, before.iterations);
            for precision in [Precision::F64, Precision::F32] {
                let c = SolveConfig { precision, ..config(0.002) };
                let cold = solve(&game, &c);
                let hot = solve_warm(&game, &c, Play::Average, Some(&warm));
                assert!(hot.converged && cold.converged, "{street}");
                assert!(
                    hot.iterations < cold.iterations,
                    "{street} {precision:?}: warm {} cold {}",
                    hot.iterations,
                    cold.iterations
                );
            }
        }
    }

    /// Nodes below an action the strategy doesn't have start from nothing, and the action
    /// itself starts at 0.
    #[test]
    fn a_warm_start_maps_nodes_by_their_actions() {
        let mut small = wide_spot("river");
        small.sizes[crate::spot::IP].bets = vec![0.75];
        let from = Game::new(small).unwrap();
        let game = Game::new(wide_spot("river")).unwrap();
        let s = solve(&from, &config(0.01));
        let warm = WarmStart::mapped(&from, &s.strategy, &game, 10);
        let mut cold = 0;
        for (id, node) in game.tree.nodes.iter().enumerate() {
            if node.player().is_none() {
                continue;
            }
            let below_new_bet = node.key.split(' ').nth(1) == Some("b50");
            assert_eq!(warm.probs[id].is_empty(), below_new_bet, "{}", node.key);
            cold += below_new_bet as usize;
            if node.key == "x" {
                // IP after a check: check, bet 50 (new: 0), all in
                let k = node.actions().len();
                let b = node.actions().iter().position(|a| *a == Action::Bet(50.0)).unwrap();
                assert!(warm.probs[id].chunks_exact(k).all(|row| row[b] == 0.0));
            }
        }
        assert!(cold > 0);
        let hot = solve_warm(&game, &config(0.002), Play::Average, Some(&warm));
        assert!(hot.converged);
    }

    /// `street`'s wide spot with two nodes frozen at a fixed mixed strategy, as the search
    /// freezes the actions already played: OOP's first decision and IP's first one below it.
    fn frozen_wide(street: &str) -> Game {
        let mut game = Game::new(wide_spot(street)).unwrap();
        let ip = (1..game.tree.nodes.len())
            .find(|&id| game.tree.nodes[id].player() == Some(1))
            .unwrap();
        for (seed, id) in [(7, 0), (8, ip)] {
            let node = &game.tree.nodes[id];
            let (n, k) = (game.n(node.player().unwrap()), node.actions().len());
            let raw = crate::game::tests::fake_reach(n * k, seed);
            let mut probs = vec![0.0; n * k];
            for (row, r) in probs.chunks_exact_mut(k).zip(raw.chunks_exact(k)) {
                let total: f64 = r.iter().map(|x| x + 0.1).sum();
                for (y, x) in row.iter_mut().zip(r) {
                    *y = (x + 0.1) / total;
                }
            }
            game.freeze(id, probs);
        }
        game
    }

    /// Everything a solver holds and hands back after 30 iterations, as bits: an
    /// exploitability check after every 5th (as a solve checks along the way), then every
    /// regret, strategy sum and prediction, the current and average strategies, the regrets
    /// handed out for a warm start, the values and the last root values. `before` runs
    /// before each iteration.
    fn state_bits<F: Store>(
        game: &Game,
        method: Method,
        parallel: bool,
        warm: Option<&WarmStart>,
        mut before: impl FnMut(&mut Solver<'_, F>, u32),
    ) -> Vec<u64> {
        let mut s = Solver::<F>::stored(game, method);
        s.parallel = parallel;
        if let Some(w) = warm {
            s.warm_start(w);
        }
        let mut bits = Vec::new();
        for i in 0..30 {
            before(&mut s, i);
            s.iterate();
            if i % 5 == 4 {
                bits.push(s.exploitability().to_bits());
            }
        }
        for d in &s.data {
            for v in [&d.regret, &d.strategy_sum, &d.prediction] {
                bits.extend(v.iter().map(|x| x.get().to_bits()));
            }
        }
        for strategy in [s.current(), s.average()] {
            bits.extend(strategy.probs.iter().flatten().map(|x| x.to_bits()));
        }
        bits.extend(s.regrets().iter().flatten().map(|x| x.to_bits()));
        bits.extend(s.values().iter().map(|x| x.to_bits()));
        bits.extend(s.root_values.iter().flatten().map(|x| x.to_bits()));
        bits.push(s.iterations as u64);
        bits
    }

    /// FNV-1a over the bits.
    fn fnv(bits: &[u64]) -> u64 {
        let mut h: u64 = 0xcbf2_9ce4_8422_2325;
        for b in bits.iter().flat_map(|x| x.to_le_bytes()) {
            h ^= b as u64;
            h = h.wrapping_mul(0x100_0000_01b3);
        }
        h
    }

    /// Calls `f` with each solve the tests below compare (a name, the game, the method,
    /// f32 storage or not, the turn's river cards walked in parallel or not, the warm start):
    /// the river and turn wide spots, plain and with frozen nodes; each update rule; f64 and
    /// f32 storage; and a warm start of each kind.
    fn each_solve(mut f: impl FnMut(&str, &Game, Method, bool, bool, Option<&WarmStart>)) {
        for street in ["river", "turn"] {
            for frozen in [false, true] {
                let game = if frozen {
                    frozen_wide(street)
                } else {
                    Game::new(wide_spot(street)).unwrap()
                };
                let some = solve(&game, &config(0.05));
                let mut first = Solver::new(&game);
                for _ in 0..6 {
                    first.iterate();
                }
                let mapped = WarmStart::mapped(&game, &some.strategy, &game, 12);
                let brown = WarmStart {
                    regrets: WarmRegrets::Values,
                    average: true,
                    count: true,
                    ..mapped.clone()
                };
                let regrets = first.regrets();
                let transfer =
                    WarmStart::transferred(&game, &some.strategy, &regrets, &game, 12, 0.5);
                let parallels: &[bool] = if street == "turn" {
                    &[false, true]
                } else {
                    &[false]
                };
                for &parallel in parallels {
                    let cases: [(&str, Method, bool, Option<&WarmStart>); 6] = [
                        ("dcfr f64", Method::DCFR, false, None),
                        ("pdcfr+ f32", Method::PDCFR_PLUS, true, None),
                        ("dcfr+ f64", Method::DCFR_PLUS, false, None),
                        ("pcfr+ f64 mapped", Method::PCFR_PLUS, false, Some(&mapped)),
                        ("dcfr f64 brown", Method::DCFR, false, Some(&brown)),
                        (
                            "dcfr+ f32 transfer",
                            Method::DCFR_PLUS,
                            true,
                            Some(&transfer),
                        ),
                    ];
                    for (what, method, f32, warm) in cases {
                        let name = format!("{street} frozen={frozen} parallel={parallel} {what}");
                        f(&name, &game, method, f32, parallel, warm);
                    }
                }
            }
        }
    }

    /// The solves `each_solve` names, fingerprinted (`state_bits`, `fnv`) with the solver as
    /// it was before it kept the matched strategy between the players' updates
    /// (`Solver::reuse`): the same to the last bit now. Checked on x86-64 Linux, where the
    /// fingerprints were taken (and CI runs): `powf`, in the discounts and the weights, comes
    /// from the platform's maths library.
    #[test]
    #[cfg(all(target_arch = "x86_64", target_os = "linux"))]
    fn the_solver_gives_the_numbers_it_gave_before_it_kept_the_matched_strategy() {
        let before: [(&str, u64); 36] = [
            (
                "river frozen=false parallel=false dcfr f64",
                0xeabfb627935b6d96,
            ),
            (
                "river frozen=false parallel=false pdcfr+ f32",
                0x2313e39b30056ae6,
            ),
            (
                "river frozen=false parallel=false dcfr+ f64",
                0xcd25309bc9057df8,
            ),
            (
                "river frozen=false parallel=false pcfr+ f64 mapped",
                0x3811a4c1477941ca,
            ),
            (
                "river frozen=false parallel=false dcfr f64 brown",
                0xdf5d67dbc149df9d,
            ),
            (
                "river frozen=false parallel=false dcfr+ f32 transfer",
                0xbffbfc33c50fcac9,
            ),
            (
                "river frozen=true parallel=false dcfr f64",
                0x38ab773357eae5c0,
            ),
            (
                "river frozen=true parallel=false pdcfr+ f32",
                0xe202a1e31608207d,
            ),
            (
                "river frozen=true parallel=false dcfr+ f64",
                0x4f788fb2beb7112a,
            ),
            (
                "river frozen=true parallel=false pcfr+ f64 mapped",
                0x54d617c2d99f18e4,
            ),
            (
                "river frozen=true parallel=false dcfr f64 brown",
                0x8417791b9cf9831a,
            ),
            (
                "river frozen=true parallel=false dcfr+ f32 transfer",
                0xf96efb7c77f50da0,
            ),
            (
                "turn frozen=false parallel=false dcfr f64",
                0xbba1f754204c314e,
            ),
            (
                "turn frozen=false parallel=false pdcfr+ f32",
                0x33a3f291b41bdd35,
            ),
            (
                "turn frozen=false parallel=false dcfr+ f64",
                0xc3ffb5a52c7edc2c,
            ),
            (
                "turn frozen=false parallel=false pcfr+ f64 mapped",
                0xba19749b4c528086,
            ),
            (
                "turn frozen=false parallel=false dcfr f64 brown",
                0xa387ac5a3ff4440c,
            ),
            (
                "turn frozen=false parallel=false dcfr+ f32 transfer",
                0xf1c1fc63d4888a3b,
            ),
            (
                "turn frozen=false parallel=true dcfr f64",
                0xbba1f754204c314e,
            ),
            (
                "turn frozen=false parallel=true pdcfr+ f32",
                0x33a3f291b41bdd35,
            ),
            (
                "turn frozen=false parallel=true dcfr+ f64",
                0xc3ffb5a52c7edc2c,
            ),
            (
                "turn frozen=false parallel=true pcfr+ f64 mapped",
                0xba19749b4c528086,
            ),
            (
                "turn frozen=false parallel=true dcfr f64 brown",
                0xa387ac5a3ff4440c,
            ),
            (
                "turn frozen=false parallel=true dcfr+ f32 transfer",
                0xf1c1fc63d4888a3b,
            ),
            (
                "turn frozen=true parallel=false dcfr f64",
                0xe67928a6a008cf97,
            ),
            (
                "turn frozen=true parallel=false pdcfr+ f32",
                0xf21214f78cf9916e,
            ),
            (
                "turn frozen=true parallel=false dcfr+ f64",
                0x1937191d47868be9,
            ),
            (
                "turn frozen=true parallel=false pcfr+ f64 mapped",
                0xe5d3aa1c94c7e88a,
            ),
            (
                "turn frozen=true parallel=false dcfr f64 brown",
                0xb52a38ffcf934742,
            ),
            (
                "turn frozen=true parallel=false dcfr+ f32 transfer",
                0xde74ccf11a16c8ff,
            ),
            (
                "turn frozen=true parallel=true dcfr f64",
                0xe67928a6a008cf97,
            ),
            (
                "turn frozen=true parallel=true pdcfr+ f32",
                0xf21214f78cf9916e,
            ),
            (
                "turn frozen=true parallel=true dcfr+ f64",
                0x1937191d47868be9,
            ),
            (
                "turn frozen=true parallel=true pcfr+ f64 mapped",
                0xe5d3aa1c94c7e88a,
            ),
            (
                "turn frozen=true parallel=true dcfr f64 brown",
                0xb52a38ffcf934742,
            ),
            (
                "turn frozen=true parallel=true dcfr+ f32 transfer",
                0xde74ccf11a16c8ff,
            ),
        ];
        let mut i = 0;
        each_solve(|name, game, method, f32, parallel, warm| {
            let bits = if f32 {
                state_bits::<f32>(game, method, parallel, warm, |_, _| {})
            } else {
                state_bits::<f64>(game, method, parallel, warm, |_, _| {})
            };
            assert_eq!((name, fnv(&bits)), before[i]);
            i += 1;
        });
        assert_eq!(i, before.len());
    }

    /// Reading back the strategy matched in the other player's update (`Solver::reuse`, on
    /// by default) gives what matching it again gives, to the last bit, in every solve
    /// `each_solve` names; so does turning it off and on between iterations. And it is
    /// read: a matched strategy spoiled between iterations changes the next one only with
    /// it on.
    #[test]
    fn reading_back_the_matched_strategy_changes_no_bit() {
        fn compare<F: Store>(
            name: &str,
            game: &Game,
            method: Method,
            parallel: bool,
            warm: Option<&WarmStart>,
        ) {
            let on = state_bits::<F>(game, method, parallel, warm, |_, _| {});
            let off = state_bits::<F>(game, method, parallel, warm, |s, _| s.reuse = false);
            let mixed = state_bits::<F>(game, method, parallel, warm, |s, i| s.reuse = i % 3 != 1);
            assert!(on == off, "{name}: on and off differ");
            assert!(on == mixed, "{name}: on and on-and-off differ");
        }
        each_solve(|name, game, method, f32, parallel, warm| {
            if f32 {
                compare::<f32>(name, game, method, parallel, warm);
            } else {
                compare::<f64>(name, game, method, parallel, warm);
            }
        });

        let game = Game::new(wide_spot("river")).unwrap();
        let after_two = |reuse: bool, spoil: bool| {
            let mut s = Solver::new(&game);
            s.reuse = reuse;
            s.iterate();
            // after IP's update, OOP's matched strategies are current, IP's are not
            assert_eq!(s.fresh, [true, false]);
            if spoil {
                s.data[0].matched.fill(0.5);
            }
            s.iterate();
            s.regrets()
        };
        assert_eq!(after_two(false, true), after_two(false, false));
        assert_eq!(after_two(true, false), after_two(false, false));
        assert_ne!(after_two(true, true), after_two(false, false));
    }

    /// The same in a game with restricted nodes (L3), where the matched strategy is a
    /// restricted node's free part and the node plays its mixture with the fixed rows: IP
    /// restricted at every node, on the river and the turn (its river cards in parallel
    /// too), alone and with OOP's first decision frozen, for a plain and a predictive method.
    #[test]
    fn reading_back_the_matched_strategy_changes_no_bit_in_a_restricted_game() {
        fn compare<F: Store>(name: &str, game: &Game, method: Method, parallel: bool) {
            let on = state_bits::<F>(game, method, parallel, None, |_, _| {});
            let off = state_bits::<F>(game, method, parallel, None, |s, _| s.reuse = false);
            let mixed = state_bits::<F>(game, method, parallel, None, |s, i| s.reuse = i % 3 != 1);
            assert!(on == off, "{name}: on and off differ");
            assert!(on == mixed, "{name}: on and on-and-off differ");
        }
        for street in ["river", "turn"] {
            for frozen in [false, true] {
                let mut game = super::restriction::restricted(street, 1, 0.6);
                assert!(game.has_restriction());
                if frozen {
                    let rows = super::restriction::model_rows(&game, 0);
                    game.freeze(0, rows);
                }
                let parallels: &[bool] = if street == "turn" {
                    &[false, true]
                } else {
                    &[false]
                };
                for &parallel in parallels {
                    let name = format!("{street} frozen={frozen} parallel={parallel}");
                    compare::<f64>(&format!("{name} dcfr f64"), &game, Method::DCFR, parallel);
                    compare::<f32>(
                        &format!("{name} pdcfr+ f32"),
                        &game,
                        Method::PDCFR_PLUS,
                        parallel,
                    );
                }
            }
        }
    }
}

/// L3's restriction (`docs/research/runs/l3/DESIGN.md`, 5.3 and the tests table) on the river
/// and the turn. The algorithm itself is checked on Leduc against the explicit chance-node
/// construction (`toygames/tests/restricted.rs`).
#[cfg(test)]
mod restriction {
    use super::*;
    use crate::exploit::{
        best_response_value, exploitability_share, restricted_best_response_value, strategy_value,
    };
    use crate::game::tests::wide_spot;
    use crate::spot::{IP, OOP};

    fn config(target: f64) -> SolveConfig {
        SolveConfig {
            target_exploitability: target,
            max_iterations: Some(3_000),
            ..SolveConfig::default()
        }
    }

    /// A model's uneven `[combo][action]` rows at `node`, some entries 0.
    pub(super) fn model_rows(game: &Game, node: NodeId) -> Vec<f64> {
        let n = &game.tree.nodes[node];
        let k = n.actions().len();
        let m = game.n(n.player().unwrap());
        let mut rows = vec![0.0; m * k];
        for (h, row) in rows.chunks_exact_mut(k).enumerate() {
            let mut z = (node as u64) << 32 ^ h as u64;
            z = (z ^ (z >> 30)).wrapping_mul(0xBF58_476D_1CE4_E5B9);
            z = (z ^ (z >> 27)).wrapping_mul(0x94D0_49BB_1331_11EB);
            for (a, x) in row.iter_mut().enumerate() {
                *x = ((z >> (4 * a)) & 7) as f64;
            }
            let total: f64 = row.iter().sum();
            if total > 0.0 {
                row.iter_mut().for_each(|x| *x /= total);
            } else {
                row.fill(1.0 / k as f64);
            }
        }
        rows
    }

    /// `player`'s decision nodes.
    fn nodes_of(game: &Game, player: usize) -> Vec<NodeId> {
        (0..game.tree.nodes.len())
            .filter(|&id| game.tree.nodes[id].player() == Some(player))
            .collect()
    }

    /// The game with every one of `player`'s nodes restricted to the model at `p`.
    pub(super) fn restricted(street: &str, player: usize, p: f64) -> Game {
        let mut game = Game::new(wide_spot(street)).unwrap();
        for id in nodes_of(&game, player) {
            let rows = model_rows(&game, id);
            game.restrict(id, p, rows);
        }
        game
    }

    /// The game with every one of `player`'s nodes frozen to the model: the model as part
    /// of the game, to value a strategy against it.
    fn against_model(street: &str, player: usize) -> Game {
        let mut game = Game::new(wide_spot(street)).unwrap();
        for id in nodes_of(&game, player) {
            let rows = model_rows(&game, id);
            game.freeze(id, rows);
        }
        game
    }

    /// p = 0 leaves a node unrestricted, and the solve is the old one to the last bit, on
    /// the river and on the turn (its river cards in parallel too).
    #[test]
    fn a_restriction_at_p_zero_is_the_old_solve_bit_for_bit() {
        for (street, threads) in [("river", 1), ("turn", 1), ("turn", 3)] {
            let plain = Game::new(wide_spot(street)).unwrap();
            let zero = restricted(street, IP, 0.0);
            assert!(!zero.has_restriction());
            let c = SolveConfig {
                threads,
                ..config(0.01)
            };
            let a = solve(&plain, &c);
            let b = solve(&zero, &c);
            assert_eq!(a.iterations, b.iterations, "{street}");
            assert_eq!(a.strategy, b.strategy, "{street}");
            assert_eq!(a.trace, b.trace, "{street}");
            assert_eq!(a.values, b.values, "{street}");
        }
    }

    /// The game in which each of `player`'s hands lacks the moves that the model makes with it less often than `least`; its likeliest move stays.
    fn barred(street: &str, player: usize, least: f64) -> Game {
        let mut game = Game::new(wide_spot(street)).unwrap();
        for id in nodes_of(&game, player) {
            let k = game.tree.nodes[id].actions().len();
            let gone = |row: &[f64]| {
                let top = row.iter().copied().fold(0.0, f64::max);
                row.iter().map(|&x| x < least && x < top).collect::<Vec<bool>>()
            };
            let rows = model_rows(&game, id).chunks_exact(k).flat_map(gone).collect();
            game.bar(id, rows);
        }
        game
    }

    /// Nothing barred is the old solve to the last bit. Barred moves aren't played (but for the first, even round), the solve converges for a player who has to
    /// do without them, and somebody who knows the finished play wins less from it than from the free solve with the same moves cut out afterwards.
    #[test]
    fn moves_that_a_hand_does_not_have() {
        for (street, threads) in [("river", 1), ("turn", 3)] {
            let c = SolveConfig { threads, ..config(0.002) };
            let plain = Game::new(wide_spot(street)).unwrap();
            let free = solve(&plain, &c);
            let none = solve(&barred(street, IP, 0.0), &c);
            assert_eq!((free.iterations, &free.strategy, &free.values), (none.iterations, &none.strategy, &none.values), "{street}");

            let game = barred(street, IP, 0.2);
            let s = solve(&game, &c);
            assert!(s.converged && s.exploitability <= 0.002, "{street}: {} after {}", s.exploitability, s.iterations);
            let (mut cut, mut inside, mut gone, mut most) = (free.strategy.clone(), s.strategy.clone(), 0, 0.0f64);
            for id in nodes_of(&game, IP) {
                let (k, bars) = (game.tree.nodes[id].actions().len(), game.barred_at(id).unwrap());
                gone += bars.iter().filter(|&&b| b).count();
                most = s.strategy.probs[id].iter().zip(bars).filter(|x| *x.1).map(|x| *x.0).fold(most, f64::max);
                for play in [&mut cut, &mut inside] {
                    for (row, bars) in play.probs[id].chunks_exact_mut(k).zip(bars.chunks_exact(k)) {
                        let left: f64 = row.iter().zip(bars).filter(|x| !x.1).map(|x| *x.0).sum();
                        let open = bars.iter().filter(|&&b| !b).count() as f64;
                        row.iter_mut().zip(bars).for_each(|(x, &b)| *x = if b { 0.0 } else if left > 1e-9 { *x / left } else { 1.0 / open });
                    }
                }
            }
            assert!(gone > 100 && most < 0.01, "{street}: {gone} moves barred, one of them played with {most}");
            // In shares of the pot, what OOP wins who knows IP's play.
            let taken = |play| best_response_value(&plain, play, OOP, false) / plain.spot.pot;
            let (cut, inside) = (taken(&cut), taken(&inside));
            println!("{street}: {gone} moves barred; who knows the play wins {cut:.4} of the pot from the cut one, {inside:.4} from the one solved without them");
            assert!(inside < cut - 0.002, "{street}: {inside} and {cut}");
        }
    }

    #[test]
    #[should_panic(expected = "a hand without a move")]
    fn every_hand_keeps_a_move() {
        let mut game = Game::new(wide_spot("river")).unwrap();
        let id = nodes_of(&game, IP)[0];
        let n = model_rows(&game, id).len();
        game.bar(id, vec![true; n]);
    }

    /// Without restrictions the restricted measures are the plain ones.
    #[test]
    fn the_restricted_measures_without_restrictions_are_the_plain_ones() {
        let game = Game::new(wide_spot("river")).unwrap();
        let s = solve(&game, &config(0.02));
        assert_eq!(
            restricted_exploitability_share(&game, &s.strategy, false),
            exploitability_share(&game, &s.strategy, false)
        );
        for player in [OOP, IP] {
            assert_eq!(
                restricted_best_response_value(&game, &s.strategy, player, false),
                best_response_value(&game, &s.strategy, player, false)
            );
        }
    }

    /// A restricted solve converges in the restricted game: the restricted measure reaches
    /// the target, on the river and the turn, the restricted player's strategy is the
    /// mixture, and an unrestricted opponent would take more.
    #[test]
    fn a_restricted_solve_converges_in_the_restricted_game() {
        for (street, threads) in [("river", 1), ("turn", 3)] {
            let game = restricted(street, IP, 0.5);
            let target = 0.003;
            let s = solve(
                &game,
                &SolveConfig {
                    threads,
                    ..config(target)
                },
            );
            assert!(
                s.converged,
                "{street}: {} after {}",
                s.exploitability, s.iterations
            );
            assert!(s.exploitability <= target);
            assert_eq!(
                s.exploitability,
                restricted_exploitability_share(&game, &s.strategy, threads > 1)
            );
            // IP's rows are half the model's at least.
            for id in nodes_of(&game, IP) {
                let (p, fixed) = game.restricted_at(id).unwrap();
                assert!(s.strategy.probs[id]
                    .iter()
                    .zip(fixed)
                    .all(|(&x, &f)| x >= p * f - 1e-12));
            }
            let honest = exploitability_share(&game, &s.strategy, threads > 1);
            assert!(
                honest > s.exploitability + 0.01,
                "{street}: honest {honest}"
            );
        }
    }

    /// At p = 1 on all of IP's nodes, OOP's solve is a best response to the model: its value
    /// against the model is within the target of a direct best response's.
    #[test]
    fn at_p_one_our_strategy_is_a_best_response_to_the_model() {
        for street in ["river", "turn"] {
            let game = restricted(street, IP, 1.0);
            let target = 0.001;
            let s = solve(&game, &config(target));
            assert!(s.converged, "{street}");
            // IP's rows are the model's exactly.
            for id in nodes_of(&game, IP) {
                assert_eq!(s.strategy.probs[id], model_rows(&game, id));
            }
            let model = against_model(street, IP);
            let ours = strategy_value(&model, &s.strategy, OOP, false);
            let best = best_response_value(&model, &s.strategy, OOP, false);
            let pot = game.spot.pot;
            assert!(best >= ours - 1e-9);
            // the restricted measure is half OOP's shortfall from a best response
            assert!(
                best - ours <= 2.0 * target * pot + 1e-9,
                "{street}: {ours} against {best}"
            );
            assert!(
                ((best - ours) / 2.0 / pot - s.exploitability).abs() < 1e-9,
                "{street}: {} and {}",
                (best - ours) / 2.0 / pot,
                s.exploitability
            );
        }
    }

    /// The best-response passes treat a restricted node as free: with p = 1 on the river,
    /// IP's best response to OOP's solve takes strictly more than following the model,
    /// while the restricted best response is following it.
    #[test]
    fn an_honest_best_response_ignores_the_restriction() {
        let game = restricted("river", IP, 1.0);
        let s = solve(&game, &config(0.002));
        let follows = strategy_value(&game, &s.strategy, IP, false);
        let held = restricted_best_response_value(&game, &s.strategy, IP, false);
        assert!((held - follows).abs() < 1e-9, "{held} and {follows}");
        let free = best_response_value(&game, &s.strategy, IP, false);
        assert!(
            free > follows + 0.05 * game.spot.pot,
            "IP free {free}, following the model {follows}"
        );
    }

    /// As p rises, OOP's value against the model rises and so does what an unrestricted IP
    /// takes from OOP (each to within the solves' accuracy).
    #[test]
    fn our_value_against_the_model_and_our_exploitability_rise_with_p() {
        let target = 0.0005;
        let model = against_model("river", IP);
        let plain = Game::new(wide_spot("river")).unwrap();
        let pot = plain.spot.pot;
        let mut last: Option<(f64, f64)> = None;
        let slack = 4.0 * target * pot;
        let mut first = None;
        for p in [0.0, 0.25, 0.5, 0.75, 1.0] {
            let game = restricted("river", IP, p);
            let s = solve(&game, &config(target));
            assert!(s.converged, "p {p}");
            let value = strategy_value(&model, &s.strategy, OOP, false);
            let taken = best_response_value(&plain, &s.strategy, IP, false);
            if let Some((v, t)) = last {
                assert!(value >= v - slack, "p {p}: value {value} after {v}");
                assert!(taken >= t - slack, "p {p}: IP takes {taken} after {t}");
            }
            first.get_or_insert((value, taken));
            last = Some((value, taken));
        }
        let ((v0, t0), (v1, t1)) = (first.unwrap(), last.unwrap());
        assert!(v1 > v0 + 0.02 * pot, "value {v0} to {v1}");
        assert!(t1 > t0 + 0.02 * pot, "taken {t0} to {t1}");
    }

    /// Restricted and frozen nodes in one game: OOP's first decision frozen, IP's restricted.
    /// The solve converges and keeps the frozen rows; a node can't be both.
    #[test]
    fn restricted_and_frozen_nodes_together() {
        let mut game = restricted("river", IP, 0.6);
        let root = model_rows(&game, 0);
        game.freeze(0, root.clone());
        let s = solve(&game, &config(0.003));
        assert!(s.converged);
        assert_eq!(s.strategy.probs[0], root);
        let id = nodes_of(&game, IP)[0];
        let rows = model_rows(&game, id);
        let both = std::panic::catch_unwind(move || {
            let mut g = game;
            g.freeze(id, rows);
        });
        assert!(both.is_err(), "a restricted node was frozen");
        let mut game = Game::new(wide_spot("river")).unwrap();
        game.freeze(0, root.clone());
        let both = std::panic::catch_unwind(move || {
            let mut g = game;
            g.restrict(0, 0.5, root);
        });
        assert!(both.is_err(), "a frozen node was restricted");
    }

    /// A warm start leaves a restricted node's free part to start from nothing, and the
    /// solve still converges.
    #[test]
    fn a_warm_start_into_a_restricted_game() {
        let plain = Game::new(wide_spot("river")).unwrap();
        let before = solve(&plain, &config(0.005));
        let game = restricted("river", IP, 0.5);
        let warm = WarmStart::mapped(&plain, &before.strategy, &game, before.iterations);
        let s = solve_warm(&game, &config(0.003), Play::Average, Some(&warm));
        assert!(s.converged, "{}", s.exploitability);
    }

    /// Bad restrictions are refused.
    #[test]
    fn bad_restrictions_are_refused() {
        let game = Game::new(wide_spot("river")).unwrap();
        let rows = model_rows(&game, 0);
        let k = game.tree.nodes[0].actions().len();
        let showdown = game
            .tree
            .nodes
            .iter()
            .position(|n| n.player().is_none())
            .unwrap();
        let mut short = rows.clone();
        short.pop();
        let mut uneven = rows.clone();
        uneven[0] += 0.5;
        let cases: Vec<(NodeId, f64, Vec<f64>)> = vec![
            (0, 1.5, rows.clone()),
            (0, -0.1, rows.clone()),
            (0, 0.5, short),
            (0, 0.5, uneven),
            (showdown, 0.5, vec![1.0 / k as f64; rows.len()]),
        ];
        for (node, p, fixed) in cases {
            let g = game.clone();
            let refused = std::panic::catch_unwind(move || {
                let mut g = g;
                g.restrict(node, p, fixed);
            });
            assert!(refused.is_err(), "node {node}, p {p}");
        }
    }
}
