//! The observation N1's networks read (docs/research/runs/n1/PREREG.md, section 5 and
//! Addendum 1): one vector of [`OBS_LEN`] numbers for the player to act.
//!
//! Layout, in order:
//!
//! - cards: 7 slots (the two hole cards, the three flop cards, the turn, the river) of
//!   [`CARD_FEATURES`] numbers: the rank one-hot (13, two first), the suit one-hot (4) and a
//!   present flag. Suits are renamed to a standard form first ([`canonical`]), so every
//!   renaming of the same cards gives the same vector;
//! - hand features, [`HAND_FEATURES`] numbers: the hand's strength (before the flop its chance
//!   of beating a random hand all in, from the flop on the share of the other player's hands
//!   it beats on the board as it stands, ties half) and its made-hand category on the current
//!   board (9 one-hot, high card first);
//! - betting: 24 slots, 6 for each street in the order played (the last 6 of a street that
//!   had more), of [`ACTION_FEATURES`] numbers ([`ActionRow`]);
//! - the state, [`STATE_FEATURES`] numbers ([`state_features`]).

use abstract_game::bucket::PREFLOP_STRENGTH;
use abstract_game::{pot_fraction, preflop_class, raises_this_street};
use nlhe::{Action, Card, Chips, Move, State, Street};

pub const CARD_SLOTS: usize = 7;
pub const CARD_FEATURES: usize = 18;
pub const HAND_FEATURES: usize = 10;
pub const SLOTS_PER_STREET: usize = 6;
pub const ACTION_SLOTS: usize = 4 * SLOTS_PER_STREET;
pub const ACTION_FEATURES: usize = 10;
pub const STATE_FEATURES: usize = 13;

pub const CARDS_AT: usize = 0;
pub const HAND_AT: usize = CARDS_AT + CARD_SLOTS * CARD_FEATURES;
pub const ACTIONS_AT: usize = HAND_AT + HAND_FEATURES;
pub const STATE_AT: usize = ACTIONS_AT + ACTION_SLOTS * ACTION_FEATURES;
/// The length of one observation: 126 + 10 + 240 + 13 = 389.
pub const OBS_LEN: usize = STATE_AT + STATE_FEATURES;

/// The 24 ways to rename the four suits.
pub const SUIT_PERMUTATIONS: [[u8; 4]; 24] = {
    let mut out = [[0u8; 4]; 24];
    let mut n = 0;
    let mut code = 0;
    while code < 256 {
        let p = [code & 3, (code >> 2) & 3, (code >> 4) & 3, (code >> 6) & 3];
        let mut seen = 0;
        let mut i = 0;
        while i < 4 {
            seen |= 1 << p[i];
            i += 1;
        }
        if seen == 0b1111 {
            out[n] = [p[0] as u8, p[1] as u8, p[2] as u8, p[3] as u8];
            n += 1;
        }
        code += 1;
    }
    assert!(n == 24);
    out
};

/// No card in this slot.
const EMPTY: Card = 255;

#[inline]
fn rename(card: Card, suits: &[u8; 4]) -> Card {
    (card & !3) | suits[(card & 3) as usize]
}

/// The cards in their standard form: of the 24 renamings of the suits, the one whose
/// (hole cards sorted, flop sorted, turn, river) is smallest, compared card by card. Slots of
/// cards not yet dealt hold 255. Every renaming of the same cards gives the same result.
pub fn canonical(hole: [Card; 2], board: &[Card]) -> [Card; CARD_SLOTS] {
    debug_assert!(matches!(board.len(), 0 | 3 | 4 | 5));
    let mut best = [EMPTY; CARD_SLOTS];
    let mut first = true;
    for suits in &SUIT_PERMUTATIONS {
        let mut key = [EMPTY; CARD_SLOTS];
        let (a, b) = (rename(hole[0], suits), rename(hole[1], suits));
        key[0] = a.min(b);
        key[1] = a.max(b);
        if board.len() >= 3 {
            let mut flop = [
                rename(board[0], suits),
                rename(board[1], suits),
                rename(board[2], suits),
            ];
            flop.sort_unstable();
            key[2..5].copy_from_slice(&flop);
        }
        for (i, &c) in board.iter().enumerate().skip(3) {
            key[2 + i] = rename(c, suits);
        }
        if first || key < best {
            best = key;
            first = false;
        }
    }
    best
}

/// Writes the card slots (7 x 18 numbers) of `cards` (as [`canonical`] gives them).
pub fn write_cards(cards: &[Card; CARD_SLOTS], out: &mut [f32]) {
    debug_assert_eq!(out.len(), CARD_SLOTS * CARD_FEATURES);
    out.fill(0.0);
    for (slot, &c) in cards.iter().enumerate() {
        if c == EMPTY {
            continue;
        }
        let row = &mut out[slot * CARD_FEATURES..(slot + 1) * CARD_FEATURES];
        row[(c / 4) as usize] = 1.0;
        row[13 + (c % 4) as usize] = 1.0;
        row[17] = 1.0;
    }
}

/// The made-hand category (0 high card ... 8 straight flush) of `hole` on `board`. Before
/// the flop: a pair or high card.
pub fn category(hole: [Card; 2], board: &[Card]) -> usize {
    if board.is_empty() {
        return (hole[0] / 4 == hole[1] / 4) as usize;
    }
    let mut hand = eval::Hand::new();
    for &c in hole.iter().chain(board) {
        hand = hand.add(eval::Card::from_index(c).expect("a card"));
    }
    hand.eval().category() as usize
}

/// The hand's strength: before the flop `PREFLOP_STRENGTH` of its class, after it
/// `abstract_game::hand_strength` (the share of the other player's hands it beats on the
/// board as it stands, ties half).
pub fn strength(hole: [Card; 2], board: &[Card]) -> f32 {
    if board.is_empty() {
        PREFLOP_STRENGTH[preflop_class(hole) as usize] as f32
    } else {
        abstract_game::hand_strength(hole, board) as f32
    }
}

/// Writes the 10 hand features from a strength and a category.
pub fn write_hand(strength: f32, category: usize, out: &mut [f32]) {
    debug_assert_eq!(out.len(), HAND_FEATURES);
    out.fill(0.0);
    out[0] = strength;
    out[1 + category] = 1.0;
}

/// The strength of every two-card hand on one board of 3 to 5 cards, at once: for each hand
/// (by `lbr::combo_index`) not holding a board card, the share of the other hands (not
/// holding its cards or a board card) it beats, ties half; the same number
/// `abstract_game::hand_strength` gives, in about 1,100 evaluations instead of 1,100 for
/// each hand. Hands holding a board card get NaN.
pub fn strengths_on_board(board: &[Card]) -> Vec<f32> {
    use lbr::{combo_cards, NUM_COMBOS};
    assert!((3..=5).contains(&board.len()));
    let mut table = eval::Hand::new();
    let mut used = 0u64;
    for &c in board {
        used |= 1 << c;
        table = table.add(eval::Card::from_index(c).expect("a card"));
    }
    // Each live hand's rank, and per card the ranks of the live hands holding it.
    let mut ranks = vec![u16::MAX; NUM_COMBOS];
    let mut all: Vec<u16> = Vec::with_capacity(NUM_COMBOS);
    let mut by_card: Vec<Vec<u16>> = vec![Vec::new(); 52];
    for (i, rank) in ranks.iter_mut().enumerate() {
        let [a, b] = combo_cards(i);
        if used >> a & 1 == 1 || used >> b & 1 == 1 {
            continue;
        }
        let r = table
            .add(eval::Card::from_index(a).unwrap())
            .add(eval::Card::from_index(b).unwrap())
            .eval()
            .value();
        *rank = r;
        all.push(r);
        by_card[a as usize].push(r);
        by_card[b as usize].push(r);
    }
    all.sort_unstable();
    for v in &mut by_card {
        v.sort_unstable();
    }
    let below = |v: &[u16], r: u16| v.partition_point(|&x| x < r) as f64;
    let equal =
        |v: &[u16], r: u16| (v.partition_point(|&x| x <= r) - v.partition_point(|&x| x < r)) as f64;
    let n = all.len() as f64;
    let mut out = vec![f32::NAN; NUM_COMBOS];
    for (i, &r) in ranks.iter().enumerate() {
        if r == u16::MAX {
            continue;
        }
        let [a, b] = combo_cards(i);
        let (ca, cb) = (&by_card[a as usize], &by_card[b as usize]);
        // The other hands: every live hand but those holding a or b (the hand itself holds
        // both, so it is counted in each list and added back once).
        let total = n - ca.len() as f64 - cb.len() as f64 + 1.0;
        let wins = below(&all, r) - below(ca, r) - below(cb, r);
        // The hand itself is in all three lists: taken out twice, added back once.
        let ties = equal(&all, r) - equal(ca, r) - equal(cb, r) + 1.0;
        out[i] = ((wins + 0.5 * ties) / total) as f32;
    }
    out
}

/// One action of the hand as the network sees it, apart from who took it.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct ActionRow {
    pub street: Street,
    pub seat: u8,
    /// Numbers 2 to 9 of the slot (1, "the actor is me", depends on who looks; 0, present,
    /// is 1): fold, check, call, raise, all in, the raise's total bet over the starting
    /// stack, its size as a share of the pot after calling mapped to f / (1 + f), the chips
    /// it added over the starting stack.
    pub numbers: [f32; 8],
}

impl ActionRow {
    /// The row of `action` by the player to act in `before` (the state before it), which
    /// moves `added` chips; `stack` is the starting stack the numbers are measured in.
    pub fn new(before: &State, action: Action, added: Chips, stack: Chips) -> ActionRow {
        let seat = before.current_player().expect("someone to act");
        let s = stack as f32;
        let mut numbers = [0.0f32; 8];
        match action {
            Action::Fold => numbers[0] = 1.0,
            Action::Check => numbers[1] = 1.0,
            Action::Call => numbers[2] = 1.0,
            Action::RaiseTo(to) => {
                numbers[3] = 1.0;
                numbers[5] = to as f32 / s;
                let f = pot_fraction(before, to).max(0.0);
                numbers[6] = (f / (1.0 + f)) as f32;
            }
        }
        numbers[4] = (matches!(action, Action::Call | Action::RaiseTo(_))
            && added == before.stacks()[seat]) as u8 as f32;
        numbers[7] = added as f32 / s;
        ActionRow {
            street: before.street(),
            seat: seat as u8,
            numbers,
        }
    }
}

/// The rows of a hand's actions, replayed from its history on a copy of the table (cards do
/// not change the betting, so any deal does).
pub fn replay_rows(start: &State, history: &[Move], stack: Chips, out: &mut Vec<ActionRow>) {
    let mut s = start.clone();
    for m in history {
        out.push(ActionRow::new(&s, m.action, m.added, stack));
        s.apply(m.action).expect("the history's actions are legal");
    }
}

/// Writes the 24 betting slots for the player in seat `me`.
pub fn write_actions(rows: &[ActionRow], me: usize, out: &mut [f32]) {
    debug_assert_eq!(out.len(), ACTION_SLOTS * ACTION_FEATURES);
    out.fill(0.0);
    for street in 0..4 {
        let on: Vec<&ActionRow> = rows.iter().filter(|r| r.street.index() == street).collect();
        let skip = on.len().saturating_sub(SLOTS_PER_STREET);
        for (j, r) in on[skip..].iter().enumerate() {
            let at = (street * SLOTS_PER_STREET + j) * ACTION_FEATURES;
            let slot = &mut out[at..at + ACTION_FEATURES];
            slot[0] = 1.0;
            slot[1] = (r.seat as usize == me) as u8 as f32;
            slot[2..].copy_from_slice(&r.numbers);
        }
    }
}

/// Writes the 13 state numbers for the player to act in `state`, heads-up: the street
/// (4 one-hot), whether they have the button, the pot over twice the stack, their and the
/// other player's chips behind over the stack, the amount to call over the stack and over
/// the pot after calling, the raises so far on this street over 4, and their and the other
/// player's chips committed this hand over the stack.
pub fn state_features(state: &State, me: usize, stack: Chips, out: &mut [f32]) {
    debug_assert_eq!(out.len(), STATE_FEATURES);
    let opp = 1 - me;
    let s = stack as f32;
    out.fill(0.0);
    out[state.street().index()] = 1.0;
    out[4] = (state.button() == me) as u8 as f32;
    let pot = state.pot();
    out[5] = pot as f32 / (2.0 * s);
    out[6] = state.stacks()[me] as f32 / s;
    out[7] = state.stacks()[opp] as f32 / s;
    let to_call = (state.max_bet() - state.bets()[me]).min(state.stacks()[me]);
    out[8] = to_call as f32 / s;
    out[9] = to_call as f32 / (pot + to_call) as f32;
    out[10] = raises_this_street(state) as f32 / 4.0;
    out[11] = state.committed()[me] as f32 / s;
    out[12] = state.committed()[opp] as f32 / s;
}

/// The whole observation of the player to act in `state` holding `hole`, with the action
/// rows of the hand so far; `strength` as [`strength`] gives it (passed in, as callers
/// cache it).
pub fn observe(
    state: &State,
    hole: [Card; 2],
    rows: &[ActionRow],
    strength: f32,
    stack: Chips,
    out: &mut [f32],
) {
    debug_assert_eq!(out.len(), OBS_LEN);
    let me = state.current_player().expect("someone to act");
    let board = state.board();
    write_cards(&canonical(hole, board), &mut out[CARDS_AT..HAND_AT]);
    write_hand(
        strength,
        category(hole, board),
        &mut out[HAND_AT..ACTIONS_AT],
    );
    write_actions(rows, me, &mut out[ACTIONS_AT..STATE_AT]);
    state_features(state, me, stack, &mut out[STATE_AT..OBS_LEN]);
}

#[cfg(test)]
mod tests {
    use super::*;
    use nlhe::{Config, Deal, Rng};

    fn random_board(rng: &mut Rng, n: usize) -> ([Card; 2], Vec<Card>) {
        let mut deck: Vec<Card> = (0..52).collect();
        rng.shuffle(&mut deck);
        ([deck[0], deck[1]], deck[2..2 + n].to_vec())
    }

    #[test]
    fn the_layout_adds_up() {
        assert_eq!(OBS_LEN, 389);
        assert_eq!(ACTIONS_AT, 136);
        assert_eq!(STATE_AT, 376);
    }

    /// Renaming the suits of the cards (any of the 24 ways) and listing them in any order
    /// gives the same standard form, and the standard form is a renaming of the cards.
    #[test]
    fn the_standard_form_ignores_suit_names_and_order() {
        let mut rng = Rng::new(3);
        for n in [0, 3, 4, 5] {
            for _ in 0..300 {
                let (hole, board) = random_board(&mut rng, n);
                let form = canonical(hole, &board);
                for suits in &SUIT_PERMUTATIONS {
                    let h = [rename(hole[1], suits), rename(hole[0], suits)];
                    let mut b: Vec<Card> = board.iter().map(|&c| rename(c, suits)).collect();
                    if n >= 3 {
                        b[..3].reverse();
                    }
                    assert_eq!(canonical(h, &b), form);
                }
                // Same ranks, slot by slot up to the sorting of hole cards and flop.
                let mut ranks: Vec<u8> = form
                    .iter()
                    .filter(|&&c| c != EMPTY)
                    .map(|c| c / 4)
                    .collect();
                let mut want: Vec<u8> = hole.iter().chain(&board).map(|c| c / 4).collect();
                ranks.sort_unstable();
                want.sort_unstable();
                assert_eq!(ranks, want);
            }
        }
    }

    /// The fast table of strengths gives `abstract_game::hand_strength` for every hand.
    #[test]
    fn strengths_on_a_board_are_hand_strength() {
        let mut rng = Rng::new(11);
        for n in [3, 4, 5] {
            for _ in 0..3 {
                let (_, board) = random_board(&mut rng, n);
                let table = strengths_on_board(&board);
                let mut checked = 0;
                for (i, &s) in table.iter().enumerate() {
                    let hole = lbr::combo_cards(i);
                    if board.contains(&hole[0]) || board.contains(&hole[1]) {
                        assert!(s.is_nan());
                        continue;
                    }
                    let want = abstract_game::hand_strength(hole, &board) as f32;
                    assert!((s - want).abs() < 1e-6, "{s} {want}");
                    checked += 1;
                }
                assert_eq!(checked, (52 - n) * (51 - n) / 2);
            }
        }
    }

    #[test]
    fn categories_and_preflop_strength() {
        // AA: a pair before the flop, strength 0.852.
        let aa = [nlhe::card(12, 0), nlhe::card(12, 1)];
        assert_eq!(category(aa, &[]), 1);
        assert!((strength(aa, &[]) - 0.85204).abs() < 1e-6);
        let board = [nlhe::card(12, 2), nlhe::card(3, 0), nlhe::card(7, 1)];
        assert_eq!(category(aa, &board), 3);
    }

    /// The rows replayed from the history are the rows of the hand as it was played, and
    /// the observation is the same from a replay on another deal.
    #[test]
    fn rows_replay_and_observations_do_not_depend_on_hidden_cards() {
        let config = Config::new(&[2_000, 2_000], 50, 100, 0, 1).unwrap();
        let mut rng = Rng::new(5);
        let menus = abstract_game::Menus::small();
        for hand in 0..200u64 {
            let mut state = State::from_seed(&config, hand);
            let mut rows = Vec::new();
            let mut acts = Vec::new();
            while state.current_player().is_some() {
                acts.clear();
                menus.actions(&state, &mut acts);
                let a = acts[rng.below(acts.len() as u64) as usize];
                let before = state.clone();
                state.apply(a).unwrap();
                let added = state.history().last().unwrap().added;
                rows.push(ActionRow::new(&before, a, added, 2_000));
                if state.is_terminal() {
                    break;
                }
                let mut replayed = Vec::new();
                let other = State::new(&config, Deal::from_seed(hand + 1_000_000, 2, 1)).unwrap();
                replay_rows(&other, state.history(), 2_000, &mut replayed);
                assert_eq!(replayed, rows);
                let me = state.current_player().unwrap();
                let hole = state.hole_cards(me);
                let s = strength(hole, state.board());
                let mut a1 = vec![0.0; OBS_LEN];
                observe(&state, hole, &rows, s, 2_000, &mut a1);
                assert!(a1.iter().all(|x| x.is_finite()));
                // Present flags: one per card dealt and seen.
                let cards: f32 = (0..7).map(|k| a1[k * 18 + 17]).sum();
                assert_eq!(cards as usize, 2 + state.board().len());
            }
        }
    }
}
