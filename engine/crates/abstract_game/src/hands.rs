//! A table game for the every-hand traversal (`cfr::hands`): the hands a seat could hold,
//! their buckets on the board that was dealt, their ranks, and what an ending pays them.
//!
//! The betting tree doesn't depend on the cards and an information set is a decision point
//! and a bucket already, so [`TableGame`] is a [`HandGame`] as it stands. Stacks are equal,
//! so everyone still in at a showdown has put in the same and there is one pot; an ending's
//! payoff then depends only on whether a hand beats, ties or loses to the best of the
//! others. The payoffs are [`crate::winnings`]' to the chip, the rake and the odd chips of a
//! split included.
//!
//! **Buckets of every hand at once.** Asking the bucket tables for each of up to 990 hands on
//! three streets costs more than the rest of a traversal. [`BoardRows`] holds the answers for
//! every board up to a renaming of the suits: 152,646 rows of 1,326 numbers, 405 MB, made in a
//! few seconds from the tables and shared by all threads. Without it
//! ([`TableGame::with_board_rows`] not called) the tables are asked hand by hand: the same
//! run, slower.

use std::collections::HashMap;
use std::hash::{BuildHasherDefault, Hasher};
use std::sync::atomic::{AtomicUsize, Ordering};

use cfr::{draw_hands, After, HandGame, Payoff, Point, Rng};
use nlhe::{Card, HandRanker, Street, MAX_PLAYERS};

use crate::bucket::Bucketer;
use crate::goal::Goal;
use crate::ranker::EvalRanker;
use crate::table_game::{TableGame, TableNext};
use crate::Ending;

/// Two-card hands.
const HANDS: usize = 1326;
/// Hands one seat can hold when everybody else's cards and the board are out: 990 with two
/// players.
const MOST_HANDS: usize = 990;
/// In a row, a hand that shares a card with the board.
const BLOCKED: u16 = u16::MAX;

/// The number of a hand, 0 to 1,325, `a` and `b` in either order.
#[inline]
fn hand_id(a: Card, b: Card) -> usize {
    let (lo, hi) = (a.min(b) as usize, a.max(b) as usize);
    hi * (hi - 1) / 2 + lo
}

/// Every hand, by its number.
fn all_hands() -> impl Iterator<Item = [Card; 2]> {
    (1..52).flat_map(|hi| (0..hi).map(move |lo| [lo, hi]))
}

/// A hash for keys that are already numbers.
#[derive(Default)]
pub struct Mix(u64);

impl Hasher for Mix {
    fn finish(&self) -> u64 {
        self.0
    }
    fn write(&mut self, _: &[u8]) {
        unreachable!("only u64 keys are hashed");
    }
    fn write_u64(&mut self, x: u64) {
        let h = x.wrapping_mul(0x9E37_79B9_7F4A_7C15);
        self.0 = h ^ h >> 32;
    }
}

/// The buckets of all hands on every board. Boards that differ by a renaming of the suits
/// share a row: the suits are sorted by the cards the board has in them, and a hand is
/// renamed the same way before it is looked up.
///
/// Right for tables that don't tell suits apart and don't look at the order of a board's
/// cards beyond what street it is, as the abstraction crate's don't.
pub struct BoardRows {
    /// For the flop, turn and river: a renamed board's row.
    boards: [HashMap<u64, u32, BuildHasherDefault<Mix>>; 3],
    rows: [Vec<u16>; 3],
    preflop: Vec<u16>,
    /// For each renaming of the suits, each hand's new number.
    renamed: Vec<[u16; HANDS]>,
}

/// The board with its suits renamed (as a number) and the renaming: old suit to new.
#[inline]
fn rename(board: &[Card]) -> (u64, [u8; 4]) {
    let mut cards = [0u64; 4];
    for &c in board {
        cards[(c & 3) as usize] |= 1 << (c >> 2);
    }
    let mut order = [0usize, 1, 2, 3];
    for i in 1..4 {
        let mut j = i;
        while j > 0 && cards[order[j - 1]] < cards[order[j]] {
            order.swap(j - 1, j);
            j -= 1;
        }
    }
    let mut to = [0; 4];
    let mut key = 0;
    for (new, &old) in order.iter().enumerate() {
        to[old] = new as u8;
        key = key << 13 | cards[old];
    }
    (key, to)
}

fn renaming_id(to: [u8; 4]) -> usize {
    to[0] as usize | (to[1] as usize) << 2 | (to[2] as usize) << 4 | (to[3] as usize) << 6
}

#[inline]
fn renamed_card(c: Card, to: [u8; 4]) -> Card {
    c & !3 | to[(c & 3) as usize]
}

fn small(bucket: u64) -> u16 {
    assert!(
        bucket < cfr::hands::MAX_BUCKETS as u64,
        "the every-hand traversal takes at most {} buckets a street, and a hand is in bucket \
         {bucket}",
        cfr::hands::MAX_BUCKETS
    );
    bucket as u16
}

/// Calls `f` for every set of `k` cards, in order.
fn for_each_board(k: usize, mut f: impl FnMut(&[Card])) {
    let mut cards: Vec<Card> = (0..k as Card).collect();
    loop {
        f(&cards);
        let Some(i) = (0..k).rev().find(|&i| cards[i] < (52 - k + i) as Card) else {
            return;
        };
        cards[i] += 1;
        for j in i + 1..k {
            cards[j] = cards[j - 1] + 1;
        }
    }
}

impl BoardRows {
    /// Asks `buckets` about every hand on every board, on `threads` threads.
    pub fn build<B: Bucketer + Sync>(buckets: &B, threads: usize) -> BoardRows {
        let mut boards: [HashMap<_, _, _>; 3] = Default::default();
        let mut rows: [Vec<u16>; 3] = Default::default();
        for (s, k) in [3, 4, 5].into_iter().enumerate() {
            let mut list: Vec<Vec<Card>> = Vec::new();
            let map = &mut boards[s];
            for_each_board(k, |board| {
                let (key, to) = rename(board);
                map.entry(key).or_insert_with(|| {
                    list.push(board.iter().map(|&c| renamed_card(c, to)).collect());
                    list.len() as u32 - 1
                });
            });
            rows[s] = vec![BLOCKED; list.len() * HANDS];
            let (list, next) = (&list, AtomicUsize::new(0));
            // Which thread fills which row doesn't matter: a row is its board's alone.
            let mut free: Vec<Option<&mut [u16]>> =
                rows[s].chunks_mut(HANDS * 64).map(Some).collect();
            let free = std::sync::Mutex::new(&mut free);
            std::thread::scope(|scope| {
                for _ in 0..threads.max(1) {
                    scope.spawn(|| loop {
                        let part = next.fetch_add(1, Ordering::Relaxed);
                        let out = {
                            let mut free = free.lock().expect("no thread panics holding it");
                            match free.get_mut(part) {
                                Some(out) => out.take().expect("a part is taken once"),
                                None => break,
                            }
                        };
                        for (row, board) in out.chunks_mut(HANDS).zip(&list[part * 64..]) {
                            for (b, hand) in row.iter_mut().zip(all_hands()) {
                                if !board.contains(&hand[0]) && !board.contains(&hand[1]) {
                                    *b = small(buckets.bucket(hand, board));
                                }
                            }
                        }
                    });
                }
            });
        }
        let mut renamed = vec![[0u16; HANDS]; 256];
        for (id, hands) in renamed.iter_mut().enumerate() {
            let to = [0, 2, 4, 6].map(|shift| (id >> shift & 3) as u8);
            if to.iter().fold(0, |seen, s| seen | 1 << s) == 0b1111 {
                for (x, [a, b]) in hands.iter_mut().zip(all_hands()) {
                    *x = hand_id(renamed_card(a, to), renamed_card(b, to)) as u16;
                }
            }
        }
        BoardRows {
            boards,
            rows,
            preflop: all_hands().map(|h| small(buckets.bucket(h, &[]))).collect(),
            renamed,
        }
    }

    /// Bytes the rows take.
    pub fn bytes(&self) -> usize {
        2 * self.rows.iter().map(Vec::len).sum::<usize>()
            + self.renamed.len() * std::mem::size_of::<[u16; HANDS]>()
            + 2 * self.preflop.len()
    }

    /// The boards told apart on the flop, turn and river.
    pub fn boards(&self) -> [usize; 3] {
        [0, 1, 2].map(|s| self.boards[s].len())
    }

    /// Calls `f` with a way to look hands up on `board` by their number.
    #[inline]
    fn on(&self, board: &[Card]) -> impl Fn(usize) -> u16 + '_ {
        let (row, renamed): (&[u16], Option<&[u16; HANDS]>) = if board.is_empty() {
            (&self.preflop, None)
        } else {
            let (key, to) = rename(board);
            let s = board.len() - 3;
            let at = self.boards[s][&key] as usize * HANDS;
            (
                &self.rows[s][at..at + HANDS],
                Some(&self.renamed[renaming_id(to)]),
            )
        };
        move |hand| match renamed {
            None => row[hand],
            Some(new) => row[new[hand] as usize],
        }
    }

    /// The bucket of `hole` on `board` (0, 3, 4 or 5 cards), as the tables give it.
    pub fn bucket(&self, hole: [Card; 2], board: &[Card]) -> u64 {
        self.on(board)(hand_id(hole[0], hole[1])) as u64
    }

    /// The buckets of many hands on one board, each with its lower card first or not: the board is looked up once.
    pub fn buckets(&self, hands: impl Iterator<Item = [Card; 2]>, board: &[Card], mut take: impl FnMut(usize, u64)) {
        let at = self.on(board);
        hands.enumerate().for_each(|(i, h)| take(i, at(hand_id(h[0], h[1])) as u64));
    }
}

/// The cards of one traversal: everybody's but the traversing seat's.
pub struct HandDeal {
    /// By seat; the traversing seat's is not used.
    pub hole: Vec<[Card; 2]>,
    pub board: [Card; 5],
    /// The hands left for the traversing seat, each with its lower card first.
    pub hands: Vec<[Card; 2]>,
    ids: Vec<u16>,
    /// The others' ranks by seat, 0 until a showdown asks.
    ranks: Vec<u32>,
}

impl Default for HandDeal {
    fn default() -> HandDeal {
        HandDeal {
            hole: Vec::with_capacity(MAX_PLAYERS),
            board: [0; 5],
            hands: Vec::with_capacity(MOST_HANDS),
            ids: Vec::with_capacity(MOST_HANDS),
            ranks: Vec::with_capacity(MAX_PLAYERS),
        }
    }
}

fn rank(hole: [Card; 2], board: &[Card; 5]) -> u32 {
    let [a, b, c, d, e] = *board;
    EvalRanker.rank7(&[hole[0], hole[1], a, b, c, d, e])
}

/// What `ending` pays seat `player`, whose hand is compared with the best rank among the
/// others still in, in big blinds or as `goal` feels about them.
fn payoff(
    ending: &Ending,
    goal: Option<&Goal>,
    seats: usize,
    player: usize,
    mut rank_of: impl FnMut(usize) -> u32,
) -> Payoff {
    let mine = ending.committed[player];
    let pot = ending.committed[..seats].iter().sum::<u32>() - ending.rake;
    let bb = |won: u32| {
        let won = (won as f64 - mine as f64) / 100.0;
        goal.map_or(won, |goal| goal.feels(won, ending.way(player))) as f32
    };
    let me = 1u8 << player;
    if ending.contenders & me == 0 {
        return Payoff::Same(bb(0));
    }
    if ending.contenders == me {
        return Payoff::Same(bb(pot));
    }
    let (mut best, mut tied) = (0, 0);
    // A split's odd chips go to its first seat clockwise from the button (seat 0, so last).
    let mut first = true;
    for k in 1..=seats {
        let q = k % seats;
        if q == player || ending.contenders >> q & 1 == 0 {
            continue;
        }
        debug_assert_eq!(ending.committed[q], mine, "one pot: stacks are equal");
        let rank = rank_of(q);
        let before = q != 0 && (player == 0 || q < player);
        if tied == 0 || rank > best {
            (best, tied, first) = (rank, 1, !before);
        } else if rank == best {
            tied += 1;
            first &= !before;
        }
    }
    let ways = tied + 1;
    Payoff::Showdown {
        best,
        win: bb(pot),
        tie: bb(pot / ways + if first { pot % ways } else { 0 }),
        lose: bb(0),
    }
}

impl<B: Bucketer + Sync> HandGame for TableGame<B> {
    type Deal = HandDeal;

    fn buckets(&self, round: usize) -> usize {
        self.buckets()[round] as usize
    }

    fn first(&self) -> u32 {
        0
    }

    #[inline]
    fn point(&self, id: u32) -> Point {
        let node = self.tree().node(id);
        Point {
            group: self.group_of(id),
            seat: node.player,
            round: node.street.index() as u8,
            actions: node.num_actions() as u8,
        }
    }

    #[inline]
    fn after(&self, id: u32, action: usize) -> After {
        match self.tree().next(id, action) {
            TableNext::Node(id) => After::Point(id),
            TableNext::End(ending) => After::End(ending),
        }
    }

    fn deal_others(&self, deal: &mut HandDeal, player: usize, rng: &mut Rng) -> usize {
        let mut out = 0u64;
        let mut draw = || loop {
            let card = rng.below(52) as Card;
            if out >> card & 1 == 0 {
                out |= 1 << card;
                break card;
            }
        };
        deal.hole.clear();
        for seat in 0..self.players() {
            deal.hole.push(if seat == player {
                [Card::MAX; 2]
            } else {
                [draw(), draw()]
            });
        }
        deal.board = [(); 5].map(|()| draw());
        deal.ranks.clear();
        deal.ranks.resize(self.players(), 0);
        deal.hands.clear();
        deal.ids.clear();
        let mut left = [0 as Card; 52];
        let mut n = 0;
        for card in 0..52 {
            if out >> card & 1 == 0 {
                left[n] = card;
                n += 1;
            }
        }
        for (i, &hi) in left[..n].iter().enumerate() {
            for &lo in &left[..i] {
                deal.hands.push([lo, hi]);
                deal.ids.push(hand_id(lo, hi) as u16);
            }
        }
        deal.hands.len()
    }

    fn keep_hands(&self, deal: &mut HandDeal, hands: usize, keep: usize, rng: &mut Rng) {
        draw_hands(hands, keep, rng, |i, j| {
            deal.hands.swap(i, j);
            deal.ids.swap(i, j);
        });
        deal.hands.truncate(keep);
        deal.ids.truncate(keep);
    }

    fn hand_buckets(&self, deal: &HandDeal, round: usize, out: &mut [u16]) {
        let board = &deal.board[..Street::ALL[round].board_len()];
        match self.board_rows() {
            Some(rows) => {
                let bucket = rows.on(board);
                for (b, &id) in out.iter_mut().zip(&deal.ids) {
                    *b = bucket(id as usize);
                }
            }
            None => {
                for (b, &hand) in out.iter_mut().zip(&deal.hands) {
                    *b = small(self.bucketer().bucket(hand, board));
                }
            }
        }
    }

    fn other_bucket(&self, deal: &HandDeal, seat: usize, round: usize) -> usize {
        let board = &deal.board[..Street::ALL[round].board_len()];
        match self.board_rows() {
            Some(rows) => rows.bucket(deal.hole[seat], board) as usize,
            None => self.bucketer().bucket(deal.hole[seat], board) as usize,
        }
    }

    fn hand_ranks(&self, deal: &HandDeal, out: &mut [u32]) {
        for (r, &hand) in out.iter_mut().zip(&deal.hands) {
            *r = rank(hand, &deal.board);
        }
    }

    fn slip(&self) -> f64 {
        self.goal().map_or(0.0, |goal| goal.slip)
    }

    fn payoff(&self, deal: &mut HandDeal, ending: u32, player: usize) -> Payoff {
        let HandDeal {
            hole, board, ranks, ..
        } = deal;
        payoff(
            &self.tree().endings()[ending as usize],
            self.goal(),
            self.players(),
            player,
            |seat| {
                if ranks[seat] == 0 {
                    ranks[seat] = rank(hole[seat], board);
                }
                ranks[seat]
            },
        )
    }
}
