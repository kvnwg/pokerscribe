//! Mixed bucket counts (design B's E6, part 8 of
//! `docs/research/runs/s1b/blueprint2/INTERFACES.md`): a flop table with its own bucket count
//! built over a turn and river built before, on the 20-card fixture tables of
//! `tests/fixtures/small` (12 buckets a street), so it runs everywhere in a second.
//!
//! The real one is design B's flop of 1,000 buckets over k200's turn and river:
//! `abstraction-build build --flop 1000 --streets flop --over K200DIR --out DIR`. Here the flop
//! has 300 buckets, more than 256, so it takes two bytes a hand, over a turn of 12.

use abstraction::builder::{self, Settings};
use abstraction::table::Table;
use abstraction::{Abstraction, Street};
use std::path::{Path, PathBuf};
use std::process::Command;

const FLOP: u32 = 300;

fn fixtures() -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("tests/fixtures/small")
}

fn scratch(name: &str) -> PathBuf {
    let dir = std::env::temp_dir().join(format!("abstraction-mixed-{name}-{}", std::process::id()));
    let _ = std::fs::remove_dir_all(&dir);
    dir
}

/// The fixture flop's settings with `FLOP` buckets: what `--flop 300` gives with the other
/// settings at their defaults (the fixture's flop was built with the defaults).
fn flop_settings(fixture: &Abstraction) -> abstraction::table::StreetSettings {
    let mut settings = fixture
        .table(Street::Flop)
        .unwrap()
        .header()
        .settings
        .clone();
    settings.buckets = FLOP;
    settings
}

fn checksum(dir: &Path, street: Street) -> String {
    Table::load(&dir.join(street.file_name()))
        .unwrap()
        .checksum()
}

#[test]
fn a_flop_of_more_than_256_buckets_over_a_smaller_turn_loads_with_its_own_count_and_chains() {
    let fixture = Abstraction::load(&fixtures()).unwrap();
    fixture
        .check_chain()
        .expect("the fixture tables are one set");
    let settings = flop_settings(&fixture);
    let seed = fixture.table(Street::Flop).unwrap().header().seed;
    let [_, turn, _] = fixture.into_tables();
    let (flop, report) = builder::build_flop_over(&turn, &settings, seed);
    assert_eq!(
        flop.buckets(),
        FLOP as usize,
        "the flop keeps its own count"
    );
    assert_eq!(report.buckets, FLOP);
    assert_eq!(
        flop.header().bytes_per_bucket,
        2,
        "two bytes a hand above 256"
    );
    assert_eq!(
        flop.header().built_over(),
        Some((Street::Turn, turn.checksum().as_str())),
        "built over this turn table"
    );

    // The mixed directory: the new flop, the fixture's turn and river as they are.
    let dir = scratch("set");
    std::fs::create_dir_all(&dir).unwrap();
    flop.save(&dir.join(Street::Flop.file_name())).unwrap();
    for street in [Street::Turn, Street::River] {
        std::fs::copy(
            fixtures().join(street.file_name()),
            dir.join(street.file_name()),
        )
        .unwrap();
    }
    let mixed = Abstraction::load(&dir).unwrap();
    mixed.check_chain().expect("the mixed set chains");
    assert_eq!(mixed.buckets(Street::Preflop), 25);
    assert_eq!(mixed.buckets(Street::Flop), FLOP as usize);
    assert_eq!(mixed.buckets(Street::Turn), 12);
    assert_eq!(mixed.buckets(Street::River), 12);
    for street in [Street::Turn, Street::River] {
        assert_eq!(
            mixed.table(street).unwrap().checksum(),
            checksum(&fixtures(), street),
            "the {} table is the fixture's",
            street.name()
        );
    }
    let back = mixed.table(Street::Flop).unwrap();
    assert_eq!(back.to_bytes(), flop.to_bytes());
    // Every bucket holds hands, and the ones past 255 are read back from two bytes.
    assert!(back.sizes.iter().all(|&n| n > 0));
    let largest = (0..back.len()).map(|i| back.bucket(i)).max().unwrap();
    assert_eq!(largest as u32, FLOP - 1);
    for i in 0..back.len() {
        assert_eq!(back.bucket(i), flop.bucket(i));
    }
    // A hand's flop bucket through the set is its table entry, past 255 too.
    let indexer = abstraction::HandIndexer::with_deck(mixed.deck(), &[2, 3]);
    let mut high = 0;
    for i in (0..indexer.size()).step_by(7) {
        let mut cards = [0u8; 5];
        indexer.unindex(i, &mut cards);
        let bucket = mixed.bucket(&cards[..2], &cards[2..]);
        assert_eq!(bucket, back.bucket(i));
        assert!((bucket as usize) < FLOP as usize);
        high += (bucket >= 256) as usize;
    }
    assert!(high > 0, "some hands are in buckets past 255");
    std::fs::remove_dir_all(&dir).unwrap();
}

#[test]
fn a_set_whose_tables_were_not_built_over_each_other_does_not_chain() {
    let fixture = Abstraction::load(&fixtures()).unwrap();
    let [flop, turn, river] = fixture.into_tables();
    let mut other = Settings::new(7);
    other.ranks = 5;
    let [_, other_turn, other_river] = builder::build_all(&other).0;

    // The flop over another turn.
    let set = Abstraction::from_tables(flop.clone(), other_turn, river.clone()).unwrap();
    let error = set.check_chain().unwrap_err();
    assert!(error.contains("flop table was built over"), "{error}");
    // The turn over another river.
    let set = Abstraction::from_tables(flop.clone(), turn.clone(), other_river).unwrap();
    let error = set.check_chain().unwrap_err();
    assert!(error.contains("turn table was built over"), "{error}");
    // As built, it chains.
    let set = Abstraction::from_tables(flop, turn, river).unwrap();
    set.check_chain().unwrap();

    // A turn over slices of river equity names no table, and passes.
    let mut equity = Settings::new(6);
    equity.ranks = 5;
    equity.turn.feature = abstraction::table::Feature::EquityBins { bins: 20 };
    let [f, t, r] = builder::build_all(&equity).0;
    assert_eq!(t.header().built_over(), None);
    assert_eq!(r.header().built_over(), None);
    Abstraction::from_tables(f, t, r)
        .unwrap()
        .check_chain()
        .unwrap();
}

fn tool(args: &[&str]) -> std::process::Output {
    Command::new(env!("CARGO_BIN_EXE_abstraction-build"))
        .args(args)
        .output()
        .expect("the tool runs")
}

#[test]
fn the_tool_builds_a_mixed_directory_over_another() {
    let out = scratch("tool");
    let out_s = out.to_str().unwrap();
    let fixtures = fixtures();
    let over = fixtures.to_str().unwrap();
    let run = tool(&[
        "build",
        "--ranks",
        "5",
        "--flop",
        "300",
        "--streets",
        "flop",
        "--over",
        over,
        "--out",
        out_s,
    ]);
    assert!(
        run.status.success(),
        "{}",
        String::from_utf8_lossy(&run.stderr)
    );
    // The turn and the river are the fixture's byte for byte, the flop the library's build.
    for street in [Street::Turn, Street::River] {
        assert!(
            std::fs::read(out.join(street.file_name())).unwrap()
                == std::fs::read(fixtures.join(street.file_name())).unwrap(),
            "{} is copied as it is",
            street.file_name()
        );
    }
    let fixture = Abstraction::load(&fixtures).unwrap();
    let settings = flop_settings(&fixture);
    let seed = fixture.table(Street::Flop).unwrap().header().seed;
    let (flop, _) = builder::build_flop_over(fixture.table(Street::Turn).unwrap(), &settings, seed);
    assert!(std::fs::read(out.join("flop.abs")).unwrap() == flop.to_bytes());
    let mixed = Abstraction::load(&out).unwrap();
    assert_eq!(mixed.buckets(Street::Flop), FLOP as usize);
    mixed.check_chain().unwrap();
    // The log has the flop's report and the two copies.
    let log = std::fs::read_to_string(out.join("build_log.jsonl")).unwrap();
    assert_eq!(log.lines().count(), 3);
    assert_eq!(log.matches("\"copied\"").count(), 2);
    // `check` passes, the chain among its checks.
    let check = tool(&["check", out_s]);
    let text = String::from_utf8_lossy(&check.stdout);
    assert!(check.status.success(), "{text}");
    assert!(text.contains("ok   tables chain"), "{text}");

    // Refused, with nothing written: the same directory, a street built anew without the ones
    // before it, another deck.
    let refused = scratch("refused");
    let refused_s = refused.to_str().unwrap();
    for args in [
        vec![
            "--ranks",
            "5",
            "--streets",
            "flop",
            "--over",
            out_s,
            "--out",
            out_s,
        ],
        vec![
            "--ranks",
            "5",
            "--streets",
            "turn",
            "--over",
            over,
            "--out",
            refused_s,
        ],
        vec![
            "--ranks",
            "5",
            "--streets",
            "flop,turn",
            "--over",
            over,
            "--out",
            refused_s,
        ],
        vec!["--streets", "flop", "--over", over, "--out", refused_s],
    ] {
        let run = tool(&[&["build"][..], &args[..]].concat());
        assert_eq!(run.status.code(), Some(2), "{args:?}");
        assert!(!refused.exists(), "{args:?}");
    }
    // The set in `out` is untouched by the refusal.
    assert!(std::fs::read(out.join("flop.abs")).unwrap() == flop.to_bytes());

    // A directory that does not chain is refused as a base, and fails `check`.
    let broken = scratch("broken");
    std::fs::create_dir_all(&broken).unwrap();
    let mut other = Settings::new(7);
    other.ranks = 5;
    let [_, other_turn, _] = builder::build_all(&other).0;
    std::fs::copy(out.join("flop.abs"), broken.join("flop.abs")).unwrap();
    std::fs::copy(fixtures.join("river.abs"), broken.join("river.abs")).unwrap();
    other_turn.save(&broken.join("turn.abs")).unwrap();
    let broken_s = broken.to_str().unwrap();
    let check = tool(&["check", broken_s]);
    assert_eq!(check.status.code(), Some(1));
    assert!(String::from_utf8_lossy(&check.stdout).contains("FAIL tables chain"));
    let run = tool(&[
        "build",
        "--ranks",
        "5",
        "--streets",
        "flop",
        "--over",
        broken_s,
        "--out",
        refused_s,
    ]);
    assert_eq!(run.status.code(), Some(2));
    assert!(String::from_utf8_lossy(&run.stderr).contains("was built over"));
    assert!(!refused.exists());

    std::fs::remove_dir_all(&out).unwrap();
    std::fs::remove_dir_all(&broken).unwrap();
}
