//! What people look at: the kind of situation ([`cell`]) and the kind of hand ([`kind_of_hand`]).
//!
//! The learned players ([`crate::people`]) are tables over these two, and the hand-written
//! amateurs ([`crate::amateur`]) read their cards through the second. Both follow the audit of
//! 23 Dec 2026 (its X18 program), whose players showed that these are enough to foretell real
//! players better than the simulator's formula does.

use arena::ranker::to_eval;
use arena::View;
use eval::{Category, Hand};
use nlhe::{Action, Card, Street};

/// Situations before the flop and after it.
pub const PRE: usize = 62;
pub const POST: usize = 57;
/// Kinds of hand before the flop (the starting hands) and after it.
pub const STARTS: usize = 169;
pub const KINDS: usize = 25;
/// One row for every situation and kind of hand.
pub const ROWS: usize = PRE * STARTS + POST * KINDS;

/// The row of a situation and a kind of hand.
#[inline]
pub fn row(cell: usize, kind: usize) -> usize {
    if cell < PRE {
        cell * STARTS + kind
    } else {
        PRE * STARTS + (cell - PRE) * KINDS + kind
    }
}

/// The situation of the player to act: who has raised, limped or called and from where before
/// the flop; the street, the first bet or a raise, the price and the company after it.
pub fn cell(view: &View<'_>) -> usize {
    let (me, n) = (view.seat(), view.num_players());
    let owed = view.to_call() as f64;
    let price = owed / (view.pot() as f64 + owed).max(1.0);
    let step = |x: f64, cuts: &[f64]| cuts.iter().filter(|&&c| x >= c).count();
    if view.street() == Street::Preflop {
        let (mut raises, mut limps, mut callers) = (0, 0, 0);
        let (mut in_pot, mut raised) = (false, false);
        for m in view.history() {
            let mine = m.seat as usize == me;
            match m.action {
                Action::RaiseTo(_) => {
                    raises += 1;
                    callers = 0;
                    in_pot |= mine;
                    raised |= mine;
                }
                Action::Call => {
                    if raises == 0 {
                        limps += 1;
                    } else {
                        callers += 1;
                    }
                    in_pot |= mine;
                }
                _ => {}
            }
        }
        let from_button = (me + n - view.button()) % n;
        return match raises {
            0 => {
                let place = match from_button {
                    0 => 0,
                    1 => 4,
                    2 => 5,
                    r if r + 1 == n => 1,
                    r if r + 2 == n => 2,
                    _ => 3,
                };
                place * 3 + limps.min(2)
            }
            1 => {
                let size = step(view.max_bet() as f64 / view.big_blind() as f64, &[2.61, 3.61, 5.51]);
                let who = match (in_pot, from_button) {
                    (true, _) => 2,
                    (_, 1) => 0,
                    (_, 2) => 1,
                    _ => 3,
                };
                18 + size * 8 + who * 2 + callers.min(1)
            }
            2 => 50 + raised as usize * 3 + step(price, &[0.28, 0.36]),
            _ => 56 + raised as usize * 3 + step(price, &[0.25, 0.36]),
        };
    }
    let street = view.street();
    let (mut bets, mut checks, mut led) = (0, 0, false);
    for m in view.history() {
        match m.action {
            Action::RaiseTo(_) if m.street == street => bets += 1,
            Action::Check if m.street == street => checks += 1,
            Action::RaiseTo(_) => led = m.seat as usize == me,
            _ => {}
        }
    }
    let live = (0..n).filter(|&s| !view.is_folded(s)).count();
    let crowd = (live >= 3) as usize;
    let spot = match bets {
        0 => (checks + 1 >= live) as usize * 4 + led as usize * 2 + crowd,
        1 => 8 + crowd + 2 * step(price, &[0.18, 0.26, 0.32]),
        _ => 16 + step(price, &[0.22, 0.32]),
    };
    PRE + (street.index() - 1) * 19 + spot
}

/// The number of a starting hand, 0 to 168: pairs and suited hands `low * 13 + high`, the others
/// `high * 13 + low`.
pub fn start(hole: [Card; 2]) -> usize {
    let (a, b) = ((hole[0] / 4) as usize, (hole[1] / 4) as usize);
    let (high, low) = (a.max(b), a.min(b));
    if hole[0] % 4 == hole[1] % 4 {
        low * 13 + high
    } else {
        high * 13 + low
    }
}

/// 0 no draw, 1 a gutshot, 2 four to a flush or an open-ended straight (with a hole card).
pub fn draw(hole: [Card; 2], board: &[Card]) -> usize {
    if board.len() >= 5 {
        return 0;
    }
    for s in 0..4 {
        let mine = hole.iter().filter(|&&c| c % 4 == s).count();
        if mine >= 1 && mine + board.iter().filter(|&&c| c % 4 == s).count() == 4 {
            return 2;
        }
    }
    let set = |cards: &[Card]| cards.iter().fold(0u16, |m, &c| m | 1 << (c / 4));
    let straight = |m: u16| {
        let m = (m << 1) | ((m >> 12) & 1);
        m & (m >> 1) & (m >> 2) & (m >> 3) & (m >> 4) != 0
    };
    let theirs = set(board);
    let mine = theirs | set(&hole);
    if straight(mine) {
        return 0;
    }
    let outs = (0..13).filter(|r| mine & (1 << r) == 0 && straight(mine | 1 << r) && !straight(theirs | 1 << r));
    outs.count().min(2)
}

/// The kind of hand after the flop, as people see it. 0 to 8 nothing: high card low, two cards
/// over the board, or an ace, each with no draw, a gutshot or a strong draw; 9 to 14 a pair
/// below the board's top card (9 to 11 the lowest); 15 to 17 top pair with a weak kicker, 18 to
/// 20 with a good one or a pair above the board; 21 two pair, 22 three of a kind, 23 a straight
/// or a flush, 24 better.
pub fn kind_of_hand(hole: [Card; 2], board: &[Card]) -> usize {
    let hand = hole.iter().chain(board).fold(Hand::new(), |h, &c| h.add(to_eval(c)));
    let made = hand.eval().category();
    let (x, y) = ((hole[0] / 4) as usize, (hole[1] / 4) as usize);
    let mut on_board = [0u8; 13];
    board.iter().for_each(|&c| on_board[(c / 4) as usize] += 1);
    let ranks: Vec<usize> = (0..13).rev().filter(|&r| on_board[r] > 0).collect();
    if made >= Category::FullHouse {
        // A full house that is the board's alone, or its four of a kind, is nobody's.
        let boards = ranks.len() <= 2 && board.len() == 5 && x != y && on_board[x] + on_board[y] == 0;
        return if boards { 0 } else { 24 };
    }
    if made >= Category::Straight {
        return 23;
    }
    if made == Category::ThreeOfAKind && (x == y || on_board[x] + on_board[y] > 0) {
        return 22;
    }
    let (top, second) = (ranks[0], ranks.get(1).copied().unwrap_or(0));
    let pair = if x == y {
        Some(x)
    } else if on_board[x] == 1 && on_board[y] == 1 {
        return 21;
    } else {
        [x, y].into_iter().filter(|&r| on_board[r] > 0).max()
    };
    let d = draw(hole, board);
    match pair {
        Some(r) if r > top => 18 + d,
        Some(r) if r == top => (if (if r == x { y } else { x }) >= 8 { 18 } else { 15 }) + d,
        Some(r) if r >= second => 12 + d,
        Some(_) => 9 + d,
        None if x.max(y) == 12 => 6 + d,
        None if x.min(y) > top => 3 + d,
        None => d,
    }
}

/// The kind of hand on any street.
pub fn kind(hole: [Card; 2], board: &[Card]) -> usize {
    if board.is_empty() {
        start(hole)
    } else {
        kind_of_hand(hole, board)
    }
}
