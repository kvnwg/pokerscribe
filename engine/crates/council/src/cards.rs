//! What a hand is worth, in the few ways the models look at it.

use std::borrow::Cow;
use std::cell::RefCell;
use std::collections::HashMap;
use std::sync::{Arc, OnceLock};

use eval::{Category, Hand};
use nlhe::Card;

/// Two-card hands.
pub const HANDS: usize = 1326;
/// Starting hands that differ (pairs, suited, offsuit).
pub const STARTS: usize = 169;

/// The bit of every card of `cards`.
pub fn mask(cards: &[Card]) -> u64 {
    cards.iter().fold(0, |m, &c| m | 1 << c)
}

fn rank(c: Card) -> usize {
    (c / 4) as usize
}

pub(crate) fn evaluated(hole: [Card; 2], board: &[Card]) -> eval::HandRank {
    let cards = hole.iter().chain(board);
    let add = |h: Hand, &c: &Card| h.add(eval::Card::from_index(c).expect("a card"));
    cards.fold(Hand::new(), add).eval()
}

/// Every two-card hand and its place before the flop.
pub struct Starts {
    pub hands: Vec<[Card; 2]>,
    /// The share of hands at least as good, by the simulator's order of starting hands.
    pub place: Vec<f64>,
    /// The same by [`looks`], an amateur's idea of a good hand.
    pub looks: Vec<f64>,
    /// Which of the [`STARTS`] it is, best first.
    pub start: Vec<u8>,
    /// The place of each of the [`STARTS`], and its place by [`looks`].
    pub places: Vec<f64>,
    pub each_looks: Vec<f64>,
    /// How many hands each of them is, and one hand that stands for it.
    pub count: Vec<f64>,
    pub stands: Vec<[Card; 2]>,
    index: Vec<u16>,
}

impl Starts {
    pub fn get() -> &'static Starts {
        static ALL: OnceLock<Starts> = OnceLock::new();
        ALL.get_or_init(Starts::new)
    }

    fn new() -> Starts {
        let mut hands = Vec::with_capacity(HANDS);
        let mut index = vec![0; 52 * 52];
        for a in 0..52 {
            for b in 0..a {
                index[a as usize * 52 + b as usize] = hands.len() as u16;
                index[b as usize * 52 + a as usize] = hands.len() as u16;
                hands.push([a, b]);
            }
        }
        let place: Vec<f64> = hands.iter().map(|&h| arena::simbots::preflop_percentile(h)).collect();
        let mut places = place.clone();
        places.sort_by(f64::total_cmp);
        places.dedup();
        assert_eq!(places.len(), STARTS);
        let start: Vec<u8> = place.iter().map(|x| places.partition_point(|y| y < x) as u8).collect();
        let points: Vec<f64> = hands.iter().map(|&h| looks(h)).collect();
        let better = |p: &f64| points.iter().filter(|q| **q >= p - 1e-9).count();
        let looks: Vec<f64> = points.iter().map(|p| better(p) as f64 / HANDS as f64).collect();
        let mut each_looks = vec![0.0; STARTS];
        start.iter().zip(&looks).for_each(|(&s, &x)| each_looks[s as usize] = x);
        let mut count = vec![0.0; STARTS];
        start.iter().for_each(|&s| count[s as usize] += 1.0);
        let stands = (0..STARTS).map(|k| hands[start.iter().position(|&s| s as usize == k).expect("a hand")]).collect();
        Starts {
            count,
            stands,
            hands,
            place,
            looks,
            start,
            places,
            each_looks,
            index,
        }
    }

    /// The number of a hand.
    pub fn at(&self, hand: [Card; 2]) -> usize {
        self.index[hand[0] as usize * 52 + hand[1] as usize] as usize
    }
}

/// An amateur's points for a starting hand: high cards, pairs, suited, connected.
fn looks(hand: [Card; 2]) -> f64 {
    let (a, b) = (rank(hand[0]) as f64 + 2.0, rank(hand[1]) as f64 + 2.0);
    let (high, low) = (a.max(b), a.min(b));
    let mut points = high + low * 0.8;
    if high == low {
        points += 12.0;
    }
    if hand[0] % 4 == hand[1] % 4 {
        points += 2.5;
    }
    if high != low && high - low <= 2.0 {
        points += 1.5;
    }
    points
}

/// A hand's draw.
pub const NO_DRAW: u8 = 0;
pub const GUTSHOT: u8 = 1;
/// Two ways to a straight or, as [`strength`] has it, four to a flush **and** on the flop three to one, even with a single card of ours: it was meant for two of ours and is five
/// times as common as a strong draw is. The learned kinds were learned with that label ([`kind`]), so it stays; [`real_draw`] has only four to a flush.
pub const STRONG_DRAW: u8 = 2;

/// Whether these ranks hold a straight (an ace counts low too).
fn straight(ranks: u16) -> bool {
    let line = (ranks << 1) | (ranks >> 12 & 1);
    line & line >> 1 & line >> 2 & line >> 3 & line >> 4 != 0
}

/// [`strength`] without the draw.
pub(crate) fn made(hand: [Card; 2], board: &[Card]) -> f64 {
    (evaluated(hand, board).value() as f64 - 1.0) / 7461.0
}

/// How strong a hand is on a board, from 0 (worst) to 1 by the evaluator's order, and its draw.
pub fn strength(hole: [Card; 2], board: &[Card]) -> (f64, u8) {
    let value = evaluated(hole, board);
    let made = (value.value() as f64 - 1.0) / 7461.0;
    let draw = if matches!(board.len(), 3 | 4) { draw(hole, board, value.category()) } else { NO_DRAW };
    (made, draw)
}

/// The draw as people mean it: strong is four to a flush with a card of ours in it, or two ways to a straight ([`crate::agent::Trial::real_draws`]).
pub fn real_draw(hole: [Card; 2], board: &[Card]) -> u8 {
    if matches!(board.len(), 3 | 4) { draw_from(4, hole, board, evaluated(hole, board).category()) } else { NO_DRAW }
}

/// The draw of `hole`, by [`real_draw`] or as [`strength`] has it.
pub(crate) fn draw_of(real: bool, hole: [Card; 2], board: &[Card]) -> u8 {
    if real { real_draw(hole, board) } else { strength(hole, board).1 }
}

fn draw(hole: [Card; 2], board: &[Card], made: Category) -> u8 {
    draw_from(if board.len() == 3 { 3 } else { 4 }, hole, board, made)
}

/// The draw, where so many to a flush (but not five) are a strong one.
fn draw_from(to_a_flush: u8, hole: [Card; 2], board: &[Card], made: Category) -> u8 {
    if made < Category::Flush {
        let mut suits = [0u8; 4];
        board.iter().chain(&hole).for_each(|c| suits[(c % 4) as usize] += 1);
        if hole.iter().any(|c| suits[(c % 4) as usize] >= to_a_flush) {
            return STRONG_DRAW;
        }
    }
    if made >= Category::Straight {
        return NO_DRAW;
    }
    let theirs = board.iter().fold(0u16, |m, &c| m | 1 << rank(c));
    let mine = hole.iter().fold(theirs, |m, &c| m | 1 << rank(c));
    let fills = |r: &u16| mine & (1 << r) == 0 && straight(mine | 1 << r) && !straight(theirs | 1 << r);
    match (0..13u16).filter(fills).count() {
        0 => NO_DRAW,
        1 => GUTSHOT,
        _ => STRONG_DRAW,
    }
}

/// What an amateur sees after the flop: 0 nothing, 1 a small pair, 2 top pair or better, 3 more.
pub fn seen_by_amateur(hole: [Card; 2], board: &[Card]) -> u8 {
    let place = 7463 - evaluated(hole, board).value() as i32; // 1 is the best hand there is
    let on_board = |r: usize| board.iter().any(|&c| rank(c) == r);
    let top = board.iter().map(|&c| rank(c)).max().expect("a board");
    let mine = [rank(hole[0]), rank(hole[1])];
    let pocket = mine[0] == mine[1];
    if place <= 3325 {
        let paired = board.iter().any(|&c| board.iter().filter(|&&d| rank(d) == rank(c)).count() >= 2);
        let helped = on_board(mine[0]) || on_board(mine[1]) || pocket;
        return if paired && !helped && place > 1609 { 0 } else { 3 };
    }
    if place > 6185 {
        return 0;
    }
    if pocket {
        return if mine[0] > top { 2 } else { 1 };
    }
    match mine.into_iter().find(|&r| on_board(r)) {
        Some(r) if r == top => 2,
        Some(_) => 1,
        None => 0,
    }
}

/// Kinds of hand after the flop, as [`kind`] sorts them.
pub const KINDS: usize = 25;

/// The kind of hand, as people see it: 0 to 8 nothing (low cards, two overcards, an ace; each with
/// no draw, a gutshot, a strong draw), 9 to 14 a weak pair, 15 to 20 top pair or better, 21 two
/// pair, 22 trips, 23 a straight or a flush, 24 a full house or more.
pub fn kind(hole: [Card; 2], board: &[Card]) -> u8 {
    let mut on_board = [0u8; 13];
    for &c in board {
        on_board[rank(c)] += 1;
    }
    let (x, y) = (rank(hole[0]), rank(hole[1]));
    let mut ranks = (0..13).rev().filter(|&r| on_board[r] > 0);
    let (top, second) = (ranks.next().expect("a board"), ranks.next().unwrap_or(0));
    let different = on_board.iter().filter(|&&n| n > 0).count();
    let category = evaluated(hole, board).category();
    if category >= Category::FullHouse {
        let theirs = different <= 2 && board.len() == 5 && x != y && on_board[x] == 0 && on_board[y] == 0;
        return if theirs { 0 } else { 24 }; // on the board alone it is nobody's
    }
    if category >= Category::Straight {
        return 23;
    }
    if category == Category::ThreeOfAKind && (x == y || on_board[x] > 0 || on_board[y] > 0) {
        return 22;
    }
    let draw = if board.len() < 5 { strength(hole, board).1 } else { NO_DRAW };
    let (high, low) = (x.max(y), x.min(y));
    let pair = if x == y {
        Some(x)
    } else {
        if on_board[x] == 1 && on_board[y] == 1 {
            return 21;
        }
        [high, low].into_iter().find(|&r| on_board[r] > 0)
    };
    draw + match pair {
        Some(r) if r > top => 18,
        Some(r) if r == top => {
            let beside = if r == x { y } else { x };
            if beside >= 8 {
                18
            } else {
                15
            }
        }
        Some(r) if r >= second => 12,
        Some(_) => 9,
        None if high == 12 => 6,
        None if low > top => 3,
        None => 0,
    }
}

/// Every hand on one board, as each kind of model looks at it.
#[derive(Clone)]
pub struct OnBoard {
    pub draw: Vec<u8>,
    /// The share of the other hands beaten.
    pub place: Vec<f32>,
    /// `place` in hundredths, and 101 for each step of `draw`: a row of the invented players' table.
    pub row: Vec<u16>,
    /// The rows there are.
    pub rows: Vec<u16>,
    pub amateur: Vec<u8>,
    pub kind: Vec<u8>,
    /// The same number for hands of the same place and kind, from 0 to `alikes - 1`.
    pub alike: Vec<u16>,
    pub alikes: usize,
    /// The board, and `draw`, `row` and `rows` with [`real_draw`], worked out when somebody asks.
    board: Vec<Card>,
    real: OnceLock<(Vec<u8>, Vec<u16>, Vec<u16>)>,
    /// Every hand's card group in the files of the players with a wrong goal ([`crate::wrong`]), and whose groups they are.
    groups: OnceLock<(usize, Vec<u8>)>,
}

/// What [`OnBoard`] says about a single hand, without the work for all the others.
#[derive(Clone, Copy, Debug, PartialEq)]
pub(crate) struct OneHand {
    pub place: f32,
    pub draw: u8,
    pub kind: u8,
    pub amateur: u8,
}

/// Boards whose hands each thread keeps in order.
const KEPT: usize = 16;

impl OneHand {
    /// To the digit what [`OnBoard::new`] has for this hand, which must not hold a card of the board.
    pub fn on(hand: [Card; 2], board: &[Card]) -> OneHand {
        thread_local!(static ORDER: RefCell<Vec<(Vec<Card>, Vec<u16>)>> = const { RefCell::new(vec![]) });
        let value = evaluated(hand, board).value();
        let place = ORDER.with_borrow_mut(|kept| {
            let at = kept.iter().position(|x| x.0 == board).unwrap_or_else(|| {
                let dead = mask(board);
                let free = Starts::get().hands.iter().filter(|h| dead & mask(*h) == 0);
                let mut order: Vec<u16> = free.map(|h| evaluated(*h, board).value()).collect();
                order.sort_unstable();
                if kept.len() >= KEPT {
                    kept.remove(0);
                }
                kept.push((board.to_vec(), order));
                kept.len() - 1
            });
            let order = &kept[at].1;
            let from = order.partition_point(|&x| x < value);
            let same = order[from..].partition_point(|&x| x == value);
            (from as f32 + 0.5 * same as f32) / order.len() as f32
        });
        OneHand { place, draw: strength(hand, board).1, kind: kind(hand, board), amateur: seen_by_amateur(hand, board) }
    }
}

/// [`OnBoard::row`] and [`OnBoard::rows`].
fn rows_of(place: &[f32], draw: &[u8]) -> (Vec<u16>, Vec<u16>) {
    let row: Vec<u16> = place.iter().zip(draw).map(|(p, &d)| (p * 100.0).round() as u16 + 101 * d as u16).collect();
    let mut rows = row.clone();
    rows.sort_unstable();
    rows.dedup();
    (row, rows)
}

impl OnBoard {
    pub fn new(board: &[Card]) -> OnBoard {
        let hands = &Starts::get().hands;
        let dead = mask(board);
        let free = |h: &[Card; 2]| dead & mask(h) == 0;
        let each = |of: &dyn Fn([Card; 2]) -> u8| -> Vec<u8> {
            hands.iter().map(|h| if free(h) { of(*h) } else { 0 }).collect()
        };
        let (mut made, mut draw) = (vec![0f32; HANDS], vec![0; HANDS]);
        let mut order = vec![];
        for (i, h) in hands.iter().enumerate().filter(|(_, h)| free(h)) {
            let (m, d) = strength(*h, board);
            (made[i], draw[i]) = (m as f32, d);
            order.push(i);
        }
        order.sort_by(|&a, &b| made[a].total_cmp(&made[b]));
        let mut place = vec![0f32; HANDS];
        let mut from = 0;
        while from < order.len() {
            let same = order[from..].iter().take_while(|&&i| made[i] == made[order[from]]).count();
            for &i in &order[from..from + same] {
                place[i] = (from as f32 + 0.5 * same as f32) / order.len() as f32;
            }
            from += same;
        }
        let (row, rows) = rows_of(&place, &draw);
        let kind = each(&|h| kind(h, board));
        let mut numbers = HashMap::new();
        let mut number = |(p, k): (&f32, &u8)| {
            let next = numbers.len() as u16;
            *numbers.entry((p.to_bits(), *k)).or_insert(next)
        };
        let alike = place.iter().zip(&kind).map(&mut number).collect();
        OnBoard {
            amateur: each(&|h| seen_by_amateur(h, board)),
            alike,
            alikes: numbers.len(),
            kind,
            draw,
            place,
            row,
            rows,
            board: board.to_vec(),
            real: OnceLock::new(),
            groups: OnceLock::new(),
        }
    }

    /// The same, kept by each thread for the last few hundred boards: it hangs on nothing but the cards, and hands that are played out again and again
    /// ([`crate::again`]) come to the same boards over and over.
    pub fn shared(board: &[Card]) -> Arc<OnBoard> {
        thread_local!(static KEPT_BOARDS: RefCell<HashMap<Vec<Card>, Arc<OnBoard>>> = RefCell::default());
        KEPT_BOARDS.with_borrow_mut(|kept| {
            if let Some(known) = kept.get(board) {
                return Arc::clone(known);
            }
            if kept.len() >= 512 {
                kept.clear();
            }
            let new = Arc::new(OnBoard::new(board));
            kept.insert(board.to_vec(), Arc::clone(&new));
            new
        })
    }

    /// Every hand's draw, its row, and the rows there are: as in `draw`, `row` and `rows`, or with [`real_draw`].
    pub fn draws(&self, real: bool) -> (&[u8], &[u16], &[u16]) {
        if !real {
            return (&self.draw, &self.row, &self.rows);
        }
        let (draw, row, rows) = self.real.get_or_init(|| {
            let dead = mask(&self.board);
            let draw: Vec<u8> = Starts::get().hands.iter().map(|h| if dead & mask(h) == 0 { real_draw(*h, &self.board) } else { NO_DRAW }).collect();
            let (row, rows) = rows_of(&self.place, &draw);
            (draw, row, rows)
        });
        (draw, row, rows)
    }

    /// The card group of every hand on this board, worked out once: `whose` says by which tables.
    pub(crate) fn groups(&self, whose: usize, make: impl Fn() -> Vec<u8>) -> Cow<'_, [u8]> {
        let (made_for, groups) = self.groups.get_or_init(|| (whose, make()));
        if *made_for == whose { Cow::Borrowed(groups) } else { Cow::Owned(make()) }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::dice::Dice;

    /// The label as it was when the learned kinds were learned, word for word. Not one of their numbers may change.
    fn as_it_was(hole: [Card; 2], board: &[Card], made: Category) -> u8 {
        if made < Category::Flush {
            let mut suits = [0u8; 4];
            let mut on_board = [0u8; 4];
            for &c in board {
                suits[(c % 4) as usize] += 1;
                on_board[(c % 4) as usize] += 1;
            }
            for c in hole {
                suits[(c % 4) as usize] += 1;
            }
            for c in hole {
                let s = (c % 4) as usize;
                if suits[s] == 4 || (suits[s] == 3 && board.len() == 3 && on_board[s] <= 2) {
                    return STRONG_DRAW;
                }
            }
        }
        if made >= Category::Straight {
            return NO_DRAW;
        }
        let theirs = board.iter().fold(0u16, |m, &c| m | 1 << rank(c));
        let mine = hole.iter().fold(theirs, |m, &c| m | 1 << rank(c));
        let fills = |r: &u16| mine & (1 << r) == 0 && straight(mine | 1 << r) && !straight(theirs | 1 << r);
        match (0..13u16).filter(fills).count() {
            0 => NO_DRAW,
            1 => GUTSHOT,
            _ => STRONG_DRAW,
        }
    }

    /// The old label stays to the bit; the real one differs from it on the flop alone, only where it says "strong" for three to a flush, and never says more.
    #[test]
    fn a_real_draw_is_four_to_a_flush_and_the_old_label_stays() {
        let mut dice = Dice::new(1_321_461);
        let mut strong = [[0; 2]; 2];
        let mut all = [0; 2];
        for n in 0..400 {
            let mut used = 0;
            let board: Vec<Card> = (0..3 + n % 2).map(|_| dice.card(&mut used)).collect();
            let on = OnBoard::new(&board);
            let (draws, rows, there) = on.draws(true);
            for (i, &h) in Starts::get().hands.iter().enumerate().filter(|(_, h)| used & mask(*h) == 0) {
                let (old, real) = (strength(h, &board).1, real_draw(h, &board));
                assert_eq!(old, as_it_was(h, &board, evaluated(h, &board).category()));
                assert_eq!((draws[i], on.draw[i]), (real, old));
                assert_eq!(rows[i] % 101, on.row[i] % 101);
                assert!(rows[i] / 101 == real as u16 && there.contains(&rows[i]));
                let most = h.iter().map(|c| board.iter().chain(&h).filter(|d| *d % 4 == c % 4).count()).max().unwrap();
                assert!(old == real || board.len() == 3 && old == STRONG_DRAW && real < old && most == 3, "{h:?} on {board:?}");
                strong[n % 2][0] += (old == STRONG_DRAW) as u32;
                strong[n % 2][1] += (real == STRONG_DRAW) as u32;
                all[n % 2] += 1;
            }
        }
        let share = |street: usize, real: usize| strong[street][real] as f64 / all[street] as f64;
        assert!((0.33..0.39).contains(&share(0, 0)) && (0.06..0.09).contains(&share(0, 1)), "{strong:?} of {all:?}");
        assert_eq!(share(1, 0), share(1, 1));
    }

    #[test]
    fn draws_that_people_would_name() {
        let cards = |x: &str| -> Vec<Card> { x.split(' ').map(|x| x.parse::<eval::Card>().expect("a card").index()).collect() };
        for (hand, board, old, real) in [
            ("As 7d", "Ks 8s 2h", STRONG_DRAW, NO_DRAW),   // one of ours, two on the flop
            ("As 7s", "Kd 8s 2h", STRONG_DRAW, NO_DRAW),   // two of ours, one on the flop
            ("As 7s", "Ks 8s 2h", STRONG_DRAW, STRONG_DRAW),
            ("As 7d", "Ks 8s 2s", STRONG_DRAW, STRONG_DRAW), // one of ours, three on the flop
            ("Jd Tc", "9h 8s 2h", STRONG_DRAW, STRONG_DRAW), // two ways to a straight
            ("Jd Th", "Kh 9h 7s", STRONG_DRAW, STRONG_DRAW), // an eight or a queen: two ways as well
            ("Jd Th", "Kh 9h 2s", STRONG_DRAW, GUTSHOT),   // one way, and three to a flush
            ("As 7s", "Ks 8d 2h 3c", NO_DRAW, NO_DRAW),
            ("As 7s", "Ks 8s 2h 3c", STRONG_DRAW, STRONG_DRAW),
        ] {
            let (h, b) = (cards(hand), cards(board));
            assert_eq!((strength([h[0], h[1]], &b).1, real_draw([h[0], h[1]], &b)), (old, real), "{hand} on {board}");
        }
    }

    /// The short way to one hand has to say what the long way says, or our practice players would become other people.
    #[test]
    fn one_hand_reads_as_it_does_among_all() {
        let mut dice = Dice::new(1_320_360);
        for n in 0..90 {
            let mut used = 0;
            let board: Vec<Card> = (0..3 + n % 3).map(|_| dice.card(&mut used)).collect();
            let all = OnBoard::new(&board);
            for (i, &h) in Starts::get().hands.iter().enumerate().filter(|(_, h)| used & mask(*h) == 0) {
                let long = OneHand { place: all.place[i], draw: all.draw[i], kind: all.kind[i], amateur: all.amateur[i] };
                assert_eq!(OneHand::on(h, &board), long);
            }
        }
    }
}
