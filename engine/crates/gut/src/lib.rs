//! Gut players: weak people who picture a few hands, feel the money and have an evening.
//!
//! - [`traits`]: what makes one player differ from another, and how a player is drawn.
//! - [`player`]: how a player thinks.
//! - [`tables`]: five of them at a table, from a seed.
//! - [`figures`]: how often players fold, call and raise, and what they show down.
//! - [`alike`]: how far two kinds of player are apart in the same spots with the same hands.
//!
//! See README.md, and DECISIONS.md for what was fixed before any figure was seen.

pub mod alike;
pub mod figures;
pub mod player;
pub mod tables;
pub mod traits;

pub use player::Gut;
pub use tables::{players, table};
pub use traits::Traits;
