//! Faster matches (docs/research/runs/speed/): AIVAT is opt-in where nothing reads it, and the
//! match path got faster, without changing any figure a match reports.
//!
//! 1. AIVAT on: every figure of the report (all of its JSON but the timing), every row of
//!    `run_match_rows` and the files' decision counts (AIVAT's questions included) are the
//!    same to the bit as before the work. The hashes below were printed by this test on the
//!    commit before it (a2d6f5e, origin/main of 18 Dec 2026), with table blueprints seated as
//!    `blueprint table-match` seats them: three-handed and six-max, shared randomness off and
//!    on, a rake, heads-up, and one to four threads.
//! 2. AIVAT off: the same matches give the same report to the bit once AIVAT's own fields
//!    are left out of both (`aivat` of each result, `aivat_scoring`, `config.aivat`), and the
//!    same rows but AIVAT's (0 without it). The files then count only the decisions played,
//!    so their decision counts are lower.

mod common;

use std::sync::Arc;

use arena::{Agent, HandRow, MatchConfig};
use blueprint::seat::answering_agent;
use blueprint::TableBlueprint;
use common::{table_play, table_trained, Category};
use serde_json::Value;

/// FNV-1a.
struct Fnv(u64);

impl Fnv {
    fn new() -> Fnv {
        Fnv(0xcbf2_9ce4_8422_2325)
    }
    fn bytes(&mut self, bytes: &[u8]) {
        for &b in bytes {
            self.0 ^= b as u64;
            self.0 = self.0.wrapping_mul(0x0100_0000_01b3);
        }
    }
    fn u64(&mut self, x: u64) {
        self.bytes(&x.to_le_bytes());
    }
}

/// The report as JSON, without its timing (the only part that changes from run to run).
fn figures(report: &arena::MatchReport) -> Value {
    let mut v = serde_json::to_value(report).unwrap();
    v.as_object_mut().unwrap().remove("timing");
    v
}

/// The same without AIVAT's own fields: what a match reports with AIVAT off.
fn plain(mut v: Value) -> Value {
    let o = v.as_object_mut().unwrap();
    o.remove("aivat_scoring");
    o["config"].as_object_mut().unwrap().remove("aivat");
    for r in o["results"].as_array_mut().unwrap() {
        r.as_object_mut().unwrap().remove("aivat");
    }
    v
}

struct Case {
    label: &'static str,
    config: MatchConfig,
    /// Rows for this agent, or none.
    rows: Option<usize>,
    files: Vec<Arc<TableBlueprint<Category>>>,
}

struct Played {
    report: Value,
    rows: Vec<HandRow>,
    /// Each file's decisions and off-tree share.
    counts: Vec<(u64, f64)>,
}

fn play(case: &Case, aivat: bool) -> Played {
    let mut config = case.config.clone();
    config.aivat = aivat.then(arena::Aivat::default);
    for f in &case.files {
        f.reset_counters();
    }
    let agents: Vec<Agent> = case
        .files
        .iter()
        .enumerate()
        .map(|(i, f)| answering_agent(&format!("{i}:file"), Arc::clone(f)))
        .collect();
    let (report, rows) = match case.rows {
        Some(a) => arena::run_match_rows(&config, &agents, a).unwrap(),
        None => (arena::run_match(&config, &agents).unwrap(), Vec::new()),
    };
    Played {
        report: figures(&report),
        rows,
        counts: case
            .files
            .iter()
            .map(|f| (f.decisions(), f.off_tree_share()))
            .collect(),
    }
}

fn hash(p: &Played) -> u64 {
    let mut h = Fnv::new();
    h.bytes(p.report.to_string().as_bytes());
    for row in &p.rows {
        for x in row.values() {
            h.u64(x.to_bits());
        }
    }
    for &(d, share) in &p.counts {
        h.u64(d);
        h.u64(share.to_bits());
    }
    h.0
}

fn cases() -> Vec<Case> {
    let early3 = Arc::new(table_play(&table_trained(3, 10, 300)));
    let late3 = Arc::new(table_play(&table_trained(3, 10, 3_000)));
    let early6 = Arc::new(table_play(&table_trained(6, 20, 500)));
    let late6 = Arc::new(table_play(&table_trained(6, 20, 2_000)));
    let early2 = Arc::new(table_play(&table_trained(2, 20, 300)));
    let late2 = Arc::new(table_play(&table_trained(2, 20, 3_000)));
    let three = |shared: bool, threads: usize, seed: u64| MatchConfig {
        stack: 1_000,
        shared_randomness: shared,
        threads,
        ..MatchConfig::one_against_the_rest(3, 300, seed)
    };
    vec![
        Case {
            label: "three-handed, rows",
            config: three(false, 2, 71),
            rows: Some(1),
            files: vec![Arc::clone(&early3), Arc::clone(&late3)],
        },
        Case {
            label: "three-handed, shared randomness",
            config: three(true, 3, 72),
            rows: Some(0),
            files: vec![Arc::clone(&early3), Arc::clone(&late3)],
        },
        Case {
            label: "three-handed, one thread, a lineup of three",
            config: MatchConfig {
                stack: 1_000,
                threads: 1,
                ..MatchConfig::new(&[0, 1, 0], 200, 73)
            },
            rows: None,
            files: vec![Arc::clone(&late3), Arc::clone(&early3)],
        },
        Case {
            label: "six-max",
            config: MatchConfig {
                stack: 2_000,
                threads: 4,
                ..MatchConfig::one_against_the_rest(6, 60, 74)
            },
            rows: Some(1),
            files: vec![Arc::clone(&early6), Arc::clone(&late6)],
        },
        Case {
            label: "heads-up, raked",
            config: MatchConfig {
                stack: 2_000,
                threads: 2,
                ..MatchConfig::heads_up(400, 75).with_rake(format::Rake::parse("5,3,nfnd").unwrap())
            },
            rows: Some(1),
            files: vec![Arc::clone(&early2), Arc::clone(&late2)],
        },
    ]
}

/// The hashes of [`cases`] with AIVAT on, printed by this test on a2d6f5e (before the work).
const BEFORE: [u64; 5] = [
    0x6654_8000_cbbb_b10d,
    0x6ea2_2d11_1073_b4e6,
    0x602f_6594_9e58_7cc1,
    0x7c14_90fc_8908_bae9,
    0x8b0f_0b09_be98_b248,
];

#[test]
fn aivat_on_is_unchanged_to_the_bit_and_off_changes_no_plain_figure() {
    let cases = cases();
    let mut hashes = Vec::new();
    for case in &cases {
        let on = play(case, true);
        hashes.push(hash(&on));
        let off = play(case, false);
        let label = case.label;
        // Every figure but AIVAT's.
        assert_eq!(
            plain(on.report.clone()),
            plain(off.report.clone()),
            "{label}"
        );
        assert!(off.report["results"]
            .as_array()
            .unwrap()
            .iter()
            .all(|r| r["aivat"].is_null()));
        assert!(off.report["aivat_scoring"].is_null(), "{label}");
        // The rows: the same hands, scores and chips; AIVAT's parts 0.
        assert_eq!(on.rows.len(), off.rows.len(), "{label}");
        for (a, b) in on.rows.iter().zip(&off.rows) {
            assert_eq!(
                (a.deal, a.rotation, a.actual.to_bits(), a.main.to_bits()),
                (b.deal, b.rotation, b.actual.to_bits(), b.main.to_bits()),
                "{label}"
            );
            assert_eq!(b.aivat, 0.0, "{label}");
            assert!(b.parts.iter().all(|&x| x == 0.0), "{label}");
        }
        // With AIVAT off the files answer only the decisions played.
        for (k, (&(on_d, _), &(off_d, _))) in on.counts.iter().zip(&off.counts).enumerate() {
            assert!(
                off_d > 0 && off_d < on_d,
                "{label}: file {k}: {off_d} of {on_d}"
            );
        }
    }
    println!("hashes: {hashes:#x?}");
    assert_eq!(hashes, BEFORE);
}
