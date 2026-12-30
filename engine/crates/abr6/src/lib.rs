//! ABR6: a learned best response at a No-Limit Hold'em table of 2 to 6 players (Timbers et
//! al., IJCAI 2022, "Approximate exploitability: learning a best response";
//! docs/research/ROADMAP.md, S0.2; docs/research/runs/s0/abr6/).
//!
//! A policy is trained by reinforcement learning (`tools/abr6/train.py`, PPO) against a frozen
//! target in the real game. This crate is the engine side:
//!
//! - [`env`]: the batch of tables the learner trains at, the target played inside it;
//! - [`features`]: what the learner's network reads at a decision (own cards and public state
//!   only);
//! - [`grid`]: the actions it chooses among (LBR6-wide-T's sizes, fcpa, or the target's own
//!   menu; LBR6-wide-H's sizes only for a registered gate, ROADMAP 2.6);
//! - [`mlp`]: the trained network's forward pass, read from the trainer's file;
//! - [`agent`] and [`eval`]: the trained policy as an arena agent, and its evaluation match
//!   against the target, scored as LBR6's are (all-in equity and A6);
//! - [`target`]: the target, as the `lbr6` program names opponents.

pub mod agent;
pub mod cli;
pub mod env;
pub mod eval;
pub mod features;
pub mod grid;
pub mod mlp;
pub mod target;

pub use agent::{agent, Pick};
pub use env::{Ended, TableEnv};
pub use eval::{evaluate, EvalReport, Evaluation};
pub use features::{encode, FEATURES, TENSOR_LEN};
pub use grid::Grid;
pub use mlp::Mlp;
pub use target::{agent_target, target, SharedTarget, Target};
