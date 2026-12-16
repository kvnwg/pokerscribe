//! The count models M1 compares against: frequencies by street and what is faced, as B0's
//! reads are, with σ*'s average in the spot as the prior mean and the model's prior strength
//! (`n0` pseudo-decisions). The plan's ("B0-like"): fold, check or call, bet or raise, the
//! sizes split as σ* splits them (B0 reads no sizes). With `sizes`, a stronger one: bets
//! and raises in three bins by the size's place on the menu (within a bin as σ* splits).
//! Neither depends on the hand, so neither needs a sum over hidden hands. Used by F2's M1
//! (`oppmodel m1`) and by L3's M1-6 (`search::adapt`, FC-M).

use crate::tilt::floored_row;
use crate::{ActionKind, HandObs};

const BINS: usize = 5;

fn bin(a: ActionKind, sizes: bool) -> usize {
    match a {
        ActionKind::Fold => 0,
        ActionKind::Passive => 1,
        ActionKind::Raise { .. } if !sizes => 3,
        ActionKind::Raise { .. } => {
            let p = a.size_position();
            if p < -1.0 / 6.0 {
                2
            } else if p <= 1.0 / 6.0 {
                3
            } else {
                4
            }
        }
    }
}

#[derive(Clone, Debug)]
pub struct CountModel {
    sizes: bool,
    m: f64,
    floor: f64,
    counts: Vec<[f64; BINS]>,
}

impl CountModel {
    pub fn new(m: f64, floor: f64, sizes: bool) -> CountModel {
        CountModel {
            sizes,
            m,
            floor,
            counts: vec![[0.0; BINS]; 16],
        }
    }

    fn context(obs: &HandObs, t: usize) -> usize {
        let s = &obs.decisions[t].situation;
        s.street as usize * 4 + s.facing.index()
    }

    /// σ*'s average strategy at each decision over the solid range along the line (floored).
    fn averages(&self, obs: &HandObs) -> Vec<Vec<f64>> {
        let mut weight: Vec<f64> = obs.combos.iter().map(|c| c.weight.max(0.0) as f64).collect();
        let mut out = Vec::with_capacity(obs.decisions.len());
        for d in &obs.decisions {
            let na = d.actions as usize;
            let street = d.situation.street as usize;
            let sigma = obs.sigma_of(d);
            let mut avg = vec![0.0; na];
            let mut row = vec![0.0; na];
            let mut total = 0.0;
            for (j, c) in obs.combos.iter().enumerate() {
                let w = weight[j];
                if w <= 0.0 {
                    continue;
                }
                let b = c.bucket[street] as usize;
                floored_row(&sigma[b * na..(b + 1) * na], self.floor, &mut row);
                for a in 0..na {
                    avg[a] += w * row[a];
                }
                total += w;
                weight[j] = w * row[d.taken as usize];
            }
            if total > 0.0 {
                avg.iter_mut().for_each(|x| *x /= total);
            } else {
                avg.iter_mut().for_each(|x| *x = 1.0 / na as f64);
            }
            out.push(avg);
        }
        out
    }

    /// ln P(the hand's actions).
    pub fn log_lik(&self, obs: &HandObs) -> f64 {
        let avgs = self.averages(obs);
        let mut ll = 0.0;
        for (t, d) in obs.decisions.iter().enumerate() {
            let acts = obs.actions_of(d);
            let avg = &avgs[t];
            let counts = &self.counts[Self::context(obs, t)];
            let mut prior = [0.0; BINS];
            let mut offered = [false; BINS];
            for (a, &k) in acts.iter().enumerate() {
                prior[bin(k, self.sizes)] += avg[a];
                offered[bin(k, self.sizes)] = true;
            }
            let n: f64 = (0..BINS).filter(|&b| offered[b]).map(|b| counts[b]).sum();
            let taken = acts[d.taken as usize];
            let b = bin(taken, self.sizes);
            let p_bin = (self.m * prior[b] + counts[b]) / (self.m + n);
            let p_in = avg[d.taken as usize] / prior[b];
            ll += (p_bin * p_in).ln();
        }
        ll
    }

    pub fn update(&mut self, obs: &HandObs) {
        for (t, d) in obs.decisions.iter().enumerate() {
            let taken = obs.actions_of(d)[d.taken as usize];
            let c = Self::context(obs, t);
            self.counts[c][bin(taken, self.sizes)] += 1.0;
        }
    }
}
