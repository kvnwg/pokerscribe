//! Reading one hand: what everybody still in was seen doing, and what it says about their cards.

use nlhe::{Action, Card, State};

use crate::cards::{mask, Starts, HANDS};
use crate::models::{range, Boards, Drawer, Model};
use crate::rule::{Suspects, Table};
use crate::spot::{Did, Facts, Seen, SEATS};
use crate::File;

/// The least chance our own file gives to anything another player does.
const LEAST_OF_FILE: f64 = 0.002;

/// Which of our moves in the hand is next (the first is 1).
pub fn turn(s: &State, us: usize) -> u64 {
    1 + s.history().iter().filter(|m| m.seat as usize == us).count() as u64
}

/// Multiplies each hand's weight by the chance that our own file does `did` with it at `s`, a raise
/// being whatever isn't something else, whatever its size. Hands with a card of the board get 0.
pub(crate) fn weigh_as_file(s: &State, did: Did, file: &dyn File, weights: &mut [f32]) {
    let hands = &Starts::get().hands;
    let board = mask(s.board());
    for (w, h) in weights.iter_mut().zip(hands) {
        if board & mask(h) != 0 {
            *w = 0.0;
        }
    }
    let live: Vec<usize> = (0..HANDS).filter(|&i| weights[i] != 0.0).collect();
    let held: Vec<[Card; 2]> = live.iter().map(|&i| hands[i]).collect();
    let kinds: &[Action] = match did {
        Did::Raise if Facts::of(s).free() => &[Action::Check],
        Did::Raise => &[Action::Fold, Action::Call],
        Did::Fold => &[Action::Fold],
        Did::Check => &[Action::Check],
        Did::Call => &[Action::Call],
    };
    let public = lbr::PublicState::new(s);
    let (mut chance, mut one) = (vec![0.0; held.len()], vec![0.0; held.len()]);
    for &kind in kinds {
        file.action_prob_for_range(&public, kind, &held, &mut one);
        chance.iter_mut().zip(&one).for_each(|(sum, x)| *sum += x);
    }
    for (&i, x) in live.iter().zip(chance) {
        let x = if did == Did::Raise { 1.0 - x } else { x };
        weights[i] *= x.max(LEAST_OF_FILE) as f32;
    }
}

/// What the table saw in this hand.
#[derive(Default)]
pub struct Reading {
    pub(crate) boards: Boards,
    /// By seat.
    pub(crate) seen: [Vec<Seen>; SEATS],
    /// How likely our own file would hold each hand and act as this seat did; `None` before it
    /// has acted.
    pub(crate) as_file: [Option<Vec<f32>>; SEATS],
    /// Moves of the hand already read.
    read: usize,
}

impl Reading {
    /// Reads the moves of `s` it hasn't read yet. Only the board and the moves are looked at.
    pub fn follow(&mut self, s: &State, us: usize, file: &dyn File) {
        let config = nlhe::Config::new(s.starting_stacks(), s.small_blind(), s.big_blind(), s.ante(), s.button());
        let mut at = State::new(&config.expect("a hand that was played"), *s.deal()).expect("the same cards");
        for (k, m) in s.history().iter().enumerate() {
            if k >= self.read && m.seat as usize != us {
                self.watch(&at, m.action, file);
            }
            at.apply(m.action).expect("a legal move");
        }
        self.read = s.history().len();
        self.boards.see(s.board());
    }

    /// The player to act in `s` does `action`.
    fn watch(&mut self, s: &State, action: Action, file: &dyn File) {
        let p = s.current_player().expect("somebody is to act");
        self.boards.see(s.board());
        self.seen[p].push(Seen::new(s, action));
        weigh_as_file(s, Did::of(action), file, self.as_file[p].get_or_insert_with(|| vec![1.0; HANDS]));
    }

    /// The mean of a seat's weights as a copy of our file over the hands without a card of `dead`:
    /// the chance our file had of acting as this seat did.
    pub(crate) fn chance_of_file(&self, seat: usize, dead: u64) -> f64 {
        let Some(weights) = &self.as_file[seat] else { return 1.0 };
        let free = weights.iter().zip(&Starts::get().hands).filter(|(_, h)| dead & mask(&h[..]) == 0);
        let (sum, count) = free.fold((0.0, 0.0), |(sum, n), (&w, _)| (sum + w as f64, n + 1.0));
        sum / count
    }

    /// What `asked` (by kind, then by seat: the models a player may be and how much each counts)
    /// say about everybody still in at `s`, where we are to act. The second part: by kind and seat
    /// of `live`, how likely those models were to act as the seat did.
    pub fn table<'a>(&self, s: &State, asked: &[[Vec<(&'a Model, f64)>; SEATS]]) -> (Table<'a>, Vec<Vec<f64>>) {
        let us = s.current_player().expect("our turn");
        let dead = mask(&s.hole_cards(us)) | mask(s.board());
        let hands = &Starts::get().hands;
        let free = |i: usize| if dead & mask(&hands[i]) == 0 { 1.0 } else { 0.0 };
        let live: Vec<usize> = (0..s.num_players()).filter(|&p| p != us && !s.is_folded(p)).collect();
        let mut chances = vec![];
        let mut suspects = vec![];
        for seats in asked {
            let mut of_kind = vec![];
            let mut chance = vec![];
            for &p in &live {
                let (mut sum, mut all) = (0.0, 0.0);
                let mut who: Suspects = vec![];
                for &(model, weight) in &seats[p] {
                    let (range, likely) = range(model, &self.boards, &self.seen[p], dead);
                    sum += weight * likely;
                    all += weight;
                    if likely > 0.0 {
                        who.push((model, weight * likely, Drawer::new(range.into_iter())));
                    }
                }
                if who.is_empty() {
                    // None of them could have acted so: any hand, then.
                    who.push((seats[p][0].0, 1.0, Drawer::new((0..HANDS).map(free))));
                }
                of_kind.push(who);
                chance.push(sum / all);
            }
            suspects.push(of_kind);
            chances.push(chance);
        }
        let copy = |&p: &usize| {
            let weight = |i: usize| self.as_file[p].as_ref().map_or(1.0, |w| w[i] as f64) * free(i);
            Drawer::new((0..HANDS).map(weight))
        };
        let copies = live.iter().map(copy).collect();
        (Table { us, live, suspects, copies }, chances)
    }
}
