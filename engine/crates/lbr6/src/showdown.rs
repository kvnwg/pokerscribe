//! What a checked-down hand is worth to LBR6: its expected share of each pot against the
//! ranges still in, board by board.
//!
//! With one opponent the share is linear in that opponent's range, so a table of win
//! probabilities against each of the 1,326 hands is enough (as in `lbr`). With two or more,
//! LBR6 must beat all of them on the same board, so the board cannot be averaged out first:
//! for every board that can still come, each opponent's range gives the chance that LBR6's
//! hand beats it, ties it, or that the hand is possible at all, and the shares are products
//! over the opponents of those chances. The opponents' hands are taken as independent of one
//! another given the board (their shared cards are ignored), the approximation LBR6 makes in
//! multiway pots; its own cards and the board are removed from every range.

use eval::Hand;
use lbr::{card_mask, combo_cards, combo_index, NUM_COMBOS};
use nlhe::{Card, Rng};

/// The hand is not possible on the board (it shares a card with it or with LBR6's).
const NONE: u8 = 0;
/// LBR6 loses to the hand.
const LOSE: u8 = 1;
/// A tie.
const TIE: u8 = 2;
/// LBR6 beats the hand.
const WIN: u8 = 3;

#[inline(always)]
fn ecard(c: Card) -> eval::Card {
    eval::Card::from_index(c).expect("a card below 52")
}

/// A sparse range: `(hand index, weight)` for the hands with a positive weight.
pub type Sparse = [(u16, f64)];

/// A main or side pot as LBR6 values it: its chips less its share of the rake, and the seats
/// that can win it (a bit per seat).
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct ValuePot {
    pub net: f64,
    pub eligible: u8,
}

/// For one hand of LBR6's and one board so far: how LBR6's hand does against each of the
/// 1,326 hands on every way to finish the board (or a sample of them).
pub struct Boards {
    /// Boards counted.
    n: usize,
    /// `n x NUM_COMBOS` codes: NONE, LOSE, TIE or WIN.
    codes: Vec<u8>,
    /// For each hand, LBR6's chance to win against it (a tie half) over the boards it is
    /// possible on: the linear path's table.
    eq: Vec<f64>,
}

impl Boards {
    /// Every way to finish `board` (3, 4 or 5 cards).
    pub fn exact(hole: [Card; 2], board: &[Card]) -> Boards {
        assert!(
            (3..=5).contains(&board.len()),
            "exact boards after the flop"
        );
        let dead = card_mask(&hole) | card_mask(board);
        let unseen: Vec<Card> = (0..52).filter(|&c| dead & (1u64 << c) == 0).collect();
        let to_come = 5 - board.len();
        let mut runouts: Vec<[Card; 2]> = Vec::new();
        match to_come {
            0 => runouts.push([255, 255]),
            1 => runouts.extend(unseen.iter().map(|&c| [c, 255])),
            _ => {
                for i in 0..unseen.len() {
                    for j in i + 1..unseen.len() {
                        runouts.push([unseen[i], unseen[j]]);
                    }
                }
            }
        }
        Boards::build(hole, board, &runouts)
    }

    /// `count` boards drawn at random to finish `board` (0 or 3 cards), each a uniform draw.
    pub fn sampled(hole: [Card; 2], board: &[Card], count: u32, rng: &mut Rng) -> Boards {
        let dead = card_mask(&hole) | card_mask(board);
        let unseen: Vec<Card> = (0..52).filter(|&c| dead & (1u64 << c) == 0).collect();
        let to_come = 5 - board.len();
        let mut full = Vec::with_capacity(count as usize);
        let mut deck = unseen.clone();
        for _ in 0..count {
            let mut cards = [255u8; 5];
            for (k, slot) in cards.iter_mut().enumerate().take(to_come) {
                let j = k + rng.below((deck.len() - k) as u64) as usize;
                deck.swap(k, j);
                *slot = deck[k];
            }
            full.push(cards);
        }
        Boards::build_full(hole, board, &full, to_come)
    }

    fn build(hole: [Card; 2], board: &[Card], runouts: &[[Card; 2]]) -> Boards {
        let to_come = 5 - board.len();
        let full: Vec<[Card; 5]> = runouts
            .iter()
            .map(|r| [r[0], r[1], 255, 255, 255])
            .collect();
        Boards::build_full(hole, board, &full, to_come)
    }

    /// `extra[b][..to_come]` are the cards that finish board `b`.
    fn build_full(hole: [Card; 2], board: &[Card], extra: &[[Card; 5]], to_come: usize) -> Boards {
        let n = extra.len();
        let mut codes = vec![NONE; n * NUM_COMBOS];
        let mut wins2 = vec![0u32; NUM_COMBOS];
        let mut seen = vec![0u32; NUM_COMBOS];
        let start = board.iter().fold(Hand::new(), |h, &c| h.add(ecard(c)));
        let dead = card_mask(&hole) | card_mask(board);
        let mut rest = [0u8; 52];
        let mut six = [Hand::new(); 52];
        for (b, more) in extra.iter().enumerate() {
            let mut five = start;
            let mut used = dead;
            for &c in &more[..to_come] {
                five = five.add(ecard(c));
                used |= 1u64 << c;
            }
            let mine = five.add(ecard(hole[0])).add(ecard(hole[1])).eval7();
            let mut len = 0;
            for c in 0..52u8 {
                if used & (1u64 << c) == 0 {
                    rest[len] = c;
                    six[len] = five.add(ecard(c));
                    len += 1;
                }
            }
            let row = &mut codes[b * NUM_COMBOS..(b + 1) * NUM_COMBOS];
            for i in 1..len {
                let hi = rest[i];
                let hi_card = ecard(hi);
                for j in 0..i {
                    let theirs = six[j].add(hi_card).eval7();
                    let k = combo_index(rest[j], hi);
                    let code = if mine > theirs {
                        WIN
                    } else if mine == theirs {
                        TIE
                    } else {
                        LOSE
                    };
                    row[k] = code;
                    wins2[k] += (code as u32).saturating_sub(1);
                    seen[k] += 1;
                }
            }
        }
        let eq = (0..NUM_COMBOS)
            .map(|k| {
                if seen[k] > 0 {
                    wins2[k] as f64 / (2.0 * seen[k] as f64)
                } else {
                    0.5
                }
            })
            .collect();
        Boards { n, codes, eq }
    }

    /// The number of boards counted.
    pub fn len(&self) -> usize {
        self.n
    }

    pub fn is_empty(&self) -> bool {
        self.n == 0
    }

    /// LBR6's chance to win against each hand (a tie half), over the boards the hand is
    /// possible on.
    pub fn equities(&self) -> &[f64] {
        &self.eq
    }

    /// LBR6's chance to win against a range (a tie half): the linear path. 0.5 for an empty
    /// range.
    pub fn equity(&self, range: &Sparse) -> f64 {
        let (mut total, mut won) = (0.0, 0.0);
        for &(i, w) in range {
            total += w;
            won += w * self.eq[i as usize];
        }
        if total > 0.0 {
            won / total
        } else {
            0.5
        }
    }

    /// For each board in `which` (or every board): the weight of the range's hands LBR6
    /// beats, ties and that are possible at all, as `[win, tie, possible]`.
    pub fn sums(&self, range: &Sparse, which: Option<&[u32]>, out: &mut Vec<[f64; 3]>) {
        out.clear();
        let mut one = |b: usize| {
            let row = &self.codes[b * NUM_COMBOS..(b + 1) * NUM_COMBOS];
            let (mut win, mut tie, mut all) = (0.0, 0.0, 0.0);
            for &(i, w) in range {
                match row[i as usize] {
                    WIN => {
                        win += w;
                        all += w;
                    }
                    TIE => {
                        tie += w;
                        all += w;
                    }
                    LOSE => all += w,
                    _ => {}
                }
            }
            out.push([win, tie, all]);
        };
        match which {
            Some(list) => list.iter().for_each(|&b| one(b as usize)),
            None => (0..self.n).for_each(&mut one),
        }
    }
}

/// LBR6's expected chips from the pots at a showdown with two or more opponents, from each
/// opponent's board sums (`sums[j]`, as [`Boards::sums`] gives them, all over the same
/// boards) and seat (`seats[j]`). `me` is LBR6's seat.
///
/// On each board, the board's weight is the product of the opponents' possible weights (the
/// chance that board comes given their ranges, opponents independent), and a pot's share is
/// LBR6's expected part of it: the chance that no opponent who can win the pot beats it,
/// with `m` of them tying, pays `1 / (m + 1)`.
pub fn multiway_receipts(
    me: usize,
    seats: &[usize],
    sums: &[&[[f64; 3]]],
    pots: &[ValuePot],
) -> f64 {
    let k = seats.len();
    debug_assert_eq!(sums.len(), k);
    let boards = sums.first().map_or(0, |s| s.len());
    let mut num = 0.0;
    let mut den = 0.0;
    for b in 0..boards {
        let mut weight = 1.0;
        for s in sums {
            weight *= s[b][2];
        }
        if weight <= 0.0 {
            continue;
        }
        den += weight;
        for pot in pots {
            if pot.eligible & (1 << me) == 0 || pot.net == 0.0 {
                continue;
            }
            // poly[m]: the weight of "nobody eligible beats LBR6 and m of them tie".
            let mut poly = [0.0f64; 7];
            poly[0] = 1.0;
            let mut degree = 0;
            let mut other = 1.0;
            for j in 0..k {
                let [win, tie, all] = sums[j][b];
                if pot.eligible & (1 << seats[j]) != 0 {
                    for m in (0..=degree).rev() {
                        poly[m + 1] += poly[m] * tie;
                        poly[m] *= win;
                    }
                    degree += 1;
                } else {
                    other *= all;
                }
            }
            let mut share = 0.0;
            for (m, &c) in poly[..=degree].iter().enumerate() {
                share += c / (m + 1) as f64;
            }
            num += pot.net * share * other;
        }
    }
    if den > 0.0 {
        num / den
    } else {
        // No board leaves every range a hand: split each pot evenly as a last resort.
        pots.iter()
            .filter(|p| p.eligible & (1 << me) != 0)
            .map(|p| p.net / p.eligible.count_ones() as f64)
            .sum()
    }
}

/// The hands of a dense range with a positive weight, sparse.
pub fn sparse_of(weights: &[f64], out: &mut Vec<(u16, f64)>) {
    out.clear();
    for (i, &w) in weights.iter().enumerate() {
        if w > 0.0 {
            out.push((i as u16, w));
        }
    }
}

/// The two cards of a hand index (re-exported for the tests).
pub fn hand_cards(index: u16) -> [Card; 2] {
    combo_cards(index as usize)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn exact_river_codes_match_a_direct_comparison() {
        let hole = [
            nlhe::parse_card("Ah").unwrap(),
            nlhe::parse_card("Kd").unwrap(),
        ];
        let board: Vec<Card> = ["2c", "7d", "Js", "Ks", "3h"]
            .iter()
            .map(|s| nlhe::parse_card(s).unwrap())
            .collect();
        let b = Boards::exact(hole, &board);
        assert_eq!(b.len(), 1);
        let mine = eval::eval(
            &[
                hole[0], hole[1], board[0], board[1], board[2], board[3], board[4],
            ]
            .map(ecard),
        );
        let dead = card_mask(&hole) | card_mask(&board);
        for k in 0..NUM_COMBOS {
            let [a, c] = combo_cards(k);
            let code = b.codes[k];
            if dead & (1u64 << a | 1u64 << c) != 0 {
                assert_eq!(code, NONE);
                continue;
            }
            let theirs =
                eval::eval(&[a, c, board[0], board[1], board[2], board[3], board[4]].map(ecard));
            let want = match mine.cmp(&theirs) {
                std::cmp::Ordering::Greater => WIN,
                std::cmp::Ordering::Equal => TIE,
                std::cmp::Ordering::Less => LOSE,
            };
            assert_eq!(code, want);
        }
    }

    #[test]
    fn two_opponents_on_one_board_is_the_product() {
        // One board: LBR6 beats opponent A's hands with chance 0.6, ties 0.1; B 0.5 and 0.
        let sums_a = [[0.6, 0.1, 1.0]];
        let sums_b = [[0.5, 0.0, 1.0]];
        let pots = [ValuePot {
            net: 100.0,
            eligible: 0b111,
        }];
        let got = multiway_receipts(0, &[1, 2], &[&sums_a, &sums_b], &pots);
        // No one beats LBR6: (0.6 + 0.1) x 0.5; of that, a tie with A (0.1 x 0.5) pays half.
        let want = 100.0 * (0.6 * 0.5 + 0.1 * 0.5 / 2.0);
        assert!((got - want).abs() < 1e-12, "{got} {want}");
        // A side pot only B can contest with LBR6.
        let pots = [ValuePot {
            net: 40.0,
            eligible: 0b101,
        }];
        let got = multiway_receipts(0, &[1, 2], &[&sums_a, &sums_b], &pots);
        assert!((got - 20.0).abs() < 1e-12);
    }
}
