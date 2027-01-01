//! The council seated at the arena's tables.

use std::sync::Arc;

use arena::{play_sessions, Agent, SessionConfig, SessionRow};
use council::agent::{agent, Council, Named, Options, Trial};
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

/// The trials of `docs/research/runs/council/room` can't be asked for by a name, so none of them can sit an exam. The usual
/// trial is no trial. Since 25 December 2026 a name may ask for the average and for what it leaves out (`a_name_may_ask_for_them` in `allowed.rs`), and for
/// an account that may go below 0 (`pays.rs`), and for models that fold to big bets (`shy.rs`), since 29 December for models fitted to the player (`pull=`, `copies.rs`), since 31 December for how many deals it tries a move on and how many
/// errors it takes off (`deals=`, `margin=`, `allowed.rs`), and for nothing else of a trial: the next council is made of those (`docs/research/runs/council/next_version/`).
#[test]
fn no_name_asks_for_a_trial() {
    let trials = ["pool=on", "within=0.5", "between=0.5", "keep=0.1", "fitted=4", "voice=0.5", "see=truth", "see=maker"];
    for word in trials {
        for beside in ["", "&agree=off", "&agree=off&bluffs=agree"] {
            assert!(Named::parse(&format!("file?salt=1&home=seat{beside}&{word}")).is_err(), "{word}");
        }
    }
    assert!(!Named::parse("file?salt=1&home=seat&agree=off").expect("a name").trial.agree);
    // The programs that measure take the words out first.
    let (trial, rest) = Trial::split("salt=1&agree=off&home=seat&margin=0").expect("a trial");
    assert_eq!((trial, rest.as_str()), (Trial { agree: false, margin: 0.0, ..Trial::default() }, "salt=1&home=seat"));
    assert_eq!(Trial::split("salt=1&home=seat"), Ok((Trial::default(), "salt=1&home=seat".into())));
    assert_eq!(Trial::split("deals=1.5").expect("a trial").0, Trial { deals: 1.5, ..Trial::default() });
    assert!(["agree=no", "deals=0", "margin=-1", "pool=1"].iter().all(|x| Trial::split(x).is_err()));
    let frozen = Named::parse("file?salt=1&home=seat").expect("a name").options;
    let council = || Council::new(Arc::new(toy::Toy), frozen.clone());
    let other = Trial { agree: false, margin: 0.0, ..Trial::default() };
    let arms = [council(), council().on_trial(Trial::default()), council().on_trial(other)].map(|x| agent("council", Arc::new(x)));
    let rows = play(&arms, 0, 6, 4);
    assert!(rows.iter().all(|r| r.bb_per_100[0] == r.bb_per_100[1] && r.illegal == [0; 3]), "{rows:?}");
    assert!(rows.iter().any(|r| r.bb_per_100[0] != r.bb_per_100[2]), "another weighing makes other moves: {rows:?}");
}
