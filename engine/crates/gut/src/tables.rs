//! Tables of gut players: a table is named by its seed and its number and is the same whenever it
//! is asked for.

use arena::{mix, Agent};
use nlhe::Rng;

use crate::player::Gut;
use crate::traits::Traits;

/// Players at a table besides the one being looked at.
pub const OTHERS: usize = 5;

/// The traits of the player in place `seat` at table `number` of `seed`.
pub fn traits(seed: u64, number: u64, seat: u64) -> Traits {
    Traits::drawn(&mut Rng::new(mix(mix(mix(seed, 0x677574), number), seat)))
}

/// `count` players of table `number` of `seed`; the first [`OTHERS`] are the table.
pub fn players(seed: u64, number: u64, count: usize) -> Vec<Agent> {
    let one = |seat: u64| Agent::of(format!("gut:{seed}/{number}#{seat}"), Gut::new(traits(seed, number, seat)));
    (0..count as u64).map(one).collect()
}

/// The five players of table `number` of `seed`.
pub fn table(seed: u64, number: u64) -> Vec<Agent> {
    players(seed, number, OTHERS)
}
