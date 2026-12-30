//! `raises=average`: after the flop, the plain average of the kinds decides about a raise with a good hand where the file calls. About every other move each
//! kind must see the gain, as ever (`docs/research/runs/council/own_plan/README.md`).

use std::sync::Arc;

use council::agent::{Council, Known, Named, Trial};
use council::cards::{mask, OnBoard, Starts, HANDS};
use council::dice::Dice;
use council::fixed::{turned, Asked, Clock, Followed};
use council::File;
use lbr::{ActionProbs, PublicState};
use nlhe::{Action, Card, Config, State};

#[path = "common/toy.rs"]
mod toy;

impl File for toy::Toy {}

fn council(words: &str) -> Council {
    let name = format!("file?salt=1&home=seat&kinds=GTD&notes=off&gate=off{words}");
    let named = Named::parse(&name).expect("a name");
    Council::new(Arc::new(toy::Toy), named.options).on_trial(named.trial)
}

/// Spots of hands between six who play the toy file and stay in more often.
fn spots(count: u64) -> Vec<State> {
    let game = Config::new(&[10_000; 6], 50, 100, 0, 0).expect("a table");
    let mut all = vec![];
    for number in 0..count {
        let mut s = State::from_seed(&game, 1_319_709_000 + number);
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

/// The council's move for each move that the file may make with each of `hands`, and those moves of the file's.
fn answers(council: &Council, s: &State, hands: &[[Card; 2]]) -> Vec<(Vec<Action>, Vec<Action>)> {
    let s = turned(s);
    let mut followed = Followed::default();
    followed.follow(&s, s.current_player().expect("our turn"));
    let known: Known = std::array::from_fn(|_| None);
    let homes = |hand: [Card; 2]| {
        let mut probs = ActionProbs::new();
        toy::Toy.chances(&PublicState::new(&s), hand, &mut probs);
        probs.as_slice().iter().filter(|x| x.1 > 0.0).map(|x| x.0).collect::<Vec<Action>>()
    };
    let asked: Vec<Asked> = hands.iter().map(|&hand| Asked { hand, homes: homes(hand) }).collect();
    let said = council.answer(&s, &asked, &mut followed, &known, &Clock::default());
    asked.into_iter().map(|x| x.homes).zip(said).collect()
}

/// The hand at the table and some others that fit the board.
fn hands(s: &State, dice: &mut Dice, count: usize) -> Vec<[Card; 2]> {
    let some = (0..count).map(|_| Starts::get().hands[dice.below(HANDS)]).filter(|h| mask(h) & mask(s.board()) == 0);
    some.chain([s.hole_cards(s.current_player().expect("our turn"))]).collect()
}

fn raises(a: Action) -> bool {
    matches!(a, Action::RaiseTo(_))
}

#[test]
fn it_is_off_unless_the_name_asks_for_it() {
    let trial = |words: &str| Named::parse(&format!("file?salt=1{words}")).map(|x| x.trial);
    assert!(!Trial::default().raises);
    assert_eq!(trial("&raises=agree"), Ok(Trial::default()));
    assert_eq!(trial("&raises=average"), Ok(Trial { raises: true, ..Trial::default() }));
    assert!(trial("&raises=on").is_err() && Named::parse("file?raises=average").is_err(), "a fixed council only");
}

/// It differs from today's council only by raises with good hands after the flop where the file calls. None of today's is lost, and there are more.
#[test]
fn only_raises_where_the_file_calls_are_new() {
    for hedge in ["", "&hedge=0"] {
        let [today, average, new] = ["", "&agree=off&bluffs=agree", "&raises=average"].map(|words| council(&format!("{words}{hedge}")));
        let (mut dice, mut more, mut had) = (Dice::new(3), 0, 0);
        for s in spots(60).iter().filter(|s| !s.board().is_empty()) {
            let hands = hands(s, &mut dice, 6);
            let place = OnBoard::new(s.board());
            let [today, average, new] = [&today, &average, &new].map(|c| answers(c, s, &hands));
            for (h, hand) in hands.iter().enumerate() {
                let good = place.place[Starts::get().at(*hand)] as f64 >= 0.6;
                for (i, &home) in today[h].0.iter().enumerate() {
                    let [was, by_all, is] = [&today, &average, &new].map(|x| x[h].1[i]);
                    let such = good && home == Action::Call;
                    if was != is {
                        assert!(such && raises(is), "{home:?} was {was:?}, is {is:?}");
                        more += !raises(was) as usize;
                    }
                    if such && raises(was) {
                        assert!(raises(is), "a raise of today's council is lost");
                        had += 1;
                    }
                    if such && raises(is) && !hedge.is_empty() {
                        assert!(by_all != home, "the average sees a gain there too");
                    }
                    if such && raises(by_all) && !hedge.is_empty() {
                        assert!(raises(is), "what the average wants, it does");
                    }
                }
            }
        }
        assert!(more > 0 && had > 0, "{more} more, beside {had}");
    }
}

/// Before the flop it is today's council.
#[test]
fn nothing_is_new_before_the_flop() {
    let [today, new] = ["", "&raises=average"].map(council);
    let mut dice = Dice::new(4);
    for s in spots(40).iter().filter(|s| s.board().is_empty()) {
        let hands = hands(s, &mut dice, 8);
        assert_eq!(answers(&today, s, &hands), answers(&new, s, &hands));
    }
}

/// An attacker reads the council with every hand at once: that has to be the council that sits at the table.
#[test]
fn all_hands_at_once_are_the_same_as_one_by_one() {
    let [today, council] = ["", "&raises=average"].map(council);
    let (mut dice, mut new) = (Dice::new(5), 0);
    for s in spots(24).iter().filter(|s| !s.board().is_empty()) {
        let hands = hands(s, &mut dice, 12);
        let together = answers(&council, s, &hands);
        new += (together != answers(&today, s, &hands)) as usize;
        for (hand, both) in hands.iter().zip(&together) {
            assert_eq!(&answers(&council, s, &[*hand])[0], both);
        }
    }
    assert!(new > 0, "it does something in these spots");
}
