//! What ABR6's network reads at a decision: a fixed-length vector built from the learner's own
//! cards and the public state only (`lbr::PublicState` exposes no other hand), so it can't
//! see a hidden card (`tests/env.rs` swaps them and checks every value, bit for bit).
//!
//! Version [`FEATURES`], [`TENSOR_LEN`] = 704 values (docs/research/runs/s0/abr6/PREREG.md,
//! section 3). `S` is the learner's starting stack; amounts are in units of `S`.
//!
//! | Range | What |
//! | --- | --- |
//! | 0..6 | the learner's position, one-hot: (seat - button) mod players, 0 the button, 1 the small blind, 2 the big blind, then first to act and on |
//! | 6..10 | the street, one-hot |
//! | 10 | players at the table / 6 |
//! | 11..63 | the learner's two cards, 52 one-hot slots (`rank * 4 + suit`) |
//! | 63..115 | the board, 52 slots |
//! | 115..284 | the 169 starting-hand classes, one-hot (`abstract_game::preflop_class`) |
//! | 284..293 | after the flop: the category of the learner's best hand, one-hot (high card to straight flush) |
//! | 293 | after the flop: hand strength, the share of the opponent's possible hands (every two unseen cards) the learner's hand beats on this board, ties half |
//! | 294 | equity against one uniform random hand, the rest of the board drawn: 64 draws from a generator seeded by the learner's cards and the board (a function of what it sees) |
//! | 295..312 | the betting: pot, to call, the learner's stack behind, its chips in this hand and this street, the largest bet, a minimum raise's increment (each / S); pot odds (to call / (pot + to call)); players not folded / players; players all in / players; raises this street one-hot (0, 1, 2, 3, 4 or more); the learner raised last this street; the learner raised last on the previous street |
//! | 312..352 | each opponent by place clockwise from the learner (1 to 5), 8 values: at the table, folded, all in, stack behind / S, chips in this hand / S, chips in this street / S, raises this street / 3 (at most 1), raised last on the previous street |
//! | 352..704 | the actions so far: for each street the first 8, each 11 values: the actor's place clockwise from the learner one-hot (6), fold, check, call, raise (4), and the chips it added over the pot before it |

use abstract_game::preflop_class;
use lbr::PublicState;
use nlhe::{Action, Card, Street};

/// The features' version, written into every policy file.
pub const FEATURES: &str = "abr6-features/1";

/// The length of the vector.
pub const TENSOR_LEN: usize = 704;

const POS: usize = 0;
const STREET: usize = 6;
const PLAYERS: usize = 10;
const HOLE: usize = 11;
const BOARD: usize = 63;
const CLASS: usize = 115;
const CATEGORY: usize = 284;
const STRENGTH: usize = 293;
const EQUITY: usize = 294;
const BETTING: usize = 295;
const OPPONENTS: usize = 312;
const PER_OPPONENT: usize = 8;
const HISTORY: usize = 352;
const SLOTS: usize = 8;
const PER_SLOT: usize = 11;

/// Draws for the equity feature.
pub const EQUITY_DRAWS: usize = 64;

fn hand_of(cards: &[Card]) -> eval::Hand {
    cards.iter().fold(eval::Hand::new(), |h, &c| {
        h.add(eval::Card::from_index(c).expect("a card below 52"))
    })
}

/// The share of the opponent's possible hands (two unseen cards) `hole` beats on `board`
/// (3 to 5 cards), ties counted half.
pub fn hand_strength(hole: [Card; 2], board: &[Card]) -> f64 {
    let mut used = 0u64;
    for &c in hole.iter().chain(board) {
        used |= 1 << c;
    }
    let base = hand_of(board);
    let mine = hand_of(&[hole[0], hole[1]]).add_all_cards(board).eval();
    let unseen: Vec<Card> = (0..52).filter(|&c| used & (1 << c) == 0).collect();
    let (mut win, mut total) = (0.0f64, 0.0f64);
    for i in 0..unseen.len() {
        let hi = base.add(eval::Card::from_index(unseen[i]).unwrap());
        for &cj in &unseen[i + 1..] {
            let theirs = hi.add(eval::Card::from_index(cj).unwrap()).eval();
            win += if mine > theirs {
                1.0
            } else if mine == theirs {
                0.5
            } else {
                0.0
            };
            total += 1.0;
        }
    }
    win / total
}

trait AddCards {
    fn add_all_cards(self, cards: &[Card]) -> eval::Hand;
}

impl AddCards for eval::Hand {
    /// This hand plus `cards` (none already in it).
    fn add_all_cards(self, cards: &[Card]) -> eval::Hand {
        cards.iter().fold(self, |h, &c| {
            h.add(eval::Card::from_index(c).expect("a card below 52"))
        })
    }
}

/// Equity against one uniform random hand, the rest of the board drawn, `EQUITY_DRAWS` draws
/// from a generator seeded by the cards (so the same cards give the same value).
pub fn sampled_equity(hole: [Card; 2], board: &[Card]) -> f64 {
    let mut used = 0u64;
    for &c in hole.iter().chain(board) {
        used |= 1 << c;
    }
    let mut seed = 0x5eed_ab76_u64 ^ used.rotate_left(7) ^ ((board.len() as u64) << 58);
    seed = seed.wrapping_mul(0x9E37_79B9_7F4A_7C15);
    let mut rng = cfr::Rng::new(seed);
    let unseen: Vec<Card> = (0..52).filter(|&c| used & (1 << c) == 0).collect();
    let need = 2 + (5 - board.len());
    let mut pick = unseen.clone();
    let mut score = 0.0;
    for _ in 0..EQUITY_DRAWS {
        // A partial Fisher-Yates draw of `need` distinct unseen cards.
        for k in 0..need {
            let j = k + rng.below(pick.len() - k);
            pick.swap(k, j);
        }
        let full = hand_of(board).add_all_cards(&pick[2..need]);
        let mine = full.add_all_cards(&hole).eval();
        let theirs = full.add_all_cards(&pick[..2]).eval();
        score += if mine > theirs {
            1.0
        } else if mine == theirs {
            0.5
        } else {
            0.0
        };
    }
    score / EQUITY_DRAWS as f64
}

/// Writes the features of the decision of `me` (who must be to act) at `public`, holding
/// `hole`, into `out` (length [`TENSOR_LEN`]).
pub fn encode(public: &PublicState<'_>, me: usize, hole: [Card; 2], out: &mut [f32]) {
    assert_eq!(out.len(), TENSOR_LEN);
    out.fill(0.0);
    let n = public.num_players();
    let s = public.starting_stacks()[me].max(1) as f32;
    let place = |seat: usize| (seat + n - me) % n;
    out[POS + (me + n - public.button()) % n] = 1.0;
    let street = public.street();
    out[STREET + street.index()] = 1.0;
    out[PLAYERS] = n as f32 / 6.0;
    for &c in &hole {
        out[HOLE + c as usize] = 1.0;
    }
    let board = public.board();
    for &c in board {
        out[BOARD + c as usize] = 1.0;
    }
    out[CLASS + preflop_class(hole) as usize] = 1.0;
    if !board.is_empty() {
        let cat = hand_of(&hole).add_all_cards(board).eval().category() as usize;
        out[CATEGORY + cat] = 1.0;
        out[STRENGTH] = hand_strength(hole, board) as f32;
    }
    out[EQUITY] = sampled_equity(hole, board) as f32;

    // The betting.
    let stacks = public.stacks();
    let bets = public.bets();
    let committed = public.committed();
    let pot = public.pot() as f32;
    let to_call = (public.max_bet() - bets[me]).min(stacks[me]) as f32;
    let b = BETTING;
    out[b] = pot / s;
    out[b + 1] = to_call / s;
    out[b + 2] = stacks[me] as f32 / s;
    out[b + 3] = committed[me] as f32 / s;
    out[b + 4] = bets[me] as f32 / s;
    out[b + 5] = public.max_bet() as f32 / s;
    out[b + 6] = public.full_raise() as f32 / s;
    out[b + 7] = if to_call > 0.0 {
        to_call / (pot + to_call)
    } else {
        0.0
    };
    let in_hand = (0..n).filter(|&q| !public.is_folded(q)).count();
    let all_in = (0..n).filter(|&q| public.is_all_in(q)).count();
    out[b + 8] = in_hand as f32 / n as f32;
    out[b + 9] = all_in as f32 / n as f32;
    let history = public.history();
    let raises_on = |st: Street, seat: Option<usize>| {
        history
            .iter()
            .filter(|m| {
                m.street == st
                    && matches!(m.action, Action::RaiseTo(_))
                    && seat.is_none_or(|q| m.seat as usize == q)
            })
            .count()
    };
    let last_raiser = |st: Street| {
        history
            .iter()
            .rev()
            .find(|m| m.street == st && matches!(m.action, Action::RaiseTo(_)))
            .map(|m| m.seat as usize)
    };
    let raises = raises_on(street, None);
    out[b + 10 + raises.min(4)] = 1.0;
    if last_raiser(street) == Some(me) {
        out[b + 15] = 1.0;
    }
    let previous = (street.index() > 0).then(|| Street::ALL[street.index() - 1]);
    let prev_raiser = previous.and_then(last_raiser);
    if prev_raiser == Some(me) {
        out[b + 16] = 1.0;
    }

    // The opponents by place.
    for k in 1..6 {
        let o = OPPONENTS + (k - 1) * PER_OPPONENT;
        if k >= n {
            continue;
        }
        let q = (me + k) % n;
        out[o] = 1.0;
        out[o + 1] = f32::from(u8::from(public.is_folded(q)));
        out[o + 2] = f32::from(u8::from(public.is_all_in(q)));
        out[o + 3] = stacks[q] as f32 / s;
        out[o + 4] = committed[q] as f32 / s;
        out[o + 5] = bets[q] as f32 / s;
        out[o + 6] = (raises_on(street, Some(q)) as f32 / 3.0).min(1.0);
        out[o + 7] = f32::from(u8::from(prev_raiser == Some(q)));
    }

    // The actions so far. The pot before an action: what was in at the start (blinds and
    // antes) plus what every action before it added.
    let added_total: u64 = history.iter().map(|m| m.added as u64).sum();
    let committed_total: u64 = committed.iter().map(|&c| c as u64).sum();
    let mut pot_before = committed_total.saturating_sub(added_total) as f32;
    let mut slot = [0usize; 4];
    for m in history {
        let st = m.street.index();
        if slot[st] < SLOTS {
            let o = HISTORY + (st * SLOTS + slot[st]) * PER_SLOT;
            out[o + place(m.seat as usize)] = 1.0;
            let kind = match m.action {
                Action::Fold => 0,
                Action::Check => 1,
                Action::Call => 2,
                Action::RaiseTo(_) => 3,
            };
            out[o + 6 + kind] = 1.0;
            out[o + 10] = if pot_before > 0.0 {
                m.added as f32 / pot_before
            } else {
                0.0
            };
            slot[st] += 1;
        }
        pot_before += m.added as f32;
    }
}
