//! The latency harness: the guard always returns a legal action before the deadline, says
//! where it came from, and the decision sets replay exactly.

use std::time::{Duration, Instant};

use arena::latency::testbots::{Illegal, Panicky, Sleepy};
use arena::latency::{
    decode_action, encode_action, percentile, record, run_set, summarize, DecisionSet, Guarded,
    RunInfo, Source,
};
use arena::{bots, Player, View};
use nlhe::{Action, Config, State};

fn heads_up() -> Config {
    Config::new(&[10_000, 10_000], 50, 100, 0, 0).unwrap()
}

fn tag() -> Box<dyn Player> {
    bots::builtin("tag").unwrap().player()
}

fn call() -> Box<dyn Player> {
    bots::builtin("call").unwrap().player()
}

fn sample(deals: u64, seed: u64) -> DecisionSet {
    let mut players = vec![tag(), bots::builtin("tag-loose").unwrap().player()];
    let points = record(&mut players, &heads_up(), deals, seed, "sample", |_, _| {
        true
    });
    DecisionSet {
        description: "test".into(),
        points,
    }
}

#[test]
fn actions_round_trip() {
    for a in [
        Action::Fold,
        Action::Check,
        Action::Call,
        Action::RaiseTo(250),
    ] {
        assert_eq!(decode_action(&encode_action(a)).unwrap(), a);
    }
    assert!(decode_action("r").is_err());
    assert!(decode_action("y").is_err());
}

#[test]
fn a_set_rebuilds_every_state_and_survives_a_file() {
    let set = sample(30, 5);
    assert!(set.points.len() > 30);
    for p in &set.points {
        let s = p.state().unwrap();
        assert_eq!(s.current_player(), Some(p.seat));
    }
    let dir = std::env::temp_dir().join(format!("latency-set-{}", std::process::id()));
    std::fs::create_dir_all(&dir).unwrap();
    let path = dir.join("set.json");
    set.save(&path).unwrap();
    assert_eq!(DecisionSet::load(&path).unwrap(), set);
    // The same seeds record the same set.
    assert_eq!(sample(30, 5), set);
    std::fs::remove_dir_all(&dir).ok();
}

#[test]
fn a_bad_point_is_refused() {
    let mut set = sample(3, 1);
    set.points[0].actions.push("r1".into());
    assert!(set.points[0].state().is_err());
}

fn decide(g: &mut Guarded, state: &State) -> (Action, Source, f64) {
    let seat = state.current_player().unwrap();
    let view = View::new(state, seat, 9);
    let t0 = Instant::now();
    let a = g.act(&view);
    let ms = t0.elapsed().as_secs_f64() * 1000.0;
    assert!(view.legal().allows(a), "{a} is not legal");
    let o = g.last().unwrap();
    assert_eq!(o.action, a);
    (a, o.source, ms)
}

#[test]
fn a_fast_agent_decides_itself() {
    let mut g = Guarded::new(tag(), call(), Duration::from_secs(5));
    let s = State::from_seed(&heads_up(), 3);
    let (_, src, _) = decide(&mut g, &s);
    assert_eq!(src, Source::Agent);
}

#[test]
fn a_late_agent_is_replaced_before_the_deadline() {
    let mut g = Guarded::new(Box::new(Sleepy(2_000)), call(), Duration::from_millis(100))
        .with_drain(Duration::from_secs(5));
    let s = State::from_seed(&heads_up(), 3);
    let (a, src, ms) = decide(&mut g, &s);
    assert_eq!(src, Source::Timeout);
    assert_eq!(a, Action::Call);
    assert!(ms < 1_000.0, "took {ms} ms");
    assert!(g.stop_flag().load(std::sync::atomic::Ordering::SeqCst));
    // Still working on it: the next decision falls back at once.
    let (_, src, ms) = decide(&mut g, &s);
    assert_eq!(src, Source::Busy);
    assert!(ms < 100.0, "took {ms} ms");
    // A new hand waits for the late decision (off the clock), then the agent is back.
    g.begin_hand(&View::new(&s, 0, 9));
    let (_, src, _) = decide(&mut g, &s);
    assert_eq!(src, Source::Timeout);
}

#[test]
fn a_stuck_agent_never_holds_up_the_caller() {
    let mut g = Guarded::new(
        Box::new(Sleepy(3_600_000)),
        call(),
        Duration::from_millis(50),
    )
    .with_drain(Duration::from_millis(50));
    let s = State::from_seed(&heads_up(), 4);
    let t0 = Instant::now();
    for _ in 0..3 {
        g.begin_hand(&View::new(&s, 0, 9));
        let (_, src, _) = decide(&mut g, &s);
        assert!(src.is_fallback());
    }
    drop(g);
    assert!(t0.elapsed() < Duration::from_secs(5));
}

#[test]
fn a_panicking_agent_falls_back_for_good() {
    let mut g = Guarded::new(Box::new(Panicky), call(), Duration::from_secs(5));
    let s = State::from_seed(&heads_up(), 4);
    let (_, src, _) = decide(&mut g, &s);
    assert_eq!(src, Source::Failed);
    let (_, src, _) = decide(&mut g, &s);
    assert_eq!(src, Source::Failed);
}

#[test]
fn an_illegal_answer_falls_back() {
    let mut g = Guarded::new(Box::new(Illegal), call(), Duration::from_secs(5));
    let s = State::from_seed(&heads_up(), 4);
    let (a, src, _) = decide(&mut g, &s);
    assert_eq!(src, Source::Invalid);
    assert_eq!(a, Action::Call);
}

#[test]
fn guarded_plays_the_same_as_unguarded_when_in_time() {
    let set = sample(20, 11);
    let mut plain = tag();
    let mut g = Guarded::new(tag(), call(), Duration::from_secs(5));
    for p in &set.points {
        let s = p.state().unwrap();
        let v = View::new(&s, p.seat, p.view_seed);
        assert_eq!(plain.act(&v), g.act(&v));
        assert_eq!(g.last().unwrap().source, Source::Agent);
    }
}

#[test]
fn nearest_rank_percentiles() {
    let v: Vec<f64> = (1..=100).map(f64::from).collect();
    assert_eq!(percentile(&v, 50.0), 50.0);
    assert_eq!(percentile(&v, 95.0), 95.0);
    assert_eq!(percentile(&v, 99.0), 99.0);
    assert_eq!(percentile(&v, 100.0), 100.0);
    assert_eq!(percentile(&[7.0], 99.0), 7.0);
    assert!(percentile(&[], 50.0).is_nan());
}

#[test]
fn the_report_counts_fallbacks_and_violations() {
    let set = sample(4, 2);
    let n = set.points.len();
    // Every decision late: all fallbacks, none over the deadline.
    let mut g = Guarded::new(Box::new(Sleepy(300)), call(), Duration::from_millis(20))
        .with_drain(Duration::from_secs(5));
    let m = run_set(&mut g, &set.points).unwrap();
    assert_eq!(m.len(), n);
    let info = RunInfo {
        agent: "sleep:300".into(),
        fallback: "call".into(),
        condition: "D".into(),
        deadline_ms: 100.0,
        guard_ms: 20.0,
        threads: 1,
        ..Default::default()
    };
    let r = summarize(&info, &m, None);
    let all = &r["groups"]["all"];
    assert_eq!(all["n"], n);
    assert_eq!(all["fallbacks"], n);
    assert_eq!(all["fallbacks_by_cause"]["timeout"], n);
    assert_eq!(all["deadline_violations"], 0);
    assert!(r["groups"]["set:sample"].is_object());
    // By street and pot type together, every decision once.
    let crossed: u64 = r["groups"]
        .as_object()
        .unwrap()
        .iter()
        .filter(|(k, _)| k.starts_with("street:") && k.contains("/pot:"))
        .map(|(_, g)| g["n"].as_u64().unwrap())
        .sum();
    assert_eq!(crossed as usize, n);
    assert!(r["memory"]["peak_rss_bytes"].as_u64().unwrap() > 0);
    // A deadline under the guard counts every decision as a violation.
    let info = RunInfo {
        deadline_ms: 1.0,
        ..info
    };
    let r = summarize(&info, &m, None);
    assert_eq!(r["groups"]["all"]["deadline_violations"], n);
}

#[test]
fn the_hard_set_is_the_slowest() {
    let set = sample(5, 3);
    let ms: Vec<(String, f64)> = set
        .points
        .iter()
        .enumerate()
        .map(|(i, p)| (p.id.clone(), i as f64))
        .collect();
    let hard = set.heaviest(&ms, 3, "hard");
    assert_eq!(hard.points.len(), 3);
    let last = set.points.len() - 1;
    assert_eq!(hard.points[0].id, format!("hard-{}", set.points[last].id));
    assert!(hard
        .points
        .iter()
        .all(|p| p.set == "hard" && p.state().is_ok()));
}
