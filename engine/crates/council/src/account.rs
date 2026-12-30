//! What a player has paid. With `pays=PRICE` the council may act only while the account of everybody still in covers
//! the price of the hand, so that somebody who only acts weak has to give the chips away first.
//!
//! Only hands whose cards were turned up are booked, and only moves our file wouldn't make: worse than every one it
//! would make with that hand, by the difference to the worst of them, or better than every one, by the difference to the best,
//! which is taken off. The worth of a move is what it wins if everybody plays on by our file, the others' cards being drawn
//! from what our file would hold after their moves. Their real cards would be wrong: a bluff would count as a
//! gift when it is called, and nobody would see the same bluff when it works.
//!
//! A hand books nothing, neither a gift nor a gain, if at one of the player's moves our file has no stored answer for its cards
//! ([`crate::gaps`]): there are no moves of ours to compare with.

use lbr::{ActionProbs, PublicState};
use nlhe::{Action, Config, State};

use crate::cards::Starts;
use crate::dice::{mix, Dice};
use crate::fixed::{spot, turned};
use crate::gaps::unstored;
use crate::playout::{against_copies, dealt, lost};
use crate::reading::Reading;
use crate::File;

/// A move of our file with less chance than this isn't one it would make.
pub const WOULD: f64 = 0.05;
/// Deals for each move that is priced.
pub const DEALS: u64 = 400;

/// What a move is worth less than our file's, in chips.
#[derive(Clone, Debug, Default)]
pub struct Compared {
    /// Than the average of them, and this figure's variance.
    pub mean: f64,
    pub variance: f64,
    /// By move of our file: its chance, how much more it is worth, and that figure's variance. Empty if the file
    /// has only this one move.
    pub moves: Vec<(f64, f64, f64)>,
}

impl Compared {
    fn would(&self, line: f64) -> impl Iterator<Item = (f64, f64)> + '_ {
        self.moves.iter().filter(move |x| x.0 >= line).map(|x| (x.1, x.2))
    }

    /// What it gives away against the worst move our file would make (a chance of `line` or more), and that figure's
    /// variance: 0 if it isn't worse than all of them.
    pub fn gift(&self, line: f64) -> (f64, f64) {
        let worst = self.would(line).min_by(|a, b| a.0.total_cmp(&b.0));
        worst.filter(|x| x.0 > 0.0).unwrap_or_default()
    }

    /// What it wins more than the best move our file would make, or 0.
    pub fn gain(&self, line: f64) -> f64 {
        let best = self.would(line).max_by(|a, b| a.0.total_cmp(&b.0));
        best.map_or(0.0, |x| (-x.0).max(0.0))
    }
}

/// What `did` is worth at `s` beside our file's moves with that hand, over `n` deals. `reading` is that of the
/// player to act.
pub fn compare(s: &State, did: Action, reading: &mut Reading, file: &dyn File, seed: u64, n: u64) -> Compared {
    let us = s.current_player().expect("a decision");
    reading.follow(s, us, file);
    let mut probs = ActionProbs::new();
    file.chances(&PublicState::new(s), s.hole_cards(us), &mut probs);
    let all: f64 = probs.as_slice().iter().map(|x| x.1.max(0.0)).sum();
    let mut moves: Vec<(Action, f64)> =
        probs.as_slice().iter().map(|x| (x.0, x.1.max(0.0) / all)).filter(|x| x.1 > 1e-9).collect();
    if moves.len() == 1 && moves[0].0 == did {
        return Compared::default();
    }
    let own = moves.iter().position(|x| x.0 == did).unwrap_or(moves.len());
    if own == moves.len() {
        moves.push((did, 0.0));
    }
    let (table, _) = reading.table(s, &[]);
    let mut worth = vec![0.0; moves.len()];
    let (mut sum, mut squares) = (0.0, 0.0);
    // by move of the file: what the player's move is worth less, and its square
    let mut less = vec![(0.0, 0.0); moves.len()];
    for hand in 0..n {
        let deal = dealt(s, us, &table.live, &mut Dice::new(mix(seed, hand)), |k, _| &table.copies[k]);
        for (worth, &(action, _)) in worth.iter_mut().zip(&moves) {
            *worth = if action == Action::Fold {
                lost(s, us)
            } else {
                let mut after = deal.clone();
                after.apply(action).expect("a legal move");
                against_copies(after, us, file, mix(seed ^ 0xABCD, hand), &mut probs)
            };
        }
        let mut one = 0.0;
        for ((x, &w), &(_, chance)) in less.iter_mut().zip(&worth).zip(&moves) {
            let d = w - worth[own];
            one += chance * d;
            x.0 += d;
            x.1 += d * d;
        }
        sum += one;
        squares += one * one;
    }
    let n = n as f64;
    let read = |(sum, squares): (f64, f64)| (sum / n, (squares / n - (sum / n).powi(2)) / (n - 1.0));
    let (mean, variance) = read((sum, squares));
    let of = |(x, m): ((f64, f64), &(Action, f64))| (m.1, read(x).0, read(x).1);
    Compared { mean, variance, moves: less.into_iter().zip(&moves).map(of).collect() }
}

/// What `seat`, whose cards were turned up at the end `s`, gave away in the hand, less what it won by moves better than
/// our file's: big blinds, below 0 if it won more.
pub fn paid(s: &State, seat: usize, file: &dyn File, salt: u64) -> f64 {
    whole(s, &by_move(s, seat, file, salt))
}

/// What the moves of [`by_move`] come to, in big blinds.
fn whole(s: &State, moves: &[(usize, f64)]) -> f64 {
    moves.iter().fold(0.0, |sum, x| sum + x.1) / s.big_blind() as f64
}

/// The same twice: all of the player's moves, and only those made after `us` had folded, which nobody gave to us ([`crate::agent::Clean`]).
pub fn paid_apart(s: &State, seat: usize, us: usize, file: &dyn File, salt: u64) -> [f64; 2] {
    let mut moves = by_move(s, seat, file, salt);
    let all = whole(s, &moves);
    let folded = s.history().iter().position(|m| m.seat as usize == us && m.action == Action::Fold).unwrap_or(usize::MAX);
    moves.retain(|x| x.0 > folded);
    [all, whole(s, &moves)]
}

/// By move of `seat`, with its place in the hand: what it gave away less what it won, in chips. None if the hand books nothing.
fn by_move(s: &State, seat: usize, file: &dyn File, salt: u64) -> Vec<(usize, f64)> {
    let table = Config::new(s.starting_stacks(), s.small_blind(), s.big_blind(), s.ante(), s.button());
    let mut at = State::new(&table.expect("a hand that was played"), *s.deal()).expect("the same cards");
    let mut reading = Reading::default();
    let hole = s.hole_cards(seat);
    let hand = Starts::get().at(hole) as u64;
    let mut moves = vec![];
    for (place, m) in s.history().iter().enumerate() {
        if m.seat as usize == seat {
            if unstored(file, &at, &[hole])[0] {
                return vec![];
            }
            let seed = mix(mix(salt ^ 0x9A1D, spot(&turned(&at))), hand);
            let compared = compare(&at, m.action, &mut reading, file, seed, DEALS);
            moves.push((place, compared.gift(WOULD).0 - compared.gain(WOULD)));
        }
        at.apply(m.action).expect("a legal move");
    }
    moves
}
