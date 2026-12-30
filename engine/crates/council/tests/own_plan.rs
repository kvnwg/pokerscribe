//! `plans=file`: when the council tries out a move, we may play on by our own file, a fifth plan beside the four simple ones; `plans=file-before`: at our
//! decisions before the flop only
//! (`docs/research/runs/council/own_plan/README.md`). That a hand is played out rightly by it is tested in `src/deals.rs`.

use std::sync::Arc;

use council::agent::{ByFile, Council, Known, Named, Trial};
use council::cards::{mask, Starts, HANDS};
use council::dice::Dice;
use council::fixed::{turned, Asked, Clock, Followed};
use council::File;
use lbr::{ActionProbs, PublicState};
use nlhe::{Action, Card, Config, State};

#[path = "common/toy.rs"]
mod toy;

impl File for toy::Toy {}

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
        let mut s = State::from_seed(&game, 1_319_710_000 + number);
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

fn homes(s: &State, hand: [Card; 2]) -> Vec<Action> {
    let mut probs = ActionProbs::new();
    toy::Toy.chances(&PublicState::new(s), hand, &mut probs);
    probs.as_slice().iter().filter(|x| x.1 > 0.0).map(|x| x.0).collect()
}

/// The council's move for each move that the file may make with each of `hands`.
fn answers(council: &Council, s: &State, hands: &[[Card; 2]]) -> Vec<Vec<Action>> {
    let s = turned(s);
    let mut followed = Followed::default();
    followed.follow(&s, s.current_player().expect("our turn"));
    let known: Known = std::array::from_fn(|_| None);
    let asked: Vec<Asked> = hands.iter().map(|&hand| Asked { hand, homes: homes(&s, hand) }).collect();
    council.answer(&s, &asked, &mut followed, &known, &Clock::default())
}

fn ours(s: &State) -> [Card; 2] {
    s.hole_cards(s.current_player().expect("our turn"))
}

#[test]
fn it_is_off_unless_the_name_asks_for_it() {
    let trial = |words: &str| Named::parse(&format!("file?salt=1{words}")).map(|x| x.trial);
    assert_eq!(Trial::default().by_file, ByFile::Never);
    assert_eq!(trial(""), Ok(Trial::default()));
    assert_eq!(trial("&plans=simple"), Ok(Trial::default()));
    assert_eq!(trial("&plans=file"), Ok(Trial { by_file: ByFile::Always, ..Trial::default() }));
    assert_eq!(trial("&plans=file-before"), Ok(Trial { by_file: ByFile::Before, ..Trial::default() }));
    assert!(trial("&plans=on").is_err() && Named::parse("file?plans=file").is_err(), "a fixed council only");
}

/// The four simple plans as they were, before the flop and after it; and with our file beside them it makes other moves on both sides of the flop.
#[test]
fn it_changes_moves_before_the_flop_and_after_it() {
    let [plain, simple, file] = ["", "&plans=simple", "&plans=file"].map(council);
    let mut other = [0; 2];
    for s in &spots(60) {
        let [plain, simple, file] = [&plain, &simple, &file].map(|c| answers(c, s, &[ours(s)]));
        assert_eq!(plain, simple);
        other[!s.board().is_empty() as usize] += (plain != file) as usize;
    }
    assert!(other[0] > 0 && other[1] > 0, "{other:?}");
}

/// `plans=file-before`: before the flop the council with the fifth plan, after it today's council, move by move and hand by hand.
#[test]
fn before_the_flop_only_is_todays_council_after_it() {
    let [simple, file, before] = ["", "&plans=file", "&plans=file-before"].map(council);
    let starts = Starts::get();
    let (mut other, mut dice) = ([0; 2], Dice::new(7));
    for s in &spots(40) {
        let mut hands: Vec<[Card; 2]> = (0..6).map(|_| starts.hands[dice.below(HANDS)]).filter(|h| mask(h) & mask(s.board()) == 0).collect();
        hands.push(ours(s));
        let [simple, file, before] = [&simple, &file, &before].map(|c| answers(c, s, &hands));
        let after = !s.board().is_empty();
        assert_eq!(before, if after { &simple } else { &file }.clone());
        other[after as usize] += (simple != file) as usize;
    }
    assert!(other[0] > 0 && other[1] > 0, "both differ somewhere, or the test says nothing: {other:?}");
}

/// An attacker reads the council with every hand at once: that has to be the council that sits at the table.
#[test]
fn all_hands_at_once_are_the_same_as_one_by_one() {
    let starts = Starts::get();
    for words in ["&plans=file", "&plans=file-before", "&plans=file&agree=off&bluffs=agree"] {
        let council = council(words);
        let mut changed = 0;
        for (k, s) in spots(6).iter().enumerate().step_by(3) {
            let mut dice = Dice::new(k as u64);
            let mut hands: Vec<[Card; 2]> = (0..12).map(|_| starts.hands[dice.below(HANDS)]).filter(|h| mask(h) & mask(s.board()) == 0).collect();
            hands.push(ours(s));
            let together = answers(&council, s, &hands);
            for (hand, both) in hands.iter().zip(&together) {
                let alone = answers(&council, s, &[*hand]).remove(0);
                assert_eq!(&alone, both);
                changed += (alone != homes(&turned(s), *hand)) as usize;
            }
        }
        assert!(changed > 0, "{words}: it changes something");
    }
}
