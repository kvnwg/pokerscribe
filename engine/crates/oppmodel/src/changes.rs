//! The change detector: Bayesian online change-point detection (Adams and MacKay 2007, [CP]
//! in the plan) on four signals a hand, each a Beta-Bernoulli count per run length.
//!
//! Signals (any may be missing in a hand; [`crate::HandObs::signals`]): plays the hand before
//! the flop, raises given it plays, bets or raises at its first decision after the flop, and
//! folds to a bet there given it did not raise. Run lengths
//! go up to `max_run`; longer runs are merged into the last. A change is declared when the
//! probability that the current run is shorter than `window` hands passes `threshold`, from
//! `2 window` hands on, and when the new run starts more than `window / 2` hands after the
//! last declared change (so one change is declared once). A declared change is then taken as
//! given: only the runs shorter than `window` are kept.

use serde::{Deserialize, Serialize};

use crate::config::ModelConfig;

pub const SIGNALS: usize = 4;
pub const SIGNAL_NAMES: [&str; SIGNALS] = [
    "plays hands (puts money in before the flop)",
    "raises the hands it plays before the flop",
    "bets or raises first after the flop",
    "folds to bets after the flop",
];

/// A declared change.
#[derive(Clone, Copy, Debug, Default, PartialEq, Serialize, Deserialize)]
pub struct Change {
    /// The player's hand number when it was declared.
    pub declared: u32,
    /// The estimated hand it happened.
    pub at: u32,
    /// Each signal's rate in the new run and in the old one (NaN when unknown).
    pub after: [f32; SIGNALS],
    pub before: [f32; SIGNALS],
}

#[derive(Clone, Debug, PartialEq)]
pub struct Detector {
    /// P(run length = r), r = 0..=max_run.
    pub run: Vec<f32>,
    /// Beta counts (successes, failures) per signal and run length.
    pub ones: Vec<[f32; SIGNALS]>,
    pub zeros: Vec<[f32; SIGNALS]>,
    pub hands: u32,
    pub last_declared: u32,
    pub changes: Vec<Change>,
}

/// Changes kept for the notes.
const CHANGES_KEPT: usize = 8;
/// The Beta prior of every signal.
const PRIOR: f32 = 1.0;

impl Detector {
    pub fn new(cfg: &ModelConfig) -> Detector {
        let n = cfg.max_run + 1;
        let mut run = vec![0.0; n];
        run[0] = 1.0;
        Detector {
            run,
            ones: vec![[PRIOR; SIGNALS]; n],
            zeros: vec![[PRIOR; SIGNALS]; n],
            hands: 0,
            last_declared: 0,
            changes: Vec::new(),
        }
    }

    pub fn bytes(&self) -> usize {
        self.run.len() * 4 + (self.ones.len() + self.zeros.len()) * SIGNALS * 4 + self.changes.len() * 40 + 16
    }

    /// Takes one hand's signals; returns the change declared at this hand, if any.
    pub fn observe(&mut self, x: [Option<bool>; SIGNALS], cfg: &ModelConfig) -> Option<Change> {
        self.hands += 1;
        let n = self.run.len();
        let h = (1.0 / cfg.hazard_hands.max(1.0)) as f32;
        if x.iter().all(|s| s.is_none()) {
            // Nothing seen: the run grows, the counts stay.
            self.grow_without_data(h);
            return None;
        }
        // Predictive of x under each run length.
        let mut pred = vec![0.0f32; n];
        for r in 0..n {
            let mut p = 1.0f32;
            for k in 0..SIGNALS {
                if let Some(v) = x[k] {
                    let a = self.ones[r][k];
                    let b = self.zeros[r][k];
                    p *= if v { a / (a + b) } else { b / (a + b) };
                }
            }
            pred[r] = p;
        }
        let mut next = vec![0.0f32; n];
        let mut cp = 0.0f32;
        for r in 0..n {
            let m = self.run[r] * pred[r];
            cp += m * h;
            let to = (r + 1).min(n - 1);
            next[to] += m * (1.0 - h);
        }
        next[0] = cp;
        let total: f32 = next.iter().sum();
        if total > 0.0 && total.is_finite() {
            for v in next.iter_mut() {
                *v /= total;
            }
        } else {
            next.fill(0.0);
            next[0] = 1.0;
        }
        // Counts: run r + 1 takes run r's counts plus x; the last run merges with its own;
        // run 0 starts from the prior.
        let last_ones = self.ones[n - 1];
        let last_zeros = self.zeros[n - 1];
        let prev_last_ones = self.ones[n - 2];
        let prev_last_zeros = self.zeros[n - 2];
        for r in (1..n).rev() {
            if r == n - 1 {
                // Merge: weight the two sources by their run probabilities.
                let wa = self.run[n - 2];
                let wb = self.run[n - 1];
                let t = wa + wb;
                for k in 0..SIGNALS {
                    let (o, z) = if t > 0.0 {
                        (
                            (wa * prev_last_ones[k] + wb * last_ones[k]) / t,
                            (wa * prev_last_zeros[k] + wb * last_zeros[k]) / t,
                        )
                    } else {
                        (last_ones[k], last_zeros[k])
                    };
                    self.ones[r][k] = o;
                    self.zeros[r][k] = z;
                }
            } else {
                self.ones[r] = self.ones[r - 1];
                self.zeros[r] = self.zeros[r - 1];
            }
            for k in 0..SIGNALS {
                if let Some(v) = x[k] {
                    if v {
                        self.ones[r][k] += 1.0;
                    } else {
                        self.zeros[r][k] += 1.0;
                    }
                }
            }
        }
        self.ones[0] = [PRIOR; SIGNALS];
        self.zeros[0] = [PRIOR; SIGNALS];
        self.run = next;
        self.declare(cfg)
    }

    fn grow_without_data(&mut self, h: f32) {
        let n = self.run.len();
        let mut next = vec![0.0f32; n];
        for r in 0..n {
            next[(r + 1).min(n - 1)] += self.run[r] * (1.0 - h);
        }
        next[0] = h;
        let last_ones = self.ones[n - 1];
        let last_zeros = self.zeros[n - 1];
        for r in (1..n).rev() {
            if r < n - 1 {
                self.ones[r] = self.ones[r - 1];
                self.zeros[r] = self.zeros[r - 1];
            } else {
                self.ones[r] = last_ones;
                self.zeros[r] = last_zeros;
            }
        }
        self.ones[0] = [PRIOR; SIGNALS];
        self.zeros[0] = [PRIOR; SIGNALS];
        self.run = next;
    }

    /// The probability that the current run is shorter than `k` hands.
    pub fn short_run(&self, k: usize) -> f32 {
        self.run[..k.min(self.run.len())].iter().sum()
    }

    fn declare(&mut self, cfg: &ModelConfig) -> Option<Change> {
        let k = cfg.change_window.max(1);
        if (self.hands as usize) < 2 * k {
            return None;
        }
        let p = self.short_run(k);
        if (p as f64) < cfg.change_threshold {
            return None;
        }
        // The new run: its expected length; the old one: the likeliest long run.
        let mut mass = 0.0f32;
        let mut mean = 0.0f32;
        let mut new_r = 0;
        for r in 0..k {
            mass += self.run[r];
            mean += self.run[r] * r as f32;
            if self.run[r] > self.run[new_r] {
                new_r = r;
            }
        }
        let mean = if mass > 0.0 { mean / mass } else { 0.0 };
        let old_r = (k..self.run.len())
            .max_by(|&a, &b| self.run[a].total_cmp(&self.run[b]))
            .unwrap_or(self.run.len() - 1);
        let rate = |o: f32, z: f32| {
            let seen = o + z - 2.0 * PRIOR;
            if seen >= 1.0 {
                (o - PRIOR) / seen
            } else {
                f32::NAN
            }
        };
        let at = self.hands.saturating_sub(mean.round() as u32);
        // The same change is not declared twice: the new run must start well after the last
        // declared one.
        if let Some(last) = self.changes.last() {
            if at <= last.at + (k as u32).div_ceil(2) {
                return None;
            }
        }
        let mut change = Change {
            declared: self.hands,
            at,
            ..Change::default()
        };
        for s in 0..SIGNALS {
            change.after[s] = rate(self.ones[new_r][s], self.zeros[new_r][s]);
            // The old run's own counts: the long run's, less the hands of the new one.
            change.before[s] = rate(
                self.ones[old_r][s] - (self.ones[new_r][s] - PRIOR),
                self.zeros[old_r][s] - (self.zeros[new_r][s] - PRIOR),
            );
        }
        self.last_declared = self.hands;
        // The change is now taken as given: the run-length posterior keeps only the runs
        // shorter than the window, so the next change is judged against the new run alone
        // (without this a player switching every 30 hands looks like one long run with the
        // two styles' average rates).
        let mass: f32 = self.run[..k].iter().sum();
        if mass > 0.0 {
            for (r, v) in self.run.iter_mut().enumerate() {
                *v = if r < k { *v / mass } else { 0.0 };
            }
        }
        if self.changes.len() == CHANGES_KEPT {
            self.changes.remove(0);
        }
        self.changes.push(change);
        Some(change)
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    /// A deterministic stream of signals at given rates.
    fn hand(rates: [f64; 4], t: u64) -> [Option<bool>; 4] {
        let mut out = [None; 4];
        for (k, r) in rates.iter().enumerate() {
            let u = (nlhe::Rng::new(t * 8 + k as u64).next_u64() >> 11) as f64 / (1u64 << 53) as f64;
            out[k] = Some(u < *r);
        }
        out
    }

    #[test]
    fn a_stable_player_is_not_called_changed_and_a_switch_is_caught() {
        let cfg = ModelConfig::default();
        let mut d = Detector::new(&cfg);
        let nit = [0.15, 0.1, 0.3, 0.6];
        let maniac = [0.6, 0.45, 0.9, 0.1];
        let mut false_alarms = 0;
        for t in 0..400 {
            if d.observe(hand(nit, t), &cfg).is_some() {
                false_alarms += 1;
            }
        }
        assert_eq!(false_alarms, 0, "no change declared in 400 hands of one style");
        let mut caught = None;
        for t in 400..480 {
            if let Some(c) = d.observe(hand(maniac, t), &cfg) {
                caught = Some((t, c));
                break;
            }
        }
        let (t, c) = caught.expect("the switch is caught");
        assert!(t - 400 < 25, "caught {} hands after the switch", t - 400);
        assert!(c.after[2] > c.before[2] + 0.2, "bets more after the flop: {c:?}");
        let est = c.at as i64 - 401;
        assert!(est.abs() <= 8, "estimated change hand off by {est}");
    }
}
