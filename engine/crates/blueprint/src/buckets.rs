//! The abstraction crate's bucket tables as the abstract game's card abstraction.
//!
//! This is the adapter from the abstraction crate's README ("With the abstract game"),
//! plus what a blueprint needs to know about the tables it was trained with: where they
//! came from and their checksums, so a strategy file is never played with other tables.
//!
//! Each street has its own bucket count. A mixed directory (design B, E6: part 8 of
//! `docs/research/runs/s1b/blueprint2/INTERFACES.md`) has a flop of 1,000 buckets built over
//! k200's turn, with k200's `turn.abs` and `river.abs` as they are:
//! `abstraction-build build --flop 1000 --streets flop --over K200DIR --out DIR`. Its
//! [`TablesInfo::buckets`] is `[169, 1000, 200, 200]` and its turn and river checksums are
//! k200's. Every reader takes the count of the street it reads (`Bucketer::num_buckets`), and
//! the flop's table takes two bytes a hand.

use std::io;
use std::path::{Path, PathBuf};

use abstract_game::{Bucketer, Card, Street};
use abstraction::{table::Feature, Abstraction};
use serde::{Deserialize, Serialize};

/// What identifies a set of bucket tables.
#[derive(Clone, Debug, PartialEq, Eq, Serialize, Deserialize)]
pub struct TablesInfo {
    /// Buckets on each street: 169 preflop, then the flop, turn and river tables', each its
    /// own (`[169, 1000, 200, 200]` for design B's mixed directory).
    pub buckets: [u64; 4],
    /// The checksums of `flop.abs`, `turn.abs` and `river.abs`, as their headers give them.
    /// Two directories that share a turn and river (k200 and design B's mixed one) have the
    /// same last two.
    pub checksums: [String; 3],
    /// What describes a river hand: "ochs" or "equity".
    pub river_feature: String,
}

/// The built tables as the abstract game's card abstraction.
pub struct Buckets {
    abstraction: Abstraction,
    dir: PathBuf,
    info: TablesInfo,
}

fn street_of(street: Street) -> abstraction::Street {
    match street {
        Street::Preflop => abstraction::Street::Preflop,
        Street::Flop => abstraction::Street::Flop,
        Street::Turn => abstraction::Street::Turn,
        Street::River => abstraction::Street::River,
    }
}

impl Buckets {
    /// Reads `flop.abs`, `turn.abs` and `river.abs` from `dir`, checking their checksums.
    /// The tables must be for the full 52-card deck.
    pub fn load(dir: &Path) -> io::Result<Buckets> {
        Buckets::from_abstraction(Abstraction::load(dir)?, dir)
    }

    /// As [`Buckets::load`] without checking the checksums (faster, for a second load of
    /// tables already checked).
    pub fn load_unchecked(dir: &Path) -> io::Result<Buckets> {
        Buckets::from_abstraction(Abstraction::load_unchecked(dir)?, dir)
    }

    /// Wraps tables already loaded. Refuses tables for a smaller deck: the abstract game
    /// deals all 52 cards.
    pub fn from_abstraction(abstraction: Abstraction, dir: &Path) -> io::Result<Buckets> {
        if abstraction.deck().ranks() != 13 {
            return Err(io::Error::new(
                io::ErrorKind::InvalidData,
                format!(
                    "the tables in {} are for a deck of {} ranks, not the full deck",
                    dir.display(),
                    abstraction.deck().ranks()
                ),
            ));
        }
        let info = tables_info(&abstraction);
        Ok(Buckets {
            abstraction,
            dir: dir.to_path_buf(),
            info,
        })
    }

    pub fn abstraction(&self) -> &Abstraction {
        &self.abstraction
    }

    /// Where the tables were read from.
    pub fn dir(&self) -> &Path {
        &self.dir
    }

    pub fn info(&self) -> &TablesInfo {
        &self.info
    }

    /// Whether each table was built over the next one in the directory: the flop over this
    /// turn table, the turn over this river table (`Abstraction::check_chain`). A mixed
    /// directory is one set when it passes. [`Buckets::load`] does not ask it, so every
    /// directory that loads today still loads; the leaf cells' loader does
    /// (`search::cells::Cells::load`), and `abstraction-build check` reports it.
    pub fn check_chain(&self) -> Result<(), String> {
        self.abstraction
            .check_chain()
            .map_err(|e| format!("{}: {e}", self.dir.display()))
    }
}

/// The buckets, checksums and river feature of a set of tables.
pub fn tables_info(abstraction: &Abstraction) -> TablesInfo {
    let table = |s| abstraction.table(s).expect("a postflop street has a table");
    let flop = table(abstraction::Street::Flop);
    let turn = table(abstraction::Street::Turn);
    let river = table(abstraction::Street::River);
    let river_feature = match river.header().settings.feature {
        Feature::Equity => "equity".to_string(),
        Feature::Ochs { clusters } => format!("ochs{clusters}"),
        ref other => format!("{other:?}"),
    };
    TablesInfo {
        buckets: Street::ALL.map(|s| abstraction.buckets(street_of(s)) as u64),
        checksums: [flop.checksum(), turn.checksum(), river.checksum()],
        river_feature,
    }
}

impl Bucketer for Buckets {
    fn num_buckets(&self, street: Street) -> u64 {
        self.abstraction.buckets(street_of(street)) as u64
    }

    #[inline]
    fn bucket(&self, hole: [Card; 2], board: &[Card]) -> u64 {
        self.abstraction.bucket(&hole, board) as u64
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use abstraction::builder;

    /// The abstraction crate's 20-card tables (12 buckets a street).
    fn fixtures() -> PathBuf {
        PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../abstraction/tests/fixtures/small")
    }

    /// A mixed set at small scale: a flop of 300 buckets (two bytes a hand) over the fixture's
    /// turn and river of 12. Its record has each street's count, and the fixture's turn and
    /// river checksums; it chains, and the abstract game's loader refuses it only for its
    /// deck, as it refuses the fixture's own set.
    #[test]
    fn a_mixed_set_s_record_has_each_street_s_count() {
        let fixture = Abstraction::load(&fixtures()).unwrap();
        let fixture_info = tables_info(&fixture);
        assert_eq!(fixture_info.buckets, [25, 12, 12, 12]);
        let mut settings = fixture
            .table(abstraction::Street::Flop)
            .unwrap()
            .header()
            .settings
            .clone();
        settings.buckets = 300;
        let [_, turn, river] = fixture.into_tables();
        let (flop, _) = builder::build_flop_over(&turn, &settings, 1);
        let mixed = Abstraction::from_tables(flop, turn, river).unwrap();
        mixed.check_chain().unwrap();
        let info = tables_info(&mixed);
        assert_eq!(info.buckets, [25, 300, 12, 12]);
        assert_eq!(info.checksums[1..], fixture_info.checksums[1..]);
        assert_ne!(info.checksums[0], fixture_info.checksums[0]);
        assert_eq!(info.river_feature, fixture_info.river_feature);
        let error = Buckets::from_abstraction(mixed, &fixtures())
            .err()
            .expect("a 20-card deck")
            .to_string();
        assert!(error.contains("5 ranks"), "{error}");
    }
}
