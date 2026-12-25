//! The tables: sealed seeds that stay shut, people who repeat, copies that go on like the original,
//! players who play legally and about as often as people do. Nothing here plays a sealed seed.

use std::sync::Mutex;

use arena::{play_sessions, Agent, Player, SessionConfig, SessionSeen, View};
use folk::habits::{count, figure, Halves, HABITS};
use folk::net::Net;
use folk::tables::{persons, OTHERS};
use folk::{table, Person, Range};
use nlhe::{Config, EvalRanker, State};

const SEED: u64 = 1_317_842;

/// Every hand of a table with six of the folk, move by move, and what each did.
fn played(seed: u64, number: u64, hands: u32, threads: usize) -> (Vec<String>, Vec<Halves>, u64) {
    let mut six: Vec<Agent> = persons(seed, number, OTHERS + 1).unwrap().into_iter().map(|p| Agent::of("folk", p)).collect();
    let last = six.pop().unwrap();
    let config = SessionConfig { hands, threads, ..SessionConfig::new(seed, 3) };
    let seen = Mutex::new((Vec::new(), vec![Halves::default(); 6]));
    let rows = play_sessions(&config, &[last], &|_| six.clone(), &|s: SessionSeen<'_>| {
        let mut seen = seen.lock().unwrap();
        for (seat, &id) in s.ids.iter().enumerate() {
            count(&s.hand.state, seat, s.hand.payouts[seat] > 0, &mut seen.1[id as usize][s.number as usize % 2]);
        }
        seen.0.push(format!("{} {:03} {:?}", s.session, s.number, s.hand.state.history()));
    })
    .unwrap();
    let (mut lines, counts) = seen.into_inner().unwrap();
    lines.sort();
    (lines, counts, rows.iter().flat_map(|r| &r.illegal).sum())
}

#[test]
fn the_ranges_are_the_registered_ones() {
    let register = concat!(env!("CARGO_MANIFEST_DIR"), "/../../../docs/research/seeds.json");
    let register: serde_json::Value = serde_json::from_str(&std::fs::read_to_string(register).unwrap()).unwrap();
    for (range, name) in [(Range::Tuning, "weak-kind-folk"), (Range::Sealed, "weak-kind-folk-sealed")] {
        let entry = register["allocations"].as_array().unwrap().iter().find(|e| e["name"] == name).unwrap();
        assert_eq!(range.seeds(), entry["seeds"][0].as_u64().unwrap()..=entry["seeds"][1].as_u64().unwrap());
        range.seeds().for_each(|s| assert_eq!(Range::of(s).unwrap(), range));
    }
    assert!(Range::of(1_317_840).is_err() && Range::of(1_317_881).is_err());
}

#[test]
fn sealed_seeds_stay_shut() {
    for seed in Range::Sealed.seeds() {
        assert!(table(seed, 0).err().unwrap().contains("sealed"));
        assert!(persons(seed, 0, 6).is_err());
    }
    assert!(folk::open_sealed("  ").is_err());
    assert!(table(1_317_861, 0).is_err(), "an empty reason opens nothing");
    assert!(table(1, 0).is_err());
}

#[test]
fn the_files_are_whole_and_nobody_is_in_them_alone() {
    let (tuning, sealed) = (include_bytes!("../data/folk-tuning.bin"), include_bytes!("../data/folk-sealed.bin"));
    assert!(tuning.len() + sealed.len() < 2_000_000);
    let nets = [Net::from_bytes(tuning).unwrap(), Net::from_bytes(sealed).unwrap()];
    assert!(nets[0] != nets[1]);
    for net in &nets {
        assert!(net.solid() > 0.0 && net.solid() <= 0.25);
        // More than a thousand people stand behind each file, at least fifty behind every curve.
        assert!(net.curves().iter().all(|&n| (1..=8).contains(&n)), "{:?}", net.curves());
    }
    assert!(Net::from_bytes(&tuning[..tuning.len() - 1]).is_err());
    assert!(Net::from_bytes(b"something else").is_err());
}

#[test]
fn a_table_repeats_and_no_two_are_the_same() {
    let (first, _, illegal) = played(SEED, 0, 60, 1);
    assert_eq!(illegal, 0);
    assert_eq!(first, played(SEED, 0, 60, 3).0);
    assert_ne!(first, played(SEED, 1, 60, 1).0);
    assert_ne!(first, played(SEED - 1, 0, 60, 1).0);
    let names: Vec<String> = table(SEED, 7).unwrap().iter().map(|a| a.name().to_string()).collect();
    assert_eq!(names.len(), OTHERS);
    assert_eq!(names[2], "folk:1317842/7#2");
}

/// Plays hands `from..to` with these players on fixed cards and dice, and lists the moves. After
/// `stop` moves of the last hand it hands the players over to `copy`.
fn hands(players: &mut Vec<Person>, from: u64, to: u64, stop: usize, copy: &mut dyn FnMut(&[Person]) -> Option<Vec<Person>>) -> String {
    let config = Config::new(&[10_000; 6], 50, 100, 0, 0).unwrap();
    let mut out = String::new();
    for h in from..to {
        let mut state = State::from_seed(&config, 900 + h);
        while let Some(seat) = state.current_player() {
            if h + 1 == to && state.history().len() == stop {
                if let Some(c) = copy(players) {
                    *players = c;
                }
            }
            let action = players[seat].act(&View::new(&state, seat, 77 * h + seat as u64));
            state.apply(action).unwrap();
        }
        let paid = state.payouts(&EvalRanker).unwrap();
        for (seat, p) in players.iter_mut().enumerate() {
            // The arena gives the result with the view; here the seat's own chips say the same.
            let _ = paid[seat];
            p.end_hand(&View::new(&state, seat, 0));
        }
        out += &format!("{:?}\n", state.history());
    }
    out
}

#[test]
fn a_copy_taken_in_the_middle_goes_on_like_the_original() {
    for stop in [1, 4, 7] {
        let mut a = persons(SEED, 3, 6).unwrap();
        let mut b = a.clone();
        let one = hands(&mut a, 0, 30, usize::MAX, &mut |_| None);
        let two = hands(&mut b, 0, 30, stop, &mut |p| Some(p.to_vec()));
        assert_eq!(one, two);
    }
}

#[test]
fn they_play_about_as_often_as_people() {
    let mut all: Vec<(f64, Halves)> = Vec::new();
    for t in 0..60 {
        all.extend(played(SEED, 10 + t, 60, 0).1.into_iter().map(|h| (1.0, h)));
    }
    let mean: Vec<f64> = (0..HABITS).map(|i| figure(&all, i, 1).mean).collect();
    // Real people, README.md: 37%, 14%, 22%, 5%, 41%, 35%, 65%, 39%, 42%, 51%, 45%, 54%, 10%, 30%, 48%.
    let real = [0.37, 0.14, 0.22, 0.05, 0.41, 0.35, 0.65, 0.39, 0.42, 0.51, 0.45, 0.54, 0.10, 0.30, 0.48];
    for (i, (m, r)) in mean.iter().zip(real).enumerate() {
        assert!((m - r).abs() < 0.05 + 0.2 * r, "{}: {m:.3}, people {r}", folk::habits::NAMES[i]);
    }
}
