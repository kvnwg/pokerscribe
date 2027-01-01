//! What a council may leave out ([`council::fixed::Allowed`]): the words of its name, and that it keeps to them.

use std::sync::Arc;

use council::agent::{Council, Known, Named, Trial};
use council::cards::{OnBoard, Starts};
use council::dice::Dice;
use council::fixed::{turned, Allowed, Asked, Clock, Followed, May};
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
    let [bluffs, _, calls, sizes] = leaves_the_file("&agree=off&sizes=off", 0.6, &spots);
    assert!(sizes == 0 && bluffs > 0 && calls > 0, "{bluffs} {calls} {sizes}");
    let mild = leaves_the_file("&agree=off&bluffs=off", 0.75, &spots)[0];
    assert!(mild > 0 && leaves_the_file("&agree=off&bluffs=off&weak=0.75", 0.75, &spots)[0] == 0, "{mild}");
}

/// `bluffs=agree`, `calls=agree`, `sizes=agree`: such a move needs every kind, as the frozen council asks it. Everything else is the average's.
#[test]
fn a_move_that_every_kind_wants_is_the_only_one_of_its_sort() {
    // Few calls are wanted by every kind here, so that sort needs more spots.
    for (word, sort, spots) in [("bluffs", 0, spots(40)), ("calls", 1, spots(120)), ("sizes", 2, spots(40))] {
        // Without a word for its worth against copies of our file, a council leaves the file as soon as one move is wanted. So the councils can be held against each other.
        let [none, agreed, average, all_agree] =
            [format!("&agree=off&{word}=off"), format!("&agree=off&{word}=agree"), "&agree=off".into(), String::new()].map(|words| council(&format!("{words}&hedge=0")));
        let (mut made, mut left_out, mut other) = (0, 0, 0);
        for s in &spots {
            let weak = beats(s, s.hole_cards(s.current_player().expect("our turn"))) < 0.6;
            let is_one = |home: Action, a: Action| match (home, a) {
                (Action::RaiseTo(_), Action::RaiseTo(_)) => sort == 2 && home != a,
                (_, Action::RaiseTo(_)) => sort == 0 && weak,
                (Action::Fold, Action::Call) => sort == 1,
                _ => false,
            };
            let (homes, moves) = answers(&agreed, s);
            let [none, average, all_agree] = [&none, &average, &all_agree].map(|c| answers(c, s).1);
            for (i, (&home, &a)) in homes.iter().zip(&moves).enumerate() {
                if is_one(home, a) {
                    // The average's own error is smaller than any kind's, so in the first look it may drop a move that each kind gives the benefit of the doubt. It happens
                    // with one of these calls.
                    assert!(sort == 1 || average[i] != home, "{word}: the average wants a move there too");
                    // It is weighed by the kind that sees the least, every other move by the average, which never sees less. So it is also what the frozen way chooses.
                    assert_eq!(a, all_agree[i], "{word}: every kind wants it, and more than any other move");
                    made += 1;
                } else {
                    assert_eq!(a, none[i], "{word}: without such a move it plays as the council that never makes one");
                    left_out += is_one(home, average[i]) as usize;
                    other += (a != home) as usize;
                }
            }
        }
        assert!(made > 0 && left_out > 0 && other > 0, "{word}: {made} {left_out} {other}");
    }
}

/// `each=X`: only what is taken off each kind's own figure, where all of them must see the gain.
#[test]
fn each_kinds_own_error_counts_apart() {
    let spots = spots(40);
    let [usual, one, none, much, never] = ["", "&each=1", "&each=0", "&each=10", "&sizes=off"].map(|words| {
        let sizes = if words == "&sizes=off" { "" } else { "&sizes=agree" };
        council(&format!("&agree=off&hedge=0{sizes}{words}"))
    });
    let size = |home: Action, a: Action| matches!((home, a), (Action::RaiseTo(_), Action::RaiseTo(_))) && home != a;
    let (mut with_it, mut without, mut other) = (0, 0, 0);
    for s in &spots {
        let (homes, moves) = answers(&none, s);
        let [usual, one, much, never] = [&usual, &one, &much, &never].map(|c| answers(c, s).1);
        assert_eq!(usual, one, "as without the word where the same is taken off everywhere");
        // Ten errors are more than any gain here has.
        assert_eq!(much, never, "nothing passes");
        for (i, (&home, &a)) in homes.iter().zip(&moves).enumerate() {
            if size(home, usual[i]) {
                assert!(size(home, a), "what every kind wanted in spite of its error it wants without");
                with_it += 1;
            }
            if size(home, a) {
                without += 1;
            } else {
                assert_eq!(a, usual[i], "every other move as it was");
                other += (a != home) as usize;
            }
        }
    }
    assert!(without > with_it && with_it > 0 && other > 0, "{with_it} {without} {other}");
}

/// `streets=F:T:R`: so many times the deals on each street after the flop, and before it nothing changes. `boards=N` says the same where nobody can be all in before the river.
#[test]
fn more_deals_by_street() {
    let spots = spots(25);
    let words = ["", "&streets=2:4:10", "&deals=2", "&deals=4", "&deals=10", "&boards=40", "&deals=2&streets=1:2:5"];
    let all = words.map(|words| council(&format!("&agree=off{words}")));
    let (mut other, mut by_boards) = ([0; 6], [0; 6]);
    for s in &spots {
        let [usual, streets, two, four, ten, boards, both] = all.each_ref().map(|c| answers(c, s).1);
        let n = s.board().len();
        assert_eq!(streets, *[&usual, &two, &four, &ten][[0, 0, 0, 1, 2, 3][n]], "{n} cards");
        assert_eq!(both, *[&two, &two, &four, &ten][[0, 0, 0, 1, 2, 3][n]], "{n} cards");
        other[n] += (streets != usual) as usize;
        by_boards[n] += (boards != usual) as usize;
    }
    assert!(other[0] == 0 && other[3] > 0 && other[4] + other[5] > 0, "{other:?}");
    assert!(by_boards[5] == 0 && by_boards[0] > 0, "{by_boards:?}");
}

/// All three off at once: it still folds more, but never bluffs, calls for a fold or takes another size.
#[test]
fn the_words_go_together() {
    let spots = spots(12);
    let [together, all] = ["&agree=off&bluffs=off&calls=off&sizes=off", "&agree=off"].map(|words| leaves_the_file(words, 0.6, &spots));
    assert_eq!((together[0], together[2], together[3]), (0, 0, 0), "{together:?} of {all:?}");
    assert!(together[1] > 0, "folds stay: {together:?}");
}

/// The words of a name are the words of a trial, and a name without them, or with their usual values, is the council it was.
#[test]
fn a_name_may_ask_for_them() {
    let usual = Named::parse("file?salt=1&home=seat").expect("a name");
    assert_eq!((usual.trial, usual.trial.allowed), (Trial::default(), Allowed { bluffs: May::Yes, folds: true, calls: May::Yes, sizes: May::Yes, weak: 0.6 }));
    assert_eq!(Named::parse("file?salt=1&home=seat&agree=on&bluffs=on&folds=on&calls=on&sizes=on&weak=0.6"), Ok(usual));
    let words = "agree=off&bluffs=off&calls=off&weak=0.75";
    let name = format!("file?salt=1&home=seat&pays=0.15&credit=7.5&{words}");
    let named = Named::parse(&name).expect("a name");
    assert_eq!(named.trial, Trial { agree: false, allowed: Allowed { bluffs: May::No, folds: true, calls: May::No, sizes: May::Yes, weak: 0.75 }, ..Trial::default() });
    assert_eq!(Trial::split(words), Ok((named.trial, String::new())));
    let between = Named::parse("file?salt=1&agree=off&bluffs=agree").expect("a name").trial;
    assert_eq!(between, Trial { agree: false, allowed: Allowed { bluffs: May::Agreed, ..Allowed::default() }, ..Trial::default() });
    let more = Named::parse("file?salt=1&agree=off&bluffs=off&calls=agree&sizes=agree").expect("a name").trial;
    assert_eq!(more, Trial { agree: false, allowed: Allowed { bluffs: May::No, calls: May::Agreed, sizes: May::Agreed, ..Allowed::default() }, ..Trial::default() });
    let dice = Named::parse("file?salt=1&agree=off&deals=2&margin=0.7").expect("a name").trial;
    assert_eq!(dice, Trial { agree: false, deals: 2.0, margin: 0.7, ..Trial::default() });
    let each = Named::parse("file?salt=1&agree=off&sizes=agree&margin=0.7&each=0").expect("a name").trial;
    assert_eq!((each.each, each.margin, Trial::default().each), (Some(0.0), 0.7, None));
    let streets = Named::parse("file?salt=1&agree=off&deals=2&streets=2:4:10&boards=40").expect("a name").trial;
    assert_eq!((streets.deals, streets.streets, streets.boards), (2.0, Some([2.0, 4.0, 10.0]), 40));
    assert_eq!((Trial::default().streets, Trial::default().boards), (None, 0));
    // The other words of a trial aren't in reach of a name, and nothing here is without a fixed council.
    for wrong in ["margin=0.7", "deals=2", "salt=1&margin=11", "salt=1&margin=-1", "salt=1&agree=off&sizes=agree&each=-1", "salt=1&agree=off&each=0", "salt=1&sizes=agree&each=0", "each=0", "salt=1&streets=2:4", "salt=1&streets=2:4:0.5", "salt=1&streets=2:4:10:20", "salt=1&boards=1", "salt=1&boards=a", "streets=2:4:10", "boards=40", "salt=1&deals=0", "salt=1&deals=a", "salt=1&pool=on", "salt=1&agree=yes", "salt=1&weak=2", "salt=1&weak=a", "salt=1&bluffs=0", "salt=1&folds=agree", "salt=1&sizes=yes", "bluffs=agree", "agree=off", "bluffs=off"] {
        assert!(Named::parse(&format!("file?{wrong}")).is_err(), "{wrong}");
    }
}
