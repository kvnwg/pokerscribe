//! `trainer exam` is the exam's own program: the same figures for the same words, and the same refusals.

use std::process::{Command, Output};
use std::time::Instant;

use arena::SessionConfig;
use exam::play::{open, play, report, Others};
use serde_json::Value;

fn run(seed: &str) -> Output {
    let mut c = Command::new(env!("CARGO_BIN_EXE_trainer"));
    c.args(["exam", "play", "--seed", seed, "--stream", "1", "--table", "learned", "--arms", "tag,lbr-call", "--sessions", "3", "--hands", "20"]);
    c.output().unwrap()
}

#[test]
fn a_weak_table_is_the_exams() {
    let out = run("1316606");
    let line: Value = serde_json::from_slice(&out.stdout).unwrap();
    let config = SessionConfig { hands: 20, threads: 2, ..SessionConfig::new(1_316_606, 3) };
    let rows = play(&config, 1, &Others::weak("learned").unwrap(), &open(&["tag", "lbr-call"]).unwrap()).unwrap();
    let own = report(&rows, 2, Instant::now());
    for k in ["sessions", "arms", "minus", "illegal"] {
        assert_eq!(line[k], own[k], "{k}");
    }
    assert!(out.status.success() && own["arms"][0][1].as_f64().unwrap() > 0.0);
}

#[test]
fn sealed_players_stay_sealed() {
    let out = run("1316801");
    assert!(!out.status.success() && String::from_utf8_lossy(&out.stderr).contains("sealed seeds wait"), "{out:?}");
}
