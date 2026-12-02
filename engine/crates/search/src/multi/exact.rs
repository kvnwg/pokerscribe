//! Exact values and best responses in a multiway subgame that starts on the river (no card
//! to come), with two or three seats holding hands (Phase 8b, the check Q2: NashConv on
//! three-way river spots).
//!
//! Nothing is sampled. A best response picks, for each hand at each of its decisions, the
//! action worth the most against the others' fixed strategies; a value follows the profile
//! everywhere. Every deal counts with its weight in the subgame's own distribution (each
//! holder's pruned weight, the hands sharing no card), so these are the numbers of the game
//! the solver plays. A frozen decision (1.6) plays its own strategy in both, the seat's
//! best response included: the seat played it already.
//!
//! A hand's value at an end of the hand is a sum over the other holders' hands that it can
//! meet, each weighted by how likely its holder is to have reached that end with it. What
//! a seat wins at a showdown depends only on how its hand compares with each other
//! contender's (below, equal, above: the side pots and splits follow from those), so the
//! others' hands are counted by class, with the hands that share a card taken out by
//! inclusion and exclusion over the 52 cards: hands rank-sorted once, then one sweep per end
//! of the hand, O(n) with two holders and O(45 n) with three, for n hands.

use nlhe::{Card, MAX_PLAYERS};

use crate::cards::{card_mask, combo_cards, combo_index, eval_card, NUM_COMBOS};
use crate::multi::game::{LaterHands, MultiGame};
use crate::multi::tree::Kind;

/// How a seat's hand plays at a decision.
pub trait MultiPolicy: Sync {
    /// The probabilities of decision `node`'s actions for `combo` of the seat acting there.
    fn probs(&self, node: u32, combo: usize, out: &mut [f64]);
}

impl<F: Fn(u32, usize, &mut [f64]) + Sync> MultiPolicy for F {
    fn probs(&self, node: u32, combo: usize, out: &mut [f64]) {
        self(node, combo, out)
    }
}

/// Each player's value under a profile and the value of its best response, in chips per
/// deal (what the seat takes from the pots less what it puts in after the root).
#[derive(Clone, Debug, PartialEq)]
pub struct ExactReport {
    /// The players' seats (the seats that decide).
    pub seats: Vec<usize>,
    pub values: Vec<f64>,
    pub best: Vec<f64>,
    /// The pot at the root.
    pub pot: f64,
}

impl ExactReport {
    /// The sum over players of what a best response gains: 0 exactly at an equilibrium.
    pub fn nash_conv(&self) -> f64 {
        self.best.iter().zip(&self.values).map(|(b, v)| b - v).sum()
    }

    /// [`ExactReport::nash_conv`] as a share of the pot at the root.
    pub fn nash_conv_share(&self) -> f64 {
        self.nash_conv() / self.pot
    }
}

/// Whether a walk picks the best action or follows the profile.
#[derive(Clone, Copy, PartialEq, Eq)]
enum Mode {
    Best,
    Follow,
}

/// Classes of another hand against mine: lower, equal, higher.
const CLASSES: usize = 3;
const EQUAL: usize = 1;

struct Exact<'a, L, P: ?Sized> {
    game: &'a MultiGame<L>,
    policy: &'a P,
    /// Each combo's rank on the board (unused for the board's own combos).
    rank: Vec<u32>,
    /// The combos the board leaves, by rank, and where each group of equal ranks starts.
    sorted: Vec<u16>,
    groups: Vec<usize>,
    /// The board's cards as a mask.
    board: u64,
    /// The holders' seats, in seat order (the order of `game.ranges()`).
    holders: Vec<usize>,
}

/// Each player's exact value under `policy` and the value of its best response against the
/// others', in `game`, which must start on the river with two or three holders.
pub fn exact<L: LaterHands, P: MultiPolicy + ?Sized>(
    game: &MultiGame<L>,
    policy: &P,
) -> ExactReport {
    prepare(game, policy).report()
}

/// The values of each action at the root decision, by hand of the seat acting there
/// ([`root_actions`]): the numbers an EV loss is read from (S0.3, `bank`).
#[derive(Clone, Debug, PartialEq)]
pub struct RootActions {
    /// The seat acting at the root.
    pub seat: usize,
    /// `values[a][c]`: what hand `c` wins taking the root's action `a` (chips taken from the
    /// pots less chips put in from the root on), every later decision following the
    /// profile, summed over the other holders' hands it can meet, each weighted by its
    /// holder's weight. 0 for a hand off the seat's range.
    pub values: Vec<Vec<f64>>,
    /// `mass[c]`: the total weight of the others' hands that hand `c` meets (what `values`
    /// sum over), so `values[a][c] / mass[c]` is the hand's value per deal.
    pub mass: Vec<f64>,
    /// The seat's weight for each hand in the subgame (pruned and scaled as dealt; 0 off
    /// its range).
    pub weights: Vec<f64>,
}

/// Each action's exact value at the root, for every hand of the seat acting there, when
/// every later decision follows `policy` (a frozen one its own) in `game`, which must start
/// on the river with two or three holders and at a decision that is not frozen.
pub fn root_actions<L: LaterHands, P: MultiPolicy + ?Sized>(
    game: &MultiGame<L>,
    policy: &P,
) -> RootActions {
    let x = prepare(game, policy);
    let tree = game.tree();
    let root = tree.node(0);
    assert_eq!(root.kind, Kind::Decision, "the root is a decision");
    assert!(game.frozen(0).is_none(), "the root is not frozen");
    let seat = root.seat as usize;
    let k = x
        .holders
        .iter()
        .position(|&s| s == seat)
        .expect("the seat to act holds a hand");
    let reach = x.root_reach();
    let ones = [1.0; CLASSES * CLASSES];
    let mass = x.terminal_with(k, &reach, &ones);
    let values = (0..tree.num_actions(0))
        .map(|a| x.walk(tree.child(0, a), k, &reach, Mode::Follow))
        .collect();
    RootActions {
        seat,
        values,
        mass,
        weights: reach[k].clone(),
    }
}

/// The ranks and sorted hands of `game`'s board, ready to walk.
fn prepare<'a, L: LaterHands, P: MultiPolicy + ?Sized>(
    game: &'a MultiGame<L>,
    policy: &'a P,
) -> Exact<'a, L, P> {
    let tree = game.tree();
    assert_eq!(game.board().len(), 5, "the exact walk starts on the river");
    assert!(
        (0..tree.len() as u32).all(|id| !matches!(tree.node(id).kind, Kind::Chance | Kind::Leaf)),
        "no card may come, and no leaf"
    );
    let holders: Vec<usize> = game.ranges().iter().map(|r| r.seat).collect();
    assert!(
        (2..=3).contains(&holders.len()),
        "two or three seats holding hands, not {}",
        holders.len()
    );
    let board_cards = game.board();
    let board = card_mask(board_cards);
    let base = board_cards
        .iter()
        .fold(eval::Hand::new(), |h, &c| h.add(eval_card(c)));
    let mut rank = vec![0u32; NUM_COMBOS];
    let mut sorted = Vec::new();
    for (c, r) in rank.iter_mut().enumerate() {
        let [a, b] = combo_cards(c);
        if board & ((1 << a) | (1 << b)) != 0 {
            continue;
        }
        *r = base.add(eval_card(a)).add(eval_card(b)).eval7().value() as u32;
        sorted.push(c as u16);
    }
    sorted.sort_by_key(|&c| (rank[c as usize], c));
    let mut groups = Vec::new();
    for (k, &c) in sorted.iter().enumerate() {
        if k == 0 || rank[c as usize] != rank[sorted[k - 1] as usize] {
            groups.push(k);
        }
    }
    groups.push(sorted.len());
    Exact {
        game,
        policy,
        rank,
        sorted,
        groups,
        board,
        holders,
    }
}

impl<L: LaterHands, P: MultiPolicy + ?Sized> Exact<'_, L, P> {
    /// Each holder's weights at the root, over the 1,326 combos (holder order).
    fn root_reach(&self) -> Vec<Vec<f64>> {
        self.game
            .ranges()
            .iter()
            .map(|r| {
                let mut v = vec![0.0; NUM_COMBOS];
                for (&c, &w) in r.combos.iter().zip(&r.weights) {
                    v[c as usize] = w;
                }
                v
            })
            .collect()
    }

    fn report(&self) -> ExactReport {
        let ranges = self.game.ranges();
        let root_reach = self.root_reach();
        let seats = self.game.players().to_vec();
        let mut values = Vec::new();
        let mut best = Vec::new();
        let mut total: Option<f64> = None;
        for &seat in &seats {
            let k = self.holders.iter().position(|&s| s == seat).unwrap();
            let w = &root_reach[k];
            // Every deal's weight: the masses of the others' hands met, summed over classes.
            let z: f64 = {
                let ones = [1.0; CLASSES * CLASSES];
                let mass = self.terminal_with(k, &root_reach, &ones);
                ranges[k]
                    .combos
                    .iter()
                    .map(|&c| w[c as usize] * mass[c as usize])
                    .sum()
            };
            if let Some(t) = total {
                debug_assert!(((z - t) / t).abs() < 1e-9, "{z} {t}");
            }
            total = Some(z);
            for (mode, out) in [(Mode::Follow, &mut values), (Mode::Best, &mut best)] {
                let v = self.walk(0, k, &root_reach, mode);
                let sum: f64 = ranges[k]
                    .combos
                    .iter()
                    .map(|&c| w[c as usize] * v[c as usize])
                    .sum();
                out.push(sum / z);
            }
        }
        ExactReport {
            seats,
            values,
            best,
            pot: self.game.tree().state(0).pot() as f64,
        }
    }

    /// The values of holder `k`'s combos at `node`, summed over the others' hands weighted
    /// by their `reach` (holder order).
    fn walk(&self, node: u32, k: usize, reach: &[Vec<f64>], mode: Mode) -> Vec<f64> {
        let tree = self.game.tree();
        let n = tree.node(node);
        match n.kind {
            Kind::Terminal => self.terminal(node, k, reach),
            Kind::Chance | Kind::Leaf => unreachable!("checked: no card comes, no leaf"),
            Kind::Decision => {
                let seat = n.seat as usize;
                let actor = self.holders.iter().position(|&s| s == seat).unwrap();
                let m = tree.num_actions(node);
                let live = &self.game.ranges()[actor].combos;
                // The actor's probabilities, [combo][action] for its live combos: a frozen
                // decision's own (1.6), else the profile's.
                let frozen = self.game.frozen(node);
                let mut probs = vec![0.0; live.len() * m];
                for (i, &c) in live.iter().enumerate() {
                    let row = &mut probs[i * m..(i + 1) * m];
                    match frozen {
                        Some(f) => {
                            let c = c as usize;
                            row.copy_from_slice(&f[c * m..(c + 1) * m]);
                        }
                        None => self.policy.probs(node, c as usize, row),
                    }
                }
                if actor == k {
                    let children: Vec<Vec<f64>> = (0..m)
                        .map(|a| self.walk(tree.child(node, a), k, reach, mode))
                        .collect();
                    let mut out = vec![0.0; NUM_COMBOS];
                    for (i, &c) in live.iter().enumerate() {
                        let c = c as usize;
                        // No best response at a frozen decision: the seat played it already.
                        out[c] = match mode {
                            Mode::Best if frozen.is_none() => children
                                .iter()
                                .map(|v| v[c])
                                .fold(f64::NEG_INFINITY, f64::max),
                            _ => (0..m).map(|a| probs[i * m + a] * children[a][c]).sum(),
                        };
                    }
                    out
                } else {
                    let mut out = vec![0.0; NUM_COMBOS];
                    let mut next = reach.to_vec();
                    for a in 0..m {
                        for (i, &c) in live.iter().enumerate() {
                            next[actor][c as usize] = reach[actor][c as usize] * probs[i * m + a];
                        }
                        let v = self.walk(tree.child(node, a), k, &next, mode);
                        for (o, x) in out.iter_mut().zip(&v) {
                            *o += x;
                        }
                    }
                    out
                }
            }
        }
    }

    /// Holder `k`'s values at terminal `node`.
    fn terminal(&self, node: u32, k: usize, reach: &[Vec<f64>]) -> Vec<f64> {
        let tree = self.game.tree();
        let seat = self.holders[k];
        let others: Vec<usize> = (0..self.holders.len()).filter(|&j| j != k).collect();
        // What the seat wins for each class of each other hand: its own hand ranks 1, and
        // another lower 0, equal 1, higher 2.
        let mut f = [0.0; CLASSES * CLASSES];
        for c1 in 0..CLASSES {
            for c2 in 0..CLASSES {
                if others.len() == 1 && c2 > 0 {
                    continue;
                }
                let mut ranks = [0u32; MAX_PLAYERS];
                ranks[seat] = 1;
                ranks[self.holders[others[0]]] = c1 as u32;
                if others.len() == 2 {
                    ranks[self.holders[others[1]]] = c2 as u32;
                }
                f[c1 * CLASSES + c2] = tree.payoff(node, &ranks, seat);
            }
        }
        self.terminal_with(k, reach, &f)
    }

    /// Holder `k`'s values, by combo, when it wins `f[c1 * 3 + c2]` against the others'
    /// hands of classes `c1` and `c2`, the others' hands weighted by `reach`.
    fn terminal_with(
        &self,
        k: usize,
        reach: &[Vec<f64>],
        f: &[f64; CLASSES * CLASSES],
    ) -> Vec<f64> {
        let others: Vec<usize> = (0..self.holders.len()).filter(|&j| j != k).collect();
        let mut out = vec![0.0; NUM_COMBOS];
        let mine = &self.game.ranges()[k].combos;
        let mut wanted = vec![false; NUM_COMBOS];
        for &c in mine {
            wanted[c as usize] = true;
        }
        // The vectors swept: each other holder's reach, and with two, their product (the
        // same hand held by both, counted twice by the card terms).
        let mut vectors: Vec<&[f64]> = others.iter().map(|&j| &reach[j][..]).collect();
        let product: Vec<f64>;
        if others.len() == 2 {
            product = reach[others[0]]
                .iter()
                .zip(&reach[others[1]])
                .map(|(a, b)| a * b)
                .collect();
            vectors.push(&product);
        }
        let v = vectors.len();
        let mut all_tot = vec![0.0; v];
        let mut all_card = vec![[0.0f64; 52]; v];
        for (t, vec) in vectors.iter().enumerate() {
            for &c in &self.sorted {
                let r = vec[c as usize];
                if r != 0.0 {
                    let [a, b] = combo_cards(c as usize);
                    all_tot[t] += r;
                    all_card[t][a as usize] += r;
                    all_card[t][b as usize] += r;
                }
            }
        }
        let mut pre_tot = vec![0.0; v];
        let mut pre_card = vec![[0.0f64; 52]; v];
        let mut grp_tot = vec![0.0; v];
        let mut grp_card = vec![[0.0f64; 52]; v];
        // Per class, the total and the per-card sums of a vector.
        let class_tot = |t: usize, c: usize, pre: &[f64], grp: &[f64], all: &[f64]| match c {
            0 => pre[t],
            EQUAL => grp[t],
            _ => all[t] - pre[t] - grp[t],
        };
        let free: Vec<Card> = (0..52u8).filter(|&x| self.board & (1 << x) == 0).collect();
        for g in 0..self.groups.len() - 1 {
            let members = &self.sorted[self.groups[g]..self.groups[g + 1]];
            for t in 0..v {
                grp_tot[t] = 0.0;
                grp_card[t] = [0.0; 52];
                for &c in members {
                    let r = vectors[t][c as usize];
                    if r != 0.0 {
                        let [a, b] = combo_cards(c as usize);
                        grp_tot[t] += r;
                        grp_card[t][a as usize] += r;
                        grp_card[t][b as usize] += r;
                    }
                }
            }
            for &h in members {
                if !wanted[h as usize] {
                    continue;
                }
                let h = h as usize;
                let [a, b] = combo_cards(h);
                let my_rank = self.rank[h];
                let class_of = |c: usize| match self.rank[c].cmp(&my_rank) {
                    std::cmp::Ordering::Less => 0,
                    std::cmp::Ordering::Equal => EQUAL,
                    std::cmp::Ordering::Greater => 2,
                };
                let card_sum = |t: usize, c: usize, x: usize| match c {
                    0 => pre_card[t][x],
                    EQUAL => grp_card[t][x],
                    _ => all_card[t][x] - pre_card[t][x] - grp_card[t][x],
                };
                // The mass of vector t's hands of class c that share no card with mine.
                let a_mass = |t: usize, c: usize| {
                    let mut m = class_tot(t, c, &pre_tot, &grp_tot, &all_tot)
                        - card_sum(t, c, a as usize)
                        - card_sum(t, c, b as usize);
                    if c == EQUAL {
                        m += vectors[t][h];
                    }
                    m
                };
                let mut value = 0.0;
                if others.len() == 1 {
                    for c in 0..CLASSES {
                        value += f[c * CLASSES] * a_mass(0, c);
                    }
                } else {
                    // The mass of vector t's hands of class c holding card x and none of
                    // mine, for every free card x not in my hand.
                    let mut s = [[[0.0f64; 52]; CLASSES]; 2];
                    for (t, by_class) in s.iter_mut().enumerate() {
                        for (c, by_card) in by_class.iter_mut().enumerate() {
                            for &x in &free {
                                if x == a || x == b {
                                    continue;
                                }
                                let x = x as usize;
                                let mut m = card_sum(t, c, x);
                                for y in [a, b] {
                                    let o = combo_index(x as Card, y);
                                    if class_of(o) == c {
                                        m -= vectors[t][o];
                                    }
                                }
                                by_card[x] = m;
                            }
                        }
                    }
                    let a1: [f64; CLASSES] = std::array::from_fn(|c| a_mass(0, c));
                    let a2: [f64; CLASSES] = std::array::from_fn(|c| a_mass(1, c));
                    for c1 in 0..CLASSES {
                        for c2 in 0..CLASSES {
                            let fx = f[c1 * CLASSES + c2];
                            if fx == 0.0 {
                                continue;
                            }
                            let mut shared = 0.0;
                            for &x in &free {
                                shared += s[0][c1][x as usize] * s[1][c2][x as usize];
                            }
                            let mut m = a1[c1] * a2[c2] - shared;
                            if c1 == c2 {
                                m += a_mass(2, c1);
                            }
                            value += fx * m;
                        }
                    }
                }
                out[h] = value;
            }
            for t in 0..v {
                pre_tot[t] += grp_tot[t];
                for x in 0..52 {
                    pre_card[t][x] += grp_card[t][x];
                }
            }
        }
        out
    }
}
