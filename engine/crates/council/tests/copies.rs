//! `copies=X`: a hand's price grows with the number of councils that may share what a player gives, to the power X. So it is dear while the others at the table may be
//! copies of us, and cheap once we know that we sit there alone (`docs/research/runs/council/alone/README.md`).

use std::collections::HashMap;
use std::sync::{Arc, Mutex};

use arena::{play_sessions, Agent, SessionConfig, SessionSeen};
use council::agent::{heard, Council, Known, Named, Trial};
use council::notes::Notes;
use nlhe::Action;

#[path = "common/toy.rs"]
mod toy;

impl council::File for toy::Toy {}

fn council(options: &str) -> Arc<Council> {
    let (trial, options) = Trial::split(options).expect("options");
    Arc::new(Council::new(Arc::new(toy::Toy), Named::parse(&options).expect("options").options).on_trial(trial))
}

/// By session and hand, every move that was made, and what the first council has on the player at the end.
type Told = (HashMap<(u64, u64), Vec<Action>>, Notes);

/// Sessions of somebody who calls everything, and so pays, with five councils.
fn play(others: &str) -> Told {
    let last: Arc<Mutex<Option<Notes>>> = Arc::default();
    let write = Arc::clone(&last);
    let listener = move |session: u64, hands: u32, me: u32, notes: &HashMap<u32, Notes>| {
        if let (0, 40, 1, Some(notes)) = (session, hands, me, notes.get(&0)) {
            *write.lock().expect("no thread has died") = Some(notes.clone());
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
    let last = last.lock().expect("no thread has died").take().expect("the first session ended");
    (moves.into_inner().expect("no thread has died"), last)
}

#[test]
fn the_word_is_read_with_its_rules() {
    let trial = |options: &str| Named::parse(&format!("file?{options}")).map(|x| x.trial);
    assert_eq!(trial("salt=1&pays=0.19&copies=2"), Ok(Trial { copies: 2.0, ..Trial::default() }));
    assert_eq!(trial("salt=1&pays=0.19&counts=now&copies=1.5"), Ok(Trial { now: true, copies: 1.5, ..Trial::default() }));
    assert_eq!(trial("salt=1&pays=0.19&copies=1"), Ok(Trial::default()));
    let fitted = trial("salt=1&pays=0.19&credit=60&copies=2&counts=now&agree=off&bluffs=agree&pull=1:1:0.03").expect("a name");
    assert!(fitted.pull.is_some() && fitted.now && !fitted.agree && fitted.copies == 2.0);
    for wrong in ["salt=1&copies=2", "pays=0.19&copies=2", "salt=1&pays=0.19&copies=0.5", "salt=1&pays=0.19&copies=5", "salt=1&pays=0.19&copies=all", "salt=1&pull=1:1", "pull=1:1:0.03"] {
        assert!(trial(wrong).is_err(), "{wrong}");
    }
}

/// Five of us who can't tell each other apart: 25 times 0.02 is five times 0.1, so they play the same hands at the same accounts, however the price is kept.
#[test]
fn five_councils_ask_for_the_square() {
    let words = |more: &str| format!("toy?salt=9&gate=off&credit=1&{more}");
    let (moves, notes) = play(&words("pays=0.1"));
    let (squared, theirs) = play(&words("pays=0.02&copies=2"));
    assert_eq!(moves, squared);
    assert!((notes.paid() - theirs.paid()).abs() < 1e-9 && notes.paid() > 0.0, "{} and {}", notes.paid(), theirs.paid());
    // The word at 1 is no word, and a cheaper price is another game.
    assert_eq!(play(&words("pays=0.1&copies=1")).0, moves);
    assert_ne!(play(&words("pays=0.02")).0, moves);
    // The same with the price kept apart, where what was used is counted anew at every look.
    let (apart, kept) = play(&words("pays=0.1&counts=now"));
    let (both, squared) = play(&words("pays=0.02&copies=2&counts=now"));
    assert_eq!(apart, both);
    assert!((kept.left(5.0) - squared.left(25.0)).abs() < 1e-9 && squared.left(1.0) > squared.left(25.0), "{} and {}", kept.left(5.0), squared.left(25.0));
}

/// Beside strangers whom we don't know yet a hand costs 25 times the price, and beside four who are surely unlike us once the price. What was used before counts anew
/// with `counts=now`.
#[test]
fn a_hand_becomes_cheap_once_we_know_that_we_are_alone() {
    let caller = play("toy?salt=9&gate=off&pays=0.02&credit=1").1;
    let council = council("toy?salt=9&pays=0.1&credit=3&copies=2&counts=now");
    let with = |paid: f64, used: f64| {
        let mut notes = caller.clone();
        notes.settle(notes.paid(), 0.0);
        notes.settle_apart(0.0, paid, 1.0, false);
        notes.settle_apart(used, 0.0, 1.0, false);
        notes
    };
    let price = |notes: &Notes, others: Option<&Notes>| {
        let known: Known = std::array::from_fn(|p| if p == 1 { Some(notes) } else if p > 1 { others } else { None });
        council.open_against(6, 0, &known)[1]
    };
    let near = |x: Option<f64>, y: f64| x.is_some_and(|x| (x - y).abs() < 1e-9);
    // Four strangers: any of them may be one of us.
    assert!(near(price(&with(2.6, 0.0), None), 2.5));
    assert_eq!(price(&with(2.4, 0.0), None), None);
    // Four who are surely no councils.
    assert!(near(price(&with(0.2, 0.0), Some(&caller)), 0.1));
    assert_eq!(price(&with(0.05, 0.0), Some(&caller)), None);
    // Ten hands used: they count 25 times beside strangers and once when we are alone.
    assert_eq!(price(&with(20.0, 1.0), None), None);
    assert!(near(price(&with(20.0, 1.0), Some(&caller)), 0.1));
}

/// `rise=X`: the council must be surer with every hand that it has notes on a player for. What was enough after a few hands isn't enough after many.
#[test]
fn the_line_rises_with_the_hands() {
    let (caller, usual) = (play("toy?salt=9&gate=off&pays=0.02&credit=1").1, (0.95f64 / 0.05).ln());
    let open = |options: &str, hands: u32| {
        let council = council(options);
        let mut notes = council.recall(&caller.line(), hands).expect("the notes");
        notes.settle(0.0, 60.0);
        let known: Known = std::array::from_fn(|p| if p == 1 { Some(&notes) } else { None });
        council.open_against(6, 0, &known)[1].is_some()
    };
    let (rule, mended) = ("toy?salt=9&pays=0.1&credit=60&counts=now", "toy?salt=9&pays=0.1&credit=60&counts=now&rise=0.02");
    let sure = council(rule).sureness(Some(&caller));
    assert!(sure.is_finite() && sure > usual + 0.1, "{sure}");
    let most = ((sure - usual) / 0.02) as u32;
    assert!(open(mended, 0) && open(mended, most) && !open(mended, most + 1), "{sure}: {most} hands");
    assert!(open(rule, most + 1000));
    let of = |options: &str| Named::parse(options).map(|x| x.trial.rise);
    assert_eq!((of(rule), of(mended)), (Ok(0.0), Ok(0.02)));
    for wrong in ["toy?salt=1&rise=-0.1", "toy?salt=1&rise=0.6", "toy?salt=1&rise=nan", "toy?salt=1&rise=on"] {
        assert!(of(wrong).is_err(), "{wrong}");
    }
}

/// `lent=1`: of a credit of 60 a council uses 60 when it is alone, and a fifth beside four strangers. What a player really gave counts in full.
#[test]
fn the_credit_is_shared_with_the_councils_that_may_be_there() {
    let caller = play("toy?salt=9&gate=off&pays=0.02&credit=1").1;
    let open = |options: &str, paid: f64, used: f64, others: Option<&Notes>| {
        let mut notes = caller.clone();
        notes.settle(notes.paid(), 0.0);
        notes.settle_apart(used, paid, 1.0, false);
        let known: Known = std::array::from_fn(|p| if p == 1 { Some(&notes) } else if p > 1 { others } else { None });
        council(options).open_against(6, 0, &known)[1].is_some()
    };
    let (rule, mended) = ("toy?salt=9&pays=0.1&credit=60&copies=2&counts=now", "toy?salt=9&pays=0.1&credit=60&copies=2&counts=now&lent=1");
    // A hand costs 2.5 beside four strangers: 22 used hands leave 5 of the 60, and of the 12 that a council uses with the mend four hands are all.
    assert!(open(rule, 60.0, 2.2, None) && !open(mended, 60.0, 2.2, None));
    assert!(open(mended, 60.0, 0.3, None) && !open(mended, 60.0, 0.4, None));
    // Another 48 that the player gave stand for what is kept back.
    assert!(open(mended, 108.0, 2.2, None));
    // Alone nothing is kept back.
    for options in [rule, mended] {
        assert!(open(options, 60.0, 59.8, Some(&caller)) && !open(options, 60.0, 59.95, Some(&caller)), "{options}");
    }
    let of = |options: &str| Named::parse(options).map(|x| x.trial.lent);
    assert_eq!((of(rule), of(mended)), (Ok(0.0), Ok(1.0)));
    for wrong in ["toy?salt=1&lent=1", "toy?salt=1&pays=0.1&lent=1", "toy?salt=1&pays=0.1&counts=now&lent=9"] {
        assert!(of(wrong).is_err(), "{wrong}");
    }
    // Bad luck in what is booked leaves the account empty, and not lower: at 48 beside strangers, where 48 are kept back.
    let mut notes = caller.clone();
    notes.settle(notes.paid(), 50.0);
    notes.settle_lent(0.0, -10.0, 25.0, 48.0, false);
    assert!((notes.paid() - 48.0).abs() < 1e-9, "{}", notes.paid());
}
