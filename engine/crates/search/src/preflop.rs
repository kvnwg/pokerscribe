//! The depth-limited preflop: Discounted CFR over the 169 starting hands on the rest of the
//! preflop betting from a mid-street state (just after an opponent's off-menu raise), with
//! the hand cut off where the flop starts.
//!
//! **Why the 169 hands are exact.** Before the flop there is no board, so the combos of a
//! starting hand are the same up to renaming suits, and a strategy per starting hand loses
//! nothing (the blueprint's preflop is per starting hand too). Card removal between the two
//! hands is exact through the number of ways two hands can be dealt together:
//! for a combo of class `a`, the opponent holds `pairs[a][b] / combos[a]` combos of class
//! `b` that share no card with it, the same for every combo of `a`. A reach is per combo
//! (every combo of a class has the same).
//!
//! The ends are valued in three ways:
//!
//! - a fold: exactly;
//! - an all-in call: exactly, from the all-in equity of every pair of starting hands over
//!   all 1,712,304 boards (`data/preflop_equity.bin`, the table of
//!   `app/solver/data/preflop_equity.npz`);
//! - a leaf, where the flop starts with chips behind: as on the flop (`crate::flop`), each
//!   player who picks chooses one of four continuation strategies, and the value of a pair
//!   of picks is the big blind's share of the pot at the flop start, looked up by the two
//!   starting hands in a preflop leaf table (`crate::leaf`, [`crate::leaf::Start::Flop`]):
//!   a mix of the tables of the abstract flop starts the real line can be read as (see
//!   `crate::solve::solve_preflop`). A leaf without a table is checked down (the all-in
//!   equity).
//!
//! The players are numbered as on the other streets: 0 the big blind, 1 the small blind
//! (at a six-max table, Phase 8b, the two seats of a pot of two: 0 out of position after the
//! flop, 1 in position, `crate::street::pot_seats`). The root may be mid-street, so the two
//! have put in different amounts there; values are chips won from the root on, the root's
//! pot counted as nobody's. At a table the pot also holds the folded seats' chips
//! ([`Problem::dead`]): whoever wins the pot wins them, so they are part of the pot at every
//! end, the root's included (0 heads-up, where nothing changes). The same discounts, update
//! order and stops as the flop solver.

use std::sync::OnceLock;

use abstract_game::{class_combos, preflop_class, PREFLOP_CLASSES};
use rayon::prelude::*;

use crate::cards::{combo_cards, NUM_COMBOS};
pub use crate::leaf::Lane;
use crate::street::{Kind, StreetTree};
pub use subgame::Play;

const ALPHA: f64 = 1.5;
const BETA: f64 = 0.0;
const GAMMA: f64 = 2.0;

/// The starting hands: every preflop strategy and range here has one entry for each.
pub const CLASSES: usize = PREFLOP_CLASSES;

/// The continuation strategies a player can pick at a leaf (as on the flop).
pub const LANES: usize = crate::leaf::CHOICES;

static EQUITY_BYTES: &[u8] = include_bytes!("../data/preflop_equity.bin");

/// What the preflop needs to know about pairs of starting hands.
pub struct ClassTables {
    /// `[a * 169 + b]`: the chance `a` beats `b` all in before the flop, a split counting
    /// half (exact, over every board and every pair of combos that can be dealt together).
    pub equity: Vec<f64>,
    /// `[a * 169 + b]`: the ways a combo of `a` and a combo of `b` can be dealt together
    /// (no card shared). Symmetric; the whole table sums to 1,326 x 1,225.
    pub pairs: Vec<f64>,
    /// Combos of each class: 6, 4 or 12.
    pub combos: Vec<f64>,
}

/// The tables, built on first use.
pub fn class_tables() -> &'static ClassTables {
    static TABLES: OnceLock<ClassTables> = OnceLock::new();
    TABLES.get_or_init(|| {
        assert_eq!(
            EQUITY_BYTES.len(),
            CLASSES * CLASSES * 8,
            "the equity table"
        );
        let equity = EQUITY_BYTES
            .chunks_exact(8)
            .map(|b| f64::from_le_bytes(b.try_into().unwrap()))
            .collect();
        let class: Vec<usize> = (0..NUM_COMBOS)
            .map(|c| preflop_class(combo_cards(c)) as usize)
            .collect();
        let masks = crate::cards::combo_masks();
        let mut pairs = vec![0.0; CLASSES * CLASSES];
        for i in 0..NUM_COMBOS {
            for j in 0..NUM_COMBOS {
                if masks[i] & masks[j] == 0 {
                    pairs[class[i] * CLASSES + class[j]] += 1.0;
                }
            }
        }
        let combos = (0..CLASSES as u8).map(|c| class_combos(c) as f64).collect();
        ClassTables {
            equity,
            pairs,
            combos,
        }
    })
}

/// Per-combo weights by starting hand: the mean over each class's combos (they are all
/// the same before the flop, when the weights come from the betting alone).
pub fn class_weights(weights: &[f64]) -> Vec<f64> {
    let mut sum = vec![0.0; CLASSES];
    for (c, &w) in weights.iter().enumerate().take(NUM_COMBOS) {
        sum[preflop_class(combo_cards(c)) as usize] += w;
    }
    let t = class_tables();
    sum.iter().zip(&t.combos).map(|(s, n)| s / n).collect()
}

/// How one end of the preflop is valued.
#[derive(Clone, Debug)]
pub enum Leaf<'a> {
    /// Not a leaf.
    None,
    /// Checked down: the all-in equity.
    Equity,
    /// For each pair of picks (`c0` of the big blind, `c1` of the small blind, at
    /// `c0 * choices[1] + c1`), the big blind's share of the pot by `[big blind class * 169
    /// + small blind class]`: a mix of lanes of a preflop leaf table (weights summing to 1).
    Table(Vec<Mix<'a>>),
}

/// Weighted tables of shares, `[big blind class * 169 + small blind class]` each: a lane of
/// a preflop leaf table read a cell at a time (`Lane::Node`), or a plain slice.
pub type Mix<'a> = Vec<(f64, Lane<'a>)>;

/// The rest of a preflop to solve.
pub struct Problem<'a> {
    /// The betting from the root (a street tree built from a mid-street state).
    pub tree: &'a StreetTree,
    /// Each player's per-combo weight by starting hand at the root (0 the big blind).
    pub weights: [Vec<f64>; 2],
    /// The chips each player (0 the big blind) has put in the hand at the root.
    pub committed: [f64; 2],
    /// The folded seats' chips in the pot at the root (at a table; 0 heads-up): won by
    /// whoever wins the pot, put in by neither player.
    pub dead: f64,
    /// How each `End` node is valued (by node id).
    pub leaves: Vec<Leaf<'a>>,
    /// How many continuation strategies each player picks among at the leaves: 1 (it plays
    /// the blueprint) or [`LANES`].
    pub choices: [usize; 2],
    /// Fixed strategies by node id (`[class][action]`, 169 rows).
    pub frozen: Vec<Option<Vec<f64>>>,
}

impl Problem<'_> {
    /// The pot at the root, the dead chips included.
    pub fn pot(&self) -> f64 {
        self.committed[0] + self.committed[1] + self.dead
    }
}

#[derive(Clone, Debug, Default)]
struct Data {
    regret: Vec<f64>,
    sum: Vec<f64>,
}

fn regret_match(regret: &[f64], k: usize, out: &mut [f64]) {
    let even = 1.0 / k as f64;
    for (r, s) in regret.chunks_exact(k).zip(out.chunks_exact_mut(k)) {
        let mut total = 0.0;
        for (x, y) in r.iter().zip(s.iter_mut()) {
            *y = x.max(0.0);
            total += *y;
        }
        if total > 0.0 {
            s.iter_mut().for_each(|y| *y /= total);
        } else {
            s.fill(even);
        }
    }
}

fn mixed(d: &Data, k: usize, average: bool) -> Vec<f64> {
    let mut out = vec![0.0; d.regret.len()];
    regret_match(&d.regret, k, &mut out);
    if average {
        for (s, o) in d.sum.chunks_exact(k).zip(out.chunks_exact_mut(k)) {
            let t: f64 = s.iter().sum();
            if t > 0.0 {
                for (y, x) in o.iter_mut().zip(s) {
                    *y = x / t;
                }
            }
        }
    }
    out
}

/// A strategy of both players: at every decision node (`[class][action]`, empty
/// elsewhere), and each player's picks at the table leaves (`[class][pick]`, empty where it
/// has one choice).
#[derive(Clone, Debug)]
pub struct Sigma {
    pub node: Vec<Vec<f64>>,
    pub leaf: [Vec<Vec<f64>>; 2],
}

#[derive(Clone, Copy, PartialEq)]
enum Mode {
    Update,
    Best,
}

pub struct Solver<'a> {
    p: &'a Problem<'a>,
    t: &'static ClassTables,
    data: Vec<Data>,
    leaf: [Vec<Data>; 2],
    total: f64,
    pub iterations: u32,
    pub parallel: bool,
}

/// `sum_b pairs[a][b] s(a, b) r[b] / combos[a]` for every class `a` of `player`, with
/// `s(a, b)` the big blind's share of the pot for `player`'s class `a` against the
/// opponent's class `b` (`share[bb * 169 + sb]`, or 1 everywhere for `None`): the share
/// summed over the opposing reach met. With `share` `None` it is the reach met itself.
fn met_sum(
    t: &ClassTables,
    player: usize,
    share: Option<&dyn Fn(usize) -> f64>,
    opp: &[f64],
) -> Vec<f64> {
    let mut out = vec![0.0; CLASSES];
    if player == 0 {
        // Rows: the big blind's class a, columns the small blind's class b.
        for (a, o) in out.iter_mut().enumerate() {
            let row = &t.pairs[a * CLASSES..(a + 1) * CLASSES];
            let mut s = 0.0;
            match share {
                None => {
                    for (w, r) in row.iter().zip(opp) {
                        s += w * r;
                    }
                }
                Some(f) => {
                    for (b, (w, r)) in row.iter().zip(opp).enumerate() {
                        if *r != 0.0 {
                            s += w * f(a * CLASSES + b) * r;
                        }
                    }
                }
            }
            *o = s / t.combos[a];
        }
    } else {
        // The small blind's class a: the big blind's class b runs over rows.
        for (b, &r) in opp.iter().enumerate() {
            if r == 0.0 {
                continue;
            }
            let row = &t.pairs[b * CLASSES..(b + 1) * CLASSES];
            match share {
                None => {
                    for (o, w) in out.iter_mut().zip(row) {
                        *o += w * r;
                    }
                }
                Some(f) => {
                    for (a, (o, w)) in out.iter_mut().zip(row).enumerate() {
                        *o += w * f(b * CLASSES + a) * r;
                    }
                }
            }
        }
        for (o, n) in out.iter_mut().zip(&t.combos) {
            *o /= n;
        }
    }
    out
}

impl<'a> Solver<'a> {
    pub fn new(p: &'a Problem<'a>) -> Solver<'a> {
        let t = class_tables();
        for &k in &p.choices {
            assert!(
                k == 1 || k == LANES,
                "a player picks among 1 or {LANES} at a leaf"
            );
        }
        for leaf in &p.leaves {
            if let Leaf::Table(qs) = leaf {
                assert_eq!(
                    qs.len(),
                    p.choices[0] * p.choices[1],
                    "a table per pair of picks"
                );
                assert!(qs
                    .iter()
                    .all(|q| !q.is_empty() && q.iter().all(|t| t.1.len() == CLASSES * CLASSES)));
            }
        }
        assert!(p.weights.iter().all(|w| w.len() == CLASSES));
        let data = p
            .tree
            .nodes
            .iter()
            .map(|node| match &node.kind {
                Kind::Decision { actions, .. } => Data {
                    regret: vec![0.0; CLASSES * actions.len()],
                    sum: vec![0.0; CLASSES * actions.len()],
                },
                _ => Data::default(),
            })
            .collect();
        let leaf = [0, 1].map(|q: usize| {
            p.leaves
                .iter()
                .map(|leaf| match leaf {
                    Leaf::Table(_) if p.choices[q] > 1 => Data {
                        regret: vec![0.0; CLASSES * p.choices[q]],
                        sum: vec![0.0; CLASSES * p.choices[q]],
                    },
                    _ => Data::default(),
                })
                .collect::<Vec<_>>()
        });
        let met = met_sum(t, 0, None, &p.weights[1]);
        let total = (0..CLASSES)
            .map(|a| t.combos[a] * p.weights[0][a] * met[a])
            .sum();
        Solver {
            p,
            t,
            data,
            leaf,
            total,
            iterations: 0,
            parallel: false,
        }
    }

    fn strategies(&self, average: bool) -> Sigma {
        let p = self.p;
        let node = p
            .tree
            .nodes
            .iter()
            .enumerate()
            .map(|(id, node)| {
                let Kind::Decision { actions, .. } = &node.kind else {
                    return Vec::new();
                };
                if let Some(f) = p.frozen.get(id).and_then(|f| f.as_ref()) {
                    return f.clone();
                }
                mixed(&self.data[id], actions.len(), average)
            })
            .collect();
        let leaf = [0, 1].map(|q: usize| {
            self.leaf[q]
                .iter()
                .map(|d| {
                    if d.regret.is_empty() {
                        Vec::new()
                    } else {
                        mixed(d, p.choices[q], average)
                    }
                })
                .collect()
        });
        Sigma { node, leaf }
    }

    fn reaches(&self, sigma: &Sigma) -> [Vec<Vec<f64>>; 2] {
        let nodes = &self.p.tree.nodes;
        let mut reach: [Vec<Vec<f64>>; 2] =
            [vec![Vec::new(); nodes.len()], vec![Vec::new(); nodes.len()]];
        reach[0][0] = self.p.weights[0].clone();
        reach[1][0] = self.p.weights[1].clone();
        for id in 0..nodes.len() {
            if let Kind::Decision {
                player, children, ..
            } = &nodes[id].kind
            {
                let k = children.len();
                for (a, &c) in children.iter().enumerate() {
                    for q in 0..2 {
                        reach[q][c] = if q == *player {
                            reach[q][id]
                                .iter()
                                .enumerate()
                                .map(|(h, r)| r * sigma.node[id][h * k + a])
                                .collect()
                        } else {
                            reach[q][id].clone()
                        };
                    }
                }
            }
        }
        reach
    }

    /// What `player` adds from the root and the pot at a showdown or leaf (the larger total
    /// matched down to the smaller one, the rest handed back; the dead chips in it).
    fn stakes(&self, id: usize, player: usize) -> (f64, f64) {
        let p = self.p;
        let put = self.p.tree.nodes[id].put;
        let totals = [p.committed[0] + put[0], p.committed[1] + put[1]];
        let matched = totals[0].min(totals[1]);
        (matched - p.committed[player], 2.0 * matched + p.dead)
    }

    /// Values of every terminal node for `player`, and each pick's value at the leaves
    /// where `player` picks (`[pick][class]`).
    fn terminal_values(
        &self,
        player: usize,
        sigma: &Sigma,
        reach: &[Vec<Vec<f64>>; 2],
    ) -> (Vec<Vec<f64>>, Vec<Vec<f64>>) {
        let p = self.p;
        let t = self.t;
        let nodes = &p.tree.nodes;
        let o = 1 - player;
        let ids: Vec<usize> = (0..nodes.len())
            .filter(|&id| !matches!(nodes[id].kind, Kind::Decision { .. }))
            .collect();
        let eval = |&id: &usize| -> (Vec<f64>, Vec<f64>) {
            let node = &nodes[id];
            let opp = &reach[o][id];
            let met = met_sum(t, player, None, opp);
            match node.kind {
                Kind::Fold { folder } => {
                    let u = if folder == player {
                        -node.put[player]
                    } else {
                        p.pot() + node.put[folder]
                    };
                    (met.iter().map(|m| m * u).collect(), Vec::new())
                }
                Kind::Showdown | Kind::End => {
                    let (add, pot_end) = self.stakes(id, player);
                    let value = |oop: &[f64]| -> Vec<f64> {
                        met.iter()
                            .zip(oop)
                            .map(|(m, s)| {
                                let mine = if player == 0 { *s } else { m - s };
                                -add * m + pot_end * mine
                            })
                            .collect()
                    };
                    let tables = match (&node.kind, &p.leaves[id]) {
                        (Kind::End, Leaf::Table(qs)) => Some(qs),
                        _ => None,
                    };
                    let Some(qs) = tables else {
                        let eq = |i: usize| t.equity[i];
                        let oop = met_sum(t, player, Some(&eq), opp);
                        return (value(&oop), Vec::new());
                    };
                    let (mine, theirs) = (p.choices[player], p.choices[o]);
                    let opp_picks = &sigma.leaf[o][id];
                    let parts: Vec<Vec<f64>> = if theirs == 1 {
                        vec![opp.clone()]
                    } else {
                        (0..theirs)
                            .map(|j| {
                                (0..CLASSES)
                                    .map(|h| opp[h] * opp_picks[h * theirs + j])
                                    .collect()
                            })
                            .collect()
                    };
                    let mut picks = Vec::with_capacity(mine);
                    for i in 0..mine {
                        let mut oop = vec![0.0; CLASSES];
                        for (j, part) in parts.iter().enumerate() {
                            let (c0, c1) = if player == 0 { (i, j) } else { (j, i) };
                            let q = &qs[c0 * p.choices[1] + c1];
                            let share = |k: usize| -> f64 {
                                match q.as_slice() {
                                    [(w, t)] => w * t.at(k) as f64,
                                    _ => q.iter().map(|(w, t)| w * t.at(k) as f64).sum(),
                                }
                            };
                            let s = met_sum(t, player, Some(&share), part);
                            for (a, b) in oop.iter_mut().zip(&s) {
                                *a += b;
                            }
                        }
                        picks.push(value(&oop));
                    }
                    if mine == 1 {
                        (picks.pop().unwrap(), Vec::new())
                    } else {
                        (vec![0.0; CLASSES], picks.concat())
                    }
                }
                Kind::Decision { .. } => unreachable!(),
            }
        };
        let evaluated: Vec<(Vec<f64>, Vec<f64>)> = if self.parallel {
            ids.par_iter().map(eval).collect()
        } else {
            ids.iter().map(eval).collect()
        };
        let mut values = vec![Vec::new(); nodes.len()];
        let mut lane_values = vec![Vec::new(); nodes.len()];
        for (&id, (v, lv)) in ids.iter().zip(evaluated) {
            values[id] = v;
            lane_values[id] = lv;
        }
        (values, lane_values)
    }

    fn walk(&mut self, player: usize, sigma: &Sigma, mode: Mode, t: f64) -> Vec<f64> {
        let p = self.p;
        let nodes = &p.tree.nodes;
        let reach = self.reaches(sigma);
        let n = CLASSES;
        let (mut values, lane_values) = self.terminal_values(player, sigma, &reach);
        let it = self.iterations as f64;
        let (keep_pos, keep_neg) = if it > 1.0 {
            let (a, b) = ((it - 1.0).powf(ALPHA), (it - 1.0).powf(BETA));
            (a / (a + 1.0), b / (b + 1.0))
        } else {
            (1.0, 1.0)
        };
        let weight = t.powf(GAMMA);
        for id in (0..nodes.len()).rev() {
            let frozen = p.frozen.get(id).and_then(|f| f.as_ref()).is_some();
            match &nodes[id].kind {
                Kind::End if !lane_values[id].is_empty() => {
                    let lv = &lane_values[id];
                    let s = &sigma.leaf[player][id];
                    let k = p.choices[player];
                    let mut v = vec![0.0; n];
                    for (h, x) in v.iter_mut().enumerate() {
                        *x = match mode {
                            Mode::Best => (0..k).map(|l| lv[l * n + h]).fold(f64::MIN, f64::max),
                            Mode::Update => (0..k).map(|l| s[h * k + l] * lv[l * n + h]).sum(),
                        };
                    }
                    if mode == Mode::Update {
                        let own = &reach[player][id];
                        let d = &mut self.leaf[player][id];
                        for h in 0..n {
                            for l in 0..k {
                                let i = h * k + l;
                                d.sum[i] += weight * own[h] * s[i];
                                let r = d.regret[i];
                                d.regret[i] = r * if r > 0.0 { keep_pos } else { keep_neg }
                                    + (lv[l * n + h] - v[h]);
                            }
                        }
                    }
                    values[id] = v;
                }
                Kind::Decision {
                    player: actor,
                    children,
                    ..
                } => {
                    let k = children.len();
                    let mut v = vec![0.0; n];
                    if *actor == player {
                        let s = &sigma.node[id];
                        for (h, x) in v.iter_mut().enumerate() {
                            *x = match mode {
                                Mode::Best if !frozen => children
                                    .iter()
                                    .map(|&c| values[c][h])
                                    .fold(f64::MIN, f64::max),
                                _ => children
                                    .iter()
                                    .enumerate()
                                    .map(|(a, &c)| s[h * k + a] * values[c][h])
                                    .sum(),
                            };
                        }
                        if mode == Mode::Update && !frozen {
                            let own = &reach[player][id];
                            let d = &mut self.data[id];
                            for h in 0..n {
                                for (a, &c) in children.iter().enumerate() {
                                    let i = h * k + a;
                                    d.sum[i] += weight * own[h] * s[i];
                                    let r = d.regret[i];
                                    d.regret[i] = r * if r > 0.0 { keep_pos } else { keep_neg }
                                        + (values[c][h] - v[h]);
                                }
                            }
                        }
                    } else {
                        for &c in children {
                            for (x, y) in v.iter_mut().zip(&values[c]) {
                                *x += y;
                            }
                        }
                    }
                    for &c in children {
                        values[c] = Vec::new();
                    }
                    values[id] = v;
                }
                _ => {}
            }
        }
        std::mem::take(&mut values[0])
    }

    /// One iteration: the big blind, then the small blind against the new strategy.
    pub fn iterate(&mut self) {
        self.iterations += 1;
        let t = self.iterations as f64;
        for player in 0..2 {
            let sigma = self.strategies(false);
            self.walk(player, &sigma, Mode::Update, t);
        }
    }

    pub fn average(&self) -> Sigma {
        self.strategies(true)
    }

    pub fn current(&self) -> Sigma {
        self.strategies(false)
    }

    /// What `player` gets per deal (chips from the root on) against `sigma`: by best
    /// response when `best`, by `sigma` itself otherwise.
    fn value_against(&mut self, player: usize, sigma: &Sigma, best: bool) -> f64 {
        let root = if best {
            self.walk(player, sigma, Mode::Best, 1.0)
        } else {
            let saved = (self.data.clone(), self.leaf.clone());
            let it = self.iterations;
            let v = self.walk(player, sigma, Mode::Update, 0.0);
            (self.data, self.leaf) = saved;
            self.iterations = it;
            v
        };
        let t = self.t;
        root.iter()
            .enumerate()
            .map(|(a, v)| v * self.p.weights[player][a] * t.combos[a])
            .sum::<f64>()
            / self.total
    }

    pub fn best_response(&mut self, player: usize) -> f64 {
        let sigma = self.average();
        self.value_against(player, &sigma, true)
    }

    /// What each player wins per deal when both play the average strategy.
    pub fn values(&mut self) -> [f64; 2] {
        let sigma = self.average();
        [
            self.value_against(0, &sigma, false),
            self.value_against(1, &sigma, false),
        ]
    }

    pub fn exploitability(&mut self) -> f64 {
        let sigma = self.average();
        self.exploitability_of(&sigma)
    }

    /// Exploitability of `sigma` as a share of the pot at the root.
    pub fn exploitability_of(&mut self, sigma: &Sigma) -> f64 {
        let b0 = self.value_against(0, sigma, true);
        let b1 = self.value_against(1, sigma, true);
        let pot = self.p.pot();
        (b0 + b1 - pot) / 2.0 / pot
    }
}

/// A finished preflop solve.
pub struct Solution {
    /// The strategy played at every decision node (`[class][action]`, empty elsewhere).
    pub strategy: Vec<Vec<f64>>,
    /// Each player's picks at the leaves (`[class][pick]`).
    pub picks: [Vec<Vec<f64>>; 2],
    pub iterations: u32,
    /// Exploitability of the strategy played, as a share of the pot at the root.
    pub exploitability: f64,
    pub elapsed_ms: f64,
}

/// Solves to `target` (share of the root's pot, checked at iterations 8, 12, 16, ... as
/// the flop does) or `max_iterations`, playing the average strategy or the last iteration's.
pub fn solve_as(
    problem: &Problem<'_>,
    target: f64,
    max_iterations: u32,
    parallel: bool,
    play: Play,
) -> Solution {
    let start = std::time::Instant::now();
    let mut s = Solver::new(problem);
    s.parallel = parallel;
    let mut next = 8;
    let mut last;
    loop {
        s.iterate();
        last = None;
        if s.iterations >= max_iterations {
            break;
        }
        if target > 0.0 && s.iterations >= next {
            next = s.iterations + (s.iterations / 8).max(4);
            let e = s.exploitability();
            last = Some(e);
            if e <= target {
                break;
            }
        }
    }
    let (sigma, exploitability) = match play {
        Play::Average => {
            let e = match last {
                Some(e) => e,
                None => s.exploitability(),
            };
            (s.average(), e)
        }
        Play::Final => {
            let sigma = s.current();
            let e = s.exploitability_of(&sigma);
            (sigma, e)
        }
    };
    Solution {
        strategy: sigma.node,
        picks: sigma.leaf,
        iterations: s.iterations,
        exploitability,
        elapsed_ms: start.elapsed().as_secs_f64() * 1000.0,
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::cards::{card_mask, combo_masks, mix};
    use abstract_game::{class_from_name, Menus};
    use nlhe::{Action, Config, Deal, State};

    fn root(stack: u32, actions: &[Action]) -> State {
        let config = Config::new(&[stack, stack], 50, 100, 0, 0).unwrap();
        let deal = Deal::new(&[[0, 1], [2, 3]], [4, 5, 6, 7, 8]).unwrap();
        let mut s = State::new(&config, deal).unwrap();
        for &a in actions {
            s.apply(a).unwrap();
        }
        s
    }

    fn committed(s: &State, tree: &StreetTree) -> [f64; 2] {
        [
            s.committed()[tree.seats[0]] as f64,
            s.committed()[tree.seats[1]] as f64,
        ]
    }

    fn uniform() -> [Vec<f64>; 2] {
        [vec![1.0; CLASSES], vec![1.0; CLASSES]]
    }

    #[test]
    fn the_class_tables_count_every_pair_and_hold_the_exact_equity() {
        let t = class_tables();
        let total: f64 = t.pairs.iter().sum();
        assert_eq!(total, 1326.0 * 1225.0);
        for a in 0..CLASSES {
            // Every combo of a meets 1,225 others.
            let row: f64 = t.pairs[a * CLASSES..(a + 1) * CLASSES].iter().sum();
            assert_eq!(row, t.combos[a] * 1225.0);
            for b in 0..CLASSES {
                assert_eq!(t.pairs[a * CLASSES + b], t.pairs[b * CLASSES + a]);
                let e = t.equity[a * CLASSES + b] + t.equity[b * CLASSES + a];
                assert!((e - 1.0).abs() < 1e-12);
            }
            assert_eq!(t.equity[a * CLASSES + a], 0.5);
        }
        let c = |n: &str| class_from_name(n).unwrap() as usize;
        assert_eq!(t.pairs[c("AA") * CLASSES + c("AA")], 6.0);
        assert_eq!(t.pairs[c("AKs") * CLASSES + c("AKo")], 24.0);
        // AA against KK, every board for the three ways the suits can fall (one combo of AA,
        // the six of KK: both suits shared once, none once, one four times).
        let card = |s: &str| nlhe::parse_card(s).unwrap();
        let aa = [card("As"), card("Ah")];
        let kks = [
            ([card("Ks"), card("Kh")], 1.0),
            ([card("Kd"), card("Kc")], 1.0),
            ([card("Ks"), card("Kd")], 4.0),
        ];
        let (mut won, mut boards) = (0.0, 0.0);
        for (kk, times) in kks {
            let dead = card_mask(&aa) | card_mask(&kk);
            let deck: Vec<u8> = (0..52u8).filter(|&x| dead >> x & 1 == 0).collect();
            let ev = |cs: &[u8]| -> Vec<eval::Card> {
                cs.iter()
                    .map(|&x| eval::Card::from_index(x).unwrap())
                    .collect()
            };
            let mut w = 0.0;
            let mut n = 0.0;
            let k = deck.len();
            for i0 in 0..k {
                for i1 in i0 + 1..k {
                    for i2 in i1 + 1..k {
                        for i3 in i2 + 1..k {
                            for i4 in i3 + 1..k {
                                let b = [deck[i0], deck[i1], deck[i2], deck[i3], deck[i4]];
                                let board = eval::Hand::from_cards(&ev(&b));
                                let x = board.add(ev(&aa)[0]).add(ev(&aa)[1]).eval7().value();
                                let y = board.add(ev(&kk)[0]).add(ev(&kk)[1]).eval7().value();
                                w += match x.cmp(&y) {
                                    std::cmp::Ordering::Greater => 1.0,
                                    std::cmp::Ordering::Equal => 0.5,
                                    std::cmp::Ordering::Less => 0.0,
                                };
                                n += 1.0;
                            }
                        }
                    }
                }
            }
            won += times * w;
            boards += times * n;
        }
        let exact = won / boards;
        assert!(
            (t.equity[c("AA") * CLASSES + c("KK")] - exact).abs() < 1e-12,
            "{exact}"
        );
    }

    #[test]
    fn sums_over_starting_hands_are_the_sums_over_combos() {
        // Random reaches by class and a random share table: the class sums are what a sum
        // over every pair of combos that can be dealt together gives.
        let t = class_tables();
        let mut x = 7u64;
        let mut rnd = || {
            x = mix(x.wrapping_add(1));
            (x >> 11) as f64 / (1u64 << 53) as f64
        };
        let reach: Vec<f64> = (0..CLASSES).map(|_| rnd()).collect();
        let share: Vec<f32> = (0..CLASSES * CLASSES)
            .map(|_| rnd() as f32 * 3.0 - 1.0)
            .collect();
        let class: Vec<usize> = (0..NUM_COMBOS)
            .map(|c| preflop_class(combo_cards(c)) as usize)
            .collect();
        let masks = combo_masks();
        for player in 0..2 {
            let f = |k: usize| share[k] as f64;
            let by_class = met_sum(t, player, Some(&f), &reach);
            let met = met_sum(t, player, None, &reach);
            let mut by_combo = vec![(0.0, 0.0, 0.0); CLASSES];
            for i in 0..NUM_COMBOS {
                let (mut s, mut m) = (0.0, 0.0);
                for j in 0..NUM_COMBOS {
                    if masks[i] & masks[j] != 0 {
                        continue;
                    }
                    let (a, b) = (class[i], class[j]);
                    let cell = if player == 0 {
                        a * CLASSES + b
                    } else {
                        b * CLASSES + a
                    };
                    s += share[cell] as f64 * reach[b];
                    m += reach[b];
                }
                let e = &mut by_combo[class[i]];
                e.0 += s;
                e.1 += m;
                e.2 += 1.0;
            }
            for a in 0..CLASSES {
                let (s, m, n) = by_combo[a];
                assert!((by_class[a] - s / n).abs() < 1e-9 * (1.0 + s.abs()), "{a}");
                assert!((met[a] - m / n).abs() < 1e-9 * m);
            }
        }
    }

    #[test]
    fn push_or_fold_matches_the_python_solver() {
        // 10 big blinds, jam or fold: app/solver/pushfold.py's equilibrium, on the same
        // equity table, has the small blind at -0.045370929 big blinds a hand (blinds
        // included), jamming 58.28% of hands and calling with 37.37%, mixing only 43s
        // and Q6s. Here values count from the root (the blinds posted): 0.5 more.
        let s = root(1_000, &[]);
        let tree = StreetTree::build(&s, &Menus::push_fold(), &[]);
        let p = Problem {
            tree: &tree,
            weights: uniform(),
            committed: committed(&s, &tree),
            dead: 0.0,
            leaves: vec![Leaf::None; tree.nodes.len()],
            choices: [1, 1],
            frozen: vec![None; tree.nodes.len()],
        };
        let sol = solve_as(&p, 1e-6, 4_000, false, Play::Average);
        assert!(sol.exploitability < 2e-6, "{}", sol.exploitability);
        let mut solver = Solver::new(&p);
        for _ in 0..sol.iterations {
            solver.iterate();
        }
        let [_, sb] = solver.values();
        let python = -0.045370929048432346;
        assert!(
            (sb / 100.0 - 0.5 - python).abs() < 1e-4,
            "{}",
            sb / 100.0 - 0.5
        );
        // The ranges: the small blind's jam at the root, the big blind's call after it.
        let Kind::Decision {
            player,
            actions,
            children,
        } = &tree.nodes[0].kind
        else {
            panic!("a decision")
        };
        assert_eq!(*player, 1);
        assert_eq!(actions, &[Action::Fold, Action::RaiseTo(1_000)]);
        let jam = |h: usize| sol.strategy[0][h * 2 + 1];
        let call_node = children[1];
        let call = |h: usize| sol.strategy[call_node][h * 2 + 1];
        let t = class_tables();
        let share = |f: &dyn Fn(usize) -> f64| {
            (0..CLASSES).map(|h| t.combos[h] * f(h)).sum::<f64>() / 1326.0
        };
        assert!((share(&jam) - 0.58277).abs() < 2e-3, "{}", share(&jam));
        assert!((share(&call) - 0.37371).abs() < 2e-3, "{}", share(&call));
        let c = |n: &str| class_from_name(n).unwrap() as usize;
        for h in ["AA", "K2s", "A2o", "22", "96s"] {
            assert!(jam(c(h)) > 0.99, "{h} jams");
        }
        for h in ["72o", "J2o", "Q5o"] {
            assert!(jam(c(h)) < 0.01, "{h} folds");
        }
        for h in ["AA", "K2s", "T9s", "22"] {
            assert!(call(c(h)) > 0.99, "{h} calls");
        }
        for h in ["72o", "96s", "J2o"] {
            assert!(call(c(h)) < 0.01, "{h} folds");
        }
    }

    /// A tree after a raise to 600 at 20 big blinds (the standard menu), with every leaf
    /// given `tables`.
    fn after_a_raise<'a>(
        tree: &'a StreetTree,
        s: &State,
        choices: [usize; 2],
        tables: &'a [Vec<f32>],
    ) -> Problem<'a> {
        let leaves = tree
            .nodes
            .iter()
            .map(|n| match n.kind {
                Kind::End => Leaf::Table(
                    tables
                        .iter()
                        .map(|q| vec![(1.0, Lane::Slice(&q[..]))])
                        .collect(),
                ),
                _ => Leaf::None,
            })
            .collect();
        Problem {
            tree,
            weights: uniform(),
            committed: committed(s, tree),
            dead: 0.0,
            leaves,
            choices,
            frozen: vec![None; tree.nodes.len()],
        }
    }

    /// The equity as a share table: what a checked-down leaf gives.
    fn equity_share() -> Vec<f32> {
        class_tables().equity.iter().map(|&e| e as f32).collect()
    }

    #[test]
    fn exploitability_falls_to_the_target_the_same_on_any_threads() {
        let s = root(2_000, &[Action::RaiseTo(600)]);
        let tree = StreetTree::build(&s, &Menus::standard(), &[]);
        assert!(tree.decisions() > 3);
        let tables = vec![equity_share()];
        let p = after_a_raise(&tree, &s, [1, 1], &tables);
        let one = solve_as(&p, 0.01, 400, false, Play::Average);
        assert!(one.exploitability <= 0.01, "{}", one.exploitability);
        let many = solve_as(&p, 0.01, 400, true, Play::Average);
        assert_eq!(one.iterations, many.iterations);
        assert_eq!(one.strategy, many.strategy);
        assert_eq!(one.exploitability, many.exploitability);
        // A table of the equity is the same as checking down.
        let mut q = after_a_raise(&tree, &s, [1, 1], &tables);
        q.leaves = vec![Leaf::Equity; tree.nodes.len()];
        let eq = solve_as(&q, 0.01, 400, false, Play::Average);
        assert_eq!(eq.iterations, one.iterations);
        for (a, b) in eq.strategy.iter().zip(&one.strategy) {
            for (x, y) in a.iter().zip(b) {
                assert!((x - y).abs() < 1e-6);
            }
        }
        // The last iteration can be played instead.
        let last = solve_as(&p, 0.01, 400, false, Play::Final);
        assert_eq!(last.iterations, one.iterations);
        assert_ne!(last.strategy, one.strategy);
        assert!(last.exploitability.is_finite() && last.exploitability >= 0.0);
    }

    #[test]
    fn a_player_picks_the_continuation_that_pays_it_most() {
        // At every leaf the small blind (the opponent of a big blind searching) picks among
        // four continuations: one is worth much more to it than checking down.
        let s = root(2_000, &[Action::RaiseTo(600)]);
        let tree = StreetTree::build(&s, &Menus::standard(), &[]);
        let eq = equity_share();
        let better: Vec<f32> = eq.iter().map(|x| x - 0.3).collect();
        let tables = vec![eq.clone(), eq.clone(), better, eq];
        let p = after_a_raise(&tree, &s, [1, LANES], &tables);
        let sol = solve_as(&p, 0.005, 400, false, Play::Average);
        let leaves: Vec<usize> = (0..tree.nodes.len())
            .filter(|&id| matches!(tree.nodes[id].kind, Kind::End))
            .collect();
        assert!(!leaves.is_empty());
        for &id in &leaves {
            let picks = &sol.picks[1][id];
            for h in 0..CLASSES {
                assert!(picks[h * LANES + 2] > 0.9, "class {h} at {id}");
            }
        }
        // The big blind, which doesn't pick, has nothing there.
        assert!(sol.picks[0].iter().all(|p| p.is_empty()));
    }

    #[test]
    fn a_mix_of_tables_is_the_table_of_the_mixed_shares() {
        let s = root(2_000, &[Action::RaiseTo(600)]);
        let tree = StreetTree::build(&s, &Menus::standard(), &[]);
        let eq = equity_share();
        let other: Vec<f32> = eq.iter().map(|x| 1.2 * x - 0.1).collect();
        let w = 0.25f32;
        let mixed: Vec<f32> = eq
            .iter()
            .zip(&other)
            .map(|(a, b)| w * a + (1.0 - w) * b)
            .collect();
        let one = vec![mixed];
        let single = after_a_raise(&tree, &s, [1, 1], &one);
        let mut two = after_a_raise(&tree, &s, [1, 1], &one);
        for (leaf, node) in two.leaves.iter_mut().zip(&tree.nodes) {
            if matches!(node.kind, Kind::End) {
                *leaf = Leaf::Table(vec![vec![
                    (w as f64, Lane::Slice(&eq[..])),
                    (1.0 - w as f64, Lane::Slice(&other[..])),
                ]]);
            }
        }
        let a = solve_as(&single, 0.0, 40, false, Play::Average);
        let b = solve_as(&two, 0.0, 40, false, Play::Average);
        for (x, y) in a.strategy.iter().zip(&b.strategy) {
            for (p, q) in x.iter().zip(y) {
                assert!((p - q).abs() < 1e-5, "{p} {q}");
            }
        }
    }

    #[test]
    fn a_frozen_node_keeps_its_strategy() {
        // Facing an open to 600, the big blind's answer frozen to calling with every hand.
        let s = root(2_000, &[Action::RaiseTo(600)]);
        let tree = StreetTree::build(&s, &Menus::standard(), &[]);
        let Kind::Decision { actions, .. } = &tree.nodes[0].kind else {
            panic!("a decision")
        };
        let call = actions.iter().position(|&a| a == Action::Call).unwrap();
        let k = actions.len();
        let mut f = vec![0.0; CLASSES * k];
        for h in 0..CLASSES {
            f[h * k + call] = 1.0;
        }
        let tables = vec![equity_share()];
        let mut p = after_a_raise(&tree, &s, [1, 1], &tables);
        p.frozen[0] = Some(f.clone());
        let sol = solve_as(&p, 0.0, 30, false, Play::Average);
        assert_eq!(sol.strategy[0], f);
    }

    #[test]
    fn values_count_from_a_mid_street_root() {
        // After an open to 600 the big blind folds or calls (its strategy frozen): the
        // values are what folding and calling down give, the root's pot nobody's.
        let s = root(2_000, &[Action::RaiseTo(600)]);
        let tree = StreetTree::build(&s, &Menus::standard(), &[]);
        let Kind::Decision { actions, .. } = &tree.nodes[0].kind else {
            panic!("a decision")
        };
        let k = actions.len();
        let fold = actions.iter().position(|&a| a == Action::Fold).unwrap();
        let mut f = vec![0.0; CLASSES * k];
        for h in 0..CLASSES {
            f[h * k + fold] = 1.0;
        }
        let tables = vec![equity_share()];
        let mut p = after_a_raise(&tree, &s, [1, 1], &tables);
        p.frozen[0] = Some(f);
        let mut solver = Solver::new(&p);
        for _ in 0..4 {
            solver.iterate();
        }
        let [bb, sb] = solver.values();
        // The big blind gives up nothing more; the small blind takes the 700 in the pot.
        assert!(bb.abs() < 1e-9 && (sb - 700.0).abs() < 1e-9, "{bb} {sb}");
    }

    /// A four-seat table, the button in seat 2, stacks `stacks`: the first to act (seat 1)
    /// opens to 300, the button and the small blind fold, the big blind (seat 0) is to act in
    /// a pot of two with the small blind's 50 chips dead.
    fn table_root(stacks: &[u32]) -> State {
        let config = Config::new(stacks, 50, 100, 0, 2).unwrap();
        let deal = Deal::new(&[[0, 1], [2, 3], [9, 10], [11, 12]], [4, 5, 6, 7, 8]).unwrap();
        let mut s = State::new(&config, deal).unwrap();
        for a in [Action::RaiseTo(300), Action::Fold, Action::Fold] {
            s.apply(a).unwrap();
        }
        s
    }

    /// A menu offering one action, chosen by the seat to act and the state.
    struct Script(fn(&State) -> Action);

    impl abstract_game::Offers for Script {
        fn offer(&self, state: &State, out: &mut Vec<Action>) {
            out.push((self.0)(state));
        }
    }

    /// Both players' values per deal (uniform ranges) on the line the script forces.
    fn forced_values(s: &State, script: Script, dead: f64) -> [f64; 2] {
        let tree = StreetTree::build(s, &script, &[]);
        let leaves = tree
            .nodes
            .iter()
            .map(|n| match n.kind {
                Kind::End => Leaf::Equity,
                _ => Leaf::None,
            })
            .collect();
        let p = Problem {
            tree: &tree,
            weights: uniform(),
            committed: committed(s, &tree),
            dead,
            leaves,
            choices: [1, 1],
            frozen: vec![None; tree.nodes.len()],
        };
        let mut solver = Solver::new(&p);
        solver.iterate();
        solver.values()
    }

    #[test]
    fn a_tables_dead_chips_are_part_of_the_pot_at_every_end() {
        let s = table_root(&[2_000; 4]);
        let tree = StreetTree::build(&s, &Menus::standard(), &[]);
        // The pot of two: the big blind (seat 0) out of position, the opener (seat 1) in.
        assert_eq!(tree.seats, [0, 1]);
        assert_eq!(committed(&s, &tree), [100.0, 300.0]);
        let dead = s.pot() as f64 - 400.0;
        assert_eq!(dead, 50.0);
        let near = |x: f64, y: f64| (x - y).abs() < 1e-9;
        // The big blind folds: the opener takes the whole pot, 450 with the dead 50.
        let [bb, opener] = forced_values(&s, Script(|_| Action::Fold), dead);
        assert!(near(bb, 0.0) && near(opener, 450.0), "{bb} {opener}");
        // The big blind calls and the flop is checked down: the pot is 650, each wins half
        // of it on average (the equity of every hand against every other), the big blind
        // having put in 200 more.
        let [call_bb, call_opener] = forced_values(&s, Script(|_| Action::Call), dead);
        assert!(
            near(call_bb, -200.0 + 325.0) && near(call_opener, 325.0),
            "{call_bb} {call_opener}"
        );
        // The big blind, 1,000 deep, raises all in and the opener calls: 1,000 each, the
        // dead chips with them, so 2,050 at the showdown.
        let short = table_root(&[1_000, 2_000, 2_000, 2_000]);
        let jam = |st: &State| match st.current_player() {
            Some(0) => Action::RaiseTo(st.legal_actions().raise.unwrap().max_to),
            _ => Action::Call,
        };
        let [bb, opener] = forced_values(&short, Script(jam), dead);
        assert!(
            near(bb, -900.0 + 1_025.0) && near(opener, -700.0 + 1_025.0),
            "{bb} {opener}"
        );
        // Without them (the solver before tables) the checked-down pot is 600: each player
        // gets 25 less, and the two share out 400.
        let [bb0, opener0] = forced_values(&s, Script(|_| Action::Call), 0.0);
        assert!(
            near(call_bb - bb0, 25.0) && near(call_opener - opener0, 25.0),
            "{bb0} {opener0}"
        );
    }

    #[test]
    fn a_solved_table_pot_shares_out_the_whole_pot() {
        // The menu's tree from the same root: whatever the strategies, the two players'
        // values add up to the pot with its dead chips, and so the exploitability is a share
        // of that pot (never below 0).
        let s = table_root(&[2_000; 4]);
        let tree = StreetTree::build(&s, &Menus::standard(), &[]);
        assert!(tree.decisions() > 3);
        let tables = vec![equity_share()];
        let mut p = after_a_raise(&tree, &s, [1, 1], &tables);
        p.dead = 50.0;
        assert_eq!(p.pot(), 450.0);
        let mut solver = Solver::new(&p);
        for i in 0..40 {
            solver.iterate();
            if i % 13 == 0 {
                let [a, b] = solver.values();
                assert!((a + b - 450.0).abs() < 1e-9, "{a} + {b}");
            }
        }
        let e = solver.exploitability();
        assert!((-1e-12..1.0).contains(&e), "{e}");
    }
}
