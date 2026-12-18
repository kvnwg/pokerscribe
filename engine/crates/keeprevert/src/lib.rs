//! S0.4, keep-or-revert on small games: Li and Huang's post-hoc certificate for multiplayer
//! subgame resolving ("Safe Subgame Resolving in Multiplayer Games", arXiv 2611.25981),
//! implemented from the paper, run against exact NashConv on Kuhn and Leduc, for full-depth
//! re-solves and for depth-limited ones as our search makes them.
//!
//! - [`toy`]: what the study needs of a game beyond `cfr::Game` (public states, private cards,
//!   action kinds, where a round's leaves are), for Kuhn and Leduc.
//! - [`walk`]: exact walks: values, a public state's entries, a best response confined to a
//!   subgame.
//! - [`sub`]: a public subgame as a game, full depth or cut at our search's leaves with
//!   continuation picks and exact leaf values.
//! - [`cert`]: the certificate (margins, deficits, activation, solve error, leak, tax, and the
//!   bounds of Theorem 1 and Corollaries 1 to 4).
//! - [`exact`]: the truth: full-game best-response gains, NashConv and Gap.
//! - [`resolve`]: the updates (the paper's best-response resolver, our unsafe re-solve).
//! - [`blueprint`]: the eight blueprints of a game.
//! - [`roots`], [`run`]: the registered run's roots and one root's updates.
//! - [`agent`]: the exploratory search agent at lab scale (section 10 of the pre-registration).
//! - [`tree`]: explicit trees for the tests (the paper's examples, random games).
//!
//! Pre-registration: `docs/research/runs/s0/s0_4/PREREG.md`.

pub mod agent;
pub mod blueprint;
pub mod cert;
pub mod exact;
pub mod policy;
pub mod resolve;
pub mod roots;
pub mod run;
pub mod sub;
pub mod toy;
pub mod tree;
pub mod walk;

#[cfg(test)]
mod tests;
