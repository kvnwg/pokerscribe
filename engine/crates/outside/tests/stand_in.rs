//! The adapter against a stand-in server (`common`), so no download is needed.

mod common;

use std::sync::{Arc, Mutex};

use arena::{
    bots, play_sessions, run_match, run_match_scored, Agent, MatchConfig, MatchReport,
    SessionConfig, SessionRow, View,
};
use common::{answer, stand_in, Mood};
use nlhe::{card_string, parse_card, Action, Card, Config, Deal, Rng, State};
use outside::streets::ByStreet;
use outside::{http, read_answer, request, Counts, Outside, Settings, NOT_STORED};
use serde_json::{json, Value};

/// The stand-in at two seats among bots that bet every size, `deals` deals.
fn play(mood: Mood, deals: u64, threads: usize) -> (MatchReport, Counts) {
    let settings = Settings {
        addr: stand_in(mood),
        servers: 1,
        search: false,
    };
    let counts = Arc::new(Mutex::new(Counts::default()));
    let shared = Arc::clone(&counts);
    let outside = Agent::new("outside", move || {
        Box::new(Outside::new(settings.clone(), Arc::clone(&shared)).unwrap())
    });
    let mut agents = vec![outside];
    agents.extend(["random", "raise", "mixed", "jam"].map(|n| bots::builtin(n).unwrap()));
    let mut config = MatchConfig::new(&[0, 1, 2, 0, 3, 4], deals, 7).with_aivat();
    config.threads = threads;
    let report = run_match(&config, &agents).unwrap();
    drop(agents);
    let counts = std::mem::take(&mut *counts.lock().unwrap());
    (report, counts)
}

#[test]
fn a_match_has_no_illegal_move_and_repeats_exactly() {
    let (report, counts) = play(Mood::Fine, 200, 1);
    assert!(counts.decisions > 1_000);
    assert_eq!((counts.refused, counts.bad_answers), (0, 0));
    assert_eq!(counts.sources["blueprint"], counts.decisions);
    let mine = report.result("outside").unwrap();
    assert_eq!(mine.illegal_actions, 0);
    // The chances it reports explain every move, so AIVAT may use them.
    let aivat = mine.aivat.as_ref().unwrap();
    assert_eq!(aivat.unexplained_decisions, 0);
    assert_eq!(aivat.unknown_decisions, 0);

    let (again, _) = play(Mood::Fine, 200, 3);
    assert_eq!(
        json!(report.results),
        json!(again.results),
        "the same deals and seed, another number of threads"
    );
}

#[test]
fn a_single_listed_move_means_that_nothing_was_stored() {
    let (report, counts) = play(Mood::OneMove, 400, 2);
    let of = |k: &str| counts.sources[k];
    assert_eq!((counts.refused, counts.bad_answers), (0, 0));
    assert_eq!(counts.sources.len(), 2);
    assert_eq!(of("blueprint") + of(NOT_STORED), counts.decisions);
    // A pair comes in one hand of 17.
    let share = of(NOT_STORED) as f64 / counts.decisions as f64;
    assert!((0.03..0.10).contains(&share), "{share}");
    assert_eq!(report.result("outside").unwrap().illegal_actions, 0);
}

#[test]
fn the_split_by_street_adds_up_and_changes_nothing() {
    let agents: Vec<Agent> = ["mixed", "tag-loose"]
        .map(|n| bots::builtin(n).unwrap())
        .into();
    let mut config = MatchConfig::new(&[0, 1, 1, 0, 1, 1], 400, 7).with_aivat();
    let split = |threads| {
        let (mut config, split) = (config.clone(), ByStreet::default());
        config.threads = threads;
        let report = run_match_scored(&config, &agents, &split).unwrap();
        (report, split.to_json())
    };
    let ((report, parts), (_, again)) = (split(1), split(3));
    assert_eq!(parts, again, "another number of threads");
    config.threads = 1;
    let plain = run_match(&config, &agents).unwrap();
    assert_eq!(json!(plain.results), json!(report.results));
    assert_eq!(plain.scoring, report.scoring);
    for r in &report.results {
        let mine = parts[r.index.to_string()].as_object().unwrap();
        let sum = |key: &str| mine.values().map(|p| p[key].as_f64().unwrap()).sum::<f64>();
        assert_eq!(sum("hands"), r.hands as f64);
        // Chips a hand are bb/100 at a big blind of 100.
        assert!((sum("chips") / r.hands as f64 - r.bb_per_100).abs() < 1e-3);
        assert!(["preflop", "flop", "turn", "river"]
            .iter()
            .all(|s| mine[*s]["hands"].as_u64().unwrap() > 0));
    }
}

#[test]
fn a_server_that_hangs_up_is_asked_again() {
    let (report, counts) = play(Mood::HangsUp, 20, 1);
    assert_eq!((counts.refused, counts.bad_answers), (0, 0));
    assert_eq!(report.result("outside").unwrap().illegal_actions, 0);
}

#[test]
fn trouble_is_counted_never_hidden() {
    for mood in [Mood::OtherRules, Mood::IllegalMove, Mood::Refuses] {
        let (report, counts) = play(mood, 10, 1);
        let bad = counts.refused + counts.bad_answers;
        assert!(bad > 0);
        if mood != Mood::OtherRules {
            assert_eq!(bad, counts.decisions);
        }
        assert_eq!(report.result("outside").unwrap().illegal_actions, bad);
        assert!(!counts.examples.is_empty());
    }
}

/// One betting round and a flop bet, seat 3 to act.
fn hand(others: u64) -> State {
    let hole = |s: &str| [parse_card(&s[..2]).unwrap(), parse_card(&s[2..]).unwrap()];
    let board = ["7c", "8d", "2s"].map(|c| parse_card(c).unwrap());
    let mine = hole("AhKd");
    let mut rest: Vec<Card> = (0..52)
        .filter(|c| !mine.contains(c) && !board.contains(c))
        .collect();
    Rng::new(others).shuffle(&mut rest);
    let mut holes: Vec<[Card; 2]> = (0..6).map(|i| [rest[2 * i], rest[2 * i + 1]]).collect();
    holes[3] = mine;
    let board = [board[0], board[1], board[2], rest[20], rest[21]];
    let config = Config::new(&[10_000; 6], 50, 100, 0, 0).unwrap();
    let mut s = State::new(&config, Deal::new(&holes, board).unwrap()).unwrap();
    for a in [
        Action::RaiseTo(250),
        Action::Fold,
        Action::Fold,
        Action::Fold,
        Action::Fold,
        Action::Call,
        Action::RaiseTo(300),
    ] {
        s.apply(a).unwrap();
    }
    s
}

#[test]
fn the_request_says_what_the_seat_sees_and_nothing_hidden() {
    let first = hand(1);
    let q = request(&View::new(&first, 3, 9), false);
    // Other hidden cards and another turn and river: the same request, to the letter.
    for others in 2..50 {
        let other = hand(others);
        assert_ne!(first.hole_cards(1), other.hole_cards(1));
        assert_eq!(q, request(&View::new(&other, 3, 9), false));
    }
    let mut want = json!({
        "small_blind": 50, "big_blind": 100, "button_seat": 0, "hero_seat": 3,
        "hole_cards": first.hole_cards(3).map(card_string),
        "board": ["7c", "8d", "2s"],
        "players": (0..6).map(|s| json!({"seat": s, "stack_start": 10_000})).collect::<Vec<_>>(),
        "history": [
            {"seat": 1, "type": "post_sb"},
            {"seat": 2, "type": "post_bb"},
            {"seat": 3, "street": "preflop", "type": "raise", "to": 250},
            {"seat": 4, "street": "preflop", "type": "fold"},
            {"seat": 5, "street": "preflop", "type": "fold"},
            {"seat": 0, "street": "preflop", "type": "fold"},
            {"seat": 1, "street": "preflop", "type": "fold"},
            {"seat": 2, "street": "preflop", "type": "call"},
            {"seat": 2, "street": "flop", "type": "raise", "to": 300},
        ],
        "options": {"search": false, "sample": true},
    });
    want["options"]["seed"] = q["options"]["seed"].clone();
    assert_eq!(q, want);
}

#[test]
fn an_answer_with_other_rules_is_refused() {
    let state = hand(1);
    let legal = state.legal_actions();
    let good = answer(&request(&View::new(&state, 3, 9), false), Mood::Fine);
    assert!(read_answer(&good, &legal).is_ok());
    for (path, value) in [
        ("/legal/fold", json!(false)),
        ("/legal/check", json!(true)),
        ("/legal/call/added", json!(299)),
        ("/legal/call", json!(null)),
        ("/legal/raise/max_to", json!(9_751)),
        ("/legal/raise", json!(null)),
        ("/action", json!({"type": "check"})),
        ("/action", json!({"type": "raise"})),
        ("/action", json!({"type": "raise", "to": 777})),
        ("/probs", json!([])),
        ("/probs/0/p", json!(0.9)),
    ] {
        let mut bad = good.clone();
        *bad.pointer_mut(path).unwrap() = value;
        assert!(read_answer(&bad, &legal).is_err(), "{path}: {bad}");
    }
}

#[test]
fn only_this_machine_is_asked() {
    assert!(http::local_address("127.0.0.1:8080").is_ok());
    for a in [
        "93.184.216.34:80",
        "0.0.0.0:80",
        "example.com:80",
        "10.0.0.1:80",
        "",
    ] {
        assert!(Settings::parse(a).is_err(), "{a}");
    }
    let on = Settings::parse("127.0.0.1:8080?search=on").unwrap();
    assert!(on.search);
    assert!(!Settings::parse("127.0.0.1:8080").unwrap().search);
    assert!(Settings::parse("127.0.0.1:8080?serach=on").is_err());
    let many = Settings::parse("127.0.0.1:8080-8083?search=off").unwrap();
    assert_eq!((many.addr.port(), many.servers), (8080, 4));
    for a in [
        "127.0.0.1:8080-8079",
        "127.0.0.1:8080-x",
        "127.0.0.1:8080-9999",
    ] {
        assert!(Settings::parse(a).is_err(), "{a}");
    }
}

/// Three arms, two of them the same, through the exam's kind of sessions against five of the bot.
fn sessions(at: &str, keep: bool, threads: usize) -> (Vec<SessionRow>, Value) {
    let bot = outside::seat(at, keep).unwrap();
    let arms = ["tag", "mixed", "tag"].map(|n| bots::builtin(n).unwrap());
    let config = SessionConfig {
        hands: 60,
        threads,
        ..SessionConfig::new(7, 12)
    };
    let seats = vec![(bot.make)("outside"); 5];
    let five = |_| seats.clone();
    let rows = play_sessions(&config, &arms, &five, &|_| {}).unwrap();
    (rows, (bot.report)())
}

#[test]
fn a_question_is_asked_once_a_session_and_nothing_else_changes() {
    let at = stand_in(Mood::Fine).to_string();
    let (all, every) = sessions(&at, false, 1);
    let (kept, fewer) = sessions(&at, true, 3);
    assert_eq!(all, kept);
    assert_eq!(every["asked"], every["decisions"]);
    assert_eq!(fewer["decisions"], every["decisions"]);
    // The third arm plays as the first, so at least its third of the questions was asked before.
    let of = |k: &str| fewer[k].as_u64().unwrap();
    assert!(of("asked") * 3 < of("decisions") * 2 && of("asked") > 0);
    assert!(all.iter().all(|r| r.bb_per_100[0] == r.bb_per_100[2]));
    assert!(outside::seat(&format!("{at}?search=on"), true).is_err());
}

#[test]
fn a_bad_answer_counts_each_time_it_is_used() {
    let at = stand_in(Mood::IllegalMove).to_string();
    let (rows, bot) = sessions(&at, true, 2);
    let illegal: u64 = rows.iter().flat_map(|r| &r.illegal).sum();
    assert_eq!(bot["bad_answers"], bot["decisions"]);
    assert_eq!(illegal, bot["bad_answers"].as_u64().unwrap());
}
