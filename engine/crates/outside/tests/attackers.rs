//! What an attacker reads of the outside bot (`outside::strategy`), against the stand-in server.

mod common;

use std::process::Command;
use std::sync::Mutex;

use common::{stand_in, Mood};
use lbr::{combo_cards, ActionProbs, PublicState, Strategy, NUM_COMBOS};
use nlhe::{Action, Card, Config, Deal, State};
use outside::http::{request_all, Client};
use outside::strategy::{check, Asked};
use outside::Settings;
use serde_json::json;

fn asked(mood: Mood, suits: bool) -> Asked {
    Asked::new(
        Settings {
            addr: stand_in(mood),
            servers: 1,
            search: false,
        },
        suits,
    )
    .unwrap()
}

/// Six players, a raise, a call from the big blind, and the flop if `flop`.
fn state(flop: bool) -> State {
    let holes: Vec<[Card; 2]> = (0..6).map(|i| [2 * i, 2 * i + 1]).collect();
    let config = Config::new(&[10_000; 6], 50, 100, 0, 0).unwrap();
    // 2c-7d are dealt, so the board is above them: ten of clubs, jack of clubs, king of hearts.
    let mut s = State::new(&config, Deal::new(&holes, [32, 36, 46, 47, 50]).unwrap()).unwrap();
    s.apply(Action::RaiseTo(250)).unwrap();
    if flop {
        for _ in 0..4 {
            s.apply(Action::Fold).unwrap();
        }
        s.apply(Action::Call).unwrap();
    }
    s
}

fn hands(s: &State) -> Vec<[Card; 2]> {
    let free = |h: &[Card; 2]| !h.iter().any(|c| s.board().contains(c));
    (0..NUM_COMBOS).map(combo_cards).filter(free).collect()
}

#[test]
fn an_attacker_reads_exactly_what_the_seat_plays() {
    let at = stand_in(Mood::ByHand);
    for suits in ["off", "on"] {
        let found = check(&format!("{at}?suits={suits}"), 60, 7, 2).unwrap();
        assert!(found["decisions"].as_u64().unwrap() > 300, "{found}");
        assert!(
            found["by_street"]
                .as_array()
                .unwrap()
                .iter()
                .all(|n| n.as_u64().unwrap() > 10),
            "{found}"
        );
        assert_eq!(found["exactly_the_same"], found["decisions"], "{found}");
        assert_eq!(
            (&found["unusable"], &found["illegal"]),
            (&json!(0), &json!(0))
        );
    }
}

#[test]
fn the_check_finds_a_bot_that_minds_the_names_of_suits() {
    let at = stand_in(Mood::BySuit);
    let each = check(&at.to_string(), 30, 7, 2).unwrap();
    assert_eq!(each["exactly_the_same"], each["decisions"]);
    let grouped = check(&format!("{at}?suits=on"), 30, 7, 2).unwrap();
    assert!(grouped["exactly_the_same"].as_u64() < grouped["decisions"].as_u64());
    assert!(grouped["largest_difference"].as_f64().unwrap() > 0.01);
    assert!(!grouped["examples"].as_array().unwrap().is_empty());
}

#[test]
fn a_hand_is_asked_once_in_a_situation() {
    for (flop, questions, by_suits) in [(false, 1326, 169), (true, 1176, 0)] {
        let s = state(flop);
        let (public, hands) = (PublicState::new(&s), hands(&s));
        let (each, grouped) = (asked(Mood::ByHand, false), asked(Mood::ByHand, true));
        let mut all = vec![0.0; hands.len()];
        let mut moves = ActionProbs::new();
        each.action_probs(&public, hands[0], &mut moves);
        assert!(moves.len() >= 3);
        for &(action, _) in moves.as_slice() {
            let (mut one, mut two) = (vec![0.0; hands.len()], vec![0.0; hands.len()]);
            each.action_prob_for_range(&public, action, &hands, &mut one);
            grouped.action_prob_for_range(&public, action, &hands, &mut two);
            assert_eq!(one, two);
            all.iter_mut().zip(&one).for_each(|(a, p)| *a += p);
        }
        assert!(all.iter().all(|a| (a - 1.0).abs() < 1e-9));
        let counts = |a: &Asked| a.counts().lock().unwrap().to_json();
        let (e, g) = (counts(&each), counts(&grouped));
        assert_eq!(
            (&e["asked"], &e["bad_answers"]),
            (&json!(questions), &json!(0))
        );
        assert_eq!(e["decisions"], json!(hands.len() * moves.len() + 1));
        let fewer = g["asked"].as_u64().unwrap();
        assert!(
            if flop {
                fewer < 1176 * 3 / 4
            } else {
                fewer == by_suits
            },
            "{fewer}"
        );
    }
}

/// `outside-lbr6` against the stand-in: whether it ended well, and each deal's figures.
fn attack(at: &str, name: &str, threads: usize) -> (bool, String) {
    let rows = std::env::temp_dir().join(format!("outside-lbr6-{}-{name}.csv", std::process::id()));
    let out = Command::new(env!("CARGO_BIN_EXE_outside-lbr6"))
        .args([
            "--against",
            at,
            "--settings",
            "fcpa6",
            "--deals",
            "2",
            "--seed",
            "3",
            "--a6",
            "off",
        ])
        .args([
            "--threads",
            &threads.to_string(),
            "--deal-rows",
            rows.to_str().unwrap(),
        ])
        .output()
        .unwrap();
    let text = std::fs::read_to_string(&rows).unwrap();
    std::fs::remove_file(&rows).unwrap();
    (out.status.success(), text)
}

#[test]
fn lbr6_plays_against_it_and_repeats() {
    let at = stand_in(Mood::ByHand);
    let one = attack(&format!("outside:{at}?suits=on"), "one", 1);
    assert!(one.0 && one.1.lines().count() == 3, "{one:?}");
    assert_eq!(one, attack(&format!("outside:{at}?suits=on"), "two", 2));
    assert_eq!(one, attack(&format!("outside:{at}"), "each", 2));
}

#[test]
fn an_answer_that_cant_be_used_spoils_the_reading() {
    let bot = asked(Mood::OtherRules, true);
    let s = state(false);
    let mut out = ActionProbs::new();
    bot.action_probs(&PublicState::new(&s), hands(&s)[5], &mut out);
    assert_eq!(out.as_slice(), &[(Action::Fold, 1.0)]);
    assert_eq!(bot.counts().lock().unwrap().bad_answers, 1);
    let at = stand_in(Mood::OtherRules);
    assert!(!attack(&format!("outside:{at}?suits=on"), "bad", 2).0);
}

#[test]
fn many_questions_at_once_get_the_answers_of_one_by_one() {
    let s = state(true);
    let bodies: Vec<String> = hands(&s)
        .iter()
        .take(50)
        .map(|&h| {
            let seat = s.current_player().unwrap();
            let seen = arena::View::new(&s, seat, 5).imagine(seat, h);
            outside::request(&seen, false).to_string()
        })
        .collect();
    for mood in [Mood::ByHand, Mood::HangsUp] {
        let at = stand_in(mood);
        let new = |_| Client::new(at, std::time::Duration::from_secs(5)).unwrap();
        let (mut one, mut many): (Client, Vec<Client>) = (new(0), (0..7).map(new).collect());
        let by_one: Vec<(u16, String)> = bodies
            .iter()
            .map(|b| one.request("POST", "/v1/act", b).unwrap())
            .collect();
        // Twice: the second time the connections are there, or the server has closed them.
        for _ in 0..2 {
            assert_eq!(
                by_one,
                request_all(&mut many, "POST", "/v1/act", &bodies).unwrap()
            );
        }
    }
}

#[test]
fn only_fixed_answers_on_this_machine() {
    let on = Settings {
        search: true,
        ..Settings::parse("127.0.0.1:1").unwrap()
    };
    assert!(Asked::new(on, false).is_err());
    let made = Mutex::default();
    assert!(outside::strategy::opponent("agent:tag", &made).is_none());
    for bad in [
        "outside:10.0.0.1:80",
        "outside:127.0.0.1:1?search=on",
        "outside:127.0.0.1:1?suits=yes",
    ] {
        assert!(
            outside::strategy::opponent(bad, &made).unwrap().is_err(),
            "{bad}"
        );
    }
    assert!(made.lock().unwrap().is_empty());
}
