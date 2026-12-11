//! Pluribus's memory layout for table runs (ROADMAP 4.1 item 4; `runs/phase8/README.md`,
//! B10): an efficiency change, never a strength claim. `"dense": {}` in a table spec's
//! `training` ([`crate::spec::DenseSettings`]).
//!
//! - **Regrets and strategy sums** are laid out by the betting tree (`cfr::DenseLayout`: a
//!   group per decision point, a member per bucket), so there is no key index: 4 bytes of
//!   regret and 8 of strategy sum a slot with integer regrets, where the index adds 21 to 43
//!   bytes an information set. The arrays cover the whole tree; the pages of information
//!   sets play never reaches are never written and take no memory.
//! - **The average strategy is kept everywhere**, as the index keeps it (Kevin, 2 Dec 2026).
//!   The algorithm is unchanged, so the run is unchanged: on one thread every regret, every
//!   strategy sum, every counter and every draw is the index's, bit for bit, and so is the
//!   strategy file's every probability and weight (its header records the layout in the
//!   spec). Checkpoints hold the whole arrays and resume bit for bit.
//!
//! The layout's first version kept the average preflop only, as Pluribus did, and after the
//! flop averaged snapshots of the current strategy. That average was far more exploitable
//! than the full one at lab scale (BR6, `docs/research/runs/phase8b/s1a/NO_WORSE.md`) and was
//! dropped; its specs are refused for training and its files still load (their header's
//! `snapshots` lists the snapshots they averaged).
//!
//! With shared storage (design B's E4a, [`abstract_game::share`]) the layout has a group per
//! storage group, not per decision point, so that a dense key (`member x groups + group`) is
//! the game's information set key (`bucket x groups + group`). Part 3 of
//! `docs/research/runs/s1b/blueprint2/INTERFACES.md`.

use abstract_game::{Bucketer, TableGame};
use cfr::{DenseGroup, DenseLayout};

/// The dense layout of a table game: a [`DenseGroup`] per decision point of an unshared game
/// (as before groups, so unshared runs are unchanged bit for bit), per storage group of a
/// shared one (part 3).
pub fn table_dense_layout<B: Bucketer>(game: &TableGame<B>) -> DenseLayout {
    if game.group_map().is_some() {
        todo!("INTERFACES.md part 3: the dense layout of a shared game, a group per storage group")
    }
    let tree = game.tree();
    let buckets = game.buckets();
    DenseLayout::new((0..tree.len() as u32).map(|id| {
        let node = tree.node(id);
        DenseGroup {
            sets: buckets[node.street.index()],
            actions: node.num_actions(),
            player: node.player as usize,
            average: true,
        }
    }))
}
