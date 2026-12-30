//! `draws=real`: the invented players, the amateurs and our own play-outs call a draw strong if it is four to a flush with a card of theirs in it, or two ways to a straight.
//! Without the word three to a flush on the flop counts too, even with a single card of theirs (`docs/research/runs/council/draws/README.md`).

use std::sync::Arc;

use council::agent::{Council, Known, Named, Trial};
use council::cards::{mask, real_draw, strength, OnBoard, Starts, HANDS};
use council::dice::Dice;
use council::fixed::{turned, Asked, Clock, Followed};
use council::models::{library, range, Boards, Kind, Model};
use council::spot::{Did, Seen};
use council::File;
use lbr::{ActionProbs, PublicState};
use nlhe::{Action, Card, Config, State};

#[path = "common/toy.rs"]
mod toy;

impl File for toy::Toy {}

fn council(words: &str) -> Council {
    let name = format!("file?salt=1&home=seat&notes=off&gate=off&agree=off&hedge=0{words}");
    let named = Named::parse(&name).expect("a name");
    Council::new(Arc::new(toy::Toy), named.options).on_trial(named.trial)
}

/// Spots of hands between six who play the toy file and stay in more often.
fn spots(first: u64, count: u64) -> Vec<State> {
    let game = Config::new(&[10_000; 6], 50, 100, 0, 0).expect("a table");
    let mut all = vec![];
    for number in first..first + count {
        let mut s = State::from_seed(&game, 1_321_462_000 + number);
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

/// The council's move for each move that the file may make with each of `hands`.
fn answers(council: &Council, s: &State, hands: &[[Card; 2]]) -> Vec<Vec<Action>> {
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
    council.answer(&s, &asked, &mut followed, &known, &Clock::default())
}

fn hands(s: &State, dice: &mut Dice, count: usize) -> Vec<[Card; 2]> {
    let some = (0..count).map(|_| Starts::get().hands[dice.below(HANDS)]).filter(|h| mask(h) & mask(s.board()) == 0);
    some.chain([s.hole_cards(s.current_player().expect("our turn"))]).collect()
}

#[test]
fn it_is_off_unless_the_name_asks_for_it() {
    let trial = |words: &str| Named::parse(&format!("file?salt=1{words}")).map(|x| x.trial);
    assert!(!Trial::default().real_draws);
    assert_eq!(trial("&draws=old"), Ok(Trial::default()));
    assert_eq!(trial("&draws=real"), Ok(Trial { real_draws: true, ..Trial::default() }));
    for wrong in ["&draws=on", "&draws=", "&draws=Real"] {
        assert!(trial(wrong).is_err(), "{wrong}");
    }
    assert!(Named::parse("file?draws=real").is_err(), "a fixed council only");
}

/// By kind: how each model weighs every hand after a move, with the word and without. The learned kinds and the doubles don't change by a bit. The other two change only for hands
/// whose draw is another one, and there they fold more to a bet on the flop.
#[test]
fn only_the_hands_with_a_false_draw_change_and_only_for_the_kinds_written_by_hand() {
    let kinds = Kind::ALL;
    let old = library(&kinds, 7, None);
    let (mut other, mut same, mut turns) = ([0; 4], 0, 0);
    let mut folds = [[0.0; 2]; 4];
    for s in spots(0, 60).iter().filter(|s| matches!(s.board().len(), 3 | 4)) {
        let mut boards = Boards::default();
        boards.see(s.board());
        let false_draw: Vec<bool> = Starts::get().hands.iter().map(|h| mask(h) & mask(s.board()) == 0 && strength(*h, s.board()).1 != real_draw(*h, s.board())).collect();
        turns += (s.board().len() == 4) as usize;
        for action in [Action::Fold, Action::Check, Action::Call] {
            if s.clone().apply(action).is_err() {
                continue;
            }
            let seen = Seen::new(s, action);
            for (k, models) in old.iter().enumerate() {
                for m in models.iter().step_by(models.len().div_ceil(6)) {
                    let real = m.clone().with_real_draws();
                    let [(was, a), (is, b)] = [m, &real].map(|m| range(m, &boards, std::slice::from_ref(&seen), mask(s.board())));
                    for i in 0..HANDS {
                        if was[i].to_bits() != is[i].to_bits() {
                            assert!(false_draw[i], "{:?} on {:?}", Starts::get().hands[i], s.board());
                            other[k] += 1;
                        } else {
                            same += 1;
                        }
                        let one = [m, &real].map(|m| if was[i] > 0.0 { m.chance(&boards, &seen, i) } else { 0.0 });
                        assert!(false_draw[i] || one[0].to_bits() == one[1].to_bits());
                    }
                    if seen.did == Did::Fold && s.board().len() == 3 {
                        folds[k][0] += a;
                        folds[k][1] += b;
                    }
                }
            }
        }
    }
    let at = |kind| kinds.iter().position(|k| *k == kind).unwrap();
    assert_eq!((other[at(Kind::Learned)], other[at(Kind::Doubles)]), (0, 0));
    assert!(other[at(Kind::Invented)] > 1_000 && other[at(Kind::Amateurs)] > 1_000 && same > 1_000_000 && turns > 20, "{other:?} {same} {turns}");
    for kind in [Kind::Invented, Kind::Amateurs] {
        assert!(folds[at(kind)][1] > 1.1 * folds[at(kind)][0], "{kind:?} {folds:?}");
    }
    assert!(old.iter().flatten().all(|m| matches!(m, Model::Invented(_) | Model::Amateur(_) | Model::Learned(..) | Model::Double(_))));
}

/// `draws=old` is the council without the word, move for move, and the word does something, before the flop too, where the hands are played out over flops.
#[test]
fn the_word_changes_moves_and_its_absence_none() {
    let [today, old, real] = ["", "&draws=old", "&draws=real"].map(council);
    let (mut dice, mut new) = (Dice::new(3), [0, 0]);
    for s in &spots(100, 40) {
        let hands = hands(s, &mut dice, 6);
        let was = answers(&today, s, &hands);
        assert_eq!(was, answers(&old, s, &hands));
        new[s.board().is_empty() as usize] += (was != answers(&real, s, &hands)) as usize;
    }
    assert!(new[0] > 3 && new[1] > 3, "{new:?}");
}

/// Kinds that were learned, alone at the council: only our own play-outs change with the word, and on the river nothing is left to draw.
#[test]
fn with_learned_kinds_only_our_own_play_changes() {
    let [today, real] = ["&kinds=TD", "&kinds=TD&draws=real"].map(council);
    let (mut dice, mut new, mut rivers) = (Dice::new(4), 0, 0);
    for s in &spots(200, 50) {
        let hands = hands(s, &mut dice, 6);
        let differs = answers(&today, s, &hands) != answers(&real, s, &hands);
        if s.board().len() >= 4 {
            assert!(!differs, "a turn or a river has no false draws, and none come after them");
            rivers += 1;
        }
        new += differs as usize;
    }
    assert!(new > 0 && rivers > 20, "{new} {rivers}");
}

/// An attacker reads the council with every hand at once: that has to be the council that sits at the table.
#[test]
fn all_hands_at_once_are_the_same_as_one_by_one() {
    let [today, council] = ["", "&draws=real"].map(council);
    let (mut dice, mut new) = (Dice::new(5), 0);
    for s in spots(300, 24).iter().filter(|s| !s.board().is_empty()) {
        let hands = hands(s, &mut dice, 12);
        let together = answers(&council, s, &hands);
        new += (together != answers(&today, s, &hands)) as usize;
        for (hand, both) in hands.iter().zip(&together) {
            assert_eq!(&answers(&council, s, &[*hand])[0], both);
        }
    }
    assert!(new > 0, "it does something in these spots");
}

/// What a hand is on a board reads the same hand by hand and all at once.
#[test]
fn a_board_keeps_both_labels() {
    let s = spots(400, 30).into_iter().find(|s| s.board().len() == 3).expect("a flop");
    let on = OnBoard::new(s.board());
    let (old, real) = (on.draws(false), on.draws(true));
    assert_eq!((old.0, old.1, old.2), (&on.draw[..], &on.row[..], &on.rows[..]));
    assert!(real.0 != old.0 && real.2.len() <= old.2.len() + 101);
}
