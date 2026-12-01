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

use abstract_game::Bucketer;
use cfr::{Action as CfrAction, Game, InfoKey, Node, Rng};
use nlhe::{Card, State, Street, MAX_PLAYERS};

use crate::cards::{card_mask, combo_cards, mix, NUM_COMBOS};
use crate::multi::tree::{Kind, MultiTree};

/// The draws a deal may take before the ranges are judged impossible to deal together.
const MAX_ATTEMPTS: u32 = 100_000;

/// What a hand is known by in a round after the subgame's first.
pub trait LaterHands: Sync {
    /// The number of `hole` on `board` (4 or 5 cards): below 2^20.
    fn hand_id(&self, hole: [Card; 2], board: &[Card]) -> u32;
}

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
}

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
        };
        let mut hands = [0; MAX_PLAYERS];
        if !game.try_deal(0, &mut hands) {
            return Err(MultiError(
                "the ranges can't be dealt together: a shared card in nearly every deal".into(),
            ));
        }
        Ok(game)
    }

    pub fn tree(&self) -> &MultiTree {
        &self.tree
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

    pub fn root_street(&self) -> Street {
        self.root_street
    }

    /// The information key at decision `node` of a hand known by `hand` (the combo in the
    /// root's round, the [`LaterHands`] number after it), with `later` the cards dealt
    /// since the root as [`MultiState::later`] holds them.
    pub fn key(node: u32, later: u16, hand: u32) -> InfoKey {
        ((node as u64) << 32) | ((later as u64) << 20) | hand as u64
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

    /// The payoff to `seat` at terminal state `s`.
    pub fn seat_utility(&self, s: &MultiState, seat: usize) -> f64 {
        self.tree.payoff(s.node, &s.ranks, seat)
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
        }
    }

    fn node(&self, s: &MultiState) -> Node {
        if !s.dealt {
            return Node::Chance;
        }
        let n = self.tree.node(s.node);
        match n.kind {
            Kind::Decision => Node::Player(self.player_of[n.seat as usize]),
            Kind::Chance => Node::Chance,
            Kind::Terminal => Node::Terminal,
        }
    }

    fn chance_outcomes(&self, s: &MultiState, out: &mut Vec<(CfrAction, f64)>) {
        assert!(s.dealt, "the deal is drawn, not listed");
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
        if !s.dealt {
            return (rng.next_u64() >> 32) as u32;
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
        out.extend(0..self.tree.num_actions(s.node) as u32);
    }

    fn apply(&self, s: &mut MultiState, action: CfrAction) {
        if !s.dealt {
            assert!(
                self.try_deal(action, &mut s.hands),
                "the ranges can't be dealt together"
            );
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
        }
    }

    fn info_key(&self, s: &MultiState) -> InfoKey {
        let n = self.tree.node(s.node);
        let seat = n.seat as usize;
        let hand = if n.street == self.root_street {
            s.hands[seat] as u32
        } else {
            s.ids[seat]
        };
        Self::key(s.node, s.later, hand)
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
