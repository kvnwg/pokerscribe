//! The eight blueprints of each game (pre-registration, section 3), trained here.

use std::collections::HashSet;

use cfr::{
    child, Action, Cfr, Game, InfoKey, Mccfr, MccfrConfig, Node, Policy, Sampling, Solver,
    TabularPolicy, Variant,
};

use crate::policy::mix_uniform;

/// The blueprints, in the order they are trained and reported.
pub const NAMES: [&str; 8] = [
    "cfr10", "cfr100", "cfr1000", "es1e4", "es1e6", "abs1000", "mix5", "mix20",
];

pub struct Blueprint {
    pub name: &'static str,
    pub policy: TabularPolicy,
}

/// A game whose players see coarser information: `map` sends a key to its bucket's key.
pub struct Abstracted<G> {
    pub inner: G,
    pub map: Box<dyn Fn(InfoKey) -> InfoKey + Send + Sync>,
}

impl<G: Game> Game for Abstracted<G> {
    type State = G::State;

    fn num_players(&self) -> usize {
        self.inner.num_players()
    }

    fn root(&self) -> G::State {
        self.inner.root()
    }

    fn node(&self, s: &G::State) -> Node {
        self.inner.node(s)
    }

    fn chance_outcomes(&self, s: &G::State, out: &mut Vec<(Action, f64)>) {
        self.inner.chance_outcomes(s, out)
    }

    fn legal_actions(&self, s: &G::State, out: &mut Vec<Action>) {
        self.inner.legal_actions(s, out)
    }

    fn apply(&self, s: &mut G::State, a: Action) {
        self.inner.apply(s, a)
    }

    fn info_key(&self, s: &G::State) -> InfoKey {
        (self.map)(self.inner.info_key(s))
    }

    fn utility(&self, s: &G::State, p: usize) -> f64 {
        self.inner.utility(s, p)
    }
}

/// Kuhn with its two lowest cards merged (card 0 seen as card 1). Kuhn's key: player, card << 4,
/// history length << 8, bets << 16.
pub fn kuhn_abstraction(k: InfoKey) -> InfoKey {
    if (k >> 4) & 15 == 0 {
        (k & !(15 << 4)) | (1 << 4)
    } else {
        k
    }
}

/// Leduc with its two highest ranks merged, private and public card (a top-rank card seen as
/// the same suit of the rank below). Leduc's key: player, private << 2, public << 6 (15 before
/// it is dealt), history << 10; cards 2r and 2r + 1 have rank r.
pub fn leduc_abstraction(ranks: u64) -> impl Fn(InfoKey) -> InfoKey + Send + Sync {
    let top = 2 * (ranks - 1);
    move |k| {
        let merge = |c: u64| if c == top || c == top + 1 { c - 2 } else { c };
        let private = merge((k >> 2) & 15);
        let public = (k >> 6) & 15;
        let public = if public == 15 { 15 } else { merge(public) };
        (k & !(0xff << 2)) | private << 2 | public << 6
    }
}

/// `abs`, a policy of the abstracted game, played in the real game: every real information set
/// takes its bucket's probabilities.
pub fn lift<G: Game, P: Policy + ?Sized>(
    game: &G,
    map: &dyn Fn(InfoKey) -> InfoKey,
    abs: &P,
) -> TabularPolicy {
    let mut out = TabularPolicy::new();
    let mut seen = HashSet::new();
    lift_walk(game, map, abs, &game.root(), &mut seen, &mut out);
    out
}

fn lift_walk<G: Game, P: Policy + ?Sized>(
    game: &G,
    map: &dyn Fn(InfoKey) -> InfoKey,
    abs: &P,
    s: &G::State,
    seen: &mut HashSet<InfoKey>,
    out: &mut TabularPolicy,
) {
    match game.node(s) {
        Node::Terminal => {}
        Node::Chance => {
            let mut outcomes = Vec::new();
            game.chance_outcomes(s, &mut outcomes);
            for (a, p) in outcomes {
                if p > 0.0 {
                    lift_walk(game, map, abs, &child(game, s, a), seen, out);
                }
            }
        }
        Node::Player(q) => {
            let mut actions = Vec::new();
            game.legal_actions(s, &mut actions);
            let key = game.info_key(s);
            if seen.insert(key) {
                let mut probs = vec![0.0; actions.len()];
                abs.action_probs(map(key), &mut probs);
                out.insert(key, q, &probs);
            }
            for a in actions {
                lift_walk(game, map, abs, &child(game, s, a), seen, out);
            }
        }
    }
}

/// Trains the blueprints named in `only` (all of [`NAMES`] for `None`). `make` builds the game,
/// `map` is its abstraction, `seeds` the two MCCFR runs' seeds (es1e4, es1e6).
pub fn train<G, F>(
    make: F,
    map: Box<dyn Fn(InfoKey) -> InfoKey + Send + Sync>,
    seeds: [u64; 2],
    only: Option<&[&str]>,
) -> Vec<Blueprint>
where
    G: Game + Sync,
    F: Fn() -> G,
{
    let want = |name: &str| only.is_none_or(|o| o.contains(&name));
    let mut out = Vec::new();
    let cfr_wanted = ["cfr10", "cfr100", "cfr1000", "mix5", "mix20"]
        .iter()
        .any(|n| want(n));
    if cfr_wanted {
        let mut cfr = Cfr::new(make(), Variant::Vanilla);
        let mut cfr1000 = None;
        for (name, until) in [("cfr10", 10), ("cfr100", 100), ("cfr1000", 1000)] {
            cfr.run(until - cfr.iterations());
            let policy = cfr.average_policy();
            if name == "cfr1000" {
                cfr1000 = Some(policy.clone());
            }
            if want(name) {
                out.push(Blueprint { name, policy });
            }
        }
        let base = cfr1000.expect("trained to 1,000");
        for (name, share) in [("mix5", 0.05), ("mix20", 0.2)] {
            if want(name) {
                out.push(Blueprint {
                    name,
                    policy: mix_uniform(&base, share),
                });
            }
        }
    }
    for (name, n, seed) in [
        ("es1e4", 10_000u64, seeds[0]),
        ("es1e6", 1_000_000, seeds[1]),
    ] {
        if want(name) {
            let cfg = MccfrConfig::new(Sampling::External, seed).linear(n / 100, n);
            let mut solver = Mccfr::new(make(), cfg);
            solver.run(n);
            out.push(Blueprint {
                name,
                policy: solver.average_policy(),
            });
        }
    }
    if want("abs1000") {
        let game = make();
        let abs = Abstracted { inner: make(), map };
        let mut cfr = Cfr::new(abs, Variant::Vanilla);
        cfr.run(1000);
        let policy = cfr.average_policy();
        let lifted = lift(&game, &*cfr.game().map, &policy);
        out.push(Blueprint {
            name: "abs1000",
            policy: lifted,
        });
    }
    out.sort_by_key(|b| NAMES.iter().position(|n| *n == b.name));
    out
}
