//! The multiway solver (Phase 8b, 1.4): a subgame of the table with three or more players
//! in the pot, solved by the `cfr` crate's batched external-sampling Linear MCCFR
//! ([`cfr::BatchedMccfr`]), the same answer on any number of threads.
//!
//! - [`tree`]: the subgame's betting over real states, from a round's start to the end of
//!   the hand, with chance nodes where cards come.
//! - [`game`]: the subgame as a `cfr::Game`: the hands drawn from the ranges, exact hands in
//!   the root's round and [`LaterHands`] numbers after it, payoffs as `nlhe` pays.
//! - [`exact`]: exact values, best responses and NashConv on river subgames of two or three
//!   holders (the checks Q1 and Q2).
//! - [`rollout`]: the rest of the hand from a leaf, through a strategy (Mark 3) biased by each
//!   seat's continuation.
//!
//! Pieces S3b and S3c of the plan: subgames to the end of the hand, and the depth rule with
//! its leaves (four continuations a seat, rollouts). The ladder, frozen own actions and
//! re-solving come next.

pub mod exact;
pub mod game;
pub mod rollout;
pub mod tree;

use std::sync::Arc;

use cfr::{BatchConfig, BatchedMccfr, Solver};
use nlhe::{Card, State};

use abstract_game::Offers;

pub use exact::{exact, ExactReport, MultiPolicy};
pub use game::{BucketHands, DealRange, ExactHands, LaterHands, MultiError, MultiGame, MultiState};
pub use rollout::{Rollout, StrategyRollout, CONTINUATIONS};
pub use tree::{DepthRule, Kind, MultiNode, MultiTree};

use crate::street::Extra;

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
}

/// A solved (or solving) multiway subgame.
pub struct MultiSolve<L: LaterHands> {
    solver: BatchedMccfr<MultiGame<L>>,
}

impl<L: LaterHands> MultiSolve<L> {
    /// The subgame of `spot` with `menus` at every decision, set up but not solved.
    pub fn new(
        spot: &MultiSpot<'_>,
        menus: &dyn Offers,
        later: L,
        settings: &MultiSettings,
    ) -> Result<MultiSolve<L>, MultiError> {
        let tree = MultiTree::build(spot.start, menus, spot.extras, spot.depth);
        let mut game = MultiGame::new(tree, spot.board, &spot.ranges, settings.prune, later)?;
        match &spot.rollout {
            Some(r) => game = game.with_rollout(r.clone()),
            None if game.tree().leaves() > 0 => {
                return Err(MultiError(
                    "the subgame has leaves and nothing to play them out".into(),
                ))
            }
            None => {}
        }
        let cfg = BatchConfig::new(settings.seed)
            .batch(settings.batch)
            .threads(settings.threads)
            .linear_until(settings.linear_until);
        Ok(MultiSolve {
            solver: BatchedMccfr::new(game, cfg),
        })
    }

    /// [`MultiSolve::new`] and `settings.iterations` iterations.
    pub fn solve(
        spot: &MultiSpot<'_>,
        menus: &dyn Offers,
        later: L,
        settings: &MultiSettings,
    ) -> Result<MultiSolve<L>, MultiError> {
        let mut s = MultiSolve::new(spot, menus, later, settings)?;
        s.run(settings.iterations);
        Ok(s)
    }

    /// Runs whole batches until at least `iterations` more are done.
    pub fn run(&mut self, iterations: u64) {
        self.solver.run_batches(iterations);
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
    /// where it was never met).
    pub fn average(&self, node: u32, combo: usize, out: &mut [f64]) {
        self.solver
            .average(MultiGame::<L>::key(node, 0, combo as u32), out);
    }

    /// The current strategy (regret matching) of `combo` at decision `node` of the root's
    /// round.
    pub fn current(&self, node: u32, combo: usize, out: &mut [f64]) {
        self.solver
            .current(MultiGame::<L>::key(node, 0, combo as u32), out);
    }

    /// The average strategy of `seat`'s continuations at leaf `node` with `combo` (uniform
    /// where never met).
    pub fn pick_average(&self, node: u32, seat: usize, combo: usize, out: &mut [f64]) {
        self.solver
            .average(MultiGame::<L>::pick_key(node, seat, combo), out);
    }

    /// The average strategy as a [`MultiPolicy`].
    pub fn average_policy(&self) -> impl MultiPolicy + '_ {
        move |node: u32, combo: usize, out: &mut [f64]| self.average(node, combo, out)
    }
}
