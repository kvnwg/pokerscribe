//! What a council may leave out ([`council::fixed::Allowed`]): the words of its name, and that it keeps to them.

use std::sync::Arc;

use council::agent::{Council, Known, Named, Trial};
use council::cards::{OnBoard, Starts};
use council::dice::Dice;
use council::fixed::{turned, Allowed, Asked, Bluffs, Clock, Followed};
use council::File;
use lbr::{ActionProbs, PublicState};
use nlhe::{Action, Card, Config, State};

#[path = "common/toy.rs"]
mod toy;

impl File for toy::Toy {}

/// The council of a name's words on the toy file, as [`Named::open`] makes it.
fn council(words: &str) -> Council {
    let name = format!("file?salt=1&home=seat&kinds=TD&notes=off&gate=off{words}");
    let named = Named::parse(&name).expect("a name");
    Council::new(Arc::new(toy::Toy), named.options).on_trial(named.trial)
}

/// Spots of hands between six who play the toy file and stay in more often.
fn spots(count: u64) -> Vec<State> {
    let game = Config::new(&[10_000; 6], 50, 100, 0, 0).expect("a table");
    let mut all = vec![];
    for number in 0..count {
        let mut s = State::from_seed(&game, 1_318_270_000 + number);
        let mut dice = Dice::new(number);
        while let Some(p) = s.current_player() {
            all.push(s.clone());
            let mut probs = ActionProbs::new();
            toy::Toy.chances(&PublicState::new(&s), s.hole_cards(p), &mut probs);
            let action = probs.sample(dice.unit()).expect("a move");
            let stays = action == Action::Fold && dice.unit() < 0.4;
            s.apply(if stays { Action::Call } else { action }).expect("a legal move");
        }
    }
    all
}

/// The council's move for each move the file may make.
fn answers(council: &Council, s: &State) -> (Vec<Action>, Vec<Action>) {
    let s = turned(s);
    let us = s.current_player().expect("our turn");
    let hand = s.hole_cards(us);
    let mut probs = ActionProbs::new();
    toy::Toy.chances(&PublicState::new(&s), hand, &mut probs);
    let homes: Vec<Action> = probs.as_slice().iter().filter(|x| x.1 > 0.0).map(|x| x.0).collect();
    let mut followed = Followed::default();
    followed.follow(&s, us);
    let known: Known = std::array::from_fn(|_| None);
    let asked = [Asked { hand, homes: homes.clone() }];
    (homes, council.answer(&s, &asked, &mut followed, &known, &Clock::default()).remove(0))
}

/// The share of all hands that `hand` beats.
fn beats(s: &State, hand: [Card; 2]) -> f64 {
    let at = Starts::get().at(hand);
    if s.board().is_empty() { 1.0 - Starts::get().place[at] } else { OnBoard::new(s.board()).place[at] as f64 }
}

/// How often a council bets with a weak hand where the file doesn't, folds where it stays in, calls where it folds, and takes another size.
fn leaves_the_file(words: &str, weak: f64, spots: &[State]) -> [usize; 4] {
    let council = council(words);
    let mut count = [0; 4];
    for s in spots {
        let weak = beats(s, s.hole_cards(s.current_player().expect("our turn"))) < weak;
        let (homes, moves) = answers(&council, s);
        for (home, a) in homes.into_iter().zip(moves).filter(|x| x.0 != x.1) {
            match (home, a) {
                (Action::RaiseTo(_), Action::RaiseTo(_)) => count[3] += 1,
                (_, Action::RaiseTo(_)) => count[0] += weak as usize,
                (_, Action::Fold) => count[1] += 1,
                (Action::Fold, _) => count[2] += 1,
                _ => {}
            }
        }
    }
    count
}

#[test]
fn what_is_left_out_is_never_played() {
    let spots = spots(12);
    let all = leaves_the_file("&agree=off", 0.6, &spots);
    assert!(all.iter().all(|&x| x > 0), "without a ban it does all of it: {all:?}");
    let [bluffs, folds, calls, sizes] = leaves_the_file("&agree=off&bluffs=off", 0.6, &spots);
    assert!(bluffs == 0 && folds > 0 && calls > 0 && sizes > 0, "{bluffs} {folds} {calls} {sizes}");
    let [_, folds, calls, _] = leaves_the_file("&agree=off&folds=off", 0.6, &spots);
    assert!(folds == 0 && calls > 0, "{folds} {calls}");
    let [bluffs, _, calls, _] = leaves_the_file("&agree=off&calls=off", 0.6, &spots);
    assert!(calls == 0 && bluffs > 0, "{bluffs} {calls}");
    let mild = leaves_the_file("&agree=off&bluffs=off", 0.75, &spots)[0];
    assert!(mild > 0 && leaves_the_file("&agree=off&bluffs=off&weak=0.75", 0.75, &spots)[0] == 0, "{mild}");
}

/// `bluffs=agree`: a bet with a weak hand where the file makes none needs every kind, as the frozen council asks it. Everything else is the average's.
#[test]
fn a_bluff_that_every_kind_wants_is_the_only_one() {
    let spots = spots(40);
    // Without a word for its worth against copies of our file, a council leaves the file as soon as one move is wanted. So the councils can be held against each other.
    let [none, agreed, average, all_agree] =
        ["&agree=off&bluffs=off", "&agree=off&bluffs=agree", "&agree=off", ""].map(|words| council(&format!("{words}&hedge=0")));
    let (mut made, mut left_out, mut other) = (0, 0, 0);
    for s in &spots {
        let weak = beats(s, s.hole_cards(s.current_player().expect("our turn"))) < 0.6;
        let is_bluff = |home: Action, a: Action| weak && matches!(a, Action::RaiseTo(_)) && !matches!(home, Action::RaiseTo(_));
        let (homes, moves) = answers(&agreed, s);
        let [none, average, all_agree] = [&none, &average, &all_agree].map(|c| answers(c, s).1);
        for (i, (&home, &a)) in homes.iter().zip(&moves).enumerate() {
            if is_bluff(home, a) {
                assert!(average[i] != home, "the average wants a move there too");
                // It is weighed by the kind that sees the least, every other move by the average, which never sees less. So it is also what the frozen way chooses.
                assert_eq!(a, all_agree[i], "every kind wants it, and more than any other move");
                made += 1;
            } else {
                assert_eq!(a, none[i], "without such a bluff it plays as the council that never makes one");
                left_out += is_bluff(home, average[i]) as usize;
                other += (a != home) as usize;
            }
        }
    }
    assert!(made > 0 && left_out > 0 && other > 0, "{made} {left_out} {other}");
}

/// The words of a name are the words of a trial, and a name without them, or with their usual values, is the council it was.
#[test]
fn a_name_may_ask_for_them() {
    let usual = Named::parse("file?salt=1&home=seat").expect("a name");
    assert_eq!((usual.trial, usual.trial.allowed), (Trial::default(), Allowed { bluffs: Bluffs::Yes, folds: true, calls: true, weak: 0.6 }));
    assert_eq!(Named::parse("file?salt=1&home=seat&agree=on&bluffs=on&folds=on&calls=on&weak=0.6"), Ok(usual));
    let words = "agree=off&bluffs=off&calls=off&weak=0.75";
    let name = format!("file?salt=1&home=seat&pays=0.15&credit=7.5&{words}");
    let named = Named::parse(&name).expect("a name");
    assert_eq!(named.trial, Trial { agree: false, allowed: Allowed { bluffs: Bluffs::No, folds: true, calls: false, weak: 0.75 }, ..Trial::default() });
    assert_eq!(Trial::split(words), Ok((named.trial, String::new())));
    let between = Named::parse("file?salt=1&agree=off&bluffs=agree").expect("a name").trial;
    assert_eq!(between, Trial { agree: false, allowed: Allowed { bluffs: Bluffs::Agreed, ..Allowed::default() }, ..Trial::default() });
    // The other words of a trial aren't in reach of a name, and nothing here is without a fixed council.
    for wrong in ["salt=1&margin=2", "salt=1&deals=4", "salt=1&pool=on", "salt=1&agree=yes", "salt=1&weak=2", "salt=1&weak=a", "salt=1&bluffs=0", "salt=1&folds=agree", "bluffs=agree", "agree=off", "bluffs=off"] {
        assert!(Named::parse(&format!("file?{wrong}")).is_err(), "{wrong}");
    }
}
