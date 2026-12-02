//! Exact values and best responses in a multiway subgame that starts on the turn or the
//! river and is played to the end of the hand (no leaf), with two or three seats holding
//! hands (Phase 8b, the check Q2: NashConv on three-way river and turn spots).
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
//!
//! From the turn, a chance node deals the river as the game does: uniformly, one of the
//! cards on no board and in no holder's hand. Whatever the hands, a deal leaves 48 - 2h of
//! them for h holders, so the walk below the chance node runs once for each card not on the
//! board, on that board's ranks, and each run counts 1/(48 - 2h): a hand holding the card
//! is on no deal with it and counts for nothing there (the board's ranks leave it out). On
//! the river the decisions read the policy's strategy for the information set the solver
//! learns in ([`crate::multi::MultiGame::key`]): the river card, and the hand by its
//! [`LaterHands`] number on the five cards. On the turn only a fold ends the hand (a
//! showdown waits for the river), so the turn's ends rank every hand the same.

use std::sync::atomic::{AtomicUsize, Ordering::Relaxed};

use nlhe::{Card, MAX_PLAYERS};

use crate::cards::{card_mask, combo_cards, combo_index, eval_card, NUM_COMBOS};
use crate::multi::game::{LaterHands, MultiGame};
use crate::multi::tree::Kind;

/// How a seat's hand plays at a decision.
pub trait MultiPolicy: Sync {
    /// The probabilities of decision `node`'s actions for `combo` of the seat acting there,
    /// at a decision of the root's round.
    fn probs(&self, node: u32, combo: usize, out: &mut [f64]);

    /// The probabilities at decision `node` after the root's round, for the acting seat's
    /// hand known by `hand` (its [`LaterHands`] number) with `later` the cards dealt since
    /// the root, packed as [`crate::multi::MultiState::later`] packs them: the information
    /// set [`MultiGame::key`] names. A policy of the root's round alone has none (the
    /// default panics).
    fn later_probs(&self, node: u32, later: u16, hand: u32, out: &mut [f64]) {
        let _ = (later, hand, out);
        panic!("decision {node} is after the root's round, and this policy plays that round only")
    }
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

/// A holder's values, by combo: following the profile, and best responding to the others'.
/// A walk computes both at once: the others play the same in both, so the ends of the hand
/// are swept once.
struct Values {
    follow: Vec<f64>,
    best: Vec<f64>,
}

impl Values {
    fn zero() -> Values {
        Values {
            follow: vec![0.0; NUM_COMBOS],
            best: vec![0.0; NUM_COMBOS],
        }
    }

    fn add(&mut self, other: &Values) {
        for (o, x) in self.follow.iter_mut().zip(&other.follow) {
            *o += x;
        }
        for (o, x) in self.best.iter_mut().zip(&other.best) {
            *o += x;
        }
    }
}

/// Classes of another hand against mine: lower, equal, higher.
const CLASSES: usize = 3;
const EQUAL: usize = 1;

/// A board's ranks for the sweeps at the ends of the hand.
struct Ranks {
    /// The board's cards as a mask.
    board: u64,
    /// Each combo's rank on the board (0 for every combo on four cards, and for the combos
    /// the sweeps leave out).
    rank: Vec<u32>,
    /// The combos the sweeps count, by rank: those in some holder's range that the board
    /// leaves (no other has any reach). And where each group of equal ranks starts.
    sorted: Vec<u16>,
    groups: Vec<usize>,
    /// The cards not on the board.
    free: Vec<Card>,
}

impl Ranks {
    /// The ranks on `cards` of the combos `counted` marks.
    fn new(cards: &[Card], counted: &[bool]) -> Ranks {
        let board = card_mask(cards);
        let base = cards
            .iter()
            .fold(eval::Hand::new(), |h, &c| h.add(eval_card(c)));
        let mut rank = vec![0u32; NUM_COMBOS];
        let mut sorted = Vec::new();
        for (c, r) in rank.iter_mut().enumerate() {
            let [a, b] = combo_cards(c);
            if !counted[c] || board & ((1 << a) | (1 << b)) != 0 {
                continue;
            }
            if cards.len() == 5 {
                *r = base.add(eval_card(a)).add(eval_card(b)).eval7().value() as u32;
            }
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
        Ranks {
            board,
            rank,
            sorted,
            groups,
            free: (0..52u8).filter(|&x| board & (1 << x) == 0).collect(),
        }
    }
}

/// A river card dealt below a chance node: the board's ranks with it, the packed cards
/// since the root, and each combo's [`LaterHands`] number on the five cards (0 for the
/// combos the board takes).
struct River {
    ranks: Ranks,
    later: u16,
    hands: Vec<u32>,
}

/// Where a walk is: the board's ranks, and after the root's round the river dealt.
#[derive(Clone, Copy)]
struct Here<'r> {
    ranks: &'r Ranks,
    river: Option<&'r River>,
}

struct Exact<'a, L, P: ?Sized> {
    game: &'a MultiGame<L>,
    policy: &'a P,
    /// The root board's ranks.
    root: Ranks,
    /// From the turn, each river card's (in card order).
    rivers: Vec<River>,
    /// The holders' seats, in seat order (the order of `game.ranges()`).
    holders: Vec<usize>,
    /// Each holder's live combos, by combo.
    live: Vec<Vec<bool>>,
    /// The threads the rivers are walked on.
    threads: usize,
}

/// Each player's exact value under `policy` and the value of its best response against the
/// others', in `game`, which must start on the turn or the river, have no leaf and two or
/// three holders. From the turn the rivers are walked on every thread the machine has (the
/// numbers are the same on any number of threads).
pub fn exact<L: LaterHands, P: MultiPolicy + ?Sized>(
    game: &MultiGame<L>,
    policy: &P,
) -> ExactReport {
    let threads = std::thread::available_parallelism().map_or(1, |n| n.get());
    exact_on(game, policy, threads)
}

/// [`exact`] on `threads` threads.
pub fn exact_on<L: LaterHands, P: MultiPolicy + ?Sized>(
    game: &MultiGame<L>,
    policy: &P,
    threads: usize,
) -> ExactReport {
    let tree = game.tree();
    let board = game.board();
    assert!(
        board.len() == 4 || board.len() == 5,
        "the exact walk starts on the turn or the river"
    );
    assert!(
        (0..tree.len() as u32).all(|id| tree.node(id).kind != Kind::Leaf),
        "no leaf: the hand is played to its end"
    );
    if board.len() == 5 {
        assert!(
            (0..tree.len() as u32).all(|id| tree.node(id).kind != Kind::Chance),
            "no card comes after the river"
        );
    }
    let holders: Vec<usize> = game.ranges().iter().map(|r| r.seat).collect();
    assert!(
        (2..=3).contains(&holders.len()),
        "two or three seats holding hands, not {}",
        holders.len()
    );
    let live: Vec<Vec<bool>> = game
        .ranges()
        .iter()
        .map(|r| {
            let mut v = vec![false; NUM_COMBOS];
            for &c in &r.combos {
                v[c as usize] = true;
            }
            v
        })
        .collect();
    let counted: Vec<bool> = (0..NUM_COMBOS).map(|c| live.iter().any(|v| v[c])).collect();
    let root = Ranks::new(board, &counted);
    let mut rivers = Vec::new();
    if board.len() == 4 {
        let mut five = [0 as Card; 5];
        five[..4].copy_from_slice(board);
        for &card in &root.free {
            five[4] = card;
            let ranks = Ranks::new(&five, &counted);
            let mut hands = vec![0u32; NUM_COMBOS];
            for &c in &ranks.sorted {
                hands[c as usize] = game.hand_number(c as usize, &five);
            }
            rivers.push(River {
                ranks,
                later: card as u16 + 1,
                hands,
            });
        }
    }
    let x = Exact {
        game,
        policy,
        root,
        rivers,
        holders,
        live,
        threads: threads.max(1),
    };
    x.report()
}

impl<L: LaterHands, P: MultiPolicy + ?Sized> Exact<'_, L, P> {
    fn report(&self) -> ExactReport {
        let ranges = self.game.ranges();
        let root_reach: Vec<Vec<f64>> = ranges
            .iter()
            .map(|r| {
                let mut v = vec![0.0; NUM_COMBOS];
                for (&c, &w) in r.combos.iter().zip(&r.weights) {
                    v[c as usize] = w;
                }
                v
            })
            .collect();
        let here = Here {
            ranks: &self.root,
            river: None,
        };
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
                let mass = self.terminal_with(here, k, &root_reach, &ones);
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
            let v = self.walk(here, 0, k, &root_reach);
            for (out, by) in [(&mut values, &v.follow), (&mut best, &v.best)] {
                let sum: f64 = ranges[k]
                    .combos
                    .iter()
                    .map(|&c| w[c as usize] * by[c as usize])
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

    /// `f` of every river, in card order, on the walk's threads.
    fn each_river<T: Send>(&self, f: impl Fn(&River) -> T + Sync) -> Vec<T> {
        let n = self.rivers.len();
        if self.threads == 1 || n < 2 {
            return self.rivers.iter().map(f).collect();
        }
        let next = AtomicUsize::new(0);
        let mut out: Vec<Option<T>> = (0..n).map(|_| None).collect();
        std::thread::scope(|s| {
            let workers: Vec<_> = (0..self.threads.min(n))
                .map(|_| {
                    s.spawn(|| {
                        let mut done = Vec::new();
                        loop {
                            let i = next.fetch_add(1, Relaxed);
                            if i >= n {
                                return done;
                            }
                            done.push((i, f(&self.rivers[i])));
                        }
                    })
                })
                .collect();
            for w in workers {
                for (i, v) in w.join().expect("a river's walk panicked") {
                    out[i] = Some(v);
                }
            }
        });
        out.into_iter()
            .map(|v| v.expect("every river walked"))
            .collect()
    }

    /// The values of holder `k`'s combos at `node`, summed over the others' hands weighted
    /// by their `reach` (holder order).
    fn walk(&self, here: Here, node: u32, k: usize, reach: &[Vec<f64>]) -> Values {
        let tree = self.game.tree();
        let n = tree.node(node);
        match n.kind {
            Kind::Terminal => {
                let v = self.terminal(here, node, k, reach);
                Values {
                    best: v.clone(),
                    follow: v,
                }
            }
            Kind::Leaf => unreachable!("checked: no leaf"),
            Kind::Chance => {
                assert!(here.river.is_none(), "one card to come at most");
                let child = tree.chance_child(node);
                let per = self.each_river(|river| {
                    let below = Here {
                        ranks: &river.ranks,
                        river: Some(river),
                    };
                    self.walk(below, child, k, reach)
                });
                let mut out = Values::zero();
                for v in &per {
                    out.add(v);
                }
                let left = (48 - 2 * self.holders.len()) as f64;
                for o in out.follow.iter_mut().chain(out.best.iter_mut()) {
                    *o /= left;
                }
                out
            }
            Kind::Decision => {
                let seat = n.seat as usize;
                let actor = self.holders.iter().position(|&s| s == seat).unwrap();
                let m = tree.num_actions(node);
                let live = &self.game.ranges()[actor].combos;
                // The actor's probabilities, [combo][action] for its live combos: a frozen
                // decision's own (1.6), else the profile's. On the river a combo holding the
                // river card is on no deal; it plays uniformly, for nothing.
                let frozen = self.game.frozen(node);
                let mut probs = vec![0.0; live.len() * m];
                for (i, &c) in live.iter().enumerate() {
                    let row = &mut probs[i * m..(i + 1) * m];
                    let c = c as usize;
                    match (frozen, here.river) {
                        (Some(f), _) => row.copy_from_slice(&f[c * m..(c + 1) * m]),
                        (None, None) => self.policy.probs(node, c, row),
                        (None, Some(river)) => {
                            let [a, b] = combo_cards(c);
                            if river.ranks.board & ((1 << a) | (1 << b)) != 0 {
                                row.fill(1.0 / m as f64);
                            } else {
                                self.policy
                                    .later_probs(node, river.later, river.hands[c], row);
                            }
                        }
                    }
                }
                if actor == k {
                    let children: Vec<Values> = (0..m)
                        .map(|a| self.walk(here, tree.child(node, a), k, reach))
                        .collect();
                    let mut out = Values::zero();
                    for (i, &c) in live.iter().enumerate() {
                        let c = c as usize;
                        let p = &probs[i * m..(i + 1) * m];
                        out.follow[c] = (0..m).map(|a| p[a] * children[a].follow[c]).sum();
                        // No best response at a frozen decision: the seat played it already.
                        out.best[c] = match frozen {
                            None => children
                                .iter()
                                .map(|v| v.best[c])
                                .fold(f64::NEG_INFINITY, f64::max),
                            Some(_) => (0..m).map(|a| p[a] * children[a].best[c]).sum(),
                        };
                    }
                    out
                } else {
                    let mut out = Values::zero();
                    let mut next = reach.to_vec();
                    for a in 0..m {
                        for (i, &c) in live.iter().enumerate() {
                            next[actor][c as usize] = reach[actor][c as usize] * probs[i * m + a];
                        }
                        out.add(&self.walk(here, tree.child(node, a), k, &next));
                    }
                    out
                }
            }
        }
    }

    /// Holder `k`'s values at terminal `node`.
    fn terminal(&self, here: Here, node: u32, k: usize, reach: &[Vec<f64>]) -> Vec<f64> {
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
        self.terminal_with(here, k, reach, &f)
    }

    /// Holder `k`'s values, by combo, when it wins `f[c1 * 3 + c2]` against the others'
    /// hands of classes `c1` and `c2` on `here`'s board, the others' hands weighted by
    /// `reach`.
    fn terminal_with(
        &self,
        here: Here,
        k: usize,
        reach: &[Vec<f64>],
        f: &[f64; CLASSES * CLASSES],
    ) -> Vec<f64> {
        let Ranks {
            rank,
            sorted,
            groups,
            free,
            ..
        } = here.ranks;
        let others: Vec<usize> = (0..self.holders.len()).filter(|&j| j != k).collect();
        let mut out = vec![0.0; NUM_COMBOS];
        let wanted = &self.live[k];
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
            for &c in sorted {
                let r = vec[c as usize];
                if r != 0.0 {
                    let [a, b] = combo_cards(c as usize);
                    all_tot[t] += r;
                    all_card[t][a as usize] += r;
                    all_card[t][b as usize] += r;
                }
            }
        }
        // A payoff the cards don't change (a fold): the mass of the others' hands met, all
        // classes at once.
        let constant = if others.len() == 1 {
            f[0] == f[EQUAL * CLASSES] && f[0] == f[2 * CLASSES]
        } else {
            f.iter().all(|&x| x == f[0])
        };
        if constant {
            for &h in sorted {
                let h = h as usize;
                if !wanted[h] {
                    continue;
                }
                let [a, b] = combo_cards(h);
                let mass = |t: usize| {
                    all_tot[t] - all_card[t][a as usize] - all_card[t][b as usize] + vectors[t][h]
                };
                let m = if others.len() == 1 {
                    mass(0)
                } else {
                    // The hands of the two others that share a card x, neither sharing mine.
                    let mut shared = 0.0;
                    for &x in free {
                        if x == a || x == b {
                            continue;
                        }
                        let [s0, s1] = [0, 1].map(|t| {
                            all_card[t][x as usize]
                                - vectors[t][combo_index(x, a)]
                                - vectors[t][combo_index(x, b)]
                        });
                        shared += s0 * s1;
                    }
                    mass(0) * mass(1) - shared + mass(2)
                };
                out[h] = f[0] * m;
            }
            return out;
        }
        let mut pre_tot = vec![0.0; v];
        let mut pre_card = vec![[0.0f64; 52]; v];
        let mut grp_tot = vec![0.0; v];
        // Zero between groups: a group's cards are set, then cleared.
        let mut grp_card = vec![[0.0f64; 52]; v];
        // Per class, the total and the per-card sums of a vector.
        let class_tot = |t: usize, c: usize, pre: &[f64], grp: &[f64], all: &[f64]| match c {
            0 => pre[t],
            EQUAL => grp[t],
            _ => all[t] - pre[t] - grp[t],
        };
        for g in 0..groups.len() - 1 {
            let members = &sorted[groups[g]..groups[g + 1]];
            for t in 0..v {
                grp_tot[t] = 0.0;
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
                let my_rank = rank[h];
                let class_of = |c: usize| match rank[c].cmp(&my_rank) {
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
                        for &x in free {
                            if x == a || x == b {
                                continue;
                            }
                            let xi = x as usize;
                            for (c, by_card) in by_class.iter_mut().enumerate() {
                                by_card[xi] = card_sum(t, c, xi);
                            }
                            for y in [a, b] {
                                let o = combo_index(x, y);
                                let r = vectors[t][o];
                                if r != 0.0 {
                                    by_class[class_of(o)][xi] -= r;
                                }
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
                            for &x in free {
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
                for &c in members {
                    let r = vectors[t][c as usize];
                    if r != 0.0 {
                        let [a, b] = combo_cards(c as usize);
                        pre_card[t][a as usize] += r;
                        pre_card[t][b as usize] += r;
                        grp_card[t][a as usize] = 0.0;
                        grp_card[t][b as usize] = 0.0;
                    }
                }
            }
        }
        out
    }
}
