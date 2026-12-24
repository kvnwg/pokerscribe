//! `exam play` with a bot of somebody else as an arm, against the stand-in server of `crates/outside`.

#[path = "../../outside/tests/common/mod.rs"]
mod common;

use common::{stand_in, Mood};
use serde_json::{json, Value};

/// One table of 4 sessions from `first` on, 40 hands each.
fn play(arms: &str, table: &str, first: usize, sessions: usize) -> Value {
    let mut cmd = std::process::Command::new(env!("CARGO_BIN_EXE_exam"));
    let (first, n) = (first.to_string(), sessions.to_string());
    cmd.args(["play", "--seed", "1316606", "--stream", "5", "--hands", "40", "--threads", "2", "--keep", &n]);
    let out = cmd.args(["--table", table, "--arms", arms, "--first", &first, "--sessions", &n]).output().unwrap();
    assert!(out.status.success(), "{}", String::from_utf8_lossy(&out.stderr));
    serde_json::from_slice(&out.stdout).unwrap()
}

#[test]
fn an_outside_bot_sits_where_a_version_would() {
    let bot = format!("outside:{}", stand_in(Mood::ByHand));
    for table in ["amateur", "strong:tag"] {
        let both = play(&format!("tag,{bot}"), table, 0, 4);
        assert_eq!(both["illegal"], json!([0, 0]));
        // The other arm plays the cards it plays without the bot, and the bot's own are the same alone.
        assert_eq!(both["arms"][0], play("tag", table, 0, 4)["arms"][0]);
        let alone = play(&bot, table, 0, 4);
        assert_eq!(both["arms"][1], alone["arms"][0]);
        assert_eq!(both["kept"][1], alone["kept"][0]);
        // In two parts, session by session.
        let parts = [(0, 1), (1, 3)].map(|(first, n)| play(&bot, table, first, n)["kept"][0].clone());
        let joined: Vec<Value> = parts.iter().flat_map(|p| p.as_array().unwrap().clone()).collect();
        assert_eq!(both["kept"][1], json!(joined));
    }
}

#[test]
fn its_result_is_split_by_how_it_answered() {
    let line = play(&format!("tag,outside:{}", stand_in(Mood::ByHand)), "amateur", 0, 4);
    let bot = &line["outside_arms"][0];
    assert_eq!((&bot["arm"], &bot["refused"], &bot["bad_answers"]), (&json!(1), &json!(0), &json!(0)));
    assert_eq!(bot["asked"], bot["decisions"]);
    // The stand-in says that it has no stored answer with a pair, and a hand's cards don't change.
    let ways = bot["by_answer"].as_object().unwrap();
    assert!(ways.contains_key("blueprint") && ways.contains_key("rule: not stored"), "{ways:?}");
    assert!(ways.keys().all(|k| ["blueprint", "rule: not stored", "none"].contains(&k.as_str())), "{ways:?}");
    let add = |of: &dyn Fn(&Value) -> f64| ways.values().map(of).sum::<f64>();
    assert_eq!(add(&|w| w["hands"].as_f64().unwrap()), 160.0);
    let sum = line["arms"][1][0].as_f64().unwrap();
    assert!((add(&|w| w["sums"][0].as_f64().unwrap()) - sum).abs() < 1e-6);
    // A pair comes in one hand of 17.
    let pairs = ways["rule: not stored"]["hands"].as_u64().unwrap();
    assert!((3..25).contains(&pairs), "{pairs}");
}

#[test]
fn trouble_is_seen_there_too() {
    let line = play(&format!("outside:{}", stand_in(Mood::IllegalMove)), "formula", 0, 1);
    let bot = &line["outside_arms"][0];
    assert_eq!(bot["bad_answers"], bot["decisions"]);
    assert_eq!(line["illegal"][0], bot["bad_answers"]);
    let ways = bot["by_answer"].as_object().unwrap();
    assert!(ways.keys().all(|k| k == "trouble" || k == "none"), "{ways:?}");
}
