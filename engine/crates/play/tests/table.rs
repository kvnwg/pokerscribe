//! The table itself: turns, rules, chips, and what the person may see.

use nlhe::{Action, Rng};
use play::{open, Order, Settings, Table};
use serde_json::Value;

fn names(others: [&str; 5]) -> Vec<Option<String>> {
    std::iter::once(None).chain(others.map(|n| Some(n.to_string()))).collect()
}

fn weak(kind: &str) -> Vec<Option<String>> {
    let chairs: Vec<String> = (0..5).map(|k| format!("{kind}:1316605/7#{k}")).collect();
    names(std::array::from_fn(|k| chairs[k].as_str()))
}

fn table(names: &[Option<String>]) -> Table {
    let (seats, adviser) = open(names, None).unwrap();
    Table::new(seats, adviser, Settings::new(5)).unwrap()
}

/// A person who does anything the rules allow.
fn anything(seen: &Value, rng: &mut Rng) -> Action {
    let legal = &seen["legal"];
    let mut moves = vec![];
    if legal["fold"] == true {
        moves.push(Action::Fold);
    }
    if legal["check"] == true {
        moves.push(Action::Check);
    }
    if legal["call"].is_number() {
        moves.extend([Action::Call; 3]);
    }
    if let Some(range) = legal["raise"].as_array() {
        let (min, max) = (range[0].as_u64().unwrap(), range[1].as_u64().unwrap());
        moves.extend([Action::RaiseTo(min as u32), Action::RaiseTo((min + rng.below(max - min + 1)) as u32), Action::RaiseTo(max as u32)]);
    }
    moves[rng.below(moves.len() as u64) as usize]
}

#[test]
fn the_chips_add_up_and_the_cards_stay_hidden() {
    for kind in ["formula", "amateur", "learned"] {
        let (mut table, mut rng) = (table(&weak(kind)), Rng::new(3));
        let mut showdowns = 0;
        for h in 0..400 {
            table.deal().unwrap();
            assert_eq!(table.seen()["button"], h % 6, "the button goes round clockwise");
            assert!(table.all_cards().is_err());
            while let Some(place) = table.to_act() {
                let seen = table.seen();
                let sum = |key: &str| seen["places"].as_array().unwrap().iter().map(|p| p[key].as_i64().unwrap()).sum::<i64>();
                assert_eq!(sum("stack") + seen["pot"].as_i64().unwrap(), 60_000);
                for (p, chair) in seen["places"].as_array().unwrap().iter().enumerate() {
                    assert_eq!(chair["cards"].is_array(), p == 0, "only the person's own cards");
                }
                assert_eq!(seen["legal"].is_object(), place == 0);
                if place == 0 {
                    assert!(table.bot_moves().is_err());
                    table.person_moves(anything(&seen, &mut rng)).unwrap();
                } else {
                    assert!(table.person_moves(Action::Fold).is_err());
                    table.bot_moves().unwrap();
                }
            }
            let seen = table.seen();
            let result = &seen["result"];
            let of = |key: &str| -> Vec<f64> { result[key].as_array().unwrap().iter().map(|x| x.as_f64().unwrap()).collect() };
            assert_eq!(of("net").iter().sum::<f64>(), 0.0);
            assert!(of("fair").iter().sum::<f64>().abs() < 1e-6);
            assert_eq!(of("stacks").iter().sum::<f64>(), 60_000.0);
            let pots = result["pots"].as_array().unwrap();
            assert_eq!(pots.iter().map(|p| p["amount"].as_i64().unwrap()).sum::<i64>(), seen["pot"].as_i64().unwrap());
            assert_eq!(pots.len(), 1, "everybody starts with the same chips, so nobody is all in for less");
            let showdown = result["showdown"] == true;
            showdowns += showdown as u32;
            for (p, chair) in seen["places"].as_array().unwrap().iter().enumerate() {
                assert_eq!(chair["cards"].is_array(), p == 0 || (showdown && chair["folded"] == false));
            }
            assert_eq!(table.all_cards().unwrap().len(), 6);
            assert!(table.bot_moves().is_err() && table.person_moves(Action::Fold).is_err());
        }
        assert!(showdowns > 40, "{kind}: {showdowns} showdowns");
    }
}

#[test]
fn a_move_the_rules_forbid_changes_nothing() {
    let mut table = table(&names(["call"; 5]));
    table.deal().unwrap();
    assert!(table.deal().is_err(), "one hand at a time");
    while table.to_act() != Some(0) {
        table.bot_moves().unwrap();
    }
    let before = table.seen();
    for wrong in [Action::Check, Action::RaiseTo(150), Action::RaiseTo(10_001), Action::RaiseTo(0)] {
        assert!(table.person_moves(wrong).is_err(), "{wrong}");
    }
    assert!(table.advice().is_err(), "nobody was asked to advise");
    assert_eq!(table.seen(), before);
    table.person_moves(Action::RaiseTo(200)).unwrap();
}

#[test]
fn only_players_anybody_may_know_sit_down() {
    for (wrong, why) in [
        ("formula:1316701/0#0", "held-out"),
        ("learned:1316801/0#0", "held-out"),
        ("amateur:7/0#0", "not one of the exam's"),
        ("amateur:1316601/0#6", "0 to 5"),
        ("amateur:1316601", "KIND:SEED/TABLE#CHAIR"),
        ("nobody", ""),
        ("blueprint:none.bps", ""),
        ("council:none.bps?salt=1", ""),
        ("plcp:none.plcp?tables=none", ""),
    ] {
        let error = open(&names([wrong; 5]), None).err().unwrap_or_else(|| panic!("{wrong} sat down"));
        assert!(error.contains(why), "{error}");
    }
    assert!(open(&names(["call"; 5]), Some("call")).is_err(), "a player without chances can't advise");
    let (mut two, _) = open(&names(["call"; 5]), None).unwrap();
    two[3] = play::Seat::Person;
    assert!(Table::new(two, None, Settings::new(1)).is_err());
    let (seats, _) = open(&names(["call"; 5]), None).unwrap();
    assert!(Table::new(seats, None, Settings { order: Order::Clockwise(6), ..Settings::new(1) }).is_err());
}

#[test]
fn a_plain_strategy_advises_with_its_own_chances() {
    let (seats, adviser) = open(&names(["call"; 5]), Some("lbr-random")).unwrap();
    let mut table = Table::new(seats, adviser, Settings::new(5)).unwrap();
    table.deal().unwrap();
    while table.to_act() != Some(0) {
        assert!(table.advice().is_err(), "not the person's turn");
        table.bot_moves().unwrap();
    }
    let chances = table.advice().unwrap().to_vec();
    assert!(chances.len() >= 3 && (chances.iter().map(|x| x.1).sum::<f64>() - 1.0).abs() < 1e-9);
    assert!(chances.iter().any(|x| x.0 == Action::Call) && chances.iter().all(|x| x.1 > 0.0));
}

#[test]
fn a_session_can_be_played_again_from_its_seed() {
    let play = |seed| {
        let (seats, _) = open(&weak("learned"), None).unwrap();
        let mut table = Table::new(seats, None, Settings::new(seed)).unwrap();
        let mut ends = vec![];
        for _ in 0..30 {
            table.deal().unwrap();
            while let Some(place) = table.to_act() {
                let call = table.seen()["legal"]["check"] != true;
                if place == 0 { table.person_moves(if call { Action::Call } else { Action::Check }) } else { table.bot_moves() }.unwrap();
            }
            ends.push(table.finished().unwrap().clone());
        }
        ends
    };
    assert_eq!(play(11), play(11));
    assert_ne!(play(11), play(12));
}
