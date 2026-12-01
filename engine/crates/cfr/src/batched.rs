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
//! others act ("simple" averaging, as OpenSpiel and Pluribus). With linear weighting
//! ([`BatchConfig::linear_until`]) iteration `t` adds its regrets and its strategy with
//! weight `min(t, until)`: Linear CFR (Brown and Sandholm 2019) up to `until`, then every
//! iteration alike, as Pluribus stopped its discounting (exactly, rather than in Pluribus's
//! steps). Regret matching doesn't change with the scale. Nothing is pruned.

use crate::game::{child, Game, InfoKey, Node};
use crate::policy::{regret_matching, TabularPolicy};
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
}

impl BatchConfig {
    /// Batches of 64, one thread, linear weighting throughout.
    pub fn new(seed: u64) -> BatchConfig {
        BatchConfig {
            seed,
            batch: 64,
            threads: 1,
            linear_until: Some(u64::MAX),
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

/// What one information set gets from one visit: regrets or strategy weights.
#[derive(Clone, Copy, Debug)]
struct Change {
    key: InfoKey,
    player: u32,
    actions: u32,
    /// Where its values start in [`Changes::values`].
    first: u32,
    /// Regrets (the traverser's) or strategy weights (another player's).
    regret: bool,
}

/// One iteration's changes, in the order it made them.
#[derive(Default)]
struct Changes {
    sets: Vec<Change>,
    values: Vec<f64>,
    nodes: u64,
}

impl Changes {
    fn push(&mut self, key: InfoKey, player: usize, values: &[f64], regret: bool) {
        self.sets.push(Change {
            key,
            player: player as u32,
            actions: values.len() as u32,
            first: self.values.len() as u32,
            regret,
        });
        self.values.extend_from_slice(values);
    }
}

/// External-sampling Linear MCCFR in batches ([`crate::batched`]).
pub struct BatchedMccfr<G: Game> {
    game: G,
    cfg: BatchConfig,
    table: InfoTable,
    regrets: Vec<f64>,
    sums: Vec<f64>,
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
            table: InfoTable::new(),
            regrets: Vec::new(),
            sums: Vec::new(),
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
        &self.table
    }

    /// The current strategy (regret matching) at `key`, uniform where it has never been met.
    pub fn current(&self, key: InfoKey, out: &mut [f64]) {
        match self.table.get(key) {
            Some(i) => regret_matching(&self.regrets[self.table.set(i).range()], out),
            None => out.fill(1.0 / out.len() as f64),
        }
    }

    /// The average strategy at `key`, uniform where it has never been met (or has no weight).
    pub fn average(&self, key: InfoKey, out: &mut [f64]) {
        let w = self
            .table
            .get(key)
            .map(|i| &self.sums[self.table.set(i).range()]);
        let total: f64 = w.map_or(0.0, |w| w.iter().sum());
        match w {
            Some(w) if total > 0.0 => {
                for (o, x) in out.iter_mut().zip(w) {
                    *o = x / total;
                }
            }
            _ => out.fill(1.0 / out.len() as f64),
        }
    }

    /// Runs whole batches until at least `iterations` more are done (a multiple of the
    /// batch size).
    pub fn run_batches(&mut self, iterations: u64) {
        let target = self.iteration + iterations;
        while self.iteration < target {
            self.batch();
        }
    }

    /// One batch of [`BatchConfig::batch`] iterations.
    pub fn batch(&mut self) {
        let first = self.iteration + 1;
        let n = self.cfg.batch as u64;
        let threads = self.cfg.threads.min(self.cfg.batch);
        let results: Vec<Changes> = if threads == 1 {
            let mut scratch = Scratch::default();
            (first..first + n)
                .map(|t| self.iterate_one(t, &mut scratch))
                .collect()
        } else {
            let this = &*self;
            let per = n.div_ceil(threads as u64);
            std::thread::scope(|scope| {
                let handles: Vec<_> = (0..threads as u64)
                    .map(|k| {
                        let (a, b) = (first + k * per, (first + (k + 1) * per).min(first + n));
                        scope.spawn(move || {
                            let mut scratch = Scratch::default();
                            (a..b)
                                .map(|t| this.iterate_one(t, &mut scratch))
                                .collect::<Vec<_>>()
                        })
                    })
                    .collect();
                handles
                    .into_iter()
                    .flat_map(|h| h.join().expect("a batch thread panicked"))
                    .collect()
            })
        };
        for (k, changes) in results.into_iter().enumerate() {
            let t = first + k as u64;
            self.apply(&changes, self.cfg.weight(t));
        }
        self.iteration += n;
    }

    /// Adds one iteration's changes with `weight`, new information sets joining the table.
    fn apply(&mut self, changes: &Changes, weight: f64) {
        self.nodes_touched += changes.nodes;
        for c in &changes.sets {
            let (i, new) = self
                .table
                .get_or_insert(c.key, c.actions as usize, c.player as usize);
            if new {
                self.regrets.resize(self.table.slots(), 0.0);
                self.sums.resize(self.table.slots(), 0.0);
            }
            let range = self.table.set(i).range();
            assert_eq!(
                range.len(),
                c.actions as usize,
                "an information set's actions changed"
            );
            let values = &changes.values[c.first as usize..c.first as usize + range.len()];
            let target = if c.regret {
                &mut self.regrets[range]
            } else {
                &mut self.sums[range]
            };
            for (x, v) in target.iter_mut().zip(values) {
                *x += weight * v;
            }
        }
    }

    /// Iteration `t` against the regrets as they are: its changes.
    fn iterate_one(&self, t: u64, scratch: &mut Scratch) -> Changes {
        let mut rng = iteration_rng(self.cfg.seed, t);
        let mut out = Changes::default();
        let root = self.game.root();
        for p in 0..self.game.num_players() {
            self.external(&root, p, &mut rng, scratch, &mut out, 0);
        }
        out
    }

    /// The external sampling traversal for `player` from `s`; returns the sampled value.
    fn external(
        &self,
        s: &G::State,
        player: usize,
        rng: &mut Rng,
        scratch: &mut Scratch,
        out: &mut Changes,
        depth: usize,
    ) -> f64 {
        out.nodes += 1;
        match self.game.node(s) {
            Node::Terminal => self.game.utility(s, player),
            Node::Chance => {
                let mut f = scratch.take(depth);
                let a = self.game.sample_chance(s, rng, &mut f.chance);
                scratch.put(depth, f);
                let c = child(&self.game, s, a);
                self.external(&c, player, rng, scratch, out, depth + 1)
            }
            Node::Player(q) => {
                let mut f = scratch.take(depth);
                self.game.legal_actions(s, &mut f.actions);
                let n = f.actions.len();
                let key = self.game.info_key(s);
                f.probs.resize(n, 0.0);
                self.current(key, &mut f.probs[..n]);
                let v = if q == player {
                    f.values.clear();
                    f.values.resize(n, 0.0);
                    let mut v = 0.0;
                    for i in 0..n {
                        let c = child(&self.game, s, f.actions[i]);
                        let u = self.external(&c, player, rng, scratch, out, depth + 1);
                        f.values[i] = u;
                        v += f.probs[i] * u;
                    }
                    for x in f.values.iter_mut() {
                        *x -= v;
                    }
                    out.push(key, q, &f.values[..n], true);
                    v
                } else {
                    out.push(key, q, &f.probs[..n], false);
                    let i = rng.sample(&f.probs[..n]);
                    let c = child(&self.game, s, f.actions[i]);
                    self.external(&c, player, rng, scratch, out, depth + 1)
                };
                scratch.put(depth, f);
                v
            }
        }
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
        TabularPolicy::from_weights(&self.table, &self.sums)
    }

    fn info_sets(&self) -> usize {
        self.table.len()
    }

    fn nodes_touched(&self) -> u64 {
        self.nodes_touched
    }

    /// Runs whole batches until at least `n` more iterations are done.
    fn run(&mut self, n: u64) {
        self.run_batches(n);
    }
}
