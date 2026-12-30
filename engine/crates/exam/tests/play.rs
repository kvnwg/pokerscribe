//! `exam play`: the arms share the cards and the players, and the sums are what the reader needs.

use std::time::Instant;

use arena::{Agent, SessionConfig, SessionRow};
use exam::forks::weak_chairs;
use exam::play::{kept, lone, open, play, report, Others};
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

/// Somebody who calls, and tells in which session and with which number it sat there.
struct Told(std::sync::Arc<std::sync::Mutex<std::collections::BTreeSet<(u64, u32)>>>, u64);

impl arena::Player for Told {
    fn begin_session(&mut self, session: u64) {
        self.1 = session;
    }
    fn act(&mut self, view: &arena::View<'_>) -> nlhe::Action {
        self.0.lock().unwrap().insert((self.1, view.player_id(view.seat()).unwrap()));
        if view.legal().check { nlhe::Action::Check } else { nlhe::Action::Call }
    }
}

/// Weak players and strangers at one table: the weak ones are the kind's own of that session, and they move on by a chair each session.
#[test]
fn weak_players_and_strangers_share_a_table() {
    let sat = std::sync::Arc::<std::sync::Mutex<std::collections::BTreeSet<_>>>::default();
    let strong = { let sat = sat.clone(); Agent::new("told", move || Box::new(Told(sat.clone(), 0))) };
    let arm = open(&["tag"]).unwrap();
    let mixed = rows(&Others::Mixed(Kind::Formula, 2, strong.clone()), &arm, 0, 5, 1);
    let strong_in = |s: u64| (0..5).filter(move |&c| !weak_chairs(2, s)[c]).map(move |c| (s, c as u32 + 1));
    assert_eq!(*sat.lock().unwrap(), (0..5).flat_map(strong_in).collect());
    // With the strangers' chairs taken by the same weak players there is no difference to the kind's table, chair by chair.
    let same = |s: u64| {
        let mut five = exam::tables::table(Kind::Formula, SEED, s).unwrap();
        (0..5).filter(|&c| !weak_chairs(2, s)[c]).for_each(|c| five[c] = strong.clone());
        rows(&Others::Five(five), &arm, s, 1, 1)[0].bb_per_100.clone()
    };
    assert_eq!(mixed.iter().map(|r| r.bb_per_100.clone()).collect::<Vec<_>>(), (0..5).map(same).collect::<Vec<_>>());

    let read = |name| Others::mixed(name);
    assert!(matches!(read("mixed:2:formula:strong:x:y"), Some(Ok((2, Kind::Formula, "strong:x:y")))));
    assert!(read("formula").is_none());
    for wrong in ["mixed:0:formula:tag", "mixed:5:formula:tag", "mixed:2:nobody:tag", "mixed:2:formula", "mixed:"] {
        assert!(read(wrong).unwrap().is_err(), "{wrong}");
    }
}

#[test]
fn the_command_seats_a_mixed_table_and_our_own_stack() {
    let run = |more: &[&str]| {
        let mut cmd = std::process::Command::new(env!("CARGO_BIN_EXE_exam"));
        let out = cmd.args(["play", "--seed", "1316606", "--arms", "tag", "--sessions", "4", "--hands", "30"]).args(more).output().unwrap();
        serde_json::from_slice::<serde_json::Value>(&out.stdout).map_err(|_| String::from_utf8_lossy(&out.stderr).to_string())
    };
    let usual = run(&["--table", "mixed:2:formula:lbr-call"]).unwrap();
    assert_eq!(run(&["--table", "mixed:2:formula:lbr-call", "--own", "100"]).unwrap()["arms"], usual["arms"]);
    let deep = run(&["--table", "mixed:2:formula:lbr-call", "--own", "200", "--stacks", "200"]).unwrap();
    assert_eq!(deep["own"], "200");
    assert_ne!(deep["arms"], usual["arms"]);
    assert_eq!(run(&["--table", "mixed:2:formula:lbr-call", "--stacks", "200"]).unwrap()["arms"], deep["arms"]);
    assert!(run(&["--table", "mixed:9:formula:lbr-call"]).unwrap_err().contains("mixed:N:KIND:AGENT"));
    assert!(run(&["--table", "formula", "--own", "many"]).unwrap_err().contains("--own"));
}
