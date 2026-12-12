//! Part 8 (E6, mixed bucket counts: a flop of 1,000) of
//! `docs/research/runs/s1b/blueprint2/INTERFACES.md`: the contract on built tables. Gated until
//! part 8 lands; part 8 removes the gate. Part 8 also adds a test that runs everywhere, on the
//! abstraction crate's 20-card fixture tables: a flop table of more than 256 buckets built over
//! a smaller turn table loads with its own count (two bytes a hand) and chains to it.
//!
//! The ignored tests need built tables: `BP2_MIXED_TABLES` (design B's directory: `flop.abs`
//! of 1,000 buckets built over k200's `turn.abs`, k200's `turn.abs` and `river.abs`) and
//! `BP2_CELL_TABLES` (k200's directory, the cells). Without them they do nothing and pass, as
//! `blueprint/tests/tables.rs` does.

#![cfg(feature = "bp2-contracts")]

use std::path::PathBuf;

use blueprint::Buckets;
use search::cells::Cells;

fn dir(var: &str) -> Option<PathBuf> {
    let d = std::env::var_os(var).map(PathBuf::from);
    if d.is_none() {
        eprintln!("{var} is not set: nothing to check");
    }
    d
}

#[test]
#[ignore = "needs built tables: set BP2_MIXED_TABLES and BP2_CELL_TABLES"]
fn mixed_tables_load_with_their_counts_and_chain_to_their_cells() {
    let (Some(mixed), Some(cells)) = (dir("BP2_MIXED_TABLES"), dir("BP2_CELL_TABLES")) else {
        return;
    };
    let tables = Buckets::load(&mixed).unwrap();
    assert_eq!(tables.info().buckets, [169, 1_000, 200, 200]);
    let k200 = Buckets::load(&cells).unwrap();
    assert_eq!(k200.info().buckets, [169, 200, 200, 200]);
    assert_eq!(
        tables.info().checksums[1..],
        k200.info().checksums[1..],
        "one turn and river"
    );
    let cells = Cells::load(&cells).unwrap();
    assert_eq!(cells.count(), 200);
    cells.check_chain(tables.info()).unwrap();
    // Cells are not the blueprint's own flop buckets.
    assert_ne!(cells.info().flop_checksum, tables.info().checksums[0]);
}
