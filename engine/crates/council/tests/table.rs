//! The council seated at the arena's tables.

use std::sync::Arc;

use arena::{play_sessions, Agent, SessionConfig, SessionRow};
use council::agent::{agent, Council, Options};
use council::File;

#[path = "common/toy.rs"]
mod toy;

impl File for toy::Toy {}

fn seated(options: Options) -> Agent {
    agent("council", Arc::new(Council::new(Arc::new(toy::Toy), options)))
}

/// Sessions of 12 hands against five of the simulator's tuning bots.
fn play(arms: &[Agent], first: u64, sessions: u64, threads: usize) -> Vec<SessionRow> {
    let config = SessionConfig { hands: 12, threads, first, ..SessionConfig::new(1_317_111, sessions) };
    let bots = ["sim:station", "sim:nit", "sim:tag#2", "sim:lag", "sim:maniac"];
    let table = |_| bots.iter().map(|name| arena::simbots::agent(name).expect("a bot")).collect();
    play_sessions(&config, arms, &table, &|_| {}).expect("a table")
}

/// Every move is legal, and a session is the same whoever else is played: nothing is carried from
/// one session to the next, on any number of threads.
#[test]
fn it_plays_sessions_that_repeat() {
    let core = Options { notes: false, gate: false, ..Options::default() };
    let arms = [seated(Options::default()), seated(core)];
    let together = play(&arms, 0, 4, 4);
    assert!(together.iter().all(|row| row.illegal == [0, 0]), "{together:?}");
    let alone: Vec<SessionRow> = (0..4).rev().flat_map(|s| play(&arms, s, 1, 1)).collect();
    assert_eq!(together, alone.into_iter().rev().collect::<Vec<_>>());
}
