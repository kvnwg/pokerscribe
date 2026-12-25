//! Monte Carlo CFR (Lanctot et al. 2009): external sampling and outcome
//! sampling, with optional linear weighting and Pluribus-style
//! negative-regret pruning.
//!
//! Information sets are added to the table the first time a traversal
//! reaches them, so the tree is never walked in full. Each iteration runs one
//! traversal per player, players in order.
//!
//! One thread (the default): a run is deterministic given the seed, bit for
//! bit, and can be saved and resumed without changing it
//! ([`Mccfr::save`], [`Mccfr::resume`]).
//!
//! Information sets are found through an index of the keys met so far (the
//! default), or by arithmetic on keys a game numbers densely ([`Mccfr::dense`],
//! [`DenseLayout`]: Pluribus's layout, no index, strategy sums only where the
//! game keeps an average).
//!
//! Several threads ([`MccfrConfig::threads`], external sampling only), as
//! Pluribus trained: every thread runs its own traversals with its own random
//! stream, and all of them read and write the same regrets and strategy sums
//! without locks. Two threads that update the same slot at the same moment
//! can lose one of the updates. That is harmless noise for Monte Carlo CFR,
//! but it makes a run depend on timing: several threads are never
//! reproducible.

use std::sync::atomic::{AtomicBool, AtomicU64, Ordering};
use std::sync::Arc;
use std::time::Instant;

use crate::copies::Copies;
use crate::dense::DenseLayout;
use crate::game::{child, Game, InfoKey, Node};
use crate::hands::{Added, EveryHand, HandGame, Locks, Sharing, Tremble, Visitors};
use crate::policy::TabularPolicy;
use crate::rng::Rng;
use crate::scratch::Scratch;
use crate::shared::SharedTable;
use crate::signal;
use crate::store::{RegretStorage, Regrets, Sums};
use crate::table::InfoTable;
use crate::Solver;

/// How a traversal samples.
#[derive(Clone, Copy, Debug, PartialEq)]
pub enum Sampling {
    /// Sample chance and the other players; try every action of the
    /// traversing player. The average strategy is accumulated at the other
    /// players' nodes ("simple" averaging, as in OpenSpiel and Pluribus).
    External,
    /// Sample one terminal history per traversal. The traversing player
    /// samples from `epsilon * uniform + (1 - epsilon) * current strategy`;
    /// estimates are importance weighted.
    Outcome { epsilon: f64 },
    /// External sampling that updates every hand the traversing player could hold
    /// ([`crate::hands`]). The solver is made with [`Mccfr::every_hand`]: the game is a
    /// [`HandGame`] and the layout dense. No pruning.
    EveryHand,
}

impl Sampling {
    /// Outcome sampling with OpenSpiel's default exploration, 0.6.
    pub const OUTCOME: Sampling = Sampling::Outcome { epsilon: 0.6 };

    /// Whether several threads can traverse at once.
    pub(crate) fn many_threads(self) -> bool {
        matches!(self, Sampling::External | Sampling::EveryHand)
    }
}

/// Linear weighting done as Pluribus did it: every `interval` iterations,
/// while the iteration count is at most `until`, all regrets and strategy
/// sums are multiplied by k / (k + 1), where k is the number of intervals
/// done. Iteration t then ends up weighted roughly in proportion to t.
/// After `until`, weights stay constant. `interval: 1` is exact linear
/// weighting.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct LinearWeighting {
    pub interval: u64,
    pub until: u64,
}

/// Pluribus-style negative-regret pruning (external sampling only). After
/// `warmup` iterations, each traversal is a pruned one with probability
/// `probability`: actions of the traversing player whose regret is below
/// `threshold` are skipped, unless they end the game or the game says the
/// node is exempt ([`Game::prune_exempt`]). Pluribus used a warm-up of 200
/// minutes, probability 0.95 and a threshold of -300 million on its integer
/// regrets.
///
/// Plain pruning is biased: an action below the threshold has its regret
/// updated only in the unpruned traversals, so it recovers at `1 - probability`
/// of its natural rate (a twentieth at 0.95). Where the threshold lies inside
/// the regret noise of actions the equilibrium plays, such an action can cross
/// it by chance and stay frozen out while the opponent adapts to its absence.
/// In Leduc at -10,000 this happens in about 3% of seeds (one thread, 4 million
/// iterations: 6 seeds of 200 end above 2.5e-2, up to 3.96e-2, where none
/// goes above 1.33e-2 without pruning), and more iterations make it worse,
/// since the noise grows like the square root of the iteration count past a
/// fixed threshold. See the README, "Pruning".
///
/// `importance_weighted` removes the bias: in an unpruned traversal after the
/// warm-up, the regret update of each action a pruned traversal would have
/// skipped, and every regret update of the traverser below it, is multiplied
/// by `1 / (1 - probability)`. The expected update of every regret is then the
/// unpruned one. Strategy sums are added as before. Off, a run is exactly the
/// plain one.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Pruning {
    pub warmup: u64,
    pub threshold: f64,
    pub probability: f64,
    pub importance_weighted: bool,
}

#[derive(Clone, Copy, Debug, PartialEq)]
pub struct MccfrConfig {
    pub sampling: Sampling,
    pub seed: u64,
    pub linear: Option<LinearWeighting>,
    pub pruning: Option<Pruning>,
    /// Regrets never fall below this (Pluribus floored them at -310 million
    /// so an action can recover). `None` means no floor.
    pub regret_floor: Option<f64>,
    /// 64-bit floats (the default) or 32-bit integers.
    pub storage: RegretStorage,
    /// Threads that traverse at once. 1 (the default) is deterministic.
    /// More needs external sampling and gives a run that depends on timing.
    pub threads: usize,
    /// Every-hand runs only: each traversal updates this many of the hands the traversing
    /// player could hold, drawn at random, instead of all of them (`None`, the default).
    pub hands_per_deal: Option<u32>,
    /// Every-hand runs only: free opponents with regrets of their own
    /// ([`MccfrConfig::free_opponents`]).
    pub free_opponents: Option<FreeOpponents>,
    /// Every-hand runs only: who sits in for some of the others, by the mark they carry
    /// ([`crate::Visitors::mark`]). [`Mccfr::set_visitors`] sets it. Where it is set and they
    /// aren't there (a run just resumed), nothing trains until they are.
    pub visitors: Option<u64>,
}

/// Free opponents of an every-hand run ([`MccfrConfig::free_opponents`]): a second strategy whose
/// only job is to win from ours. It has regrets of its own, as much memory as ours take, and no
/// average.
///
/// `ours` rounds and `theirs` take turns. In a round of ours, our strategy learns, and the other
/// seats are visitors ([`crate::Visitors`]), free opponents and, where `alone`, copies of ours. In
/// a round of theirs, a free opponent learns, every other seat plays ours, and what it plays is
/// added to our average: in these rounds only, so that nobody else's moves decide how much each
/// counts.
///
/// So somebody punishes whatever our strategy gives away to win more from the visitors. With two
/// players that is the restricted Nash response of Johanson, Zinkevich and Bowling (2007). Without
/// free opponents our strategy wants to win from the visitors too, and nobody has that job
/// (`docs/research/runs/trainer_hands/weak_seats/REVIEW.md`).
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct FreeOpponents {
    /// Rounds of ours and of the free opponents a turn, each at least 1.
    pub ours: u32,
    pub theirs: u32,
    /// At most one free opponent at the table in a round of ours, in any seat without a visitor, and
    /// ours in the rest. Off, all seats without a visitor are free opponents. With two players
    /// both are the same run, bit for bit. With more, somebody alone among copies of ours wins less
    /// from what comes out with this on
    /// (`docs/research/runs/trainer_hands/weak_seats/TWO_SETS.md`).
    pub alone: bool,
}

impl FreeOpponents {
    /// Half of the rounds each, with one free opponent at the table.
    pub const ALONE: FreeOpponents = FreeOpponents { ours: 1, theirs: 1, alone: true };
    /// Half of the rounds each, with free opponents in all seats without a visitor.
    pub const ALL: FreeOpponents = FreeOpponents { ours: 1, theirs: 1, alone: false };
}

impl MccfrConfig {
    pub fn new(sampling: Sampling, seed: u64) -> Self {
        MccfrConfig {
            sampling,
            seed,
            linear: None,
            pruning: None,
            regret_floor: None,
            storage: RegretStorage::F64,
            threads: 1,
            hands_per_deal: None,
            free_opponents: None,
            visitors: None,
        }
    }

    /// Every-hand runs only: **free opponents**, who have regrets of their own and answer our
    /// strategy ([`FreeOpponents`]). Without them (the default) our own strategy sits in every
    /// seat where no visitor does.
    pub fn free_opponents(mut self, free: FreeOpponents) -> Self {
        self.free_opponents = Some(free);
        self
    }

    /// Each every-hand traversal updates `hands` of the hands, drawn at random. From the
    /// number of hands a player can hold on, that is all of them and the same run bit for bit.
    pub fn hands_per_deal(mut self, hands: u32) -> Self {
        self.hands_per_deal = Some(hands);
        self
    }

    /// Regrets as 32-bit integers: half the memory of the floats. See
    /// [`RegretStorage::I32`] for how to pick `scale`.
    pub fn compact(mut self, scale: f64) -> Self {
        self.storage = RegretStorage::I32 { scale };
        self
    }

    /// Traverse on `threads` threads sharing the regrets (external sampling).
    pub fn threads(mut self, threads: usize) -> Self {
        self.threads = threads;
        self
    }

    pub fn linear(mut self, interval: u64, until: u64) -> Self {
        self.linear = Some(LinearWeighting { interval, until });
        self
    }

    /// Plain pruning ([`Pruning`]).
    pub fn pruning(mut self, warmup: u64, threshold: f64, probability: f64) -> Self {
        self.pruning = Some(Pruning {
            warmup,
            threshold,
            probability,
            importance_weighted: false,
        });
        self
    }

    /// Importance-weighted pruning ([`Pruning`]): call after [`MccfrConfig::pruning`].
    pub fn importance_weighted(mut self) -> Self {
        let p = self
            .pruning
            .as_mut()
            .expect("importance weighting is an option of pruning: set pruning first");
        p.importance_weighted = true;
        self
    }

    pub fn regret_floor(mut self, floor: f64) -> Self {
        self.regret_floor = Some(floor);
        self
    }
}

/// Counters for one solver run.
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq)]
pub struct MccfrStats {
    pub nodes_touched: u64,
    pub pruned_traversals: u64,
    pub pruned_actions: u64,
}

/// What the solver's memory goes to.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct Memory {
    pub info_sets: usize,
    /// (information set, action) pairs.
    pub slots: usize,
    /// The key index: 16 bytes a cell, a quarter to three quarters full.
    pub index_bytes: usize,
    /// Regrets in use: 8 bytes a slot as floats, 4 as integers, and as much again for free
    /// opponents.
    pub regret_bytes: usize,
    /// Strategy sums in use: 8 bytes a slot.
    pub strategy_bytes: usize,
    /// Address space reserved for the two arrays. They grow by doubling, so
    /// up to half of it is pages that have never been touched and take no
    /// memory.
    pub reserved_bytes: usize,
}

impl Memory {
    /// Bytes in use for each information set, index included.
    pub fn bytes_per_info_set(&self) -> f64 {
        (self.index_bytes + self.regret_bytes + self.strategy_bytes) as f64
            / self.info_sets.max(1) as f64
    }
}

/// What one traversing thread owns. Aligned to two cache lines so that one
/// thread's generator and counters, written at every node, never share a
/// line with another thread's.
#[repr(align(128))]
pub(crate) struct Worker {
    pub rng: Rng,
    scratch: Scratch,
    pub stats: MccfrStats,
    /// The every-hand traversal's scratch, made at its first iteration.
    pub hands: Option<Box<dyn std::any::Any + Send + Sync>>,
    /// Its [`crate::Visiting`], likewise.
    pub visiting: Option<Box<dyn std::any::Any + Send + Sync>>,
    /// Times an every-hand traversal found a decision point's lock taken.
    pub lock_waits: u64,
    /// The thread's own copies of the busiest decision points ([`Sharing::merge_every`]).
    pub copies: Option<Box<Copies>>,
    /// What the thread added, if [`Core::count_updates`].
    pub added: Added,
}

impl Worker {
    pub fn new(rng: Rng) -> Self {
        Worker {
            rng,
            scratch: Scratch::default(),
            stats: MccfrStats::default(),
            hands: None,
            visiting: None,
            lock_waits: 0,
            copies: None,
            added: Added::default(),
        }
    }
}

/// How the solver finds an information set's slots.
pub(crate) enum Places {
    /// The index of the keys met so far: the default.
    Index(SharedTable),
    /// Arithmetic on keys the game numbers densely ([`DenseLayout`]).
    Dense(DenseLayout),
}

/// Parts the dense layout's groups are split into for the read-outs that go part by part,
/// as many as the index has shards.
const DENSE_PARTS: usize = 1024;

/// One information set as the read-outs see it, in either layout.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub(crate) struct Slots {
    pub key: InfoKey,
    pub offset: usize,
    /// First strategy sum slot; `None` where the dense layout keeps no sums.
    pub sum: Option<usize>,
    pub num_actions: usize,
    pub player: usize,
}

impl Places {
    /// Information sets: met so far with the index, every one of the dense layout.
    pub fn len(&self) -> usize {
        match self {
            Places::Index(table) => table.len(),
            Places::Dense(layout) => layout.info_sets() as usize,
        }
    }

    /// One past the last regret slot in use.
    pub fn used_slots(&self) -> usize {
        match self {
            Places::Index(table) => table.used_slots(),
            Places::Dense(layout) => layout.used_slots(),
        }
    }

    /// One past the last strategy sum slot in use.
    pub fn used_sum_slots(&self) -> usize {
        match self {
            Places::Index(table) => table.used_slots(),
            Places::Dense(layout) => layout.used_sum_slots(),
        }
    }

    /// Frees the index's outgrown tables (nothing to do for the dense layout).
    #[inline]
    pub fn collect(&mut self) {
        if let Places::Index(table) = self {
            table.collect();
        }
    }

    pub fn parts(&self) -> usize {
        match self {
            Places::Index(table) => table.parts(),
            Places::Dense(_) => DENSE_PARTS,
        }
    }

    /// The information sets of one part: an index shard's, or a run of the dense layout's
    /// groups (all their sets, met or not).
    pub fn for_each_in(&self, part: usize, mut f: impl FnMut(Slots)) {
        match self {
            Places::Index(table) => table.for_each_in(part, |e| {
                f(Slots {
                    key: e.key,
                    offset: e.offset,
                    sum: Some(e.offset),
                    num_actions: e.num_actions,
                    player: e.player,
                })
            }),
            Places::Dense(layout) => {
                let groups = layout.groups();
                let (from, to) = (
                    part * groups / DENSE_PARTS,
                    (part + 1) * groups / DENSE_PARTS,
                );
                for (key, p) in layout.sets_in(from, to) {
                    f(Slots {
                        key,
                        offset: p.offset,
                        sum: p.sum,
                        num_actions: p.num_actions,
                        player: p.player,
                    });
                }
            }
        }
    }

    /// Bytes of the index, or of the dense layout's records.
    pub fn index_bytes(&self) -> usize {
        match self {
            Places::Index(table) => table.index_bytes(),
            Places::Dense(layout) => layout.bytes(),
        }
    }
}

/// What all the threads share.
pub(crate) struct Core<G: Game> {
    pub game: G,
    pub cfg: MccfrConfig,
    pub places: Places,
    pub regret: Regrets,
    pub sums: Sums,
    /// With [`Sampling::EveryHand`] only.
    pub every_hand: Option<EveryHand<G>>,
    /// Every-hand threads count what they add ([`Mccfr::count_updates`]).
    pub count_updates: bool,
}

pub struct Mccfr<G: Game> {
    pub(crate) core: Core<G>,
    /// One per thread; `workers[0]` also runs every single-threaded
    /// iteration.
    pub(crate) workers: Vec<Worker>,
    pub(crate) iteration: u64,
    /// [`Mccfr::take_turns`]; 0: every worker has a real thread of its own.
    cores: usize,
}

/// When a run should stop before its last iteration: a stop was asked for
/// ([`signal::stop_requested`]) or the next save is due.
pub(crate) struct Pause {
    pub deadline: Option<Instant>,
}

impl Pause {
    #[inline]
    fn asked(&self) -> bool {
        signal::stop_requested()
    }

    #[inline]
    fn due(&self) -> bool {
        self.deadline.is_some_and(|d| Instant::now() >= d)
    }
}

/// Iterations between two looks at the clock.
const CLOCK_EVERY: u64 = 64;

/// How one external sampling traversal treats the actions below the pruning threshold.
#[derive(Clone, Copy)]
struct Walk {
    /// A pruned traversal: skip them.
    prune: bool,
    /// An importance-weighted unpruned traversal after the warm-up: multiply their regret
    /// updates, and the traverser's below them, by this (1 otherwise). Once, however many
    /// such actions lie on the path: one draw decides the whole traversal, so whatever lies
    /// under one of them is reached in the unpruned traversals only.
    boost: f64,
}

impl<G: Game> Core<G> {
    fn new(game: G, cfg: MccfrConfig, places: Places) -> Self {
        let core = Core {
            game,
            cfg,
            places,
            regret: Regrets::new(cfg.storage, cfg.regret_floor),
            sums: Sums::new(),
            every_hand: None,
            count_updates: false,
        };
        if let Places::Dense(layout) = &core.places {
            // The whole layout's segments, zeroed: pages no traversal writes take no memory.
            let mut slot = 0;
            while slot < layout.used_slots() {
                core.regret.ensure(slot);
                slot = (slot + 4096) * 2 - 4096;
            }
            let mut slot = 0;
            while slot < layout.used_sum_slots() {
                core.sums.ensure(slot);
                slot = (slot + 4096) * 2 - 4096;
            }
        }
        core
    }

    /// The first regret slot of the information set at `s`, and its first strategy sum
    /// slot (`None` where the dense layout keeps no sums), adding it to the index if new.
    #[inline]
    fn lookup(&self, s: &G::State, num_actions: usize, player: usize) -> (usize, Option<usize>) {
        match &self.places {
            Places::Index(table) => {
                let offset =
                    table.get_or_insert(self.game.info_key(s), num_actions, player, |offset| {
                        self.regret.ensure(offset);
                        self.sums.ensure(offset);
                    });
                (offset, Some(offset))
            }
            Places::Dense(layout) => {
                let p = layout.place(self.game.info_key(s), num_actions);
                debug_assert_eq!(p.player, player, "the layout's player acts here");
                (p.offset, p.sum)
            }
        }
    }

    /// Iteration `t`: one traversal per player, players in order.
    fn traverse(&self, w: &mut Worker, t: u64) {
        if let Some(every) = &self.every_hand {
            return (every.iteration)(self, w, t);
        }
        let root = self.game.root();
        for p in 0..self.game.num_players() {
            match self.cfg.sampling {
                Sampling::External => {
                    let (prune, boost) = match self.cfg.pruning {
                        Some(c) if t > c.warmup => {
                            let prune = w.rng.next_f64() < c.probability;
                            // An unpruned traversal stands in for the pruned ones on the
                            // actions they skip.
                            let boost = if c.importance_weighted && !prune {
                                1.0 / (1.0 - c.probability)
                            } else {
                                1.0
                            };
                            (prune, boost)
                        }
                        _ => (false, 1.0),
                    };
                    if prune {
                        w.stats.pruned_traversals += 1;
                    }
                    self.external(w, &mut root.clone(), p, Walk { prune, boost }, false, 0);
                }
                Sampling::Outcome { .. } => {
                    self.outcome(w, &root, p, 1.0, 1.0, 1.0, 0);
                }
                Sampling::EveryHand => {
                    unreachable!("an every-hand solver is made with `Mccfr::every_hand`")
                }
            }
        }
    }

    /// External sampling traversal for `player`; returns the sampled value. `boosted`: this
    /// node lies under an action that importance-weighted pruning boosted, so the
    /// traverser's regret updates here are multiplied by `walk.boost`.
    fn external(
        &self,
        w: &mut Worker,
        s: &mut G::State,
        player: usize,
        walk: Walk,
        boosted: bool,
        depth: usize,
    ) -> f64 {
        w.stats.nodes_touched += 1;
        self.game.look(s);
        match self.game.node(s) {
            Node::Terminal => self.game.utility(s, player),
            Node::Chance => {
                let mut f = w.scratch.take(depth);
                let a = self.game.sample_chance(s, &mut w.rng, &mut f.chance);
                w.scratch.put(depth, f);
                self.game.visit(s, a, |c| {
                    self.external(w, c, player, walk, boosted, depth + 1)
                })
            }
            Node::Player(q) => {
                let mut f = w.scratch.take(depth);
                self.game.legal_actions(s, &mut f.actions);
                let n = f.actions.len();
                let (off, sum) = self.lookup(s, n, q);
                f.probs.resize(n, 0.0);
                self.regret.matching(off, &mut f.probs);
                let v = if q == player {
                    let threshold = self.cfg.pruning.map_or(f64::NEG_INFINITY, |p| p.threshold);
                    let exempt = (walk.prune || walk.boost != 1.0) && self.game.prune_exempt(s);
                    // A pruned traversal skips the actions below the threshold; an
                    // importance-weighted unpruned one boosts them instead.
                    let may_prune = walk.prune && !exempt;
                    let may_boost = walk.boost != 1.0 && !exempt;
                    let weighted = boosted || may_boost;
                    f.values.clear();
                    f.values.resize(n, 0.0);
                    f.explored.clear();
                    f.explored.resize(n, true);
                    if weighted {
                        f.weights.clear();
                        f.weights.resize(n, if boosted { walk.boost } else { 1.0 });
                    }
                    let mut v = 0.0;
                    for i in 0..n {
                        let u = self.game.visit(s, f.actions[i], |c| {
                            let below = (may_prune || may_boost)
                                && self.regret.get(off + i) < threshold
                                && self.game.node(c) != Node::Terminal;
                            if may_prune && below {
                                return None;
                            }
                            let bi = boosted || (may_boost && below);
                            if weighted && bi {
                                f.weights[i] = walk.boost;
                            }
                            Some(self.external(w, c, player, walk, bi, depth + 1))
                        });
                        let Some(u) = u else {
                            f.explored[i] = false;
                            w.stats.pruned_actions += 1;
                            continue;
                        };
                        f.values[i] = u;
                        v += f.probs[i] * u;
                    }
                    if weighted {
                        self.regret
                            .update_weighted(off, &f.values, v, &f.explored, &f.weights);
                    } else {
                        self.regret.update(off, &f.values, v, &f.explored);
                    }
                    v
                } else {
                    if let Some(sum) = sum {
                        self.sums.add_plain(sum, &f.probs);
                    }
                    let i = w.rng.sample(&f.probs);
                    self.game.visit(s, f.actions[i], |c| {
                        self.external(w, c, player, walk, boosted, depth + 1)
                    })
                };
                w.scratch.put(depth, f);
                v
            }
        }
    }

    /// Outcome sampling traversal for `player`. `my_reach` is `player`'s
    /// reach under the current strategy, `opp_reach` everyone else's with
    /// chance, `sample_reach` the probability this history was sampled.
    /// Returns the importance-weighted value estimate of this node for
    /// `player`, with the weighting below this node only.
    #[allow(clippy::too_many_arguments)]
    fn outcome(
        &self,
        w: &mut Worker,
        s: &G::State,
        player: usize,
        my_reach: f64,
        opp_reach: f64,
        sample_reach: f64,
        depth: usize,
    ) -> f64 {
        w.stats.nodes_touched += 1;
        match self.game.node(s) {
            Node::Terminal => self.game.utility(s, player),
            Node::Chance => {
                // Sampled from the true distribution: the probability
                // cancels in opp_reach / sample_reach, so neither is scaled.
                let mut f = w.scratch.take(depth);
                let a = self.game.sample_chance(s, &mut w.rng, &mut f.chance);
                w.scratch.put(depth, f);
                let c = child(&self.game, s, a);
                self.outcome(w, &c, player, my_reach, opp_reach, sample_reach, depth + 1)
            }
            Node::Player(q) => {
                let mut f = w.scratch.take(depth);
                self.game.legal_actions(s, &mut f.actions);
                let n = f.actions.len();
                let (off, sum) = self.lookup(s, n, q);
                f.probs.resize(n, 0.0);
                self.regret.matching(off, &mut f.probs);
                let v = if q == player {
                    // Sampling policy: epsilon-uniform mix, kept in `values`.
                    let Sampling::Outcome { epsilon } = self.cfg.sampling else {
                        unreachable!()
                    };
                    let u = 1.0 / n as f64;
                    f.values.clear();
                    f.values
                        .extend(f.probs.iter().map(|&p| epsilon * u + (1.0 - epsilon) * p));
                    let i = w.rng.sample(&f.values);
                    let sp = f.values[i];
                    let pi = f.probs[i];
                    let c = child(&self.game, s, f.actions[i]);
                    let child_value = self.outcome(
                        w,
                        &c,
                        player,
                        my_reach * pi,
                        opp_reach,
                        sample_reach * sp,
                        depth + 1,
                    );
                    // Unbiased estimate of each action's value: only the
                    // sampled one is non-zero.
                    let action_value = child_value / sp;
                    let value = pi * action_value;
                    let weight = opp_reach / sample_reach;
                    for a in 0..n {
                        let av = if a == i { action_value } else { 0.0 };
                        self.regret.add(off + a, weight * (av - value));
                    }
                    if let Some(sum) = sum {
                        self.sums.add(sum, &f.probs, my_reach / sample_reach);
                    }
                    value
                } else {
                    let i = w.rng.sample(&f.probs);
                    let pi = f.probs[i];
                    let c = child(&self.game, s, f.actions[i]);
                    // Sampled on-policy: pi cancels between opp_reach and
                    // sample_reach, and the value needs no correction.
                    self.outcome(
                        w,
                        &c,
                        player,
                        my_reach,
                        opp_reach * pi,
                        sample_reach * pi,
                        depth + 1,
                    )
                };
                w.scratch.put(depth, f);
                v
            }
        }
    }
}

impl<G: Game> Mccfr<G> {
    pub fn new(game: G, cfg: MccfrConfig) -> Self {
        Self::check_not_every_hand(&cfg);
        Self::check(&cfg);
        Self::from_parts(game, cfg, Places::Index(SharedTable::new()))
    }

    /// A solver whose information sets are laid out by `layout` (Pluribus's layout, the
    /// [`crate::dense`] module): no index, the regret and strategy sum arrays allocated for
    /// the whole layout up front (untouched pages take no memory), strategy sums only for
    /// the groups that keep an average. `game` must number its keys as the layout says.
    /// Where the algorithm is the same, so is the run: on one thread every regret, every
    /// kept strategy sum and every draw is the bit for bit the index's.
    pub fn dense(game: G, cfg: MccfrConfig, layout: DenseLayout) -> Self {
        Self::check_not_every_hand(&cfg);
        Self::check(&cfg);
        Self::from_parts(game, cfg, Places::Dense(layout))
    }

    /// A solver that runs every-hand iterations ([`crate::hands`]): `cfg.sampling` is
    /// [`Sampling::EveryHand`], and `layout` the game's, a group for each decision point (or
    /// for several that share their numbers) with a set for each bucket. On one thread a run
    /// is deterministic, saved and resumed bit for bit, as today's traversal's.
    ///
    /// Panics if the settings are not an every-hand run's, or if the layout has more buckets
    /// or actions at a decision point than the traversal takes.
    pub fn every_hand(game: G, cfg: MccfrConfig, layout: DenseLayout) -> Self
    where
        G: HandGame,
    {
        assert!(
            cfg.sampling == Sampling::EveryHand,
            "`Mccfr::every_hand` runs `Sampling::EveryHand`"
        );
        Self::check(&cfg);
        if let Err(e) = crate::hands::fits(&game, &layout) {
            panic!("{e}");
        }
        let layout = match cfg.free_opponents {
            Some(_) => layout.with_free(),
            None => layout,
        };
        let mut solver = Self::from_parts(game, cfg, Places::Dense(layout));
        solver.core.every_hand = Some(EveryHand::new());
        solver
    }

    fn check_not_every_hand(cfg: &MccfrConfig) {
        assert!(
            cfg.sampling != Sampling::EveryHand,
            "an every-hand solver is made with `Mccfr::every_hand`"
        );
    }

    fn check(cfg: &MccfrConfig) {
        if let Some(l) = cfg.linear {
            assert!(l.interval > 0, "linear weighting interval must be positive");
        }
        if let Some(p) = cfg.pruning {
            assert!(
                cfg.sampling == Sampling::External,
                "pruning is only defined for external sampling"
            );
            assert!((0.0..=1.0).contains(&p.probability));
        }
        if let Sampling::Outcome { epsilon } = cfg.sampling {
            assert!(
                epsilon > 0.0 && epsilon <= 1.0,
                "outcome sampling needs 0 < epsilon <= 1"
            );
        }
        if let Some(hands) = cfg.hands_per_deal {
            assert!(
                cfg.sampling == Sampling::EveryHand,
                "a number of hands a deal is for every-hand runs only"
            );
            assert!(hands > 0, "at least one hand a deal");
        }
        if let Some(FreeOpponents { ours, theirs, .. }) = cfg.free_opponents {
            assert!(
                cfg.sampling == Sampling::EveryHand,
                "free opponents are for every-hand runs only"
            );
            assert!(ours > 0 && theirs > 0, "ours and the free opponents each have a turn");
        }
        assert!(cfg.threads >= 1, "at least one thread");
        assert!(
            cfg.threads == 1 || cfg.sampling.many_threads(),
            "several threads need external sampling"
        );
    }

    pub(crate) fn from_parts(game: G, cfg: MccfrConfig, places: Places) -> Self {
        Mccfr {
            core: Core::new(game, cfg, places),
            workers: (0..cfg.threads)
                .map(|t| Worker::new(Rng::for_thread(cfg.seed, t)))
                .collect(),
            iteration: 0,
            cores: 0,
        }
    }

    /// Pre-sizes the index for `info_sets` information sets and the arrays
    /// for `slots` (information set, action) pairs, so neither has to grow
    /// during the run if the estimates are high enough. Call it before the
    /// first iteration.
    pub fn reserve(&mut self, info_sets: usize, slots: usize) {
        let Places::Index(table) = &self.core.places else {
            panic!("the dense layout has its arrays from the start: nothing to reserve");
        };
        assert!(table.len() == 0, "reserve before the first iteration");
        self.core.places = Places::Index(SharedTable::with_capacity(info_sets));
        // Touch the first slot of every segment the arrays will need.
        let mut slot = 0;
        while slot < slots {
            self.core.regret.ensure(slot);
            self.core.sums.ensure(slot);
            slot = (slot + 4096) * 2 - 4096;
        }
    }

    pub fn game(&self) -> &G {
        &self.core.game
    }

    /// Gives the game back and frees the rest.
    pub fn into_game(self) -> G {
        self.core.game
    }

    pub fn config(&self) -> &MccfrConfig {
        &self.core.cfg
    }

    /// The dense layout, if the solver has one ([`Mccfr::dense`]).
    pub fn dense_layout(&self) -> Option<&DenseLayout> {
        match &self.core.places {
            Places::Dense(layout) => Some(layout),
            Places::Index(_) => None,
        }
    }

    /// Changes how many threads traverse from now on (a run resumed on a
    /// machine with more or fewer cores). Threads that stay keep their random
    /// streams; a dropped thread's counters are dropped with it, but not what it added
    /// ([`Mccfr::added`]).
    pub fn set_threads(&mut self, threads: usize) {
        let cfg = MccfrConfig {
            threads,
            ..self.core.cfg
        };
        Self::check(&cfg);
        self.core.cfg = cfg;
        // Mixing the iteration in keeps a thread that is added back later
        // from replaying the draws it made before it was dropped.
        let seed = cfg.seed ^ self.iteration.wrapping_mul(0x9E37_79B9_7F4A_7C15);
        let added = self.added();
        self.workers.truncate(threads);
        while self.workers.len() < threads {
            let rng = Rng::for_thread(seed, self.workers.len());
            self.workers.push(Worker::new(rng));
        }
        for w in &mut self.workers {
            w.added = Added::default();
        }
        self.workers[0].added = added;
        self.new_copies();
    }

    /// How the threads of an every-hand run share the busiest rows from now on; the default
    /// until this is called, and after a resume. A checkpoint doesn't record it.
    pub fn set_sharing(&mut self, sharing: Sharing) {
        let every = self.core.every_hand.as_mut();
        let every = every.expect("only every-hand runs share rows in more than one way");
        every.locks = Locks::new(sharing.patient);
        every.merge_every = sharing.merge_every;
        self.new_copies();
    }

    /// Whether the others' hands tremble in an every-hand run from now on; `None`, the default,
    /// also after a resume, is the run without it, bit for bit. A checkpoint doesn't record it.
    pub fn set_tremble(&mut self, tremble: Option<Tremble>) {
        if let Some(t) = tremble {
            assert!(t.chance > 0.0 && t.chance <= 0.5, "a chance of {}", t.chance);
            let least = t.corrected.unwrap_or(1.0);
            assert!((0.0..=1.0).contains(&least), "a least weight of {least}");
        }
        let every = self.core.every_hand.as_mut();
        every.expect("only every-hand runs can tremble").tremble = tremble;
    }

    /// Who sits in for some of the others in an every-hand run from now on; `None`, the default,
    /// is the run without them, bit for bit. A checkpoint can't hold them, but it records their
    /// mark ([`Visitors::mark`]): after a resume nothing trains until visitors of that mark are
    /// set, and others are refused here.
    pub fn set_visitors(&mut self, visitors: Option<Arc<dyn Visitors<G>>>)
    where
        G: HandGame + 'static,
    {
        let mark = visitors.as_ref().map(|v| v.mark());
        if self.visitors_are_missing() {
            assert_eq!(
                mark, self.core.cfg.visitors,
                "this run has other visitors than those (their marks, left what was given)"
            );
        }
        let every = self.core.every_hand.as_mut();
        every.expect("only every-hand runs have visitors").set_visitors(visitors);
        self.core.cfg.visitors = mark;
        self.workers.iter_mut().for_each(|w| w.visiting = None);
    }

    /// Whether the run has visitors by its settings that nobody has set since it was made or
    /// resumed ([`Mccfr::set_visitors`]).
    pub fn visitors_are_missing(&self) -> bool {
        let there = self.core.every_hand.as_ref().is_some_and(|e| e.visitors.is_some());
        self.core.cfg.visitors.is_some() && !there
    }

    fn check_visitors(&self) {
        assert!(
            !self.visitors_are_missing(),
            "this run has visitors by its settings: set them before it trains"
        );
    }

    /// Fresh copies for every thread, or none. The old ones hold nothing: training merges them
    /// before it returns.
    fn new_copies(&mut self) {
        let cfg = self.core.cfg;
        let merge_every = self.core.every_hand.as_ref().map_or(0, |e| e.merge_every);
        for w in &mut self.workers {
            w.copies = (merge_every > 0 && cfg.threads > 1).then(|| {
                let copies = Copies::new(merge_every, cfg.threads, cfg.storage, cfg.regret_floor);
                Box::new(copies)
            });
        }
    }

    /// The run's threads take turns on `cores` real ones, round by round; 0 gives each its own
    /// again. So a small machine learns what 64 threads learn, with their lag. On
    /// one core that lag is exact, and the same run is the same bit for bit every time. For
    /// tests and measurements: it makes nothing faster, and a checkpoint doesn't record it.
    pub fn take_turns(&mut self, cores: usize) {
        self.cores = cores;
    }

    /// The decision points the threads keep copies of (the most any thread has now), and the
    /// copies they have merged since the sharing was set.
    pub fn copies(&self) -> (usize, u64) {
        let all = || self.workers.iter().filter_map(|w| w.copies.as_ref());
        (
            all().map(|c| c.len()).max().unwrap_or(0),
            all().map(|c| c.merges).sum(),
        )
    }

    /// Every-hand threads count what they add from now on: [`Mccfr::added`], for a test that no
    /// update is lost. A few percent slower.
    pub fn count_updates(&mut self) {
        self.core.count_updates = true;
    }

    /// What the threads added since [`Mccfr::count_updates`]. Without a discount, and as long as
    /// no regret met its floor or the largest number that fits, the regrets (as stored, 32-bit
    /// integers) and the strategy sums of the whole layout add up to exactly this much more.
    pub fn added(&self) -> Added {
        let mut total = Added::default();
        for w in &self.workers {
            total.regrets += w.added.regrets;
            total.strategies += w.added.strategies;
        }
        total
    }

    /// Has the system give the dense layout's arrays their memory now, on `threads` threads,
    /// their numbers unchanged. Call it before the first round, or right after a resume: arrays
    /// that are read first don't get huge pages on Linux before 6.13 ([`crate::huge_pages`]). The
    /// run is the same, and the process then takes the arrays' whole size. Returns the bytes
    /// asked for.
    pub fn write_first(&self, threads: usize) -> usize {
        let places = &self.core.places;
        assert!(
            matches!(places, Places::Dense(_)),
            "the index's arrays grow with the run: nothing to write first"
        );
        let regrets = self.core.regret.write_first(places.used_slots(), threads);
        regrets + self.core.sums.write_first(places.used_sum_slots(), threads)
    }

    /// The information sets seen so far, in key order. Slot `i` of
    /// [`Mccfr::regrets`] and [`Mccfr::strategy_sums`] belongs to the set
    /// whose range holds `i`.
    ///
    /// The dense layout keeps no record of which sets were reached: for it, "seen" is every
    /// set with a regret or strategy sum that is not zero. A set reached whose numbers are
    /// all still zero is left out, as one never reached (both play uniformly).
    pub fn table(&self) -> InfoTable {
        self.view().0
    }

    /// Every regret, in the game's units, laid out as [`Mccfr::table`] says.
    pub fn regrets(&self) -> Vec<f64> {
        let mut out = Vec::new();
        for e in self.sorted() {
            out.extend((0..e.num_actions).map(|i| self.core.regret.get(e.offset + i)));
        }
        out
    }

    /// Every strategy sum, laid out as [`Mccfr::table`] says: zeros where the dense layout
    /// keeps none.
    pub fn strategy_sums(&self) -> Vec<f64> {
        let mut out = Vec::new();
        for e in self.sorted() {
            match e.sum {
                Some(sum) => out.extend((0..e.num_actions).map(|i| self.core.sums.get(sum + i))),
                None => out.extend(std::iter::repeat_n(0.0, e.num_actions)),
            }
        }
        out
    }

    /// Calls `f(key, regrets, strategy_sums)` once for every information set seen so far,
    /// in no particular order, with that set's regrets (in the game's units) and strategy
    /// sums. Unlike [`Mccfr::table`], [`Mccfr::regrets`] and [`Mccfr::strategy_sums`] it
    /// copies nothing but one set's numbers at a time, so a big run can be read (to write a
    /// strategy file, say) without twice its memory. The strategy sums are empty where the
    /// dense layout keeps none; "seen" is as [`Mccfr::table`] says.
    pub fn for_each_set(&self, mut f: impl FnMut(InfoKey, &[f64], &[f64])) {
        for part in 0..self.set_parts() {
            self.for_each_set_in(part, &mut f);
        }
    }

    /// How many parts [`Mccfr::for_each_set_in`] splits the information sets into.
    pub fn set_parts(&self) -> usize {
        self.core.places.parts()
    }

    /// [`Mccfr::for_each_set`] for one part of the information sets: the parts
    /// `0..set_parts()` hold every set once between them. It only reads, so several threads
    /// can each take parts of their own (a strategy file of billions of slots is written on
    /// every core this way).
    pub fn for_each_set_in(&self, part: usize, mut f: impl FnMut(InfoKey, &[f64], &[f64])) {
        let mut regrets = Vec::new();
        let mut sums = Vec::new();
        self.for_each_seen_in(part, |e| {
            regrets.clear();
            sums.clear();
            regrets.extend((0..e.num_actions).map(|i| self.core.regret.get(e.offset + i)));
            if let Some(sum) = e.sum {
                sums.extend((0..e.num_actions).map(|i| self.core.sums.get(sum + i)));
            }
            f(e.key, &regrets, &sums);
        });
    }

    /// Calls `f(key, regrets, strategy_sums)` for every information set of the dense
    /// layout's groups `groups` ([`Mccfr::dense`]), in the layout's order: group after group,
    /// and within a group member after member, so keys `member x groups + group`
    /// ([`DenseLayout::key`]). Unlike [`Mccfr::for_each_set_in`], every set of those groups is
    /// visited, those never reached included (their numbers are all zero), so a reader that
    /// writes the sets in layout order (the streamed strategy file, design B's E3) needs no
    /// record of which were reached. The regrets are in the game's units and the strategy
    /// sums are empty where the layout keeps none, as [`Mccfr::for_each_set`] gives them. It
    /// only reads, so several threads can each take ranges of their own.
    ///
    /// Panics if the solver has no dense layout, or if `groups` is not a range of its groups.
    pub fn for_each_dense_set(
        &self,
        groups: std::ops::Range<usize>,
        mut f: impl FnMut(InfoKey, &[f64], &[f64]),
    ) {
        let Places::Dense(layout) = &self.core.places else {
            panic!("for_each_dense_set reads the dense layout, and this solver has the index");
        };
        assert!(
            groups.start <= groups.end && groups.end <= layout.groups(),
            "groups {}..{} of a dense layout of {}",
            groups.start,
            groups.end,
            layout.groups()
        );
        let mut regrets = Vec::new();
        let mut sums = Vec::new();
        for (key, p) in layout.sets_in(groups.start, groups.end) {
            regrets.clear();
            sums.clear();
            regrets.extend((0..p.num_actions).map(|i| self.core.regret.get(p.offset + i)));
            if let Some(sum) = p.sum {
                sums.extend((0..p.num_actions).map(|i| self.core.sums.get(sum + i)));
            }
            f(key, &regrets, &sums);
        }
    }

    /// Lets `f(key, regrets, strategy_sums)` change the numbers of every information set of the
    /// dense layout's groups `groups`, in the order of [`Mccfr::for_each_dense_set`]. What `f`
    /// leaves in the slices is stored: regrets in the storage's own precision and range, never
    /// below [`MccfrConfig::regret_floor`]. For starting a run from numbers of another one
    /// (`docs/research/runs/trainer_hands/train_on/`); no training calls it by itself.
    ///
    /// Panics if the solver has no dense layout, or if `groups` is not a range of its groups.
    pub fn edit_dense_sets(
        &mut self,
        groups: std::ops::Range<usize>,
        mut f: impl FnMut(InfoKey, &mut [f64], &mut [f64]),
    ) {
        let Places::Dense(layout) = &self.core.places else {
            panic!("edit_dense_sets writes to the dense layout, and this solver has the index");
        };
        assert!(
            groups.start <= groups.end && groups.end <= layout.groups(),
            "groups {}..{} of a dense layout of {}",
            groups.start,
            groups.end,
            layout.groups()
        );
        let (regret, sums) = (&self.core.regret, &self.core.sums);
        let (mut r, mut s) = (Vec::new(), Vec::new());
        for (key, p) in layout.sets_in(groups.start, groups.end) {
            r.clear();
            s.clear();
            r.extend((0..p.num_actions).map(|i| regret.get(p.offset + i)));
            if let Some(sum) = p.sum {
                s.extend((0..p.num_actions).map(|i| sums.get(sum + i)));
            }
            f(key, &mut r, &mut s);
            assert!(
                r.len() == p.num_actions && r.iter().chain(&s).all(|x| x.is_finite()),
                "information set {key:#x}: every regret and sum is a finite number"
            );
            for (i, &x) in r.iter().enumerate() {
                if x != regret.get(p.offset + i) {
                    regret.set(p.offset + i, x);
                }
            }
            for (i, &x) in s.iter().enumerate() {
                let slot = p.sum.expect("sums were given") + i;
                if x != sums.get(slot) {
                    sums.set(slot, x);
                }
            }
        }
    }

    /// Calls `f(key, regrets)` for the free opponents' regrets
    /// ([`MccfrConfig::free_opponents`]) at every information set of the groups `groups`, in the
    /// order of [`Mccfr::for_each_dense_set`]. Nothing where there are none.
    pub fn for_each_free_set(
        &self,
        groups: std::ops::Range<usize>,
        mut f: impl FnMut(InfoKey, &[f64]),
    ) {
        let Some(layout) = self.dense_layout().filter(|l| l.has_free()) else {
            return;
        };
        let mut regrets = Vec::new();
        for g in groups {
            let of = layout.group(g);
            for member in 0..of.sets {
                let p = layout.member((layout.groups() + g) as u32, member as usize, of.actions);
                regrets.clear();
                regrets.extend((0..of.actions).map(|i| self.core.regret.get(p.offset + i)));
                f(layout.key(g, member), &regrets);
            }
        }
    }

    /// The information sets of one part seen so far: all of the index's, the dense
    /// layout's with a number that is not zero.
    fn for_each_seen_in(&self, part: usize, mut f: impl FnMut(Slots)) {
        let dense = matches!(self.core.places, Places::Dense(_));
        self.core.places.for_each_in(part, |e| {
            if dense && !self.has_numbers(&e) {
                return;
            }
            f(e);
        });
    }

    /// Whether a set has a regret or strategy sum that is not zero.
    fn has_numbers(&self, e: &Slots) -> bool {
        (0..e.num_actions).any(|i| self.core.regret.get(e.offset + i) != 0.0)
            || e.sum
                .is_some_and(|sum| (0..e.num_actions).any(|i| self.core.sums.get(sum + i) != 0.0))
    }

    /// Every information set seen so far, in key order.
    fn sorted(&self) -> Vec<Slots> {
        let mut all = Vec::new();
        for part in 0..self.set_parts() {
            self.for_each_seen_in(part, |e| all.push(e));
        }
        all.sort_unstable_by_key(|e| e.key);
        all
    }

    /// The table in key order, with each set's slots.
    fn view(&self) -> (InfoTable, Vec<Slots>) {
        let entries = self.sorted();
        let mut table = InfoTable::with_capacity(entries.len());
        for e in &entries {
            table.get_or_insert(e.key, e.num_actions, e.player);
        }
        (table, entries)
    }

    /// Counters summed over every thread.
    pub fn stats(&self) -> MccfrStats {
        let mut total = MccfrStats::default();
        for w in &self.workers {
            total.nodes_touched += w.stats.nodes_touched;
            total.pruned_traversals += w.stats.pruned_traversals;
            total.pruned_actions += w.stats.pruned_actions;
        }
        total
    }

    /// Times a thread found a decision point's lock taken, over every thread since the solver
    /// was made or resumed (every-hand runs, [`crate::hands`]): what sharing the rows costs.
    pub fn lock_waits(&self) -> u64 {
        self.workers.iter().map(|w| w.lock_waits).sum()
    }

    /// What the tables take. For the dense layout: every information set and slot of the
    /// layout, its records as the index, strategy sums where it keeps them (what is in use is
    /// what play reached, as the process's resident memory shows).
    pub fn memory(&self) -> Memory {
        let (info_sets, slots, sum_slots) = match &self.core.places {
            Places::Index(table) => {
                let mut slots = 0;
                table.for_each(|e| slots += e.num_actions);
                (table.len(), slots, slots)
            }
            Places::Dense(layout) => (
                layout.info_sets() as usize,
                layout.slots() as usize,
                layout.sum_slots() as usize,
            ),
        };
        let regrets = match self.core.cfg.free_opponents {
            Some(_) => 2 * slots,
            None => slots,
        };
        Memory {
            info_sets,
            slots,
            index_bytes: self.core.places.index_bytes(),
            regret_bytes: regrets * self.core.regret.bytes_per_slot(),
            strategy_bytes: sum_slots * 8,
            reserved_bytes: self.core.regret.allocated_bytes() + self.core.sums.allocated_bytes(),
        }
    }

    /// The regret-matching strategy at every information set seen so far.
    pub fn current_policy(&self) -> TabularPolicy {
        let (table, entries) = self.view();
        let mut cur = vec![0.0; table.slots()];
        for (set, e) in table.sets().iter().zip(&entries) {
            self.core.regret.matching(e.offset, &mut cur[set.range()]);
        }
        TabularPolicy::from_weights(&table, &cur)
    }

    fn discount(&mut self) {
        let Some(l) = self.core.cfg.linear else {
            return;
        };
        let t = self.iteration;
        if !t.is_multiple_of(l.interval) || t > l.until {
            return;
        }
        let k = (t / l.interval) as f64;
        let d = k / (k + 1.0);
        let threads = self.core.cfg.threads;
        self.core
            .regret
            .scale_all(self.core.places.used_slots(), d, threads);
        self.core
            .sums
            .scale_all(self.core.places.used_sum_slots(), d, threads);
    }

    /// The last iteration that can run before the next discount is due.
    fn stretch_end(&self, until: u64) -> u64 {
        match self.core.cfg.linear {
            Some(l) if self.iteration < l.until => {
                until.min((self.iteration / l.interval + 1) * l.interval)
            }
            _ => until,
        }
    }
}

impl<G: Game + Sync> Mccfr<G> {
    /// Runs up to iteration `until`, or until `pause` says to stop. Returns
    /// true when it stopped early.
    pub(crate) fn advance(&mut self, until: u64, pause: Option<&Pause>) -> bool {
        self.check_visitors();
        if self.core.cfg.threads == 1 {
            self.advance_alone(until, pause)
        } else {
            self.advance_together(until, pause)
        }
    }

    fn advance_alone(&mut self, until: u64, pause: Option<&Pause>) -> bool {
        while self.iteration < until {
            self.iteration += 1;
            self.core.traverse(&mut self.workers[0], self.iteration);
            self.discount();
            if let Some(p) = pause {
                if p.asked() || (self.iteration.is_multiple_of(CLOCK_EVERY) && p.due()) {
                    return self.iteration < until;
                }
            }
        }
        false
    }

    /// Every thread takes the next iteration number from a shared counter,
    /// runs that iteration's traversals, and takes another. The threads stop
    /// together where a discount is due, since the discount rewrites every
    /// slot and must have the tables to itself.
    fn advance_together(&mut self, until: u64, pause: Option<&Pause>) -> bool {
        while self.iteration < until {
            let end = self.stretch_end(until);
            let next = AtomicU64::new(self.iteration + 1);
            let halt = AtomicBool::new(false);
            let core = &self.core;
            let each = match self.cores {
                0 => 1,
                cores => self.workers.len().div_ceil(cores),
            };
            std::thread::scope(|scope| {
                for (i, mine) in self.workers.chunks_mut(each).enumerate() {
                    let (next, halt) = (&next, &halt);
                    scope.spawn(move || {
                        let (mut done, turns) = (0u64, mine.len() as u64);
                        while !halt.load(Ordering::Relaxed) {
                            let w = &mut mine[(done % turns) as usize];
                            let t = next.fetch_add(1, Ordering::Relaxed);
                            if t > end {
                                break;
                            }
                            core.traverse(w, t);
                            core.end_round(w, t);
                            done += 1;
                            if let Some(p) = pause {
                                // Thread 0 keeps the clock for everyone.
                                if p.asked()
                                    || (i == 0 && done.is_multiple_of(CLOCK_EVERY) && p.due())
                                {
                                    halt.store(true, Ordering::Relaxed);
                                }
                            }
                        }
                        mine.iter_mut().for_each(|w| core.settle(w));
                    });
                }
            });
            // Every number taken up to `end` was run to its end.
            self.iteration = (next.into_inner() - 1).min(end);
            self.core.places.collect();
            self.discount();
            if halt.into_inner() && self.iteration < until {
                return true;
            }
        }
        false
    }
}

impl<G: Game + Sync> Solver for Mccfr<G> {
    /// One iteration on the calling thread, whatever `threads` is.
    fn iterate(&mut self) {
        self.check_visitors();
        self.iteration += 1;
        self.core.traverse(&mut self.workers[0], self.iteration);
        self.core.settle(&mut self.workers[0]);
        self.core.places.collect();
        self.discount();
    }

    /// `n` more iterations, on as many threads as the configuration says.
    fn run(&mut self, n: u64) {
        self.advance(self.iteration + n, None);
        self.core.places.collect();
    }

    fn iterations(&self) -> u64 {
        self.iteration
    }

    /// The average strategy; where the dense layout keeps no strategy sums, the current
    /// one (regret matching).
    fn average_policy(&self) -> TabularPolicy {
        let (table, entries) = self.view();
        let mut sums = vec![0.0; table.slots()];
        for (set, e) in table.sets().iter().zip(&entries) {
            match e.sum {
                Some(sum) => {
                    for (i, x) in sums[set.range()].iter_mut().enumerate() {
                        *x = self.core.sums.get(sum + i);
                    }
                }
                None => self.core.regret.matching(e.offset, &mut sums[set.range()]),
            }
        }
        TabularPolicy::from_weights(&table, &sums)
    }

    fn info_sets(&self) -> usize {
        self.core.places.len()
    }

    fn nodes_touched(&self) -> u64 {
        self.stats().nodes_touched
    }
}
