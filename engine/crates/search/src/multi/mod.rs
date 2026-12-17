//! The multiway solver (Phase 8b, 1.4): a subgame of the table with three or more players
//! in the pot, solved by the `cfr` crate's batched external-sampling Linear MCCFR
//! ([`cfr::BatchedMccfr`]), the same answer on any number of threads.
//!
//! - [`tree`]: the subgame's betting over real states, from a round's start to the end of
//!   the hand, with chance nodes where cards come.
//! - [`game`]: the subgame as a `cfr::Game`: the hands drawn from the ranges, exact hands in
//!   the root's round and [`LaterHands`] numbers after it, payoffs as `nlhe` pays.
//! - [`exact`]: exact values, best responses and NashConv on turn and river subgames of two
//!   or three holders (the checks Q1 and Q2), and on turns stopped at the river's card
//!   ([`exact_limited`], the rollouts' expectation at the leaves).
//! - [`rollout`]: the rest of the hand from a leaf, through a strategy (Mark 3) biased by each
//!   seat's continuation.
//! - [`ladder`]: the search menus, a ladder for each round, and the rule that picks a rung.
//!
//! Pieces S3b, S3c and S3d of the plan: subgames to the end of the hand; the depth rule with
//! its leaves (four continuations a seat, rollouts); the ladder, the searcher's frozen
//! decisions, re-solving with off-tree actions added ([`extras_for`]) and the ranges after a
//! round ([`MultiSolve::ranges_after`]).
//!
//! The multiway fix ([`MultiFix`], `docs/research/runs/s1b/multiway_fix/DESIGN.md`): the
//! searcher's real hand in a traversal of its own, and the root round's other hands by
//! their bucket; off by default, when a solve is what it was before the fix to the bit.

pub mod exact;
pub mod game;
pub mod ladder;
pub mod rollout;
pub mod tree;

use std::sync::Arc;
use std::time::{Duration, Instant};

use cfr::{BatchConfig, BatchedMccfr, Solver};
use nlhe::{Action, Card, State};

use abstract_game::Offers;

pub use exact::{
    exact, exact_limited, exact_on, root_actions, ExactReport, LeafRest, MultiPolicy, RootActions,
};
pub use game::{
    BucketHands, DealRange, ExactHands, Frozen, LaterHands, MultiError, MultiGame, MultiState,
    RootKeys,
};
pub use ladder::{choose, ladder, Choice, Rung, MAX_DECISIONS};
pub use rollout::{Rollout, StrategyRollout, CONTINUATIONS};
pub use tree::{DepthRule, Kind, MultiNode, MultiTree};

use crate::cards::NUM_COMBOS;
use crate::street::{find_action, legalize, Extra};

/// How a multiway subgame is solved.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct MultiSettings {
    /// Iterations (whole batches; each is one traversal per player).
    pub iterations: u64,
    /// Iterations a batch (part of the answer).
    pub batch: usize,
    /// Threads (never part of the answer).
    pub threads: usize,
    pub seed: u64,
    /// Linear weighting up to this iteration (`None`: none).
    pub linear_until: Option<u64>,
    /// Hands under this share of a range's largest weight are never dealt (Phase 7's 0.001).
    pub prune: f64,
}

impl Default for MultiSettings {
    fn default() -> MultiSettings {
        MultiSettings {
            iterations: 100_000,
            batch: 64,
            threads: 1,
            seed: 1,
            linear_until: Some(u64::MAX),
            prune: 0.001,
        }
    }
}

/// The multiway fix's switches (`docs/research/runs/s1b/multiway_fix/DESIGN.md`); the
/// default is none of them, a solve as before the fix.
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq)]
pub struct MultiFix {
    /// The focus (`mfocus=on`): the searcher's seat and real hand ([`MultiGame::with_focus`]).
    pub focus: Option<(usize, usize)>,
    /// How the root's round knows its hands (`mkeys`; [`MultiGame::with_bucket_keys`]).
    pub keys: RootKeys,
    /// Count each row's updates ([`MultiSolve::updates`]); changes nothing solved.
    pub count: bool,
}

/// What a multiway subgame starts from.
pub struct MultiSpot<'a> {
    /// The real state at the start of the round (made-up cards; the real board is `board`).
    pub start: &'a State,
    /// The board face up on the round's street.
    pub board: &'a [Card],
    /// Each seat's weights over the 1,326 combos, `Some` for every seat in the hand.
    pub ranges: Vec<Option<&'a [f64]>>,
    /// The real off-menu actions of the round, where they were taken.
    pub extras: &'a [Extra],
    /// Where the subgame stops ([`DepthRule::for_round`] in play).
    pub depth: DepthRule,
    /// What plays the hand out from the leaves (needed when the depth rule makes any).
    pub rollout: Option<Arc<dyn Rollout>>,
    /// The searcher's decisions earlier in the round, frozen to the strategies it played them
    /// with (1.6; empty for the round's first solve).
    pub frozen: &'a [Frozen],
}

/// What may stop a multiway solve before its iterations: the 10 s limit (plan 2.3). The
/// default stops nothing.
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq)]
pub struct MultiBound {
    /// The work cap: no batch starts once the run's work ([`MultiSolve::work`]: states the
    /// solver's walks visited, the rollouts' included) has reached this. Counted, not timed,
    /// so a capped solve is the same on any machine and any number of threads.
    pub work: Option<u64>,
    /// The clock guard: no batch starts unless three batches at the run's mean pace so far
    /// (one more, and room for the check after it) end before this; none starts after it.
    pub deadline: Option<Instant>,
    /// A run stopped by the cap or the clock under this many iterations (in all) is not to
    /// be played ([`MultiRun::playable`]): the plan's 4,096 for a multiway solve.
    pub min_iterations: u64,
}

/// Why a bounded run ended.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum MultiStop {
    /// Its iterations were done.
    Done,
    /// The work cap.
    Work,
    /// The clock guard.
    Clock,
}

/// What a bounded run did ([`MultiSolve::run_bounded`]).
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct MultiRun {
    /// Iterations in all, after the run.
    pub iterations: u64,
    /// The run's work.
    pub work: u64,
    pub stop: MultiStop,
    /// The bound's minimum.
    pub min_iterations: u64,
    /// Seconds the run took.
    pub seconds: f64,
}

impl MultiRun {
    /// Whether the solve may be played: it did its iterations, or it reached the minimum
    /// before the cap or the clock stopped it. Otherwise Mark 3 plays the decision (plan 2.3,
    /// the fallback).
    pub fn playable(&self) -> bool {
        self.stop == MultiStop::Done || self.iterations >= self.min_iterations
    }
}

/// A solved (or solving) multiway subgame.
pub struct MultiSolve<L: LaterHands> {
    solver: BatchedMccfr<MultiGame<L>>,
    /// The work of every run so far ([`MultiSolve::work`]).
    work: u64,
}

impl<L: LaterHands> MultiSolve<L> {
    /// The subgame of `spot` with `menus` at every decision, set up but not solved.
    pub fn new(
        spot: &MultiSpot<'_>,
        menus: &dyn Offers,
        later: L,
        settings: &MultiSettings,
    ) -> Result<MultiSolve<L>, MultiError> {
        MultiSolve::new_with(spot, menus, later, settings, &MultiFix::default())
    }

    /// [`MultiSolve::new`] with the multiway fix's switches `fix`. A focus whose hand can't be
    /// focused (pruned or blocked) is dropped ([`MultiSolve::focus`] says).
    pub fn new_with(
        spot: &MultiSpot<'_>,
        menus: &dyn Offers,
        later: L,
        settings: &MultiSettings,
        fix: &MultiFix,
    ) -> Result<MultiSolve<L>, MultiError> {
        let tree = MultiTree::build(spot.start, menus, spot.extras, spot.depth);
        let mut game = MultiGame::new(tree, spot.board, &spot.ranges, settings.prune, later)?
            .with_frozen(spot.frozen)?;
        match &spot.rollout {
            Some(r) => game = game.with_rollout(r.clone()),
            None if game.tree().leaves() > 0 => {
                return Err(MultiError(
                    "the subgame has leaves and nothing to play them out".into(),
                ))
            }
            None => {}
        }
        if fix.keys == RootKeys::Bucket {
            game = game.with_bucket_keys();
        }
        if let Some((seat, combo)) = fix.focus {
            game = game.with_focus(seat, combo);
        }
        let cfg = BatchConfig::new(settings.seed)
            .batch(settings.batch)
            .threads(settings.threads)
            .linear_until(settings.linear_until)
            .count_updates(fix.count);
        Ok(MultiSolve {
            solver: BatchedMccfr::new(game, cfg),
            work: 0,
        })
    }

    /// [`MultiSolve::new`] and `settings.iterations` iterations.
    pub fn solve(
        spot: &MultiSpot<'_>,
        menus: &dyn Offers,
        later: L,
        settings: &MultiSettings,
    ) -> Result<MultiSolve<L>, MultiError> {
        MultiSolve::solve_with(spot, menus, later, settings, &MultiFix::default())
    }

    /// [`MultiSolve::new_with`] and `settings.iterations` iterations.
    pub fn solve_with(
        spot: &MultiSpot<'_>,
        menus: &dyn Offers,
        later: L,
        settings: &MultiSettings,
        fix: &MultiFix,
    ) -> Result<MultiSolve<L>, MultiError> {
        let mut s = MultiSolve::new_with(spot, menus, later, settings, fix)?;
        s.run(settings.iterations);
        Ok(s)
    }

    /// The focused seat and hand, if the solve has a focus ([`MultiFix::focus`]).
    pub fn focus(&self) -> Option<(usize, usize)> {
        self.game().focus()
    }

    /// The regret and average updates of `combo`'s row at decision `node` of the root's round
    /// ([`MultiFix::count`]; `None` when the solve doesn't count or never met the row). With
    /// bucket keys, the row of the combo's bucket (the focused hand's own row).
    pub fn updates(&self, node: u32, combo: usize) -> Option<[u64; 2]> {
        self.solver.updates(self.game().decision_key(node, combo))
    }

    /// [`MultiSolve::updates`] of `seat`'s continuation pick at leaf `node` with `combo`.
    pub fn pick_updates(&self, node: u32, seat: usize, combo: usize) -> Option<[u64; 2]> {
        self.solver.updates(self.game().leaf_key(node, seat, combo))
    }

    /// Runs whole batches until at least `iterations` more are done.
    pub fn run(&mut self, iterations: u64) {
        let before = self.counted();
        self.solver.run_batches(iterations);
        self.work += self.counted() - before;
    }

    /// [`MultiSolve::run`] within `bound`: whole batches until at least `iterations` more
    /// are done, or until the work cap or the clock guard stops it, between two batches.
    /// Without a deadline the run depends only on the subgame, the settings and the bound,
    /// the same to the bit on any number of threads; a run nothing stops is
    /// [`MultiSolve::run`]'s.
    pub fn run_bounded(&mut self, iterations: u64, bound: &MultiBound) -> MultiRun {
        let started = Instant::now();
        let before = self.counted();
        let first = self.solver.iterations();
        let batch = self.solver.config().batch as u64;
        let mut stop = MultiStop::Done;
        let mut last = started;
        let mut batching = Duration::ZERO;
        self.solver
            .run_batches_while(iterations, |game, done, nodes| {
                let now = Instant::now();
                if done > first {
                    batching += now - last;
                }
                if let Some(cap) = bound.work {
                    if nodes + game.rollout_states() - before >= cap {
                        stop = MultiStop::Work;
                        return false;
                    }
                }
                if let Some(deadline) = bound.deadline {
                    let batches = ((done - first) / batch) as u32;
                    let next = match batches {
                        0 => now,
                        b => now + 3 * batching / b,
                    };
                    if next >= deadline {
                        stop = MultiStop::Clock;
                        return false;
                    }
                }
                last = Instant::now();
                true
            });
        let work = self.counted() - before;
        self.work += work;
        MultiRun {
            iterations: self.solver.iterations(),
            work,
            stop,
            min_iterations: bound.min_iterations,
            seconds: started.elapsed().as_secs_f64(),
        }
    }

    /// The work of every run so far: the states the solver's walks visited (`cfr`'s nodes
    /// touched), the rollouts' states included (plan 2.3's measure for a multiway solve).
    pub fn work(&self) -> u64 {
        self.work
    }

    /// The solver's nodes touched and the game's rollout states, in all.
    fn counted(&self) -> u64 {
        self.solver.nodes_touched() + self.solver.game().rollout_states()
    }

    pub fn iterations(&self) -> u64 {
        self.solver.iterations()
    }

    pub fn game(&self) -> &MultiGame<L> {
        self.solver.game()
    }

    pub fn tree(&self) -> &MultiTree {
        self.solver.game().tree()
    }

    pub fn solver(&self) -> &BatchedMccfr<MultiGame<L>> {
        &self.solver
    }

    /// The average strategy of `combo` at decision `node` of the root's round (uniform
    /// where it was never met; with bucket keys, its bucket's row unless it is the focus).
    pub fn average(&self, node: u32, combo: usize, out: &mut [f64]) {
        self.solver
            .average(self.game().decision_key(node, combo), out);
    }

    /// The current strategy (regret matching) of `combo` at decision `node` of the root's
    /// round.
    pub fn current(&self, node: u32, combo: usize, out: &mut [f64]) {
        self.solver
            .current(self.game().decision_key(node, combo), out);
    }

    /// The average strategy of `seat`'s continuations at leaf `node` with `combo` (uniform
    /// where never met).
    pub fn pick_average(&self, node: u32, seat: usize, combo: usize, out: &mut [f64]) {
        self.solver
            .average(self.game().leaf_key(node, seat, combo), out);
    }

    /// The average strategy as a [`MultiPolicy`], in every round.
    pub fn average_policy(&self) -> impl MultiPolicy + '_ {
        AveragePolicy(self)
    }

    /// The strategy the solve plays at decision `node` of the root's round with `combo`
    /// (1.7): a frozen decision's own, else the average (uniform where never met, as for a
    /// hand pruned from the range).
    pub fn strategy(&self, node: u32, combo: usize, out: &mut [f64]) {
        match self.game().frozen(node) {
            Some(f) => {
                let m = out.len();
                out.copy_from_slice(&f[combo * m..(combo + 1) * m]);
            }
            None => self.average(node, combo, out),
        }
    }

    /// Decision `node` of the root's round frozen to [`MultiSolve::strategy`] for every combo:
    /// what the round's next solve keeps once the searcher has acted there (1.6).
    pub fn freeze(&self, node: u32) -> Frozen {
        let tree = self.tree();
        assert_eq!(tree.node(node).kind, Kind::Decision, "a decision is frozen");
        let m = tree.num_actions(node);
        let mut probs = vec![0.0; NUM_COMBOS * m];
        for (c, row) in probs.chunks_exact_mut(m).enumerate() {
            self.strategy(node, c, row);
        }
        Frozen {
            path: tree.path(node),
            actions: tree.actions(node).collect(),
            probs,
        }
    }

    /// Every seat's range after the round's real `actions` from the root (1.5): its range at
    /// the root (`ranges[seat]`) times [`MultiSolve::strategy`] of each action it took on the
    /// way, for every combo. A range the update would leave without weight is kept as it was
    /// (a line its modelled strategy never takes). `Err(k)` when the `k`-th action is not in
    /// the root's round of the tree.
    pub fn ranges_after(
        &self,
        ranges: &[Option<&[f64]>],
        actions: &[Action],
    ) -> Result<Vec<Option<Vec<f64>>>, usize> {
        let tree = self.tree();
        let street = tree.state(0).street();
        let mut out: Vec<Option<Vec<f64>>> = ranges.iter().map(|r| r.map(|w| w.to_vec())).collect();
        let mut at = 0u32;
        let mut probs = Vec::new();
        for (k, &a) in actions.iter().enumerate() {
            let n = tree.node(at);
            if n.kind != Kind::Decision || n.street != street {
                return Err(k);
            }
            let here: Vec<Action> = tree.actions(at).collect();
            let i = find_action(tree.state(at), &here, a).ok_or(k)?;
            if let Some(Some(w)) = out.get_mut(n.seat as usize) {
                probs.resize(here.len(), 0.0);
                let updated: Vec<f64> = w
                    .iter()
                    .enumerate()
                    .map(|(c, &x)| {
                        if x == 0.0 {
                            return 0.0;
                        }
                        self.strategy(at, c, &mut probs);
                        x * probs[i]
                    })
                    .collect();
                if updated.iter().any(|&x| x > 0.0) {
                    *w = updated;
                }
            }
            at = tree.child(at, i);
        }
        Ok(out)
    }
}

/// A solve's average strategy in every round (uniform where never met).
struct AveragePolicy<'a, L: LaterHands>(&'a MultiSolve<L>);

impl<L: LaterHands> MultiPolicy for AveragePolicy<'_, L> {
    fn probs(&self, node: u32, combo: usize, out: &mut [f64]) {
        self.0.average(node, combo, out)
    }

    fn later_probs(&self, node: u32, later: u16, hand: u32, out: &mut [f64]) {
        self.0
            .solver
            .average(MultiGame::<L>::key(node, later, hand), out)
    }

    fn pick_probs(&self, leaf: u32, seat: usize, combo: usize, out: &mut [f64]) {
        self.0.pick_average(leaf, seat, combo, out)
    }
}

/// `extras` with each of the round's real `actions` that isn't in the tree added where it
/// was made, legalized (Phase 7's way, 1.6): the tree of `start`, `menus`, the extras and
/// `depth` then walks every action. `None` when an action comes where the tree has no
/// decision (past a leaf, a card or the end).
pub fn extras_for(
    start: &State,
    menus: &dyn Offers,
    depth: DepthRule,
    mut extras: Vec<Extra>,
    actions: &[Action],
) -> Option<Vec<Extra>> {
    for _ in 0..=actions.len() {
        let tree = MultiTree::build(start, menus, &extras, depth);
        match tree.walk(actions) {
            Ok(_) => return Some(extras),
            Err(j) => {
                let at = tree.walk(&actions[..j]).ok()?;
                if tree.node(at).kind != Kind::Decision {
                    return None;
                }
                extras.push(Extra {
                    path: tree.path(at),
                    action: legalize(tree.state(at), actions[j]),
                });
            }
        }
    }
    None
}
