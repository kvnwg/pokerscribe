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
//!
//! A subgame from the turn may also stop at the river's card ([`exact_limited`]: the 10 s
//! limit's lever (2)). At a leaf each seat able to act picks one of the four continuations
//! from its own hand, and the rollouts' strategy plays the river, biased by each seat's
//! continuation ([`LeafRest`], built once from that strategy: every river card, and each
//! holder's probabilities for each of its hands at every decision of the river). The walk
//! then sums the others' picks into their hands' weights (each hand's weight times the
//! probability of each continuation, kept apart down the river since a continuation biases
//! all of its holder's later actions) and values each of its own four, which the best
//! response maximizes. That is NashConv in the depth-limited game, whose leaves are worth
//! what the rollouts are worth on average: the game the solver plays, not the game played
//! to the end of the hand.

use std::sync::atomic::{AtomicUsize, Ordering::Relaxed};

use abstract_game::{winnings, Ending};
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, Deal, State, Street, MAX_PLAYERS};

use crate::cards::{card_mask, combo_cards, combo_index, eval_card, NUM_COMBOS};
use crate::leaf::{kind, BIAS};
use crate::multi::game::{LaterHands, MultiGame};
use crate::multi::rollout::CONTINUATIONS;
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

    /// The probabilities of the [`CONTINUATIONS`] at leaf `leaf` for `seat` holding `combo`:
    /// the information set [`MultiGame::pick_key`] names. A policy of a subgame without
    /// leaves has none (the default panics).
    fn pick_probs(&self, leaf: u32, seat: usize, combo: usize, out: &mut [f64]) {
        let _ = (seat, combo, out);
        panic!("{leaf} is a leaf, and this policy has no continuations")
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

/// The rest of the hand after the leaves of a subgame that starts on the turn and stops at
/// the river's card ([`crate::multi::DepthRule`]'s `next_card`), exactly: for every leaf and
/// every river card, the river's betting as the rollouts' strategy plays it, with each
/// holder's probabilities for each of its hands. Built once for a subgame (the strategy is
/// fixed) and read by every [`exact_limited`] walk of it.
///
/// It must be built from the strategy the game's rollouts play ([`StrategyRollout`]'s):
/// then a leaf's value here is the expectation of its rollouts, each seat playing its
/// continuation (the strategy biased as [`crate::multi::rollout::biased_probs`] biases it).
///
/// [`StrategyRollout`]: crate::multi::StrategyRollout
pub struct LeafRest {
    /// By node: the index in `trees` of the leaf's first river card (`u32::MAX` off leaves).
    first: Vec<u32>,
    /// Leaf by leaf, a tree for each card not on the turn's board, in card order.
    trees: Vec<RestTree>,
    /// River cards a leaf (48).
    cards: usize,
}

/// One river card's betting after a leaf.
#[derive(Default)]
struct RestTree {
    nodes: Vec<RestNode>,
    /// Each decision's children, in its action order.
    children: Vec<u32>,
    /// Each decision's actions' kinds: 0 a fold, 1 a check or call, 2 a bet or raise.
    kinds: Vec<u8>,
    /// Each decision's probabilities, `[i * m + a]` for the actor's `i`-th live combo (in
    /// its range's order) and action `a`: the strategy's, unbiased. A combo holding the river
    /// card has none (all 0).
    probs: Vec<f64>,
}

#[derive(Clone, Copy)]
enum RestNode {
    /// Holder `holder` (in [`MultiGame::ranges`]'s order) acts, with `m` actions: children
    /// and kinds from `first`, probabilities from `at`.
    Decision {
        holder: u8,
        m: u8,
        first: u32,
        at: u32,
    },
    /// The hand is over.
    End(Ending),
}

impl LeafRest {
    /// The rest of the hand after every leaf of `game` (which must start on the turn, its
    /// leaves at the river's card), as `strategy` plays the river, built on `threads`.
    pub fn new<L: LaterHands>(
        game: &MultiGame<L>,
        strategy: &(dyn Strategy + Sync),
        threads: usize,
    ) -> LeafRest {
        let tree = game.tree();
        let board = game.board();
        assert_eq!(
            board.len(),
            4,
            "leaves at the river's card: a subgame from the turn"
        );
        let mask = card_mask(board);
        let rivers: Vec<Card> = (0..52u8).filter(|&c| mask & (1 << c) == 0).collect();
        let mut first = vec![u32::MAX; tree.len()];
        let mut jobs = Vec::new();
        for id in 0..tree.len() as u32 {
            if tree.node(id).kind != Kind::Leaf {
                continue;
            }
            assert_eq!(
                tree.state(id).street(),
                Street::River,
                "a leaf at the river's card (not after a raise on the turn)"
            );
            first[id as usize] = jobs.len() as u32;
            jobs.extend(rivers.iter().map(|&card| (id, card)));
        }
        let trees = on_threads(jobs.len(), threads, |i| {
            let (leaf, card) = jobs[i];
            rest_tree(game, strategy, leaf, card)
        });
        LeafRest {
            first,
            trees,
            cards: rivers.len(),
        }
    }

    /// A leaf's trees, one for each river card in card order.
    fn at(&self, leaf: u32) -> &[RestTree] {
        let i = self.first[leaf as usize];
        assert!(i != u32::MAX, "node {leaf} is not a leaf");
        &self.trees[i as usize..i as usize + self.cards]
    }

    /// The decisions in all the trees, and the probabilities stored: the build's size.
    pub fn size(&self) -> (usize, usize) {
        let decisions = self
            .trees
            .iter()
            .map(|t| {
                t.nodes
                    .iter()
                    .filter(|n| matches!(n, RestNode::Decision { .. }))
                    .count()
            })
            .sum();
        (decisions, self.trees.iter().map(|t| t.probs.len()).sum())
    }
}

/// `f(i)` for `i` in `0..n`, on `threads` threads, in order.
fn on_threads<T: Send>(n: usize, threads: usize, f: impl Fn(usize) -> T + Sync) -> Vec<T> {
    if threads <= 1 || n < 2 {
        return (0..n).map(f).collect();
    }
    let next = AtomicUsize::new(0);
    let mut out: Vec<Option<T>> = (0..n).map(|_| None).collect();
    std::thread::scope(|s| {
        let workers: Vec<_> = (0..threads.min(n))
            .map(|_| {
                s.spawn(|| {
                    let mut done = Vec::new();
                    loop {
                        let i = next.fetch_add(1, Relaxed);
                        if i >= n {
                            return done;
                        }
                        done.push((i, f(i)));
                    }
                })
            })
            .collect();
        for w in workers {
            for (i, v) in w.join().expect("a worker panicked") {
                out[i] = Some(v);
            }
        }
    });
    out.into_iter()
        .map(|v| v.expect("every job done"))
        .collect()
}

/// The river's betting after `leaf` with `river` dealt, as `strategy` plays it.
fn rest_tree<L: LaterHands>(
    game: &MultiGame<L>,
    strategy: &(dyn Strategy + Sync),
    leaf: u32,
    river: Card,
) -> RestTree {
    let start = game.tree().state(leaf);
    let mut five = [0 as Card; 5];
    five[..4].copy_from_slice(game.board());
    five[4] = river;
    let board = card_mask(&five);
    // Made-up hole cards: the strategy reads the public state and the hand it is given.
    let mut free = (0..52u8).filter(|&c| board & (1 << c) == 0);
    let hole: Vec<[Card; 2]> = (0..start.num_players())
        .map(|_| [free.next().unwrap(), free.next().unwrap()])
        .collect();
    let state = start
        .with_deal(Deal::new(&hole, five).expect("distinct cards"))
        .expect("a valid deal");
    let mut t = RestTree::default();
    grow_rest(
        &mut t,
        game,
        strategy,
        &state,
        board,
        &mut ActionProbs::new(),
    );
    t
}

fn grow_rest<L: LaterHands>(
    t: &mut RestTree,
    game: &MultiGame<L>,
    strategy: &(dyn Strategy + Sync),
    state: &State,
    board: u64,
    scratch: &mut ActionProbs,
) -> u32 {
    let id = t.nodes.len() as u32;
    let Some(seat) = state.current_player() else {
        assert!(state.is_terminal(), "nobody to act before the end");
        let mut committed = [0; MAX_PLAYERS];
        committed[..state.num_players()].copy_from_slice(state.committed());
        // No rake: as the subgame's own endings (`MultiTree`).
        t.nodes.push(RestNode::End(Ending {
            committed,
            contenders: state.active_mask(),
            rake: 0,
        }));
        return id;
    };
    let holder = game
        .ranges()
        .iter()
        .position(|r| r.seat == seat)
        .expect("only a seat holding a hand acts after a leaf");
    let combos = &game.ranges()[holder].combos;
    let public = PublicState::new(state);
    // The strategy leaves out the actions a hand never plays, so the actions are those of
    // any hand.
    let mut actions: Vec<Action> = Vec::new();
    let mut rows: Vec<Vec<(Action, f64)>> = Vec::with_capacity(combos.len());
    for &c in combos {
        let hole = combo_cards(c as usize);
        if board & ((1 << hole[0]) | (1 << hole[1])) != 0 {
            rows.push(Vec::new());
            continue;
        }
        scratch.clear();
        strategy.action_probs(&public, hole, scratch);
        for &(a, _) in scratch.as_slice() {
            if !actions.contains(&a) {
                actions.push(a);
            }
        }
        rows.push(scratch.as_slice().to_vec());
    }
    if actions.is_empty() {
        // Every hand of the actor holds the river card: no deal comes here, and any
        // actions do (those of the made-up hand).
        scratch.clear();
        strategy.action_probs(&public, state.hole_cards(seat), scratch);
        actions.extend(scratch.as_slice().iter().map(|&(a, _)| a));
    }
    let m = actions.len();
    assert!(m > 0 && m < 256, "{m} actions");
    let first = t.children.len() as u32;
    let at = t.probs.len() as u32;
    t.nodes.push(RestNode::Decision {
        holder: holder as u8,
        m: m as u8,
        first,
        at,
    });
    t.children.extend(std::iter::repeat_n(0, m));
    t.kinds.extend(actions.iter().map(|&a| kind(a) as u8));
    for row in &rows {
        for &a in &actions {
            t.probs
                .push(row.iter().filter(|&&(b, _)| b == a).map(|&(_, p)| p).sum());
        }
    }
    for (i, &a) in actions.iter().enumerate() {
        let mut next = state.clone();
        next.apply(a).expect("a strategy's actions are legal");
        let child = grow_rest(t, game, strategy, &next, board, scratch);
        t.children[first as usize + i] = child;
    }
    id
}

/// `row` (one hand's probabilities of a decision's actions, of kinds `kinds`) biased by
/// continuation `choice` into `out`, as [`crate::multi::rollout::biased_probs`] biases a
/// rollout's; all 0 for a hand with none.
fn biased(row: &[f64], kinds: &[u8], choice: usize, out: &mut [f64]) {
    let mut total = 0.0;
    for ((o, &p), &k) in out.iter_mut().zip(row).zip(kinds) {
        *o = if choice > 0 && k as usize + 1 == choice {
            p * BIAS
        } else {
            p
        };
        total += *o;
    }
    if total > 0.0 {
        out.iter_mut().for_each(|o| *o /= total);
    }
}

struct Exact<'a, L, P: ?Sized> {
    game: &'a MultiGame<L>,
    policy: &'a P,
    /// The rest of the hand after the leaves, when the subgame has any.
    rest: Option<&'a LeafRest>,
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
    assert!(
        (0..tree.len() as u32).all(|id| tree.node(id).kind != Kind::Leaf),
        "no leaf: the hand is played to its end"
    );
    exact_inner(game, policy, None, threads)
}

/// Each player's exact value and best response in a depth-limited `game` (from the turn,
/// its leaves at the river's card), the hand after each leaf played as `rest` says: each
/// seat able to act there picks a continuation from its own hand alone (the policy's
/// [`MultiPolicy::pick_probs`]; a best response picks the one worth the most to it), then
/// the river comes and the rollouts' strategy plays it, biased by each seat's
/// continuation. These are the numbers of the game the solver plays with its rollouts
/// averaged out: NashConv in the depth-limited game, not in the game played to the end of
/// the hand (where the river's play is the seats' own).
pub fn exact_limited<L: LaterHands, P: MultiPolicy + ?Sized>(
    game: &MultiGame<L>,
    policy: &P,
    rest: &LeafRest,
    threads: usize,
) -> ExactReport {
    assert_eq!(rest.first.len(), game.tree().len(), "another game's rest");
    exact_inner(game, policy, Some(rest), threads)
}

fn exact_inner<L: LaterHands, P: MultiPolicy + ?Sized>(
    game: &MultiGame<L>,
    policy: &P,
    rest: Option<&LeafRest>,
    threads: usize,
) -> ExactReport {
    prepare(game, policy, rest, threads).report()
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
/// every later decision follows `policy` (a frozen one its own) in `game`, which must be
/// one [`exact`] walks (no leaf, from the turn or the river, two or three holders) and start
/// at a decision that is not frozen.
pub fn root_actions<L: LaterHands, P: MultiPolicy + ?Sized>(
    game: &MultiGame<L>,
    policy: &P,
) -> RootActions {
    let tree = game.tree();
    assert!(
        (0..tree.len() as u32).all(|id| tree.node(id).kind != Kind::Leaf),
        "no leaf: the hand is played to its end"
    );
    let threads = std::thread::available_parallelism().map_or(1, |n| n.get());
    let x = prepare(game, policy, None, threads);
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
    let here = Here {
        ranks: &x.root,
        river: None,
    };
    let ones = [1.0; CLASSES * CLASSES];
    let mass = x.terminal_with(here, k, &reach, &ones);
    let values = (0..tree.num_actions(0))
        .map(|a| x.walk(here, tree.child(0, a), k, &reach).follow)
        .collect();
    RootActions {
        seat,
        values,
        mass,
        weights: reach[k].clone(),
    }
}

/// The ranks of `game`'s board (and of every river from the turn), ready to walk.
fn prepare<'a, L: LaterHands, P: MultiPolicy + ?Sized>(
    game: &'a MultiGame<L>,
    policy: &'a P,
    rest: Option<&'a LeafRest>,
    threads: usize,
) -> Exact<'a, L, P> {
    let tree = game.tree();
    let board = game.board();
    assert!(
        board.len() == 4 || board.len() == 5,
        "the exact walk starts on the turn or the river"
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
    Exact {
        game,
        policy,
        rest,
        root,
        rivers,
        holders,
        live,
        threads: threads.max(1),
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

    /// `f` of every river and its place, in card order, on the walk's threads.
    fn each_river<T: Send>(&self, f: impl Fn(usize, &River) -> T + Sync) -> Vec<T> {
        on_threads(self.rivers.len(), self.threads, |i| f(i, &self.rivers[i]))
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
            Kind::Leaf => self.leaf(here, node, k, reach),
            Kind::Chance => {
                assert!(here.river.is_none(), "one card to come at most");
                let child = tree.chance_child(node);
                let per = self.each_river(|_, river| {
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

    /// Holder `k`'s values at `leaf`: each seat able to act there picks a continuation from
    /// its hand alone (so the others' picks are summed into their hands' weights: a hand's
    /// weight times the policy's probability of each continuation), then the river is dealt
    /// and played by the rest's strategy, biased by each seat's continuation. Following the
    /// profile, `k` picks as the policy says; best responding, the continuation worth the
    /// most to it, for each hand.
    fn leaf(&self, here: Here, leaf: u32, k: usize, reach: &[Vec<f64>]) -> Values {
        assert!(here.river.is_none(), "a leaf at the river's card");
        let rest = self
            .rest
            .expect("a subgame with leaves needs the rest of the hand: exact_limited");
        let trees = rest.at(leaf);
        assert_eq!(trees.len(), self.rivers.len());
        let choosers = self.game.tree().choosers(leaf);
        let ranges = self.game.ranges();
        let picks = |j: usize| {
            let seat = self.holders[j];
            choosers & (1 << seat) != 0 && self.game.player_of(seat).is_some()
        };
        let mut row = [0.0; CONTINUATIONS];
        // Each other holder's weights by continuation: one vector, the reach, for a holder
        // that doesn't pick (it never acts again; its continuation is 0).
        let split: Vec<Vec<Vec<f64>>> = (0..self.holders.len())
            .map(|j| {
                if j == k {
                    Vec::new()
                } else if picks(j) {
                    let mut v = vec![vec![0.0; NUM_COMBOS]; CONTINUATIONS];
                    for &c in &ranges[j].combos {
                        let c = c as usize;
                        if reach[j][c] == 0.0 {
                            continue;
                        }
                        self.policy.pick_probs(leaf, self.holders[j], c, &mut row);
                        for (ch, by) in v.iter_mut().enumerate() {
                            by[c] = reach[j][c] * row[ch];
                        }
                    }
                    v
                } else {
                    vec![reach[j].clone()]
                }
            })
            .collect();
        let views: Vec<&[Vec<f64>]> = split.iter().map(|v| &v[..]).collect();
        let mine = if picks(k) { CONTINUATIONS } else { 1 };
        let per = self.each_river(|i, river| {
            let below = Here {
                ranks: &river.ranks,
                river: Some(river),
            };
            self.rest_walk(below, &trees[i], 0, k, mine, &views)
        });
        let left = (48 - 2 * self.holders.len()) as f64;
        let mut by_choice = vec![vec![0.0; NUM_COMBOS]; mine];
        for v in &per {
            for (o, x) in by_choice.iter_mut().zip(v) {
                for (a, b) in o.iter_mut().zip(x) {
                    *a += b;
                }
            }
        }
        let mut out = Values::zero();
        for &c in &ranges[k].combos {
            let c = c as usize;
            if mine == 1 {
                out.follow[c] = by_choice[0][c] / left;
                out.best[c] = out.follow[c];
                continue;
            }
            self.policy.pick_probs(leaf, self.holders[k], c, &mut row);
            out.follow[c] = (0..mine).map(|ch| row[ch] * by_choice[ch][c]).sum::<f64>() / left;
            out.best[c] = (0..mine)
                .map(|ch| by_choice[ch][c])
                .fold(f64::NEG_INFINITY, f64::max)
                / left;
        }
        out
    }

    /// Holder `k`'s values below node `id` of a river's rest, for each of its `mine`
    /// continuations, the others' hands weighted by `split[j][choice]`.
    fn rest_walk(
        &self,
        here: Here,
        t: &RestTree,
        id: u32,
        k: usize,
        mine: usize,
        split: &[&[Vec<f64>]],
    ) -> Vec<Vec<f64>> {
        match t.nodes[id as usize] {
            RestNode::End(ending) => {
                let reach: Vec<Vec<f64>> = split
                    .iter()
                    .map(|by| {
                        let mut v = vec![0.0; if by.is_empty() { 0 } else { NUM_COMBOS }];
                        for x in by.iter() {
                            for (a, b) in v.iter_mut().zip(x) {
                                *a += b;
                            }
                        }
                        v
                    })
                    .collect();
                let n = self.game.tree().num_seats();
                let root = self.game.tree().root_committed();
                let v = self.ending(here, k, &reach, |ranks, seat| {
                    let won = winnings(&ending, n, ranks);
                    won[seat] as f64 - (ending.committed[seat] - root[seat]) as f64
                });
                vec![v; mine]
            }
            RestNode::Decision {
                holder,
                m,
                first,
                at,
            } => {
                let (a, m, first, at) = (holder as usize, m as usize, first as usize, at as usize);
                let kinds = &t.kinds[first..first + m];
                let children = &t.children[first..first + m];
                let combos = &self.game.ranges()[a].combos;
                let mut w = vec![0.0; m];
                if a == k {
                    let below: Vec<Vec<Vec<f64>>> = children
                        .iter()
                        .map(|&c| self.rest_walk(here, t, c, k, mine, split))
                        .collect();
                    let mut out = vec![vec![0.0; NUM_COMBOS]; mine];
                    for (i, &c) in combos.iter().enumerate() {
                        let c = c as usize;
                        let row = &t.probs[at + i * m..at + (i + 1) * m];
                        for (ch, o) in out.iter_mut().enumerate() {
                            biased(row, kinds, ch, &mut w);
                            o[c] = (0..m).map(|x| w[x] * below[x][ch][c]).sum();
                        }
                    }
                    out
                } else {
                    let mut out = vec![vec![0.0; NUM_COMBOS]; mine];
                    for x in 0..m {
                        let mut mine_a: Vec<Vec<f64>> = vec![vec![0.0; NUM_COMBOS]; split[a].len()];
                        for (i, &c) in combos.iter().enumerate() {
                            let c = c as usize;
                            let row = &t.probs[at + i * m..at + (i + 1) * m];
                            for (ch, by) in mine_a.iter_mut().enumerate() {
                                let r = split[a][ch][c];
                                if r == 0.0 {
                                    continue;
                                }
                                biased(row, kinds, ch, &mut w);
                                by[c] = r * w[x];
                            }
                        }
                        let mut next: Vec<&[Vec<f64>]> = split.to_vec();
                        next[a] = &mine_a;
                        let v = self.rest_walk(here, t, children[x], k, mine, &next);
                        for (o, y) in out.iter_mut().zip(&v) {
                            for (p, q) in o.iter_mut().zip(y) {
                                *p += q;
                            }
                        }
                    }
                    out
                }
            }
        }
    }

    /// Holder `k`'s values at terminal `node`.
    fn terminal(&self, here: Here, node: u32, k: usize, reach: &[Vec<f64>]) -> Vec<f64> {
        let tree = self.game.tree();
        self.ending(here, k, reach, |ranks, seat| tree.payoff(node, ranks, seat))
    }

    /// Holder `k`'s values at an end of the hand that pays a seat `payoff(ranks, seat)`.
    fn ending(
        &self,
        here: Here,
        k: usize,
        reach: &[Vec<f64>],
        payoff: impl Fn(&[u32; MAX_PLAYERS], usize) -> f64,
    ) -> Vec<f64> {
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
                f[c1 * CLASSES + c2] = payoff(&ranks, seat);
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
