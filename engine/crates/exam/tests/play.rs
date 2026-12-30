//! `exam play`: the arms share the cards and the players, and the sums are what the reader needs.

use std::time::Instant;

use arena::{Agent, SessionConfig, SessionRow};
use exam::play::{cut, kept, lone, open, play, report, Others};
use exam::tables::{old_table, Kind};

const SEED: u64 = 1_316_606;

fn rows(others: &Others, arms: &[Agent], first: u64, sessions: u64, stream: u64) -> Vec<SessionRow> {
    let config = SessionConfig { hands: 30, threads: 2, first, ..SessionConfig::new(SEED, sessions) };
    play(&config, stream, others, arms).unwrap()
}

#[test]
fn an_agent_against_itself_is_exactly_zero_and_pieces_add_up() {
    let arms = open(&["lbr-call", "tag", "lbr-call"]).unwrap();
    assert!(open(&["lbr-call", "nobody"]).is_err());
    let b = arms[1].clone();
    for others in [Others::Weak(Kind::Formula), Others::Strong(b), Others::Five(old_table("mixed").unwrap())] {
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
    let mut arm = open(&["lbr-call", "tag"]).unwrap();
    let others = Others::Strong(arm.pop().unwrap());
    let of = |stream| rows(&others, &arm, 0, 3, stream).iter().map(|r| r.bb_per_100[0]).collect::<Vec<_>>();
    assert_eq!(of(1), of(1));
    assert_ne!(of(1), of(2));
}

#[test]
fn the_other_seating_seats_one_among_five_of_each_arm_on_the_same_cards() {
    let arms = open(&["lbr-call", "tag", "lbr-call"]).unwrap();
    let one = arms[1].clone();
    let config = SessionConfig { hands: 30, threads: 2, ..SessionConfig::new(SEED, 5) };
    let rows = lone(&config, 4, &one, &arms).unwrap();
    // Each arm's figure is `one`'s own in a table of five of that arm.
    for (a, five) in arms.iter().enumerate() {
        let alone = play(&config, 4, &Others::Strong(five.clone()), std::slice::from_ref(&one)).unwrap();
        for (row, by_itself) in rows.iter().zip(&alone) {
            assert_eq!((row.session, row.bb_per_100.len(), row.illegal[a]), (by_itself.session, 3, 0));
            assert_eq!(row.bb_per_100[a], by_itself.bb_per_100[0]);
        }
    }
    // The same arm twice reads exactly 0, another one doesn't.
    let line = report(&rows, 3, Instant::now());
    assert_eq!(line["minus"][1]["sums"], serde_json::json!([0.0, 0.0]));
    assert_ne!(line["minus"][0]["sums"], serde_json::json!([0.0, 0.0]));
}

#[test]
fn a_player_alone_among_copies_of_itself_reads_the_same_in_both_seatings() {
    let arms = open(&["tag"]).unwrap();
    let config = SessionConfig { hands: 30, threads: 2, ..SessionConfig::new(SEED, 4) };
    let first = play(&config, 9, &Others::Strong(arms[0].clone()), &arms).unwrap();
    assert_eq!(first, lone(&config, 9, &arms[0], &arms).unwrap());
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

#[test]
fn the_command_knows_both_seatings() {
    let run = |table: &str| {
        let mut cmd = std::process::Command::new(env!("CARGO_BIN_EXE_exam"));
        let out = cmd.args(["play", "--seed", "1316606", "--table", table, "--arms", "lbr-call,tag,lbr-call", "--sessions", "3", "--hands", "20"]).output().unwrap();
        serde_json::from_slice::<serde_json::Value>(&out.stdout).unwrap()
    };
    let (strong, lone) = (run("strong:tag"), run("lone:tag"));
    // `tag` among five `tag`: the second arm's own figure, the same in both.
    assert_eq!(strong["arms"][1], lone["arms"][1]);
    assert_ne!(strong["arms"][0], lone["arms"][0]);
    assert_eq!((&lone["minus"][1]["sums"], &lone["illegal"]), (&serde_json::json!([0.0, 0.0]), &serde_json::json!([0, 0, 0])));
}

#[test]
fn the_first_sessions_are_kept_by_themselves() {
    let arms = open(&["tag", "lbr-call"]).unwrap();
    let others = Others::weak("formula").unwrap();
    // Python's pokerscribe_engine.exam_play gives these too (tools/exam/tests/test_b0.py).
    assert_eq!(kept(&rows(&others, &arms, 0, 3, 3), 2, 2), serde_json::json!([[10.867, -39.833], [-583.4, -689.067]]));
    assert!(Others::weak("old:switchers").is_err() && Others::weak("strong").is_err());
}

/// With the house's cut the line has the results net of it, what it took and the results without it, which are those of the usual table.
#[test]
fn the_house_takes_a_cut_and_the_line_says_how_much() {
    let arms = open(&["lbr-call", "tag"]).unwrap();
    let others = Others::Strong(open(&["tag"]).unwrap().remove(0));
    let usual = SessionConfig { hands: 30, threads: 2, ..SessionConfig::new(SEED, 5) };
    let raked = SessionConfig { rake: nlhe::Rake::new(500, Some(300), true), ..usual.clone() };
    let line = |c: &SessionConfig| {
        let rows = play(c, 4, &others, &arms).unwrap();
        (report(&rows, 2, Instant::now()), cut(&rows, 2))
    };
    let ((plain, nothing), (net, with)) = (line(&usual), line(&raked));
    let first = |v: &serde_json::Value| v[0].as_f64().unwrap();
    assert_eq!(nothing["before"]["arms"], plain["arms"]);
    for a in 0..2 {
        assert!((first(&with["before"]["arms"][a]) - first(&plain["arms"][a])).abs() < 1e-6);
        assert!((first(&net["arms"][a]) + first(&with["house"]["arms"][a]) - first(&plain["arms"][a])).abs() < 1e-6);
        assert!(first(&with["house"]["arms"][a]) > 0.0 && first(&nothing["house"]["arms"][a]) == 0.0);
    }
    assert!((first(&with["before"]["minus"][0]["sums"]) - first(&plain["minus"][0]["sums"])).abs() < 1e-6);
}
