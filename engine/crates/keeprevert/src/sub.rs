//! A public subgame as a `cfr::Game` of its own: a root that deals its entries, then the game
//! below them, either to the end (full depth) or to our search's leaves, where players pick
//! continuations and the leaf pays the exact expectation of the rest of the hand.

use std::collections::HashMap;
use std::sync::Arc;

use cfr::table::KeyMap;
use cfr::{child, Action, Game, InfoKey, Node, Policy};

use crate::policy::biased;
use crate::toy::{PubSeq, Toy};

/// Set in the information key of a continuation pick (never in Kuhn's or Leduc's keys).
pub const PICK_BIT: u64 = 1 << 63;
/// Continuations at a leaf: the blueprint, and biased toward fold, check or call, bet or raise
/// (`search::multi::rollout::CONTINUATIONS`).
pub const CONTINUATIONS: usize = 4;
/// The bias of a continuation (`search::leaf::BIAS`).
pub const BIAS: f64 = 5.0;
pub const MAX_PLAYERS: usize = 4;

/// Where a depth-limited subgame stops (`search::multi::DepthRule`).
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct LeafRule {
    /// A leaf where the next public card would be dealt.
    pub next_card: bool,
    /// A leaf right after this many bets and raises in the round.
    pub raises: Option<usize>,
}

impl LeafRule {
    pub fn is_leaf<G: Toy>(&self, game: &G, s: &G::State) -> bool
    where
        G::State: Copy + Send + Sync,
    {
        match game.node(s) {
            Node::Terminal => false,
            Node::Chance => self.next_card && game.card_leaf(s),
            Node::Player(_) => self.raises.is_some_and(|r| game.round_raises(s) >= r),
        }
    }
}

/// Who picks a continuation at a leaf.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Choosers {
    /// Every player still in the hand (our multiway leaves).
    InHand,
    /// Every player still in the hand but this one, who plays the blueprint (Phase 7's
    /// leaves in a pot of two, the opponent choosing).
    InHandBut(usize),
}

/// The exact value of the rest of the hand from each leaf history, for every combination of
/// continuations of the players in the hand there (seat order, base 4, the first player the
/// lowest digit).
#[derive(Default)]
pub struct LeafTable {
    pub values: HashMap<u128, Vec<[f64; MAX_PLAYERS]>>,
}

impl LeafTable {
    /// The leaves below every one of `roots` (states of `game`) under `rule`, valued with the
    /// blueprint `policy` biased by each player's continuation.
    pub fn build<G: Toy, P: Policy + ?Sized + Sync>(
        game: &G,
        policy: &P,
        rule: LeafRule,
        roots: &[G::State],
    ) -> LeafTable
    where
        G::State: Copy + Send + Sync,
    {
        let mut leaves: HashMap<u128, G::State> = HashMap::new();
        for r in roots {
            find_leaves(game, rule, r, &mut leaves);
        }
        let mut table = LeafTable::default();
        for (id, s) in leaves {
            let players = in_hand(game, &s);
            let v = leaf_values(game, policy, &s, &players);
            table.values.insert(id, v);
        }
        table
    }

    /// Adds the leaves below `roots` not yet valued.
    pub fn extend<G: Toy, P: Policy + ?Sized + Sync>(
        &mut self,
        game: &G,
        policy: &P,
        rule: LeafRule,
        roots: &[G::State],
    ) where
        G::State: Copy + Send + Sync,
    {
        let mut leaves: HashMap<u128, G::State> = HashMap::new();
        for r in roots {
            find_leaves(game, rule, r, &mut leaves);
        }
        for (id, s) in leaves {
            self.values.entry(id).or_insert_with(|| {
                let players = in_hand(game, &s);
                leaf_values(game, policy, &s, &players)
            });
        }
    }
}

fn in_hand<G: Toy>(game: &G, s: &G::State) -> Vec<usize>
where
    G::State: Copy + Send + Sync,
{
    (0..game.num_players())
        .filter(|&p| game.in_hand(s, p))
        .collect()
}

fn find_leaves<G: Toy>(game: &G, rule: LeafRule, s: &G::State, out: &mut HashMap<u128, G::State>)
where
    G::State: Copy + Send + Sync,
{
    if rule.is_leaf(game, s) {
        out.insert(game.history_id(s), *s);
        return;
    }
    match game.node(s) {
        Node::Terminal => {}
        Node::Chance => {
            let mut outcomes = Vec::new();
            game.chance_outcomes(s, &mut outcomes);
            for (a, p) in outcomes {
                if p > 0.0 {
                    find_leaves(game, rule, &child(game, s, a), out);
                }
            }
        }
        Node::Player(_) => {
            let mut actions = Vec::new();
            game.legal_actions(s, &mut actions);
            for a in actions {
                find_leaves(game, rule, &child(game, s, a), out);
            }
        }
    }
}

/// Every combination's payoffs from leaf `s`, by one walk carrying all combinations.
fn leaf_values<G: Toy, P: Policy + ?Sized>(
    game: &G,
    policy: &P,
    s: &G::State,
    players: &[usize],
) -> Vec<[f64; MAX_PLAYERS]>
where
    G::State: Copy + Send + Sync,
{
    let combos = CONTINUATIONS.pow(players.len() as u32);
    // The digit of each player in a combination (None for one not in the hand: blueprint).
    let mut pos = [None; MAX_PLAYERS];
    for (i, &p) in players.iter().enumerate() {
        pos[p] = Some(i);
    }
    let mut out = vec![[0.0; MAX_PLAYERS]; combos];
    walk_combos(game, policy, s, &pos, &mut out);
    out
}

fn walk_combos<G: Toy, P: Policy + ?Sized>(
    game: &G,
    policy: &P,
    s: &G::State,
    pos: &[Option<usize>; MAX_PLAYERS],
    out: &mut [[f64; MAX_PLAYERS]],
) where
    G::State: Copy + Send + Sync,
{
    let n = game.num_players();
    match game.node(s) {
        Node::Terminal => {
            for v in out.iter_mut() {
                for (p, x) in v.iter_mut().enumerate().take(n) {
                    *x = game.utility(s, p);
                }
            }
        }
        Node::Chance => {
            let mut outcomes = Vec::new();
            game.chance_outcomes(s, &mut outcomes);
            out.iter_mut().for_each(|v| *v = [0.0; MAX_PLAYERS]);
            let mut sub = vec![[0.0; MAX_PLAYERS]; out.len()];
            for (a, p) in outcomes {
                if p > 0.0 {
                    walk_combos(game, policy, &child(game, s, a), pos, &mut sub);
                    for (o, v) in out.iter_mut().zip(&sub) {
                        for k in 0..n {
                            o[k] += p * v[k];
                        }
                    }
                }
            }
        }
        Node::Player(q) => {
            let mut actions = Vec::new();
            game.legal_actions(s, &mut actions);
            let m = actions.len();
            let mut base = vec![0.0; m];
            policy.action_probs(game.info_key(s), &mut base);
            let kinds: Vec<usize> = actions.iter().map(|&a| game.kind(s, a)).collect();
            // probs[c][a]: continuation c's probability of action a.
            let mut probs = vec![vec![0.0; m]; CONTINUATIONS];
            for (c, pr) in probs.iter_mut().enumerate() {
                let fav = if c == 0 { None } else { Some(c - 1) };
                biased(&base, &kinds, fav, BIAS, pr);
            }
            out.iter_mut().for_each(|v| *v = [0.0; MAX_PLAYERS]);
            let mut sub = vec![[0.0; MAX_PLAYERS]; out.len()];
            for (i, &a) in actions.iter().enumerate() {
                if probs.iter().all(|pr| pr[i] == 0.0) {
                    continue;
                }
                walk_combos(game, policy, &child(game, s, a), pos, &mut sub);
                for (combo, (o, v)) in out.iter_mut().zip(&sub).enumerate() {
                    let c = match pos[q] {
                        Some(d) => (combo / CONTINUATIONS.pow(d as u32)) % CONTINUATIONS,
                        None => 0,
                    };
                    let p = probs[c][i];
                    if p > 0.0 {
                        for k in 0..n {
                            o[k] += p * v[k];
                        }
                    }
                }
            }
        }
    }
}

/// A few seats, without allocating.
#[derive(Clone, Copy, Debug, Default)]
pub struct Seats {
    n: u8,
    seats: [u8; MAX_PLAYERS],
}

impl Seats {
    pub fn push(&mut self, p: usize) {
        self.seats[self.n as usize] = p as u8;
        self.n += 1;
    }

    pub fn len(&self) -> usize {
        self.n as usize
    }

    pub fn is_empty(&self) -> bool {
        self.n == 0
    }

    pub fn get(&self, i: usize) -> usize {
        self.seats[i] as usize
    }

    pub fn iter(&self) -> impl Iterator<Item = usize> + '_ {
        self.seats[..self.n as usize].iter().map(|&p| p as usize)
    }
}

/// The depth limit of a subgame: its rule, who picks, and the leaves' values.
#[derive(Clone)]
pub struct Limited {
    pub rule: LeafRule,
    pub choosers: Choosers,
    pub table: Arc<LeafTable>,
}

/// A state of a [`SubGame`].
#[derive(Clone, Copy, Debug)]
pub enum SubState<S: Copy> {
    /// The root: a chance node that deals the entries.
    Root,
    /// A state of the game inside the subgame.
    In(S),
    /// At leaf `s`: `next` players of the leaf's choosers have picked, their picks in `combo`.
    Pick { s: S, next: u8, combo: u16 },
}

/// A public subgame as a game. In full depth it is the game below the entries; with a depth
/// limit, a leaf becomes a run of continuation picks (each from the leaf's public state and
/// the picker's own card) followed by the leaf table's payoff.
pub struct SubGame<'a, G: Toy>
where
    G::State: Copy + Send + Sync,
{
    pub game: &'a G,
    pub entries: Vec<G::State>,
    /// The root's chance outcomes: entry indices with probabilities (for solving).
    pub root: Vec<(Action, f64)>,
    pub limited: Option<Limited>,
    /// Leaf public states, numbered for the picks' keys.
    leaf_ids: HashMap<PubSeq, u32>,
}

impl<'a, G: Toy> SubGame<'a, G>
where
    G::State: Copy + Send + Sync,
{
    pub fn new(
        game: &'a G,
        entries: Vec<G::State>,
        root_weights: &[f64],
        limited: Option<Limited>,
    ) -> Self {
        let total: f64 = root_weights.iter().sum();
        let root = root_weights
            .iter()
            .enumerate()
            .filter(|(_, &w)| w > 0.0)
            .map(|(i, &w)| (i as Action, w / total))
            .collect();
        let mut leaf_ids = HashMap::new();
        if let Some(l) = &limited {
            let mut leaves = HashMap::new();
            for e in &entries {
                find_leaves(game, l.rule, e, &mut leaves);
            }
            let mut pubs: Vec<PubSeq> = leaves
                .values()
                .map(|s| game.public(s).expect("a leaf after the deal"))
                .collect();
            pubs.sort();
            pubs.dedup();
            for (i, p) in pubs.into_iter().enumerate() {
                leaf_ids.insert(p, i as u32);
            }
        }
        SubGame {
            game,
            entries,
            root,
            limited,
            leaf_ids,
        }
    }

    /// The state of entry `i`.
    pub fn entry(&self, i: usize) -> SubState<G::State> {
        self.enter(self.entries[i])
    }

    fn enter(&self, s: G::State) -> SubState<G::State> {
        match &self.limited {
            Some(l) if l.rule.is_leaf(self.game, &s) => SubState::Pick {
                s,
                next: 0,
                combo: 0,
            },
            _ => SubState::In(s),
        }
    }

    /// The players in the hand at leaf `s` and the choosers among them.
    fn pickers(&self, s: &G::State) -> (Seats, Seats) {
        let mut players = Seats::default();
        for p in 0..self.game.num_players() {
            if self.game.in_hand(s, p) {
                players.push(p);
            }
        }
        let mut choosers = Seats::default();
        let skip = match self.limited.as_ref().expect("a depth limit").choosers {
            Choosers::InHand => None,
            Choosers::InHandBut(r) => Some(r),
        };
        for p in players.iter() {
            if Some(p) != skip {
                choosers.push(p);
            }
        }
        (players, choosers)
    }

    /// Whether `s` is a state of the game proper (not a pick or the root).
    pub fn is_inner(s: &SubState<G::State>) -> bool {
        matches!(s, SubState::In(_))
    }
}

impl<'a, G: Toy> Game for SubGame<'a, G>
where
    G::State: Copy + Send + Sync,
{
    type State = SubState<G::State>;

    fn num_players(&self) -> usize {
        self.game.num_players()
    }

    fn root(&self) -> Self::State {
        SubState::Root
    }

    fn node(&self, s: &Self::State) -> Node {
        match s {
            SubState::Root => Node::Chance,
            SubState::In(x) => self.game.node(x),
            SubState::Pick { s, next, .. } => {
                let (_, choosers) = self.pickers(s);
                if (*next as usize) < choosers.len() {
                    Node::Player(choosers.get(*next as usize))
                } else {
                    Node::Terminal
                }
            }
        }
    }

    fn chance_outcomes(&self, s: &Self::State, out: &mut Vec<(Action, f64)>) {
        match s {
            SubState::Root => out.extend_from_slice(&self.root),
            SubState::In(x) => self.game.chance_outcomes(x, out),
            SubState::Pick { .. } => unreachable!("a pick is no chance node"),
        }
    }

    fn legal_actions(&self, s: &Self::State, out: &mut Vec<Action>) {
        match s {
            SubState::In(x) => self.game.legal_actions(x, out),
            SubState::Pick { .. } => out.extend(0..CONTINUATIONS as Action),
            SubState::Root => unreachable!("the root is a chance node"),
        }
    }

    fn apply(&self, s: &mut Self::State, a: Action) {
        *s = match *s {
            SubState::Root => self.entry(a as usize),
            SubState::In(x) => self.enter(child(self.game, &x, a)),
            SubState::Pick { s: x, next, combo } => {
                let (players, choosers) = self.pickers(&x);
                let p = choosers.get(next as usize);
                let d = players.iter().position(|q| q == p).unwrap();
                SubState::Pick {
                    s: x,
                    next: next + 1,
                    combo: combo + (a as u16) * (CONTINUATIONS as u16).pow(d as u32),
                }
            }
        }
    }

    fn info_key(&self, s: &Self::State) -> InfoKey {
        match s {
            SubState::In(x) => self.game.info_key(x),
            SubState::Pick { s: x, next, .. } => {
                let (_, choosers) = self.pickers(x);
                let p = choosers.get(*next as usize);
                let leaf = self.leaf_ids[&self.game.public(x).unwrap()];
                PICK_BIT | (leaf as u64) << 24 | (p as u64) << 16 | self.game.private(x, p) as u64
            }
            SubState::Root => unreachable!("the root is a chance node"),
        }
    }

    fn utility(&self, s: &Self::State, player: usize) -> f64 {
        match s {
            SubState::In(x) => self.game.utility(x, player),
            SubState::Pick { s: x, combo, .. } => {
                let l = self.limited.as_ref().unwrap();
                l.table.values[&self.game.history_id(x)][*combo as usize][player]
            }
            SubState::Root => unreachable!("the root is no terminal"),
        }
    }
}

/// Every player's information keys in a subgame, with the entries' states, for quick lookups:
/// the keys of `player`'s decisions (not picks) below the entries.
pub fn inner_keys<G: Toy>(sub: &SubGame<'_, G>, player: usize) -> KeyMap<()>
where
    G::State: Copy + Send + Sync,
{
    let mut out = KeyMap::default();
    for i in 0..sub.entries.len() {
        collect_keys(sub, &sub.entry(i), player, &mut out);
    }
    out
}

fn collect_keys<G: Toy>(
    sub: &SubGame<'_, G>,
    s: &SubState<G::State>,
    player: usize,
    out: &mut KeyMap<()>,
) where
    G::State: Copy + Send + Sync,
{
    match sub.node(s) {
        Node::Terminal => {}
        Node::Chance => {
            let mut outcomes = Vec::new();
            sub.chance_outcomes(s, &mut outcomes);
            for (a, p) in outcomes {
                if p > 0.0 {
                    collect_keys(sub, &child(sub, s, a), player, out);
                }
            }
        }
        Node::Player(q) => {
            if q == player && SubGame::<G>::is_inner(s) {
                out.insert(sub.info_key(s), ());
            }
            let mut actions = Vec::new();
            sub.legal_actions(s, &mut actions);
            for a in actions {
                collect_keys(sub, &child(sub, s, a), player, out);
            }
        }
    }
}
