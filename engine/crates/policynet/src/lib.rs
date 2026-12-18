//! N1 of the neural ladder (docs/research/runs/n1/PREREG.md): heads-up short-stack No-Limit
//! Hold'em for policy networks trained by self-play in Python (`tools/n1/`).
//!
//! - [`encode`]: the observation a network reads (cards with suits renamed to a standard
//!   form, hand features, the betting, the state);
//! - [`game`]: the four games (push-or-fold and the `small` menu at 20 and 10 big blinds)
//!   and the network's five action columns;
//! - [`env`]: a batch of hands played in lockstep for training, with all-in equity returns;
//! - [`net`]: the network file and a forward pass for each form (feed-forward,
//!   transformer);
//! - [`mixture`]: the candidate agent, a weighted mixture of networks: the reach-weighted
//!   average for LBR, one network drawn per hand in the arena.

pub mod encode;
pub mod env;
pub mod game;
pub mod mixture;
pub mod net;

pub use encode::OBS_LEN;
pub use env::HuEnv;
pub use game::{HuGame, COLUMNS};
pub use mixture::Mixture;
pub use net::Net;
