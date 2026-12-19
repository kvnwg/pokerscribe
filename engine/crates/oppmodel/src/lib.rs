//! Opponent notes (Phase 10, F2; `docs/research/runs/phase10/README.md`, sections 1.2, 1.3
//! and 1.5).
//!
//! Each opponent is modelled as a deviation from our own solid strategy σ*: at a decision of
//! class c with hand h, π_θ(a | h, I) ∝ σ*(a | h, I) · exp(θ_c · φ(a, h, I)), six features
//! ([`tilt`]). θ_c is the sum of the numbers along the class's path in a fixed tree ([`class`],
//! L0 the player to L5 board texture and size faced), each level with a Gaussian prior around
//! its parent, so a narrow situation leans on the broader ones until it has evidence of its
//! own. After each hand the hand's classes are fitted together from the hand's likelihood
//! (the hand known when shown, summed over every hand the player could hold when not) by a
//! few Newton steps ([`update`]), and each class's evidence goes into the tree at its deepest
//! node and up the path (exact Gaussian belief propagation on the tree, [`model`]). Old
//! evidence fades; a change detector relaxes everything when a player changes ([`changes`]).
//!
//! The agent reads the model through a [`Store`]: one entry per player, read as a snapshot
//! (θ̂ and a confidence for a class in about 0.1 µs, a range adjustment in microseconds),
//! updated after each hand beside the snapshot and swapped in. People read [`notes`].
//!
//! Rule 4: the model, the notes and every test run in our simulator and arena on our own bots;
//! nothing here keeps notes on real players.

pub mod book;
pub mod changes;
pub mod class;
pub mod config;
pub mod count;
pub mod env;
pub mod linalg;
pub mod model;
pub mod notes;
pub mod obs;
pub mod observe;
pub mod observe6;
pub mod store;
pub mod tilt;
pub mod update;

pub use book::{Book, BookError, Ledger, SigmaStar};
pub use class::{ClassPath, Facing, Format, Situation, FEATURES};
pub use config::{ModelConfig, NoteConfig};
pub use count::CountModel;
pub use env::{EnvError, Environment};
pub use model::{hierarchical_n_eff, ClassRead, Evidence, Node, PlayerModel, Spot};
pub use notes::{notes, page, Confidence, Note, NoteKey};
pub use obs::{ActionKind, Combo, DecisionObs, HandObs, ImageObs, Part, Reading};
pub use observe::{situation_of, Observer};
pub use observe6::{kinds_of, Observe6Info, Observer6};
pub use store::{PlayerId, Store};
pub use update::{Scratch, UpdateInfo};
