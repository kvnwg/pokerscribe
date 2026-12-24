//! The council on top of a bot that somebody else made, on the stand-in server of `crates/outside`.

use std::sync::Arc;

use arena::{play_sessions, Agent, SessionConfig, SessionRow};
use council::agent::agent;
use council::outside::open;
use serde_json::Value;

#[path = "../../outside/tests/common/mod.rs"]
mod common;
use common::{stand_in, Mood};

/// Sessions of `hands` hands against five of the simulator's tuning bots, with what the bot was asked.
fn play(options: &str, hands: u32, sessions: u64, threads: usize) -> (Vec<SessionRow>, Value) {
    let (council, bot) = open(&format!("{}?{options}", stand_in(Mood::ByHand))).unwrap();
    let arms: [Agent; 1] = [agent("council on a stand-in", Arc::new(council))];
    let config = SessionConfig { hands, threads, ..SessionConfig::new(1_316_934, sessions) };
    let bots = ["sim:station", "sim:nit", "sim:tag#2", "sim:lag", "sim:maniac"];
    let table = |_| bots.iter().map(|name| arena::simbots::agent(name).expect("a bot")).collect();
    let rows = play_sessions(&config, &arms, &table, &|_| {}).expect("a table");
    let counts = bot.counts().lock().unwrap().to_json();
    (rows, counts)
}

/// A whole session without the notes and the gate; with them every hand is weighed after it ends too, so a
/// short one has to do here (a whole one is in COUNCIL_ON_B.md).
#[test]
fn a_session_of_300_hands_without_an_illegal_move() {
    for (options, hands) in [("suits=on&notes=off&gate=off", 300), ("suits=on", 60)] {
        let (rows, asked) = play(options, hands, 1, 1);
        eprintln!("{options}: {} asked {}", rows[0].bb_per_100[0], asked["asked"]);
        assert_eq!(rows[0].illegal, [0]);
        assert_eq!((&asked["refused"], &asked["bad_answers"]), (&0.into(), &0.into()), "{asked}");
        assert!(asked["asked"].as_u64() > Some(10_000), "{asked}");
    }
}

/// Neither the threads nor the shortcut for suits change anything: the stand-in treats suits alike.
#[test]
fn the_same_on_any_number_of_threads() {
    let of = |options, threads| play(options, 10, 4, threads).0;
    let one = of("suits=on", 1);
    assert_eq!(one, of("suits=on", 4));
    assert_eq!(one, of("suits=off", 4));
    assert_ne!(one, of("suits=on&kinds=G", 4), "the kinds of model have a say");
}

#[test]
fn a_name_that_makes_no_sense_is_refused() {
    for wrong in ["1.2.3.4:8391", "127.0.0.1:1?suits=maybe", "127.0.0.1:1?suits=on&suits=off", "127.0.0.1:1?tables=x", "127.0.0.1:1?map=1"] {
        assert!(open(wrong).is_err(), "{wrong}");
    }
}
