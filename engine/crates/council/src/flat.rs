//! A third answer for the notes ([`crate::notes`]): "strong, but not one of us". They know two, "one of the weak kinds" and "our own file", and a strong player who isn't us is
//! neither. The cheapest guess at him needs no second file: our own file, less sure of itself. `docs/research/runs/council/strong_stranger/README.md`.
//!
//! A guess ([`Flat`]) takes the chances that our file gives a fold, a check, a call and a raise, whatever its size, to a power below 1, makes them add up to one again, and gives
//! every move that the rules allow a small part. What our file does most he does most too, but a move that we hardly ever make isn't as strange from him.
//!
//! Here is the measure only: [`told`] says after a hand how likely each guess was to act as a player did, counted as the notes count our own file.

use lbr::PublicState;
use nlhe::{Action, Card, State};

use crate::cards::{mask, Starts, HANDS};
use crate::reading::LEAST_OF_FILE;
use crate::spot::Did;
use crate::File;

/// Our file, less sure of itself.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Flat {
    /// Each chance to this power. 1: our file as it is. 0: every kind of move alike.
    pub power: f64,
    /// This part of all chances is shared out equally among the kinds of move that the rules allow.
    pub slip: f64,
}

impl Flat {
    /// `POWER:SLIP`.
    pub fn parse(text: &str) -> Option<Flat> {
        let (power, slip) = text.split_once(':')?;
        let flat = Flat { power: power.parse().ok()?, slip: slip.parse().ok()? };
        ((0.0..=1.0).contains(&flat.power) && (0.0..=1.0).contains(&flat.slip)).then_some(flat)
    }

    /// How likely the guess is to make the move that our file makes with the chance `did`, where `others` are those of the other kinds of move the rules allow.
    fn chance(&self, did: f64, others: &[f64]) -> f64 {
        let flat = |x: f64| if self.power == 1.0 { x } else { x.max(0.0).powf(self.power) };
        let mine = flat(did);
        let all = mine + others.iter().map(|&x| flat(x)).sum::<f64>();
        let part = if all > 0.0 { mine / all } else { 0.0 };
        (1.0 - self.slip) * part + self.slip / (1 + others.len()) as f64
    }
}

/// What our file does with each of `held` at a spot, by kind of move: the chance of `did`, and the chances of the other kinds that the rules allow. A raise is whatever isn't
/// something else.
pub(crate) fn by_kind(s: &State, did: Did, file: &dyn File, held: &[[Card; 2]]) -> (Vec<f64>, Vec<Vec<f64>>) {
    let public = PublicState::new(s);
    let legal = s.legal_actions();
    let ask = |action| {
        let mut out = vec![0.0; held.len()];
        file.action_prob_for_range(&public, action, held, &mut out);
        out
    };
    let quiet: Vec<(Did, Vec<f64>)> = if legal.check { vec![(Did::Check, ask(Action::Check))] } else { vec![(Did::Fold, ask(Action::Fold)), (Did::Call, ask(Action::Call))] };
    let mut kinds = quiet;
    if legal.raise.is_some() || did == Did::Raise {
        let rest = (0..held.len()).map(|i| (1.0 - kinds.iter().map(|x| x.1[i]).sum::<f64>()).max(0.0)).collect();
        kinds.push((Did::Raise, rest));
    }
    let at = kinds.iter().position(|x| x.0 == did);
    let mine = at.map_or_else(|| vec![0.0; held.len()], |k| kinds.swap_remove(k).1);
    (mine, kinds.into_iter().map(|x| x.1).collect())
}

/// The hand is over at `s`: how likely our file was to act as each player did, and after it each of `guesses`, by seat. `up`: whose cards were turned up. Counted as in
/// [`crate::notes::Notes::add`]: a player's own hand if it was shown, else all hands that neither we nor the board can hold; no move less likely than the file's floor. Players who
/// never acted, and we ourselves, get nothing.
pub fn told(s: &State, us: usize, up: &[bool], file: &dyn File, guesses: &[Flat]) -> Vec<Option<Vec<f64>>> {
    let hands = &Starts::get().hands;
    let config = nlhe::Config::new(s.starting_stacks(), s.small_blind(), s.big_blind(), s.ante(), s.button());
    let mut at = State::new(&config.expect("a hand that was played"), *s.deal()).expect("the same cards");
    let dead = mask(&s.hole_cards(us)) | mask(s.board());
    let of = |seat: usize| -> Vec<usize> {
        if up[seat] { vec![Starts::get().at(s.hole_cards(seat))] } else { (0..HANDS).filter(|&i| dead & mask(&hands[i]) == 0).collect() }
    };
    let mut weights: Vec<Option<(Vec<[Card; 2]>, Vec<Vec<f64>>)>> = vec![None; s.num_players()];
    for m in s.history() {
        let seat = m.seat as usize;
        if seat != us {
            let (held, weights) = weights[seat].get_or_insert_with(|| {
                let held: Vec<[Card; 2]> = of(seat).into_iter().map(|i| hands[i]).collect();
                let ones = vec![vec![1.0; held.len()]; 1 + guesses.len()];
                (held, ones)
            });
            let (mine, others) = by_kind(&at, Did::of(m.action), file, held);
            let mut gaps = vec![false; held.len()];
            if file.has_gaps() {
                file.unstored(&PublicState::new(&at), held, &mut gaps);
            }
            for i in (0..held.len()).filter(|&i| !gaps[i]) {
                let rest: Vec<f64> = others.iter().map(|x| x[i]).collect();
                weights[0][i] *= mine[i].max(LEAST_OF_FILE);
                for (w, guess) in weights[1..].iter_mut().zip(guesses) {
                    w[i] *= guess.chance(mine[i], &rest).max(LEAST_OF_FILE);
                }
            }
        }
        at.apply(m.action).expect("a legal move");
    }
    let mean = |x: Vec<f64>| x.iter().sum::<f64>() / x.len() as f64;
    weights.into_iter().map(|x| x.map(|(_, weights)| weights.into_iter().map(mean).collect())).collect()
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn a_guess_shares_out_the_same_chances() {
        let file = [0.90, 0.099, 0.001];
        for (power, slip) in [(1.0, 0.0), (0.6, 0.0), (0.4, 0.02), (1.0, 0.1), (0.0, 0.0)] {
            let flat = Flat { power, slip };
            let all: Vec<f64> = (0..3).map(|k| flat.chance(file[k], &[file[(k + 1) % 3], file[(k + 2) % 3]])).collect();
            assert!((all.iter().sum::<f64>() - 1.0).abs() < 1e-12, "{all:?}");
            assert!(all[0] >= all[1] && all[1] >= all[2], "{all:?}");
            assert!(all[2] >= file[2] - 1e-12 && all[0] <= file[0] + 1e-12, "{all:?}");
        }
        let same = Flat { power: 1.0, slip: 0.0 };
        assert_eq!(same.chance(0.25, &[0.5, 0.25]), 0.25);
        // Nothing to choose from but one move, and a move that the file never makes.
        assert_eq!(Flat { power: 0.5, slip: 0.1 }.chance(1.0, &[]), 1.0);
        assert_eq!(Flat { power: 0.5, slip: 0.0 }.chance(0.0, &[1.0]), 0.0);
        assert!((Flat { power: 0.5, slip: 0.1 }.chance(0.0, &[1.0]) - 0.05).abs() < 1e-12);
    }

    #[test]
    fn a_guess_is_read() {
        assert_eq!(Flat::parse("0.6:0.02"), Some(Flat { power: 0.6, slip: 0.02 }));
        for wrong in ["0.6", "1.1:0", "-0.1:0", "0.5:2", "a:0", ""] {
            assert_eq!(Flat::parse(wrong), None, "{wrong}");
        }
    }
}
