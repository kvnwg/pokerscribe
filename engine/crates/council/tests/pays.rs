//! `pays=PRICE`: the council may act only against players who have paid for it, in hands with shown cards.

use std::collections::HashMap;
use std::sync::{Arc, Mutex};

use arena::{play_sessions, Agent, SessionConfig, SessionSeen};
use council::account::paid;
use council::agent::{agent, heard, Council, Named, Trial};
use council::notes::Notes;
use holed::{Hole, Holed};
use lbr::PublicState;
use nlhe::{Action, Config, State};

#[path = "common/holed.rs"]
mod holed;
#[path = "common/toy.rs"]
mod toy;

impl council::File for toy::Toy {}

fn council(options: &str) -> Arc<Council> {
    let (trial, options) = Trial::split(options).expect("options");
    Arc::new(Council::new(Arc::new(toy::Toy), Named::parse(&options).expect("options").options).on_trial(trial))
}

fn file() -> Agent {
    agent("file", council("toy?kinds=none&notes=off&gate=off"))
}

fn caller() -> Agent {
    Agent::new("caller", || arena::bots::builtin("call").expect("a bot").player())
}

/// Sessions of `who` with five councils: by session and hand, what the first council has on the player's account, and
/// every move that was made.
type Told = (HashMap<(u64, u32), f64>, HashMap<(u64, u64), Vec<Action>>);

fn play(who: Agent, others: &str, hands: u32, sessions: u64) -> Told {
    let accounts: Arc<Mutex<HashMap<(u64, u32), f64>>> = Arc::default();
    let write = Arc::clone(&accounts);
    let listener = move |session: u64, hands: u32, me: u32, notes: &HashMap<u32, Notes>| {
        if let (1, Some(notes)) = (me, notes.get(&0)) {
            write.lock().expect("no thread has died").insert((session, hands), notes.paid());
        }
    };
    let councils = heard("council", council(others), Some(Arc::new(listener)));
    let config = SessionConfig { hands, threads: 4, ..SessionConfig::new(1_317_111, sessions) };
    let moves: Mutex<HashMap<(u64, u64), Vec<Action>>> = Mutex::default();
    let seen = |x: SessionSeen<'_>| {
        let made = x.hand.state.history().iter().map(|m| m.action).collect();
        moves.lock().expect("no thread has died").insert((x.session, x.number), made);
    };
    play_sessions(&config, &[who], &|_| vec![councils.clone(); 5], &seen).expect("a table");
    let accounts = std::mem::take(&mut *accounts.lock().expect("no thread has died"));
    (accounts, moves.into_inner().expect("no thread has died"))
}

#[test]
fn the_account_never_goes_below_nothing_and_is_kept_with_the_notes() {
    let library = council("toy?kinds=T");
    let mut notes = Notes::new(library.library());
    assert!(!notes.covers(0.06));
    let without = notes.line();
    // cost, given away, what is left
    for (cost, gave, left) in [(0.0, 0.15, 0.15), (0.06, 0.0, 0.09), (0.06, 1.0, 1.03), (0.06, -0.5, 0.47), (0.06, -9.0, 0.0), (0.0, 0.7, 0.7)] {
        notes.settle(cost, gave);
        assert!((notes.paid() - left).abs() < 1e-12, "{} and {left}", notes.paid());
        assert_eq!(notes.covers(0.06), left >= 0.06);
    }
    // it comes last on the line, and a line without one is read too
    assert_eq!(notes.line(), format!("{without} 0.7"));
    for line in [without, notes.line()] {
        assert_eq!(Notes::of_line(&line, library.library()).expect("a line").line(), line);
    }
    assert!(Notes::of_line(&format!("{} 1.0", notes.line()), library.library()).is_err());
}

/// At a table of our own files nobody pays, so nothing but the file is played, even without the gate.
#[test]
fn who_plays_our_file_pays_nothing() {
    let (accounts, moves) = play(file(), "toy?salt=9&gate=off&pays=0.06", 40, 4);
    assert!(accounts.values().all(|&x| x == 0.0), "{accounts:?}");
    let (_, plain) = play(file(), "toy?kinds=none&notes=off&gate=on&salt=9", 40, 4);
    assert_eq!(moves, plain);
}

/// With `debts=on` what a player gains over our file is taken off in full, and an account can be below 0. The usual one is the same, stopped at 0.
#[test]
fn an_account_with_debts_forgets_nothing() {
    // a price nobody can pay, so that both councils play the file and see the same hands
    let (usual, _) = play(caller(), "toy?salt=9&gate=off&pays=100000", 40, 4);
    let (owes, _) = play(caller(), "toy?salt=9&gate=off&pays=100000&debts=on", 40, 4);
    let mut below = 0;
    for session in 0..4 {
        let (mut stopped, mut before) = (0.0f64, 0.0);
        for hand in 1..=40 {
            let now = owes[&(session, hand)];
            stopped = (stopped + now - before).max(0.0);
            before = now;
            assert!((usual[&(session, hand)] - stopped).abs() < 1e-9, "session {session}, hand {hand}");
            below += (now < 0.0) as u32;
        }
    }
    println!("{below} of 160 hands ended with an account below 0");
    assert!(below > 0);
}

/// Without the word nothing has changed, and a name may ask for it.
#[test]
fn a_name_may_ask_for_debts_and_is_the_same_without() {
    let same = play(caller(), "toy?salt=9&gate=off&pays=0.06&credit=1", 40, 4);
    assert_eq!(play(caller(), "toy?salt=9&gate=off&pays=0.06&credit=1&debts=off", 40, 4), same);
    assert_ne!(play(caller(), "toy?salt=9&gate=off&pays=0.06&credit=1&debts=on", 40, 4).0, same.0);
    let trial = |words: &str| Named::parse(words).map(|x| x.trial);
    assert_eq!(trial("file?salt=1&pays=0.15&agree=off&debts=on"), Ok(Trial { agree: false, debts: true, ..Trial::default() }));
    assert_eq!(trial("file?salt=1&pays=0.06&debts=off"), Ok(Trial::default()));
    assert!(["file?salt=1&debts=on", "file?pays=0.06&debts=on", "file?salt=1&pays=0.06&debts=1"].iter().all(|x| trial(x).is_err()));
}

/// Somebody who calls everything pays, and only then does the council play against them.
#[test]
fn the_council_waits_until_it_is_paid() {
    let (accounts, moves) = play(caller(), "toy?salt=9&gate=off&pays=0.06", 40, 4);
    let (_, plain) = play(caller(), "toy?kinds=none&notes=off&gate=on&salt=9", 40, 4);
    let (mut waited, mut played) = (0, 0);
    for (&(session, number), made) in &moves {
        // before hand 0 the account is empty, before hand n it is what the listener heard after n hands
        let before = accounts.get(&(session, number as u32)).copied().unwrap_or(0.0);
        if before < 0.06 {
            assert_eq!(made, &plain[&(session, number)], "session {session}, hand {number}");
            waited += 1;
        } else {
            played += (made != &plain[&(session, number)]) as u32;
        }
    }
    println!("{waited} hands before it was paid, {played} played otherwise after");
    assert!(waited >= 4 && played >= 4);
}

/// The same hand always books the same. Our own file books next to nothing: only for a move it makes less than once in
/// twenty times.
#[test]
fn a_book_repeats() {
    let ours = council("toy?kinds=none");
    // big blinds, hands that book something, hands: for the caller, and for our file
    let sums: Mutex<[(f64, u32, u32); 2]> = Mutex::default();
    let seen = |x: SessionSeen<'_>| {
        let s = &x.hand.state;
        for seat in (0..6).filter(|&p| s.active_mask().count_ones() >= 2 && !s.is_folded(p)) {
            let booked = paid(s, seat, ours.file(), 9);
            assert_eq!(booked, paid(s, seat, ours.file(), 9));
            let sum = &mut sums.lock().expect("no thread has died")[(x.ids[seat] != 0) as usize];
            *sum = (sum.0 + booked, sum.1 + (booked != 0.0) as u32, sum.2 + 1);
        }
    };
    let config = SessionConfig { hands: 20, threads: 4, ..SessionConfig::new(1_317_111, 4) };
    play_sessions(&config, &[caller()], &|_| vec![file(); 5], &seen).expect("a table");
    let [(gave, _, hands), (own, odd, all)] = sums.into_inner().expect("no thread has died");
    println!("the caller: {gave:.1} big blinds in {hands} hands; our file: {own:.1}, booked in {odd} of {all}");
    assert!(hands > 10 && gave > 1.0);
    assert!(odd * 10 < all && own.abs() < gave / 5.0);
}

/// Where our file has no stored answer for the cards that were turned up, the hand books nothing. Taken at its word, the
/// rule that plays there would book gifts and gains.
#[test]
fn a_gap_books_nothing() {
    for hole in [Hole::Unraised, Hole::SevenDeuce] {
        let of = |options: &str| Council::new(Arc::new(Holed(hole)), Named::parse(options).expect("options").options);
        let (told, untold) = (of("x?kinds=none"), of("x?kinds=none&quiet=off"));
        // hands that met the hole, how many of them the rule would book, hands elsewhere that book something
        let count: Mutex<[u32; 3]> = Mutex::default();
        let seen = |x: SessionSeen<'_>| {
            let s = &x.hand.state;
            for seat in (0..6).filter(|&p| s.active_mask().count_ones() >= 2 && !s.is_folded(p)) {
                let table = Config::new(s.starting_stacks(), s.small_blind(), s.big_blind(), s.ante(), s.button());
                let mut at = State::new(&table.expect("a table"), *s.deal()).expect("the same cards");
                let mut met = false;
                for m in s.history() {
                    met |= m.seat as usize == seat && hole.is_at(&PublicState::new(&at), s.hole_cards(seat));
                    at.apply(m.action).expect("a legal move");
                }
                let booked = paid(s, seat, told.file(), 9);
                let mut count = count.lock().expect("no thread has died");
                if met {
                    assert_eq!(booked, 0.0);
                    count[0] += 1;
                    count[1] += (paid(s, seat, untold.file(), 9) != 0.0) as u32;
                } else {
                    count[2] += (booked != 0.0) as u32;
                }
            }
        };
        let config = SessionConfig { hands: 100, threads: 4, ..SessionConfig::new(1_317_111, 4) };
        play_sessions(&config, &[caller()], &|_| vec![file(); 5], &seen).expect("a table");
        let [met, by_rule, elsewhere] = count.into_inner().expect("no thread has died");
        println!("{hole:?}: {met} shown hands met it, the rule would book {by_rule} of them; {elsewhere} others book something");
        assert!(met > 0 && by_rule > 0 && elsewhere > 0, "too little to say anything");
    }
}
