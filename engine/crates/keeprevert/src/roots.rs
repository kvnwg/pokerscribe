//! The public states re-solved (pre-registration, section 4, "Roots").

use std::collections::BTreeMap;

use cfr::{child, Node};

use crate::toy::{PubSeq, Toy};

#[derive(Clone, Copy, Debug, PartialEq, Eq, PartialOrd, Ord, Hash)]
pub enum RootKind {
    /// Kuhn: every public state with a decision to come.
    Kuhn,
    /// Leduc round 1: a public state with a decision to come (in a three-player game, fewer
    /// than two raises so far).
    R1,
    /// Leduc round 2's start.
    R2,
}

impl RootKind {
    pub fn name(&self) -> &'static str {
        match self {
            RootKind::Kuhn => "kuhn",
            RootKind::R1 => "r1",
            RootKind::R2 => "r2",
        }
    }
}

/// Every public state at a decision, with one of its states.
pub fn decision_states<G: Toy>(game: &G) -> BTreeMap<PubSeq, G::State>
where
    G::State: Copy + Send + Sync,
{
    let mut out = BTreeMap::new();
    walk(game, &game.root(), &mut out);
    out
}

fn walk<G: Toy>(game: &G, s: &G::State, out: &mut BTreeMap<PubSeq, G::State>)
where
    G::State: Copy + Send + Sync,
{
    match game.node(s) {
        Node::Terminal => {}
        Node::Chance => {
            let mut outcomes = Vec::new();
            game.chance_outcomes(s, &mut outcomes);
            for (a, p) in outcomes {
                if p > 0.0 {
                    walk(game, &child(game, s, a), out);
                }
            }
        }
        Node::Player(_) => {
            if let Some(p) = game.public(s) {
                out.entry(p).or_insert(*s);
            }
            let mut actions = Vec::new();
            game.legal_actions(s, &mut actions);
            for a in actions {
                walk(game, &child(game, s, a), out);
            }
        }
    }
}

/// Kuhn's roots: every public state with a decision to come.
pub fn kuhn_roots<G: Toy>(game: &G) -> Vec<(PubSeq, RootKind)>
where
    G::State: Copy + Send + Sync,
{
    decision_states(game)
        .into_keys()
        .map(|p| (p, RootKind::Kuhn))
        .collect()
}

/// Leduc's roots (public tokens: 0 fold, 1 call, 2 raise, 3 the end of round 1, 4 + c the
/// public card): round 2's starts, and round 1's public states with a decision to come and, if
/// `max_raises` is given, fewer raises than that so far.
pub fn leduc_roots<G: Toy>(game: &G, max_raises: Option<usize>) -> Vec<(PubSeq, RootKind)>
where
    G::State: Copy + Send + Sync,
{
    let mut out = Vec::new();
    for (p, s) in decision_states(game) {
        let toks = p.tokens();
        if toks.contains(&3) {
            if *toks.last().unwrap() >= 4 {
                out.push((p, RootKind::R2));
            }
        } else if max_raises.is_none_or(|m| game.round_raises(&s) < m) {
            out.push((p, RootKind::R1));
        }
    }
    out
}
