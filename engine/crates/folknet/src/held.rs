//! What a player holds, in the words a player would use: a starting hand, or what the two cards
//! make with the board ([`made`]) and what they may still make ([`draw`]).

use arena::ranker::to_eval;
use eval::{Category, Hand};
use nlhe::Card;

/// Starting hands: pairs and suited ones `low * 13 + high`, the others `high * 13 + low`.
pub const STARTS: usize = 169;
/// Kinds of made hand, [`MADE_NAMES`] in order.
pub const MADE: usize = 29;
/// Kinds of draw, [`DRAW_NAMES`] in order.
pub const DRAWS: usize = 7;
/// Kinds of hand after the flop: `made * DRAWS + draw`.
pub const KINDS: usize = MADE * DRAWS;

pub const MADE_NAMES: [&str; MADE] = [
    "nothing",
    "one card over the board",
    "two cards over the board",
    "ace high",
    "ace high, good kicker",
    "pocket pair under the board",
    "bottom pair",
    "third pair",
    "second pair",
    "second pair, good kicker",
    "top pair, weak kicker",
    "top pair, fair kicker",
    "top pair, good kicker",
    "pair over the board, to tens",
    "pair over the board, jacks up",
    "two pair",
    "top two pair",
    "trips, weak kicker",
    "trips, good kicker",
    "a set",
    "a straight",
    "the best straight",
    "a low flush",
    "a high flush",
    "the best flush",
    "a small full house",
    "a full house",
    "four of a kind or better",
    "the board's own",
];

pub const DRAW_NAMES: [&str; DRAWS] = [
    "no draw",
    "three to a flush",
    "a gutshot",
    "an open straight draw",
    "a flush draw",
    "the best flush draw",
    "a flush and a straight draw",
];

/// The number of a starting hand, 0 to 168.
pub fn start(hole: [Card; 2]) -> usize {
    let (a, b) = ((hole[0] / 4) as usize, (hole[1] / 4) as usize);
    let (high, low) = (a.max(b), a.min(b));
    if hole[0] % 4 == hole[1] % 4 {
        low * 13 + high
    } else {
        high * 13 + low
    }
}

/// The ranks of some cards as a bit set.
fn ranks(cards: &[Card]) -> u16 {
    cards.iter().fold(0, |m, &c| m | 1 << (c / 4))
}

/// The rank of the best straight's top card, if there is a straight.
fn straight(set: u16) -> Option<usize> {
    let m = (set << 1) | (set >> 12 & 1);
    let runs = m & m >> 1 & m >> 2 & m >> 3 & m >> 4;
    // Bit 0 is the low ace, so a run that starts at bit b ends at rank b + 3.
    (runs != 0).then(|| 15 - runs.leading_zeros() as usize + 3)
}

/// The top card of the best straight anybody can have on this board.
fn best_straight(board: u16) -> Option<usize> {
    let m = (board << 1) | (board >> 12 & 1);
    (0..10).rev().find(|b| (m >> b & 31).count_ones() >= 3).map(|b| b + 3)
}

/// The kind of made hand, 0 to 28.
pub fn made(hole: [Card; 2], board: &[Card]) -> usize {
    let of = |cards: &[Card]| cards.iter().fold(Hand::new(), |h, &c| h.add(to_eval(c)));
    let all = board.iter().chain(&hole).fold(Hand::new(), |h, &c| h.add(to_eval(c))).eval();
    let category = all.category();
    let (x, y) = ((hole[0] / 4) as usize, (hole[1] / 4) as usize);
    let mut on = [0u8; 13];
    board.iter().for_each(|&c| on[(c / 4) as usize] += 1);
    if category >= Category::Straight && board.len() == 5 && of(board).eval() == all {
        return 28;
    }
    match category {
        Category::FourOfAKind | Category::StraightFlush => return 27,
        Category::FullHouse => {
            let threes = (0..13).rev().find(|&r| on[r] + (x == r) as u8 + (y == r) as u8 >= 3).unwrap_or(0);
            let pair = (0..13).rev().find(|&r| on[r] >= 2).unwrap_or(0);
            return if threes >= pair { 26 } else { 25 };
        }
        Category::Flush => {
            let count = |s: u8| hole.iter().chain(board).filter(|&&c| c % 4 == s).count();
            let suit = (0..4u8).find(|&s| count(s) >= 5).unwrap_or(0);
            let Some(mine) = hole.iter().filter(|&&c| c % 4 == suit).map(|c| c / 4).max() else {
                return 28;
            };
            let above = (mine + 1..13).filter(|r| !board.contains(&(r * 4 + suit))).count();
            return match above {
                0 => 24,
                1 | 2 => 23,
                _ => 22,
            };
        }
        Category::Straight => {
            let (mine, best) = (straight(ranks(board) | ranks(&hole)), best_straight(ranks(board)));
            return if mine >= best { 21 } else { 20 };
        }
        _ => {}
    }
    if x == y && on[x] == 1 {
        return 19;
    }
    if x != y {
        for (r, kicker) in [(x, y), (y, x)] {
            if on[r] == 2 {
                return if kicker >= 8 { 18 } else { 17 };
            }
        }
    }
    let mut there = (0..13).rev().filter(|&r| on[r] > 0);
    let top = there.next().unwrap_or(0);
    let second = there.next().unwrap_or(top);
    let bottom = there.last().unwrap_or(second);
    if x == y {
        return match x {
            r if r > top && r >= 9 => 14,
            r if r > top => 13,
            r if r > second => 9,
            r if r > bottom => 7,
            _ => 5,
        };
    }
    if on[x] == 1 && on[y] == 1 {
        return if x.max(y) == top && x.min(y) == second { 16 } else { 15 };
    }
    if on[x] + on[y] == 1 {
        let (pair, kicker) = if on[x] == 1 { (x, y) } else { (y, x) };
        return match pair {
            r if r == top && kicker >= 10 => 12,
            r if r == top && kicker >= 6 => 11,
            r if r == top => 10,
            r if r == second && kicker >= 8 => 9,
            r if r == second => 8,
            r if r > bottom => 7,
            _ => 6,
        };
    }
    let (high, low) = (x.max(y), x.min(y));
    match high {
        12 if low >= 8 => 4,
        12 => 3,
        _ if low > top => 2,
        _ if high > top => 1,
        _ => 0,
    }
}

/// The kind of draw, 0 to 6; none on the river or with a flush or better already.
pub fn draw(hole: [Card; 2], board: &[Card], made: usize) -> usize {
    if board.len() >= 5 || (22..=28).contains(&made) {
        return 0;
    }
    let (mut flush, mut best, mut back) = (false, false, false);
    for s in 0..4u8 {
        let mine = hole.iter().filter(|&&c| c % 4 == s).count();
        let theirs = board.iter().filter(|&&c| c % 4 == s).count();
        if mine >= 1 && mine + theirs == 4 {
            flush = true;
            let high = hole.iter().filter(|&&c| c % 4 == s).map(|c| c / 4).max().unwrap_or(0);
            best = (high + 1..13).all(|r| board.contains(&(r * 4 + s)));
        }
        back |= board.len() == 3 && mine == 2 && theirs == 1;
    }
    let (theirs, mine) = (ranks(board), ranks(board) | ranks(&hole));
    let outs = if made >= 20 {
        0
    } else {
        let makes = |set: u16, r: usize| straight(set | 1 << r).is_some();
        (0..13).filter(|&r| mine & 1 << r == 0 && makes(mine, r) && !makes(theirs, r)).count()
    };
    match (flush, outs) {
        (true, 1..) => 6,
        (true, _) if best => 5,
        (true, _) => 4,
        (_, 2..) => 3,
        (_, 1) => 2,
        _ if back => 1,
        _ => 0,
    }
}

/// The kind of hand on a board of three cards or more.
pub fn kind(hole: [Card; 2], board: &[Card]) -> usize {
    let m = made(hole, board);
    m * DRAWS + draw(hole, board, m)
}
