//! The council with memory at the exam's tables. Its notes live for one session at one table, so a
//! figure may not depend on the number of threads, on which sessions are played together or in what
//! order, on who else is measured, or on how the five councils of the other seating are made.

use std::sync::Arc;

use arena::{Agent, SessionConfig, SessionRow};
use council::agent::{agent, Council, Fixed, Options};
use council::File;
use exam::play::{lone, play, Others};
use exam::tables::Kind;

#[path = "../../council/tests/common/toy.rs"]
mod toy;

impl File for toy::Toy {}

const SEED: u64 = 1_316_605;
const SESSIONS: u64 = 4;

fn council(options: Options) -> Agent {
    agent("council", Arc::new(Council::new(Arc::new(toy::Toy), options)))
}

/// As the exam's config names it: a fixed strategy, the file's own move drawn at the table.
fn frozen(memory: bool) -> Options {
    let fixed = Fixed { home: false, ..Fixed::salted(1) };
    Options { fixed: Some(fixed), notes: memory, gate: memory, ..Options::default() }
}

fn config(first: u64, sessions: u64, threads: usize) -> SessionConfig {
    SessionConfig { hands: 40, first, threads, ..SessionConfig::new(SEED, sessions) }
}

/// The sessions one by one, the last one first, each by a council that has never played.
fn apart(one: impl Fn(&SessionConfig) -> Vec<SessionRow>) -> Vec<SessionRow> {
    let mut rows: Vec<SessionRow> = (0..SESSIONS).rev().flat_map(|s| one(&config(s, 1, 1))).collect();
    rows.reverse();
    rows
}

#[test]
fn notes_begin_anew_at_every_table() {
    let plain = council(Options { kinds: vec![], ..frozen(false) });
    for others in [Others::Weak(Kind::Formula), Others::Strong(plain.clone())] {
        let arms = [council(frozen(true)), plain.clone(), council(frozen(false))];
        let together = play(&config(0, SESSIONS, 4), 3, &others, &arms).unwrap();
        assert_eq!(together, apart(|c| play(c, 3, &others, &[council(frozen(true)), plain.clone(), council(frozen(false))]).unwrap()));
        // Whoever else is measured, and in whatever order.
        let turned: Vec<Agent> = arms.iter().rev().cloned().collect();
        let other_way = play(&config(0, SESSIONS, 2), 3, &others, &turned).unwrap();
        for (a, b) in together.iter().zip(&other_way) {
            assert_eq!(a.bb_per_100, b.bb_per_100.iter().rev().copied().collect::<Vec<_>>());
            assert_eq!(a.illegal, [0, 0, 0]);
        }
        // It does play otherwise than its file somewhere, or this test would say nothing.
        assert!(matches!(others, Others::Strong(_)) || together.iter().any(|r| r.bb_per_100[0] != r.bb_per_100[1]));
    }
}

#[test]
fn five_councils_at_a_table_keep_their_own_notes_and_begin_anew_too() {
    let one = council(Options { kinds: vec![], ..frozen(false) });
    let arms = [council(frozen(true)), one.clone(), council(frozen(false))];
    let together = lone(&config(0, SESSIONS, 4), 5, &one, &arms).unwrap();
    assert_eq!(together, apart(|c| lone(c, 5, &one, &[council(frozen(true)), one.clone(), council(frozen(false))]).unwrap()));
    assert!(together.iter().any(|r| r.bb_per_100[2] != r.bb_per_100[1]), "the council without a gate plays its own way");
}

/// Without a voter the council is its file: exactly 0 between them in both seatings.
#[test]
fn a_council_that_asks_nobody_is_the_file() {
    let (file, nobody) = (council(Options { kinds: vec![], ..frozen(false) }), council(Options { kinds: vec![], ..frozen(true) }));
    let weak = play(&config(0, 2, 2), 1, &Others::Weak(Kind::Amateur), &[file.clone(), nobody.clone()]).unwrap();
    let turned = lone(&config(0, 2, 2), 2, &file, &[file.clone(), nobody]).unwrap();
    assert!(weak.iter().chain(&turned).all(|r| r.bb_per_100[0] == r.bb_per_100[1]));
}
