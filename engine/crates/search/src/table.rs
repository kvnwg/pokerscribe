//! The six-max real state for search (Phase 8b, build S1; `docs/research/runs/phase8b/README.md`,
//! sections 1.2, 1.3 and 1.5).
//!
//! - [`RoundRoot`]: a betting round's root, where every search of the round starts: the seats
//!   still in and the order they act in (the first after the button first, after the flop;
//!   so in a pot of two the first to act is out of position, whoever they are), the seats all
//!   in, every seat's chips in the pot and behind, and the folded seats' dead chips.
//! - [`subgame`]: which subgame section 1.2 solves a round with, by its street and the players
//!   at its start.
//! - [`TableRanges`] and [`ActionModel`]: every seat's weights over the 1,326 combos and their
//!   updates. Each action multiplies its actor's weights by a model's probability of that
//!   action for each combo; each street's board cards remove the combos holding them; an
//!   action nothing in the range explains keeps the range as it was (Phase 7's rule), and is
//!   counted. Folded seats remove nothing from anyone's range (Pluribus). Which model reads
//!   which action is the caller's: Mark 3's probabilities before the flop (the blueprint is
//!   an [`ActionModel`], reading an off-menu action as it plays it, averaged over the
//!   mapping's draw), the last solve's average strategy in a multiway round, Phase 7's rule
//!   in a two-player one. A [`RangeFloor`] ([`replay_with`], [`ranges_at_with`]; off by
//!   default, `crate::floor`) mixes a share of each street's start range back into the seats
//!   it names at each street's start, so no opponent's real hand reaches weight 0.
//! - [`Census`]: how hands reach each street and with how many players (check P1 of the plan:
//!   the shares, and f and m of its cost model, section 2.4).

use abstract_game::Bucketer;
use blueprint::TableBlueprint;
use lbr::PublicState;
use nlhe::{Action, Card, Chips, State, Street, MAX_PLAYERS};
use serde::{Deserialize, Serialize};

use crate::cards::{blocked, card_mask, combo_cards, NUM_COMBOS};
use crate::real::{board_at, config, rebuild, rebuild_actions, street_start};

/// A betting round's root: the public state at the round's start.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct RoundRoot {
    pub street: Street,
    /// Where the round starts in the history: the index of its first action (the history's
    /// length while the round has none yet).
    pub start: usize,
    /// The seats not folded at the round's start, in the order they act on it: after the
    /// flop the first after the button first, before it the first after the big blind. Seats
    /// all in are included (they are in the pot) though they no longer act.
    pub seats: Vec<usize>,
    /// Those of `seats` all in at the round's start.
    pub all_in: Vec<usize>,
    /// Each seat's chips in the pot at the round's start (the blinds and antes before the
    /// flop), folded seats included.
    pub committed: [Chips; MAX_PLAYERS],
    /// Each seat's chips behind at the round's start.
    pub stacks: [Chips; MAX_PLAYERS],
    /// All chips in the middle at the round's start.
    pub pot: Chips,
    /// The folded seats' chips in `pot`: won by whoever wins the pot, put in by nobody still
    /// in, so a constant in every payoff of the round's subgame.
    pub dead: Chips,
}

impl RoundRoot {
    /// The root of the round being played at `public`.
    pub fn of(public: &PublicState<'_>) -> RoundRoot {
        RoundRoot::at(public, public.street()).expect("the current round has started")
    }

    /// The root of the round of `street`, or `None` when the hand hasn't reached it.
    pub fn at(public: &PublicState<'_>, street: Street) -> Option<RoundRoot> {
        if street.index() > public.street().index() {
            return None;
        }
        let history = public.history();
        let start = street_start(history, street);
        let state = rebuild(&config(public), &history[..start], public.board());
        Some(RoundRoot::from_state(&state, street, start))
    }

    /// The root of the round of `street` from the real state at its start (`state` after
    /// `start` actions).
    pub(crate) fn from_state(state: &State, street: Street, start: usize) -> RoundRoot {
        let n = state.num_players();
        let first = match street {
            Street::Preflop => state.big_blind_seat() + 1,
            _ => state.button() + 1,
        };
        let seats: Vec<usize> = (0..n)
            .map(|k| (first + k) % n)
            .filter(|&s| !state.is_folded(s))
            .collect();
        let all_in = seats
            .iter()
            .copied()
            .filter(|&s| state.is_all_in(s))
            .collect();
        let mut committed = [0; MAX_PLAYERS];
        committed[..n].copy_from_slice(state.committed());
        let mut stacks = [0; MAX_PLAYERS];
        stacks[..n].copy_from_slice(state.stacks());
        let dead = (0..n)
            .filter(|&s| state.is_folded(s))
            .map(|s| committed[s])
            .sum();
        RoundRoot {
            street,
            start,
            seats,
            all_in,
            committed,
            stacks,
            pot: state.pot(),
            dead,
        }
    }

    /// The players in the pot at the round's start.
    pub fn players(&self) -> usize {
        self.seats.len()
    }

    /// The seats in the pot that still act on the round, in order.
    pub fn deciders(&self) -> impl Iterator<Item = usize> + '_ {
        self.seats
            .iter()
            .copied()
            .filter(|s| !self.all_in.contains(s))
    }

    /// The pot without the dead chips: what the players in the pot put in.
    pub fn live_pot(&self) -> Chips {
        self.pot - self.dead
    }

    /// In a pot of two, the seat out of position (first to act) and the one in position.
    pub fn heads_up(&self) -> Option<[usize; 2]> {
        match self.seats[..] {
            [oop, ip] => Some([oop, ip]),
            _ => None,
        }
    }

    /// The subgame section 1.2 solves this round with.
    pub fn subgame(&self) -> Subgame {
        subgame(self.street, self.players())
    }
}

/// How a round is searched (section 1.2).
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Subgame {
    /// Not searched: before the flop Mark 4 plays Mark 3 (section 1.1).
    Blueprint,
    /// Two players: Phase 7's search (the flop to its end with leaf tables, the turn and the
    /// river to the end of the hand), section 1.3.
    TwoPlayer,
    /// Three or more: the multiway solver (section 1.4), its subgame ending as given.
    Multiway(End),
}

/// Where a multiway subgame ends.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum End {
    /// At the next round's card or right after the round's second raise, whichever comes
    /// first (the flop; Pluribus's depth rule for the second round with more than two).
    CardOrSecondRaise,
    /// At the next round's card (the turn with five or six players: no menu of the ladder
    /// fits 2,000 decision points to the end there).
    Card,
    /// At the end of the hand.
    Hand,
}

/// The subgame for a round of `street` with `players` in the pot at its start (section 1.2;
/// the count includes players all in).
pub fn subgame(street: Street, players: usize) -> Subgame {
    match (street, players) {
        (Street::Preflop, _) | (_, 0..=1) => Subgame::Blueprint,
        (_, 2) => Subgame::TwoPlayer,
        (Street::Flop, _) => Subgame::Multiway(End::CardOrSecondRaise),
        (Street::Turn, 3..=4) => Subgame::Multiway(End::Hand),
        (Street::Turn, _) => Subgame::Multiway(End::Card),
        (Street::River, _) => Subgame::Multiway(End::Hand),
    }
}

/// The probabilities a range update multiplies a seat's weights by.
pub trait ActionModel: Sync {
    /// For each of `hands`, the probability that the seat to act at `before` takes `action`
    /// holding it.
    fn probs(&self, before: &PublicState<'_>, action: Action, hands: &[[Card; 2]], out: &mut [f64]);

    /// Whether the file behind this reader can still follow the hand to this decision. Where it can't it checks or calls with everything, and that says nothing
    /// about anybody (`lean-lost=out`, [`crate::lean`]).
    fn keeps_up(&self, _at: &PublicState<'_>) -> bool {
        true
    }
}

/// Mark 3's reading of an action: exact on the menu, the mapping's average off it
/// ([`TableBlueprint::mapped_action_prob_for_range`]).
impl<B: Bucketer + Sync> ActionModel for TableBlueprint<B> {
    fn probs(
        &self,
        before: &PublicState<'_>,
        action: Action,
        hands: &[[Card; 2]],
        out: &mut [f64],
    ) {
        self.mapped_action_prob_for_range(before, action, hands, out);
    }

    fn keeps_up(&self, at: &PublicState<'_>) -> bool {
        self.decision_point(at).is_some()
    }
}

/// What an update did.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Update {
    /// The weights were multiplied by the model's probabilities.
    Applied,
    /// No live combo of the range takes the action under the model (or the range is
    /// empty): the range is kept as it was.
    Kept,
}

/// Every seat's weights over the 1,326 combos (lbr's combo index).
#[derive(Clone, Debug, PartialEq)]
pub struct TableRanges {
    weights: Vec<Vec<f64>>,
}

impl TableRanges {
    /// Every combo at weight 1 in each of `players` seats.
    pub fn uniform(players: usize) -> TableRanges {
        TableRanges {
            weights: vec![vec![1.0; NUM_COMBOS]; players],
        }
    }

    pub fn players(&self) -> usize {
        self.weights.len()
    }

    /// The weights of `seat`, by combo index.
    pub fn seat(&self, seat: usize) -> &[f64] {
        &self.weights[seat]
    }

    pub fn seat_mut(&mut self, seat: usize) -> &mut [f64] {
        &mut self.weights[seat]
    }

    /// The weight of `hand` in `seat`'s range.
    pub fn weight(&self, seat: usize, hand: [Card; 2]) -> f64 {
        self.weights[seat][lbr::combo_index(hand[0], hand[1])]
    }

    /// Sets the weight of every combo holding one of `cards` to 0, in every seat.
    pub fn remove_cards(&mut self, cards: &[Card]) {
        let mask = card_mask(cards);
        for w in &mut self.weights {
            for (c, x) in w.iter_mut().enumerate() {
                if blocked(c, mask) {
                    *x = 0.0;
                }
            }
        }
    }

    /// Floors `seat`'s range against `start`, its range at the start of the street just
    /// played ([`crate::floor`]): over the combos `board` (the cards face up now) doesn't
    /// block, the range is pruned first at `prune` of its largest weight (0 for none, as a
    /// solve's prune), then `share` of `start` is mixed back in by mass.
    pub fn floor(&mut self, seat: usize, start: &[f64], board: &[Card], share: f64, prune: f64) {
        let mask = card_mask(board);
        let w = &mut self.weights[seat];
        if prune > 0.0 {
            crate::floor::prune(w, mask, prune);
        }
        crate::floor::apply(w, start, mask, share);
    }

    /// The update for `action` by the seat to act at `before`: its weights times `model`'s
    /// probabilities, combos holding a board card at `before` left out; kept as they were
    /// when that would leave nothing.
    pub fn update(
        &mut self,
        before: &PublicState<'_>,
        action: Action,
        model: &dyn ActionModel,
    ) -> Update {
        let seat = before.current_player().expect("someone is to act");
        let mask = card_mask(before.board());
        let w = &mut self.weights[seat];
        let live: Vec<usize> = (0..NUM_COMBOS)
            .filter(|&c| w[c] > 0.0 && !blocked(c, mask))
            .collect();
        if live.is_empty() {
            return Update::Kept;
        }
        let hands: Vec<[Card; 2]> = live.iter().map(|&c| combo_cards(c)).collect();
        let mut p = vec![0.0; live.len()];
        model.probs(before, action, &hands, &mut p);
        let mass: f64 = live.iter().zip(&p).map(|(&c, x)| w[c] * x).sum();
        if mass.is_nan() || mass <= 0.0 {
            return Update::Kept;
        }
        for (&c, &x) in live.iter().zip(&p) {
            w[c] *= x;
        }
        Update::Applied
    }
}

/// Ranges worked out from the betting, with the actions the zero-weight rule kept.
#[derive(Clone, Debug, PartialEq)]
pub struct Replay {
    pub ranges: TableRanges,
    /// The history indices of the actions no live combo explained (each actor's range kept).
    pub kept: Vec<usize>,
}

/// Every seat's ranges after the first `len` actions of `public`'s history, each action read
/// by `model(street, seat)` (its round and its actor), the board cards seen at `street`
/// removed (`street` at least the round the `len`th action leaves the hand in, at most the
/// public state's). Every seat starts at weight 1 on every combo.
pub fn replay<'m, M>(public: &PublicState<'_>, len: usize, street: Street, model: M) -> Replay
where
    M: Fn(Street, usize) -> &'m dyn ActionModel,
{
    replay_with(public, len, street, model, None)
}

/// A floor on ranges worked out from the betting ([`replay_with`], [`crate::floor`]; ROADMAP
/// 4.1 item 3, off unless asked for).
#[derive(Clone, Debug, PartialEq)]
pub struct RangeFloor {
    /// The share of a seat's range at a street's start mixed back in at the street's end.
    pub share: f64,
    /// Before the floor, combos under this share of the range's largest weight go to 0, as a
    /// solve's prune would leave them out (0 for none). A solve then takes the range whole.
    pub prune: f64,
    /// The seats floored: a searcher's opponents. The others' ranges are the betting's.
    pub seats: Vec<usize>,
}

impl RangeFloor {
    /// The floor of `share` on every seat of a table of `players` but `searcher`.
    pub fn opponents_of(searcher: usize, players: usize, share: f64, prune: f64) -> RangeFloor {
        RangeFloor {
            share,
            prune,
            seats: (0..players).filter(|&s| s != searcher).collect(),
        }
    }

    /// The share is strictly between 0 and 1 and the prune a share below 1.
    pub fn check(&self) -> Result<(), String> {
        crate::floor::check(self.share)?;
        if !(0.0..1.0).contains(&self.prune) {
            return Err(format!(
                "a prune is a share from 0 to below 1, not {}",
                self.prune
            ));
        }
        Ok(())
    }
}

/// [`replay`] with a floor: at the end of each street the hand has gone past (the preflop's,
/// the flop's and the turn's, up to `street`), the floored seats' ranges, that street's
/// board cards removed, are pruned and then floored against their ranges at that street's
/// start ([`TableRanges::floor`]; every combo at weight 1 at the preflop's start). Without a
/// floor it is [`replay`], bit for bit.
pub fn replay_with<'m, M>(
    public: &PublicState<'_>,
    len: usize,
    street: Street,
    model: M,
    floor: Option<&RangeFloor>,
) -> Replay
where
    M: Fn(Street, usize) -> &'m dyn ActionModel,
{
    let history = public.history();
    let cfg = config(public);
    let mut state = rebuild_actions(&cfg, &[], public.board());
    let mut ranges = TableRanges::uniform(public.num_players());
    let mut kept = Vec::new();
    // With a floor: every seat's ranges at the start of the street being played.
    let mut start = floor.map(|_| ranges.clone());
    let mut current = Street::Preflop;
    for (i, m) in history[..len].iter().enumerate() {
        if let (Some(f), Some(st)) = (floor, start.as_mut()) {
            while current < m.street {
                current = Street::ALL[current.index() + 1];
                floor_street(&mut ranges, st, f, board_at(public.board(), current));
            }
        }
        let before = PublicState::new(&state);
        if ranges.update(&before, m.action, model(m.street, m.seat as usize)) == Update::Kept {
            kept.push(i);
        }
        state
            .apply(m.action)
            .expect("the public history is legal in its own table");
    }
    if let (Some(f), Some(st)) = (floor, start.as_mut()) {
        while current < street {
            current = Street::ALL[current.index() + 1];
            floor_street(&mut ranges, st, f, board_at(public.board(), current));
        }
    }
    ranges.remove_cards(board_at(public.board(), street));
    Replay { ranges, kept }
}

/// The end of a street under a floor: the new street's board cards removed, the floored seats
/// floored against `start`, and `start` becomes the new street's ranges.
fn floor_street(ranges: &mut TableRanges, start: &mut TableRanges, f: &RangeFloor, board: &[Card]) {
    ranges.remove_cards(board);
    for &seat in &f.seats {
        ranges.floor(seat, &start.weights[seat], board, f.share, f.prune);
    }
    *start = ranges.clone();
}

/// Every seat's ranges at the root of the round of `street` (its start), each earlier action
/// read by `model(street, seat)`.
pub fn ranges_at<'m, M>(public: &PublicState<'_>, street: Street, model: M) -> Replay
where
    M: Fn(Street, usize) -> &'m dyn ActionModel,
{
    let len = street_start(public.history(), street);
    replay(public, len, street, model)
}

/// [`ranges_at`] with a floor ([`replay_with`]).
pub fn ranges_at_with<'m, M>(
    public: &PublicState<'_>,
    street: Street,
    model: M,
    floor: Option<&RangeFloor>,
) -> Replay
where
    M: Fn(Street, usize) -> &'m dyn ActionModel,
{
    let len = street_start(public.history(), street);
    replay_with(public, len, street, model, floor)
}

/// How hands reach each street, by the players in the hand when it is dealt.
///
/// Rounds are the flop (0), the turn (1) and the river (2); player counts index arrays of 7
/// (2 to 6 used). A round is *dealt* when its cards come with two or more players in, and
/// *played* when someone also acts on it (a search can run only then). Seat counts are by
/// (hand, seat) pair: the seat is *in at the flop* when it hasn't folded before it, and
/// *acts after the flop* when it makes a decision on any later round.
#[derive(Clone, Debug, Default, PartialEq, Eq, Serialize, Deserialize)]
pub struct Census {
    pub hands: u64,
    /// (hand, seat) pairs: the hands times their players.
    pub seat_hands: u64,
    pub dealt: [[u64; 7]; 3],
    pub played: [[u64; 7]; 3],
    /// (hand, seat) pairs with the seat in at the flop, by the players at the flop.
    pub seat_flops: [u64; 7],
    /// (hand, seat) pairs with the seat acting after the flop, by the players at the flop.
    pub seat_acts: [u64; 7],
}

impl Census {
    /// Counts a hand from its state (normally over; a hand still going counts as far as it
    /// got).
    pub fn record(&mut self, state: &State) {
        let n = state.num_players();
        self.hands += 1;
        self.seat_hands += n as u64;
        let history = state.history();
        let last = state.street().index();
        let mut in_flop = 0u8;
        let mut at_flop = 0;
        for round in 1..=last {
            let folded = history
                .iter()
                .filter(|m| m.street.index() < round && m.action == Action::Fold)
                .fold(0u8, |acc, m| acc | 1 << m.seat);
            let players = n - folded.count_ones() as usize;
            if players < 2 {
                break;
            }
            self.dealt[round - 1][players] += 1;
            if history.iter().any(|m| m.street.index() == round) {
                self.played[round - 1][players] += 1;
            }
            if round == 1 {
                in_flop = !folded & ((1u16 << n) - 1) as u8;
                at_flop = players;
            }
        }
        if at_flop == 0 {
            return;
        }
        for seat in 0..n {
            if in_flop & 1 << seat == 0 {
                continue;
            }
            self.seat_flops[at_flop] += 1;
            if history
                .iter()
                .any(|m| m.seat as usize == seat && m.street.index() >= 1)
            {
                self.seat_acts[at_flop] += 1;
            }
        }
    }

    /// Adds another census's counts.
    pub fn add(&mut self, other: &Census) {
        self.hands += other.hands;
        self.seat_hands += other.seat_hands;
        for r in 0..3 {
            for k in 0..7 {
                self.dealt[r][k] += other.dealt[r][k];
                self.played[r][k] += other.played[r][k];
            }
        }
        for k in 0..7 {
            self.seat_flops[k] += other.seat_flops[k];
            self.seat_acts[k] += other.seat_acts[k];
        }
    }

    /// The share of hands whose round `round` (0 flop, 1 turn, 2 river) was dealt with
    /// `players` in.
    pub fn dealt_share(&self, round: usize, players: usize) -> f64 {
        ratio(self.dealt[round][players], self.hands)
    }

    /// The share of hands whose round `round` was played with `players` in.
    pub fn played_share(&self, round: usize, players: usize) -> f64 {
        ratio(self.played[round][players], self.hands)
    }

    /// f of the cost model (section 2.4): the share of a seat's hands it is in at the flop.
    pub fn f(&self) -> f64 {
        ratio(self.seat_flops.iter().sum(), self.seat_hands)
    }

    /// m of the cost model: the share of those flops with three or more players.
    pub fn m(&self) -> f64 {
        ratio(
            self.seat_flops[3..].iter().sum(),
            self.seat_flops.iter().sum(),
        )
    }

    /// f counting only the hands in which the seat acts after the flop (a search runs).
    pub fn f_acting(&self) -> f64 {
        ratio(self.seat_acts.iter().sum(), self.seat_hands)
    }

    /// m counting only those hands.
    pub fn m_acting(&self) -> f64 {
        ratio(
            self.seat_acts[3..].iter().sum(),
            self.seat_acts.iter().sum(),
        )
    }
}

fn ratio(a: u64, b: u64) -> f64 {
    if b == 0 {
        0.0
    } else {
        a as f64 / b as f64
    }
}
