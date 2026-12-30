//! Only the first pages of a file: one file up to a street, and another after it.
//!
//! A strong stranger's file is a guess in the notes ([`crate::agent::Council::with_strangers`]), and a big one: what it says of the river, and the card groups that it needs there,
//! are nearly all of it. [`Split`] asks it only up to a street and our own file after it, so that the rest needn't be carried. `docs/research/runs/council/carried_files/README.md`.
//!
//! [`told`] is the measure for a hand that is over: how likely each player's moves were by another file, whole and cut after each street.

use std::sync::Arc;

use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, State};

use crate::cards::{mask, Starts, HANDS};
use crate::flat::by_kind;
use crate::reading::LEAST_OF_FILE;
use crate::spot::Did;
use crate::File;

/// `first` on the streets before `until` (1: only before the flop, 2: up to the flop, 3: up to the turn), `rest` from there on.
pub struct Split {
    first: Arc<dyn File>,
    rest: Arc<dyn File>,
    until: usize,
}

impl Split {
    pub fn new(first: Arc<dyn File>, rest: Arc<dyn File>, until: usize) -> Split {
        assert!((1..=3).contains(&until), "a file is cut before the flop, the turn or the river");
        Split { first, rest, until }
    }

    fn at(&self, public: &PublicState<'_>) -> &dyn File {
        if public.street().index() < self.until { &*self.first } else { &*self.rest }
    }
}

impl Strategy for Split {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        self.at(public).action_probs(public, hole, out)
    }

    fn action_prob_for_range(&self, public: &PublicState<'_>, action: Action, hands: &[[Card; 2]], out: &mut [f64]) {
        self.at(public).action_prob_for_range(public, action, hands, out)
    }
}

impl File for Split {
    fn chances(&self, public: &PublicState<'_>, hand: [Card; 2], out: &mut ActionProbs) {
        self.at(public).chances(public, hand, out)
    }

    fn chances_of_each(&self, public: &PublicState<'_>, hands: &[[Card; 2]], out: &mut ActionProbs, each: &mut dyn FnMut(usize, &ActionProbs)) {
        self.at(public).chances_of_each(public, hands, out, each)
    }

    fn has_gaps(&self) -> bool {
        self.first.has_gaps() || self.rest.has_gaps()
    }

    fn unstored(&self, public: &PublicState<'_>, hands: &[[Card; 2]], out: &mut [bool]) {
        self.at(public).unstored(public, hands, out)
    }
}

/// The hand is over at `s`: how likely each of `others` was to act as each player did, by seat; for each file four numbers: whole, and cut before the flop, the turn and the river,
/// with `ours` after the cut. Counted as [`crate::flat::told`] does. A file that holds only its first pages counts as cut there in all four.
pub fn told(s: &State, us: usize, up: &[bool], ours: &dyn File, others: &[&dyn File]) -> Vec<Option<Vec<[f64; 4]>>> {
    let hands = &Starts::get().hands;
    let config = nlhe::Config::new(s.starting_stacks(), s.small_blind(), s.big_blind(), s.ante(), s.button());
    let mut at = State::new(&config.expect("a hand that was played"), *s.deal()).expect("the same cards");
    let dead = mask(&s.hole_cards(us)) | mask(s.board());
    let of = |seat: usize| -> Vec<[Card; 2]> {
        if up[seat] { vec![hands[Starts::get().at(s.hole_cards(seat))]] } else { (0..HANDS).filter(|&i| dead & mask(&hands[i]) == 0).map(|i| hands[i]).collect() }
    };
    /// A player's hands, and by file and hand the four products.
    type Held = (Vec<[Card; 2]>, Vec<Vec<[f64; 4]>>);
    let mut players: Vec<Option<Held>> = vec![None; s.num_players()];
    for m in s.history() {
        let seat = m.seat as usize;
        if seat != us {
            let (held, all) = players[seat].get_or_insert_with(|| {
                let held = of(seat);
                let ones = vec![vec![[1.0; 4]; held.len()]; others.len()];
                (held, ones)
            });
            let public = PublicState::new(&at);
            let ask = |file: &dyn File| {
                let mut chances = by_kind(&at, Did::of(m.action), file, held).0;
                chances.iter_mut().for_each(|x| *x = x.max(LEAST_OF_FILE));
                if file.has_gaps() {
                    let mut gaps = vec![false; held.len()];
                    file.unstored(&public, held, &mut gaps);
                    chances.iter_mut().zip(gaps).filter(|x| x.1).for_each(|(x, _)| *x = 1.0);
                }
                chances
            };
            let street = public.street().index();
            let by_us = if street > 0 { ask(ours) } else { vec![1.0; held.len()] };
            for (file, all) in others.iter().zip(all) {
                // What a file with only its first pages doesn't say, ours says.
                let of_file = if street < file.until() { ask(*file) } else { by_us.clone() };
                for ((four, mine), other) in all.iter_mut().zip(&by_us).zip(of_file) {
                    four[0] *= other;
                    (1..4).for_each(|until| four[until] *= if street < until { other } else { *mine });
                }
            }
        }
        at.apply(m.action).expect("a legal move");
    }
    let mean = |x: Vec<[f64; 4]>| -> [f64; 4] { std::array::from_fn(|k| x.iter().map(|x| x[k]).sum::<f64>() / x.len() as f64) };
    players.into_iter().map(|x| x.map(|(_, all)| all.into_iter().map(mean).collect())).collect()
}
