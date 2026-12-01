//! The tilt: π_θ(a | h, I) ∝ σ*(a | h, I) · exp(θ_c · φ(a, h, I)).
//!
//! | Feature | φ | A positive number says |
//! | --- | --- | --- |
//! | 0 aggression | 1 for a bet or raise | more bets and raises than solid play |
//! | 1 folding | 1 for a fold (only on offer facing a bet) | folds more |
//! | 2 bluffing | raise · 2 (0.5 - s) | aggression that grows as hands get weaker |
//! | 3 trapping | raise · -4 (s - 0.5)² | the strongest (and weakest) hands bet less, the middle more |
//! | 4 size | raise · (size place - 0.5) | bigger sizes |
//! | 5 size tell | size feature · 2 (s - 0.5) | bigger sizes with stronger hands |
//!
//! s is the hand's place in the player's own range at I (0 the weakest, 1 the strongest), by
//! bucket: see [`strength_from_weights`]. The plan's table words features 2 and 3 with the
//! signs above: bluffing positive when aggression grows with weaker hands, trapping
//! positive when the strongest hands check or call more than solid play.

use crate::class::FEATURES;
use crate::linalg::SYM;
use crate::obs::ActionKind;

/// The six features of `action` for a hand at strength `s`.
#[inline]
pub fn features(action: ActionKind, s: f64) -> [f64; FEATURES] {
    let raise = action.is_raise() as u8 as f64;
    let fold = (action == ActionKind::Fold) as u8 as f64;
    let size = action.size_position();
    let c = s - 0.5;
    [raise, fold, -2.0 * raise * c, -4.0 * raise * c * c, size, 2.0 * size * c]
}

/// σ* with the floor: `(1 - floor) σ* + floor / actions`, σ*'s row normalised first
/// (uniform when it is all 0, as the blueprint plays an information set training never
/// reached).
#[inline]
pub fn floored_row(row: &[f32], floor: f64, out: &mut [f64]) {
    let sum: f64 = row.iter().map(|&p| p.max(0.0) as f64).sum();
    let n = row.len() as f64;
    for (o, &p) in out.iter_mut().zip(row) {
        let base = if sum > 0.0 { p.max(0.0) as f64 / sum } else { 1.0 / n };
        *o = (1.0 - floor) * base + floor / n;
    }
}

/// The tilted distribution `pi` over `actions` for one bucket, from the floored σ* row
/// `sig` and the hand's strength `s`.
#[inline]
pub fn tilt(sig: &[f64], actions: &[ActionKind], s: f64, theta: &[f64; FEATURES], pi: &mut [f64]) {
    let mut logits_max = f64::NEG_INFINITY;
    for (k, (&a, p)) in actions.iter().zip(pi.iter_mut()).enumerate() {
        let phi = features(a, s);
        let mut dot = 0.0;
        for f in 0..FEATURES {
            dot += theta[f] * phi[f];
        }
        *p = sig[k].ln() + dot;
        logits_max = logits_max.max(*p);
    }
    let mut total = 0.0;
    for p in pi.iter_mut() {
        *p = (*p - logits_max).exp();
        total += *p;
    }
    for p in pi.iter_mut() {
        *p /= total;
    }
}

/// For one bucket: the log-probability of the action taken, the gradient of it in θ
/// (`φ(taken) - E_π[φ]`) and the covariance of φ under π (the negative Hessian), packed.
#[derive(Clone, Copy, Debug, Default)]
pub struct BucketTerms {
    pub logp: f64,
    pub grad: [f64; FEATURES],
    pub cov: [f64; SYM],
}

/// [`BucketTerms`] for a bucket, given its tilted distribution `pi`.
#[inline]
pub fn bucket_terms(pi: &[f64], actions: &[ActionKind], s: f64, taken: usize, with_cov: bool) -> BucketTerms {
    let mut mean = [0.0; FEATURES];
    let mut second = [0.0; SYM];
    for (&a, &p) in actions.iter().zip(pi) {
        let phi = features(a, s);
        for f in 0..FEATURES {
            mean[f] += p * phi[f];
        }
        if with_cov {
            let mut k = 0;
            for i in 0..FEATURES {
                for j in i..FEATURES {
                    second[k] += p * phi[i] * phi[j];
                    k += 1;
                }
            }
        }
    }
    let phi = features(actions[taken], s);
    let mut grad = [0.0; FEATURES];
    for f in 0..FEATURES {
        grad[f] = phi[f] - mean[f];
    }
    let mut cov = [0.0; SYM];
    if with_cov {
        let mut k = 0;
        for i in 0..FEATURES {
            for j in i..FEATURES {
                cov[k] = second[k] - mean[i] * mean[j];
                k += 1;
            }
        }
    }
    BucketTerms {
        logp: pi[taken].max(1e-300).ln(),
        grad,
        cov,
    }
}

/// Each bucket's place in a range: `(weight of weaker buckets + half its own) / total`, the
/// buckets in strength order. With no weight at all, the buckets' places in order.
pub fn strength_from_weights(weights: &[f64], out: &mut [f64]) {
    let total: f64 = weights.iter().sum();
    let n = weights.len();
    if !(total > 0.0) {
        for (b, o) in out.iter_mut().enumerate() {
            *o = (b as f64 + 0.5) / n as f64;
        }
        return;
    }
    let mut below = 0.0;
    for (o, &w) in out.iter_mut().zip(weights) {
        *o = (below + 0.5 * w) / total;
        below += w;
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    const ACTIONS: [ActionKind; 5] = [
        ActionKind::Fold,
        ActionKind::Passive,
        ActionKind::Raise { index: 0, count: 3 },
        ActionKind::Raise { index: 1, count: 3 },
        ActionKind::Raise { index: 2, count: 3 },
    ];

    #[test]
    fn zero_theta_is_the_floored_solid_strategy() {
        let row = [0.2f32, 0.5, 0.3, 0.0, 0.0];
        let mut sig = [0.0; 5];
        floored_row(&row, 0.02, &mut sig);
        assert!((sig.iter().sum::<f64>() - 1.0).abs() < 1e-12);
        let mut pi = [0.0; 5];
        tilt(&sig, &ACTIONS, 0.7, &[0.0; 6], &mut pi);
        for k in 0..5 {
            assert!((pi[k] - sig[k]).abs() < 1e-12);
        }
    }

    #[test]
    fn gradient_and_covariance_match_finite_differences() {
        let row = [0.2f32, 0.4, 0.2, 0.1, 0.1];
        let mut sig = [0.0; 5];
        floored_row(&row, 0.02, &mut sig);
        let theta = [0.3, -0.7, 0.5, 0.2, -0.4, 0.9];
        let s = 0.23;
        for taken in 0..5 {
            let mut pi = [0.0; 5];
            tilt(&sig, &ACTIONS, s, &theta, &mut pi);
            let t = bucket_terms(&pi, &ACTIONS, s, taken, true);
            let h = 1e-6;
            for f in 0..FEATURES {
                let mut up = theta;
                up[f] += h;
                let mut down = theta;
                down[f] -= h;
                let mut pu = [0.0; 5];
                let mut pd = [0.0; 5];
                tilt(&sig, &ACTIONS, s, &up, &mut pu);
                tilt(&sig, &ACTIONS, s, &down, &mut pd);
                let num = (pu[taken].ln() - pd[taken].ln()) / (2.0 * h);
                assert!((num - t.grad[f]).abs() < 1e-6, "grad {f}: {num} vs {}", t.grad[f]);
                // d grad / d theta = -cov
                let tu = bucket_terms(&pu, &ACTIONS, s, taken, false);
                let td = bucket_terms(&pd, &ACTIONS, s, taken, false);
                for g in 0..FEATURES {
                    let num = (tu.grad[g] - td.grad[g]) / (2.0 * h);
                    let cov = t.cov[crate::linalg::sym_index(f, g)];
                    assert!((num + cov).abs() < 1e-5, "cov {f},{g}: {num} vs {cov}");
                }
            }
        }
    }

    #[test]
    fn signs_read_as_the_plan_says() {
        let sig = [0.2; 5];
        let mut weak = [0.0; 5];
        let mut strong = [0.0; 5];
        // Bluffing: aggression grows as hands get weaker.
        let theta = [0.0, 0.0, 1.0, 0.0, 0.0, 0.0];
        tilt(&sig, &ACTIONS, 0.1, &theta, &mut weak);
        tilt(&sig, &ACTIONS, 0.9, &theta, &mut strong);
        assert!(weak[2..].iter().sum::<f64>() > strong[2..].iter().sum::<f64>());
        // Trapping: the strongest hands bet less than the middle.
        let theta = [0.0, 0.0, 0.0, 1.0, 0.0, 0.0];
        let mut mid = [0.0; 5];
        tilt(&sig, &ACTIONS, 0.5, &theta, &mut mid);
        tilt(&sig, &ACTIONS, 1.0, &theta, &mut strong);
        assert!(strong[2..].iter().sum::<f64>() < mid[2..].iter().sum::<f64>());
        // Size tell: bigger sizes with stronger hands.
        let theta = [0.0, 0.0, 0.0, 0.0, 0.0, 1.0];
        tilt(&sig, &ACTIONS, 0.95, &theta, &mut strong);
        tilt(&sig, &ACTIONS, 0.05, &theta, &mut weak);
        assert!(strong[4] > strong[2] && weak[4] < weak[2]);
    }

    #[test]
    fn strength_places() {
        let mut s = [0.0; 4];
        strength_from_weights(&[1.0, 1.0, 0.0, 2.0], &mut s);
        assert_eq!(s, [0.125, 0.375, 0.5, 0.75]);
        strength_from_weights(&[0.0; 4], &mut s);
        assert_eq!(s, [0.125, 0.375, 0.625, 0.875]);
    }
}
