//! How far two kinds of player are apart: in the same spot with the same kind of hand, how often
//! do they do something else?
//!
//! Spots and kinds of hand are the exam's own ([`exam::spot`]): what the learned players look up. The
//! distance is half the sum of the differences between the chances of folding (or checking), calling
//! and raising, averaged over the spots both were in. 0: always the same answer. 1: never.

use std::collections::HashMap;

use arena::View;
use exam::spot::{cell, kind_of_hand, row, start};
use nlhe::{Action, Config, Deal, State, Street};

/// Answers by spot and kind of hand: fold or check, call, raise.
#[derive(Clone, Debug, Default)]
pub struct Answers(pub HashMap<usize, [f64; 3]>);

/// Fewer answers than this in a spot say too little.
const LEAST: f64 = 30.0;

impl Answers {
    /// Adds the moves of a finished hand by the seats `who` accepts.
    pub fn add(&mut self, hand: &State, who: impl Fn(usize) -> bool) {
        let n = hand.num_players();
        let config = Config::new(hand.starting_stacks(), hand.small_blind(), hand.big_blind(), hand.ante(), hand.button());
        let hole: Vec<_> = (0..n).map(|s| hand.hole_cards(s)).collect();
        let deal = Deal::new(&hole, hand.deal().board).expect("it was dealt");
        let mut state = State::new(&config.expect("it was played"), deal).expect("it was dealt");
        for m in hand.history() {
            let seat = m.seat as usize;
            if who(seat) {
                let view = View::new(&state, seat, 0);
                let kind = if view.street() == Street::Preflop {
                    // The spot has many cells before the flop: hands in coarse groups there.
                    start(view.hole())
                } else {
                    kind_of_hand(view.hole(), view.board())
                };
                let i = match m.action {
                    Action::Fold | Action::Check => 0,
                    Action::Call => 1,
                    Action::RaiseTo(_) => 2,
                };
                self.0.entry(row(cell(&view), kind)).or_default()[i] += 1.0;
            }
            state.apply(m.action).expect("it was played");
        }
    }

    pub fn merge(&mut self, other: &Answers) {
        for (k, v) in &other.0 {
            let mine = self.0.entry(*k).or_default();
            (0..3).for_each(|i| mine[i] += v[i]);
        }
    }

    /// The distance between two kinds, after the flop or before it, and the noise in it: what two
    /// samples of these sizes would differ by if they were the same player.
    pub fn apart(&self, other: &Answers, after: bool) -> (f64, f64) {
        let first = exam::spot::PRE * exam::spot::STARTS;
        let (mut sum, mut noise, mut weight) = (0.0, 0.0, 0.0);
        let mut rows: Vec<_> = self.0.keys().copied().filter(|&k| (k >= first) == after).collect();
        rows.sort_unstable();
        for k in rows {
            let (a, Some(b)) = (self.0[&k], other.0.get(&k)) else { continue };
            let (x, y) = (a.iter().sum::<f64>(), b.iter().sum::<f64>());
            if x < LEAST || y < LEAST {
                continue;
            }
            let w = 1.0 / (1.0 / x + 1.0 / y);
            for i in 0..3 {
                let p = (a[i] + b[i]) / (x + y);
                sum += w * 0.5 * (a[i] / x - b[i] / y).abs();
                // The mean size of a normal difference.
                noise += w * 0.5 * (p * (1.0 - p) * (1.0 / x + 1.0 / y) * 2.0 / std::f64::consts::PI).sqrt();
            }
            weight += w;
        }
        (sum / f64::max(weight, 1e-9), noise / f64::max(weight, 1e-9))
    }
}
