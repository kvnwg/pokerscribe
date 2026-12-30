//! `guests=PAYS:FROM[:WAY]`: the council may be open although somebody still in hasn't paid or isn't surely unlike us, as long as somebody else in the hand has and
//! is. That one pays, and the others are dealt and played as our file (`docs/research/runs/council/mixed/README.md`).

use std::collections::HashMap;
use std::sync::{Arc, Mutex};

use arena::{play_sessions, Agent, SessionConfig, SessionSeen};
use council::agent::{agent, heard, Bravery, Company, Council, Guests, Known, Named, Trial};
use council::fixed::{judge_by, spot, turned, Asked, Clock, Followed, Others, Weighing};
use council::models::Kind;
use council::notes::Notes;
use council::second;
use council::spot::SEATS;
use nlhe::{Action, Config, State};

#[path = "common/toy.rs"]
mod toy;

impl council::File for toy::Toy {}

fn council(options: &str) -> Arc<Council> {
    let (trial, options) = Trial::split(options).expect("options");
    Arc::new(Council::new(Arc::new(toy::Toy), Named::parse(&options).expect("options").options).on_trial(trial))
}

/// What came of some sessions.
#[derive(Debug, Default, PartialEq)]
struct Told {
    /// By session and hand, what the first council has on the accounts of the two weak ones and of a strong one.
    accounts: HashMap<(u64, u32), [f64; 3]>,
    moves: HashMap<(u64, u64), Vec<Action>>,
    /// Hands in which it was open, and those in which it was so beside a guest.
    open: [u64; 2],
}

/// The council among two who call everything, and so pay, and three of our own file.
fn play(options: &str, hands: u32) -> Told {
    let told: Arc<Mutex<Told>> = Arc::default();
    let write = Arc::clone(&told);
    let listener = move |session: u64, hands: u32, _: u32, notes: &HashMap<u32, Notes>| {
        let of = |id: u32| notes.get(&id).map_or(0.0, |x| x.paid());
        write.lock().expect("no thread has died").accounts.insert((session, hands), [of(1), of(2), of(3)]);
    };
    let arm = heard("council", council(options), Some(Arc::new(listener)));
    let caller = Agent::new("caller", || arena::bots::builtin("call").expect("a bot").player());
    let file = agent("file", council("toy?kinds=none&notes=off&gate=off"));
    let five = [&caller, &caller, &file, &file, &file].map(Agent::clone).to_vec();
    let config = SessionConfig { hands, threads: 4, ..SessionConfig::new(1_320_631, 3) };
    let seen = |x: SessionSeen<'_>| {
        let mut told = told.lock().expect("no thread has died");
        told.moves.insert((x.session, x.number), x.hand.state.history().iter().map(|m| m.action).collect());
        let played = second::take(0).expect("a council with notes");
        told.open[0] += played.open as u64;
        told.open[1] += played.beside as u64;
    };
    play_sessions(&config, &[arm], &|_| five.clone(), &seen).expect("a table");
    let out = std::mem::take(&mut *told.lock().expect("no thread has died"));
    out
}

const TODAY: &str = "toy?salt=9&home=seat&pays=0.06&credit=7.5";

#[test]
fn the_word_is_read_with_its_rules() {
    let trial = |options: &str| Named::parse(options).map(|x| x.trial);
    let guests = |pays, from, way| Ok(Trial { guests: Some(Guests { pays, from, way, are: Company::File }), ..Trial::default() });
    assert_eq!(trial("file?salt=1&pays=0.06&guests=0.12:7.5"), guests(0.12, 7.5, None));
    assert_eq!(trial("file?salt=1&pays=0.06&guests=0.12:7.5:agreed"), guests(0.12, 7.5, Some(Bravery::Agreed)));
    assert!(trial("file?salt=1&pays=0.06&bold=0.19:1:agreed&guests=0.12:7.5").is_ok());
    assert!(trial("file?salt=1&pays=0.19&credit=5&agree=off&bluffs=agree&guests=0.12:7.5").is_ok());
    for wrong in [
        "salt=1&guests=0.12:7.5",                    // no account
        "pays=0.06&guests=0.12:7.5",                 // not a fixed council
        "salt=1&pays=0.06&gate=off&guests=0.12:7.5", // nobody is surely unlike us
        "salt=1&pays=0.06&notes=off&guests=0.12:7.5",
        "salt=1&pays=0.06&guests=0:7.5",             // for nothing
        "salt=1&pays=0.06&guests=0.12",
        "salt=1&pays=0.06&guests=0.12:-1",
        "salt=1&pays=0.06&guests=0.12:7.5:brave",
        "salt=1&pays=0.06&guests=0.12:7.5:agreed:1",
        "salt=1&pays=0.06&guests=0.12:7.5&company=models", // only for measuring
        "salt=1&pays=0.06&counts=now&own=0.5&guests=0.12:7.5",
        "salt=1&pays=0.06&second=file2&second-pays=0.05&guests=0.12:7.5",
    ] {
        assert!(trial(&format!("file?{wrong}")).is_err(), "{wrong}");
    }
}

/// A price that no account ever covers changes nothing: neither a move nor an account.
#[test]
fn a_price_nobody_can_pay_changes_nothing() {
    for words in ["", "&bold=0.19:1:agreed", "&agree=off&bluffs=agree"] {
        let usual = play(&format!("{TODAY}{words}"), 40);
        assert_eq!(usual, play(&format!("{TODAY}{words}&guests=0.1:1000000"), 40), "{words}");
        assert_eq!(usual.open[1], 0);
    }
}

/// With a price that the weak ones can pay it is open more often, it plays other moves, and the strong ones pay nothing for it.
#[test]
fn a_host_opens_the_hand_and_pays_for_it() {
    let (usual, more) = (play(TODAY, 60), play(&format!("{TODAY}&guests=0.1:0"), 60));
    assert!(more.open[1] > 5 && more.open[0] > usual.open[0], "{:?} and {:?}", usual.open, more.open);
    assert_ne!(usual.moves, more.moves);
}

/// A guest is our file also where the list of models is made anew, for `pull=`. Before 30 December 2026 he was a weak model there, so the second pair of
/// councils played alike.
#[test]
fn a_guest_is_our_file_on_other_terms_too() {
    for words in ["", "&pull=1:1:0.03"] {
        let of = |are: &str| play(&format!("{TODAY}{words}&guests=0:0&company={are}"), 60);
        let (file, models) = (of("file"), of("models"));
        assert!(file.open[1] > 5, "{words}");
        assert_ne!(file.moves, models.moves, "{words}");
    }
}

/// The fullest host pays the guests' price once, whoever stays in, and as many times as there may be councils to share his gifts.
#[test]
fn the_fullest_host_pays_once() {
    let council = council("toy?salt=9&home=seat&pays=0.06&guests=0.1:2");
    let known_weak = |paid: f64| {
        let mut notes = Notes::new(council.library());
        // Far likelier a weak model than our file.
        let line = notes.line();
        let mut words: Vec<String> = line.split(' ').map(String::from).collect();
        words[1] = "-50.0".into();
        notes = council.recall(&words.join(" "), 1).expect("notes");
        notes.settle(0.0, paid);
        notes
    };
    let (rich, poor, nobody) = (known_weak(9.0), known_weak(5.0), Notes::new(council.library()));
    let cost = |known: &Known<'_>| council.guests_cost(6, 0, known);
    let some = |x: &[(usize, &'static str)]| x.to_vec();
    let known = |who: &[(usize, &'static str)]| -> Known<'_> {
        std::array::from_fn(|p| {
            let who = who.iter().find(|x| x.0 == p).map_or("nobody", |x| x.1);
            (p > 0).then_some(match who { "rich" => &rich, "poor" => &poor, _ => &nobody })
        })
    };
    // Three strangers may be councils beside us, so the price counts four times.
    let near = |x: Option<(usize, f64)>, seat: usize, price: f64| x.is_some_and(|x| x.0 == seat && (x.1 - price).abs() < 1e-12);
    assert!(near(cost(&known(&some(&[(2, "poor"), (4, "rich")]))), 4, 0.4));
    // One host fewer, one stranger more. 5.0 doesn't cover 5 x (0.06 + 0.1 + 2), 9.0 not either.
    assert_eq!(cost(&known(&some(&[(4, "rich")]))), None);
    assert_eq!(cost(&known(&some(&[]))), None);
    // Everybody has paid: there is no guest, and nobody pays for one.
    assert_eq!(cost(&known(&some(&[(1, "rich"), (2, "rich"), (3, "rich"), (4, "rich"), (5, "rich")]))), None);
    // Four hosts and one stranger: twice the price.
    assert!(near(cost(&known(&some(&[(1, "poor"), (2, "poor"), (3, "rich"), (4, "rich")]))), 3, 0.2));
    // With `copies=2` two councils cost four times the price: 5.0 doesn't cover 4 x (0.06 + 0.1 + 2), 9.0 does.
    let square = self::council("toy?salt=9&home=seat&pays=0.06&copies=2&guests=0.1:2");
    assert!(near(square.guests_cost(6, 0, &known(&some(&[(1, "poor"), (2, "poor"), (3, "rich"), (4, "rich")]))), 3, 0.4));
    assert_eq!(square.guests_cost(6, 0, &known(&some(&[(1, "poor"), (2, "poor"), (3, "poor"), (4, "poor")]))), None);
    // With `lent=1` four councils keep back three quarters of the credit: 9.0 less 3.0 doesn't cover 4 x (0.06 + 0.1 + 2), 9.0 does.
    for (words, pays) in [("", true), ("&lent=1", false)] {
        let lent = self::council(&format!("toy?salt=9&home=seat&pays=0.06&credit=4&counts=now{words}&guests=0.1:2"));
        assert_eq!(lent.guests_cost(6, 0, &known(&some(&[(2, "poor"), (4, "rich")]))).is_some(), pays, "{words}");
    }
    // What `room --sure` writes down is what the gate weighs.
    assert_eq!(council.sureness(None), 0.0);
    assert!(council.sureness(Some(&nobody)).abs() < 1e-9 && council.sureness(Some(&rich)) > (0.95f64 / 0.05).ln());
}

/// A guest is our own file to the council, so whichever kind of model is asked about the others, all guests are the same to it.
#[test]
fn guests_are_dealt_and_played_as_our_file() {
    let councils = [Kind::Invented, Kind::Amateurs].map(|kind| {
        let mut options = Named::parse("toy?salt=9&home=seat").expect("options").options;
        options.kinds = vec![kind];
        Council::new(Arc::new(toy::Toy), options)
    });
    let (mut asked, mut other) = (0, 0);
    for number in 0..60u64 {
        let config = Config::new(&[10_000; 6], 50, 100, 0, number as usize % 6).expect("a table");
        let mut s = State::from_seed(&config, 1_320_631_500 + number);
        for turn in 0..number % 8 {
            let Some(_) = s.current_player() else { break };
            let legal = s.legal_actions();
            let action = if legal.check { Action::Check } else if arena::mix(number, turn) % 100 < 45 { Action::Fold } else { Action::Call };
            s.apply(action).expect("a legal move");
        }
        let Some(us) = s.current_player() else { continue };
        let home = if s.legal_actions().check { Action::Check } else { Action::Fold };
        let hole = s.hole_cards(us);
        let s = turned(&s);
        let answer = |council: &Council, guests: bool| {
            let models = &council.library()[0];
            let asked = std::array::from_fn(|_| models.iter().take(6).enumerate().map(|(i, m)| (i, m, 1.0)).collect());
            let others = Others::at(&s, vec![asked]);
            let others = if guests { others.with_guests([true; SEATS], None) } else { others };
            let mut followed = Followed::default();
            followed.follow(&s, s.current_player().expect("our turn"));
            let asked = [Asked { hand: hole, homes: vec![home] }];
            judge_by(&s, &others, &[0], &asked, &mut followed, council.file(), &Weighing::usual(0.0), spot(&s), &Clock::default())[0][0]
        };
        assert_eq!(answer(&councils[0], true), answer(&councils[1], true), "hand {number}");
        asked += 1;
        other += (answer(&councils[0], false) != answer(&councils[0], true)) as usize;
    }
    assert!(asked > 30 && other > 3, "{asked} spots, {other} where models play otherwise: too little to say anything");
}
