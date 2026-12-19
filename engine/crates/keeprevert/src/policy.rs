//! Policies built from a blueprint: an update (the blueprint with some information sets
//! replaced), a blueprint mixed with uniform, and the depth-limited game's continuation picks.

use cfr::table::KeyMap;
use cfr::{InfoKey, Policy, TabularPolicy};

use crate::sub::PICK_BIT;

/// `base` with the information sets of `overrides` replaced: an update sigma1 of a
/// blueprint sigma0.
pub struct Patched<'a, P: Policy + ?Sized> {
    pub base: &'a P,
    pub overrides: KeyMap<Vec<f64>>,
}

impl<'a, P: Policy + ?Sized> Patched<'a, P> {
    pub fn new(base: &'a P, overrides: KeyMap<Vec<f64>>) -> Self {
        Patched { base, overrides }
    }
}

impl<'a, P: Policy + ?Sized> Policy for Patched<'a, P> {
    fn action_probs(&self, key: InfoKey, out: &mut [f64]) {
        match self.overrides.get(&key) {
            Some(p) => out.copy_from_slice(p),
            None => self.base.action_probs(key, out),
        }
    }
}

/// A policy of the depth-limited game: `inner` at the game's own information sets and, at a
/// continuation pick, the blueprint's continuation (0) unless `picks` says otherwise.
pub struct WithPicks<'a, P: Policy + ?Sized> {
    pub inner: &'a P,
    pub picks: KeyMap<Vec<f64>>,
}

impl<'a, P: Policy + ?Sized> WithPicks<'a, P> {
    pub fn blueprint_picks(inner: &'a P) -> Self {
        WithPicks {
            inner,
            picks: KeyMap::default(),
        }
    }
}

impl<'a, P: Policy + ?Sized> Policy for WithPicks<'a, P> {
    fn action_probs(&self, key: InfoKey, out: &mut [f64]) {
        if key & PICK_BIT != 0 {
            match self.picks.get(&key) {
                Some(p) => out.copy_from_slice(p),
                None => {
                    out.fill(0.0);
                    out[0] = 1.0;
                }
            }
        } else {
            self.inner.action_probs(key, out);
        }
    }
}

/// `policy` mixed with `share` of the uniform strategy at every information set it holds.
pub fn mix_uniform(policy: &TabularPolicy, share: f64) -> TabularPolicy {
    let table = policy.table();
    let mut out = TabularPolicy::new();
    for (i, set) in table.sets().iter().enumerate() {
        let key = table.key(i as u32);
        let p = policy.get(key).expect("a set of the table");
        let u = 1.0 / p.len() as f64;
        let mixed: Vec<f64> = p.iter().map(|x| (1.0 - share) * x + share * u).collect();
        out.insert(key, set.player as usize, &mixed);
    }
    out
}

/// `probs` biased toward `kind` (`search::leaf::biased`): that kind's probabilities times
/// `bias`, renormalized; `None` leaves them as they are.
pub fn biased(probs: &[f64], kinds: &[usize], favoured: Option<usize>, bias: f64, out: &mut [f64]) {
    let mut total = 0.0;
    for i in 0..probs.len() {
        let w = match favoured {
            Some(k) if kinds[i] == k => probs[i] * bias,
            _ => probs[i],
        };
        out[i] = w;
        total += w;
    }
    if total > 0.0 {
        out.iter_mut().for_each(|w| *w /= total);
    }
}
