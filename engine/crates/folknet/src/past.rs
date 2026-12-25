//! What a person has been through at a table: their own chips and their own folds, nothing about
//! anybody else. Moods are read from it.

use nlhe::{Action, Move, Street};

use crate::spot::MOODS;

/// How many numbers [`Past::numbers`] gives.
pub const PAST: usize = 8;

#[derive(Clone, Debug, Default, PartialEq)]
pub struct Past {
    /// Won or lost in every hand since they sat down, in big blinds.
    nets: Vec<f32>,
    /// Hands in a row they didn't enter.
    folds: u32,
    /// Won since they sat down.
    total: f32,
}

impl Past {
    /// A hand is over; `entered` says whether they put chips in before the flop by choice.
    pub fn add(&mut self, net: f32, entered: bool) {
        self.nets.push(net);
        self.total += net;
        self.folds = if entered { 0 } else { self.folds + 1 };
    }

    /// As words, and back: `FOLDS:NET,NET,...`, every hand's chips.
    pub fn words(&self) -> String {
        let nets: Vec<String> = self.nets.iter().map(|x| format!("{x:?}")).collect();
        format!("{}:{}", self.folds, nets.join(","))
    }

    pub fn of_words(words: &str) -> Option<Past> {
        let (folds, nets) = words.split_once(':')?;
        let mut past = Past::default();
        for net in nets.split(',').filter(|x| !x.is_empty()) {
            past.add(net.parse().ok()?, false);
        }
        past.folds = folds.parse().ok().filter(|&x| x as usize <= past.nets.len())?;
        Some(past)
    }

    /// Hands since they sat down, won since then, won in the last hand, the last 5 and the last 20,
    /// the worst and the best of the last 10, hands in a row they didn't enter.
    pub fn numbers(&self) -> [f32; PAST] {
        let last = |k: usize| &self.nets[self.nets.len().saturating_sub(k)..];
        let sum = |k: usize| last(k).iter().sum::<f32>();
        [
            self.nets.len() as f32,
            self.total,
            sum(1),
            sum(5),
            sum(20),
            last(10).iter().copied().fold(0.0, f32::min),
            last(10).iter().copied().fold(0.0, f32::max),
            self.folds as f32,
        ]
    }

    /// The same as the network reads it (`train/hands.py`, `moods`): the worst and the best of the
    /// last ten hands, down and up for the sitting, how long they have sat, folds in a row.
    pub fn moods(&self) -> [f32; MOODS] {
        let [n, total, _, _, _, worst, best, folds] = self.numbers();
        let clip = |x: f32| x.clamp(0.0, 2.0);
        [
            clip(-worst / 50.0),
            clip(best / 50.0),
            clip(-total / 100.0),
            clip(total / 100.0),
            n.min(150.0) / 150.0,
            folds.min(20.0) / 20.0,
        ]
    }
}

/// Whether a player put chips in before the flop by choice, from a hand's moves.
pub fn entered(history: &[Move], seat: usize) -> bool {
    let mine = |m: &&Move| m.seat as usize == seat && m.street == Street::Preflop;
    history.iter().filter(mine).any(|m| matches!(m.action, Action::Call | Action::RaiseTo(_)))
}
