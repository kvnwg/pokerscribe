//! Notes on the players of a session: how well each model foretold what a player did, and how well
//! our own file did. With them the council asks the models that fit a player best, and only once
//! it is clear that the player isn't like us. Nothing outlives the session.

use nlhe::State;

use crate::cards::{mask, Starts};
use crate::models::{likely_before, range, Model};
use crate::reading::Reading;

/// The surest a player must be unlike us before the council may act.
pub const GATE: f64 = 0.95;
/// A single hand can't speak louder than this against a model.
const LEAST_HAND: f64 = 1e-3;
/// With the cards shown, a single move can't speak louder than this.
const LEAST_SHOWN: f64 = 0.02;

/// The notes on one player.
#[derive(Clone, Debug, PartialEq)]
pub struct Notes {
    /// By kind, then by model: the logarithm of the chance of all it was seen doing.
    pub(crate) models: Vec<Vec<f64>>,
    /// The same for our own file.
    pub(crate) file: f64,
    /// How sure it is that the player isn't like us, where no hand may say more than so much
    /// ([`Notes::add_capped`]): the logarithm of the odds.
    pub(crate) sure: f64,
}

impl Notes {
    pub fn new(library: &[Vec<Model>]) -> Notes {
        Notes {
            models: library.iter().map(|kind| vec![0.0; kind.len()]).collect(),
            file: 0.0,
            sure: 0.0,
        }
    }

    /// As one line of numbers, and back.
    pub fn line(&self) -> String {
        let all = [&self.sure, &self.file].into_iter().chain(self.models.iter().flatten());
        all.map(|x| format!("{x:?}")).collect::<Vec<_>>().join(" ")
    }

    pub fn of_line(line: &str, library: &[Vec<Model>]) -> Result<Notes, String> {
        let numbers: Result<Vec<f64>, _> = line.split_whitespace().map(str::parse).collect();
        let numbers = numbers.map_err(|e| format!("notes: {e}"))?;
        let mut notes = Notes::new(library);
        let places = notes.models.iter().map(|x| x.len()).sum::<usize>() + 2;
        if numbers.len() != places {
            return Err(format!("notes on {} models, the council has {}", numbers.len().saturating_sub(2), places - 2));
        }
        (notes.sure, notes.file) = (numbers[0], numbers[1]);
        notes.models.iter_mut().flatten().zip(&numbers[2..]).for_each(|(x, &n)| *x = n);
        Ok(notes)
    }

    /// How much each model of a kind counts: 1 for the one that fits best.
    pub fn weights(&self, kind: usize) -> Vec<f64> {
        let best = self.models[kind].iter().copied().fold(f64::MIN, f64::max);
        self.models[kind].iter().map(|x| (x - best).exp()).collect()
    }

    /// How much better a kind foretold the player than our own file did, before this hand.
    pub fn odds(&self, kind: usize) -> f64 {
        self.log_odds(kind).exp()
    }

    fn log_odds(&self, kind: usize) -> f64 {
        let models = &self.models[kind];
        let best = models.iter().copied().fold(f64::MIN, f64::max);
        let mean = models.iter().map(|x| (x - best).exp()).sum::<f64>() / models.len() as f64;
        mean.ln() + best - self.file
    }

    /// The logarithm of the odds that the player isn't like our file, all kinds together. `now` is what
    /// each kind says of a hand that isn't over yet, the logarithm of how much better than our file.
    pub fn unlike_us(&self, now: impl IntoIterator<Item = f64>) -> f64 {
        let all: Vec<f64> = now.into_iter().enumerate().map(|(kind, now)| self.log_odds(kind) + now).collect();
        let best = all.iter().copied().fold(f64::NEG_INFINITY, f64::max);
        if best == f64::NEG_INFINITY {
            return best;
        }
        best + (all.iter().map(|x| (x - best).exp()).sum::<f64>() / all.len() as f64).ln()
    }

    fn before(&self) -> f64 {
        self.unlike_us(self.models.iter().map(|_| 0.0))
    }

    /// How sure it is that the player isn't like us, the hand being played included, where no hand
    /// may say more than `loudest`. What it says for "like us" isn't bounded.
    pub fn capped(&self, now: impl IntoIterator<Item = f64>, loudest: f64) -> f64 {
        self.sure + (self.unlike_us(now) - self.before()).min(loudest)
    }

    /// [`Notes::add`], and no hand may say more than `loudest` for "not like us".
    pub fn add_capped(&mut self, library: &[Vec<Model>], reading: &Reading, s: &State, us: usize, seat: usize, loudest: f64) {
        let before = self.before();
        self.add(library, reading, s, us, seat);
        self.sure += (self.before() - before).min(loudest);
    }

    /// The hand is over at `s`: adds what `seat` did in it. Its cards count only if they were
    /// turned up; ours tell which hands it can't have held.
    pub fn add(&mut self, library: &[Vec<Model>], reading: &Reading, s: &State, us: usize, seat: usize) {
        let seen = &reading.seen[seat];
        if seen.is_empty() {
            return;
        }
        let shown = s.active_mask().count_ones() >= 2 && !s.is_folded(seat);
        let hand = shown.then(|| Starts::get().at(s.hole_cards(seat)));
        let dead = mask(&s.hole_cards(us)) | mask(s.board());
        let out_early = seen.iter().all(|o| o.street == 0);
        for (kind, notes) in library.iter().zip(&mut self.models) {
            for (model, note) in kind.iter().zip(notes) {
                let chance = match hand {
                    Some(i) => seen.iter().map(|o| model.chance(&reading.boards, o, i).max(LEAST_SHOWN)).product(),
                    None if out_early => likely_before(model, seen),
                    None => range(model, &reading.boards, seen, dead).1,
                };
                *note += chance.max(LEAST_HAND).ln();
            }
        }
        let by_file = match (hand, &reading.as_file[seat]) {
            (Some(i), Some(weights)) => weights[i] as f64,
            _ => reading.chance_of_file(seat, dead),
        };
        self.file += by_file.max(LEAST_HAND).ln();
    }
}
