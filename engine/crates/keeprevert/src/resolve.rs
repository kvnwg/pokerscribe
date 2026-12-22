//! The updates: the paper's best-response resolver and our unsafe re-solve (Linear CFR on the
//! subgame game, every player learning), full depth or depth-limited.

use cfr::table::KeyMap;
use cfr::{Action, Cfr, Game, InfoKey, Node, Policy, Solver, Variant};

use crate::cert::Start;
use crate::sub::PICK_BIT;
use crate::walk::restricted_br;

/// An update: the resolver's new probabilities at some of its information sets.
pub type Overrides = KeyMap<Vec<f64>>;

/// The share of a player's largest range weight under which our search leaves a hand out.
pub const PRUNE: f64 = 0.001;

/// The paper's best-response resolver: `resolver`'s best response to `env` from the starts,
/// changing only decisions where `deviable` says so, at information sets with positive
/// counterfactual weight (the blueprint is kept elsewhere).
pub fn best_response_update<G, P, D>(
    game: &G,
    env: &P,
    starts: &[Start<G::State>],
    resolver: usize,
    deviable: D,
) -> Overrides
where
    G: Game,
    P: Policy + ?Sized,
    D: Fn(&G::State) -> bool,
{
    let roots: Vec<(G::State, f64)> = starts
        .iter()
        .map(|s| (s.state.clone(), s.weight(Some(resolver))))
        .collect();
    let br = restricted_br(game, env, resolver, &roots, deviable);
    let mut out = Overrides::default();
    for (k, &a) in &br.actions {
        if br.weights[k] > 0.0 {
            let mut probs = vec![0.0; br.sizes[k]];
            probs[a] = 1.0;
            out.insert(*k, probs);
        }
    }
    out
}

/// The root measure of our re-solve: chance times every player's blueprint reach (the
/// players' ranges), with a start left out where some player's own reach is under [`PRUNE`]
/// of that player's largest.
pub fn root_weights<S>(starts: &[Start<S>]) -> Vec<f64> {
    let n = starts.first().map_or(0, |s| s.reach.len());
    let max: Vec<f64> = (0..n)
        .map(|p| starts.iter().map(|s| s.reach[p]).fold(0.0, f64::max))
        .collect();
    starts
        .iter()
        .map(|s| {
            if (0..n).any(|p| s.reach[p] < PRUNE * max[p]) {
                0.0
            } else {
                s.weight(None)
            }
        })
        .collect()
}

/// A game by reference, so a solver can borrow it.
pub struct ByRef<'a, G>(pub &'a G);

impl<'a, G: Game> Game for ByRef<'a, G> {
    type State = G::State;

    fn num_players(&self) -> usize {
        self.0.num_players()
    }

    fn root(&self) -> G::State {
        self.0.root()
    }

    fn node(&self, s: &G::State) -> Node {
        self.0.node(s)
    }

    fn chance_outcomes(&self, s: &G::State, out: &mut Vec<(Action, f64)>) {
        self.0.chance_outcomes(s, out)
    }

    fn legal_actions(&self, s: &G::State, out: &mut Vec<Action>) {
        self.0.legal_actions(s, out)
    }

    fn apply(&self, s: &mut G::State, a: Action) {
        self.0.apply(s, a)
    }

    fn info_key(&self, s: &G::State) -> InfoKey {
        self.0.info_key(s)
    }

    fn utility(&self, s: &G::State, p: usize) -> f64 {
        self.0.utility(s, p)
    }
}

/// Our unsafe re-solve of a subgame game (its root deals the starts by [`root_weights`]): full-
/// width Linear CFR for `iterations`, every player learning. Returns each player's average
/// strategy at its own decisions (never the continuation picks) where its strategy sum is
/// positive; elsewhere the blueprint stays.
pub fn unsafe_solve<G: Game>(game: &G, iterations: u64) -> Vec<Overrides> {
    let mut cfr = Cfr::new(ByRef(game), Variant::Linear);
    cfr.run(iterations);
    let table = cfr.table();
    let sums = cfr.strategy_sums();
    let mut out = vec![Overrides::default(); game.num_players()];
    for idx in 0..table.len() as u32 {
        let key = table.key(idx);
        if key & PICK_BIT != 0 {
            continue;
        }
        let set = table.set(idx);
        let w = &sums[set.range()];
        let total: f64 = w.iter().sum();
        if total > 0.0 {
            out[set.player as usize].insert(key, w.iter().map(|x| x / total).collect());
        }
    }
    out
}

/// The largest change an update makes to `base`'s probabilities.
pub fn largest_change<P: Policy + ?Sized>(base: &P, update: &Overrides) -> f64 {
    let mut worst: f64 = 0.0;
    for (k, p) in update {
        let mut b = vec![0.0; p.len()];
        base.action_probs(*k, &mut b);
        for (x, y) in p.iter().zip(&b) {
            worst = worst.max((x - y).abs());
        }
    }
    worst
}
