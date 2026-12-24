//! B0's card simulation, number for number.
//!
//! B0 is the project's old rule engine, in Python (`app/poker`), and frozen. Nearly all its time goes
//! into one function, `_equity_cached` in `app/poker/equity.py`: how often a hand wins against random
//! hands or a range, from a fixed number of random boards. Its random numbers start from its question,
//! so the same question always gets the same answer. This is that function again with the same random
//! numbers in the same order, so the answers are the same to the last digit and B0 plays the same
//! moves, only faster. `tools/exam/b0.py` puts it in its place, and its tests compare the two.

use std::cmp::Ordering;

use eval::{Card, Hand};

/// Python's `random.Random(seed)`: the Mersenne Twister, seeded and read as CPython does.
pub struct PyRandom {
    state: [u32; N],
    at: usize,
}

const N: usize = 624;
const M: usize = 397;

impl PyRandom {
    pub fn new(seed: u64) -> PyRandom {
        let words = [seed as u32, (seed >> 32) as u32];
        let key = if words[1] == 0 { &words[..1] } else { &words[..] };
        let mut s = [0u32; N];
        s[0] = 19_650_218;
        for i in 1..N {
            s[i] = 1_812_433_253u32.wrapping_mul(s[i - 1] ^ (s[i - 1] >> 30)).wrapping_add(i as u32);
        }
        let (mut i, mut j) = (1, 0);
        for _ in 0..N {
            s[i] = (s[i] ^ (s[i - 1] ^ (s[i - 1] >> 30)).wrapping_mul(1_664_525)).wrapping_add(key[j]).wrapping_add(j as u32);
            (i, j) = (i + 1, (j + 1) % key.len());
            if i == N {
                s[0] = s[N - 1];
                i = 1;
            }
        }
        for _ in 1..N {
            s[i] = (s[i] ^ (s[i - 1] ^ (s[i - 1] >> 30)).wrapping_mul(1_566_083_941)).wrapping_sub(i as u32);
            i += 1;
            if i == N {
                s[0] = s[N - 1];
                i = 1;
            }
        }
        s[0] = 0x8000_0000;
        PyRandom { state: s, at: N }
    }

    fn next(&mut self) -> u32 {
        if self.at == N {
            let s = &mut self.state;
            for k in 0..N {
                let y = (s[k] & 0x8000_0000) | (s[(k + 1) % N] & 0x7fff_ffff);
                s[k] = s[(k + M) % N] ^ (y >> 1) ^ if y & 1 == 1 { 0x9908_b0df } else { 0 };
            }
            self.at = 0;
        }
        let mut y = self.state[self.at];
        self.at += 1;
        y ^= y >> 11;
        y ^= (y << 7) & 0x9d2c_5680;
        y ^= (y << 15) & 0xefc6_0000;
        y ^ (y >> 18)
    }

    /// `randrange(n)`, for n from 1 to 2^32 - 1.
    pub fn below(&mut self, n: usize) -> usize {
        let bits = usize::BITS - n.leading_zeros();
        loop {
            let r = (self.next() >> (32 - bits)) as usize;
            if r < n {
                return r;
            }
        }
    }

    /// `sample(pool, k)`, added to `out`. `pool` is used up.
    pub fn sample(&mut self, pool: &mut [Card], k: usize, out: &mut Vec<Card>) {
        let n = pool.len();
        // CPython keeps a list when it is smaller than the set it would need instead.
        let mut set = 21;
        if k > 5 {
            set += 4usize.pow(((k * 3) as f64).log(4.0).ceil() as u32);
        }
        if n <= set {
            for i in 0..k {
                let j = self.below(n - i);
                out.push(pool[j]);
                pool[j] = pool[n - i - 1];
            }
        } else {
            let mut taken = 0u64;
            for _ in 0..k {
                let mut j = self.below(n);
                while taken >> j & 1 == 1 {
                    j = self.below(n);
                }
                taken |= 1 << j;
                out.push(pool[j]);
            }
        }
    }
}

/// A question to the simulation. `deck` is the cards nobody has seen, in Python's order; `range` the hands
/// an opponent may have, without the ones a seen card rules out (`None`: any two cards).
pub struct Question<'a> {
    pub hero: [Card; 2],
    pub board: &'a [Card],
    pub opponents: usize,
    pub range: Option<&'a [[Card; 2]]>,
    pub deck: &'a [Card],
    pub seed: u64,
    pub iterations: u64,
}

/// What Python makes its answer from: the shares of the pot won, their squares, how many boards, and
/// whether they were all there are.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Answer {
    pub total: f64,
    pub squares: f64,
    pub count: u64,
    pub exact: bool,
}

fn bit(c: Card) -> u64 {
    1 << c.index()
}

fn share(mine: eval::HandRank, theirs: eval::HandRank) -> f64 {
    match mine.cmp(&theirs) {
        Ordering::Greater => 1.0,
        Ordering::Equal => 0.5,
        Ordering::Less => 0.0,
    }
}

/// The five board cards and two more.
fn seven(board: &[Card], two: &[Card]) -> eval::HandRank {
    let mut all = [two[0]; 7];
    all[..5].copy_from_slice(board);
    all[5..].copy_from_slice(two);
    Hand::from_cards(&all).eval7()
}

pub fn answer(q: &Question<'_>) -> Answer {
    let need = 5 - q.board.len();
    if q.opponents == 1 && need == 0 {
        return river(q);
    }
    if q.opponents == 1 && need == 1 && q.range.is_some() {
        return turn(q);
    }
    let mut rng = PyRandom::new(q.seed);
    let (mut total, mut squares, mut n) = (0.0, 0.0, 0);
    let (mut board, mut others, mut drawn, mut pool) = (q.board.to_vec(), Vec::new(), Vec::new(), Vec::new());
    while n < q.iterations {
        let mut used = 0u64;
        others.clear();
        if let Some(range) = q.range {
            // Thirty tries for each opponent. Python starts the whole board again after the first one without a hand.
            let mut hand = || {
                let mut tries = (0..30).map(|_| range[rng.below(range.len())]);
                let c = tries.find(|c| used & (bit(c[0]) | bit(c[1])) == 0)?;
                used |= bit(c[0]) | bit(c[1]);
                Some(c)
            };
            while let Some(c) = (others.len() < 2 * q.opponents).then(&mut hand).flatten() {
                others.extend(c);
            }
            if others.len() < 2 * q.opponents {
                continue;
            }
        }
        pool.clear();
        pool.extend(q.deck.iter().copied().filter(|&c| used & bit(c) == 0));
        drawn.clear();
        rng.sample(&mut pool, need + if q.range.is_none() { 2 * q.opponents } else { 0 }, &mut drawn);
        board.truncate(q.board.len());
        board.extend(&drawn[..need]);
        others.extend(&drawn[need..]);
        let mine = seven(&board, &q.hero);
        let (mut best, mut ties) = (None, 0);
        for two in others.chunks(2) {
            let rank = seven(&board, two);
            best = best.max(Some(rank));
            ties += (rank == mine) as u32;
        }
        let share = match Some(mine).cmp(&best) {
            Ordering::Greater => 1.0,
            Ordering::Less => 0.0,
            Ordering::Equal => 1.0 / (ties + 1) as f64,
        };
        total += share;
        squares += share * share;
        n += 1;
    }
    Answer { total, squares, count: n, exact: false }
}

/// Every hand one opponent can have: the range, or any two of the deck.
fn hands(q: &Question<'_>) -> Vec<[Card; 2]> {
    let any = || (0..q.deck.len()).flat_map(|i| (i + 1..q.deck.len()).map(move |j| [q.deck[i], q.deck[j]])).collect();
    q.range.map_or_else(any, <[_]>::to_vec)
}

fn river(q: &Question<'_>) -> Answer {
    let (mine, hands) = (seven(q.board, &q.hero), hands(q));
    let total = hands.iter().map(|two| share(mine, seven(q.board, two))).sum();
    Answer { total, squares: 0.0, count: hands.len() as u64, exact: true }
}

fn turn(q: &Question<'_>) -> Answer {
    let hands = hands(q);
    let (mut total, mut count) = (0.0, 0);
    let mut board = [q.hero[0]; 5];
    board[..4].copy_from_slice(q.board);
    for &river in q.deck {
        board[4] = river;
        let mine = seven(&board, &q.hero);
        for two in hands.iter().filter(|two| !two.contains(&river)) {
            total += share(mine, seven(&board, two));       // halves: any order adds up to the same
            count += 1;
        }
    }
    Answer { total, squares: 0.0, count, exact: true }
}

#[cfg(test)]
mod tests {
    use super::*;

    /// Printed by CPython 3.13: `r = random.Random(seed)`, then `r.randrange(1000)` four times and
    /// `r.sample(range(47), 3)` and `r.sample(range(47), 9)`.
    #[test]
    fn the_random_numbers_are_pythons() {
        let deck: Vec<Card> = (0..47).map(|i| Card::from_index(i).unwrap()).collect();
        for (seed, four, three, nine) in SEEDS {
            let mut r = PyRandom::new(seed);
            assert_eq!([0; 4].map(|_| r.below(1000)), four);
            for want in [&three[..], &nine[..]] {
                let mut got = Vec::new();
                r.sample(&mut deck.clone(), want.len(), &mut got);
                assert_eq!(got.iter().map(|c| c.index()).collect::<Vec<_>>(), want);
            }
        }
    }

    const SEEDS: [(u64, [usize; 4], [u8; 3], [u8; 9]); 5] = [
        (0, [864, 394, 776, 911], [26, 2, 16], [32, 31, 25, 19, 30, 22, 37, 13, 46]),
        (5, [637, 261, 759, 367], [44, 41, 33], [1, 29, 15, 41, 3, 10, 7, 23, 30]),
        (4294967295, [650, 634, 208, 220], [38, 33, 18], [38, 21, 24, 43, 17, 22, 31, 26, 4]),
        (4294967296, [115, 359, 427, 957], [1, 39, 21], [34, 28, 0, 8, 4, 27, 32, 20, 21]),
        (123456789012345, [690, 225, 299, 420], [14, 33, 7], [39, 43, 12, 29, 8, 17, 37, 18, 14]),
    ];
}
