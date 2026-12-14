//! Leaf cells: the flop buckets the turn leaf tables are indexed by, when they are not the
//! blueprint's own (design B, E5 with E6; part 8 of
//! `docs/research/runs/s1b/blueprint2/INTERFACES.md`).
//!
//! A turn leaf table holds, for each turn start, a value per pair of cells (one per seat) and
//! lane. Today the cells are the blueprint's flop buckets ([`crate::leaf::Start::cells`]). With
//! design B's flop of 1,000 buckets that is 1,000^2 cells a start: 19,694 starts x 1,000^2 x 16
//! lanes x 4 bytes = 1.26 TB, not the 50 GB DESIGN.md 6 counted (it took the cells to be
//! turn buckets). So the cells come from a separate flop table of 200 buckets built over the
//! blueprint's own turn table (the k200 directory's `flop.abs`, whose `built_from` is the same
//! `turn.abs`): 19,694 x 200^2 x 16 x 4 bytes = 50.4 GB, as counted, and the search's own flop
//! abstraction stays today's. A table built with cells records them ([`CellsInfo`] in its
//! header); one built without has the blueprint's flop buckets, as before.

use std::io;
use std::path::Path;
use std::sync::Arc;

use abstract_game::Bucketer;
use blueprint::{Buckets, TablesInfo};
use lbr::PublicState;
use nlhe::{Card, Street};
use serde::{Deserialize, Serialize};

use crate::leaf::Header;
use crate::solve::LeafBlueprint;

/// A leaf table's cells as its header records them.
#[derive(Clone, Debug, PartialEq, Eq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct CellsInfo {
    /// Cells on each side: the cell table's flop buckets.
    pub buckets: usize,
    /// The cell table's `flop.abs` checksum, as its header gives it.
    pub flop_checksum: String,
    /// The `turn.abs` checksum it was built from (its header's `built_from`): the
    /// blueprint's own.
    pub turn_checksum: String,
}

/// A cell table: a bucketer whose flop buckets are the cells (in play, the k200 directory's
/// tables).
#[derive(Clone)]
pub struct Cells {
    bucketer: Arc<dyn Bucketer + Send + Sync>,
    info: CellsInfo,
}

impl Cells {
    /// The cell tables in `dir` (`flop.abs`, `turn.abs`, `river.abs`), checked as
    /// [`Buckets::load`] checks them.
    pub fn load(dir: &Path) -> io::Result<Cells> {
        let tables = Buckets::load(dir)?;
        let info = tables.info();
        let info = CellsInfo {
            buckets: info.buckets[1] as usize,
            flop_checksum: info.checksums[0].clone(),
            turn_checksum: info.checksums[1].clone(),
        };
        Ok(Cells::new(Arc::new(tables), info))
    }

    /// Cells from any bucketer's flop buckets (the tests use the blueprint's own bucketer, or
    /// another), recorded as `info`.
    pub fn new(bucketer: Arc<dyn Bucketer + Send + Sync>, info: CellsInfo) -> Cells {
        assert_eq!(
            bucketer.num_buckets(Street::Flop) as usize,
            info.buckets,
            "the record's cells are the bucketer's flop buckets"
        );
        Cells { bucketer, info }
    }

    /// Cells on each side.
    pub fn count(&self) -> usize {
        self.info.buckets
    }

    /// The cell of `hole` on a board whose first three cards are the flop.
    #[inline]
    pub fn cell(&self, hole: [Card; 2], board: &[Card]) -> u64 {
        self.bucketer.bucket(hole, &board[..3])
    }

    /// The header's record of these cells.
    pub fn info(&self) -> &CellsInfo {
        &self.info
    }

    /// Whether these cells go with a blueprint trained on `blueprint` tables: the cell table's
    /// flop was built over the blueprint's own turn table (part 8 also checks the cell
    /// table's `built_from` when it loads it).
    pub fn check_chain(&self, blueprint: &TablesInfo) -> Result<(), String> {
        if self.info.turn_checksum != blueprint.checksums[1] {
            return Err(format!(
                "the cells' flop table was built over turn table {}, the blueprint's is {}",
                self.info.turn_checksum, blueprint.checksums[1]
            ));
        }
        Ok(())
    }
}

/// A blueprint whose leaf tables have cells ([`CellsInfo`]): the search reads a hand's flop
/// bucket for a table lookup from the cells, everything else from the blueprint. Part 7
/// wraps the blueprint in it wherever a table with `cells` in its header is read, and refuses
/// a table whose cells are not these ([`Cells::info`]).
pub struct WithCells<'a, L: ?Sized> {
    pub blueprint: &'a L,
    pub cells: &'a Cells,
}

impl<L: LeafBlueprint + ?Sized> LeafBlueprint for WithCells<'_, L> {
    fn leaf_bucket(&self, hole: [Card; 2], board: &[Card]) -> u64 {
        if board.len() >= 3 {
            self.cells.cell(hole, board)
        } else {
            self.blueprint.leaf_bucket(hole, board)
        }
    }
    fn leaf_node(&self, public: &PublicState<'_>) -> Option<u32> {
        self.blueprint.leaf_node(public)
    }
    fn leaf_nodes_mapped(&self, public: &PublicState<'_>) -> Vec<(u32, f64)> {
        self.blueprint.leaf_nodes_mapped(public)
    }
    fn leaf_key(&self, node: u32) -> u32 {
        self.blueprint.leaf_key(node)
    }
}

/// Whether leaf tables with `header` may be read with `cells` (the agent's `--leaf-cells`):
/// tables built with cells need exactly those cells, tables built without need none. Part 7
/// calls it wherever tables are loaded for search.
pub fn check_cells(header: &Header, cells: Option<&Cells>) -> Result<(), String> {
    match (&header.cells, cells) {
        (None, None) => Ok(()),
        (Some(want), Some(have)) if want == have.info() => Ok(()),
        (Some(want), Some(have)) => Err(format!(
            "the leaf tables were built with cells {want:?}, these are {:?}",
            have.info()
        )),
        (Some(want), None) => Err(format!(
            "the leaf tables were built with cells {want:?}: give them (--leaf-cells)"
        )),
        (None, Some(_)) => {
            Err("the leaf tables were built on the blueprint's flop buckets: give no cells".into())
        }
    }
}
