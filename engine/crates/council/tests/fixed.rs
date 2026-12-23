//! The council as a fixed strategy: the same spot always gets the same answer, and nothing hidden has
//! a say in it.

use std::sync::Arc;

use council::agent::{Council, Fixed, Known, Options};
use council::cards::{mask, Starts};
use council::dice::Dice;
use council::fixed::{spot, turned, Asked, Followed};
use council::File;
use lbr::{ActionProbs, PublicState};
use nlhe::{Action, Card, Config, Deal, State};
use rayon::prelude::*;

#[path = "common/toy.rs"]
mod toy;

impl File for toy::Toy {}

fn council(salt: u64) -> Council {
    let options = Options { fixed: Some(Fixed::salted(salt)), notes: false, gate: false, ..Options::default() };
    Council::new(Arc::new(toy::Toy), options)
}

/// Spots where seat 0 to 5 is to act, from hands in which everybody plays the toy file but looser.
fn spots(hands: u64) -> Vec<State> {
    let table = Config::new(&[10_000; 6], 50, 100, 0, 0).expect("a table");
    let mut spots = vec![];
    for hand in 0..hands {
        let mut s = State::from_seed(&table, 1_317_111 * 1000 + hand);
        let mut dice = Dice::new(hand);
        while s.current_player().is_some() {
            spots.push(s.clone());
            let legal = s.legal_actions();
            let mut probs = ActionProbs::new();
            toy::Toy.chances(&PublicState::new(&s), s.hole_cards(s.current_player().unwrap()), &mut probs);
            let action = probs.sample(dice.unit()).expect("a move");
            let stays = action == Action::Fold && dice.unit() < 0.4 && legal.call.is_some();
            s.apply(if stays { Action::Call } else { action }).expect("a legal move");
        }
    }
    spots
}

/// The file's moves with a hand.
fn homes(s: &State, hand: [Card; 2]) -> Vec<Action> {
    let mut probs = ActionProbs::new();
    toy::Toy.chances(&PublicState::new(s), hand, &mut probs);
    probs.as_slice().iter().filter(|x| x.1 > 0.0).map(|x| x.0).collect()
}

fn answers(council: &Council, s: &State, hands: &[[Card; 2]]) -> Vec<Vec<Action>> {
    let s = turned(s);
    let mut followed = Followed::default();
    followed.follow(&s, s.current_player().expect("our turn"));
    let asked: Vec<Asked> = hands.iter().map(|&hand| Asked { hand, homes: homes(&s, hand) }).collect();
    council.answer(&s, &asked, &mut followed, &Known::default())
}

fn answer(council: &Council, s: &State) -> Vec<Action> {
    let us = s.current_player().expect("our turn");
    answers(council, s, &[s.hole_cards(us)]).remove(0)
}

/// The spot with every card nobody sees dealt again, and the flop in another order.
fn blindfold(s: &State, dice: &mut Dice) -> State {
    let us = s.current_player().expect("our turn");
    let mut used = mask(&s.hole_cards(us)) | mask(s.board());
    let mut deal = *s.deal();
    for seat in (0..6).filter(|&p| p != us) {
        deal.hole[seat] = [dice.card(&mut used), dice.card(&mut used)];
    }
    let seen = s.board().len();
    deal.board[seen..].iter_mut().for_each(|c| *c = dice.card(&mut used));
    if seen >= 3 {
        deal.board[..3].rotate_left(1);
    }
    let table = Config::new(&[10_000; 6], 50, 100, 0, 0).expect("a table");
    let mut again = State::new(&table, deal).expect("different cards");
    s.history().iter().for_each(|m| again.apply(m.action).expect("a legal move"));
    again
}

/// The same hand with everybody `by` chairs further.
fn moved(s: &State, by: usize) -> State {
    let table = Config::new(&[10_000; 6], 50, 100, 0, by).expect("a table");
    let hole: Vec<_> = (0..6).map(|p| s.hole_cards((p + 6 - by) % 6)).collect();
    let mut again = State::new(&table, Deal::new(&hole, s.deal().board).expect("the cards")).expect("the cards");
    s.history().iter().for_each(|m| again.apply(m.action).expect("a legal move"));
    again
}

#[test]
fn nothing_hidden_and_no_chair_has_a_say() {
    let council = council(1);
    let spots = spots(60);
    let changed: usize = spots
        .par_iter()
        .enumerate()
        .map(|(i, s)| {
            let first = answer(&council, s);
            let mut dice = Dice::new(i as u64);
            for by in 0..3 {
                let again = moved(&blindfold(s, &mut dice), (i + by) % 6);
                assert_eq!(spot(&turned(&again)), spot(s));
                assert_eq!(answer(&council, &again), first, "spot {i}");
            }
            let us = s.current_player().expect("our turn");
            (first != homes(s, s.hole_cards(us))) as usize
        })
        .sum();
    println!("{} spots, at {changed} another move than the file's", spots.len());
    assert!(spots.len() > 400 && changed > 40, "too little to say anything: {}, {changed}", spots.len());
}

/// Asked for many hands at once, it gives each the answer it gets alone.
#[test]
fn all_hands_at_once_are_the_same_as_one_by_one() {
    let council = council(2);
    let spots: Vec<State> = spots(200).into_iter().step_by(61).collect();
    let changed: usize = spots
        .par_iter()
        .enumerate()
        .map(|(i, s)| {
            let board = mask(s.board());
            let free = Starts::get().hands.iter().copied().filter(|h| board & mask(h) == 0);
            let hands: Vec<[Card; 2]> = free.skip(i % 9).step_by(9).collect();
            let together = answers(&council, s, &hands);
            for (hand, together) in hands.iter().zip(&together) {
                assert_eq!(&answers(&council, s, &[*hand])[0], together, "spot {i}, {hand:?}");
            }
            hands.iter().zip(&together).filter(|(h, x)| homes(s, **h) != **x).count()
        })
        .sum();
    println!("{} spots, {changed} hands with another move than the file's", spots.len());
    assert!(changed > 100, "too little to say anything: {changed}");
}
