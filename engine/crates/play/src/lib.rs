//! A table for one person and our bots, with play chips. Everything a hand needs comes from the engine: the rules
//! and the side pots from `nlhe`, the bots by the names the arena knows them by, the weak players from the `exam`.
//!
//! The arena plays a hand from start to end. A person takes their time, so [`Table`] plays it one move at a time, and
//! in between says what the person may see ([`Table::seen`]). The bots can't tell the difference: they are the same
//! players, asked in the same order, with the same private random numbers, for a whole session (`tests/as_the_exam.rs`).
//!
//! Nothing here knows a network, a screen or a mouse (rule 4, docs/research/README.md).

mod seats;
mod table;

pub use seats::{open, Adviser, Seat};
pub use table::{Order, Settings, Table};
