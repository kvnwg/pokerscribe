//! The depth-limited flop: Discounted CFR over every combo of both ranges on the flop's
//! betting, with the hand cut off where the flop ends.
//!
//! The ends of the flop are valued in three ways:
//!
//! - a fold: exactly, with card removal (the same per-card sums as the subgame crate);
//! - an all-in call: exactly, from the showdown equity of every pair of combos over every
//!   turn and river (`equity.rs`);
//! - a leaf, where the flop ends with chips behind (the depth limit): a player picks one of
//!   four continuation strategies for the rest of the hand (the blueprint, and the blueprint
//!   biased toward folding, toward checking or calling, and toward betting or raising). As
//!   in Modicum only the player who is not searching picks and the searching player plays
//!   the blueprint (`choices` 4 and 1); as in Pluribus both pick (4 and 4), neither seeing
//!   the other's pick. A pick is a decision of that player at the leaf; the value of a pair
//!   of picks is the share of the pot the out-of-position player ends up with under that
//!   pair of strategies, looked up by the two hands' flop buckets in the leaf table
//!   (`leaf.rs`). Where the blueprint can't follow the line, the leaf is checked down (the
//!   equity table). Or, with a value network (Phase 9, [`Leaf::Net`]), the leaf is worth
//!   what the network says for both players' ranges there at the current iteration
//!   (`netleaf.rs`), asked once a walk for every such leaf at once; there are no picks.
//!
//! Card removal is exact everywhere: at a leaf, the bucket sums over the whole opposing
//! range are corrected combo by combo for the opposing combos that share a card.
//!
//! At a raked table ([`Problem::rake`], Phase 10) the player who takes the pot pays the rake
//! of the called pot at a fold, an all-in call and a checked-down leaf, and a table leaf's
//! shares are net of the rake (`leaf.rs`): there the two players' shares add up to 1 less
//! the rake's, so the in-position player reads its own ([`Problem::ip_tables`]). The game is
//! then general-sum, and the exploitability is half the NashConv (as `subgame`).
//!
//! The same discounts and update order as the subgame crate (alpha 1.5, beta 0, gamma 2;
//! out of position first). A node can be frozen (the searching player's earlier decisions
//! on the street, when the street is solved again), or restricted ([`Problem::restrict`]:
//! L3's opponent model, as `subgame`'s `Game::restrict`; a node is one or the other).

use rayon::prelude::*;

use crate::cards::{combo_cards, mix, NUM_COMBOS};
use crate::equity::Equity;
use crate::netleaf::{value_at_leaf, LeafNet, LeafQuery};
use crate::street::{Kind, StreetTree};
use nlhe::Card;
pub use subgame::Play;

const ALPHA: f64 = 1.5;
const BETA: f64 = 0.0;
const GAMMA: f64 = 2.0;

/// The continuation strategies a player can pick at a leaf: the blueprint, then biased
/// toward folding, toward checking or calling, toward betting or raising.
pub const LANES: usize = crate::leaf::CHOICES;

/// Those four, and after them a way for each of up to four other files: he goes on as that file does, with its own card groups
/// (`crate::lean`, `lean-ends=files`).
pub const WAYS: usize = 2 * LANES;

/// How one end of the flop is valued.
#[derive(Clone, Debug)]
pub enum Leaf {
    /// Not a leaf.
    None,
    /// Checked down: the showdown equity.
    Equity,
    /// For each pair of picks (`c0` of the out-of-position player, `c1` of the in-position
    /// player, pair `c0 * choices[1] + c1`; a player with one choice plays the blueprint), the
    /// out-of-position player's share of the pot, `[oop bucket][ip bucket][pair]` with the
    /// local bucket numbers of [`Problem`]: a cell's pairs side by side, so one pass over
    /// the cells values every pair of picks.
    Table(Vec<f32>),
    /// Valued by [`Problem::net`] at both players' reaches there (no picks).
    Net,
}

impl Leaf {
    /// A table leaf from one table per pair of picks (`[oop bucket][ip bucket]`, in pair
    /// order), the values rounded to 32-bit floats.
    pub fn from_pairs(tables: &[Vec<f64>]) -> Leaf {
        let cells = tables.first().map_or(0, |t| t.len());
        assert!(
            tables.iter().all(|t| t.len() == cells),
            "tables of one size"
        );
        Leaf::Table(
            (0..cells)
                .flat_map(|cell| tables.iter().map(move |t| t[cell] as f32))
                .collect(),
        )
    }
}

/// The other one of `player` is somebody else for the whole round with the chance `share` (`crate::lean`, `lean-ends=hand`): somebody whose play is known, in the round and after it. With the rest of
/// the chance he is the free player whom the solve looks for. Unlike [`Problem::restricted`] it is one throw for the whole round and not one for each decision, so he brings his own hands, and all that he
/// pays at an end is a number for each hand of `player`, the same in every iteration.
pub struct Beside {
    pub player: usize,
    pub share: f64,
    /// By node: how often each combo of the other one gets there as him, as [`Problem::weights`] counts hands (at node 0 his hands at the start; empty where nobody asks).
    pub there: Vec<Vec<f64>>,
    /// By table leaf: what part of the pot there each combo of `player` gets from his hands on average, by way to go on and combo (`[way][combo]`). Empty elsewhere.
    pub gets: Vec<Vec<f32>>,
}

/// A flop to solve.
pub struct Problem<'a> {
    pub tree: &'a StreetTree,
    /// Each player's combos (lbr indices, sorted) and their weights at the start of the
    /// flop.
    pub combos: [Vec<usize>; 2],
    pub weights: [Vec<f64>; 2],
    /// The pot at the start of the flop.
    pub pot: f64,
    pub equity: &'a Equity,
    /// How each `End` node is valued (indexed by node id).
    pub leaves: Vec<Leaf>,
    /// Each combo's local flop bucket, and the number of local buckets, per player.
    pub buckets: [Vec<u32>; 2],
    pub num_buckets: [usize; 2],
    /// How many continuation strategies each player picks among at the leaves: 1 (it plays
    /// the blueprint) or [`LANES`]. Modicum: the searcher 1 and its opponent 4; Pluribus:
    /// both 4. [`WAYS`] for an opponent with other files' ways beside them.
    pub choices: [usize; 2],
    /// Fixed strategies by node id (`[combo][action]`).
    pub frozen: Vec<Option<Vec<f64>>>,
    /// Restricted decision nodes by node id (empty when none is): the player to act follows
    /// the fixed `[combo][action]` rows with probability p and the strategy the solver learns
    /// otherwise (L3's data-biased response, `docs/research/runs/l3/DESIGN.md`, 5.3). Not part
    /// of the game: the best responses treat these nodes as free, and only the restricted
    /// measure, the solve's stop in a restricted problem, keeps to them. Set with
    /// [`Problem::restrict`]. The leaves' picks aren't among them ([`Problem::plays_on`]).
    pub restricted: Vec<Option<subgame::Restriction>>,
    /// The chance with which each player plays on from every end as the blueprint does, its first continuation, and doesn't pick one
    /// (`crate::lean`, `lean-ends=on`). As a restriction it isn't part of the game: the best responses pick freely, and only the
    /// restricted measure keeps to it. 0 for a free player.
    pub plays_on: [f64; 2],
    /// By node id: at this end such a player goes on by these chances, `[combo][choice]`, and not by its first continuation alone (empty: by that one).
    pub goes_on: Vec<Vec<f64>>,
    /// Moves that hands don't have at a node (`[combo][action]`, true: barred; empty when no
    /// node has any), as `subgame::Game::barred`: part of the game for the player whose hands
    /// they are, his own best response included. Set with [`Problem::bar`].
    pub barred: Vec<Option<Vec<bool>>>,
    /// What values the [`Leaf::Net`] leaves (`None` when there are none).
    pub net: Option<NetSource<'a>>,
    /// The rake, in the hand's chips ([`subgame::Rake::NONE`] for none): the player who
    /// takes the pot at a fold, an all-in call or a checked-down leaf pays it from the called
    /// pot (the pot at the start and twice what the player who put in less put in).
    pub rake: subgame::Rake,
    /// With a rake, the in-position player's pot share at each table leaf, by node id, laid
    /// out as the leaf's [`Leaf::Table`] (empty for other nodes). A raked table's shares add
    /// up to 1 less the rake's share, so neither player's follows from the other's. Without
    /// a rake it is empty and the in-position player's share is 1 less the other's.
    pub ip_tables: Vec<Vec<f32>>,
    /// Somebody with a known play in the other player's place, with some chance. No rake, no network leaves and no restrictions beside him.
    pub beside: Option<Beside>,
}

impl Problem<'_> {
    /// Holds the player to act at decision node `node` to `fixed` (`[combo][action]` for
    /// that player, each row a distribution) with probability `p`, in [0, 1]; at 0 the node
    /// is left (or made) unrestricted, so a solve is the unrestricted one to the bit. Panics
    /// on a node that isn't a decision, is frozen, or a `fixed` that doesn't fit.
    pub fn restrict(&mut self, node: usize, p: f64, fixed: Vec<f64>) {
        assert!(
            (0.0..=1.0).contains(&p),
            "a restriction's probability is in [0, 1]: {p}"
        );
        check_restriction(self, node, &fixed);
        if self.restricted.len() < self.tree.nodes.len() {
            self.restricted.resize(self.tree.nodes.len(), None);
        }
        self.restricted[node] = (p > 0.0).then_some(subgame::Restriction { p, fixed });
    }

    /// The restriction at `node`, if it has one: (p, the fixed `[combo][action]` rows).
    pub fn restricted_at(&self, node: usize) -> Option<(f64, &[f64])> {
        self.restricted
            .get(node)
            .and_then(|r| r.as_ref())
            .map(|r| (r.p, r.fixed.as_slice()))
    }

    /// With what chance a player who plays on without a pick takes way `way` at the end `id` with its hand `h`.
    fn given(&self, player: usize, id: usize, h: usize, way: usize) -> f64 {
        match self.goes_on.get(id) {
            Some(rows) if !rows.is_empty() => rows[h * self.choices[player] + way],
            _ => f64::from(way == 0),
        }
    }

    /// Whether any node is restricted.
    pub fn has_restriction(&self) -> bool {
        self.restricted.iter().any(|r| r.is_some()) || (0..2).any(|q| self.plays_on[q] > 0.0 && self.choices[q] > 1)
    }

    /// Takes moves away from hands at decision node `node`: `rows` is `[combo][action]`, true
    /// for a move that the hand doesn't have. Every hand keeps one at least; a frozen or
    /// restricted node can't be barred.
    pub fn bar(&mut self, node: usize, rows: Vec<bool>) {
        let Kind::Decision { player, actions, .. } = &self.tree.nodes[node].kind else { panic!("only a decision node can be barred: {node}") };
        assert_eq!(rows.len(), self.combos[*player].len() * actions.len());
        assert!(rows.chunks_exact(actions.len()).all(|r| r.iter().any(|&x| !x)), "a hand without a move");
        assert!(self.frozen.get(node).and_then(|f| f.as_ref()).is_none() && self.restricted_at(node).is_none());
        if self.barred.len() < self.tree.nodes.len() {
            self.barred.resize(self.tree.nodes.len(), None);
        }
        self.barred[node] = Some(rows);
    }

    pub fn barred_at(&self, node: usize) -> Option<&[bool]> {
        self.barred.get(node).and_then(|b| b.as_deref())
    }
}

/// Regret matching over the moves that a hand has: what the barred ones got goes to the
/// others in proportion, evenly if those have nothing.
fn without(barred: &[bool], k: usize, rows: &mut [f64]) {
    for (row, bar) in rows.chunks_exact_mut(k).zip(barred.chunks_exact(k)).filter(|x| x.1.contains(&true)) {
        let sum: f64 = row.iter().zip(bar).filter(|x| !x.1).map(|x| *x.0).sum();
        let left = bar.iter().filter(|&&b| !b).count() as f64;
        row.iter_mut().zip(bar).for_each(|(x, &b)| *x = if b { 0.0 } else if sum > 1e-300 { *x / sum } else { 1.0 / left });
    }
}

/// A restriction's node is a decision, not frozen, and its rows fit and are distributions.
fn check_restriction(p: &Problem<'_>, node: usize, fixed: &[f64]) {
    let Kind::Decision {
        player, actions, ..
    } = &p.tree.nodes[node].kind
    else {
        panic!("only a decision node can be restricted: {node}")
    };
    let k = actions.len();
    assert_eq!(
        fixed.len(),
        p.combos[*player].len() * k,
        "a restriction has one row per combo and one entry per action"
    );
    assert!(
        p.frozen.get(node).and_then(|f| f.as_ref()).is_none(),
        "node {node} is frozen: a node is frozen or restricted, not both"
    );
    for (h, row) in fixed.chunks_exact(k).enumerate() {
        let total: f64 = row.iter().sum();
        assert!(
            row.iter().all(|&x| x >= 0.0) && (total - 1.0).abs() < 1e-6,
            "node {node}, combo {h}: a fixed row is a distribution: {row:?}"
        );
    }
}

/// `p * fixed + (1 - p) * row`, in place.
fn mix_in(p: f64, fixed: &[f64], rows: &mut [f64]) {
    for (y, &f) in rows.iter_mut().zip(fixed) {
        *y = p * f + (1.0 - p) * *y;
    }
}

/// What [`Solver::choose`] was asked, and what came out of it so far.
struct Chooser {
    may: Vec<Vec<bool>>,
    least: f64,
    took: Vec<Vec<Option<usize>>>,
}

/// A value network at the leaves, and what it needs besides the reaches.
pub struct NetSource<'a> {
    pub net: &'a dyn LeafNet,
    /// The street's board cards.
    pub board: Vec<Card>,
    /// What each player has behind at the start of the street (the smaller stack).
    pub behind: f64,
}

/// Both players' reaches at every leaf (an `End` node) at one iteration of a solve: the
/// strategies the out-of-position player's walk used then. `reaches[k]` is leaf `ids[k]`'s,
/// over the problem's combos of each player: the ranges a network there is asked with, so a
/// player who doesn't reach the leaf then has its weights at the start of the street, and a
/// leaf neither reaches is left out.
#[derive(Clone, Debug, PartialEq)]
pub struct Harvest {
    pub iteration: u32,
    pub ids: Vec<usize>,
    pub reaches: Vec<[Vec<f64>; 2]>,
}

#[derive(Clone, Debug, Default)]
struct Data {
    regret: Vec<f64>,
    sum: Vec<f64>,
}

pub struct Solver<'a> {
    p: &'a Problem<'a>,
    cards: [Vec<[u8; 2]>; 2],
    /// Where a combo of a player sits in the other player's list, or `u32::MAX`.
    same: [Vec<u32>; 2],
    /// For each combo of a player, the other player's combos that share a card with it: for the reference.
    #[cfg(test)]
    conflicts: [Vec<Vec<u32>>; 2],
    /// The same for the table leaves, a player's combos by bucket ([`Meeting`]).
    meeting: [Meeting; 2],
    /// By node id, a table leaf's shares as the in-position player reads them: `[ip bucket][oop bucket][own pick][other pick]`. The
    /// out-of-position player reads the leaf's own table, which has this order for it.
    turned: Vec<Vec<f32>>,
    /// The equity table with the players the other way round, `[ip combo][oop combo]`; empty when nothing is checked down.
    turned_equity: Vec<f32>,
    /// The strategies the next iteration starts from, when there was one before.
    now: Option<Sigma>,
    /// While it is there, a walk by best response takes its player's moves as it says ([`Solver::choose`]).
    chooser: Option<Chooser>,
    /// With [`Problem::beside`]: what each of its player's combos wins from him at every end, in chips and times the chance to meet him there (`[way][combo]` at a table leaf), by node.
    paid: Vec<Vec<f64>>,
    /// And how often the two meet at all, as [`Solver::total`] counts it for the free one.
    meets_him: f64,
    /// Regrets and strategy sums for decision nodes (the actor's combos).
    data: Vec<Data>,
    /// Each player's picks at the table leaves (its combos, `choices` actions), when it has
    /// more than one.
    leaf: [Vec<Data>; 2],
    total: f64,
    pub iterations: u32,
    pub parallel: bool,
    /// With a seed, the leaves' reaches at one iteration drawn uniformly from those run
    /// (reservoir sampling: iteration `t` replaces the one kept with chance `1 / t`).
    harvest_seed: Option<u64>,
    harvested: Option<Harvest>,
    /// Tests only: the table leaves valued as before their pairs were side by side (a
    /// table per pair, read one at a time), the reference the layout is checked against.
    #[cfg(test)]
    by_pair: Option<Vec<Vec<Vec<f64>>>>,
}

/// A player's combos sorted by bucket, each with the other player's combos that share a card with it.
#[derive(Default)]
struct Meeting {
    /// Bucket, combo, and where its list ends.
    combos: Vec<(u32, u32, u32)>,
    /// The lists one after the other: the other player's combo, in order, and its bucket.
    lists: Vec<(u32, u32)>,
}

impl Meeting {
    fn new(buckets: [&[u32]; 2], conflicts: &[Vec<u32>]) -> Meeting {
        let mut order: Vec<usize> = (0..buckets[0].len()).collect();
        order.sort_by_key(|&i| buckets[0][i]);
        let (mut combos, mut lists) = (Vec::with_capacity(order.len()), Vec::new());
        for i in order {
            lists.extend(conflicts[i].iter().map(|&h| (h, buckets[1][h as usize])));
            combos.push((buckets[0][i], i as u32, lists.len() as u32));
        }
        Meeting { combos, lists }
    }
}

/// `sum += w[row] * x[row]` over the rows in order, for each of several `x`, on the columns `from..from + sum.len()` of a table
/// with `columns` of them.
fn add_rows(w: &[f32], columns: usize, from: usize, xs: &[Vec<f32>], sums: &mut [Vec<f32>]) {
    #[cfg(target_arch = "x86_64")]
    if std::arch::is_x86_feature_detected!("avx2") {
        // SAFETY: the processor has AVX2, asked for one line above.
        return unsafe { add_rows_by_eight(w, columns, from, xs, sums) };
    }
    add_rows_plain(w, columns, from, xs, sums)
}

/// Eight numbers at a time, the same bit for bit: nothing is multiplied and added in one step.
#[cfg(target_arch = "x86_64")]
#[target_feature(enable = "avx2")]
fn add_rows_by_eight(w: &[f32], columns: usize, from: usize, xs: &[Vec<f32>], sums: &mut [Vec<f32>]) {
    add_rows_plain(w, columns, from, xs, sums)
}

#[inline(always)]
fn add_rows_plain(w: &[f32], columns: usize, from: usize, xs: &[Vec<f32>], sums: &mut [Vec<f32>]) {
    let rows = w.len() / columns.max(1);
    let whole = rows / TOGETHER * TOGETHER;
    for first in (0..whole).step_by(TOGETHER) {
        add_some_rows::<TOGETHER>(w, columns, from, first, xs, sums);
    }
    for row in whole..rows {
        add_some_rows::<1>(w, columns, from, row, xs, sums);
    }
}

/// Rows of the equity table added in one pass, and columns kept in registers meanwhile.
const TOGETHER: usize = 8;
const WIDE: usize = 16;

#[inline(always)]
fn add_some_rows<const R: usize>(w: &[f32], columns: usize, from: usize, first: usize, xs: &[Vec<f32>], sums: &mut [Vec<f32>]) {
    for (x, sum) in xs.iter().zip(sums) {
        let x: &[f32; R] = x[first..first + R].try_into().unwrap();
        // Nobody there: every term is 0.
        if x.iter().all(|&x| x == 0.0) {
            continue;
        }
        let rows: [&[f32]; R] = std::array::from_fn(|r| &w[(first + r) * columns + from..][..sum.len()]);
        let whole = sum.len() / WIDE * WIDE;
        for at in (0..whole).step_by(WIDE) {
            let mut y: [f32; WIDE] = sum[at..at + WIDE].try_into().unwrap();
            for r in 0..R {
                let w: &[f32; WIDE] = rows[r][at..at + WIDE].try_into().unwrap();
                for l in 0..WIDE {
                    y[l] += w[l] * x[r];
                }
            }
            sum[at..at + WIDE].copy_from_slice(&y);
        }
        for at in whole..sum.len() {
            for r in 0..R {
                sum[at] += rows[r][at] * x[r];
            }
        }
    }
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

/// The current strategy of `d` (`k` actions), or its average where a combo has one.
fn mixed(d: &Data, k: usize, average: bool) -> Vec<f64> {
    let mut out = vec![0.0; d.regret.len()];
    if !average {
        regret_match(&d.regret, k, &mut out);
        return out;
    }
    for ((s, r), o) in d.sum.chunks_exact(k).zip(d.regret.chunks_exact(k)).zip(out.chunks_exact_mut(k)) {
        let t: f64 = s.iter().sum();
        if t > 0.0 {
            for (y, x) in o.iter_mut().zip(s) {
                *y = x / t;
            }
        } else {
            regret_match(r, k, o);
        }
    }
    out
}

/// A strategy of both players: at every decision node (`[combo][action]`, empty elsewhere),
/// and each player's picks at the table leaves (`[combo][pick]`, empty where it has one
/// choice).
#[derive(Clone, Debug)]
pub struct Sigma {
    pub node: Vec<Vec<f64>>,
    pub leaf: [Vec<Vec<f64>>; 2],
}

#[derive(Clone, Copy, PartialEq)]
enum Mode {
    Update,
    /// A best response, free at restricted nodes.
    Best,
    /// A best response keeping to the restrictions: at a restricted node of its own, p times
    /// the fixed rows' value plus 1 - p times the best action's.
    Held,
}

/// A player's reach at a node. Where the other one acts it is the same on both sides.
type Reach = std::sync::Arc<Vec<f64>>;

/// How a terminal node is evaluated in a walk.
#[derive(Clone, Copy, PartialEq)]
enum Eval {
    Fold,
    Equity,
    Table,
    Net,
}

impl<'a> Solver<'a> {
    pub fn new(p: &'a Problem<'a>) -> Solver<'a> {
        // `restricted` is a public field: a restriction set without `Problem::restrict` is
        // checked as it would have been.
        for (id, r) in p.restricted.iter().enumerate() {
            if let Some(r) = r {
                assert!(
                    r.p > 0.0 && r.p <= 1.0,
                    "node {id}: p {} not in (0, 1]",
                    r.p
                );
                check_restriction(p, id, &r.fixed);
            }
        }
        let cards = [0, 1].map(|q: usize| {
            p.combos[q]
                .iter()
                .map(|&c| combo_cards(c))
                .collect::<Vec<_>>()
        });
        let same = [0, 1].map(|q: usize| {
            p.combos[q]
                .iter()
                .map(|c| {
                    p.combos[1 - q]
                        .binary_search(c)
                        .map_or(u32::MAX, |i| i as u32)
                })
                .collect::<Vec<_>>()
        });
        let conflicts = [0, 1].map(|q: usize| {
            let mut holding: Vec<Vec<u32>> = vec![Vec::new(); 52];
            for (j, c) in cards[1 - q].iter().enumerate() {
                holding[c[0] as usize].push(j as u32);
                holding[c[1] as usize].push(j as u32);
            }
            cards[q]
                .iter()
                .map(|c| {
                    let mut list: Vec<u32> = holding[c[0] as usize]
                        .iter()
                        .chain(&holding[c[1] as usize])
                        .copied()
                        .collect();
                    list.sort_unstable();
                    list.dedup();
                    list
                })
                .collect::<Vec<_>>()
        });
        let data = p
            .tree
            .nodes
            .iter()
            .map(|node| match &node.kind {
                Kind::Decision {
                    player, actions, ..
                } => {
                    let len = p.combos[*player].len() * actions.len();
                    Data {
                        regret: vec![0.0; len],
                        sum: vec![0.0; len],
                    }
                }
                _ => Data::default(),
            })
            .collect();
        for &k in &p.choices {
            assert!(
                k == 1 || k == LANES || k == WAYS,
                "a player picks among 1, {LANES} or {WAYS} at a leaf"
            );
        }
        for rows in p.goes_on.iter().filter(|x| !x.is_empty()) {
            let of = (0..2).find(|&q| p.plays_on[q] > 0.0).expect("somebody who plays on without a pick");
            assert_eq!(rows.len(), p.combos[of].len() * p.choices[of], "a row of ways for each hand");
        }
        for (id, leaf) in p.leaves.iter().enumerate() {
            if let Leaf::Table(q) = leaf {
                assert_eq!(
                    q.len(),
                    p.num_buckets[0] * p.num_buckets[1] * p.choices[0] * p.choices[1],
                    "a value per cell and pair of picks"
                );
                if !p.rake.is_none() {
                    assert_eq!(
                        p.ip_tables.get(id).map_or(0, Vec::len),
                        q.len(),
                        "a raked table leaf has the in-position player's shares too"
                    );
                }
            }
        }
        assert!(
            p.rake.is_none() || p.leaves.iter().all(|l| !matches!(l, Leaf::Net)),
            "network leaves have no raked values"
        );
        let leaf = [0, 1].map(|q: usize| {
            p.leaves
                .iter()
                .map(|leaf| match leaf {
                    Leaf::Table(_) if p.choices[q] > 1 => {
                        let len = p.combos[q].len() * p.choices[q];
                        Data {
                            regret: vec![0.0; len],
                            sum: vec![0.0; len],
                        }
                    }
                    _ => Data::default(),
                })
                .collect::<Vec<_>>()
        });
        let meeting = [0, 1].map(|q: usize| Meeting::new([&p.buckets[q], &p.buckets[1 - q]], &conflicts[q]));
        let mut s = Solver {
            p,
            cards,
            same,
            #[cfg(test)]
            conflicts,
            meeting,
            turned: Vec::new(),
            turned_equity: Vec::new(),
            now: None,
            chooser: None,
            paid: Vec::new(),
            meets_him: 0.0,
            data,
            leaf,
            total: 0.0,
            iterations: 0,
            parallel: false,
            harvest_seed: None,
            harvested: None,
            #[cfg(test)]
            by_pair: None,
        };
        if let Some(n) = &p.net {
            assert!(
                p.leaves.iter().all(|l| !matches!(l, Leaf::Net)) || n.net.board_cards() == n.board.len(),
                "the network values leaves with the street's board"
            );
        }
        assert!(
            p.net.is_some() || p.leaves.iter().all(|l| !matches!(l, Leaf::Net)),
            "network leaves need a network"
        );
        s.turned = (0..p.leaves.len()).map(|id| s.turn_round(id)).collect();
        if (0..p.tree.nodes.len()).any(|id| s.eval_kind(id) == Some(Eval::Equity)) {
            let [n0, n1] = p.equity.n;
            s.turned_equity = vec![0.0; n0 * n1];
            for (i, row) in p.equity.w.chunks_exact(n1).enumerate() {
                row.iter().zip(s.turned_equity.chunks_exact_mut(n0)).for_each(|(&x, to)| to[i] = x);
            }
        }
        let mut met = vec![0.0; p.combos[0].len()];
        s.meets(0, &p.weights[1], &mut met);
        s.total = met.iter().zip(&p.weights[0]).map(|(m, w)| m * w).sum();
        if let Some(beside) = &p.beside {
            s.paid = s.paid_by(beside);
            let mut met = vec![0.0; p.combos[beside.player].len()];
            s.meets(beside.player, &beside.there[0], &mut met);
            s.meets_him = met.iter().zip(&p.weights[beside.player]).map(|(m, w)| m * w).sum();
        }
        s
    }

    /// What each combo of `beside.player` wins from him at every end ([`Solver::paid`]).
    fn paid_by(&self, beside: &Beside) -> Vec<Vec<f64>> {
        let (p, me) = (self.p, beside.player);
        assert!(p.rake.is_none() && p.net.is_none() && !p.has_restriction(), "somebody beside the free player goes with no rake, no network and no restrictions");
        assert!((0.0..=1.0).contains(&beside.share) && beside.there.len() == p.tree.nodes.len() && beside.gets.len() == p.tree.nodes.len());
        let n = p.combos[me].len();
        let met = |id: usize| {
            let mut met = vec![0.0; n];
            self.meets(me, &beside.there[id], &mut met);
            met
        };
        p.tree.nodes.iter().enumerate().map(|(id, node)| {
            let (x, mut out) = (node.put[0].min(node.put[1]), vec![0.0; n]);
            match self.eval_kind(id) {
                None => return Vec::new(),
                Some(Eval::Net) => unreachable!("no network"),
                Some(Eval::Fold) => {
                    let Kind::Fold { folder } = node.kind else { unreachable!("a fold") };
                    let wins = if folder == me { -node.put[me] } else { p.pot + node.put[folder] };
                    out = met(id).into_iter().map(|m| m * wins).collect();
                }
                Some(Eval::Equity) => {
                    let sums = self.equity_sums(me, &[&beside.there[id]]);
                    self.shared(me, x, p.pot + 2.0 * x, false, &met(id), &sums[0], &mut out);
                }
                Some(Eval::Table) => {
                    let (met, gets) = (met(id), &beside.gets[id]);
                    assert_eq!(gets.len(), n * p.choices[me], "a share for each way and combo at a table leaf");
                    return gets.chunks_exact(n).flat_map(|way| way.iter().zip(&met).map(|(&share, m)| m * (share as f64 * (p.pot + 2.0 * x) - x))).collect();
                }
            }
            out
        }).collect()
    }

    /// [`Solver::turned`] at one node.
    fn turn_round(&self, id: usize) -> Vec<f32> {
        let p = self.p;
        let Some(Leaf::Table(q)) = p.leaves.get(id) else {
            return Vec::new();
        };
        // At a raked table the in-position player reads its own shares.
        let q = if p.rake.is_none() { q } else { &p.ip_tables[id] };
        let ([c0, c1], [n0, n1]) = (p.choices, p.num_buckets);
        let mut out = vec![0.0; q.len()];
        for (at, cell) in q.chunks_exact(c0 * c1).enumerate() {
            let to = &mut out[(at % n1 * n0 + at / n1) * c0 * c1..][..c0 * c1];
            for (k, &x) in cell.iter().enumerate() {
                to[k % c1 * c0 + k / c1] = x;
            }
        }
        out
    }

    fn eval_kind(&self, id: usize) -> Option<Eval> {
        match &self.p.tree.nodes[id].kind {
            Kind::Decision { .. } => None,
            Kind::Fold { .. } => Some(Eval::Fold),
            Kind::Showdown => Some(Eval::Equity),
            Kind::End => Some(match self.p.leaves[id] {
                Leaf::Table(_) => Eval::Table,
                Leaf::Net => Eval::Net,
                _ => Eval::Equity,
            }),
        }
    }

    /// For each combo of `player`, the opposing reach it can meet.
    fn meets(&self, player: usize, opp: &[f64], out: &mut [f64]) {
        let o = 1 - player;
        let mut all = 0.0;
        let mut with = [0.0f64; 52];
        for (r, c) in opp.iter().zip(&self.cards[o]) {
            all += r;
            with[c[0] as usize] += r;
            with[c[1] as usize] += r;
        }
        for (i, c) in self.cards[player].iter().enumerate() {
            let s = self.same[player][i];
            let both = if s == u32::MAX { 0.0 } else { opp[s as usize] };
            out[i] = all - with[c[0] as usize] - with[c[1] as usize] + both;
        }
    }

    /// The out-of-position player's share of the pot summed over the opposing reach, for
    /// several reaches at once (one pass over the equity table): for `player` 0,
    /// `out[t][i] = sum_j W[i][j] r_t[j]`; for player 1, `out[t][j] = sum_i W[i][j] r_t[i]`. The terms of a sum are added in the
    /// order of the opposing combos.
    fn equity_sums(&self, player: usize, reaches: &[&[f64]]) -> Vec<Vec<f64>> {
        if reaches.is_empty() {
            return Vec::new();
        }
        let e = self.p.equity;
        let (w, n) = (if player == 0 { &self.turned_equity } else { &e.w }, e.n[player]);
        let r32: Vec<Vec<f32>> = reaches
            .iter()
            .map(|r| r.iter().map(|&x| x as f32).collect())
            .collect();
        let columns = |from: usize, many: usize| -> Vec<Vec<f32>> {
            let mut sums = vec![vec![0f32; many]; r32.len()];
            add_rows(w, n, from, &r32, &mut sums);
            sums
        };
        const CHUNK: usize = 128;
        let parts: Vec<Vec<Vec<f32>>> = if self.parallel {
            (0..n.div_ceil(CHUNK)).into_par_iter().map(|c| columns(c * CHUNK, CHUNK.min(n - c * CHUNK))).collect()
        } else {
            vec![columns(0, n)]
        };
        (0..r32.len()).map(|t| parts.iter().flat_map(|p| p[t].iter().map(|&x| x as f64)).collect()).collect()
    }

    /// A table leaf's values for `player`, against the opposing reach `opp` and the
    /// opponent's picks `opp_picks` (`[combo][pick]`, empty when it has one choice): with
    /// one choice, `player`'s value goes to `out`; with several, each pick's value goes to
    /// `picks_out` (`[pick][combo]`).
    ///
    /// For a pick `i` of `player`, the out-of-position share summed over the opposing reach
    /// is `sum_j sum_h Q_ij(b(me), b(h)) r(h) s_j(h)` over the opponent's picks `j` and the
    /// opposing combos `h` that share no card with the player's combo, `s_j(h)` the share of
    /// `h` that picks `j`. It is done in one pass for every pair of picks at once: the reach
    /// by bucket for each pair, the sums by bucket over the cells (a cell's pairs side by
    /// side), then each combo's card-sharing combos taken off. Each pair's sums add the same
    /// terms in the same order as a pass per pair did (the bucket order, then the
    /// card-sharing combos in order, then the opponent's picks in order), so the values are
    /// the same bit for bit; a pass may add a zero that the other left out, which can only
    /// change the sign of a zero sum, and that is gone once the picks are added from 0.
    fn table_leaf(
        &self,
        id: usize,
        player: usize,
        opp: &[f64],
        opp_picks: &[f64],
        out: &mut [f64],
        picks_out: &mut [f64],
    ) {
        #[cfg(test)]
        if let Some(tables) = &self.by_pair {
            return self.table_leaf_by_pair(
                &tables[id],
                id,
                player,
                opp,
                opp_picks,
                out,
                picks_out,
            );
        }
        let Leaf::Table(q) = &self.p.leaves[id] else {
            unreachable!("a table leaf")
        };
        let q = if player == 0 { q } else { &self.turned[id] };
        match (self.p.choices[player], self.p.choices[1 - player]) {
            (1, 1) => self.table_leaf_with::<1, 1>(q, id, player, opp, opp_picks, out, picks_out),
            (1, LANES) => self.table_leaf_with::<1, LANES>(q, id, player, opp, opp_picks, out, picks_out),
            (LANES, 1) => self.table_leaf_with::<LANES, 1>(q, id, player, opp, opp_picks, out, picks_out),
            (LANES, LANES) => self.table_leaf_with::<LANES, LANES>(q, id, player, opp, opp_picks, out, picks_out),
            (1, WAYS) => self.table_leaf_with::<1, WAYS>(q, id, player, opp, opp_picks, out, picks_out),
            (WAYS, 1) => self.table_leaf_with::<WAYS, 1>(q, id, player, opp, opp_picks, out, picks_out),
            (LANES, WAYS) => self.table_leaf_with::<LANES, WAYS>(q, id, player, opp, opp_picks, out, picks_out),
            (WAYS, LANES) => self.table_leaf_with::<WAYS, LANES>(q, id, player, opp, opp_picks, out, picks_out),
            k => unreachable!("{k:?} picks"),
        }
    }

    /// [`Solver::table_leaf`] with `M` picks of the player and `T` of the other one.
    #[allow(clippy::too_many_arguments)]
    fn table_leaf_with<const M: usize, const T: usize>(
        &self,
        q: &[f32],
        id: usize,
        player: usize,
        opp: &[f64],
        opp_picks: &[f64],
        out: &mut [f64],
        picks_out: &mut [f64],
    ) {
        let p = self.p;
        let node = &p.tree.nodes[id];
        let x = node.put[0].min(node.put[1]);
        let n = out.len();
        let mut met = vec![0.0; n];
        self.meets(player, opp, &mut met);
        let mut oop = vec![0.0f64; M * n];
        self.table_sums::<M, T>(q, player, opp, opp_picks, &mut oop);
        // The out-of-position share over the whole reach (the player's own share at a raked
        // table); `shared` makes it a value. A table's shares are already net of the rake.
        let pot = p.pot + 2.0 * x;
        let own = !p.rake.is_none();
        for (i, share) in oop.chunks_exact(n.max(1)).enumerate().take(M) {
            if M == 1 {
                self.shared(player, x, pot, own, &met, share, out);
            } else {
                let to = &mut picks_out[i * n..(i + 1) * n];
                self.shared(player, x, pot, own, &met, share, to);
            }
        }
        if M > 1 {
            out.fill(0.0);
        }
    }

    /// The shares at a table leaf over the opposing reach, `[own pick][combo]`: `q` is the leaf's table as `player` reads it.
    fn table_sums<const M: usize, const T: usize>(&self, q: &[f32], player: usize, opp: &[f64], opp_picks: &[f64], oop: &mut [f64]) {
        #[cfg(target_arch = "x86_64")]
        if std::arch::is_x86_feature_detected!("avx2") {
            // SAFETY: the processor has AVX2, asked for one line above.
            return unsafe { self.table_sums_by_four::<M, T>(q, player, opp, opp_picks, oop) };
        }
        self.table_sums_plain::<M, T>(q, player, opp, opp_picks, oop)
    }

    /// Four numbers at a time, the same bit for bit: nothing is multiplied and added in one step.
    #[cfg(target_arch = "x86_64")]
    #[target_feature(enable = "avx2")]
    fn table_sums_by_four<const M: usize, const T: usize>(&self, q: &[f32], player: usize, opp: &[f64], opp_picks: &[f64], oop: &mut [f64]) {
        self.table_sums_plain::<M, T>(q, player, opp, opp_picks, oop)
    }

    #[inline(always)]
    fn table_sums_plain<const M: usize, const T: usize>(&self, q: &[f32], player: usize, opp: &[f64], opp_picks: &[f64], oop: &mut [f64]) {
        let p = self.p;
        let o = 1 - player;
        // The opposing reach split by the opponent's pick.
        let split = |(h, &r): (usize, &f64)| -> [f64; T] { std::array::from_fn(|j| if T == 1 { r } else { r * opp_picks[h * T + j] }) };
        let reach: Vec<[f64; T]> = opp.iter().enumerate().map(split).collect();
        // By the opponent's bucket, the combos in order; and the buckets it reaches.
        let mut by = vec![[0.0f64; T]; p.num_buckets[o]];
        for (r, &b) in reach.iter().zip(&p.buckets[o]) {
            for (y, r) in by[b as usize].iter_mut().zip(r) {
                *y += r;
            }
        }
        let live: Vec<(usize, [f64; T])> = by.into_iter().enumerate().filter(|(_, r)| r.iter().any(|&r| r != 0.0)).collect();
        let wide = p.num_buckets[o] * M * T;
        let (mut bucket, mut row, mut all) = (u32::MAX, &q[..0], [[0.0f64; T]; M]);
        let (mut from, n) = (0, oop.len() / M);
        for &(b, i, to) in &self.meeting[player].combos {
            // The sums over the opponent's buckets in order, once a bucket of the player's.
            if b != bucket {
                (bucket, row, all) = (b, &q[b as usize * wide..][..wide], [[0.0; T]; M]);
                for (at, r) in &live {
                    let cell = &row[at * M * T..][..M * T];
                    for m in 0..M {
                        for j in 0..T {
                            all[m][j] += cell[m * T + j] as f64 * r[j];
                        }
                    }
                }
            }
            // Less the opposing combos that share a card with the combo.
            let mut s = all;
            for &(h, at) in &self.meeting[player].lists[from..to as usize] {
                let (cell, r) = (&row[at as usize * M * T..][..M * T], &reach[h as usize]);
                for m in 0..M {
                    for j in 0..T {
                        s[m][j] -= cell[m * T + j] as f64 * r[j];
                    }
                }
            }
            from = to as usize;
            // Then each of its picks over the opponent's picks.
            for (m, s) in s.iter().enumerate() {
                oop[m * n + i as usize] = s.iter().fold(0.0, |a, x| a + x);
            }
        }
    }

    /// The tables of every table leaf one pair at a time (`[node][pair][oop bucket][ip
    /// bucket]`), for the reference.
    #[cfg(test)]
    fn tables_by_pair(p: &Problem<'_>) -> Vec<Vec<Vec<f64>>> {
        let pairs = p.choices[0] * p.choices[1];
        p.leaves
            .iter()
            .map(|leaf| match leaf {
                Leaf::Table(q) => (0..pairs)
                    .map(|k| q.iter().skip(k).step_by(pairs).map(|&v| v as f64).collect())
                    .collect(),
                _ => Vec::new(),
            })
            .collect()
    }

    /// Tests only: value the table leaves one pair of picks at a time, as before.
    #[cfg(test)]
    fn by_pair(mut self) -> Self {
        self.by_pair = Some(Solver::tables_by_pair(self.p));
        self
    }

    /// `sum_j Q(i, j) r[j]` over the opposing combos `j` that share no card with `i`, for
    /// every combo `i` of `player`, with `Q` the leaf table `q` (out of position by in
    /// position, by local bucket) seen from `player`'s side. The reference: the code before
    /// the pairs were side by side.
    #[cfg(test)]
    fn table_sum(&self, player: usize, q: &[f64], opp: &[f64], out: &mut [f64]) {
        let p = self.p;
        let o = 1 - player;
        let n1 = p.num_buckets[1];
        let cell = |mine: usize, theirs: usize| -> f64 {
            if player == 0 {
                q[mine * n1 + theirs]
            } else {
                q[theirs * n1 + mine]
            }
        };
        let mut by = vec![0.0; p.num_buckets[o]];
        for (r, &b) in opp.iter().zip(&p.buckets[o]) {
            by[b as usize] += r;
        }
        let t: Vec<f64> = (0..p.num_buckets[player])
            .map(|bm| {
                by.iter()
                    .enumerate()
                    .filter(|(_, &r)| r != 0.0)
                    .map(|(bo, &r)| cell(bm, bo) * r)
                    .sum()
            })
            .collect();
        for (i, slot) in out.iter_mut().enumerate() {
            let bm = p.buckets[player][i] as usize;
            let mut s = t[bm];
            for &j in &self.conflicts[player][i] {
                let r = opp[j as usize];
                if r != 0.0 {
                    s -= cell(bm, p.buckets[o][j as usize] as usize) * r;
                }
            }
            *slot = s;
        }
    }

    /// Values where each player has put in `x` more than at the start and `oop` is the
    /// out-of-position share summed over the reach met: `-x met + kept mine`, with `kept`
    /// the pot (`pot + 2x`) less any rake its winner pays from it. `own` says `oop` is
    /// already the player's own share (a raked table leaf); else the in-position player's
    /// is the reach met less the other's.
    #[allow(clippy::too_many_arguments)]
    fn shared(
        &self,
        player: usize,
        x: f64,
        kept: f64,
        own: bool,
        met: &[f64],
        oop: &[f64],
        out: &mut [f64],
    ) {
        for ((o, m), s) in out.iter_mut().zip(met).zip(oop) {
            let mine = if player == 0 || own { *s } else { m - s };
            *o = -x * m + kept * mine;
        }
    }

    /// [`Solver::table_leaf`] as it was before the pairs were side by side, a pass per pair
    /// of picks over its own table (`qs[pair][oop bucket][ip bucket]`): the reference.
    #[cfg(test)]
    #[allow(clippy::too_many_arguments)]
    fn table_leaf_by_pair(
        &self,
        qs: &[Vec<f64>],
        id: usize,
        player: usize,
        opp: &[f64],
        opp_picks: &[f64],
        out: &mut [f64],
        picks_out: &mut [f64],
    ) {
        let p = self.p;
        let o = 1 - player;
        let (mine, theirs) = (p.choices[player], p.choices[o]);
        let node = &p.tree.nodes[id];
        let x = node.put[0].min(node.put[1]);
        let n = out.len();
        let mut met = vec![0.0; n];
        self.meets(player, opp, &mut met);
        // The opposing reach split by the opponent's pick.
        let parts: Vec<Vec<f64>> = if theirs == 1 {
            vec![opp.to_vec()]
        } else {
            (0..theirs)
                .map(|j| {
                    (0..opp.len())
                        .map(|h| opp[h] * opp_picks[h * theirs + j])
                        .collect()
                })
                .collect()
        };
        let mut sums = vec![0.0; n];
        let mut oop = vec![0.0; n];
        for i in 0..mine {
            oop.fill(0.0);
            for (j, part) in parts.iter().enumerate() {
                let (c0, c1) = if player == 0 { (i, j) } else { (j, i) };
                self.table_sum(player, &qs[c0 * p.choices[1] + c1], part, &mut sums);
                for (a, b) in oop.iter_mut().zip(&sums) {
                    *a += b;
                }
            }
            // The out-of-position share over the whole reach; `shared` makes it a value.
            let pot = p.pot + 2.0 * x;
            if mine == 1 {
                self.shared(player, x, pot, false, &met, &oop, out);
            } else {
                let to = &mut picks_out[i * n..(i + 1) * n];
                self.shared(player, x, pot, false, &met, &oop, to);
            }
        }
        if mine > 1 {
            out.fill(0.0);
        }
    }

    /// The current (or average) strategy at every decision node, and each player's picks
    /// at the leaves.
    fn strategies(&self, average: bool) -> Sigma {
        let nodes = self.p.tree.nodes.len();
        let mut sigma = Sigma { node: vec![Vec::new(); nodes], leaf: [0, 1].map(|q: usize| vec![Vec::new(); self.leaf[q].len()]) };
        for player in 0..2 {
            self.strategy_of(player, average, &mut sigma);
        }
        sigma
    }

    /// The current strategy of one player, whose regrets have changed, put into `sigma`.
    fn renew(&self, sigma: &mut Sigma, player: usize) {
        self.strategy_of(player, false, sigma);
    }

    fn strategy_of(&self, player: usize, average: bool, sigma: &mut Sigma) {
        let p = self.p;
        for (id, node) in p.tree.nodes.iter().enumerate() {
            let actions = match &node.kind {
                Kind::Decision { player: q, actions, .. } if *q == player => actions,
                _ => continue,
            };
            if let Some(f) = p.frozen.get(id).and_then(|f| f.as_ref()) {
                sigma.node[id].clone_from(f);
                continue;
            }
            let mut rows = mixed(&self.data[id], actions.len(), average);
            if let Some((q, fixed)) = p.restricted_at(id) {
                mix_in(q, fixed, &mut rows);
            }
            if let Some(barred) = p.barred_at(id) {
                without(barred, actions.len(), &mut rows);
            }
            sigma.node[id] = rows;
        }
        for (id, (d, to)) in self.leaf[player].iter().zip(&mut sigma.leaf[player]).enumerate() {
            if !d.regret.is_empty() {
                let k = p.choices[player];
                *to = mixed(d, k, average);
                let q = p.plays_on[player];
                if q > 0.0 {
                    for (i, x) in to.iter_mut().enumerate() {
                        *x = (1.0 - q) * *x + q * p.given(player, id, i / k, i % k);
                    }
                }
            }
        }
    }

    /// Reach of each player at every node under `sigma`.
    fn reaches(&self, sigma: &Sigma) -> [Vec<Reach>; 2] {
        let p = self.p;
        let nodes = &p.tree.nodes;
        let mut reach = [0, 1].map(|q: usize| vec![Reach::new(p.weights[q].clone()); nodes.len()]);
        for id in 0..nodes.len() {
            if let Kind::Decision {
                player, children, ..
            } = &nodes[id].kind
            {
                let k = children.len();
                for (a, &c) in children.iter().enumerate() {
                    for q in 0..2 {
                        reach[q][c] = if q == *player {
                            let rows = sigma.node[id].chunks_exact(k);
                            Reach::new(reach[q][id].iter().zip(rows).map(|(r, s)| r * s[a]).collect())
                        } else {
                            reach[q][id].clone()
                        };
                    }
                }
            }
        }
        reach
    }

    /// The values of every terminal node for `player` (and each pick's value at the leaves
    /// when `player` has picks).
    fn terminal_values(
        &self,
        player: usize,
        sigma: &Sigma,
        reach: &[Vec<Reach>; 2],
    ) -> (Vec<Vec<f64>>, Vec<Vec<f64>>) {
        let p = self.p;
        let nodes = &p.tree.nodes;
        let o = 1 - player;
        let n = p.combos[player].len();
        let mut values = vec![Vec::new(); nodes.len()];
        let mut lane_values = vec![Vec::new(); nodes.len()];
        // Showdowns and checked-down leaves: one pass over the equity table.
        let eq_ids: Vec<usize> = (0..nodes.len())
            .filter(|&id| self.eval_kind(id) == Some(Eval::Equity))
            .collect();
        let eq_reach: Vec<&[f64]> = eq_ids.iter().map(|&id| &reach[o][id][..]).collect();
        let sums = self.equity_sums(player, &eq_reach);
        for (&id, oop) in eq_ids.iter().zip(&sums) {
            let node = &nodes[id];
            let mut met = vec![0.0; n];
            self.meets(player, &reach[o][id], &mut met);
            let mut v = vec![0.0; n];
            let x = node.put[0].min(node.put[1]);
            let pot = p.pot + 2.0 * x;
            let kept = pot - p.rake.amount(pot);
            self.shared(player, x, kept, false, &met, oop, &mut v);
            values[id] = v;
        }
        // Network leaves: one call for all of them.
        let net_ids: Vec<usize> = (0..nodes.len())
            .filter(|&id| self.eval_kind(id) == Some(Eval::Net))
            .collect();
        if !net_ids.is_empty() {
            for (id, v) in self.net_values(player, &net_ids, reach) {
                values[id] = v;
            }
        }
        // Folds and table leaves, node by node.
        let rest: Vec<usize> = (0..nodes.len())
            .filter(|&id| matches!(self.eval_kind(id), Some(Eval::Fold) | Some(Eval::Table)))
            .collect();
        let eval = |&id: &usize| -> (Vec<f64>, Vec<f64>) {
            let node = &nodes[id];
            let mut v = vec![0.0; n];
            match node.kind {
                Kind::Fold { folder } => {
                    let u = if folder == player {
                        -node.put[player]
                    } else {
                        p.pot + node.put[folder] - p.rake.amount(p.pot + 2.0 * node.put[folder])
                    };
                    self.meets(player, &reach[o][id], &mut v);
                    v.iter_mut().for_each(|x| *x *= u);
                    (v, Vec::new())
                }
                _ => {
                    let mut lv = if p.choices[player] > 1 {
                        vec![0.0; p.choices[player] * n]
                    } else {
                        Vec::new()
                    };
                    let opp_picks = &sigma.leaf[o][id];
                    self.table_leaf(id, player, &reach[o][id], opp_picks, &mut v, &mut lv);
                    (v, lv)
                }
            }
        };
        let evaluated: Vec<(Vec<f64>, Vec<f64>)> = if self.parallel {
            rest.par_iter().map(eval).collect()
        } else {
            rest.iter().map(eval).collect()
        };
        for (&id, (v, lv)) in rest.iter().zip(evaluated) {
            values[id] = v;
            lane_values[id] = lv;
        }
        if let Some(beside) = p.beside.as_ref().filter(|b| b.player == player) {
            for (id, paid) in self.paid.iter().enumerate().filter(|x| !x.1.is_empty()) {
                let to = if lane_values[id].is_empty() { &mut values[id] } else { &mut lane_values[id] };
                to.iter_mut().zip(paid).for_each(|(v, x)| *v = (1.0 - beside.share) * *v + beside.share * x);
            }
        }
        (values, lane_values)
    }

    /// The values of the network leaves `ids` for `player`, from one call of the network
    /// with both players' reaches there. A player whose reach at a leaf is 0 everywhere is
    /// given its range at the start of the street instead (the values of its combos still
    /// count for its regrets); where the opponent's is 0 every value is 0.
    fn net_values(
        &self,
        player: usize,
        ids: &[usize],
        reach: &[Vec<Reach>; 2],
    ) -> Vec<(usize, Vec<f64>)> {
        let p = self.p;
        let src = p.net.as_ref().expect("network leaves have a network");
        let o = 1 - player;
        let n = p.combos[player].len();
        let full = |q: usize, r: &[f64]| -> Vec<f64> {
            let mut out = vec![0.0; NUM_COMBOS];
            for (&c, &x) in p.combos[q].iter().zip(r) {
                out[c] = x;
            }
            out
        };
        let mut asked: Vec<(usize, f64, f64, [Vec<f64>; 2])> = Vec::new();
        let mut out = Vec::with_capacity(ids.len());
        for &id in ids {
            let node = &p.tree.nodes[id];
            let x = node.put[0].min(node.put[1]);
            if reach[o][id].iter().all(|&r| r == 0.0) {
                out.push((id, vec![0.0; n]));
                continue;
            }
            let ranges = [0, 1].map(|q| {
                if reach[q][id].iter().all(|&r| r == 0.0) {
                    full(q, &p.weights[q])
                } else {
                    full(q, &reach[q][id])
                }
            });
            asked.push((id, p.pot + 2.0 * x, src.behind - x, ranges));
        }
        let queries: Vec<LeafQuery<'_>> = asked
            .iter()
            .map(|(_, pot, behind, r)| LeafQuery {
                board: &src.board,
                pot: *pot,
                behind: *behind,
                ranges: [&r[0], &r[1]],
            })
            .collect();
        let answers = src.net.values(&queries);
        for ((id, leaf_pot, _, _), cv) in asked.iter().zip(answers) {
            let opp = &reach[o][*id];
            let total: f64 = opp.iter().sum();
            let mut met = vec![0.0; n];
            self.meets(player, opp, &mut met);
            let v = (0..n)
                .map(|i| {
                    let c = p.combos[player][i];
                    value_at_leaf(met[i], p.pot, *leaf_pot, total, cv[player][c])
                })
                .collect();
            out.push((*id, v));
        }
        out
    }

    /// Keeps the leaves' reaches under `sigma` when the reservoir draw at this iteration
    /// says so.
    fn maybe_harvest(&mut self, sigma: &Sigma) {
        let Some(seed) = self.harvest_seed else {
            return;
        };
        if !harvest_keeps(seed, self.iterations as u64) {
            return;
        }
        let reach = self.reaches(sigma);
        let mut ids = Vec::new();
        let mut reaches = Vec::new();
        for id in 0..self.p.tree.nodes.len() {
            if !matches!(self.p.tree.nodes[id].kind, Kind::End) {
                continue;
            }
            let zero = [0, 1].map(|q| reach[q][id].iter().all(|&r| r == 0.0));
            if zero[0] && zero[1] {
                continue;
            }
            // As a network there is asked ([`Solver::net_values`]).
            ids.push(id);
            reaches.push([0, 1].map(|q| {
                if zero[q] {
                    self.p.weights[q].clone()
                } else {
                    reach[q][id].to_vec()
                }
            }));
        }
        self.harvested = Some(Harvest {
            iteration: self.iterations,
            ids,
            reaches,
        });
    }

    /// One walk for `player`: regrets and sums (`Update`), or a best response's values
    /// against `sigma` (`Best`). Returns the root values for every combo of `player`.
    fn walk(&mut self, player: usize, sigma: &Sigma, mode: Mode, t: f64) -> Vec<f64> {
        let p = self.p;
        let nodes = &p.tree.nodes;
        let reach = self.reaches(sigma);
        let n = p.combos[player].len();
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
                    // The player's pick of a continuation strategy.
                    let lv = &lane_values[id];
                    let s = &sigma.leaf[player][id];
                    let k = p.choices[player];
                    let q = p.plays_on[player];
                    let mut v = vec![0.0; n];
                    for (h, x) in v.iter_mut().enumerate() {
                        let best = || (0..k).map(|l| lv[l * n + h]).fold(f64::MIN, f64::max);
                        *x = match mode {
                            Mode::Best => best(),
                            Mode::Held if q > 0.0 => q * (0..k).map(|l| p.given(player, id, h, l) * lv[l * n + h]).sum::<f64>() + (1.0 - q) * best(),
                            Mode::Held => best(),
                            Mode::Update => (0..k).map(|l| s[h * k + l] * lv[l * n + h]).sum(),
                        };
                    }
                    if mode == Mode::Update {
                        // Who plays on as the blueprint does with some chance learns with the rest, as at a restricted node.
                        let free = (q > 0.0).then(|| mixed(&self.leaf[player][id], k, false));
                        let played = free.as_deref().unwrap_or(s);
                        let own = &reach[player][id];
                        let d = &mut self.leaf[player][id];
                        for h in 0..n {
                            let base = match free {
                                Some(_) => (0..k).map(|l| played[h * k + l] * lv[l * n + h]).sum(),
                                None => v[h],
                            };
                            for l in 0..k {
                                let i = h * k + l;
                                d.sum[i] += weight * own[h] * played[i];
                                let r = d.regret[i];
                                d.regret[i] = r * if r > 0.0 { keep_pos } else { keep_neg }
                                    + (lv[l * n + h] - base);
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
                        let held = match mode {
                            Mode::Held => p.restricted_at(id),
                            _ => None,
                        };
                        let barred = p.barred_at(id);
                        let mut chooser = self.chooser.as_mut().filter(|c| !c.may[id].is_empty());
                        for (h, x) in v.iter_mut().enumerate() {
                            if let Some(c) = &mut chooser {
                                let (mix, worth) = (&s[h * k..(h + 1) * k], |a: usize| values[children[a]][h]);
                                let now = (0..k).map(|a| mix[a] * worth(a)).sum();
                                let best = (0..k).filter(|&a| c.may[id][a] && mix[a] >= c.least).max_by(|&a, &b| worth(a).total_cmp(&worth(b)));
                                let best = best.filter(|&a| worth(a) > now);
                                *x = best.map_or(now, worth);
                                c.took[id].push(best);
                                continue;
                            }
                            *x = match (mode, held) {
                                (Mode::Held, Some((q, fixed))) => {
                                    let best = children
                                        .iter()
                                        .map(|&c| values[c][h])
                                        .fold(f64::MIN, f64::max);
                                    let follow: f64 = children
                                        .iter()
                                        .enumerate()
                                        .map(|(a, &c)| fixed[h * k + a] * values[c][h])
                                        .sum();
                                    q * follow + (1.0 - q) * best
                                }
                                (Mode::Best | Mode::Held, _) if !frozen => children
                                    .iter()
                                    .enumerate()
                                    .filter(|x| barred.is_none_or(|b| !b[h * k + x.0]))
                                    .map(|(_, &c)| values[c][h])
                                    .fold(f64::MIN, f64::max),
                                _ => children
                                    .iter()
                                    .enumerate()
                                    .map(|(a, &c)| s[h * k + a] * values[c][h])
                                    .sum(),
                            };
                        }
                        if mode == Mode::Update && !frozen {
                            // At a restricted node `s` is the mixture, whose value `v` is
                            // passed up; the regrets and the average are the free part's,
                            // its regrets against its own value (as `subgame`'s).
                            let free = p.restricted_at(id).map(|_| mixed(&self.data[id], k, false));
                            let (played, baseline) = match &free {
                                Some(f) => {
                                    let vf: Vec<f64> = (0..n)
                                        .map(|h| {
                                            children
                                                .iter()
                                                .enumerate()
                                                .map(|(a, &c)| f[h * k + a] * values[c][h])
                                                .sum()
                                        })
                                        .collect();
                                    (f.as_slice(), vf)
                                }
                                None => (s.as_slice(), Vec::new()),
                            };
                            let baseline: &[f64] = if free.is_some() { &baseline } else { &v };
                            let own = &reach[player][id];
                            let d = &mut self.data[id];
                            for h in 0..n {
                                for (a, &c) in children.iter().enumerate() {
                                    let i = h * k + a;
                                    d.sum[i] += weight * own[h] * played[i];
                                    let r = d.regret[i];
                                    d.regret[i] = r * if r > 0.0 { keep_pos } else { keep_neg }
                                        + (values[c][h] - baseline[h]);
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

    /// One iteration: out of position, then in position against the new strategy.
    pub fn iterate(&mut self) {
        self.iterations += 1;
        let t = self.iterations as f64;
        let mut sigma = self.now.take().unwrap_or_else(|| self.strategies(false));
        for player in 0..2 {
            if player == 0 {
                self.maybe_harvest(&sigma);
            }
            self.walk(player, &sigma, Mode::Update, t);
            // Only this player's regrets have changed.
            self.renew(&mut sigma, player);
        }
        self.now = Some(sigma);
    }

    /// The average strategy at every decision node and each player's picks at the leaves.
    pub fn average(&self) -> Sigma {
        self.strategies(true)
    }

    /// The current strategy (the last iteration's regrets, matched).
    pub fn current(&self) -> Sigma {
        self.strategies(false)
    }

    /// What `player` gets per deal (in chips, the start pot counted as nobody's) against
    /// `sigma`: by best response with `Best` (free at restricted nodes) or `Held` (keeping to
    /// the restrictions), by `sigma` itself with `Update`.
    fn value_against(&mut self, player: usize, sigma: &Sigma, mode: Mode) -> f64 {
        let root = if mode != Mode::Update {
            self.walk(player, sigma, mode, 1.0)
        } else {
            // A plain evaluation: walk with updates turned off by a copy of the data.
            let saved = (self.data.clone(), self.leaf.clone());
            let it = self.iterations;
            let v = self.walk(player, sigma, Mode::Update, 0.0);
            (self.data, self.leaf) = saved;
            self.iterations = it;
            v
        };
        root.iter()
            .zip(&self.p.weights[player])
            .map(|(v, w)| v * w)
            .sum::<f64>()
            / self.total
    }

    /// What a best response wins playing as `player` against the average strategy, in
    /// chips per deal.
    pub fn best_response(&mut self, player: usize) -> f64 {
        let sigma = self.average();
        self.value_against(player, &sigma, Mode::Best)
    }

    /// What a best response wins playing as `player` against `sigma`, in chips per deal, free
    /// at restricted nodes (as an opponent is). L3's best-response passes
    /// (`docs/research/runs/l3/DESIGN.md`, 5.4) measure the reference solve's strategy and the
    /// restricted one's this way, on a problem whose weights for `player` are the range both
    /// passes share.
    pub fn best_response_to(&mut self, player: usize, sigma: &Sigma) -> f64 {
        self.value_against(player, sigma, Mode::Best)
    }

    /// [`Solver::best_response_to`], keeping to the problem's restrictions: at a node held with
    /// probability 1 the player follows the fixed rows, and it plays its best everywhere else,
    /// its picks at the leaves included.
    pub fn held_response_to(&mut self, player: usize, sigma: &Sigma) -> f64 {
        self.value_against(player, sigma, Mode::Held)
    }

    /// Of the moves that `player` makes in `sigma` at least `least` of the time with a hand, and that `may` holds at the node, the one that is worth the most against the other player's
    /// `sigma`, if it is worth more than the mix; `None` where the mix stays, by node and hand. What a move is worth counts that the player goes on choosing so after it, and takes the best pick at the
    /// leaves. `may` is empty at every node where the player keeps to `sigma`.
    pub fn choose(&mut self, player: usize, sigma: &Sigma, may: Vec<Vec<bool>>, least: f64) -> Vec<Vec<Option<usize>>> {
        let took = vec![Vec::new(); may.len()];
        self.chooser = Some(Chooser { may, least, took });
        self.walk(player, sigma, Mode::Best, 1.0);
        self.chooser.take().expect("it was put there").took
    }

    /// What `player` gets per deal when both players follow `sigma`.
    pub fn value_of(&mut self, player: usize, sigma: &Sigma) -> f64 {
        self.value_against(player, sigma, Mode::Update)
    }

    /// L3's gifts (`docs/research/runs/l3/DESIGN.md`, 5.4), as `subgame::exploit::gift_table`
    /// gives them: at each decision node of `player`, for each action a, what taking it gives
    /// away against `sigma`, in chips per pair of hands reaching the node,
    ///
    /// ```text
    /// u(I, a) = Σ_h r(h) σ̃(a | h) [v(I, h) - v(I, a, h)] / Σ_h r(h) σ̃(a | h) M(h)
    /// g(I, a) = u(I, a) - Σ_b P(b) u(I, b)
    /// ```
    ///
    /// r the player's reach at I (weights included), σ̃ its rows in `sigma` with `floor`
    /// spread over the node's actions, v the counterfactual values (the other player's reach
    /// weighed in; `sigma`'s picks at the leaves), v(I, h) = Σ_a σ(a | h) v(I, a, h), and M(h)
    /// the other player's reach at I that can meet h, P(b) the action's probability at I. A
    /// player who follows `sigma` gives nothing on average at any `floor`
    /// (`subgame::exploit::centre_gifts`). `None` at every other node; at `floor` 0, 0 for an
    /// action no hand reaches.
    pub fn gift_table(&self, player: usize, sigma: &Sigma, floor: f64) -> Vec<Option<Vec<f64>>> {
        let p = self.p;
        let nodes = &p.tree.nodes;
        let reach = self.reaches(sigma);
        let n = p.combos[player].len();
        let (mut values, lane_values) = self.terminal_values(player, sigma, &reach);
        let mut out = vec![None; nodes.len()];
        for id in (0..nodes.len()).rev() {
            match &nodes[id].kind {
                Kind::End if !lane_values[id].is_empty() => {
                    let lv = &lane_values[id];
                    let s = &sigma.leaf[player][id];
                    let k = p.choices[player];
                    values[id] = (0..n)
                        .map(|h| (0..k).map(|l| s[h * k + l] * lv[l * n + h]).sum())
                        .collect();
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
                            *x = children
                                .iter()
                                .enumerate()
                                .map(|(a, &c)| s[h * k + a] * values[c][h])
                                .sum();
                        }
                        let mut mass = vec![0.0; n];
                        self.meets(player, &reach[1 - player][id], &mut mass);
                        let own = &reach[player][id];
                        let mut table: Vec<f64> = children
                            .iter()
                            .enumerate()
                            .map(|(a, &c)| {
                                let (mut num, mut den) = (0.0, 0.0);
                                for h in 0..n {
                                    let w = own[h] * ((1.0 - floor) * s[h * k + a] + floor / k as f64);
                                    num += w * (v[h] - values[c][h]);
                                    den += w * mass[h];
                                }
                                if den > 0.0 {
                                    num / den
                                } else {
                                    0.0
                                }
                            })
                            .collect();
                        let taken: Vec<f64> = (0..k)
                            .map(|a| (0..n).map(|h| own[h] * s[h * k + a] * mass[h]).sum())
                            .collect();
                        subgame::exploit::centre_gifts(&mut table, &taken);
                        out[id] = Some(table);
                    } else {
                        for &c in children {
                            for (x, y) in v.iter_mut().zip(&values[c]) {
                                *x += y;
                            }
                        }
                    }
                    values[id] = v;
                }
                _ => {}
            }
        }
        out
    }

    /// What each player wins per deal when both play the average strategy.
    pub fn values(&mut self) -> [f64; 2] {
        let sigma = self.average();
        [
            self.value_against(0, &sigma, Mode::Update),
            self.value_against(1, &sigma, Mode::Update),
        ]
    }

    /// Exploitability of the average strategy as a share of the pot (in a restricted
    /// problem, the restricted measure: [`Solver::exploitability_of`]).
    pub fn exploitability(&mut self) -> f64 {
        let sigma = self.average();
        self.exploitability_of(&sigma)
    }

    /// Exploitability of `sigma` as a share of the pot. With a rake, half its NashConv (the
    /// sum of both players' best-response gains), as `subgame` reports: the two values add
    /// up to the pot less the rake `sigma` pays, so they are walked too. In a problem with
    /// restricted nodes, the restricted measure, the solve's stop: how far `sigma` is from
    /// the restricted game's equilibrium, the restricted player's best response keeping to
    /// the restrictions. What a free opponent could take is
    /// [`Solver::unrestricted_exploitability_of`].
    pub fn exploitability_of(&mut self, sigma: &Sigma) -> f64 {
        let mode = if self.p.has_restriction() {
            Mode::Held
        } else {
            Mode::Best
        };
        self.measure(sigma, mode)
    }

    /// [`Solver::exploitability_of`] with best responses free at restricted nodes, as an
    /// opponent is. The same number in a problem without restrictions.
    pub fn unrestricted_exploitability_of(&mut self, sigma: &Sigma) -> f64 {
        self.measure(sigma, Mode::Best)
    }

    /// What `beside.player` wins by `sigma` from him alone, his chance to be there not yet counted in.
    fn won_from_him(&self, beside: &Beside, sigma: &Sigma) -> f64 {
        let (p, me) = (self.p, beside.player);
        let n = p.combos[me].len();
        let mut values: Vec<Vec<f64>> = vec![Vec::new(); p.tree.nodes.len()];
        for (id, node) in p.tree.nodes.iter().enumerate().rev() {
            let mut v = vec![0.0; n];
            match &node.kind {
                Kind::Decision { player, children, .. } => {
                    for (a, &child) in children.iter().enumerate() {
                        let below = std::mem::take(&mut values[child]);
                        for (h, x) in v.iter_mut().enumerate() {
                            *x += below[h] * if *player == me { sigma.node[id][h * children.len() + a] } else { 1.0 };
                        }
                    }
                }
                _ if self.paid[id].len() == n => v.clone_from(&self.paid[id]),
                _ => {
                    let k = p.choices[me];
                    for (h, x) in v.iter_mut().enumerate() {
                        *x = (0..k).map(|way| sigma.leaf[me][id][h * k + way] * self.paid[id][way * n + h]).sum();
                    }
                }
            }
            values[id] = v;
        }
        values[0].iter().zip(&p.weights[me]).map(|(v, w)| v * w).sum()
    }

    fn measure(&mut self, sigma: &Sigma, best: Mode) -> f64 {
        if let Some(beside) = &self.p.beside {
            // How much more the two could win, each by its best answer to `sigma`, in the game in which one of them meets both the free player and him.
            let (p, me, free) = (self.p, beside.player, 1.0 - beside.share);
            let from_him = beside.share * self.won_from_him(beside, sigma);
            let [ours, his] = [me, 1 - me].map(|q| self.walk(q, sigma, Mode::Best, 1.0).iter().zip(&p.weights[q]).map(|(v, w)| v * w).sum::<f64>());
            let more = ours - from_him - free * (p.pot * self.total - his);
            return more / 2.0 / p.pot / (free * self.total + beside.share * self.meets_him);
        }
        let b0 = self.value_against(0, sigma, best);
        let b1 = self.value_against(1, sigma, best);
        if self.p.rake.is_none() {
            return (b0 + b1 - self.p.pot) / 2.0 / self.p.pot;
        }
        let v0 = self.value_against(0, sigma, Mode::Update);
        let v1 = self.value_against(1, sigma, Mode::Update);
        (b0 + b1 - v0 - v1) / 2.0 / self.p.pot
    }
}

/// Whether the harvest with seed `seed` keeps iteration `t` (from 1), replacing the one
/// kept before: with chance `1 / t`, so the one kept at the end is any of those run with the
/// same chance (reservoir sampling of one).
pub fn harvest_keeps(seed: u64, t: u64) -> bool {
    mix(seed ^ mix(t)) % t == 0
}

/// A finished flop solve.
pub struct Solution {
    /// The strategy played (the average, or the last iteration's: [`Play`]) at every
    /// decision node (`[combo][action]`, empty elsewhere).
    pub strategy: Vec<Vec<f64>>,
    /// With [`Play::Final`]: the average beside it, laid out the same way.
    pub average: Option<Vec<Vec<f64>>>,
    /// Each player's picks at the leaves under that strategy (`[combo][pick]`).
    pub picks: [Vec<Vec<f64>>; 2],
    pub iterations: u32,
    /// Exploitability of the strategy played, as a share of the pot (in a restricted
    /// problem, the restricted measure: [`Solver::exploitability_of`]).
    pub exploitability: f64,
    pub elapsed_ms: f64,
    /// The leaves' reaches at one iteration, when asked for ([`solve_with`]).
    pub harvest: Option<Harvest>,
    /// The deadline stopped the solve before its target and its cap ([`solve_until`]).
    pub clock_stopped: bool,
}

/// Solves to `target` (share of the pot, checked at iterations 8, 12, 16, ... as the
/// subgame crate does) or `max_iterations`, whichever comes first, and plays the average
/// strategy.
pub fn solve(problem: &Problem<'_>, target: f64, max_iterations: u32, parallel: bool) -> Solution {
    solve_as(problem, target, max_iterations, parallel, Play::Average)
}

/// [`solve`], playing the average strategy or the last iteration's. The stop is the same
/// either way: the average's exploitability against `target`.
pub fn solve_as(
    problem: &Problem<'_>,
    target: f64,
    max_iterations: u32,
    parallel: bool,
    play: Play,
) -> Solution {
    solve_with(problem, target, max_iterations, parallel, play, None)
}

/// [`solve_as`], and with `harvest` a seed, the leaves' reaches at one iteration drawn
/// uniformly from those run ([`Harvest`]). The solve is the same either way.
pub fn solve_with(
    problem: &Problem<'_>,
    target: f64,
    max_iterations: u32,
    parallel: bool,
    play: Play,
    harvest: Option<u64>,
) -> Solution {
    solve_until(
        problem,
        target,
        max_iterations,
        parallel,
        play,
        harvest,
        None,
    )
}

/// [`solve_with`] with a clock guard: no iteration starts that, by the mean so far, wouldn't
/// leave room for one more and the last check before `deadline` (as `subgame`'s time
/// budget). Without a deadline the solve is [`solve_with`]'s.
pub fn solve_until(
    problem: &Problem<'_>,
    target: f64,
    max_iterations: u32,
    parallel: bool,
    play: Play,
    harvest: Option<u64>,
    deadline: Option<std::time::Instant>,
) -> Solution {
    let start = std::time::Instant::now();
    let mut s = Solver::new(problem);
    s.parallel = parallel;
    s.harvest_seed = harvest;
    run(s, target, max_iterations, play, start, deadline)
}

/// The iterations of [`solve_as`] on a solver made for it.
fn run(
    mut s: Solver<'_>,
    target: f64,
    max_iterations: u32,
    play: Play,
    start: std::time::Instant,
    deadline: Option<std::time::Instant>,
) -> Solution {
    let mut next = 8;
    let mut last;
    let mut iterating = std::time::Duration::ZERO;
    let mut clock_stopped = false;
    loop {
        let t0 = std::time::Instant::now();
        s.iterate();
        iterating += t0.elapsed();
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
        // Another iteration, then the last check (about one more), must still fit.
        if let Some(d) = deadline {
            if std::time::Instant::now() + 3 * iterating / s.iterations > d {
                clock_stopped = true;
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
        average: (play == Play::Final).then(|| s.average().node),
        picks: sigma.leaf,
        iterations: s.iterations,
        exploitability,
        elapsed_ms: start.elapsed().as_secs_f64() * 1000.0,
        harvest: s.harvested.take(),
        clock_stopped,
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::cards::{card_mask, combo_cards, mix, NUM_COMBOS};
    use crate::equity::flop_equity;
    use crate::street::tests::{c, hand};
    use abstract_game::Menus;

    /// `n` combos not on the flop, chosen by `seed`, sorted.
    fn combos(n: usize, seed: u64, dead: u64) -> Vec<usize> {
        let mut out: Vec<usize> = (0..NUM_COMBOS)
            .filter(|&i| {
                let [a, b] = combo_cards(i);
                dead & (1 << a | 1 << b) == 0
            })
            .map(|i| (mix(seed ^ i as u64), i))
            .collect::<std::collections::BTreeMap<_, _>>()
            .into_values()
            .take(n)
            .collect();
        out.sort_unstable();
        out
    }

    struct Setup {
        tree: StreetTree,
        combos: [Vec<usize>; 2],
        equity: Equity,
    }

    fn setup() -> Setup {
        let flop = [c("Kh"), c("7d"), c("2c")];
        let dead = card_mask(&flop);
        let tree = StreetTree::build(&hand(&[]), &Menus::standard(), &[]);
        let combos = [combos(50, 1, dead), combos(50, 2, dead)];
        let equity = flop_equity(&flop, [&combos[0], &combos[1]]);
        Setup {
            tree,
            combos,
            equity,
        }
    }

    /// The table of a pair of picks (`c0` out of position, `c1` in position).
    type Table<'a> = &'a dyn Fn(usize, usize) -> Vec<f64>;

    /// The setup's flop, each player picking among `choices` at the leaves: valued by
    /// `table` (one bucket per combo), or checked down.
    fn problem<'a>(s: &'a Setup, choices: [usize; 2], table: Option<Table<'_>>) -> Problem<'a> {
        let n = [s.combos[0].len(), s.combos[1].len()];
        let leaves = s
            .tree
            .nodes
            .iter()
            .map(|node| match (&node.kind, table) {
                (Kind::End, Some(f)) => Leaf::from_pairs(
                    &(0..choices[0])
                        .flat_map(|c0| (0..choices[1]).map(move |c1| f(c0, c1)))
                        .collect::<Vec<_>>(),
                ),
                (Kind::End, None) => Leaf::Equity,
                _ => Leaf::None,
            })
            .collect();
        Problem {
            tree: &s.tree,
            combos: s.combos.clone(),
            weights: [vec![1.0; n[0]], vec![1.0; n[1]]],
            pot: 200.0,
            equity: &s.equity,
            leaves,
            buckets: [(0..n[0] as u32).collect(), (0..n[1] as u32).collect()],
            num_buckets: n,
            choices,
            frozen: Vec::new(),
            restricted: Vec::new(),
            net: None,
            rake: subgame::Rake::NONE,
            ip_tables: Vec::new(),
            beside: None,
            barred: Vec::new(),
            plays_on: [0.0; 2],
            goes_on: Vec::new(),
        }
    }

    /// The equity, plus `bonus(c0, c1)` to the out-of-position share.
    fn equity_table<'a>(
        s: &'a Setup,
        bonus: impl Fn(usize, usize) -> f64 + 'a,
    ) -> impl Fn(usize, usize) -> Vec<f64> + 'a {
        move |c0, c1| {
            s.equity
                .w
                .iter()
                .map(|&w| w as f64 + bonus(c0, c1))
                .collect()
        }
    }

    /// Each player's picks at a reached leaf, weighted by how often its combos get there
    /// (card removal included): `[pick]`, or `None` where nobody gets there.
    fn pick_shares(
        solver: &Solver<'_>,
        sigma: &Sigma,
        player: usize,
        id: usize,
    ) -> Option<Vec<f64>> {
        let p = solver.p;
        let k = p.choices[player];
        let reach = solver.reaches(sigma);
        let n = p.combos[player].len();
        let mut met = vec![0.0; n];
        solver.meets(player, &reach[1 - player][id], &mut met);
        let weight: Vec<f64> = (0..n).map(|h| reach[player][id][h] * met[h]).collect();
        let total: f64 = weight.iter().sum();
        if total < 1e-6 {
            return None;
        }
        let picks = &sigma.leaf[player][id];
        Some(
            (0..k)
                .map(|l| (0..n).map(|h| weight[h] * picks[h * k + l]).sum::<f64>() / total)
                .collect(),
        )
    }

    fn table_leaves(s: &Setup) -> Vec<usize> {
        (0..s.tree.nodes.len())
            .filter(|&id| matches!(s.tree.nodes[id].kind, Kind::End))
            .collect()
    }

    /// A wide flop at 200 big blinds: `n` combos a player (every seventh at weight 0), `nb`
    /// local buckets each (by a hash of the combo), the equity table, and the tree.
    struct Wide {
        tree: StreetTree,
        combos: [Vec<usize>; 2],
        weights: [Vec<f64>; 2],
        equity: Equity,
        buckets: [Vec<u32>; 2],
        nb: [usize; 2],
    }

    fn wide(n: usize, nb: usize) -> Wide {
        let flop = [c("Kh"), c("7d"), c("2c")];
        let dead = card_mask(&flop);
        let config = nlhe::Config::new(&[20_000, 20_000], 50, 100, 0, 0).unwrap();
        let deal = nlhe::Deal::new(
            &[[c("As"), c("Ad")], [c("9c"), c("8c")]],
            [c("Kh"), c("7d"), c("2c"), c("Js"), c("4h")],
        )
        .unwrap();
        let mut start = nlhe::State::new(&config, deal).unwrap();
        for a in [nlhe::Action::Call, nlhe::Action::Check] {
            start.apply(a).unwrap();
        }
        let tree = StreetTree::build(&start, &Menus::standard(), &[]);
        let combos = [combos(n, 3, dead), combos(n, 4, dead)];
        let equity = flop_equity(&flop, [&combos[0], &combos[1]]);
        let weights = [0, 1].map(|q: usize| {
            (0..n)
                .map(|i| {
                    if i % 7 == 3 {
                        0.0
                    } else {
                        0.2 + (mix(i as u64 ^ (q as u64) << 20) % 1000) as f64 / 1250.0
                    }
                })
                .collect()
        });
        let buckets = [0, 1].map(|q: usize| {
            combos[q]
                .iter()
                .map(|&i| (mix(i as u64 ^ 0xb0c ^ (q as u64) << 30) % nb as u64) as u32)
                .collect::<Vec<_>>()
        });
        // Every local bucket has a combo.
        for b in &buckets {
            for k in 0..nb as u32 {
                assert!(b.contains(&k), "bucket {k} is empty");
            }
        }
        Wide {
            tree,
            combos,
            weights,
            equity,
            buckets,
            nb: [nb, nb],
        }
    }

    /// The wide flop, each player picking among `choices`, every leaf a random table but
    /// every fifth, which is checked down.
    fn wide_problem<'a>(w: &'a Wide, choices: [usize; 2], seed: u64) -> Problem<'a> {
        let pairs = choices[0] * choices[1];
        let cells = w.nb[0] * w.nb[1];
        let mut ends = 0;
        let leaves = w
            .tree
            .nodes
            .iter()
            .enumerate()
            .map(|(id, node)| match node.kind {
                Kind::End => {
                    ends += 1;
                    if ends % 5 == 0 {
                        return Leaf::Equity;
                    }
                    Leaf::Table(
                        (0..cells * pairs)
                            .map(|k| {
                                let h = mix(seed ^ mix((id * 1_000_003 + k) as u64));
                                (h >> 40) as f32 / (1u64 << 24) as f32 * 1.6 - 0.3
                            })
                            .collect(),
                    )
                }
                _ => Leaf::None,
            })
            .collect();
        Problem {
            tree: &w.tree,
            combos: w.combos.clone(),
            weights: w.weights.clone(),
            pot: 200.0,
            equity: &w.equity,
            leaves,
            buckets: w.buckets.clone(),
            num_buckets: w.nb,
            choices,
            frozen: Vec::new(),
            restricted: Vec::new(),
            net: None,
            rake: subgame::Rake::NONE,
            ip_tables: Vec::new(),
            beside: None,
            barred: Vec::new(),
            plays_on: [0.0; 2],
            goes_on: Vec::new(),
        }
    }

    fn bits(v: &[f64]) -> Vec<u64> {
        v.iter().map(|x| x.to_bits()).collect()
    }

    /// Two solves with the same strategies, picks and exploitability, to the last bit.
    fn assert_same_bits(a: &Solution, b: &Solution, what: &str) {
        assert_eq!(a.iterations, b.iterations, "{what}");
        assert_eq!(
            a.exploitability.to_bits(),
            b.exploitability.to_bits(),
            "{what}: {} {}",
            a.exploitability,
            b.exploitability
        );
        assert_eq!(a.strategy.len(), b.strategy.len());
        for (x, y) in a.strategy.iter().zip(&b.strategy) {
            assert_eq!(bits(x), bits(y), "{what}");
        }
        for q in 0..2 {
            for (x, y) in a.picks[q].iter().zip(&b.picks[q]) {
                assert_eq!(bits(x), bits(y), "{what}");
            }
        }
    }

    /// The solve with the table leaves valued a pair of picks at a time, as before.
    fn solve_by_pair(
        p: &Problem<'_>,
        target: f64,
        max: u32,
        parallel: bool,
        play: Play,
    ) -> Solution {
        let mut s = Solver::new(p).by_pair();
        s.parallel = parallel;
        run(s, target, max, play, std::time::Instant::now(), None)
    }

    #[test]
    fn the_pairs_side_by_side_solve_as_a_table_per_pair_did_bit_for_bit() {
        let w = wide(240, 37);
        for choices in [[LANES, 1], [1, LANES], [LANES, LANES], [1, 1]] {
            let p = wide_problem(&w, choices, 11);
            let tables = p
                .leaves
                .iter()
                .filter(|l| matches!(l, Leaf::Table(_)))
                .count();
            assert!(tables >= 5, "{tables}");
            for play in [Play::Average, Play::Final] {
                for parallel in [false, true] {
                    let what = format!("{choices:?} {play:?} parallel {parallel}");
                    let a = solve_as(&p, 0.0, 40, parallel, play);
                    let b = solve_by_pair(&p, 0.0, 40, parallel, play);
                    assert_same_bits(&a, &b, &what);
                    assert!(a.exploitability.is_finite() && a.exploitability > -1e-9);
                }
            }
            // Stopped by the target, as the agent's solves are.
            let a = solve_as(&p, 0.02, 400, true, Play::Average);
            let b = solve_by_pair(&p, 0.02, 400, true, Play::Average);
            assert_same_bits(&a, &b, &format!("{choices:?} to a target"));
        }
    }

    #[test]
    fn the_small_flops_solve_as_a_table_per_pair_did_bit_for_bit() {
        // The tests' own tables (a bucket per combo), with and without a frozen node.
        let s = setup();
        let f = equity_table(&s, |c0, c1| {
            0.02 * (c0 as f64 - c1 as f64) + 0.01 * (c0 * c1) as f64
        });
        for choices in [[LANES, 1], [1, LANES], [LANES, LANES]] {
            let mut p = problem(&s, choices, Some(&f));
            for frozen in [false, true] {
                if frozen {
                    let Kind::Decision { actions, .. } = &s.tree.nodes[0].kind else {
                        panic!("a decision")
                    };
                    let k = actions.len();
                    let mut fixed = vec![0.0; s.combos[0].len() * k];
                    for (h, row) in fixed.chunks_exact_mut(k).enumerate() {
                        row[h % k] = 0.75;
                        row[(h + 1) % k] += 0.25;
                    }
                    p.frozen = vec![None; s.tree.nodes.len()];
                    p.frozen[0] = Some(fixed);
                }
                let a = solve_as(&p, 0.0, 30, false, Play::Average);
                let b = solve_by_pair(&p, 0.0, 30, false, Play::Average);
                assert_same_bits(&a, &b, &format!("{choices:?} frozen {frozen}"));
            }
        }
    }

    /// Reaches with nobody, somebody and everybody there, for `n` combos.
    fn some_reaches(n: usize, seed: u64) -> Vec<Vec<f64>> {
        let share = |k: u64, h: usize| (mix(seed ^ mix(k << 32 | h as u64)) % 100_000) as f64 / 77_777.0;
        (0..4u64)
            .map(|k| (0..n).map(|h| if k == 0 || (k < 3 && (h / 9 + h) as u64 % (k + 2) != 0) { 0.0 } else { share(k, h) }).collect())
            .collect()
    }

    #[test]
    fn the_checked_down_ends_add_the_same_terms_in_the_same_order() {
        // More combos than a chunk, and no multiple of the rows and columns taken together.
        let w = wide(301, 37);
        let p = wide_problem(&w, [LANES, LANES], 5);
        let (e, mut solver) = (&w.equity, Solver::new(&p));
        for player in 0..2 {
            let reaches = some_reaches(e.n[1 - player], 21 + player as u64);
            let given: Vec<&[f64]> = reaches.iter().map(|r| &r[..]).collect();
            // One combo after the other, the opposing combos in order.
            let slow = |r: &Vec<f64>| -> Vec<f64> {
                let term = |i: usize, j: usize| e.w[if player == 0 { i * e.n[1] + j } else { j * e.n[1] + i }] * r[j] as f32;
                (0..e.n[player]).map(|i| (0..r.len()).fold(0f32, |a, j| a + term(i, j)) as f64).collect()
            };
            for parallel in [false, true] {
                solver.parallel = parallel;
                let fast = solver.equity_sums(player, &given);
                assert_eq!(fast.len(), reaches.len());
                for (a, r) in fast.iter().zip(&reaches) {
                    assert_eq!(bits(a), bits(&slow(r)), "player {player} parallel {parallel}");
                }
            }
            assert!(solver.equity_sums(player, &[]).is_empty());
        }
    }

    #[test]
    fn a_processor_without_wide_registers_gets_the_same_sums() {
        // `table_sums` and `add_rows` take the wide ones where there are any.
        fn check<const M: usize, const T: usize>(w: &Wide) {
            let p = wide_problem(w, [M, T], 9);
            let solver = Solver::new(&p);
            let id = p.leaves.iter().position(|l| matches!(l, Leaf::Table(_))).unwrap();
            let Leaf::Table(q) = &p.leaves[id] else { unreachable!() };
            let n = w.combos[0].len();
            let picks: Vec<f64> = (0..n * T).map(|k| (mix(k as u64) % 1000) as f64 / 1000.0).collect();
            for opp in some_reaches(n, 3) {
                let (mut a, mut b) = (vec![0.0; M * n], vec![0.0; M * n]);
                solver.table_sums::<M, T>(q, 0, &opp, &picks, &mut a);
                solver.table_sums_plain::<M, T>(q, 0, &opp, &picks, &mut b);
                assert_eq!(bits(&a), bits(&b), "{M} and {T} picks");
            }
        }
        let w = wide(301, 37);
        check::<1, 1>(&w);
        check::<1, LANES>(&w);
        check::<LANES, 1>(&w);
        check::<LANES, LANES>(&w);
        let e = &w.equity;
        let xs: Vec<Vec<f32>> = some_reaches(e.n[0], 8).iter().map(|r| r.iter().map(|&x| x as f32).collect()).collect();
        let (mut a, mut b) = (vec![vec![0f32; 77]; xs.len()], vec![vec![0f32; 77]; xs.len()]);
        add_rows(&e.w, e.n[1], 130, &xs, &mut a);
        add_rows_plain(&e.w, e.n[1], 130, &xs, &mut b);
        assert!(a.iter().flatten().any(|&x| x != 0.0));
        assert!(a.iter().flatten().map(|x| x.to_bits()).eq(b.iter().flatten().map(|x| x.to_bits())));
    }

    #[test]
    fn exploitability_falls_to_the_target() {
        let s = setup();
        let p = problem(&s, [1, 1], None);
        let early = solve(&p, 0.0, 10, false);
        let late = solve(&p, 0.0, 300, false);
        assert!(late.exploitability >= -1e-9);
        assert!(late.exploitability < early.exploitability);
        assert!(late.exploitability < 0.005, "{}", late.exploitability);
        let parallel = solve(&p, 0.0, 300, true);
        assert_eq!(parallel.strategy.len(), late.strategy.len());
        for (a, b) in parallel.strategy.iter().zip(&late.strategy) {
            for (x, y) in a.iter().zip(b) {
                assert!((x - y).abs() < 1e-6);
            }
        }
    }

    /// 10% of the called pot, at most 30 chips: it bites at both ends of the setup's tree.
    const RAKE: subgame::Rake = subgame::Rake::new(1_000, Some(30.0));

    #[test]
    fn a_raked_flop_takes_the_rake_of_the_called_pot_from_the_winner() {
        // The same strategies, with and without the rake: at a fold the winner gets the pot
        // less the rake of the called pot (the folder's chips matched), and the folder loses
        // what it put in either way; at a showdown or a checked-down leaf each player's share
        // is of the pot less its rake.
        let s = setup();
        let plain = problem(&s, [1, 1], None);
        let raked = Problem {
            rake: RAKE,
            ..problem(&s, [1, 1], None)
        };
        let mut a = Solver::new(&plain);
        let b = Solver::new(&raked);
        for _ in 0..20 {
            a.iterate();
        }
        let sigma = a.strategies(false);
        let reach = a.reaches(&sigma);
        let close = |x: f64, y: f64| (x - y).abs() <= 1e-9 * (1.0 + y.abs());
        let (mut folds, mut shows, mut capped) = (0, 0, 0);
        for player in 0..2 {
            let (va, _) = a.terminal_values(player, &sigma, &reach);
            let (vb, _) = b.terminal_values(player, &sigma, &reach);
            let n = s.combos[player].len();
            let mut met = vec![0.0; n];
            for (id, node) in s.tree.nodes.iter().enumerate() {
                a.meets(player, &reach[1 - player][id], &mut met);
                match node.kind {
                    Kind::Fold { folder } => {
                        folds += 1;
                        let r = RAKE.amount(200.0 + 2.0 * node.put[folder]);
                        for h in 0..n {
                            let want = if folder == player {
                                va[id][h]
                            } else {
                                va[id][h] - r * met[h]
                            };
                            assert!(close(vb[id][h], want), "{} {want}", vb[id][h]);
                        }
                    }
                    Kind::Showdown | Kind::End => {
                        shows += 1;
                        let x = node.put[0].min(node.put[1]);
                        let pot = 200.0 + 2.0 * x;
                        let r = RAKE.amount(pot);
                        capped += (r == 30.0) as usize;
                        assert!(r > 0.0);
                        for h in 0..n {
                            // Plain: -x m + pot e; raked: -x m + (pot - r) e.
                            let e = (va[id][h] + x * met[h]) / pot;
                            let want = va[id][h] - r * e;
                            assert!(close(vb[id][h], want), "{} {want}", vb[id][h]);
                        }
                    }
                    _ => {}
                }
            }
        }
        assert!(folds > 0 && shows > 0 && capped > 0 && capped < shows);
    }

    /// Raked tables of the equity: at each leaf, each player's share of the leaf's pot is
    /// its equity in what the rake leaves (`ip` the in-position player's).
    fn raked_equity_leaves(s: &Setup, choices: [usize; 2], ip: bool) -> Vec<Leaf> {
        s.tree
            .nodes
            .iter()
            .map(|node| match node.kind {
                Kind::End => {
                    let pot = 200.0 + 2.0 * node.put[0].min(node.put[1]);
                    let kept = (pot - RAKE.amount(pot)) / pot;
                    let share: Vec<f64> = s
                        .equity
                        .w
                        .iter()
                        .map(|&w| kept * if ip { 1.0 - w as f64 } else { w as f64 })
                        .collect();
                    Leaf::from_pairs(&vec![share; choices[0] * choices[1]])
                }
                _ => Leaf::None,
            })
            .collect()
    }

    #[test]
    fn raked_tables_of_the_raked_equity_give_the_raked_check_downs() {
        // As `leaf_tables_of_the_equity_give_the_checked_down_values` at a raked table: each
        // player reads its own share, and the two add up to what the rake leaves.
        let s = setup();
        let plain = Problem {
            rake: RAKE,
            ..problem(&s, [1, 1], None)
        };
        for choices in [[1, 1], [LANES, 1], [1, LANES], [LANES, LANES]] {
            let ip_tables = raked_equity_leaves(&s, choices, true)
                .into_iter()
                .map(|l| match l {
                    Leaf::Table(q) => q,
                    _ => Vec::new(),
                })
                .collect();
            let tables = Problem {
                leaves: raked_equity_leaves(&s, choices, false),
                ip_tables,
                beside: None,
                rake: RAKE,
                ..problem(&s, choices, None)
            };
            let mut a = Solver::new(&plain);
            let mut b = Solver::new(&tables);
            for _ in 0..20 {
                a.iterate();
                b.iterate();
            }
            let sigma = b.strategies(false);
            let reach = b.reaches(&sigma);
            for player in 0..2 {
                let (va, _) = a.terminal_values(player, &sigma, &reach);
                let (vb, picks) = b.terminal_values(player, &sigma, &reach);
                let n = s.combos[player].len();
                let close = |x: f64, y: f64| (x - y).abs() <= 1e-4 * (1.0 + y.abs());
                for id in table_leaves(&s) {
                    let want = &va[id];
                    if choices[player] > 1 {
                        for l in 0..LANES {
                            for h in 0..n {
                                let x = picks[id][l * n + h];
                                assert!(close(x, want[h]), "{choices:?} {x} {}", want[h]);
                            }
                        }
                    } else {
                        for (&x, &y) in vb[id].iter().zip(want) {
                            assert!(close(x, y), "{choices:?} {x} {y}");
                        }
                    }
                }
            }
        }
    }

    #[test]
    fn a_raked_flop_solves_to_a_small_nash_conv() {
        // Half the NashConv, as the exploitability without a rake: it falls to the target.
        let s = setup();
        let p = Problem {
            rake: RAKE,
            ..problem(&s, [1, 1], None)
        };
        let early = solve(&p, 0.0, 10, false);
        let late = solve(&p, 0.0, 300, false);
        assert!(late.exploitability >= -1e-9);
        assert!(late.exploitability < early.exploitability);
        assert!(late.exploitability < 0.005, "{}", late.exploitability);
        // The rake changes the play.
        let unraked = solve(&problem(&s, [1, 1], None), 0.0, 300, false);
        assert!(unraked
            .strategy
            .iter()
            .zip(&late.strategy)
            .any(|(a, b)| a.iter().zip(b).any(|(x, y)| (x - y).abs() > 1e-3)));
    }

    #[test]
    fn leaf_tables_of_the_equity_give_the_checked_down_values() {
        // One bucket per combo and every table the equity: a leaf is worth exactly what a
        // check-down is, card removal included, for both players, any reach, and whoever
        // picks.
        let s = setup();
        let plain = problem(&s, [1, 1], None);
        let f = equity_table(&s, |_, _| 0.0);
        for choices in [[LANES, 1], [1, LANES], [LANES, LANES]] {
            let tables = problem(&s, choices, Some(&f));
            let mut a = Solver::new(&plain);
            let mut b = Solver::new(&tables);
            for _ in 0..20 {
                a.iterate();
                b.iterate();
            }
            let sigma = b.strategies(false);
            let reach = b.reaches(&sigma);
            for player in 0..2 {
                let (va, _) = a.terminal_values(player, &sigma, &reach);
                let (vb, picks) = b.terminal_values(player, &sigma, &reach);
                let n = s.combos[player].len();
                for id in table_leaves(&s) {
                    let want = &va[id];
                    let close = |x: f64, y: f64| (x - y).abs() <= 1e-4 * (1.0 + y.abs());
                    if choices[player] > 1 {
                        // Every pick is worth the check-down.
                        for l in 0..LANES {
                            for h in 0..n {
                                let x = picks[id][l * n + h];
                                assert!(close(x, want[h]), "{choices:?} {x} {}", want[h]);
                            }
                        }
                    } else {
                        for (&x, &y) in vb[id].iter().zip(want) {
                            assert!(close(x, y), "{choices:?} {x} {y}");
                        }
                    }
                }
            }
        }
    }

    #[test]
    fn a_player_picks_the_continuation_that_pays_it_most() {
        let s = setup();
        // Out of position, the raise-biased continuation pays 5% of the pot more; in
        // position, the call-biased one (the out-of-position share falls).
        let f = equity_table(&s, |c0, c1| {
            (if c0 == 3 { 0.05 } else { 0.0 }) - (if c1 == 2 { 0.05 } else { 0.0 })
        });
        for (choices, player, best) in [
            ([LANES, 1], 0, 3),
            ([1, LANES], 1, 2),
            ([LANES, LANES], 0, 3),
            ([LANES, LANES], 1, 2),
        ] {
            let p = problem(&s, choices, Some(&f));
            let mut solver = Solver::new(&p);
            for _ in 0..200 {
                solver.iterate();
            }
            let avg = solver.average();
            let mut leaves = 0;
            for id in table_leaves(&s) {
                let Some(shares) = pick_shares(&solver, &avg, player, id) else {
                    continue; // nobody gets here
                };
                leaves += 1;
                assert!(
                    shares[best] > 0.95,
                    "{choices:?} player {player}, leaf {id}: {shares:?}"
                );
            }
            assert!(leaves > 0);
        }
    }

    #[test]
    fn picks_neither_player_sees_are_a_simultaneous_game() {
        // Rock, paper, scissors on picks 1 to 3, worth 10% of the pot, and pick 0 loses to
        // all three for whoever makes it: at the equilibrium both players play 1 to 3 a
        // third of the time each (weighted over their combos), and never 0.
        let s = setup();
        let rps = |a: usize, b: usize| -> f64 {
            match (a, b) {
                (0, 0) => 0.0,
                (0, _) => -1.0,
                (_, 0) => 1.0,
                _ if a == b => 0.0,
                _ if (a % 3) + 1 == b => -1.0, // b beats a: 1 < 2 < 3 < 1
                _ => 1.0,
            }
        };
        assert_eq!(
            (rps(1, 2), rps(2, 3), rps(3, 1), rps(2, 1)),
            (-1.0, -1.0, -1.0, 1.0)
        );
        let f = equity_table(&s, |c0, c1| 0.1 * rps(c0, c1));
        let p = problem(&s, [LANES, LANES], Some(&f));
        let sol = solve(&p, 0.0, 400, false);
        assert!(sol.exploitability < 0.01, "{}", sol.exploitability);
        let mut solver = Solver::new(&p);
        for _ in 0..400 {
            solver.iterate();
        }
        let avg = solver.average();
        let reach = solver.reaches(&avg);
        // A player's share of its starting reach at `id`.
        let share = |q: usize, id: usize| {
            reach[q][id].iter().sum::<f64>() / reach[q][0].iter().sum::<f64>()
        };
        let mut leaves = 0;
        for id in table_leaves(&s) {
            // Where one player almost never gets, the other's picks hardly matter.
            if share(0, id) < 0.01 || share(1, id) < 0.01 {
                continue;
            }
            leaves += 1;
            for player in 0..2 {
                let shares = pick_shares(&solver, &avg, player, id).expect("reached");
                assert!(shares[0] < 0.01, "player {player}, leaf {id}: {shares:?}");
                for &x in &shares[1..] {
                    assert!(
                        (x - 1.0 / 3.0).abs() < 0.02,
                        "player {player}, leaf {id}: {shares:?}"
                    );
                }
            }
        }
        assert!(leaves >= 5, "{leaves}");
    }

    #[test]
    fn a_pick_that_changes_nothing_is_the_same_as_no_pick() {
        // Both pick, but the table only depends on the out-of-position pick: the solve is
        // the one where only the out-of-position player picks.
        let s = setup();
        let f = equity_table(&s, |c0, _| [0.0, -0.02, 0.01, 0.03][c0]);
        let one = problem(&s, [LANES, 1], Some(&f));
        let both = problem(&s, [LANES, LANES], Some(&f));
        let a = solve(&one, 0.0, 60, false);
        let b = solve(&both, 0.0, 60, false);
        assert!((a.exploitability - b.exploitability).abs() < 1e-9);
        for (x, y) in a.strategy.iter().zip(&b.strategy) {
            for (u, v) in x.iter().zip(y) {
                assert!((u - v).abs() < 1e-9, "{u} {v}");
            }
        }
        for (x, y) in a.picks[0].iter().zip(&b.picks[0]) {
            for (u, v) in x.iter().zip(y) {
                assert!((u - v).abs() < 1e-9, "{u} {v}");
            }
        }
        // The in-position picks stay even: no pick ever has a regret.
        assert!(a.picks[1].iter().all(|x| x.is_empty()));
        for x in b.picks[1].iter().filter(|x| !x.is_empty()) {
            assert!(
                x.iter().all(|&u| (u - 1.0 / LANES as f64).abs() < 1e-9),
                "{x:?}"
            );
        }
    }

    #[test]
    fn a_solve_can_play_the_last_iteration() {
        let s = setup();
        let f = equity_table(&s, |c0, c1| 0.02 * (c0 as f64 - c1 as f64));
        let p = problem(&s, [LANES, LANES], Some(&f));
        let average = solve(&p, 0.0, 50, false);
        let last = solve_as(&p, 0.0, 50, false, Play::Final);
        assert_eq!(last.iterations, average.iterations);
        assert_ne!(last.strategy, average.strategy);
        let mut solver = Solver::new(&p);
        for _ in 0..50 {
            solver.iterate();
        }
        let current = solver.current();
        assert_eq!(last.strategy, current.node);
        assert_eq!(last.picks, current.leaf);
        assert!((last.exploitability - solver.exploitability_of(&current)).abs() < 1e-12);
        assert!((average.exploitability - solver.exploitability()).abs() < 1e-12);
    }

    #[test]
    fn a_frozen_node_keeps_its_strategy() {
        let s = setup();
        let mut p = problem(&s, [1, 1], None);
        let Kind::Decision { actions, .. } = &s.tree.nodes[0].kind else {
            panic!("a decision")
        };
        let k = actions.len();
        let n = s.combos[0].len();
        let mut fixed = vec![0.0; n * k];
        for h in 0..n {
            fixed[h * k] = 1.0; // check
        }
        p.frozen = vec![None; s.tree.nodes.len()];
        p.frozen[0] = Some(fixed.clone());
        let sol = solve(&p, 0.0, 100, false);
        assert_eq!(sol.strategy[0], fixed);
        assert!(sol.exploitability >= -1e-9);
    }

    /// The harvest's draw keeps each iteration of a solve with the same chance: over many
    /// seeds, the iteration kept at the end of a 40-iteration solve is spread evenly.
    #[test]
    fn the_harvest_keeps_any_iteration_with_the_same_chance() {
        let t_max = 40u64;
        let seeds = 40_000u64;
        let mut count = vec![0u32; t_max as usize];
        for seed in 0..seeds {
            let mut kept = 0;
            for t in 1..=t_max {
                if harvest_keeps(mix(seed + 17), t) {
                    kept = t;
                }
            }
            assert!(kept >= 1, "the first iteration is always kept");
            count[kept as usize - 1] += 1;
        }
        // 1,000 expected in each: within 5 standard deviations (about 31 each).
        for (t, &c) in count.iter().enumerate() {
            assert!((c as f64 - 1000.0).abs() < 160.0, "iteration {}: {c}", t + 1);
        }
    }

    /// A model's uneven `[combo][action]` rows at decision node `id`, some entries 0.
    fn model_rows(p: &Problem<'_>, id: usize) -> Vec<f64> {
        let Kind::Decision {
            player, actions, ..
        } = &p.tree.nodes[id].kind
        else {
            panic!("a decision")
        };
        let k = actions.len();
        let mut rows = vec![0.0; p.combos[*player].len() * k];
        for (h, row) in rows.chunks_exact_mut(k).enumerate() {
            let z = mix((id as u64) << 32 ^ h as u64);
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
    fn nodes_of(p: &Problem<'_>, player: usize) -> Vec<usize> {
        (0..p.tree.nodes.len())
            .filter(|&id| {
                matches!(&p.tree.nodes[id].kind, Kind::Decision { player: q, .. } if *q == player)
            })
            .collect()
    }

    /// Every one of IP's decisions restricted to the model at `q`.
    fn restrict_ip(p: &mut Problem<'_>, q: f64) {
        for id in nodes_of(p, 1) {
            let rows = model_rows(p, id);
            p.restrict(id, q, rows);
        }
    }

    /// Every one of IP's decisions frozen to the model: the model as part of the game.
    fn freeze_ip(p: &mut Problem<'_>) {
        p.frozen = vec![None; p.tree.nodes.len()];
        for id in nodes_of(p, 1) {
            p.frozen[id] = Some(model_rows(p, id));
        }
    }

    fn sigma_of(sol: &Solution) -> Sigma {
        Sigma {
            node: sol.strategy.clone(),
            leaf: sol.picks.clone(),
        }
    }

    /// L3's gifts on a flop, against perturbations of the strategy. At node I, moving each
    /// hand's share of action a back onto its row (σ' = σ - σ(a) e_a + σ(a) σ) changes the
    /// player's value per deal by the gift's numerator at floor 0 over the deals, and playing
    /// a with every hand by minus the plain regret sum; the floored numerator is the mix of
    /// the two, less the row's mean over a follower's actions. The denominator's meeting mass
    /// comes from the combos' cards. A follower's gifts average to zero at every floor; a best
    /// response wins at least the strategy's value, and the two best responses give the
    /// unrestricted measure.
    #[test]
    fn flop_gifts_match_perturbations_of_the_strategy() {
        let s = setup();
        let f = equity_table(&s, |c0, c1| 0.02 * (c0 as f64 - c1 as f64));
        for (choices, table) in [([1, 1], None), ([LANES, LANES], Some(&f as Table<'_>))] {
            let p = problem(&s, choices, table);
            let sol = solve(&p, 0.0, 60, false);
            let sigma = sigma_of(&sol);
            let mut solver = Solver::new(&p);
            let total = solver.total;
            let cards = [0, 1].map(|q| {
                p.combos[q]
                    .iter()
                    .map(|&c| combo_cards(c))
                    .collect::<Vec<_>>()
            });
            let reach = solver.reaches(&sigma);
            let (mut checked, mut floored) = (0, 0);
            for player in 0..2 {
                let base = solver.value_of(player, &sigma);
                assert!(solver.best_response_to(player, &sigma) >= base - 1e-9);
                for floor in [0.0, 0.1] {
                    let gifts = solver.gift_table(player, &sigma, floor);
                    for (id, g) in gifts.iter().enumerate() {
                        let Kind::Decision { player: q, .. } = &p.tree.nodes[id].kind else {
                            assert!(g.is_none());
                            continue;
                        };
                        if *q != player {
                            assert!(g.is_none());
                            continue;
                        }
                        let g = g.as_ref().unwrap();
                        let k = g.len();
                        let own = &reach[player][id];
                        let opp = &reach[1 - player][id];
                        let mass: Vec<f64> = cards[player]
                            .iter()
                            .map(|[x, y]| {
                                cards[1 - player]
                                    .iter()
                                    .zip(opp.iter())
                                    .filter(|([a, b], _)| a != x && a != y && b != x && b != y)
                                    .map(|(_, r)| r)
                                    .sum()
                            })
                            .collect();
                        let row = &sigma.node[id];
                        let (mut raw, mut dens, mut taken) = (vec![], vec![], vec![]);
                        for a in 0..k {
                            let mut moved = sigma.clone();
                            let mut pure = sigma.clone();
                            for h in 0..own.len() {
                                let r = &mut moved.node[id][h * k..(h + 1) * k];
                                let share = row[h * k + a];
                                r[a] -= share;
                                for b in 0..k {
                                    r[b] += share * row[h * k + b];
                                }
                                let r = &mut pure.node[id][h * k..(h + 1) * k];
                                r.fill(0.0);
                                r[a] = 1.0;
                            }
                            let num0 = total * (solver.value_of(player, &moved) - base);
                            let regret = -total * (solver.value_of(player, &pure) - base);
                            let num = (1.0 - floor) * num0 + floor / k as f64 * regret;
                            let den: f64 = (0..own.len())
                                .map(|h| {
                                    own[h]
                                        * ((1.0 - floor) * row[h * k + a] + floor / k as f64)
                                        * mass[h]
                                })
                                .sum();
                            raw.push(num);
                            dens.push(den);
                            taken.push(
                                (0..own.len())
                                    .map(|h| own[h] * row[h * k + a] * mass[h])
                                    .sum::<f64>(),
                            );
                            checked += 1;
                        }
                        let tol = 1e-9 * total * (1.0 + base.abs());
                        let all: f64 = taken.iter().sum();
                        let mean = (0..k)
                            .filter(|&a| dens[a] > 0.0 && all > 0.0)
                            .map(|a| taken[a] / all * raw[a] / dens[a])
                            .sum::<f64>();
                        for a in 0..k {
                            assert!(
                                ((g[a] + mean) * dens[a] - raw[a]).abs() <= tol,
                                "player {player} node {id} action {a} floor {floor}: {} {mean} {}",
                                g[a],
                                raw[a]
                            );
                            if floor == 0.0 && dens[a] == 0.0 {
                                assert!(g[a].abs() <= 1e-9 * (1.0 + base.abs()));
                            }
                        }
                        let follower: f64 = (0..k).map(|a| g[a] * taken[a]).sum();
                        assert!(follower.abs() <= tol, "a follower's gift at floor {floor}: {follower}");
                        floored += (floor > 0.0 && mean > 1e-6) as usize;
                    }
                }
            }
            assert!(checked > 50, "{checked}");
            // The floor alone would have credited a follower somewhere.
            assert!(floored > 0);
            let b = [0, 1].map(|q| solver.best_response_to(q, &sigma));
            let measure = (b[0] + b[1] - p.pot) / 2.0 / p.pot;
            assert!((measure - solver.unrestricted_exploitability_of(&sigma)).abs() < 1e-12);
        }
    }

    /// p = 0 leaves a node unrestricted, and the solve is the old one to the bit.
    #[test]
    fn a_restriction_at_p_zero_is_the_old_flop_solve_bit_for_bit() {
        let s = setup();
        let f = equity_table(&s, |c0, c1| 0.02 * (c0 as f64 - c1 as f64));
        for (choices, table) in [
            ([1, 1], None),
            ([LANES, 1], Some(&f as Table<'_>)),
            ([LANES, LANES], Some(&f as Table<'_>)),
        ] {
            let plain = problem(&s, choices, table);
            let mut zero = problem(&s, choices, table);
            restrict_ip(&mut zero, 0.0);
            assert!(!zero.has_restriction());
            for parallel in [false, true] {
                let what = format!("{choices:?} parallel {parallel}");
                let a = solve_as(&plain, 0.0, 30, parallel, Play::Average);
                let b = solve_as(&zero, 0.0, 30, parallel, Play::Average);
                assert_same_bits(&a, &b, &what);
                let a = solve(&plain, 0.02, 400, parallel);
                let b = solve(&zero, 0.02, 400, parallel);
                assert_same_bits(&a, &b, &format!("{what} to a target"));
            }
        }
    }

    /// Nothing barred is the old solve bit for bit. Barred moves aren't played, the solve converges for a player who has to do without them, and somebody who
    /// knows the finished play wins less from it than from the free solve with the same moves cut out afterwards.
    #[test]
    fn moves_that_a_hand_does_not_have_on_the_flop() {
        let s = setup();
        let f = equity_table(&s, |c0, c1| 0.02 * (c0 as f64 - c1 as f64));
        for (choices, table) in [([1, 1], None), ([LANES, LANES], Some(&f as Table<'_>))] {
            // Each of IP's hands lacks the moves that the model makes with it less often than `least`; its likeliest one stays.
            let without_rare = |least: f64| {
                let mut p = problem(&s, choices, table);
                for id in nodes_of(&p, 1) {
                    let Kind::Decision { actions, .. } = &p.tree.nodes[id].kind else { unreachable!() };
                    let gone = |row: &[f64]| {
                        let top = row.iter().copied().fold(0.0, f64::max);
                        row.iter().map(|&x| x < least && x < top).collect::<Vec<bool>>()
                    };
                    let rows = model_rows(&p, id).chunks_exact(actions.len()).flat_map(gone).collect();
                    p.bar(id, rows);
                }
                p
            };
            let plain = problem(&s, choices, table);
            for parallel in [false, true] {
                let (a, b) = (solve(&plain, 0.02, 400, parallel), solve(&without_rare(0.0), 0.02, 400, parallel));
                assert_same_bits(&a, &b, &format!("{choices:?} parallel {parallel}"));
            }

            let target = 0.005;
            let p = without_rare(0.2);
            let (free, sol) = (solve(&plain, target, 3_000, false), solve(&p, target, 3_000, false));
            assert!(sol.exploitability <= target, "{choices:?}: {} after {}", sol.exploitability, sol.iterations);
            let (mut cut, inside, mut gone) = (sigma_of(&free), sigma_of(&sol), 0);
            for id in nodes_of(&p, 1) {
                let (bars, k) = (p.barred_at(id).unwrap(), cut.node[id].len() / p.combos[1].len());
                without(bars, k, &mut cut.node[id]);
                gone += bars.iter().filter(|&&b| b).count();
                assert!(inside.node[id].iter().zip(bars).all(|(&x, &b)| !b || x == 0.0));
            }
            // What OOP wins who knows IP's play, in chips a deal.
            let taken = |play: &Sigma| Solver::new(&plain).best_response_to(0, play);
            let (cut, inside) = (taken(&cut), taken(&inside));
            println!("{choices:?}: {gone} moves barred; who knows the play wins {cut:.4} from the cut one, {inside:.4} from the one solved without them");
            assert!(gone > 100 && inside < cut - 0.01, "{choices:?}: {inside} and {cut}, {gone} barred");
        }
    }

    /// A restricted flop converges in the restricted game: the restricted measure reaches
    /// the target (IP still picks freely at the leaves where it has picks), IP's rows hold
    /// p times the model's at least, and a free IP would take more.
    #[test]
    fn a_restricted_flop_converges_in_the_restricted_game() {
        let s = setup();
        let f = equity_table(&s, |c0, c1| 0.02 * (c0 as f64 - c1 as f64));
        for (choices, table) in [([1, 1], None), ([LANES, LANES], Some(&f as Table<'_>))] {
            let mut p = problem(&s, choices, table);
            restrict_ip(&mut p, 0.5);
            let target = 0.005;
            let sol = solve(&p, target, 3_000, false);
            assert!(
                sol.exploitability <= target,
                "{choices:?}: {}",
                sol.exploitability
            );
            let mut solver = Solver::new(&p);
            let sigma = sigma_of(&sol);
            let again = solver.exploitability_of(&sigma);
            assert!((again - sol.exploitability).abs() < 1e-12);
            for id in nodes_of(&p, 1) {
                let (q, fixed) = p.restricted_at(id).unwrap();
                assert!(sol.strategy[id]
                    .iter()
                    .zip(fixed)
                    .all(|(&x, &f)| x >= q * f - 1e-12));
            }
            let free = solver.unrestricted_exploitability_of(&sigma);
            assert!(
                free > sol.exploitability + 0.01,
                "{choices:?}: a free IP {free}"
            );
        }
    }

    /// At p = 1 on all of IP's decisions (no picks), OOP's solve is a best response to the
    /// model: its value against the model frozen into the game is within the target of a
    /// best response's, and the restricted measure is half its shortfall. A free IP takes
    /// more than following the model gives it; the restricted best response follows it.
    #[test]
    fn at_p_one_our_flop_strategy_is_a_best_response_to_the_model() {
        let s = setup();
        let mut p = problem(&s, [1, 1], None);
        restrict_ip(&mut p, 1.0);
        let target = 0.001;
        let sol = solve(&p, target, 3_000, false);
        assert!(sol.exploitability <= target, "{}", sol.exploitability);
        let sigma = sigma_of(&sol);
        for id in nodes_of(&p, 1) {
            assert_eq!(sol.strategy[id], model_rows(&p, id));
        }
        let mut frozen = problem(&s, [1, 1], None);
        freeze_ip(&mut frozen);
        let mut judge = Solver::new(&frozen);
        let ours = judge.value_against(0, &sigma, Mode::Update);
        let best = judge.value_against(0, &sigma, Mode::Best);
        assert!(best >= ours - 1e-9);
        assert!(best - ours <= 2.0 * target * p.pot, "{ours} against {best}");
        // The two values add up to the pot only to the f32 equity's rounding (3e-6 chips of
        // 200 here, measured), so the identity holds to 1e-7 of the pot, not to the bit.
        assert!(((best - ours) / 2.0 / p.pot - sol.exploitability).abs() < 1e-7);
        let mut solver = Solver::new(&p);
        let follows = solver.value_against(1, &sigma, Mode::Update);
        let held = solver.value_against(1, &sigma, Mode::Held);
        assert!((held - follows).abs() < 1e-9, "{held} and {follows}");
        let free = solver.value_against(1, &sigma, Mode::Best);
        assert!(
            free > follows + 0.05 * p.pot,
            "free {free}, following {follows}"
        );
    }

    /// As p rises, OOP's value against the model rises and so does what a free IP takes.
    #[test]
    fn our_flop_value_against_the_model_and_exploitability_rise_with_p() {
        let s = setup();
        let target = 0.001;
        let mut frozen = problem(&s, [1, 1], None);
        freeze_ip(&mut frozen);
        let plain = problem(&s, [1, 1], None);
        let slack = 4.0 * target * plain.pot;
        let mut seen: Vec<(f64, f64)> = Vec::new();
        for q in [0.0, 0.5, 1.0] {
            let mut p = problem(&s, [1, 1], None);
            restrict_ip(&mut p, q);
            let sol = solve(&p, target, 3_000, false);
            assert!(
                sol.exploitability <= target,
                "p {q}: {}",
                sol.exploitability
            );
            let sigma = sigma_of(&sol);
            let value = Solver::new(&frozen).value_against(0, &sigma, Mode::Update);
            let taken = Solver::new(&plain).value_against(1, &sigma, Mode::Best);
            if let Some(&(v, t)) = seen.last() {
                assert!(value >= v - slack, "p {q}: value {value} after {v}");
                assert!(taken >= t - slack, "p {q}: IP takes {taken} after {t}");
            }
            seen.push((value, taken));
        }
        let ((v0, t0), (v1, t1)) = (seen[0], seen[2]);
        assert!(v1 > v0 + 0.02 * plain.pot, "value {v0} to {v1}");
        assert!(t1 > t0 + 0.02 * plain.pot, "taken {t0} to {t1}");
    }

    /// Beside the blueprint's four ways another player has those of up to four files, and how likely he is which file is said for each hand.
    #[test]
    fn a_player_who_goes_on_as_other_files_do() {
        let s = setup();
        // Way 5 is a file that loses more than the blueprint, the other three places say what the blueprint's first way says.
        let by_way = |way: usize| match way { 5 => 0.12, 1..=3 => [0.0, -0.03, 0.02, -0.05][way], _ => 0.0 };
        let wide = equity_table(&s, |_, c1| by_way(c1));
        let (first, fifth) = (equity_table(&s, |_, _| by_way(0)), equity_table(&s, |_, _| by_way(5)));
        let value = |p: &Problem<'_>| {
            let sigma = sigma_of(&solve(p, 0.0, 300, false));
            let mut solver = Solver::new(p);
            (solver.value_of(0, &sigma) / solver.total, solver.exploitability_of(&sigma), sigma)
        };
        let goes = |q: f64, row: Option<[f64; WAYS]>| {
            let mut p = problem(&s, [1, WAYS], Some(&wide as Table<'_>));
            p.plays_on[1] = q;
            if let Some(row) = row {
                p.goes_on = p.leaves.iter().map(|l| if matches!(l, Leaf::Table(_)) { row.repeat(p.combos[1].len()) } else { vec![] }).collect();
            }
            p
        };
        let (mut at_five, mut half) = ([0.0; WAYS], [0.0; WAYS]);
        (at_five[5], half[0], half[5]) = (1.0, 0.5, 0.5);
        let alone = |f| value(&problem(&s, [1, 1], Some(f)));
        // Always that file: the game in which he has no other way. Always the blueprint, said or not said: the same with its first way.
        let (five, one) = (value(&goes(1.0, Some(at_five))), alone(&fifth as Table<'_>));
        assert!((five.0 - one.0).abs() < 1e-9 && (five.1 - one.1).abs() < 1e-9, "{} and {}", five.0, one.0);
        let (unsaid, own) = (value(&goes(1.0, None)), alone(&first as Table<'_>));
        assert!((unsaid.0 - own.0).abs() < 1e-9, "{} and {}", unsaid.0, own.0);
        // One or the other, and with the rest of his chance he picks the way that hurts.
        let (mixed, leaned, free) = (value(&goes(1.0, Some(half))), value(&goes(0.5, Some(half))), value(&goes(0.0, None)));
        assert!(own.0 + 1e-4 < mixed.0 && mixed.0 + 1e-4 < one.0, "{} {} {}", own.0, mixed.0, one.0);
        assert!(free.0 + 1e-4 < leaned.0 && leaned.0 + 1e-4 < mixed.0, "{} {} {}", free.0, leaned.0, mixed.0);
        assert!([&five, &mixed, &leaned, &free].iter().all(|x| x.1 < 0.004), "{} {} {} {}", five.1, mixed.1, leaned.1, free.1);
        // We pick among our four ways too, and three of them are worse whatever he does: the same again.
        let widest = equity_table(&s, |c0, c1| by_way(c1) - if c0 == 0 { 0.0 } else { 0.1 });
        let mut both = problem(&s, [LANES, WAYS], Some(&widest as Table<'_>));
        both.plays_on[1] = 0.5;
        both.goes_on = both.leaves.iter().map(|l| if matches!(l, Leaf::Table(_)) { half.repeat(both.combos[1].len()) } else { vec![] }).collect();
        let both = value(&both);
        assert!((both.0 - leaned.0).abs() < 0.004 && both.1 < 0.004, "{} and {}, {}", both.0, leaned.0, both.1);
        let rows: Vec<&[f64]> = leaned.2.leaf[1].iter().filter(|x| !x.is_empty()).flat_map(|x| x.chunks_exact(WAYS)).collect();
        assert!(!rows.is_empty() && rows.iter().all(|r| r[0] >= 0.25 - 1e-12 && r[5] >= 0.25 - 1e-12 && (r.iter().sum::<f64>() - 1.0).abs() < 1e-9));
    }

    /// Somebody with a known play in the other player's place for the whole round ([`Beside`]): the model's rows at his decisions, and from the ends on the first way.
    #[test]
    fn a_known_player_in_the_other_ones_place_for_the_whole_round() {
        let s = setup();
        let table = equity_table(&s, |c0, c1| 0.03 * (c0 as f64 - c1 as f64));
        for me in [0, 1] {
            let him = 1 - me;
            let put = |p: &mut Problem<'_>, share: f64| {
                let (mut there, n) = (vec![Vec::new(); p.tree.nodes.len()], p.combos[me].len());
                // His hands are others than the free player's.
                there[0] = p.weights[him].iter().enumerate().map(|(h, w)| w * [1.0, 0.4, 0.7][h % 3]).collect::<Vec<f64>>();
                for (id, node) in p.tree.nodes.iter().enumerate() {
                    let Kind::Decision { player, children, .. } = &node.kind else { continue };
                    let rows = (*player == him).then(|| model_rows(p, id));
                    for (a, &child) in children.iter().enumerate() {
                        there[child] = there[id].iter().enumerate().map(|(h, x)| x * rows.as_ref().map_or(1.0, |r| r[h * children.len() + a])).collect();
                    }
                }
                let cards = [0, 1].map(|q: usize| p.combos[q].iter().map(|&c| combo_cards(c)).collect::<Vec<_>>());
                let gets = (0..p.tree.nodes.len()).map(|id| {
                    let Leaf::Table(q) = &p.leaves[id] else { return Vec::new() };
                    (0..p.choices[me]).flat_map(|way| (0..n).map(move |h| (way, h))).map(|(way, h)| {
                        let (mut met, mut got) = (0.0, 0.0);
                        for (j, c) in cards[him].iter().enumerate().filter(|x| !x.1.iter().any(|c| cards[me][h].contains(c))) {
                            let _ = c;
                            let ([b0, b1], [c0, c1]) = if me == 0 { ([h, j], [way, 0]) } else { ([j, h], [0, way]) };
                            let cell = p.buckets[0][b0] as usize * p.num_buckets[1] + p.buckets[1][b1] as usize;
                            let share = q[cell * p.choices[0] * p.choices[1] + c0 * p.choices[1] + c1] as f64;
                            met += there[id][j];
                            got += there[id][j] * if me == 0 { share } else { 1.0 - share };
                        }
                        if met > 0.0 { (got / met) as f32 } else { 0.0 }
                    }).collect()
                }).collect();
                p.beside = Some(Beside { player: me, share, there, gets });
            };
            let both = [LANES; 2];
            let alone = |share: f64| {
                let mut p = problem(&s, both, Some(&table as Table<'_>));
                put(&mut p, share);
                let sol = solve(&p, 0.0, 400, false);
                let sigma = sigma_of(&sol);
                let solver = Solver::new(&p);
                let won = solver.won_from_him(p.beside.as_ref().unwrap(), &sigma) / solver.meets_him;
                // What a free best answer takes from us, whoever else was expected.
                let plain = problem(&s, both, Some(&table as Table<'_>));
                let taken = Solver::new(&plain).best_response_to(him, &sigma);
                (won, taken, sol.exploitability, sigma)
            };
            // With no chance to be there he changes nothing.
            let plain = solve(&problem(&s, both, Some(&table as Table<'_>)), 0.0, 400, false);
            let never = alone(0.0);
            assert!((never.2 - plain.exploitability).abs() < 1e-9, "{} and {}", never.2, plain.exploitability);
            assert!(never.3.node.iter().flatten().zip(plain.strategy.iter().flatten()).all(|(a, b)| (a - b).abs() < 1e-9));
            // Surely there: our best answer to the game in which he plays like that and has no other way, with his hands.
            let mut choices = [LANES; 2];
            choices[him] = 1;
            let mut fixed = problem(&s, choices, Some(&table as Table<'_>));
            put(&mut fixed, 1.0);
            fixed.weights[him] = fixed.beside.take().unwrap().there.swap_remove(0);
            fixed.frozen = vec![None; fixed.tree.nodes.len()];
            for id in nodes_of(&fixed, him) {
                fixed.frozen[id] = Some(model_rows(&fixed, id));
            }
            let mut answers = Solver::new(&fixed);
            let rows = answers.average();
            let (surely, best) = (alone(1.0), answers.best_response_to(me, &rows));
            assert!(surely.0 <= best + 1e-6 && surely.0 > best - 0.02 && surely.2 < 1e-3, "player {me}: {} of {best}, {}", surely.0, surely.2);
            // In between: more won from him with more trust, and more given to somebody free who knows us.
            let some: Vec<_> = [0.3, 0.7].map(alone).into_iter().collect();
            let all = [&never, &some[0], &some[1], &surely];
            assert!(all.windows(2).all(|x| x[0].0 < x[1].0 && x[0].1 < x[1].1 + 1e-3), "player {me}: {:?}", all.map(|x| (x.0, x.1)));
            assert!(all.iter().all(|x| x.2 > -1e-9 && x.2 < 0.004), "player {me}: {:?}", all.map(|x| x.2));
        }
    }

    /// Frozen and restricted nodes in one flop: OOP's first decision frozen, IP's
    /// restricted. The solve converges and keeps the frozen rows; a node can't be both,
    /// whether set through `restrict` or straight into the field.
    #[test]
    fn a_player_who_plays_on_from_the_ends_as_the_blueprint_does() {
        let s = setup();
        let f = equity_table(&s, |c0, c1| 0.03 * (c0 as f64 - c1 as f64) * if (c0 + c1) % 2 == 0 { 1.0 } else { -1.0 });
        let value = |p: &Problem<'_>| {
            let sigma = sigma_of(&solve(p, 0.0, 300, false));
            let mut solver = Solver::new(p);
            (solver.value_of(0, &sigma) / solver.total, solver.exploitability_of(&sigma), solver.unrestricted_exploitability_of(&sigma), sigma)
        };
        let leaned = |q: f64| {
            let mut p = problem(&s, [LANES; 2], Some(&f as Table<'_>));
            p.plays_on[1] = q;
            p
        };
        // At 1 it is the game in which he has no pick, and at 0 nothing has changed.
        let (without, always, free, half) = (value(&problem(&s, [LANES, 1], Some(&f as Table<'_>))), value(&leaned(1.0)), value(&leaned(0.0)), value(&leaned(0.5)));
        assert!((without.0 - always.0).abs() < 1e-9 && (without.1 - always.1).abs() < 1e-9, "{} and {}", without.0, always.0);
        assert_eq!(free.0, value(&problem(&s, [LANES; 2], Some(&f as Table<'_>))).0);
        assert_eq!(free.1, free.2);
        // Each of these comes near its own restricted game's rest, and the more he plays on as the blueprint does the more is won from him and the more open we are to who doesn't.
        assert!([&free, &half, &always].iter().all(|x| x.1 < 0.004), "{} {} {}", free.1, half.1, always.1);
        assert!(free.0 + 1e-4 < half.0 && half.0 + 1e-4 < always.0, "{} {} {}", free.0, half.0, always.0);
        assert!(free.2 + 1e-3 < half.2 && half.2 + 1e-3 < always.2, "{} {} {}", free.2, half.2, always.2);
        // Half of the time at the least it is the first way, at every end and with every hand.
        let rows: Vec<&[f64]> = half.3.leaf[1].iter().filter(|x| !x.is_empty()).flat_map(|x| x.chunks_exact(LANES)).collect();
        assert!(!rows.is_empty() && rows.iter().all(|r| r[0] >= 0.5 - 1e-12 && (r.iter().sum::<f64>() - 1.0).abs() < 1e-9));
        assert!(half.3.leaf[0].iter().flat_map(|x| x.chunks_exact(LANES)).any(|r| r[0] < 0.5), "the other player picks freely");
    }

    #[test]
    fn restricted_and_frozen_nodes_together_on_the_flop() {
        let s = setup();
        let mut p = problem(&s, [1, 1], None);
        restrict_ip(&mut p, 0.6);
        let root = model_rows(&p, 0);
        p.frozen = vec![None; s.tree.nodes.len()];
        p.frozen[0] = Some(root.clone());
        let sol = solve(&p, 0.005, 3_000, false);
        assert!(sol.exploitability <= 0.005, "{}", sol.exploitability);
        assert_eq!(sol.strategy[0], root);
        let refused = std::panic::catch_unwind(|| {
            let mut q = problem(&s, [1, 1], None);
            q.frozen = vec![None; s.tree.nodes.len()];
            q.frozen[0] = Some(root.clone());
            q.restrict(0, 0.5, root.clone());
        });
        assert!(refused.is_err(), "a frozen node was restricted");
        let refused = std::panic::catch_unwind(|| {
            let mut q = problem(&s, [1, 1], None);
            q.frozen = vec![None; s.tree.nodes.len()];
            q.frozen[0] = Some(root.clone());
            q.restricted = vec![None; s.tree.nodes.len()];
            q.restricted[0] = Some(subgame::Restriction {
                p: 0.5,
                fixed: root.clone(),
            });
            Solver::new(&q);
        });
        assert!(
            refused.is_err(),
            "a solver took a frozen and restricted node"
        );
    }
}
