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
}

impl Notes {
    pub fn new(library: &[Vec<Model>]) -> Notes {
        Notes {
            models: library.iter().map(|kind| vec![0.0; kind.len()]).collect(),
            file: 0.0,
        }
    }

    /// As one line of numbers, and back.
    pub fn line(&self) -> String {
        let all = std::iter::once(&self.file).chain(self.models.iter().flatten());
        all.map(|x| format!("{x:?}")).collect::<Vec<_>>().join(" ")
    }

    pub fn of_line(line: &str, library: &[Vec<Model>]) -> Result<Notes, String> {
        let numbers: Result<Vec<f64>, _> = line.split_whitespace().map(str::parse).collect();
        let numbers = numbers.map_err(|e| format!("notes: {e}"))?;
        let mut notes = Notes::new(library);
        let places = notes.models.iter().map(|x| x.len()).sum::<usize>() + 1;
        if numbers.len() != places {
            return Err(format!("notes on {} models, the council has {}", numbers.len() - 1, places - 1));
        }
        notes.file = numbers[0];
        notes.models.iter_mut().flatten().zip(&numbers[1..]).for_each(|(x, &n)| *x = n);
        Ok(notes)
    }

    /// How much each model of a kind counts: 1 for the one that fits best.
    pub fn weights(&self, kind: usize) -> Vec<f64> {
        let best = self.models[kind].iter().copied().fold(f64::MIN, f64::max);
        self.models[kind].iter().map(|x| (x - best).exp()).collect()
    }

    /// How much better a kind foretold the player than our own file did, before this hand.
    pub fn odds(&self, kind: usize) -> f64 {
        let models = &self.models[kind];
        let best = models.iter().copied().fold(f64::MIN, f64::max);
        let mean = models.iter().map(|x| (x - best).exp()).sum::<f64>() / models.len() as f64;
        (mean.ln() + best - self.file).exp()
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
