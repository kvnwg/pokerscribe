//! The spot bank (ROADMAP S0.3, S0-min item 4): decisions where our agents are known to go
//! wrong, each with a reference solve, run as regression tests on any agent.
//!
//! - [`spot`]: a spot (the hand up to the decision, every seat's range there), its
//!   reference and the play it was found with; JSON, one file a spot.
//! - [`harvest`]: finding spots: a table blueprint plays the training set's bots, and its
//!   turn and river decisions of G4's mistake kinds become candidates.
//! - [`reference`]: the reference solve of a spot: each action's value for every hand of the
//!   seat to act; the teacher error and the tolerance.
//! - [`evloss`]: the EV loss of any agent's play at a spot.
//! - [`bank`]: building the bank from candidates, and reading it back.
//! - [`menu`]: the menu error (S0-min item 5): what the blueprint's bet menu costs at its
//!   decisions against a reference with a rich menu.
//!
//! The design, the tests and the bank's contents: `README.md`, and
//! `docs/research/runs/s0/spot_bank.md`.

pub mod bank;
pub mod bucket;
pub mod errors;
pub mod evloss;
pub mod harvest;
pub mod menu;
pub mod reference;
pub mod sample;
pub mod spot;

pub use evloss::{agent_loss, recorded_loss, reference_loss, Loss};
pub use reference::{solve, tolerance, Settings};
pub use spot::{Class, HandValues, Recorded, Reference, Spot};
