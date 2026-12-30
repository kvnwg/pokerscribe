//! The council at tables with empty chairs (`docs/research/runs/empty_chair/README.md`): it must not take them for players who could be one of ours, must not
//! wait for their hands, and must share a player's account by the number of those who are really there.

use std::collections::HashMap;
use std::sync::{Arc, Mutex};

use arena::{filled, play_sessions, Agent, SessionConfig, SessionSeen};
use council::agent::{agent, heard, Council, Known, Named, Trial};
use council::notes::Notes;
use council::second;
use nlhe::{Chairs, Config};

#[path = "common/toy.rs"]
mod toy;

impl council::File for toy::Toy {}

/// Our best bot's council.
const BEST: &str = "toy?kinds=GTD&notes=on&gate=on&hedge=0.3&salt=1&home=seat&pays=0.06&credit=7.5";

fn council(options: &str) -> Arc<Council> {
    let (trial, options) = Trial::split(options).expect("options");
    Arc::new(Council::new(Arc::new(toy::Toy), Named::parse(&options).expect("options").options).on_trial(trial))
}

fn caller() -> Agent {
    Agent::new("caller", || arena::bots::builtin("call").expect("a bot").player())
}

/// By session and hand, what the council `me` has on each other player's account; and the hands in which it was open.
type Told = (HashMap<(u64, u32), Vec<(u32, f64)>>, usize);

/// Sessions of a council, `filled` or not, with these others.
fn play(council: &Arc<Council>, chairs: Option<usize>, others: &[Agent], hands: u32) -> Told {
    let accounts: Arc<Mutex<HashMap<(u64, u32), Vec<(u32, f64)>>>> = Arc::default();
    let write = Arc::clone(&accounts);
    let listener = move |session: u64, hands: u32, me: u32, notes: &HashMap<u32, Notes>| {
        assert_eq!(me, 0);
        let mut all: Vec<(u32, f64)> = notes.iter().map(|(&id, x)| (id, x.paid())).collect();
        all.sort_by_key(|x| x.0);
        write.lock().expect("no thread has died").insert((session, hands), all);
    };
    let mut arm = heard("council", council.clone(), Some(Arc::new(listener)));
    if let Some(chairs) = chairs {
        arm = filled(arm, chairs);
    }
    let open = Mutex::new(0);
    let config = SessionConfig { hands, threads: 4, ..SessionConfig::new(1_320_911, 3) };
    let seen = |_: SessionSeen<'_>| *open.lock().expect("no thread has died") += second::take(0).expect("a council with notes").open as usize;
    let rows = play_sessions(&config, &[arm], &|_| others.to_vec(), &seen).expect("a table");
    assert!(rows.iter().all(|r| r.illegal == [0]));
    let accounts = std::mem::take(&mut *accounts.lock().expect("no thread has died"));
    (accounts, open.into_inner().expect("no thread has died"))
}

/// Notes of every sort: on somebody who is surely unlike us, on somebody who may be one of us, with a full account and with an empty one.
fn some_notes(council: &Arc<Council>) -> Vec<Option<Notes>> {
    let told: Arc<Mutex<Option<Notes>>> = Arc::default();
    let write = Arc::clone(&told);
    let listener = move |_: u64, _: u32, _: u32, notes: &HashMap<u32, Notes>| *write.lock().expect("no thread has died") = notes.get(&1).cloned();
    let arm = heard("council", council.clone(), Some(Arc::new(listener)));
    let config = SessionConfig { hands: 60, threads: 1, ..SessionConfig::new(1_320_912, 1) };
    play_sessions(&config, &[arm], &|_| vec![caller(); 5], &|_| {}).expect("a table");
    let sure = told.lock().expect("no thread has died").clone().expect("notes on the caller");
    assert!(council.sureness(Some(&sure)) > 4.0, "somebody who calls everything is unlike us");
    let with = |notes: &Notes, paid: f64| {
        let mut notes = notes.clone();
        notes.settle(notes.paid(), paid);
        Some(notes)
    };
    let new = Notes::new(council.library());
    vec![None, with(&new, 0.0), with(&new, 0.2), with(&new, 30.0), with(&sure, 0.0), with(&sure, 0.07), with(&sure, 0.2), with(&sure, 9.0), with(&sure, 60.0)]
}

/// Whatever is known of the players who are there, the council's prices, what it is open against and whose account pays for a guest are at a table with empty
/// chairs what they are at the small table. (`None` in an empty chair would be somebody unknown, who may be one of ours: then the prices are others.)
#[test]
fn an_account_is_shared_by_those_who_are_there() {
    let (mut open, mut wrong, mut guests) = (0, 0, 0);
    for options in ["", "&counts=now&own=0.5", "&counts=now&copies=2&lent=1", "&bold=0.19:1:agreed", "&guests=0.12:2"] {
        let council = council(&format!("{BEST}{options}"));
        let (notes, nobody) = (some_notes(&council), Notes::on_nobody(council.library()));
        for players in 3..=5 {
            let config = Config::new(&vec![100; players], 1, 2, 0, 0).expect("a table");
            let at = Chairs::new(&config, 6).expect("a chair is empty");
            for number in 0..notes.len().pow(players as u32 - 1) {
                // With five players only some of the 6,561 tables.
                if players == 5 && number % 7 != 0 {
                    continue;
                }
                for us in 0..if players == 3 { 3 } else { 1 } {
                    let of = |seat: usize| {
                        let place = (seat + players - us) % players;
                        (place > 0).then(|| notes[number / notes.len().pow(place as u32 - 1) % notes.len()].as_ref()).flatten()
                    };
                    let small: Known = std::array::from_fn(|seat| (seat < players).then(|| of(seat)).flatten());
                    let laid: Known = std::array::from_fn(|chair| at.seat(chair).map_or(Some(&nobody), of));
                    let unknown: Known = std::array::from_fn(|chair| at.seat(chair).and_then(of));
                    let (a, b) = (council.open_against(players, us, &small), council.open_against(6, at.at(us), &laid));
                    let c = council.open_against(6, at.at(us), &unknown);
                    for chair in 0..6 {
                        assert_eq!(b[chair], at.seat(chair).and_then(|seat| a[seat]), "{options}, {players} players, table {number}, chair {chair}");
                    }
                    let of_guests = council.guests_cost(6, at.at(us), &laid);
                    assert_eq!(of_guests, council.guests_cost(players, us, &small).map(|(seat, price)| (at.at(seat), price)), "{options}, {players} players, table {number}");
                    open += b.iter().flatten().count();
                    wrong += (b != c) as usize;
                    guests += of_guests.is_some() as usize;
                }
            }
        }
    }
    println!("{open} open accounts, {guests} tables with a guest, {wrong} tables that would be wrong with somebody unknown in the empty chairs");
    assert!(open > 1_000 && wrong > 1_000 && guests > 50, "{open} {wrong} {guests}");
}

/// Two who call everything and nobody else: the council knows after some hands that no council is there, and a hand costs the usual price once. If it took the
/// three empty chairs for players who may be ours, each hand would cost four times as much.
#[test]
fn an_empty_chair_is_nobody_who_could_be_ours() {
    for others in 2..=4 {
        let council = council(BEST);
        let (accounts, open) = play(&council, Some(6), &vec![caller(); others], 120);
        assert!(open > 100, "{open} open hands of 360 with {others} others");
        let mut costs = 0;
        for session in 0..3 {
            for hand in 60..120 {
                let (before, after) = (&accounts[&(session, hand)], &accounts[&(session, hand + 1)]);
                assert_eq!(before.iter().map(|x| x.0).collect::<Vec<_>>(), (1..=others as u32).collect::<Vec<_>>(), "it keeps an account of everybody who is there and of nobody else");
                // Where a player showed no hand the account changes by the price alone.
                for (a, b) in before.iter().zip(after) {
                    let gone = a.1 - b.1;
                    if (gone - 0.06).abs() < 1e-9 {
                        costs += 1;
                    }
                    for many in 2..=6 {
                        assert!((gone - 0.06 * many as f64).abs() > 1e-9, "a hand cost {many} times the price with {others} others");
                    }
                }
            }
        }
        assert!(costs > 20, "{costs} hands at the usual price with {others} others");
    }
}

/// The council is open with empty chairs as soon as at the small table, where nobody else could be waited for, and at a table of six where the others call too.
#[test]
fn it_does_not_wait_for_the_hands_of_an_empty_chair() {
    let council = council(BEST);
    for others in 2..=4 {
        let two = vec![caller(); others];
        let (with, small) = (play(&council, Some(6), &two, 80), play(&council, None, &two, 80));
        println!("{others} others: open in {} of 240 hands with empty chairs, in {} at the small table", with.1, small.1);
        assert!(with.1 > 80 && with.1.abs_diff(small.1) <= 24, "{} and {}", with.1, small.1);
    }
}

/// At a full table nothing of this is touched.
#[test]
fn at_six_it_is_the_same_council() {
    let council = council(BEST);
    let five = [caller(), caller(), caller(), agent("file", self::council("toy?kinds=none&notes=off&gate=off")), caller()];
    assert_eq!(play(&council, Some(6), &five, 60), play(&council, None, &five, 60));
}
