//! `pays=PRICE`: the council may act only against players who have paid for it, in hands with shown cards.

use std::collections::HashMap;
use std::sync::{Arc, Mutex};

use arena::{play_sessions, Agent, SessionConfig, SessionSeen};
use council::account::paid;
use council::agent::{agent, heard, Council, Known, Named, Trial};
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

/// Kept apart, the price makes the same account as long as the same number of councils is possible, and more of it is left once there are fewer.
#[test]
fn the_price_kept_apart_is_the_same_account_as_long_as_nobody_is_ruled_out() {
    let library = council("toy?kinds=T");
    let new = || Notes::new(library.library()).with_credit(5.0);
    for debts in [false, true] {
        let (mut usual, mut apart) = (new(), new());
        for hand in 0..400u32 {
            // gifts and bad luck, as a book would have them
            let gave = if hand % 3 == 0 { ((hand * 7919) % 41) as f64 / 4.0 - 4.5 } else { 0.0 };
            let price = if usual.covers(0.5) { 0.1 } else { 0.0 };
            assert_eq!(price > 0.0, apart.left(5.0) + 1e-9 >= 0.5, "hand {hand}");
            if debts { usual.settle_with_debts(5.0 * price, gave) } else { usual.settle(5.0 * price, gave) }
            apart.settle_apart(price, gave, 5.0, debts);
            assert!((usual.paid() - apart.left(5.0)).abs() < 1e-6, "hand {hand}: {} and {}", usual.paid(), apart.left(5.0));
        }
        // kept with the notes
        let line = apart.line();
        let again = Notes::of_line(&line, library.library()).expect("a line");
        assert_eq!((again.left(3.0), again.line()), (apart.left(3.0), line));
        assert!(apart.left(1.0) > apart.left(5.0) + 1.0);
    }
    // three of the five are ruled out: the account is worth more, and is used up at that count. Then one of them may be a council after all: what is
    // missing isn't forgiven, neither by a hand without a gift nor by bad luck
    let mut notes = new();
    (0..25).for_each(|_| notes.settle_apart(0.1, 0.0, 2.0, false));
    assert!((notes.left(2.0) - 0.0).abs() < 1e-9 && (notes.left(3.0) + 2.5).abs() < 1e-9);
    notes.settle_apart(0.0, 0.0, 3.0, false);
    notes.settle_apart(0.0, -4.0, 3.0, false);
    assert!((notes.left(3.0) + 2.5).abs() < 1e-9);
    notes.settle_apart(0.0, 3.0, 3.0, false);
    assert!((notes.left(3.0) - 0.5).abs() < 1e-9);
    // for whom the table pays half, bad luck counts until the account holds half of what was used, and not only until it holds all of it
    let mut notes = new();
    (0..60).for_each(|_| notes.settle_apart(0.1, 0.0, 0.5, false));
    assert!((notes.left(1.0) + 1.0).abs() < 1e-9);
    notes.settle_apart(0.0, -1.5, 0.5, false);
    assert!((notes.left(1.0) + 2.5).abs() < 1e-9);
    notes.settle_apart(0.0, -1.5, 0.5, false);
    assert!((notes.left(1.0) + 3.0).abs() < 1e-9);
}

/// Which of five players a council on the test file with these words is open against, and at what price: each surely unlike us or not, what it gave and
/// how much price was used on it.
fn at_table(words: &str, players: [(bool, f64, f64); 5]) -> [Option<f64>; 6] {
    let council = council(words);
    let notes = players.map(|(unlike, paid, used)| {
        let file = if unlike { -30.0 } else { 30.0 };
        let models = council.library().iter().flatten().map(|_| " 0.0").collect::<String>();
        council.recall(&format!("0.0 {file:?}{models} {paid:?} used={used:?}"), 0).expect("a line")
    });
    let known: Known = std::array::from_fn(|seat| seat.checked_sub(1).map(|k| &notes[k]));
    council.open_against(6, 0, &known)
}

/// A player pays once for everybody who can still be a council, and what was used before is counted anew when that number changes.
#[test]
fn what_was_used_counts_by_who_can_still_be_a_council() {
    let words = "toy?salt=9&kinds=T&pays=0.5&counts=now";
    let open = |unlike: usize, paid: f64, used: f64| at_table(words, std::array::from_fn(|k| (k < unlike, paid, used)));
    // the first is surely unlike us, the other four may be councils: five share
    assert_eq!(open(1, 5.0, 0.5), [None, Some(2.5), None, None, None, None]);
    assert_eq!(open(1, 4.9, 0.5), [None; 6]);
    // of five players all are unlike us: the same account is worth more
    assert_eq!(open(5, 1.0, 0.5), [None, Some(0.5), Some(0.5), Some(0.5), Some(0.5), Some(0.5)]);
    assert_eq!(open(5, 0.9, 0.5), [None; 6]);
    assert_eq!(open(4, 2.0, 0.5), [None, Some(1.0), Some(1.0), Some(1.0), Some(1.0), None]);
}

/// With `own=` the table pays for somebody whose account is empty, but only where nobody else can be a council, only as far as it has something left, and
/// only for somebody who paid that part.
#[test]
fn the_table_pays_only_where_we_are_the_only_council() {
    let words = "toy?salt=9&kinds=T&pays=1&counts=now&own=0.5";
    let rich = (true, 9.0, 1.0);
    let who = |players| at_table(words, players).map(|x| x.is_some());
    // two whose own account is empty: used 3, gave 2 (half of 4) and 1.9 (less than half)
    let empty = [(true, 2.0, 3.0), (true, 1.9, 3.0)];
    assert_eq!(who([rich, empty[0], rich, empty[1], rich]), [false, true, true, true, false, true]);
    // one of the others may be a council: everybody pays alone, and for two
    assert_eq!(who([rich, empty[0], rich, empty[1], (false, 9.0, 1.0)]), [false, true, false, true, false, false]);
    // the accounts hold 0, -1, 5, -1 and 0, so the table has 3. One goes to the player who pays alone, and the two who owe get the other two; the two who
    // never gave anything get nothing
    let (owes, none) = ((true, 3.0, 4.0), (true, 0.0, 0.0));
    assert_eq!(who([none, owes, (true, 6.0, 1.0), owes, none]), [false, false, true, true, true, false]);
    // with 1 less there is enough for one of the two: of two accounts as full the next one clockwise from us
    assert_eq!(who([none, owes, (true, 6.0, 2.0), owes, none]), [false, false, true, true, false, false]);
    // the fuller account comes first
    assert_eq!(who([none, owes, (true, 6.0, 2.0), (true, 3.0, 3.9), none]), [false, false, false, true, true, false]);
    // without the word nobody pays for another
    let alone = |players| at_table("toy?salt=9&kinds=T&pays=1&counts=now", players).map(|x| x.is_some());
    assert_eq!(alone([rich, empty[0], rich, empty[1], rich]), [false, true, false, true, false, true]);
}

/// At a table where every other player may be a council the word changes no move.
#[test]
fn counting_by_now_plays_the_same_among_councils() {
    let words = "toy?salt=9&gate=off&pays=0.06&credit=1";
    for own in ["", "&own=0"] {
        let (_, usual) = play(file(), words, 40, 4);
        assert_eq!(play(file(), &format!("{words}&counts=now{own}"), 40, 4).1, usual);
    }
    assert_eq!(play(caller(), &format!("{words}&counts=then"), 40, 4), play(caller(), words, 40, 4));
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
