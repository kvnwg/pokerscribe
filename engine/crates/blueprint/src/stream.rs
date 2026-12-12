//! The streamed export (design B's E3, `docs/research/runs/s1b/blueprint2/DESIGN.md` 6; the
//! contract is part 9 of `docs/research/runs/s1b/blueprint2/INTERFACES.md`).
//!
//! [`StrategyFile::from_file_game`](crate::StrategyFile::from_file_game) holds the whole file
//! and a weight per information set in memory beside the solver: for design B about 15 GB of
//! probabilities and 28 GB of weights. [`export_streamed`] writes the same file block by block
//! from a dense solver, with neither in memory, and works out the change against an earlier
//! file (mapped) on the way.
//!
//! Contract: the bytes written are exactly `from_file_game(..).file.save(path)`'s (header,
//! probabilities and checksum), on any number of threads; `visited` and `from_regrets` are
//! the same numbers; `change` equals [`StrategyFile::change_from`](crate::StrategyFile::change_from)
//! with the in-memory export's weights to within 1e-12 relative (the sums run in another
//! order). It needs the dense layout (blocks are written in layout order); an index solver is
//! refused.

use std::io;
use std::path::Path;

use cfr::Mccfr;

use crate::buckets::TablesInfo;
use crate::file::{FileGame, Header, OpenFile};
use crate::spec::{Spec, TableSpec};

/// What [`export_streamed`] wrote.
#[derive(Clone, Debug, PartialEq)]
pub struct StreamedExport {
    /// The header written (the in-memory export's, field for field).
    pub header: Header,
    /// Bytes written, checksum included.
    pub bytes: u64,
    /// Information sets stored from their regrets (no strategy sums).
    pub from_regrets: u64,
    /// The weighted change from `before` (`change_from`'s figure), when `before` was given.
    pub change: Option<f64>,
}

/// Writes `solver`'s average strategy to `path` (through `path.tmp` and a rename, as
/// [`StrategyFile::save`](crate::StrategyFile::save)), and the change from `before` when
/// given. Part 9.
pub fn export_streamed<G: FileGame + Sync>(
    solver: &Mccfr<G>,
    spec: Option<Spec>,
    table: Option<TableSpec>,
    tables: Option<TablesInfo>,
    train_seconds: f64,
    path: &Path,
    before: Option<&OpenFile>,
) -> io::Result<StreamedExport> {
    let _ = (solver, spec, table, tables, train_seconds, path, before);
    Err(io::Error::new(
        io::ErrorKind::Unsupported,
        "the streamed export is not built yet (INTERFACES.md part 9)",
    ))
}
