//! A multiway subgame as a `cfr::Game` (Phase 8b, 1.4), for the batched MCCFR.
//!
//! - **The deal.** The root is a chance node that draws every holder's hand at once from
//!   their ranges: one after another, and again from the start whenever a hand shares a
//!   card with one drawn before it. That is the exact joint distribution, each holder's
//!   weight times the others' for every deal without a shared card. The outcome is a 32-bit
//!   seed for the draw, so the deal is one chance action; `chance_outcomes` can't list it.
//! - **Later cards.** A chance node deals one card, uniform over the cards not on the board
//!   and in no holder's hand.
//! - **Information sets.** In the round the subgame starts in, the node and the exact hand
//!   (one of 1,326); in later rounds, the node, the cards dealt since the root and the
//!   hand's number there ([`LaterHands`]: the exact hand, or a bucket).
//! - **Players.** The seats that decide somewhere in the tree, in seat order. A seat all in
//!   at the root holds a hand and takes its share of the pots, but is no player.
//! - **Payoffs.** What a seat takes from the pots less what it put in since the root, as
//!   `nlhe` pays (side pots, odd chips), so the players' payoffs add up to the pot at the
//!   root less what the seats all in at the root take. General-sum in general.
//! - **Leaves.** At a leaf each player still able to act picks one of four continuations
//!   ([`crate::multi::rollout`]), one after another in seat order but each from an
//!   information set of the leaf and its own hand only (so the picks are simultaneous): the
//!   traverser tries all four, the others' are drawn. A chance action then seeds a rollout of
//!   the rest of the hand (the remaining board, made-up cards for the seats folded before,
//!   the leaf's real line dealt with them), which gives every seat's payoff.
//! - **The multiway fix** (`docs/research/runs/s1b/multiway_fix/DESIGN.md`), both off by
//!   default. *The focus* ([`MultiGame::with_focus`]): the searcher's seat and real hand; each
//!   iteration gets one more traversal, the searcher's, from a root that deals it that hand
//!   and the others from their ranges given its cards, in which only that hand's rows of the
//!   root's round learn ([`cfr::Game::focus`]). *Bucket keys* ([`RootKeys::Bucket`],
//!   [`MultiGame::with_bucket_keys`]): in the root's round every hand but the focused one is
//!   known by its [`LaterHands`] number on the root's board (Mark 3's bucket), decisions and
//!   continuation picks alike.
//! - **Frozen decisions** (1.6). The searcher's decisions earlier in the round, when the
//!   round is solved again, keep the strategy it played them with ([`Frozen`]): such a
//!   decision is a chance node of the game, its action drawn from that strategy for the
//!   actor's hand. Nobody learns there. Drawing the searcher's own action (rather than
//!   weighing every action) only scales its later regrets in an information set by a
//!   constant, the frozen probability of its own line, which regret matching ignores.

use std::sync::atomic::{AtomicU64, Ordering::Relaxed};
use std::sync::Arc;

use abstract_game::Bucketer;
use cfr::{Action as CfrAction, Game, InfoKey, Node, Rng};
use nlhe::{Action, Card, Deal, State, Street, MAX_PLAYERS};

use crate::cards::{card_mask, combo_cards, mix, NUM_COMBOS};
use crate::multi::rollout::{Rollout, CONTINUATIONS};
use crate::multi::tree::{Kind, MultiTree};

/// The [`MultiState::later`] field of a leaf's picks: this bit and the seat.
const LEAF_PICK: u16 = 0x800;

/// The draws a deal may take before the ranges are judged impossible to deal together.
const MAX_ATTEMPTS: u32 = 100_000;

/// What a hand is known by in a round after the subgame's first (and in the first, with
/// [`RootKeys::Bucket`]).
pub trait LaterHands: Sync {
    /// The number of `hole` on `board` (3 to 5 cards): below 2^20 (below 2^19 on the root's
    /// board with [`RootKeys::Bucket`]).
    fn hand_id(&self, hole: [Card; 2], board: &[Card]) -> u32;
}

/// How the hands of the root's round are known (the multiway fix's `mkeys`).
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq)]
pub enum RootKeys {
    /// By the exact hand (the default; as before the fix).
    #[default]
    Exact,
    /// By their [`LaterHands`] number on the root's board, except the focused hand
    /// ([`MultiGame::with_focus`]), which keeps its exact rows.
    Bucket,
}

/// The hand field of a root-round key known by its bucket ([`RootKeys::Bucket`]): this bit
/// and the bucket (exact hands are below 1,326).
const ROOT_BUCKET: u32 = 1 << 19;

/// The exact hand in every round (lossless; for small subgames and checks).
#[derive(Clone, Copy, Debug, Default)]
pub struct ExactHands;

impl LaterHands for ExactHands {
    fn hand_id(&self, hole: [Card; 2], _board: &[Card]) -> u32 {
        lbr::combo_index(hole[0], hole[1]) as u32
    }
}

/// The hand's bucket in later rounds (the blueprint's abstraction, 1.4).
#[derive(Clone, Copy, Debug)]
pub struct BucketHands<B>(pub B);

impl<B: Bucketer + Sync> LaterHands for BucketHands<B> {
    fn hand_id(&self, hole: [Card; 2], board: &[Card]) -> u32 {
        let b = self.0.bucket(hole, board);
        assert!(b < 1 << 20, "a bucket id past 2^20");
        b as u32
    }
}

/// A holder's range as the deal draws it: the live combos and their running weights.
#[derive(Clone, Debug)]
pub struct DealRange {
    pub seat: usize,
    /// Combos with weight, ascending.
    pub combos: Vec<u16>,
    /// Their weights, the largest 1.
    pub weights: Vec<f64>,
    cumulative: Vec<f64>,
}

impl DealRange {
    /// The combos of `weights` (1,326) not blocked by `board` and at least `prune` of the
    /// largest weight (Phase 7's prune), scaled to a largest of 1.
    pub fn new(seat: usize, weights: &[f64], board: u64, prune: f64) -> DealRange {
        let (combos, weights) = crate::solve::live_combos(weights, board, prune);
        let mut total = 0.0;
        let cumulative = weights
            .iter()
            .map(|w| {
                total += w;
                total
            })
            .collect();
        DealRange {
            seat,
            combos: combos.into_iter().map(|c| c as u16).collect(),
            weights,
            cumulative,
        }
    }

    fn draw(&self, rng: &mut Rng) -> u16 {
        let total = *self.cumulative.last().expect("a range with weight");
        let x = rng.next_f64() * total;
        let i = self.cumulative.partition_point(|&c| c <= x);
        self.combos[i.min(self.combos.len() - 1)]
    }

    /// The weight of combo `c` (0 when it isn't live).
    pub fn weight(&self, c: usize) -> f64 {
        match self.combos.binary_search(&(c as u16)) {
            Ok(i) => self.weights[i],
            Err(_) => 0.0,
        }
    }
}

/// One of the searcher's decisions earlier in the round, frozen to the strategy it played
/// it with (1.6): when the round is solved again, the seat plays this strategy there for
/// every hand, and nobody learns there.
#[derive(Clone, Debug, PartialEq)]
pub struct Frozen {
    /// The tree's actions from the root to the decision ([`MultiTree::path`]).
    pub path: Vec<Action>,
    /// The decision's actions.
    pub actions: Vec<Action>,
    /// `probs[combo * actions.len() + i]`: the probability of `actions[i]` with `combo`, for
    /// every one of the 1,326 combos.
    pub probs: Vec<f64>,
}

/// Why a subgame can't be set up.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct MultiError(pub String);

impl std::fmt::Display for MultiError {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        f.write_str(&self.0)
    }
}

impl std::error::Error for MultiError {}

/// A position: the node, and once dealt, the hands and the cards.
#[derive(Clone, Copy, Debug)]
pub struct MultiState {
    pub node: u32,
    pub dealt: bool,
    pub board_len: u8,
    pub board: [Card; 5],
    /// Each holder's combo, by seat.
    pub hands: [u16; MAX_PLAYERS],
    /// Each holder's [`LaterHands`] number on the current street, by seat (later rounds).
    pub ids: [u32; MAX_PLAYERS],
    /// Each holder's hand rank once the board is complete, by seat (higher is better).
    pub ranks: [u32; MAX_PLAYERS],
    /// The cards dealt since the root, each plus one, six bits apiece.
    pub later: u16,
    /// At a leaf: the picks made so far.
    pub picked: u8,
    /// At a leaf: each seat's continuation (0 for a seat that doesn't pick).
    pub choices: [u8; MAX_PLAYERS],
    /// At a leaf: the rollout is over and `payoffs` hold its result.
    pub ended: bool,
    /// A focused traversal's state ([`MultiGame::with_focus`]): its deal gives the focused
    /// seat its hand.
    pub focus: bool,
    /// A rollout's payoff to each seat (as a terminal's, from the root).
    pub payoffs: [f64; MAX_PLAYERS],
}

/// A count every thread adds to, on a cache line of its own so the adds don't slow the reads
/// of the data beside it.
#[derive(Debug, Default)]
#[repr(align(128))]
struct Counter(AtomicU64);

/// A multiway subgame ([`crate::multi::game`]).
pub struct MultiGame<L> {
    tree: MultiTree,
    board: [Card; 5],
    board_len: usize,
    board_mask: u64,
    root_street: Street,
    /// The holders' ranges, in seat order.
    ranges: Vec<DealRange>,
    /// The players' seats, in seat order.
    players: Vec<usize>,
    /// Each seat's player, or `usize::MAX`.
    player_of: [usize; MAX_PLAYERS],
    later: L,
    rollout: Option<Arc<dyn Rollout>>,
    /// The states the rollouts walked ([`MultiGame::rollout_states`]).
    rolled: Counter,
    /// Each node's frozen strategy (an index into `frozen_probs`), or `u32::MAX`.
    frozen_at: Vec<u32>,
    /// Each frozen decision's `[combo * actions + i]`, in the node's action order.
    frozen_probs: Vec<Vec<f64>>,
    /// The focus: the searcher's seat and real hand ([`MultiGame::with_focus`]).
    focus: Option<(usize, u16)>,
    /// With [`RootKeys::Bucket`]: each combo's number on the root's board (`u32::MAX` for a
    /// combo the board blocks).
    root_ids: Option<Vec<u32>>,
}

impl<L: LaterHands> MultiGame<L> {
    /// The subgame of `tree` with `board` face up (the cards of the root's street) and each
    /// holder's weights over the 1,326 combos (`weights[seat]`, `Some` for every seat in the
    /// hand at the root), hands under `prune` of a range's largest weight left out.
    pub fn new(
        tree: MultiTree,
        board: &[Card],
        weights: &[Option<&[f64]>],
        prune: f64,
        later: L,
    ) -> Result<MultiGame<L>, MultiError> {
        let root_street = tree.state(0).street();
        if board.len() != root_street.board_len() {
            return Err(MultiError(format!(
                "{} board cards on the {root_street:?}",
                board.len()
            )));
        }
        let board_mask = card_mask(board);
        if board_mask.count_ones() as usize != board.len() {
            return Err(MultiError("a card twice on the board".into()));
        }
        let mut ranges = Vec::new();
        for seat in 0..tree.num_seats() {
            if tree.holders() & (1 << seat) == 0 {
                continue;
            }
            let w = weights
                .get(seat)
                .copied()
                .flatten()
                .ok_or_else(|| MultiError(format!("no range for seat {seat}, in the hand")))?;
            if w.len() != NUM_COMBOS {
                return Err(MultiError(format!(
                    "seat {seat}: a range of {} combos",
                    w.len()
                )));
            }
            let r = DealRange::new(seat, w, board_mask, prune);
            if r.combos.is_empty() {
                return Err(MultiError(format!(
                    "seat {seat}: no hand left in the range"
                )));
            }
            ranges.push(r);
        }
        let players: Vec<usize> = (0..tree.num_seats())
            .filter(|&s| tree.deciders() & (1 << s) != 0)
            .collect();
        let mut player_of = [usize::MAX; MAX_PLAYERS];
        for (p, &s) in players.iter().enumerate() {
            player_of[s] = p;
        }
        let mut b = [0; 5];
        b[..board.len()].copy_from_slice(board);
        let nodes = tree.len();
        let game = MultiGame {
            tree,
            board: b,
            board_len: board.len(),
            board_mask,
            root_street,
            ranges,
            players,
            player_of,
            later,
            rollout: None,
            rolled: Counter::default(),
            frozen_at: vec![u32::MAX; nodes],
            frozen_probs: Vec::new(),
            focus: None,
            root_ids: None,
        };
        let mut hands = [0; MAX_PLAYERS];
        if !game.try_deal(0, &mut hands) {
            return Err(MultiError(
                "the ranges can't be dealt together: a shared card in nearly every deal".into(),
            ));
        }
        Ok(game)
    }

    /// The rollouts that play the hand out from the leaves (a tree with leaves needs them).
    pub fn with_rollout(mut self, rollout: Arc<dyn Rollout>) -> MultiGame<L> {
        self.rollout = Some(rollout);
        self
    }

    pub fn has_rollout(&self) -> bool {
        self.rollout.is_some()
    }

    /// The focus (the multiway fix, `mfocus=on`): `seat`'s real hand is `combo`, and each
    /// iteration gets one more traversal, `seat`'s, dealt that hand (the others dealt from
    /// their ranges given its cards), in which only its rows of the root's round learn
    /// ([`cfr::Game::focus`]). Set only when `seat` decides somewhere and `combo` is live in its
    /// range as dealt (not blocked, not under the prune) and can be dealt beside the others;
    /// otherwise the game is returned unfocused ([`MultiGame::focus`] says which).
    pub fn with_focus(mut self, seat: usize, combo: usize) -> MultiGame<L> {
        let live = self
            .ranges
            .iter()
            .any(|r| r.seat == seat && r.weight(combo) > 0.0);
        if seat < MAX_PLAYERS && self.player_of[seat] != usize::MAX && live {
            self.focus = Some((seat, combo as u16));
            let mut hands = [0; MAX_PLAYERS];
            if !self.try_deal_focused(0, &mut hands) {
                self.focus = None;
            }
        }
        self
    }

    /// The focused seat and hand, if any ([`MultiGame::with_focus`]).
    pub fn focus(&self) -> Option<(usize, usize)> {
        self.focus.map(|(s, c)| (s, c as usize))
    }

    /// Bucket keys in the root's round ([`RootKeys::Bucket`], `mkeys=bucket`): every hand but
    /// the focused one known there by its [`LaterHands`] number on the root's board.
    pub fn with_bucket_keys(mut self) -> MultiGame<L> {
        let board = self.board();
        let ids = (0..NUM_COMBOS)
            .map(|c| {
                let hole = combo_cards(c);
                if self.board_mask & ((1u64 << hole[0]) | (1u64 << hole[1])) != 0 {
                    return u32::MAX;
                }
                let id = self.later.hand_id(hole, board);
                assert!(id < ROOT_BUCKET, "a root-round number past 2^19");
                id
            })
            .collect();
        self.root_ids = Some(ids);
        self
    }

    /// How the root's round knows its hands.
    pub fn root_keys(&self) -> RootKeys {
        match self.root_ids {
            Some(_) => RootKeys::Bucket,
            None => RootKeys::Exact,
        }
    }

    /// The hand field of `seat`'s root-round keys with `combo`: the combo, or with bucket keys
    /// its bucket (the focused hand keeps its combo).
    fn root_hand(&self, seat: usize, combo: usize) -> u32 {
        match (&self.root_ids, self.focus) {
            (_, Some((s, c))) if s == seat && c as usize == combo => combo as u32,
            (Some(ids), _) => ROOT_BUCKET | ids[combo],
            (None, _) => combo as u32,
        }
    }

    /// The information key at decision `node` of the root's round of the hand `combo` (the
    /// actor's): [`MultiGame::key`] of the combo, or of its bucket with bucket keys.
    pub fn decision_key(&self, node: u32, combo: usize) -> InfoKey {
        let seat = self.tree.node(node).seat as usize;
        Self::key(node, 0, self.root_hand(seat, combo))
    }

    /// The information key of `seat`'s continuation at leaf `node` with `combo`
    /// ([`MultiGame::pick_key`] of the combo, or of its bucket with bucket keys).
    pub fn leaf_key(&self, node: u32, seat: usize, combo: usize) -> InfoKey {
        Self::key(node, LEAF_PICK | seat as u16, self.root_hand(seat, combo))
    }

    /// The states the rollouts from this game's leaves have walked so far
    /// ([`Rollout::play_counted`]), whoever ran them: part of a solve's work (plan 2.3).
    pub fn rollout_states(&self) -> u64 {
        self.rolled.0.load(Relaxed)
    }

    /// The searcher's earlier decisions in the round frozen to `frozen`'s strategies (1.6).
    /// Each must be a decision of this tree (its path matched exactly), every action it
    /// plays with any hand one of the decision's; a decision's other actions (none, when the
    /// round keeps its menus) get probability 0.
    pub fn with_frozen(mut self, frozen: &[Frozen]) -> Result<MultiGame<L>, MultiError> {
        for f in frozen {
            let node = self
                .tree
                .node_at(&f.path)
                .filter(|&n| self.tree.node(n).kind == Kind::Decision)
                .ok_or_else(|| {
                    MultiError(format!("a frozen decision not in the tree: {:?}", f.path))
                })?;
            let m = f.actions.len();
            if m == 0 || f.probs.len() != NUM_COMBOS * m {
                return Err(MultiError(format!(
                    "a frozen decision with {} actions and {} probabilities",
                    m,
                    f.probs.len()
                )));
            }
            if self.frozen_at[node as usize] != u32::MAX {
                return Err(MultiError(format!("{:?} frozen twice", f.path)));
            }
            let here: Vec<Action> = self.tree.actions(node).collect();
            let k = here.len();
            let mut probs = vec![0.0; NUM_COMBOS * k];
            for (i, a) in f.actions.iter().enumerate() {
                match here.iter().position(|b| b == a) {
                    Some(j) => {
                        for c in 0..NUM_COMBOS {
                            probs[c * k + j] = f.probs[c * m + i];
                        }
                    }
                    None if (0..NUM_COMBOS).all(|c| f.probs[c * m + i] == 0.0) => {}
                    None => {
                        return Err(MultiError(format!(
                            "the frozen action {a} is not at {:?}",
                            f.path
                        )))
                    }
                }
            }
            self.frozen_at[node as usize] = self.frozen_probs.len() as u32;
            self.frozen_probs.push(probs);
        }
        Ok(self)
    }

    /// A frozen decision's strategy, `[combo * actions + i]` in the node's action order;
    /// `None` when `node` is not frozen.
    pub fn frozen(&self, node: u32) -> Option<&[f64]> {
        match self.frozen_at.get(node as usize) {
            Some(&i) if i != u32::MAX => Some(&self.frozen_probs[i as usize]),
            _ => None,
        }
    }

    /// The frozen strategy of the hand acting at `s`, if `s` is at a frozen decision.
    fn frozen_row(&self, s: &MultiState) -> Option<&[f64]> {
        if !s.dealt {
            return None;
        }
        let probs = self.frozen(s.node)?;
        let n = self.tree.node(s.node);
        let k = self.tree.num_actions(s.node);
        let c = s.hands[n.seat as usize] as usize;
        Some(&probs[c * k..(c + 1) * k])
    }

    pub fn tree(&self) -> &MultiTree {
        &self.tree
    }

    /// The information key of `seat`'s continuation at leaf `node` with `combo`.
    pub fn pick_key(node: u32, seat: usize, combo: usize) -> InfoKey {
        Self::key(node, LEAF_PICK | seat as u16, combo as u32)
    }

    /// The seat to pick next at the leaf `s` is at, or `None` once every pick is made. The
    /// seats that pick are the leaf's choosers that are players, in seat order.
    pub fn picker(&self, s: &MultiState) -> Option<usize> {
        let mut mask = self.tree.choosers(s.node);
        let mut k = 0;
        while mask != 0 {
            let seat = mask.trailing_zeros() as usize;
            mask &= mask - 1;
            if self.player_of[seat] == usize::MAX {
                continue;
            }
            if k == s.picked {
                return Some(seat);
            }
            k += 1;
        }
        None
    }

    /// The rollout of seed `seed` from the leaf `s` is at: each seat's payoff from the root.
    fn roll(&self, s: &MultiState, seed: u32) -> [f64; MAX_PLAYERS] {
        let rollout = self
            .rollout
            .as_ref()
            .expect("a tree with leaves needs a rollout");
        let mut rng = Rng::new(mix(0x726f_6c6c_6f75_7473 ^ seed as u64));
        let leaf = self.tree.state(s.node);
        let n = leaf.num_players();
        let mut used = self.used_mask(s);
        let mut draw = |used: &mut u64| loop {
            let c = rng.below(52) as Card;
            if *used & (1 << c) == 0 {
                *used |= 1 << c;
                return c;
            }
        };
        let mut board = s.board;
        for card in board.iter_mut().skip(s.board_len as usize) {
            *card = draw(&mut used);
        }
        let mut hole = [[0 as Card; 2]; MAX_PLAYERS];
        for (seat, h) in hole.iter_mut().enumerate().take(n) {
            *h = if self.tree.holders() & (1 << seat) != 0 {
                combo_cards(s.hands[seat] as usize)
            } else {
                [draw(&mut used), draw(&mut used)]
            };
        }
        let deal = Deal::new(&hole[..n], board).expect("the rollout's cards are all different");
        let state = leaf.with_deal(deal).expect("a valid deal");
        let (paid, states) = rollout.play_counted(state, &s.choices, &mut rng);
        self.rolled.0.fetch_add(states, Relaxed);
        let root = self.tree.root_committed();
        std::array::from_fn(|seat| {
            if seat < n {
                paid[seat] as f64 + root[seat] as f64
            } else {
                0.0
            }
        })
    }

    /// The board at the root.
    pub fn board(&self) -> &[Card] {
        &self.board[..self.board_len]
    }

    /// The holders' ranges as drawn (pruned and scaled), in seat order.
    pub fn ranges(&self) -> &[DealRange] {
        &self.ranges
    }

    /// The players' seats, in player order.
    pub fn players(&self) -> &[usize] {
        &self.players
    }

    /// The player of `seat`, if it decides somewhere.
    pub fn player_of(&self, seat: usize) -> Option<usize> {
        (self.player_of[seat] != usize::MAX).then_some(self.player_of[seat])
    }

    /// The [`LaterHands`] number of `combo` on `board` (four or five cards, none of them in
    /// the combo): how the information sets after the root's round know the hand.
    pub fn hand_number(&self, combo: usize, board: &[Card]) -> u32 {
        self.later.hand_id(combo_cards(combo), board)
    }

    pub fn root_street(&self) -> Street {
        self.root_street
    }

    /// The information key at decision `node` of a hand known by `hand` (the combo in the
    /// root's round, the [`LaterHands`] number after it), with `later` the cards dealt
    /// since the root as [`MultiState::later`] holds them.
    pub fn key(node: u32, later: u16, hand: u32) -> InfoKey {
        ((node as u64) << 32) | ((later as u64) << 20) | hand as u64
    }

    /// The focused deal of seed `seed` into `hands` (by seat): the focused seat its hand, the
    /// others from their ranges given its cards and each other's (the solve's deal with that
    /// hand fixed); false when every attempt clashed.
    fn try_deal_focused(&self, seed: u32, hands: &mut [u16; MAX_PLAYERS]) -> bool {
        let (seat, combo) = self.focus.expect("a focus");
        let [a, b] = combo_cards(combo as usize);
        let mine = (1u64 << a) | (1u64 << b);
        let mut rng = Rng::new(mix(0x666f_6375_7365_6420 ^ seed as u64));
        'attempt: for _ in 0..MAX_ATTEMPTS {
            let mut used = self.board_mask | mine;
            for r in &self.ranges {
                if r.seat == seat {
                    hands[seat] = combo;
                    continue;
                }
                let c = r.draw(&mut rng);
                let [a, b] = combo_cards(c as usize);
                let m = (1u64 << a) | (1u64 << b);
                if used & m != 0 {
                    continue 'attempt;
                }
                used |= m;
                hands[r.seat] = c;
            }
            return true;
        }
        false
    }

    /// The deal of seed `seed` into `hands` (by seat); false when every attempt clashed.
    fn try_deal(&self, seed: u32, hands: &mut [u16; MAX_PLAYERS]) -> bool {
        let mut rng = Rng::new(mix(0x6d75_6c74_6964_6561 ^ seed as u64));
        'attempt: for _ in 0..MAX_ATTEMPTS {
            let mut used = self.board_mask;
            for r in &self.ranges {
                let c = r.draw(&mut rng);
                let [a, b] = combo_cards(c as usize);
                let m = (1u64 << a) | (1u64 << b);
                if used & m != 0 {
                    continue 'attempt;
                }
                used |= m;
                hands[r.seat] = c;
            }
            return true;
        }
        false
    }

    /// The hand ranks of every holder on the complete board.
    fn rank_all(&self, s: &mut MultiState) {
        let board = s
            .board
            .iter()
            .fold(eval::Hand::new(), |h, &c| h.add(crate::cards::eval_card(c)));
        for r in &self.ranges {
            let [a, b] = combo_cards(s.hands[r.seat] as usize);
            let h = board
                .add(crate::cards::eval_card(a))
                .add(crate::cards::eval_card(b));
            s.ranks[r.seat] = h.eval7().value() as u32;
        }
    }

    /// Every holder's [`LaterHands`] number on the current board.
    fn number_all(&self, s: &mut MultiState) {
        let board = &s.board[..s.board_len as usize];
        for r in &self.ranges {
            let hole = combo_cards(s.hands[r.seat] as usize);
            s.ids[r.seat] = self.later.hand_id(hole, board);
        }
    }

    fn used_mask(&self, s: &MultiState) -> u64 {
        let mut used = card_mask(&s.board[..s.board_len as usize]);
        for r in &self.ranges {
            let [a, b] = combo_cards(s.hands[r.seat] as usize);
            used |= (1u64 << a) | (1u64 << b);
        }
        used
    }

    /// Whether `s` is a decision of the focused seat in the root's round or its continuation
    /// pick at a leaf: where a focused traversal learns.
    fn focus_learns(&self, s: &MultiState) -> bool {
        let Some((seat, _)) = self.focus else {
            return false;
        };
        let n = self.tree.node(s.node);
        match n.kind {
            Kind::Decision => n.seat as usize == seat && n.street == self.root_street,
            Kind::Leaf => !s.ended && self.picker(s) == Some(seat),
            _ => false,
        }
    }

    /// The payoff to `seat` at terminal state `s` (or at the end of a leaf's rollout).
    pub fn seat_utility(&self, s: &MultiState, seat: usize) -> f64 {
        if s.ended {
            s.payoffs[seat]
        } else {
            self.tree.payoff(s.node, &s.ranks, seat)
        }
    }
}

impl<L: LaterHands> Game for MultiGame<L> {
    type State = MultiState;

    fn num_players(&self) -> usize {
        self.players.len()
    }

    fn root(&self) -> MultiState {
        MultiState {
            node: 0,
            dealt: false,
            board_len: self.board_len as u8,
            board: self.board,
            hands: [0; MAX_PLAYERS],
            ids: [0; MAX_PLAYERS],
            ranks: [0; MAX_PLAYERS],
            later: 0,
            picked: 0,
            choices: [0; MAX_PLAYERS],
            ended: false,
            payoffs: [0.0; MAX_PLAYERS],
            focus: false,
        }
    }

    fn node(&self, s: &MultiState) -> Node {
        if !s.dealt {
            return Node::Chance;
        }
        let n = self.tree.node(s.node);
        match n.kind {
            Kind::Decision if self.frozen_at[s.node as usize] != u32::MAX => Node::Chance,
            Kind::Decision => Node::Player(self.player_of[n.seat as usize]),
            Kind::Chance => Node::Chance,
            Kind::Terminal => Node::Terminal,
            Kind::Leaf if s.ended => Node::Terminal,
            Kind::Leaf => match self.picker(s) {
                Some(seat) => Node::Player(self.player_of[seat]),
                None => Node::Chance,
            },
        }
    }

    fn chance_outcomes(&self, s: &MultiState, out: &mut Vec<(CfrAction, f64)>) {
        assert!(s.dealt, "the deal is drawn, not listed");
        if let Some(row) = self.frozen_row(s) {
            let total: f64 = row.iter().sum();
            for (i, &p) in row.iter().enumerate() {
                if p > 0.0 {
                    out.push((i as CfrAction, p / total));
                }
            }
            return;
        }
        assert!(
            self.tree.node(s.node).kind != Kind::Leaf,
            "a rollout is drawn, not listed"
        );
        let used = self.used_mask(s);
        let left = 52 - used.count_ones();
        for c in 0..52u32 {
            if used & (1 << c) == 0 {
                out.push((c, 1.0 / left as f64));
            }
        }
    }

    fn sample_chance(
        &self,
        s: &MultiState,
        rng: &mut Rng,
        _scratch: &mut Vec<(CfrAction, f64)>,
    ) -> CfrAction {
        if !s.dealt || self.tree.node(s.node).kind == Kind::Leaf {
            return (rng.next_u64() >> 32) as u32;
        }
        if let Some(row) = self.frozen_row(s) {
            let total: f64 = row.iter().sum();
            if total > 0.0 && (total - 1.0).abs() > 1e-9 {
                let scaled: Vec<f64> = row.iter().map(|p| p / total).collect();
                return rng.sample(&scaled) as CfrAction;
            }
            if total > 0.0 {
                return rng.sample(row) as CfrAction;
            }
            // A hand the frozen strategy never played: any action, uniformly.
            return rng.below(row.len()) as CfrAction;
        }
        let used = self.used_mask(s);
        loop {
            let c = rng.below(52) as u32;
            if used & (1 << c) == 0 {
                return c;
            }
        }
    }

    fn legal_actions(&self, s: &MultiState, out: &mut Vec<CfrAction>) {
        if self.tree.node(s.node).kind == Kind::Leaf {
            out.extend(0..CONTINUATIONS as u32);
        } else {
            out.extend(0..self.tree.num_actions(s.node) as u32);
        }
    }

    fn apply(&self, s: &mut MultiState, action: CfrAction) {
        if !s.dealt {
            let dealt = if s.focus {
                self.try_deal_focused(action, &mut s.hands)
            } else {
                self.try_deal(action, &mut s.hands)
            };
            assert!(dealt, "the ranges can't be dealt together");
            s.dealt = true;
            if s.board_len == 5 {
                self.rank_all(s);
            }
            return;
        }
        let n = *self.tree.node(s.node);
        match n.kind {
            Kind::Decision => s.node = self.tree.child(s.node, action as usize),
            Kind::Chance => {
                let card = action as Card;
                debug_assert!(self.used_mask(s) & (1 << card) == 0);
                s.board[s.board_len as usize] = card;
                s.board_len += 1;
                let k = s.board_len as usize - self.board_len - 1;
                s.later |= ((card as u16) + 1) << (6 * k);
                self.number_all(s);
                if s.board_len == 5 {
                    self.rank_all(s);
                }
                s.node = self.tree.chance_child(s.node);
            }
            Kind::Terminal => panic!("nothing to play at the end of the hand"),
            Kind::Leaf => match self.picker(s) {
                Some(seat) => {
                    debug_assert!((action as usize) < CONTINUATIONS);
                    s.choices[seat] = action as u8;
                    s.picked += 1;
                }
                None => {
                    assert!(!s.ended, "nothing to play after a rollout");
                    s.payoffs = self.roll(s, action);
                    s.ended = true;
                }
            },
        }
    }

    fn info_key(&self, s: &MultiState) -> InfoKey {
        let n = self.tree.node(s.node);
        if n.kind == Kind::Leaf {
            let seat = self.picker(s).expect("a pick to make");
            return self.leaf_key(s.node, seat, s.hands[seat] as usize);
        }
        let seat = n.seat as usize;
        let hand = if n.street == self.root_street {
            self.root_hand(seat, s.hands[seat] as usize)
        } else {
            s.ids[seat]
        };
        Self::key(s.node, s.later, hand)
    }

    fn focus(&self) -> Option<(usize, MultiState)> {
        let (seat, _) = self.focus?;
        let root = MultiState {
            focus: true,
            ..self.root()
        };
        Some((self.player_of[seat], root))
    }

    fn focused(&self, s: &MultiState) -> bool {
        s.focus && self.focus_learns(s)
    }

    fn utility(&self, s: &MultiState, player: usize) -> f64 {
        self.seat_utility(s, self.players[player])
    }
}

/// The real state at the start of a betting round reached by `actions` (legal ones) from
/// the first state of a hand of `config`: a helper for checks and benches. The cards are
/// made up (the betting doesn't read them).
pub fn round_start(config: &nlhe::Config, actions: &[nlhe::Action]) -> State {
    let mut s = State::from_seed(config, 1);
    for &a in actions {
        s.apply(a).expect("a legal action");
    }
    s
}
