//! The certificate of Li and Huang (arXiv 2611.25981, sections 3 and 4) for one update: the
//! BR-certified margins and deficits, the activation term, the solve error, the realized gains,
//! the leak, the structural tax, and the four bounds built from them.
//!
//! Written from the paper's definitions. Every quantity is computed in whatever game it is
//! given: the real game below a public state's entries (the exact certificate) or the
//! depth-limited game with its leaf values (the local certificate, what a depth-limited search
//! could compute at run time).

use std::collections::BTreeMap;

use cfr::{child, Game, Node, Policy};

use crate::walk::{restricted_br, values};

/// A start of the subgame (one of its entries) as the certificate sees it.
#[derive(Clone, Debug)]
pub struct Start<S> {
    pub state: S,
    /// Chance's probability of reaching it (c_e).
    pub chance: f64,
    /// Each player's own blueprint reach of it.
    pub reach: Vec<f64>,
    /// Each player's private information at it: with the public state, its entry information
    /// set.
    pub private: Vec<u32>,
}

impl<S> Start<S> {
    /// c_e times the reach of every player but `skip` (all of them for `None`).
    pub fn weight(&self, skip: Option<usize>) -> f64 {
        let mut w = self.chance;
        for (p, r) in self.reach.iter().enumerate() {
            if Some(p) != skip {
                w *= r;
            }
        }
        w
    }
}

/// The blueprint's probability of reaching the subgame (rho_S).
pub fn rho<S>(starts: &[Start<S>]) -> f64 {
    starts.iter().map(|s| s.weight(None)).sum()
}

/// Every player's expected payoff from each start under `policy`.
pub fn start_values<G: Game, P: Policy + ?Sized>(
    game: &G,
    policy: &P,
    starts: &[Start<G::State>],
) -> Vec<Vec<f64>> {
    starts
        .iter()
        .map(|s| values(game, policy, &s.state))
        .collect()
}

/// The structural tax as computed here: 2 rho_S zeta_S, zeta_S half the range of the players'
/// total payoff over the subgame's terminals. The paper's Theta is 2 min(zeta_prof,
/// rho_S zeta_S), so this is never smaller.
pub fn theta<G: Game>(game: &G, starts: &[Start<G::State>]) -> f64 {
    let (mut lo, mut hi) = (f64::INFINITY, f64::NEG_INFINITY);
    for s in starts {
        total_range(game, &s.state, &mut lo, &mut hi);
    }
    if lo > hi {
        return 0.0;
    }
    2.0 * rho(starts) * (hi - lo) / 2.0
}

fn total_range<G: Game>(game: &G, s: &G::State, lo: &mut f64, hi: &mut f64) {
    match game.node(s) {
        Node::Terminal => {
            let t: f64 = (0..game.num_players()).map(|p| game.utility(s, p)).sum();
            *lo = lo.min(t);
            *hi = hi.max(t);
        }
        Node::Chance => {
            let mut outcomes = Vec::new();
            game.chance_outcomes(s, &mut outcomes);
            for (a, p) in outcomes {
                if p > 0.0 {
                    total_range(game, &child(game, s, a), lo, hi);
                }
            }
        }
        Node::Player(_) => {
            let mut actions = Vec::new();
            game.legal_actions(s, &mut actions);
            for a in actions {
                total_range(game, &child(game, s, a), lo, hi);
            }
        }
    }
}

/// The activation term A_S_i(sigma0): the resolver's best gain from changing its strategy
/// inside the subgame only, everyone else on the blueprint. `ev0` holds the blueprint's values
/// at the starts.
pub fn activation<G: Game, P: Policy + ?Sized>(
    game: &G,
    sigma0: &P,
    starts: &[Start<G::State>],
    ev0: &[Vec<f64>],
    resolver: usize,
) -> f64 {
    let roots: Vec<(G::State, f64)> = starts
        .iter()
        .map(|s| (s.state.clone(), s.weight(Some(resolver))))
        .collect();
    let br = restricted_br(game, sigma0, resolver, &roots, |_| true);
    starts
        .iter()
        .zip(&br.values)
        .zip(ev0)
        .map(|((s, v), e)| s.weight(None) * (v - e[resolver]))
        .sum()
}

/// One opponent's entry information sets: each one's counterfactual mass W, blueprint value
/// (W times CFV) and subgame best-response value SBV.
#[derive(Clone, Debug, Default)]
pub struct EntrySet {
    pub mass: f64,
    pub base: f64,
    pub sbv: f64,
}

impl EntrySet {
    /// The BR-certified margin, CFV - SBV / W (Definition 1).
    pub fn margin(&self) -> f64 {
        (self.base - self.sbv) / self.mass
    }
}

/// Opponent `q`'s entry information sets under the update `sigma1` (`q`'s best response inside
/// the subgame against it), keyed by `q`'s private information.
pub fn entry_sets<G: Game, P: Policy + ?Sized>(
    game: &G,
    sigma1: &P,
    starts: &[Start<G::State>],
    ev0: &[Vec<f64>],
    q: usize,
) -> BTreeMap<u32, EntrySet> {
    let roots: Vec<(G::State, f64)> = starts
        .iter()
        .map(|s| (s.state.clone(), s.weight(Some(q))))
        .collect();
    let br = restricted_br(game, sigma1, q, &roots, |_| true);
    let mut sets: BTreeMap<u32, EntrySet> = BTreeMap::new();
    for ((s, v), e) in starts.iter().zip(&br.values).zip(ev0) {
        let w = s.weight(Some(q));
        let set = sets.entry(s.private[q]).or_default();
        set.mass += w;
        set.base += w * e[q];
        set.sbv += w * v;
    }
    sets
}

/// Everything the certificate computes for one update.
#[derive(Clone, Debug)]
pub struct Cert {
    /// Realized gains g_p = u_p(sigma1) - u_p(sigma0).
    pub g: Vec<f64>,
    /// Lambda = sum_p u_p(sigma0) - sum_p u_p(sigma1).
    pub lambda: f64,
    /// The structural tax used (see [`theta`]).
    pub theta: f64,
    /// A_S_i(sigma0).
    pub a_s: f64,
    /// eps_i = A_S_i - g_i.
    pub eps: f64,
    /// Margin deficits M_q (0 for the resolver).
    pub m: Vec<f64>,
    /// The smallest BR-certified margin over every opponent's entry sets with positive mass
    /// (infinite if there are none).
    pub min_margin: f64,
    /// Corollary 4: sum_q M_q + Lambda, a bound on the rise of NashConv.
    pub b_nc: f64,
    /// Corollary 4 with Theta: sum_q M_q + Theta.
    pub b_nc_theta: f64,
    /// Theorem 1 (iii): max(eps_i, A_S_i - eps_i + sum_q M_q + Theta), a bound on the rise of Gap.
    pub b_thm: f64,
    /// Corollary 1: Theorem 1 (iii) with Lambda in place of Theta.
    pub b_thm_lambda: f64,
    /// Corollary 2: max(-g_i, max_j (M_j - g_j)).
    pub b_dir: f64,
    /// Corollary 3: max(A0_i - g_i, max_j (A0_j + M_j - g_j)) - max_p A0_p.
    pub b_cache: f64,
}

/// The certificate of the update `sigma1` (the blueprint with resolver `resolver`'s strategy
/// changed inside the subgame) from the subgame's `starts`. `ev0`: the blueprint's values at
/// the starts; `a_s`: the activation term ([`activation`]); `a0`: the blueprint's full-game
/// best-response gains (Corollary 3's cache); `theta`: the structural tax.
#[allow(clippy::too_many_arguments)]
pub fn certificate<G: Game, P: Policy + ?Sized>(
    game: &G,
    sigma1: &P,
    starts: &[Start<G::State>],
    ev0: &[Vec<f64>],
    resolver: usize,
    a_s: f64,
    a0: &[f64],
    theta: f64,
) -> Cert {
    let n = game.num_players();
    let ev1 = start_values(game, sigma1, starts);
    let mut g = vec![0.0; n];
    for ((s, e0), e1) in starts.iter().zip(ev0).zip(&ev1) {
        let w = s.weight(None);
        for p in 0..n {
            g[p] += w * (e1[p] - e0[p]);
        }
    }
    let lambda = -g.iter().sum::<f64>();
    let eps = a_s - g[resolver];
    let mut m = vec![0.0; n];
    let mut min_margin = f64::INFINITY;
    for (q, mq) in m.iter_mut().enumerate() {
        if q == resolver {
            continue;
        }
        for set in entry_sets(game, sigma1, starts, ev0, q).values() {
            if set.mass > 0.0 {
                *mq += (set.sbv - set.base).max(0.0);
                min_margin = min_margin.min(set.margin());
            }
        }
    }
    let sum_m: f64 = m.iter().sum();
    let b_dir = (0..n)
        .filter(|&j| j != resolver)
        .map(|j| m[j] - g[j])
        .fold(-g[resolver], f64::max);
    let max_a0 = a0.iter().copied().fold(f64::NEG_INFINITY, f64::max);
    let b_cache = (0..n)
        .filter(|&j| j != resolver)
        .map(|j| a0[j] + m[j] - g[j])
        .fold(a0[resolver] - g[resolver], f64::max)
        - max_a0;
    Cert {
        lambda,
        theta,
        a_s,
        eps,
        min_margin,
        b_nc: sum_m + lambda,
        b_nc_theta: sum_m + theta,
        b_thm: eps.max(a_s - eps + sum_m + theta),
        b_thm_lambda: eps.max(a_s - eps + sum_m + lambda),
        b_dir,
        b_cache,
        g,
        m,
    }
}
