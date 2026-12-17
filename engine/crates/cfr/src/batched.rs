//! Batched Monte Carlo CFR: external sampling with linear weighting, the same run bit for bit
//! on any number of threads (Phase 8b's multiway search, `search::multi`).
//!
//! Iterations run in batches of a fixed size. Within a batch every iteration reads the
//! regrets as they were when the batch started and writes its changes to a list of its own;
//! when the batch ends the lists are added in iteration order, and the information sets met
//! for the first time join the table in that order. Each iteration draws from its own
//! generator, made from the seed and the iteration's number. So a run depends only on the
//! game, the seed and the batch size, never on the threads or their timing, unlike
//! [`crate::Mccfr`] on several threads. The price is a lag: an iteration doesn't see the
//! changes of the other iterations in its batch.
//!
//! One iteration is one traversal per player, players in order, as in [`crate::Mccfr`]: the
//! traverser tries every one of its actions, chance and the other players are sampled (the
//! others from their current strategy), and the average strategy is accumulated where the
//! others act ("simple" averaging, as OpenSpiel and Pluribus). A game with one player (the
//! multiway search's spots where every other seat is all in) has no other traverser, so
//! there the player's own traversal accumulates it, at each of its nodes with its current
//! strategy weighted by its own reach (the product of its current strategy along the path;
//! chance is sampled, as in the other players' traversals). Before that, such a player's
//! average strategy stayed uniform. Games of two or more players run as before, to the bit.
//! With linear weighting
//! ([`BatchConfig::linear_until`]) iteration `t` adds its regrets and its strategy with
//! weight `min(t, until)`: Linear CFR (Brown and Sandholm 2019) up to `until`, then every
//! iteration alike, as Pluribus stopped its discounting (exactly, rather than in Pluribus's
//! steps). Regret matching doesn't change with the scale. Nothing is pruned.
//!
//! **Threads** (S3e). A run keeps its threads for all its batches. A batch's iterations are
//! handed out in chunks, in order, to whichever thread is free, and each thread records, for
//! every change, the information set's index in the table (read anyway for the current
//! strategy). Then one thread adds the information sets met for the first time, in iteration
//! order, and applies their changes, and every thread applies the changes of the information
//! sets it owns (blocks of 64 in table order), in iteration order. Each sum gets the same
//! additions in the same order as on one thread, so the run is the same to the bit; no hash
//! lookup is left to one thread.
//!
//! **The focus** (the multiway search's fix, `docs/research/runs/s1b/multiway_fix/DESIGN.md`).
//! A game whose [`Game::focus`] names a player and a root gets one more traversal an
//! iteration, after the players' own: that player's, from that root (the game draws what it
//! focuses on there, the searcher's real hand). In it the player learns only where
//! [`Game::focused`] says, its regrets as in its own traversals and its average strategy
//! weighted by its own reach (as a lone player's), and nobody else's strategy is accumulated.
//! A game without a focus runs as before, to the bit.
//!
//! **Counts** ([`BatchConfig::count_updates`]): each information set's regret and average
//! updates (the changes applied to it), for reports; they change no sum.

use std::sync::atomic::Ordering::{AcqRel, Acquire, Relaxed, Release};
use std::sync::atomic::{AtomicBool, AtomicU64, AtomicUsize};
use std::sync::RwLock;

use crate::game::{child, Game, InfoKey, Node};
use crate::policy::TabularPolicy;
use crate::rng::Rng;
use crate::scratch::Scratch;
use crate::table::InfoTable;
use crate::Solver;

/// How a batched run goes.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct BatchConfig {
    pub seed: u64,
    /// Iterations a batch. Part of the run: another size is another run.
    pub batch: usize,
    /// Threads a batch's iterations are shared among. Never changes the run.
    pub threads: usize,
    /// Iteration `t` weighted by `min(t, until)` (Linear CFR up to `until`), or with `None`
    /// every iteration alike.
    pub linear_until: Option<u64>,
    /// Count each information set's regret and average updates ([`BatchedMccfr::updates`]).
    /// Never changes the run.
    pub count_updates: bool,
}

impl BatchConfig {
    /// Batches of 64, one thread, linear weighting throughout.
    pub fn new(seed: u64) -> BatchConfig {
        BatchConfig {
            seed,
            batch: 64,
            threads: 1,
            linear_until: Some(u64::MAX),
            count_updates: false,
        }
    }

    pub fn batch(mut self, batch: usize) -> BatchConfig {
        self.batch = batch;
        self
    }

    pub fn threads(mut self, threads: usize) -> BatchConfig {
        self.threads = threads;
        self
    }

    /// Linear weighting up to iteration `until` (`None`: none).
    pub fn linear_until(mut self, until: Option<u64>) -> BatchConfig {
        self.linear_until = until;
        self
    }

    /// Counts each information set's updates ([`BatchConfig::count_updates`]).
    pub fn count_updates(mut self, count: bool) -> BatchConfig {
        self.count_updates = count;
        self
    }

    /// The weight iteration `t` adds with.
    pub fn weight(&self, t: u64) -> f64 {
        match self.linear_until {
            Some(until) => t.min(until) as f64,
            None => 1.0,
        }
    }
}

/// The generator of iteration `t` of a run seeded `seed`.
fn iteration_rng(seed: u64, t: u64) -> Rng {
    let mut z = seed ^ t.wrapping_mul(0x9E37_79B9_7F4A_7C15);
    z = (z ^ (z >> 30)).wrapping_mul(0xBF58_476D_1CE4_E5B9);
    z = (z ^ (z >> 27)).wrapping_mul(0x94D0_49BB_1331_11EB);
    Rng::new(z ^ (z >> 31))
}

/// An information set the table didn't have when the batch started.
const UNSEEN: u32 = u32::MAX;

/// Information sets are applied by their owner thread in blocks of this many, in table order,
/// so two threads seldom write the same cache line.
const BLOCK: u32 = 64;

/// The thread of `owners` that applies the changes of information set `set`.
#[inline]
fn owner(set: u32, owners: usize) -> usize {
    (set / BLOCK) as usize % owners
}

/// What one information set gets from one visit: regrets or strategy weights.
#[derive(Clone, Copy, Debug)]
struct Change {
    key: InfoKey,
    /// The iteration's weight.
    weight: f64,
    /// Its index in the table, or [`UNSEEN`] until the batch's new sets are added.
    set: u32,
    /// Where its values start in [`Part::values`].
    first: u32,
    actions: u32,
    player: u32,
    /// Regrets (the traverser's) or strategy weights (another player's).
    regret: bool,
}

/// One thread's share of a batch: the chunks of iterations it walked, in the order it walked
/// them, and their changes in that order: those to information sets the table had, split by
/// the thread that applies them, and the others apart. Aligned so that no two threads' parts
/// share a cache line: a thread writes its part at every node it visits.
#[derive(Default)]
#[repr(align(128))]
struct Part {
    values: Vec<f64>,
    owned: Vec<Vec<Change>>,
    unseen: Vec<Change>,
    /// The chunks walked, in walking order.
    chunks: Vec<u32>,
    /// Where each chunk walked starts in each list of changes: `owned[0]` to
    /// `owned[owners - 1]`, then `unseen` (`owners + 1` entries a chunk).
    starts: Vec<u32>,
    nodes: u64,
}

impl Part {
    fn clear(&mut self, owners: usize) {
        self.values.clear();
        self.owned.resize_with(owners, Vec::new);
        for o in &mut self.owned {
            o.clear();
        }
        self.unseen.clear();
        self.chunks.clear();
        self.starts.clear();
        self.nodes = 0;
    }

    /// Starts chunk `chunk`: its changes are the ones recorded from here to the next start.
    fn start(&mut self, chunk: u32) {
        self.chunks.push(chunk);
        for o in &self.owned {
            self.starts.push(o.len() as u32);
        }
        self.starts.push(self.unseen.len() as u32);
    }

    /// List `list` of changes: `owned[list]`, or `unseen` for `list == owners`.
    fn list(&self, list: usize) -> &[Change] {
        self.owned.get(list).unwrap_or(&self.unseen)
    }

    /// Where the changes of the `m`th chunk walked are in list `list`.
    fn span(&self, m: usize, list: usize) -> std::ops::Range<usize> {
        let width = self.owned.len() + 1;
        let start = self.starts[m * width + list] as usize;
        let end = match self.starts.get((m + 1) * width + list) {
            Some(&end) => end as usize,
            None => self.list(list).len(),
        };
        start..end
    }
}

/// Where each chunk of a batch was walked, in iteration order: (part, its `m`th chunk).
type Order = Vec<(u32, u32)>;

/// The order of the chunks `parts` walked.
fn order_of<P: std::ops::Deref<Target = Part>>(parts: &[P], order: &mut Order) {
    let chunks: usize = parts.iter().map(|p| p.chunks.len()).sum();
    order.clear();
    order.resize(chunks, (u32::MAX, u32::MAX));
    for (k, part) in parts.iter().enumerate() {
        for (m, &c) in part.chunks.iter().enumerate() {
            order[c as usize] = (k as u32, m as u32);
        }
    }
    assert!(
        order.iter().all(|&(k, _)| k != u32::MAX),
        "every chunk walked once"
    );
}

/// The table and the per-action sums. The sums are `f64`s kept as bits in atomics so the
/// threads of a batch can add to their own information sets at the same time; every load and
/// store is relaxed, and the batch's barriers order them.
#[derive(Default)]
struct Store {
    table: InfoTable,
    regrets: Vec<AtomicU64>,
    sums: Vec<AtomicU64>,
    /// With [`BatchConfig::count_updates`]: each information set's regret and average updates,
    /// by its index in the table (else empty).
    updates: Vec<[AtomicU64; 2]>,
    counting: bool,
}

impl Store {
    /// The current strategy (regret matching) of information set `set` (uniform if unseen).
    fn current(&self, set: u32, out: &mut [f64]) {
        if set == UNSEEN {
            out.fill(1.0 / out.len() as f64);
            return;
        }
        let range = self.table.set(set).range();
        for (o, r) in out.iter_mut().zip(&self.regrets[range]) {
            *o = f64::from_bits(r.load(Relaxed));
        }
        // `regret_matching` on its own output: each value is read before it is written.
        let mut sum = 0.0;
        for o in out.iter_mut() {
            let x = if *o > 0.0 { *o } else { 0.0 };
            *o = x;
            sum += x;
        }
        if sum > 0.0 {
            out.iter_mut().for_each(|x| *x /= sum);
        } else {
            let p = 1.0 / out.len() as f64;
            out.fill(p);
        }
    }

    /// Adds `change`'s values, read from `values`, to its information set.
    #[inline]
    fn add(&self, change: &Change, values: &[f64]) {
        let range = self.table.set(change.set).range();
        assert_eq!(
            range.len(),
            change.actions as usize,
            "an information set's actions changed"
        );
        let values = &values[change.first as usize..change.first as usize + range.len()];
        let target = if change.regret {
            &self.regrets[range]
        } else {
            &self.sums[range]
        };
        for (x, v) in target.iter().zip(values) {
            let y = f64::from_bits(x.load(Relaxed)) + change.weight * v;
            x.store(y.to_bits(), Relaxed);
        }
        if self.counting {
            // Only the set's owner (or the thread adding the batch's new sets) adds to it.
            let u = &self.updates[change.set as usize][!change.regret as usize];
            u.store(u.load(Relaxed) + 1, Relaxed);
        }
    }

    /// Adds the batch's new information sets to the table in iteration order (the chunks in
    /// `order`) and applies their changes. Returns the nodes the batch visited.
    fn add_unseen<P: std::ops::DerefMut<Target = Part>>(
        &mut self,
        parts: &mut [P],
        order: &Order,
    ) -> u64 {
        for &(k, m) in order {
            let part = &mut *parts[k as usize];
            let span = part.span(m as usize, part.owned.len());
            for c in &mut part.unseen[span.clone()] {
                let (i, new) =
                    self.table
                        .get_or_insert(c.key, c.actions as usize, c.player as usize);
                if new {
                    let slots = self.table.slots();
                    self.regrets.resize_with(slots, || AtomicU64::new(0));
                    self.sums.resize_with(slots, || AtomicU64::new(0));
                    if self.counting {
                        let sets = self.table.len();
                        self.updates.resize_with(sets, Default::default);
                    }
                }
                c.set = i;
            }
            for c in &part.unseen[span] {
                self.add(c, &part.values);
            }
        }
        parts.iter().map(|p| p.nodes).sum()
    }

    /// Applies the changes owned by thread `owner`, in iteration order (the chunks in
    /// `order`).
    fn add_owned<P: std::ops::Deref<Target = Part>>(
        &self,
        parts: &[P],
        order: &Order,
        owner: usize,
    ) {
        for &(k, m) in order {
            let part = &*parts[k as usize];
            for c in &part.owned[owner][part.span(m as usize, owner)] {
                self.add(c, &part.values);
            }
        }
    }
}

/// Iterations against the regrets as they were at the batch's start.
struct Walk<'a, G> {
    game: &'a G,
    cfg: &'a BatchConfig,
    store: &'a Store,
    owners: usize,
}

impl<G: Game> Walk<'_, G> {
    /// Iteration `t`: its changes into `part`.
    fn iterate(&self, t: u64, scratch: &mut Scratch, part: &mut Part) {
        let mut rng = iteration_rng(self.cfg.seed, t);
        let weight = self.cfg.weight(t);
        let root = self.game.root();
        for p in 0..self.game.num_players() {
            self.external(&root, p, &mut rng, scratch, part, weight, 1.0, 0);
        }
        if let Some((p, root)) = self.game.focus() {
            self.focused(&root, p, &mut rng, scratch, part, weight, 1.0, 0);
        }
    }

    /// Records one visit's values.
    #[allow(clippy::too_many_arguments)]
    fn push(
        &self,
        part: &mut Part,
        key: InfoKey,
        set: u32,
        player: usize,
        values: &[f64],
        regret: bool,
        weight: f64,
    ) {
        let c = Change {
            key,
            weight,
            set,
            first: u32::try_from(part.values.len()).expect("a part's values fit 32 bits"),
            actions: values.len() as u32,
            player: player as u32,
            regret,
        };
        part.values.extend_from_slice(values);
        if set == UNSEEN {
            part.unseen.push(c);
        } else {
            part.owned[owner(set, self.owners)].push(c);
        }
    }

    /// The external sampling traversal for `player` from `s`; returns the sampled value.
    /// `reach` is `player`'s own reach of `s` under its current strategy, used only when it is
    /// the game's one player (it then accumulates its own average strategy).
    #[allow(clippy::too_many_arguments)]
    fn external(
        &self,
        s: &G::State,
        player: usize,
        rng: &mut Rng,
        scratch: &mut Scratch,
        part: &mut Part,
        weight: f64,
        reach: f64,
        depth: usize,
    ) -> f64 {
        part.nodes += 1;
        match self.game.node(s) {
            Node::Terminal => self.game.utility(s, player),
            Node::Chance => {
                let mut f = scratch.take(depth);
                let a = self.game.sample_chance(s, rng, &mut f.chance);
                scratch.put(depth, f);
                let c = child(self.game, s, a);
                self.external(&c, player, rng, scratch, part, weight, reach, depth + 1)
            }
            Node::Player(q) => {
                let mut f = scratch.take(depth);
                self.game.legal_actions(s, &mut f.actions);
                let n = f.actions.len();
                let key = self.game.info_key(s);
                let set = self.store.table.get(key).unwrap_or(UNSEEN);
                f.probs.resize(n, 0.0);
                self.store.current(set, &mut f.probs[..n]);
                let v = if q == player {
                    // Nobody else traverses in a one-player game: the player accumulates its
                    // own average strategy here, weighted by its own reach.
                    let alone = self.game.num_players() == 1;
                    if alone && reach > 0.0 {
                        self.push(part, key, set, q, &f.probs[..n], false, weight * reach);
                    }
                    f.values.clear();
                    f.values.resize(n, 0.0);
                    let mut v = 0.0;
                    for i in 0..n {
                        let c = child(self.game, s, f.actions[i]);
                        let r = if alone { reach * f.probs[i] } else { reach };
                        let u = self.external(&c, player, rng, scratch, part, weight, r, depth + 1);
                        f.values[i] = u;
                        v += f.probs[i] * u;
                    }
                    for x in f.values.iter_mut() {
                        *x -= v;
                    }
                    self.push(part, key, set, q, &f.values[..n], true, weight);
                    v
                } else {
                    self.push(part, key, set, q, &f.probs[..n], false, weight);
                    let i = rng.sample(&f.probs[..n]);
                    let c = child(self.game, s, f.actions[i]);
                    self.external(&c, player, rng, scratch, part, weight, reach, depth + 1)
                };
                scratch.put(depth, f);
                v
            }
        }
    }
}

impl<G: Game> Walk<'_, G> {
    /// The focused traversal for `player` from `s` ([`Game::focus`]); returns the sampled
    /// value. As [`Walk::external`], but `player` learns only where [`Game::focused`] says, its
    /// average strategy weighted by `reach` (its own reach of `s` under its current strategy),
    /// and the others' strategies are not accumulated.
    #[allow(clippy::too_many_arguments)]
    fn focused(
        &self,
        s: &G::State,
        player: usize,
        rng: &mut Rng,
        scratch: &mut Scratch,
        part: &mut Part,
        weight: f64,
        reach: f64,
        depth: usize,
    ) -> f64 {
        part.nodes += 1;
        match self.game.node(s) {
            Node::Terminal => self.game.utility(s, player),
            Node::Chance => {
                let mut f = scratch.take(depth);
                let a = self.game.sample_chance(s, rng, &mut f.chance);
                scratch.put(depth, f);
                let c = child(self.game, s, a);
                self.focused(&c, player, rng, scratch, part, weight, reach, depth + 1)
            }
            Node::Player(q) => {
                let mut f = scratch.take(depth);
                self.game.legal_actions(s, &mut f.actions);
                let n = f.actions.len();
                let key = self.game.info_key(s);
                let set = self.store.table.get(key).unwrap_or(UNSEEN);
                f.probs.resize(n, 0.0);
                self.store.current(set, &mut f.probs[..n]);
                let v = if q == player {
                    let learns = self.game.focused(s);
                    if learns && reach > 0.0 {
                        self.push(part, key, set, q, &f.probs[..n], false, weight * reach);
                    }
                    f.values.clear();
                    f.values.resize(n, 0.0);
                    let mut v = 0.0;
                    for i in 0..n {
                        let c = child(self.game, s, f.actions[i]);
                        let r = reach * f.probs[i];
                        let u = self.focused(&c, player, rng, scratch, part, weight, r, depth + 1);
                        f.values[i] = u;
                        v += f.probs[i] * u;
                    }
                    if learns {
                        for x in f.values.iter_mut() {
                            *x -= v;
                        }
                        self.push(part, key, set, q, &f.values[..n], true, weight);
                    }
                    v
                } else {
                    let i = rng.sample(&f.probs[..n]);
                    let c = child(self.game, s, f.actions[i]);
                    self.focused(&c, player, rng, scratch, part, weight, reach, depth + 1)
                };
                scratch.put(depth, f);
                v
            }
        }
    }
}

/// A barrier that spins (then yields) rather than sleeping: a batch's threads meet four
/// times a batch, too often for a sleeping barrier's wake-up. If a thread panics, the
/// others panic at their next wait instead of waiting forever.
struct SpinBarrier {
    threads: usize,
    waiting: AtomicUsize,
    round: AtomicUsize,
    broken: AtomicBool,
}

impl SpinBarrier {
    fn new(threads: usize) -> SpinBarrier {
        SpinBarrier {
            threads,
            waiting: AtomicUsize::new(0),
            round: AtomicUsize::new(0),
            broken: AtomicBool::new(false),
        }
    }

    fn wait(&self) {
        let round = self.round.load(Acquire);
        if self.waiting.fetch_add(1, AcqRel) + 1 == self.threads {
            self.waiting.store(0, Relaxed);
            self.round.store(round.wrapping_add(1), Release);
            return;
        }
        let mut spins = 0u32;
        while self.round.load(Acquire) == round {
            assert!(
                !self.broken.load(Relaxed),
                "another thread of the batch panicked"
            );
            if spins < 4_000 {
                spins += 1;
                std::hint::spin_loop();
            } else {
                std::thread::yield_now();
            }
        }
    }
}

/// Marks the barrier broken if its thread unwinds.
struct BreakOnPanic<'a>(&'a SpinBarrier);

impl Drop for BreakOnPanic<'_> {
    fn drop(&mut self) {
        if std::thread::panicking() {
            self.0.broken.store(true, Relaxed);
        }
    }
}

/// External-sampling Linear MCCFR in batches ([`crate::batched`]).
pub struct BatchedMccfr<G: Game> {
    game: G,
    cfg: BatchConfig,
    store: Store,
    iteration: u64,
    nodes_touched: u64,
}

impl<G> BatchedMccfr<G>
where
    G: Game + Sync,
    G::State: Send,
{
    pub fn new(game: G, cfg: BatchConfig) -> BatchedMccfr<G> {
        assert!(cfg.batch >= 1, "a batch has at least one iteration");
        assert!(cfg.threads >= 1, "at least one thread");
        BatchedMccfr {
            game,
            cfg,
            store: Store {
                counting: cfg.count_updates,
                ..Store::default()
            },
            iteration: 0,
            nodes_touched: 0,
        }
    }

    pub fn game(&self) -> &G {
        &self.game
    }

    pub fn config(&self) -> &BatchConfig {
        &self.cfg
    }

    /// The information sets met so far, in the order they were met.
    pub fn table(&self) -> &InfoTable {
        &self.store.table
    }

    /// The current strategy (regret matching) at `key`, uniform where it has never been met.
    pub fn current(&self, key: InfoKey, out: &mut [f64]) {
        let set = self.store.table.get(key).unwrap_or(UNSEEN);
        self.store.current(set, out);
    }

    /// The regret and average updates applied to the information set at `key` so far
    /// ([`BatchConfig::count_updates`]): `None` when the run doesn't count or never met it.
    pub fn updates(&self, key: InfoKey) -> Option<[u64; 2]> {
        let i = self.store.table.get(key)?;
        let u = self.store.updates.get(i as usize)?;
        Some([u[0].load(Relaxed), u[1].load(Relaxed)])
    }

    /// The average strategy at `key`, uniform where it has never been met (or has no weight).
    pub fn average(&self, key: InfoKey, out: &mut [f64]) {
        let Some(i) = self.store.table.get(key) else {
            out.fill(1.0 / out.len() as f64);
            return;
        };
        let range = self.store.table.set(i).range();
        for (o, x) in out.iter_mut().zip(&self.store.sums[range]) {
            *o = f64::from_bits(x.load(Relaxed));
        }
        let total: f64 = out.iter().sum();
        if total > 0.0 {
            out.iter_mut().for_each(|x| *x /= total);
        } else {
            out.fill(1.0 / out.len() as f64);
        }
    }

    /// Runs whole batches until at least `iterations` more are done (a multiple of the
    /// batch size).
    pub fn run_batches(&mut self, iterations: u64) {
        self.run_batches_while(iterations, |_, _, _| true);
    }

    /// [`BatchedMccfr::run_batches`], with `go_on` asked before each batch: it sees the
    /// game, the iterations done in all and the nodes touched in all, and `false` ends the
    /// run there. Between batches the threads only wait, so a run `go_on` stops is the same
    /// to the bit as one of the iterations it reached, on any number of threads.
    pub fn run_batches_while<F>(&mut self, iterations: u64, go_on: F)
    where
        F: FnMut(&G, u64, u64) -> bool + Send,
    {
        let target = self.iteration + iterations;
        if self.iteration >= target {
            return;
        }
        let threads = self.cfg.threads.min(self.cfg.batch);
        if threads == 1 {
            self.run_alone(target, go_on);
        } else {
            self.run_shared(target, threads, go_on);
        }
    }

    /// One batch of [`BatchConfig::batch`] iterations.
    pub fn batch(&mut self) {
        self.run_batches(self.cfg.batch as u64);
    }

    /// Batches on this thread until `target`, or until `go_on` says stop.
    fn run_alone<F: FnMut(&G, u64, u64) -> bool>(&mut self, target: u64, mut go_on: F) {
        let n = self.cfg.batch as u64;
        let mut scratch = Scratch::default();
        let mut part = Part::default();
        let order: Order = vec![(0, 0)];
        while self.iteration < target && go_on(&self.game, self.iteration, self.nodes_touched) {
            let first = self.iteration + 1;
            part.clear(1);
            part.start(0);
            let walk = Walk {
                game: &self.game,
                cfg: &self.cfg,
                store: &self.store,
                owners: 1,
            };
            for t in first..first + n {
                walk.iterate(t, &mut scratch, &mut part);
            }
            let mut parts = [&mut part];
            self.nodes_touched += self.store.add_unseen(&mut parts, &order);
            self.store.add_owned(&[&part], &order, 0);
            self.iteration += n;
        }
    }

    /// Batches on `threads` new threads, kept for the whole run, until `target` or until
    /// `go_on` says stop (asked by the first thread while the others wait). A batch's
    /// iterations are handed out in chunks, in order, to whichever thread is free; they read
    /// the sums as the batch found them; then the first thread adds the batch's new
    /// information sets in iteration order, and every thread applies the changes of the
    /// information sets it owns in iteration order. Each sum gets the same additions in the
    /// same order as on one thread, so the run is the same to the bit.
    ///
    /// This thread only waits. It made the game and the table, and what a walking thread
    /// allocates (its buffers, written at every node) can land beside them: walking here
    /// cost every thread about a quarter of its speed on a three-way river (S3e).
    fn run_shared<F>(&mut self, target: u64, threads: usize, mut go_on: F)
    where
        F: FnMut(&G, u64, u64) -> bool + Send,
    {
        let n = self.cfg.batch as u64;
        // About 16 chunks a thread: small enough that the threads finish together, big
        // enough that taking one costs nothing.
        let chunk = (n / (16 * threads as u64)).max(1);
        let chunks = n.div_ceil(chunk);
        let BatchedMccfr {
            game,
            cfg,
            store,
            iteration,
            nodes_touched,
        } = self;
        let (game, cfg) = (&*game, &*cfg);
        let store = RwLock::new(store);
        let parts: Vec<RwLock<Part>> = (0..threads).map(|_| RwLock::default()).collect();
        let order = RwLock::new(Order::new());
        let barrier = SpinBarrier::new(threads);
        let first = AtomicU64::new(0);
        let next = AtomicU64::new(0);
        let stop = AtomicBool::new(false);
        // Thread `k`'s chunks of the batch starting at `first`.
        let walk = |k: usize, scratch: &mut Scratch| {
            let f = first.load(Relaxed);
            let store = store.read().unwrap();
            let walk = Walk {
                game,
                cfg,
                store: &store,
                owners: threads,
            };
            let mut part = parts[k].write().unwrap();
            part.clear(threads);
            loop {
                let c = next.fetch_add(1, Relaxed);
                if c >= chunks {
                    break;
                }
                part.start(c as u32);
                let a = f + c * chunk;
                for t in a..(a + chunk).min(f + n) {
                    walk.iterate(t, scratch, &mut part);
                }
            }
        };
        // Thread `k`'s information sets.
        let apply = |k: usize| {
            let store = store.read().unwrap();
            let order = order.read().unwrap();
            let parts: Vec<_> = parts.iter().map(|p| p.read().unwrap()).collect();
            store.add_owned(&parts, &order, k);
        };
        std::thread::scope(|scope| {
            for k in 1..threads {
                let (walk, apply, barrier, stop) = (&walk, &apply, &barrier, &stop);
                scope.spawn(move || {
                    let _guard = BreakOnPanic(barrier);
                    let mut scratch = Scratch::default();
                    loop {
                        barrier.wait(); // a batch is set, or the run is over
                        if stop.load(Relaxed) {
                            return;
                        }
                        walk(k, &mut scratch);
                        barrier.wait(); // every chunk is walked
                        barrier.wait(); // the new information sets are in
                        apply(k);
                        barrier.wait(); // the batch is applied
                    }
                });
            }
            scope.spawn(|| {
                let _guard = BreakOnPanic(&barrier);
                let mut scratch = Scratch::default();
                while *iteration < target && go_on(game, *iteration, *nodes_touched) {
                    first.store(*iteration + 1, Relaxed);
                    next.store(0, Relaxed);
                    barrier.wait();
                    walk(0, &mut scratch);
                    barrier.wait();
                    {
                        let mut store = store.write().unwrap();
                        let mut parts: Vec<_> = parts.iter().map(|p| p.write().unwrap()).collect();
                        let mut order = order.write().unwrap();
                        order_of(&parts, &mut order);
                        *nodes_touched += store.add_unseen(&mut parts, &order);
                    }
                    barrier.wait();
                    apply(0);
                    barrier.wait();
                    *iteration += n;
                }
                stop.store(true, Relaxed);
                barrier.wait();
            });
        });
    }
}

impl<G> Solver for BatchedMccfr<G>
where
    G: Game + Sync,
    G::State: Send,
{
    /// One batch: [`BatchConfig::batch`] iterations, not one.
    fn iterate(&mut self) {
        self.batch();
    }

    fn iterations(&self) -> u64 {
        self.iteration
    }

    fn average_policy(&self) -> TabularPolicy {
        let sums: Vec<f64> = self
            .store
            .sums
            .iter()
            .map(|x| f64::from_bits(x.load(Relaxed)))
            .collect();
        TabularPolicy::from_weights(&self.store.table, &sums)
    }

    fn info_sets(&self) -> usize {
        self.store.table.len()
    }

    fn nodes_touched(&self) -> u64 {
        self.nodes_touched
    }

    /// Runs whole batches until at least `n` more iterations are done.
    fn run(&mut self, n: u64) {
        self.run_batches(n);
    }
}
