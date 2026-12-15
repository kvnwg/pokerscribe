//! The latency harness: the guard always returns a legal action before the deadline, says
//! where it came from, and the decision sets replay exactly.

use std::sync::{Arc, Mutex};
use std::time::{Duration, Instant};

use arena::latency::testbots::{Illegal, Panicky, Sleepy};
use arena::latency::{
    decode_action, encode_action, percentile, record, run_set, summarize, DecisionSet, Guarded,
    RunInfo, Source,
};
use arena::{bots, run_match_rows, Agent, MatchConfig, Player, View};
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

/// Sleeps `ms` at each decision, then checks or calls, and writes down in order what it was
/// told, by the view's seed.
struct Diary {
    ms: u64,
    log: Arc<Mutex<Vec<String>>>,
}

impl Player for Diary {
    fn act(&mut self, view: &View<'_>) -> Action {
        std::thread::sleep(Duration::from_millis(self.ms));
        self.log.lock().unwrap().push(format!("act {}", view.seed()));
        view.check_or_call()
    }
    fn begin_hand(&mut self, view: &View<'_>) {
        self.log.lock().unwrap().push(format!("begin {}", view.seed()));
    }
    fn end_hand(&mut self, view: &View<'_>) {
        self.log.lock().unwrap().push(format!("end {}", view.seed()));
    }
}

/// L3's DESIGN, section 8: an agent that learns from its hands must not miss the slow ones.
/// A start or end of a hand that comes while the agent is still on a late decision waits in
/// its queue and reaches it, in order, exactly once; the decisions meanwhile fall back.
#[test]
fn every_start_and_end_of_a_hand_reaches_a_slow_agent_once_in_order() {
    let log = Arc::new(Mutex::new(Vec::new()));
    let diary = Diary {
        ms: 400,
        log: Arc::clone(&log),
    };
    let mut g = Guarded::new(Box::new(diary), call(), Duration::from_millis(20))
        .with_drain(Duration::from_millis(5));
    let s = State::from_seed(&heads_up(), 4);
    let seat = s.current_player().unwrap();
    let mut sources = Vec::new();
    let t0 = Instant::now();
    for k in 0..4u64 {
        g.begin_hand(&View::new(&s, seat, k));
        let (_, src, _) = decide_seeded(&mut g, &s, k);
        sources.push(src);
        g.end_hand(&View::new(&s, seat, k));
    }
    // The caller was never held up by the late agent.
    assert!(t0.elapsed() < Duration::from_millis(350), "{:?}", t0.elapsed());
    assert_eq!(
        sources,
        [Source::Timeout, Source::Busy, Source::Busy, Source::Busy]
    );
    let expected: Vec<String> = [
        "begin 0", "act 0", "end 0", "begin 1", "end 1", "begin 2", "end 2", "begin 3", "end 3",
    ]
    .iter()
    .map(|s| s.to_string())
    .collect();
    let t1 = Instant::now();
    while log.lock().unwrap().len() < expected.len() && t1.elapsed() < Duration::from_secs(20) {
        std::thread::sleep(Duration::from_millis(10));
    }
    std::thread::sleep(Duration::from_millis(50));
    assert_eq!(*log.lock().unwrap(), expected);
    // Once the queue is through, the agent decides again.
    g.begin_hand(&View::new(&s, seat, 9));
    let (_, src, _) = decide_seeded(&mut g, &s, 9);
    assert_eq!(src, Source::Timeout);
}

fn decide_seeded(g: &mut Guarded, state: &State, seed: u64) -> (Action, Source, f64) {
    let seat = state.current_player().unwrap();
    let view = View::new(state, seat, seed);
    let t0 = Instant::now();
    let a = g.act(&view);
    let ms = t0.elapsed().as_secs_f64() * 1000.0;
    assert!(view.legal().allows(a), "{a} is not legal");
    (a, g.last().unwrap().source, ms)
}

/// A stateless agent behind the guard plays a match exactly as it does bare, hand for hand,
/// with the starts and ends of its hands going through the guard's queue.
#[test]
fn a_stateless_agent_s_rows_are_unchanged_behind_the_guard() {
    let config = MatchConfig::heads_up(60, 17);
    let bare = [
        bots::builtin("tag").unwrap(),
        bots::builtin("tag-loose").unwrap(),
    ];
    let guarded = [
        Agent::new("tag", || {
            Box::new(Guarded::new(tag(), call(), Duration::from_secs(30)))
        }),
        bots::builtin("tag-loose").unwrap(),
    ];
    let (_, a) = run_match_rows(&config, &bare, 0).unwrap();
    let (_, b) = run_match_rows(&config, &guarded, 0).unwrap();
    assert_eq!(a.len(), 120);
    assert_eq!(a, b);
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

/// Each row carries the action played: a stateless agent's two runs on one set agree row by
/// row, and a row a fallback answered holds the fallback's action.
#[test]
fn every_row_carries_the_action_played() {
    let set = sample(6, 3);
    let run = |agent: Box<dyn Player>| {
        let mut g = Guarded::new(agent, call(), Duration::from_secs(5));
        run_set(&mut g, &set.points).unwrap()
    };
    let (a, b) = (run(tag()), run(tag()));
    assert_eq!(a.len(), set.points.len());
    let actions = |m: &[arena::latency::Measured]| -> Vec<String> {
        m.iter().map(|r| r.action.clone()).collect()
    };
    assert_eq!(actions(&a), actions(&b));
    for (row, p) in a.iter().zip(&set.points) {
        let state = p.state().unwrap();
        let action = decode_action(&row.action).unwrap();
        assert!(state.legal_actions().allows(action), "{}: {}", row.id, row.action);
    }
    // Every decision late: each row holds what the caller (always calling) played.
    let mut g = Guarded::new(Box::new(Sleepy(300)), call(), Duration::from_millis(20))
        .with_drain(Duration::from_secs(5));
    let late = run_set(&mut g, &set.points).unwrap();
    for (row, p) in late.iter().zip(&set.points) {
        let state = p.state().unwrap();
        let view = View::new(&state, p.seat, p.view_seed);
        assert_eq!(row.action, encode_action(call().act(&view)), "{}", row.id);
    }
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
