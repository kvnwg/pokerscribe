//! Faster matches (docs/research/runs/speed/): with AIVAT on, every figure of a match (its
//! report's JSON but the timing, and its rows) is the same to the bit as before the work; the
//! hashes below were printed by this test on the commit before it (a2d6f5e, 18 Dec 2026),
//! with the arena's bots (`mixed` answers AIVAT's questions), all-in equity, six-max, an
//! ante, a rake and drawn stacks. With AIVAT off the same matches give the same figures but
//! AIVAT's own (`aivat` of each result, `aivat_scoring`, `config.aivat`), and the same rows
//! but AIVAT's (0 without it). `tests/unchanged.rs` pins an older subset of these figures.

use arena::{bots, Agent, HandRow, MatchConfig, Stacks};
use serde_json::Value;

fn agents(names: &[&str]) -> Vec<Agent> {
    names.iter().map(|n| bots::builtin(n).unwrap()).collect()
}

fn figures(report: &arena::MatchReport) -> Value {
    let mut v = serde_json::to_value(report).unwrap();
    v.as_object_mut().unwrap().remove("timing");
    v
}

fn plain(mut v: Value) -> Value {
    let o = v.as_object_mut().unwrap();
    o.remove("aivat_scoring");
    o["config"].as_object_mut().unwrap().remove("aivat");
    for r in o["results"].as_array_mut().unwrap() {
        r.as_object_mut().unwrap().remove("aivat");
    }
    v
}

fn hash(report: &Value, rows: &[HandRow]) -> u64 {
    let mut h: u64 = 0xcbf2_9ce4_8422_2325;
    let mut add = |bytes: &[u8]| {
        for &b in bytes {
            h ^= b as u64;
            h = h.wrapping_mul(0x0100_0000_01b3);
        }
    };
    add(report.to_string().as_bytes());
    for row in rows {
        for x in row.values() {
            add(&x.to_bits().to_le_bytes());
        }
    }
    h
}

fn cases() -> Vec<(&'static str, MatchConfig, Vec<Agent>, usize)> {
    vec![
        (
            "heads-up",
            MatchConfig {
                threads: 3,
                ..MatchConfig::heads_up(3_000, 81)
            },
            agents(&["tag", "mixed"]),
            1,
        ),
        (
            "six-max, shared randomness",
            MatchConfig {
                threads: 2,
                shared_randomness: true,
                ..MatchConfig::one_against_the_rest(6, 400, 82)
            },
            agents(&["mixed", "mixed-loose"]),
            1,
        ),
        (
            "six-max, an ante, a rake, drawn stacks",
            MatchConfig {
                ante: 25,
                threads: 4,
                ..MatchConfig::new(&[0, 1, 0, 2, 0, 1], 300, 83)
                    .with_rake(format::Rake::parse("5,3,nfnd").unwrap())
                    .with_stacks(Stacks::parse("uneven", 100).unwrap())
            },
            agents(&["mixed", "mixed-loose", "tag"]),
            0,
        ),
        (
            "heads-up all in, plain play",
            MatchConfig {
                stack: 2_000,
                threads: 1,
                ..MatchConfig::heads_up(2_000, 84).plain()
            },
            agents(&["jam", "mixed"]),
            1,
        ),
    ]
}

/// The hashes of [`cases`] with AIVAT on, printed by this test on a2d6f5e (before the work).
const BEFORE: [u64; 4] = [
    0x1534_e80c_04aa_652f,
    0xabca_4d13_8301_b993,
    0x85dd_36d9_b196_2d9a,
    0xe082_3455_503e_3c55,
];

#[test]
fn aivat_on_is_unchanged_to_the_bit_and_off_changes_no_plain_figure() {
    let mut hashes = Vec::new();
    for (label, config, agents, agent) in cases() {
        let on = config.clone().with_aivat();
        let (report, rows) = arena::run_match_rows(&on, &agents, agent).unwrap();
        let on_figures = figures(&report);
        hashes.push(hash(&on_figures, &rows));
        let (off, off_rows) = arena::run_match_rows(&config, &agents, agent).unwrap();
        let off_figures = figures(&off);
        assert_eq!(plain(on_figures), plain(off_figures.clone()), "{label}");
        assert!(off_figures["aivat_scoring"].is_null(), "{label}");
        assert_eq!(rows.len(), off_rows.len(), "{label}");
        for (a, b) in rows.iter().zip(&off_rows) {
            assert_eq!(
                (a.deal, a.rotation, a.actual.to_bits(), a.main.to_bits()),
                (b.deal, b.rotation, b.actual.to_bits(), b.main.to_bits()),
                "{label}"
            );
            assert_eq!(b.aivat, 0.0, "{label}");
            assert!(b.parts.iter().all(|&x| x == 0.0), "{label}");
        }
        // The report without rows is the rows' report.
        let alone = arena::run_match(&on, &agents).unwrap();
        assert_eq!(figures(&alone), figures(&report), "{label}");
    }
    println!("hashes: {hashes:#x?}");
    assert_eq!(hashes, BEFORE);
}
