//! Exact walks: expected values from a state, a public state's entries with their reaches, and
//! a best response confined to part of the tree (the subgame), valued from given roots.

use cfr::table::KeyMap;
use cfr::{child, Action, Game, Node, Policy};

use crate::toy::{PubSeq, Toy};

/// Every player's expected payoff from `s` when everyone follows `policy`.
pub fn values<G: Game, P: Policy + ?Sized>(game: &G, policy: &P, s: &G::State) -> Vec<f64> {
    let mut out = vec![0.0; game.num_players()];
    walk_values(game, policy, s, 1.0, &mut out);
    out
}

fn walk_values<G: Game, P: Policy + ?Sized>(
    game: &G,
    policy: &P,
    s: &G::State,
    w: f64,
    out: &mut [f64],
) {
    match game.node(s) {
        Node::Terminal => {
            for (p, o) in out.iter_mut().enumerate() {
                *o += w * game.utility(s, p);
            }
        }
        Node::Chance => {
            let mut outcomes = Vec::new();
            game.chance_outcomes(s, &mut outcomes);
            for (a, p) in outcomes {
                if p > 0.0 {
                    walk_values(game, policy, &child(game, s, a), w * p, out);
                }
            }
        }
        Node::Player(_) => {
            let mut actions = Vec::new();
            game.legal_actions(s, &mut actions);
            let mut probs = vec![0.0; actions.len()];
            policy.action_probs(game.info_key(s), &mut probs);
            for (&a, &p) in actions.iter().zip(&probs) {
                if p > 0.0 {
                    walk_values(game, policy, &child(game, s, a), w * p, out);
                }
            }
        }
    }
}

/// An entry of a public subgame: one of the first histories with that public state.
#[derive(Clone, Debug)]
pub struct Entry<S> {
    pub state: S,
    /// Chance's probability of reaching it (c_e).
    pub chance: f64,
    /// Each player's own reach of it under the trunk policy (pi_p(e)).
    pub reach: Vec<f64>,
}

impl<S> Entry<S> {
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

/// The entries of public state `target` (every one, whatever its reach), with chance's
/// probability and each player's own reach under `policy`.
pub fn entries<G: Toy, P: Policy + ?Sized>(
    game: &G,
    policy: &P,
    target: &PubSeq,
) -> Vec<Entry<G::State>>
where
    G::State: Copy + Send + Sync,
{
    let mut out = Vec::new();
    let mut reach = vec![1.0; game.num_players()];
    walk_entries(
        game,
        policy,
        target,
        &game.root(),
        1.0,
        &mut reach,
        &mut out,
    );
    out
}

fn walk_entries<G: Toy, P: Policy + ?Sized>(
    game: &G,
    policy: &P,
    target: &PubSeq,
    s: &G::State,
    chance: f64,
    reach: &mut Vec<f64>,
    out: &mut Vec<Entry<G::State>>,
) where
    G::State: Copy + Send + Sync,
{
    let node = game.node(s);
    if node == Node::Terminal {
        return;
    }
    if let Some(p) = game.public(s) {
        if p == *target {
            out.push(Entry {
                state: *s,
                chance,
                reach: reach.clone(),
            });
            return;
        }
        if !target.starts_with(&p) {
            return;
        }
    }
    match node {
        Node::Terminal => {}
        Node::Chance => {
            let mut outcomes = Vec::new();
            game.chance_outcomes(s, &mut outcomes);
            for (a, p) in outcomes {
                if p > 0.0 {
                    walk_entries(
                        game,
                        policy,
                        target,
                        &child(game, s, a),
                        chance * p,
                        reach,
                        out,
                    );
                }
            }
        }
        Node::Player(q) => {
            let mut actions = Vec::new();
            game.legal_actions(s, &mut actions);
            let mut probs = vec![0.0; actions.len()];
            policy.action_probs(game.info_key(s), &mut probs);
            let old = reach[q];
            for (&a, &p) in actions.iter().zip(&probs) {
                reach[q] = old * p;
                walk_entries(game, policy, target, &child(game, s, a), chance, reach, out);
            }
            reach[q] = old;
        }
    }
}

/// A best response of `player` that may deviate only at its decisions where `deviable` says
/// so (everywhere else it plays `env`, as everyone else does), valued from each of `roots`.
pub struct RestrictedBr {
    /// `player`'s expected payoff from each root under the best response.
    pub values: Vec<f64>,
    /// The action index chosen at each deviable information set reached from the roots.
    pub actions: KeyMap<usize>,
    /// Each such information set's counterfactual weight: the roots' weights times chance and
    /// the others' probabilities (never `player`'s own).
    pub weights: KeyMap<f64>,
    /// Each such information set's number of legal actions.
    pub sizes: KeyMap<usize>,
}

pub fn restricted_br<G, P, D>(
    game: &G,
    env: &P,
    player: usize,
    roots: &[(G::State, f64)],
    deviable: D,
) -> RestrictedBr
where
    G: Game,
    P: Policy + ?Sized,
    D: Fn(&G::State) -> bool,
{
    let mut br = Br {
        game,
        env,
        player,
        deviable,
        histories: KeyMap::default(),
        memo: KeyMap::default(),
    };
    for (s, w) in roots {
        br.collect(s, *w);
    }
    let keys: Vec<_> = br.histories.keys().copied().collect();
    let mut weights = KeyMap::default();
    let mut sizes = KeyMap::default();
    for k in keys {
        br.best_action(k);
        let hist = &br.histories[&k];
        let w: f64 = hist.iter().map(|(_, w)| *w).sum();
        weights.insert(k, w);
        sizes.insert(k, br.actions(&hist[0].0).len());
    }
    let values = roots.iter().map(|(s, _)| br.value(s)).collect();
    RestrictedBr {
        values,
        actions: br.memo,
        weights,
        sizes,
    }
}

struct Br<'a, G: Game, P: Policy + ?Sized, D> {
    game: &'a G,
    env: &'a P,
    player: usize,
    deviable: D,
    histories: KeyMap<Vec<(G::State, f64)>>,
    memo: KeyMap<usize>,
}

impl<'a, G: Game, P: Policy + ?Sized, D: Fn(&G::State) -> bool> Br<'a, G, P, D> {
    fn actions(&self, s: &G::State) -> Vec<Action> {
        let mut a = Vec::new();
        self.game.legal_actions(s, &mut a);
        a
    }

    fn probs(&self, s: &G::State, n: usize) -> Vec<f64> {
        let mut p = vec![0.0; n];
        self.env.action_probs(self.game.info_key(s), &mut p);
        p
    }

    fn collect(&mut self, s: &G::State, w: f64) {
        match self.game.node(s) {
            Node::Terminal => {}
            Node::Chance => {
                let mut outcomes = Vec::new();
                self.game.chance_outcomes(s, &mut outcomes);
                for (a, p) in outcomes {
                    if p > 0.0 {
                        self.collect(&child(self.game, s, a), w * p);
                    }
                }
            }
            Node::Player(q) => {
                let actions = self.actions(s);
                if q == self.player {
                    if (self.deviable)(s) {
                        self.histories
                            .entry(self.game.info_key(s))
                            .or_default()
                            .push((s.clone(), w));
                    }
                    for &a in &actions {
                        self.collect(&child(self.game, s, a), w);
                    }
                } else {
                    let probs = self.probs(s, actions.len());
                    for (&a, &p) in actions.iter().zip(&probs) {
                        if p > 0.0 {
                            self.collect(&child(self.game, s, a), w * p);
                        }
                    }
                }
            }
        }
    }

    fn best_action(&mut self, key: u64) -> usize {
        if let Some(&a) = self.memo.get(&key) {
            return a;
        }
        let hist = std::mem::take(
            self.histories
                .get_mut(&key)
                .expect("unknown information set"),
        );
        let actions = self.actions(&hist[0].0);
        let mut q = vec![0.0; actions.len()];
        for (h, w) in &hist {
            if *w == 0.0 {
                continue;
            }
            for (i, &a) in actions.iter().enumerate() {
                q[i] += w * self.value(&child(self.game, h, a));
            }
        }
        *self.histories.get_mut(&key).unwrap() = hist;
        let mut best = 0;
        for i in 1..q.len() {
            if q[i] > q[best] {
                best = i;
            }
        }
        self.memo.insert(key, best);
        best
    }

    fn value(&mut self, s: &G::State) -> f64 {
        match self.game.node(s) {
            Node::Terminal => self.game.utility(s, self.player),
            Node::Chance => {
                let mut outcomes = Vec::new();
                self.game.chance_outcomes(s, &mut outcomes);
                let mut v = 0.0;
                for (a, p) in outcomes {
                    if p > 0.0 {
                        v += p * self.value(&child(self.game, s, a));
                    }
                }
                v
            }
            Node::Player(q) => {
                let actions = self.actions(s);
                if q == self.player && (self.deviable)(s) {
                    let key = self.game.info_key(s);
                    let i = if self.histories.contains_key(&key) {
                        self.best_action(key)
                    } else {
                        // Reached only through a root of weight 0 or below one: any action.
                        0
                    };
                    self.value(&child(self.game, s, actions[i]))
                } else {
                    let probs = self.probs(s, actions.len());
                    let mut v = 0.0;
                    for (&a, &p) in actions.iter().zip(&probs) {
                        if p > 0.0 {
                            v += p * self.value(&child(self.game, s, a));
                        }
                    }
                    v
                }
            }
        }
    }
}
