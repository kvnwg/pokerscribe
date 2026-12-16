//! Part 8 (E6, mixed bucket counts: a flop of 1,000) of
//! `docs/research/runs/s1b/blueprint2/INTERFACES.md`: the contract on built tables. Part 8
//! also adds a test that runs everywhere, on the abstraction crate's 20-card fixture tables: a
//! flop table of more than 256 buckets built over a smaller turn table loads with its own count
//! (two bytes a hand) and chains to it. It is `abstraction/tests/mixed.rs` (the search crate
//! does not depend on the abstraction crate, and `Buckets` refuses a 20-card deck), with the
//! record of such a set in `blueprint/src/buckets.rs`'s tests and the cells' chain against
//! mixed counts in `search/src/cells.rs`'s.
//!
//! The ignored tests need built tables: `BP2_MIXED_TABLES` (design B's directory: `flop.abs`
//! of 1,000 buckets built over k200's `turn.abs`, k200's `turn.abs` and `river.abs`) and
//! `BP2_CELL_TABLES` (k200's directory, the cells). Without them they do nothing and pass, as
//! `blueprint/tests/tables.rs` does. The mixed directory is built with
//! `abstraction-build build --flop 1000 --streets flop --over K200DIR --out DIR`.

use std::path::PathBuf;

use abstract_game::{Bucketer, Street};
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

/// The mixed directory is one set over k200's turn and river: its flop was built over k200's
/// `turn.abs`, its turn and river files are k200's byte for byte, the game reads each street's
/// own count, and real flop hands land in buckets past 255 (two bytes a hand).
#[test]
#[ignore = "needs built tables: set BP2_MIXED_TABLES and BP2_CELL_TABLES"]
fn the_mixed_directory_is_one_set_over_k200_s_turn_and_river() {
    let (Some(mixed), Some(k200)) = (dir("BP2_MIXED_TABLES"), dir("BP2_CELL_TABLES")) else {
        return;
    };
    let tables = Buckets::load(&mixed).unwrap();
    tables.check_chain().unwrap();
    Buckets::load(&k200).unwrap().check_chain().unwrap();
    for file in ["turn.abs", "river.abs"] {
        assert!(
            std::fs::read(mixed.join(file)).unwrap() == std::fs::read(k200.join(file)).unwrap(),
            "{file} is k200's byte for byte"
        );
    }
    for (street, count) in [
        (Street::Preflop, 169),
        (Street::Flop, 1_000),
        (Street::Turn, 200),
        (Street::River, 200),
    ] {
        assert_eq!(tables.num_buckets(street), count, "{street:?}");
    }
    // Random deals: every street's bucket is in range, and some flop buckets are past 255.
    let mut state = 0x9E37_79B9_7F4A_7C15u64;
    let mut next = |below: u64| {
        state = state
            .wrapping_mul(6_364_136_223_846_793_005)
            .wrapping_add(1_442_695_040_888_963_407);
        (state >> 33) % below
    };
    let mut past_255 = 0;
    for _ in 0..20_000 {
        let mut cards: Vec<u8> = (0..52).collect();
        for i in 0..7 {
            let j = i + next(52 - i as u64) as usize;
            cards.swap(i, j);
        }
        let hole = [cards[0], cards[1]];
        for (street, n) in [(Street::Flop, 3), (Street::Turn, 4), (Street::River, 5)] {
            let bucket = tables.bucket(hole, &cards[2..2 + n]);
            assert!(bucket < tables.num_buckets(street), "{street:?}");
            if street == Street::Flop && bucket > 255 {
                past_255 += 1;
            }
        }
    }
    assert!(past_255 > 0, "flop buckets past 255 are read");
}
