//! Phase 10 added the rake and per-seat stacks to the arena. Without them (the default: no
//! rake, equal stacks) every match gives the same figures as before, to the bit: the hashes
//! below were printed by this test on the commit before that work (7999d95), and AIVAT,
//! all-in equity, antes and six-max are all in play.

use arena::{bots, run_match, Agent, MatchConfig, MatchReport};

/// FNV-1a over the bits of every figure of the report but its timing.
fn hash(r: &MatchReport) -> u64 {
    let mut h: u64 = 0xcbf2_9ce4_8422_2325;
    let mut add = |x: u64| {
        for b in x.to_le_bytes() {
            h ^= b as u64;
            h = h.wrapping_mul(0x0100_0000_01b3);
        }
    };
    add(r.hands);
    add(r.adjusted_hands);
    for a in &r.results {
        add(a.bb_per_100.to_bits());
        add(a.se.unwrap().to_bits());
        add(a.actual_bb_per_100.to_bits());
        add(a.actual_se.unwrap().to_bits());
        add(a.plain_se.unwrap().to_bits());
        add(a.illegal_actions);
        if let Some(x) = &a.aivat {
            add(x.bb_per_100.to_bits());
            add(x.se.unwrap().to_bits());
            add(x.minus_main.to_bits());
            add(x.corrected_decisions);
            add(x.unknown_decisions);
        }
        for s in &a.by_seat {
            add(s.bb_per_100.to_bits());
            add(s.hands);
        }
    }
    h
}

fn agents(names: &[&str]) -> Vec<Agent> {
    names.iter().map(|n| bots::builtin(n).unwrap()).collect()
}

#[test]
fn default_matches_are_unchanged_to_the_bit() {
    let runs = [
        (
            MatchConfig {
                threads: 3,
                ..MatchConfig::heads_up(3_000, 11).with_aivat()
            },
            agents(&["tag", "mixed"]),
        ),
        (
            MatchConfig {
                threads: 2,
                ..MatchConfig::one_against_the_rest(6, 300, 12).with_aivat()
            },
            agents(&["mixed", "mixed-loose"]),
        ),
        (
            MatchConfig {
                stack: 2_000,
                ante: 25,
                threads: 4,
                ..MatchConfig::heads_up(3_000, 13).with_aivat()
            },
            agents(&["tag-loose", "jam"]),
        ),
        (
            MatchConfig {
                threads: 1,
                ..MatchConfig::new(&[0, 1, 2], 1_000, 14).plain()
            },
            agents(&["tag", "random", "call"]),
        ),
    ];
    let hashes: Vec<u64> = runs.iter().map(|(c, a)| hash(&run_match(c, a).unwrap())).collect();
    println!("hashes: {hashes:#x?}");
    assert_eq!(hashes, PINNED);
}

const PINNED: [u64; 4] = [
    0x8742_be55_7128_23cf,
    0x2967_b7c5_0ed8_bf37,
    0x3bfe_9d7a_41ce_d7d8,
    0x8322_51c2_de00_9933,
];
