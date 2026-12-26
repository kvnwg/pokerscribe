//! The tables: sealed seeds that stay shut, people who repeat, copies that go on like the original,
//! players who play legally and about as often as people do. Nothing here plays a sealed seed.

use std::sync::Mutex;

use arena::{play_sessions, Agent, Player, SessionConfig, SessionSeen, View};
use folk::habits::{count, figure, Halves, HABITS};
use folk::net::Net;
use folk::tables::{persons, OTHERS};
use folk::{table, Person, Range};
use nlhe::Action;

const SEED: u64 = 1_317_842;

const MOVES: u64 = 0x7068_543d_6f20_1b9f;

/// Every hand of a table with six of the folk, move by move, and what each did.
fn played(seed: u64, number: u64, hands: u32, threads: usize) -> (Vec<String>, Vec<Halves>, u64) {
    seated(persons(seed, number, OTHERS + 1).unwrap().into_iter().map(|p| Agent::of("folk", p)).collect(), seed, hands, threads)
}

/// The same with these six players.
fn seated(mut six: Vec<Agent>, seed: u64, hands: u32, threads: usize) -> (Vec<String>, Vec<Halves>, u64) {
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
        assert!((1..=8).contains(&net.curves()), "{:?}", net.curves());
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

/// Somebody who is swapped for a copy of themselves at every other move.
#[derive(Clone)]
struct Swapped(Person, bool);

impl Player for Swapped {
    fn begin_session(&mut self, session: u64) {
        self.0.begin_session(session);
    }
    fn act(&mut self, view: &View<'_>) -> Action {
        let mut copy = self.0.clone();
        let (one, two) = (self.0.act(view), copy.act(view));
        assert_eq!(one, two);
        self.1 = !self.1;
        if self.1 {
            self.0 = copy;
        }
        one
    }
    fn end_hand(&mut self, view: &View<'_>) {
        self.0.end_hand(view);
    }
}

#[test]
fn a_copy_taken_in_the_middle_goes_on_like_the_original() {
    let swapped = |p: Person| Agent::of("folk", Swapped(p, false));
    assert_eq!(played(SEED, 3, 200, 0).0, seated(persons(SEED, 3, 6).unwrap().into_iter().map(swapped).collect(), SEED, 200, 0).0);
}

/// The moves as one number. If this fails on one machine only, that machine adds up differently. If the files
/// or the player were changed, write the new number down.
#[test]
fn the_moves_are_the_same_on_every_machine() {
    let moves = played(SEED, 4, 200, 0).0.concat();
    let number = moves.bytes().fold(0xcbf2_9ce4_8422_2325u64, |h, b| (h ^ b as u64).wrapping_mul(0x100_0000_01b3));
    assert_eq!(number, MOVES, "{number:#x}");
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

/// [`Person::says`] is what [`Person::act`] draws from: before the flop and after it, with and without a bet to face.
#[test]
fn they_say_the_chances_they_play_by() {
    use nlhe::{Config, State};
    let (mut spots, mut bets) = (0, 0);
    for (number, mut person) in persons(SEED, 5, 4).unwrap().into_iter().enumerate() {
        let mut state = State::from_seed(&Config::new(&[10_000; 6], 50, 100, 0, 0).unwrap(), 900 + number as u64);
        // The hand goes on by the person's own moves, whoever's turn it is.
        for step in 0.. {
            let Some(seat) = state.current_player().filter(|_| step < 14) else { break };
            let said = person.says(&View::new(&state, seat, 0));
            assert!((said.iter().map(|x| x.1).sum::<f64>() - 1.0).abs() < 1e-9);
            const N: u64 = 6_000;
            let mut did: Vec<(Action, f64)> = vec![];
            for k in 0..N {
                let action = person.act(&View::new(&state, seat, arena::mix(77, k)));
                match did.iter_mut().find(|x| x.0 == action) {
                    Some(x) => x.1 += 1.0 / N as f64,
                    None => did.push((action, 1.0 / N as f64)),
                }
            }
            for (action, share) in &did {
                let p: f64 = said.iter().filter(|x| x.0 == *action).map(|x| x.1).sum();
                assert!((p - share).abs() < 5.0 * (p.max(1e-4) / N as f64).sqrt(), "{number} {step} {action:?}: says {p}, did {share}");
                bets += matches!(action, Action::RaiseTo(_)) as u32;
            }
            assert!(said.iter().filter(|x| x.1 > 0.01).all(|x| did.iter().any(|y| y.0 == x.0)));
            spots += 1;
            // So that somebody is left to go on with.
            let next = did.iter().filter(|x| x.0 != Action::Fold).max_by(|a, b| a.1.total_cmp(&b.1)).map_or(Action::Fold, |x| x.0);
            state.apply(next).unwrap();
        }
    }
    assert!(spots > 30 && bets > 50, "{spots} {bets}");
}
