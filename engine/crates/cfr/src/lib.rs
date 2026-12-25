//! Counterfactual regret minimization core for PokerScribe.
//!
//! - [`Game`]: the n-player game interface (chance with explicit
//!   probabilities, information set keys, legal actions, utilities).
//! - [`Cfr`]: full-width vanilla CFR, CFR+, Linear CFR and Discounted CFR.
//! - [`Mccfr`]: Monte Carlo CFR with external or outcome sampling, linear
//!   weighting and Pluribus-style negative-regret pruning. It runs on one
//!   thread or on many that share the tables without locks, stores regrets
//!   as floats or as 32-bit integers, and saves and resumes a run
//!   ([`checkpoint`], [`signal`]).
//! - The every-hand traversal ([`hands`], [`Sampling::EveryHand`]): external sampling that
//!   updates every hand the traversing player could hold, for games whose betting doesn't
//!   depend on the cards ([`HandGame`]).
//! - [`BatchedMccfr`]: external-sampling Linear MCCFR in batches, the same run bit for bit
//!   on any number of threads (Phase 8b's multiway search).
//! - [`eval`]: exact expected values, best responses, NashConv and
//!   exploitability for games small enough to walk.
//!
//! Regrets and strategy sums live in flat per-action arrays found through an
//! index of information set keys, or laid out by a game that numbers its keys
//! densely ([`DenseLayout`], Pluribus's layout: no index, strategy sums only
//! where an average is kept); tree walks reuse per-depth buffers, so a
//! warmed-up iteration allocates nothing. On Linux the big arrays are marked
//! for transparent huge pages ([`huge_pages`]). Sampling uses this crate's own
//! seeded [`Rng`], so on one thread a seed always reproduces the same run.

pub mod batched;
pub mod cfr;
pub mod checkpoint;
mod copies;
pub mod dense;
pub mod eval;
pub mod game;
pub mod hands;
pub mod huge_pages;
pub mod mccfr;
pub mod policy;
pub mod rng;
mod scratch;
mod shared;
pub mod signal;
mod store;
pub mod table;

pub use crate::batched::{BatchConfig, BatchedMccfr};
pub use crate::cfr::{Cfr, Variant};
pub use crate::checkpoint::{Checkpoints, Stop, TrainReport};
pub use crate::dense::{DenseGroup, DenseLayout};
pub use crate::eval::{best_response_value, expected_values, exploitability, nash_conv};
pub use crate::game::{child, Action, Game, InfoKey, Node};
pub use crate::hands::{
    draw_hands, Added, After, HandGame, Payoff, Point, Sharing, Tremble, Visiting, Visitors,
};
pub use crate::mccfr::{
    FreeOpponents, LinearWeighting, Mccfr, MccfrConfig, MccfrStats, Memory, Pruning, Sampling,
};
pub use crate::policy::{Policy, TabularPolicy, UniformPolicy};
pub use crate::rng::Rng;
pub use crate::store::RegretStorage;
pub use crate::table::{InfoSet, InfoTable};

/// What every solver offers.
pub trait Solver {
    /// Runs one iteration: one update per player.
    fn iterate(&mut self);

    /// Iterations run so far.
    fn iterations(&self) -> u64;

    /// The normalised average strategy, the one that converges to
    /// equilibrium in two-player zero-sum games.
    fn average_policy(&self) -> TabularPolicy;

    /// Information sets indexed so far.
    fn info_sets(&self) -> usize;

    /// Game nodes visited so far, over all iterations.
    fn nodes_touched(&self) -> u64;

    /// Runs `n` more iterations.
    fn run(&mut self, n: u64) {
        for _ in 0..n {
            self.iterate();
        }
    }
}
