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

use crate::exploit::{exploitability_share, strategy_values, Policy, Strategy};
use crate::game::Game;
use crate::tree::{NodeId, NodeKind};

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
#[derive(Clone, Debug, Default)]
struct NodeData<F: Store> {
    regret: Vec<F>,
    strategy_sum: Vec<F>,
    prediction: Vec<F>,
}

impl<F: Store> NodeData<F> {
    /// The current strategy at the node, `[action][combo]`: regret matching on the regrets,
    /// plus the prediction for a predictive method. `totals` is work space, one per combo.
    fn current(&self, k: usize, out: &mut [f64], totals: &mut [f64]) {
        if self.prediction.is_empty() {
            regret_match(&self.regret, None, k, out, totals);
        } else {
            regret_match(&self.regret, Some(&self.prediction), k, out, totals);
        }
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
                // `sigma` and `action_values` are `[action][combo]`
                let m = game.n(*player);
                let sigma = &mut sigma[..m * k];
                let frozen = game.frozen_at(id);
                match frozen {
                    Some(fixed) => to_action_major(fixed, k, sigma),
                    None => me.current(k, sigma, totals),
                }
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
                    // The weight of each combo's strategy in the average.
                    for (w, &o) in reach.iter_mut().zip(own_reach) {
                        *w = self.weight * o;
                    }
                    let NodeData {
                        regret,
                        strategy_sum,
                        prediction,
                    } = me;
                    let predictive = !prediction.is_empty();
                    for a in 0..k {
                        let range = a * n..(a + 1) * n;
                        let s = &sigma[range.clone()];
                        let q = &action_values[range.clone()];
                        let sums = &mut strategy_sum[range.clone()];
                        let regret = &mut regret[range.clone()];
                        for (((sum, &p), &w), (r, (&x, &v))) in sums
                            .iter_mut()
                            .zip(s)
                            .zip(reach.iter())
                            .zip(regret.iter_mut().zip(q.iter().zip(out.iter())))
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
                            for ((m, &x), &v) in prediction[range].iter_mut().zip(q).zip(out.iter()) {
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
            .map(|node| match node.player() {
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
        let game = self.game;
        for player in 0..2 {
            let update = Update {
                game,
                player,
                weight: t.powf(self.method.gamma),
                keep_positive,
                keep_negative,
                floor: self.method.floor,
                river_depth: self.depth, // a river branch is never deeper than the whole tree
            };
            let opp_reach = &game.weights[1 - player];
            let (own_reach, out) = (&self.ones[player], &mut self.root_values[player]);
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
    /// (frozen nodes keep their fixed strategy).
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
                            to_combo_major(&cols, k, &mut out);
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
    /// NashConv: `exploit.rs`).
    pub fn exploitability(&self) -> f64 {
        exploitability_share(self.game, self, self.parallel)
    }

    /// What (OOP, IP) win, in chips per hand, when both play the average strategy.
    pub fn values(&self) -> [f64; 2] {
        strategy_values(self.game, self, self.parallel)
    }
}

/// The running average strategy, read straight from the solver's sums.
impl<F: Store> Policy for Solver<'_, F> {
    fn probs(&self, node: NodeId, out: &mut [f64]) {
        if let Some(fixed) = self.game.frozen_at(node) {
            out.copy_from_slice(fixed);
            return;
        }
        let data = &self.data[node];
        let k = self.game.tree.nodes[node].actions().len();
        let n = data.regret.len() / k;
        let mut cols = vec![0.0; n * k];
        let mut totals = vec![0.0; n];
        data.current(k, &mut cols, &mut totals);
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
    /// The average strategy.
    pub strategy: Strategy,
    pub iterations: u32,
    /// From the start of the solve to the finished strategy, the solver's own tables and
    /// every exploitability check included.
    pub elapsed_ms: f64,
    /// Exploitability of `strategy`, as a share of the pot. With a rake, half its NashConv
    /// ([`Solution::nash_conv`]): the same measure, as a zero-sum game's NashConv is twice
    /// its exploitability.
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
    assert!(
        config.target_exploitability > 0.0
            || config.max_iterations.is_some()
            || config.time_ms.is_some(),
        "give a target exploitability, max_iterations or a time budget"
    );
    if config.threads > 1 && game.is_turn() {
        if let Ok(pool) = rayon::ThreadPoolBuilder::new()
            .num_threads(config.threads)
            .build()
        {
            return pool.install(|| solve_here(game, config, true, play));
        }
    }
    solve_here(game, config, false, play)
}

fn solve_here(game: &Game, config: &SolveConfig, parallel: bool, play: Play) -> Solution {
    match config.precision {
        Precision::F64 => solve_stored::<f64>(game, config, parallel, play),
        Precision::F32 => solve_stored::<f32>(game, config, parallel, play),
    }
}

fn solve_stored<F: Store>(
    game: &Game,
    config: &SolveConfig,
    parallel: bool,
    play: Play,
) -> Solution {
    let start = Instant::now();
    let ms = |since: Instant| since.elapsed().as_secs_f64() * 1000.0;
    let mut solver = Solver::<F>::stored(game, config.method);
    solver.parallel = parallel;
    let target = config.target_exploitability;
    let mut trace = Vec::new();
    let mut next_check = FIRST_CHECK;
    let mut spent_iterating = 0.0;
    let mut last: Option<f64>;
    loop {
        let t0 = Instant::now();
        solver.iterate();
        spent_iterating += ms(t0);
        last = None;
        if config
            .max_iterations
            .is_some_and(|m| solver.iterations >= m)
        {
            break;
        }
        if target > 0.0 && solver.iterations >= next_check {
            next_check = next_check_after(solver.iterations);
            let e = solver.exploitability();
            trace.push((solver.iterations, 100.0 * e));
            last = Some(e);
            if e <= target {
                break;
            }
        }
        // Another iteration, then the last check (about one more), must still fit.
        if let Some(budget) = config.time_ms {
            if ms(start) + 3.0 * spent_iterating / solver.iterations as f64 > budget {
                break;
            }
        }
    }
    if play == Play::Final {
        let strategy = solver.current();
        let exploitability = exploitability_share(game, &strategy, parallel);
        trace.push((solver.iterations, 100.0 * exploitability));
        let values = strategy_values(game, &strategy, parallel);
        return Solution {
            strategy,
            iterations: solver.iterations,
            elapsed_ms: ms(start),
            exploitability,
            trace,
            converged: target > 0.0 && exploitability <= target,
            values,
        };
    }
    let exploitability = last.unwrap_or_else(|| {
        let e = solver.exploitability();
        trace.push((solver.iterations, 100.0 * e));
        e
    });
    let strategy = solver.average();
    let elapsed_ms = ms(start);
    Solution {
        strategy,
        iterations: solver.iterations,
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
}
