//! How well a kind of model fits a player, measured against what the kind itself expected.
//!
//! Bits lost say little by themselves: a player who does many different things costs even the right model many bits. **Surprise** is bits lost above
//! what the model itself expected to lose. It is 0 on average if the model is right, and grows with every hand if it isn't.
//!
//! Two things are counted for each player, by kind. The moves: fold, stay in or raise, as the kind foresaw them from the public hand alone. And the hands that were
//! turned up: how likely the kind thought just that hand after those moves. Off unless a trial asks for it ([`crate::agent::Trial::log`], [`crate::agent::Trial::judge`]).

use crate::cards::{mask, Starts, HANDS, STARTS};
use crate::models::{Boards, Model};
use crate::spot::{Did, Seen};

/// The part of a forecast that is spread evenly, so that no single move or hand is a surprise without end.
const EVEN: f64 = 0.02;

/// Surprises of one sort, added up.
#[derive(Clone, Copy, Debug, Default, PartialEq)]
pub struct Sum {
    /// How many were counted.
    pub count: f64,
    /// Bits lost above what was expected.
    pub bits: f64,
    /// How far the sum strays if the model is right: its variance.
    pub variance: f64,
}

impl Sum {
    pub fn add(&mut self, x: Sum) {
        self.count += x.count;
        self.bits += x.bits;
        self.variance += x.variance;
    }

    /// `happened` is one of `chances`, which add up to 1.
    fn see(&mut self, chances: impl Iterator<Item = f64> + Clone, happened: f64) {
        let bits = |p: f64| if p > 0.0 { -p.log2() } else { 0.0 };
        let (mean, square) = chances.fold((0.0, 0.0), |(m, s), p| (m + p * bits(p), s + p * bits(p).powi(2)));
        self.add(Sum { count: 1.0, bits: bits(happened) - mean, variance: square - mean * mean });
    }
}

/// What one kind of model made of a player so far.
#[derive(Clone, Copy, Debug, Default, PartialEq)]
pub struct Surprise {
    pub moves: Sum,
    pub hands: Sum,
    /// The bits of both, added up hand by hand and never below 0. A player who always makes the likeliest move of a kind loses fewer bits than the kind expects; what is saved that way
    /// pays for nothing later ([`crate::agent::Trial::fits`]).
    pub far: f64,
}

/// The surprises of a player, by kind.
#[derive(Clone, Debug, Default, PartialEq)]
pub struct Surprises(pub Vec<Surprise>);

/// The chances of folding and of raising, by hand. Before the flop the models only know starting hands.
fn fold_and_raise(model: &Model, boards: &Boards, o: &Seen, range: &[f64]) -> (f64, f64, f64) {
    let starts = Starts::get();
    let sum = |by: &[f64], weights: &[f64]| by.iter().zip(weights).map(|(x, w)| x * w).sum::<f64>();
    if o.street > 0 {
        let [fold, raise] = model.fold_and_raise(boards, o, range);
        return (sum(&fold, range), sum(&raise, range), range.iter().sum());
    }
    let mut by_start = [0.0; STARTS];
    range.iter().zip(&starts.start).for_each(|(w, &s)| by_start[s as usize] += w);
    let [fold, raise] = model.fold_and_raise(boards, o, &by_start);
    (sum(&fold, &by_start), sum(&raise, &by_start), by_start.iter().sum())
}

impl Surprise {
    /// A hand is over in which the player was `seen` doing all this. `asked`: the models of the kind and how much each counted before the hand. `dead`: cards
    /// the player can't have held. `shown`: the hand, by its number, if it was turned up.
    pub fn add<'a>(&mut self, asked: impl Iterator<Item = (&'a Model, f64)>, boards: &Boards, seen: &[Seen], dead: u64, shown: Option<usize>) {
        let before = self.moves.bits + self.hands.bits;
        self.see(asked, boards, seen, dead, shown);
        self.far = (self.far + (self.moves.bits + self.hands.bits - before)).max(0.0);
    }

    fn see<'a>(&mut self, asked: impl Iterator<Item = (&'a Model, f64)>, boards: &Boards, seen: &[Seen], dead: u64, shown: Option<usize>) {
        if seen.is_empty() {
            return;
        }
        let starts = Starts::get();
        // By model: how much it counts, and the chance of each hand to have done all so far.
        let mut models: Vec<(&Model, Vec<f64>)> = asked
            .filter(|x| x.1 > 1e-6)
            .map(|(model, weight)| (model, starts.hands.iter().map(|h| if dead & mask(h) == 0 { weight } else { 0.0 }).collect()))
            .collect();
        for o in seen {
            let (mut fold, mut raise, mut all) = (0.0, 0.0, 0.0);
            for (model, range) in &models {
                let x = fold_and_raise(model, boards, o, range);
                (fold, raise, all) = (fold + x.0, raise + x.1, all + x.2);
            }
            if all <= 0.0 {
                return;
            }
            let ways = 1.0 + !o.facts.free() as u8 as f64 + o.facts.can_raise as u8 as f64;
            if ways > 1.0 {
                let even = |x: f64, may: bool| if may { (1.0 - EVEN) * (x / all).clamp(0.0, 1.0) + EVEN / ways } else { 0.0 };
                let (fold, raise) = (even(fold, !o.facts.free()), even(raise, o.facts.can_raise));
                let chances = [fold, (1.0 - fold - raise).max(1e-9), raise];
                let did = match o.did {
                    Did::Fold => 0,
                    Did::Check | Did::Call => 1,
                    Did::Raise => 2,
                };
                self.moves.see(chances.into_iter(), chances[did]);
            }
            models.iter_mut().for_each(|(model, range)| model.weigh(boards, o, range));
        }
        let Some(shown) = shown else { return };
        let mut range = vec![0.0; HANDS];
        models.iter().for_each(|(_, x)| range.iter_mut().zip(x).for_each(|(sum, w)| *sum += w));
        let (all, live) = (range.iter().sum::<f64>(), starts.hands.iter().filter(|h| dead & mask(&h[..]) == 0).count() as f64);
        let even = |i: usize| {
            let may = dead & mask(&starts.hands[i]) == 0;
            let x = if all > 0.0 { range[i] / all } else { 1.0 / live };
            if may { (1.0 - EVEN) * x + EVEN / live } else { 0.0 }
        };
        self.hands.see((0..HANDS).map(even), even(shown));
    }
}

impl Surprises {
    /// As one word, and back: seven numbers for each kind. A word of before December 30, 2026 has six, without [`Surprise::far`], and there the sums say how far it is.
    pub fn words(&self) -> String {
        let of = |x: &Surprise| [x.moves, x.hands].iter().map(|s| format!("{:?},{:?},{:?}", s.count, s.bits, s.variance)).chain([format!("{:?}", x.far)]).collect::<Vec<_>>().join(",");
        self.0.iter().map(of).collect::<Vec<_>>().join(";")
    }

    pub fn of_words(words: &str) -> Option<Surprises> {
        let kind = |x: &str| {
            let numbers: Vec<f64> = x.split(',').map(|x| x.trim().parse().ok()).collect::<Option<_>>()?;
            let &[a, b, c, d, e, f, ref far @ ..] = &numbers[..] else { return None };
            let far = match far {
                [] => (b + e).max(0.0),
                &[far] => far,
                _ => return None,
            };
            Some(Surprise { moves: Sum { count: a, bits: b, variance: c }, hands: Sum { count: d, bits: e, variance: f }, far })
        };
        words.split(';').map(kind).collect::<Option<Vec<_>>>().map(Surprises)
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    /// Over all that can happen, each as often as the model says, the surprise is 0 and its square the variance.
    #[test]
    fn a_model_that_is_right_is_not_surprised_on_average() {
        let chances = [0.7, 0.25, 0.05];
        let (mut mean, mut square, mut variance) = (0.0, 0.0, 0.0);
        for p in chances {
            let mut sum = Sum::default();
            sum.see(chances.into_iter(), p);
            mean += p * sum.bits;
            square += p * sum.bits * sum.bits;
            variance = sum.variance;
        }
        assert!(mean.abs() < 1e-12 && (square - variance).abs() < 1e-12, "{mean} {square} {variance}");
    }

    #[test]
    fn words_are_read_back() {
        let one = Surprise { moves: Sum { count: 3.0, bits: -0.25, variance: 1.5 }, hands: Sum { count: 1.0, bits: 1.0 / 3.0, variance: 0.1 }, far: 0.7 };
        let all = Surprises(vec![one, Surprise::default()]);
        assert_eq!(Surprises::of_words(&all.words()), Some(all));
        assert_eq!(Surprises::of_words("1,2,3"), None);
        assert_eq!(Surprises::of_words("1,2,3,4,5,6,7,8"), None);
        let far = |words| Surprises::of_words(words).map(|x| x.0[0].far);
        assert_eq!((far("1,2,3,4,5,6"), far("1,2,3,4,-5,6"), far("1,2,3,4,5,6,1.5")), (Some(7.0), Some(0.0), Some(1.5)));
    }
}
