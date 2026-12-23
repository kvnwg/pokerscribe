//! `exam play`: the arms share the cards and the players, and the sums are what the reader needs.

use std::time::Instant;

use arena::{Agent, SessionConfig, SessionRow};
use exam::play::{play, report, Opener, Others};
use exam::tables::Kind;

const SEED: u64 = 1_316_606;

fn rows(others: &Others, arms: &[Agent], first: u64, sessions: u64, stream: u64) -> Vec<SessionRow> {
    let config = SessionConfig { hands: 30, threads: 2, first, ..SessionConfig::new(SEED, sessions) };
    play(&config, stream, others, arms).unwrap()
}

#[test]
fn an_agent_against_itself_is_exactly_zero_and_pieces_add_up() {
    let mut opener = Opener::default();
    let [a, b] = ["lbr-call", "tag"].map(|n| opener.open(n).unwrap());
    let arms = [a.clone(), b.clone(), a];
    for others in [Others::Weak(Kind::Formula), Others::Strong(b)] {
        let whole = report(&rows(&others, &arms, 0, 6, 1), 3, Instant::now());
        assert_eq!(whole["minus"][1]["a"], 0);
        assert_eq!(whole["minus"][1]["b"], 2);
        assert_eq!(whole["minus"][1]["sums"], serde_json::json!([0.0, 0.0]));
        assert_eq!(whole["illegal"], serde_json::json!([0, 0, 0]));
        let parts = [(0, 2), (2, 4)].map(|(first, n)| report(&rows(&others, &arms, first, n, 1), 3, Instant::now()));
        for pair in 0..3 {
            for k in 0..2 {
                let of = |v: &serde_json::Value| v["minus"][pair]["sums"][k].as_f64().unwrap();
                assert!((of(&whole) - of(&parts[0]) - of(&parts[1])).abs() < 1e-6);
            }
        }
        // The first arm minus the second is the difference of their own sums.
        let sum = |a: usize| whole["arms"][a][0].as_f64().unwrap();
        assert!((whole["minus"][0]["sums"][0].as_f64().unwrap() - (sum(0) - sum(1))).abs() < 1e-6);
    }
}

#[test]
fn tables_of_one_test_have_their_own_cards() {
    let mut opener = Opener::default();
    let arm = [opener.open("lbr-call").unwrap()];
    let others = Others::Strong(opener.open("tag").unwrap());
    let of = |stream| rows(&others, &arm, 0, 3, stream).iter().map(|r| r.bb_per_100[0]).collect::<Vec<_>>();
    assert_eq!(of(1), of(1));
    assert_ne!(of(1), of(2));
}

#[test]
fn sealed_seeds_stay_shut() {
    let run = |seed: &str, more: &[&str]| {
        let mut cmd = std::process::Command::new(env!("CARGO_BIN_EXE_exam"));
        cmd.args(["play", "--seed", seed, "--table", "formula", "--arms", "lbr-call,tag", "--sessions", "2", "--hands", "10"]);
        cmd.args(more).output().unwrap()
    };
    assert!(!run("1316801", &[]).status.success());
    assert!(!run("1", &[]).status.success());
    let out = run("1316606", &["--stream", "2"]);
    let line: serde_json::Value = serde_json::from_slice(&out.stdout).unwrap();
    assert_eq!((&line["sessions"], &line["hands"], line["minus"].as_array().unwrap().len()), (&2.into(), &10.into(), 1));
}
