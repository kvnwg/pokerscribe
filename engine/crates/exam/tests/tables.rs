//! The table generator: ranges that don't meet, tables that repeat, players who play legally and
//! roughly as often as people do.

use std::collections::HashSet;
use std::sync::Mutex;

use arena::simbots::{SimBot, Style, HELD_OUT};
use arena::{play_sessions, Agent, SessionConfig, SessionSeen, View};
use exam::people::People;
use exam::shares::Counts;
use exam::spot::{cell, draw, kind_of_hand, row, KINDS, POST, PRE, ROWS, STARTS};
use exam::tables::{formula, old_table, players, table, Kind, Range, OTHERS};
use nlhe::{parse_card, Card, Config, Rng, State};

fn cards(text: &str) -> Vec<Card> {
    let two = |i: usize| parse_card(&text[2 * i..2 * i + 2]).unwrap();
    (0..text.len() / 2).map(two).collect()
}

/// Every hand of a table and a caller, move by move.
fn played(kind: Kind, seed: u64, number: u64, threads: usize) -> (Vec<String>, Counts, u64) {
    let others = players(kind, seed, number, OTHERS + 1).unwrap();
    let config = SessionConfig { hands: 100, threads, ..SessionConfig::new(seed, 6) };
    let seen = Mutex::new((Vec::new(), Counts::default()));
    let rows = play_sessions(&config, &others[5..], &|_| others[..5].to_vec(), &|s: SessionSeen<'_>| {
        let mut seen = seen.lock().unwrap();
        seen.1.add(s.hand.state.history(), |seat| s.ids[seat] > 0);
        seen.0.push(format!("{} {:?}", s.session, s.hand.state.history()));
    })
    .unwrap();
    let (mut hands, counts) = seen.into_inner().unwrap();
    hands.sort();
    (hands, counts, rows.iter().flat_map(|r| &r.illegal).sum())
}

#[test]
fn the_ranges_are_the_registered_ones_and_never_meet() {
    let register = concat!(env!("CARGO_MANIFEST_DIR"), "/../../../docs/research/seeds.json");
    let register: serde_json::Value = serde_json::from_str(&std::fs::read_to_string(register).unwrap()).unwrap();
    let mut all = HashSet::new();
    for range in Range::ALL {
        let name = format!("exam-{}", range.name());
        let entry = register["allocations"].as_array().unwrap().iter().find(|e| e["name"] == name.as_str()).unwrap();
        let (first, last) = (entry["seeds"][0].as_u64().unwrap(), entry["seeds"][1].as_u64().unwrap());
        assert_eq!(range.seeds(), first..=last);
        for seed in range.seeds() {
            assert_eq!(Range::of(seed).unwrap(), range);
            assert!(all.insert(seed));
        }
    }
    assert!(Range::of(1_316_600).is_err() && Range::of(1_316_901).is_err());
}

#[test]
fn the_old_tables_are_the_seven_tuning_ones_and_never_a_held_out_one() {
    let open: Vec<&str> = arena::simbots::TABLES.iter().map(|t| t.0).filter(|t| old_table(t).is_ok()).collect();
    assert_eq!(open, ["mixed", "stations", "nits", "tags", "lags", "maniacs", "fish247"]);
    assert_eq!(old_table("mixed").unwrap().len(), OTHERS);
    let why = |name| old_table(name).err().unwrap();
    assert!(why("wildcards").contains("held out") && why("others").contains("no old table"));
}

#[test]
fn each_range_has_learned_players_of_its_own() {
    let [a, b, c] = Range::ALL.map(People::of);
    assert!(a != b && b != c && a != c);
    for people in [a, b, c] {
        assert_eq!(&People::from_bytes(&people.to_bytes()).unwrap(), people);
        let total: f32 = people.types.iter().map(|t| t.weight).sum();
        assert!((total - 1.0).abs() < 1e-3);
        assert!(people.types.iter().flat_map(|t| &t.chances).all(|c| c[0] as u32 + c[1] as u32 <= 255));
        assert!(people.sizes.iter().flatten().all(|x| x.is_finite() && *x > 0.0));
    }
    let bytes = a.to_bytes();
    assert!(People::from_bytes(&bytes[..bytes.len() - 1]).is_err());
    assert!(People::from_bytes(b"something else").is_err());
}

#[test]
fn a_table_repeats_and_no_two_tables_are_the_same() {
    for kind in Kind::ALL {
        let (first, _, illegal) = played(kind, 1_316_603, 0, 1);
        assert_eq!(illegal, 0, "{}", kind.name());
        assert_eq!(first, played(kind, 1_316_603, 0, 3).0, "{}", kind.name());
        assert_ne!(first, played(kind, 1_316_603, 1, 1).0, "{}", kind.name());
        assert_ne!(first, played(kind, 1_316_604, 0, 1).0, "{}", kind.name());
        assert_eq!(table(kind, 1_316_603, 0).unwrap().len(), OTHERS);
    }
}

#[test]
fn weak_players_act_about_as_often_as_people() {
    // Wide bands: a kind far outside them isn't a person of any sort.
    let bands = [(5.0, 30.0), (5.0, 40.0), (40.0, 85.0), (15.0, 60.0), (30.0, 75.0), (20.0, 60.0), (0.3, 25.0)];
    for kind in Kind::ALL {
        let mut all = Counts::default();
        (0..30).for_each(|t| all.merge(&played(kind, 1_316_605, t, 0).1));
        for (x, (low, high)) in all.percent().into_iter().zip(bands) {
            assert!((low..=high).contains(&x), "{}: {:?}", kind.name(), all.percent());
        }
    }
}

#[test]
fn formula_players_are_all_different_and_none_is_a_held_out_bot() {
    let mut rng = Rng::new(7);
    let drawn: Vec<Style> = (0..2000).map(|_| formula(&mut rng)).collect();
    for name in HELD_OUT.iter().filter(|n| **n != "wildcard" && **n != "switcher") {
        assert!(!drawn.contains(&SimBot::named(name).unwrap().style()));
    }
    let some: HashSet<String> = drawn.iter().map(|s| format!("{s:?}")).collect();
    assert_eq!(some.len(), drawn.len());
    // How often they play, raise and raise again keeps its order: nobody raises more than they play.
    assert!(drawn.iter().all(|s| s.numbers[0] > s.numbers[1] && s.numbers[1] > s.numbers[2]));
}

#[test]
fn hands_are_read_the_way_people_read_them() {
    let kind = |hole: &str, board: &str| {
        let hole = cards(hole);
        kind_of_hand([hole[0], hole[1]], &cards(board))
    };
    assert_eq!(kind("7c2d", "KsTh5c"), 0);
    assert_eq!(kind("Ac3d", "KsTh5c"), 6);
    assert_eq!(kind("QcJd", "9s4h2c"), 3);
    assert_eq!(kind("5c4d", "KsTh5h"), 9);
    assert_eq!(kind("Tc4d", "KsTh5h"), 12);
    assert_eq!(kind("Kc4d", "KsTh5h"), 15);
    assert_eq!(kind("KcQd", "KsTh5h"), 18);
    assert_eq!(kind("AcAd", "KsTh5h"), 18);
    assert_eq!(kind("KcTd", "KsTh5h"), 21);
    assert_eq!(kind("5c5d", "KsTh5h"), 22);
    assert_eq!(kind("AhQh", "KhTh5h"), 23);
    assert_eq!(kind("KcTd", "KsThKh"), 24);
    assert_eq!(kind("7c2d", "KsKhKcThTd"), 0);
    assert_eq!(kind("Ah2h", "KhTh5c"), 8);
    let d = |hole: &str, board: &str| {
        let hole = cards(hole);
        draw([hole[0], hole[1]], &cards(board))
    };
    assert_eq!(d("9c8d", "7s6h2c"), 2);
    assert_eq!(d("9c8d", "6s5h2c"), 1);
    assert_eq!(d("9c8d", "7s6h2cKdKs"), 0);
}

#[test]
fn every_situation_has_its_row() {
    let mut rows = HashSet::new();
    (0..PRE).for_each(|c| (0..STARTS).for_each(|k| assert!(rows.insert(row(c, k)))));
    (PRE..PRE + POST).for_each(|c| (0..KINDS).for_each(|k| assert!(rows.insert(row(c, k)))));
    assert_eq!(rows.len(), ROWS);
    assert_eq!(rows.iter().max(), Some(&(ROWS - 1)));
    // The first to act before the flop, nobody in: the early seats' first situation.
    let config = Config::new(&[10_000; 6], 50, 100, 0, 0).unwrap();
    let state = State::from_seed(&config, 1);
    let seat = state.current_player().unwrap();
    assert_eq!(cell(&View::new(&state, seat, 0)), 9);
}

#[test]
fn an_unknown_seed_makes_no_table() {
    assert!(table(Kind::Learned, 1, 0).is_err());
    let names: Vec<String> = table(Kind::Amateur, 1_316_603, 4).unwrap().iter().map(Agent::name).map(String::from).collect();
    assert_eq!(names[2], "amateur:1316603/4#2");
}

#[test]
fn a_command_says_what_everybody_sits_down_with() {
    use arena::Stacks;
    use exam::tables::stacks;
    assert_eq!(stacks(None), Ok(Stacks::Equal));
    assert_eq!(stacks(Some("50")), Ok(Stacks::Seats(vec![5_000; 6])));
    assert_eq!(stacks(Some("drawn:20,100")), Ok(Stacks::Drawn(vec![2_000, 10_000])));
    assert!(stacks(Some("deep")).is_err());
}
