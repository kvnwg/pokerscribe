//! `bold=PAYS:FROM:WAY+...`: against players whose accounts are fuller the council plays braver ways, each at its own price out of the same account
//! (`docs/research/runs/council/bold/README.md`).

use std::collections::HashMap;
use std::sync::{Arc, Mutex};

use arena::{play_sessions, Agent, SessionConfig, SessionSeen};
use council::agent::{heard, Bold, Bravery, Council, Known, Named, Trial, BOLD};
use council::notes::Notes;
use nlhe::Action;

#[path = "common/toy.rs"]
mod toy;

impl council::File for toy::Toy {}

fn council(options: &str) -> Arc<Council> {
    let (trial, options) = Trial::split(options).expect("options");
    Arc::new(Council::new(Arc::new(toy::Toy), Named::parse(&options).expect("options").options).on_trial(trial))
}

/// By session and hand, what the first council has on the player's account, and every move that was made.
type Told = (HashMap<(u64, u32), f64>, HashMap<(u64, u64), Vec<Action>>);

/// Sessions of somebody who calls everything, and so pays, with five councils.
fn play(others: &str) -> Told {
    let accounts: Arc<Mutex<HashMap<(u64, u32), f64>>> = Arc::default();
    let write = Arc::clone(&accounts);
    let listener = move |session: u64, hands: u32, me: u32, notes: &HashMap<u32, Notes>| {
        if let (1, Some(notes)) = (me, notes.get(&0)) {
            write.lock().expect("no thread has died").insert((session, hands), notes.paid());
        }
    };
    let councils = heard("council", council(others), Some(Arc::new(listener)));
    let config = SessionConfig { hands: 40, threads: 4, ..SessionConfig::new(1_317_111, 2) };
    let moves: Mutex<HashMap<(u64, u64), Vec<Action>>> = Mutex::default();
    let seen = |x: SessionSeen<'_>| {
        let made = x.hand.state.history().iter().map(|m| m.action).collect();
        moves.lock().expect("no thread has died").insert((x.session, x.number), made);
    };
    let caller = Agent::new("caller", || arena::bots::builtin("call").expect("a bot").player());
    play_sessions(&config, &[caller], &|_| vec![councils.clone(); 5], &seen).expect("a table");
    let accounts = std::mem::take(&mut *accounts.lock().expect("no thread has died"));
    (accounts, moves.into_inner().expect("no thread has died"))
}

#[test]
fn the_word_is_read_with_its_rules() {
    let trial = |options: &str| Named::parse(options).map(|x| x.trial);
    let ways = |some: &[Bold]| Ok(Trial { bold: std::array::from_fn(|k| some.get(k).copied()), ..Trial::default() });
    let agreed = Bold { pays: 0.19, from: 3.0, way: Bravery::Agreed };
    let free = Bold { pays: 0.5, from: 6.0, way: Bravery::Free };
    assert_eq!(trial("file?salt=1&pays=0.06&bold=0.19:3:agreed"), ways(&[agreed]));
    assert_eq!(trial("file?salt=1&pays=0.06&bold=0.19:3:agreed+0.5:6:free"), ways(&[agreed, free]));
    let five = ["0.1:0:agreed"; BOLD + 1].join("+");
    for wrong in [
        "salt=1&bold=0.19:3:agreed",                       // no account
        "salt=1&pays=0.2&bold=0.19:3:agreed",              // cheaper than the usual way
        "pays=0.06&bold=0.19:3:agreed",                    // not a fixed council
        "salt=1&pays=0.06&bold=0.19:3",                    // which way?
        "salt=1&pays=0.06&bold=0.19:3:brave",              // no such way
        "salt=1&pays=0.06&bold=0.19:-1:agreed",            // less than nothing
        "salt=1&pays=0.06&bold=0:3:agreed",                // for nothing
        "salt=1&pays=0.06&bold=0.5:6:free+0.19:3:agreed",  // the dearer one first
        "salt=1&pays=0.06&bold=0.19:9:agreed+0.5:3:free",  // the dearer one from less
        "salt=1&pays=0.06&counts=now&own=0.5&bold=0.19:3:agreed",
        &format!("salt=1&pays=0.06&bold={five}"),
    ] {
        assert!(trial(&format!("file?{wrong}")).is_err(), "{wrong}");
    }
}

/// A way that no account ever covers changes nothing: neither a move nor an account.
#[test]
fn a_way_nobody_can_pay_for_is_never_used() {
    let usual = play("toy?salt=9&gate=off&pays=0.06");
    assert_eq!(usual, play("toy?salt=9&gate=off&pays=0.06&bold=0.19:1000000:free"));
    assert!(usual.0.values().any(|x| *x > 0.5), "the player pays");
}

/// A way at the usual price that needs no more in the account is used in every open hand, so the council is the one that always plays that way.
#[test]
fn a_way_at_the_usual_price_is_the_council_that_always_plays_it() {
    let usual = play("toy?salt=9&gate=off&pays=0.06");
    for (way, words) in [("agreed", "agree=off&bluffs=agree"), ("average", "agree=off"), ("plain", "agree=off&margin=0"), ("free", "agree=off&margin=0&hedge=0")] {
        let bold = play(&format!("toy?salt=9&gate=off&pays=0.06&bold=0.06:0:{way}"));
        assert_eq!(bold, play(&format!("toy?salt=9&gate=off&pays=0.06&{words}")), "{way}");
        assert_ne!(bold.1, usual.1, "{way} plays other moves than the usual council");
    }
}

/// The price follows the account: the dear one only above its floor, the usual one below it, and the dearest that is covered of several.
#[test]
fn a_hand_is_charged_by_the_dearest_way_that_the_account_covers() {
    let council = council("toy?salt=9&gate=off&shared=off&pays=0.06&bold=0.2:3:agreed+0.5:6:free");
    let price = |paid: f64| {
        let mut notes = Notes::new(council.library());
        notes.settle(0.0, paid);
        let known: Known = std::array::from_fn(|p| (p > 0).then_some(&notes));
        council.open_against(6, 0, &known)
    };
    for (paid, costs) in [(0.05, None), (0.06, Some(0.06)), (3.19, Some(0.06)), (3.2, Some(0.2)), (6.49, Some(0.2)), (6.5, Some(0.5)), (90.0, Some(0.5))] {
        let told = price(paid);
        assert_eq!(told[0], None);
        assert!(told[1..].iter().all(|x| *x == costs), "{paid}: {told:?}");
    }
}

/// With councils beside it a hand costs so many times as much, and so does the floor: five who may share an account need five times as much in it.
#[test]
fn who_may_share_an_account_needs_more_in_it() {
    let council = council("toy?salt=9&gate=off&pays=0.06&bold=0.2:3:agreed");
    let mut notes = Notes::new(council.library());
    notes.settle(0.0, 15.9);
    // Nobody is surely unlike us by these notes, so all five others may be councils beside us: four who share what one gives, and we.
    let known: Known = std::array::from_fn(|p| (p > 0).then_some(&notes));
    assert!(council.open_against(6, 0, &known)[1..].iter().all(|x| x.is_some_and(|x| (x - 0.3).abs() < 1e-12)));
    let mut notes = Notes::new(council.library());
    notes.settle(0.0, 16.0);
    let known: Known = std::array::from_fn(|p| (p > 0).then_some(&notes));
    assert!(council.open_against(6, 0, &known)[1..].iter().all(|x| x.is_some_and(|x| (x - 1.0).abs() < 1e-12)));
}
