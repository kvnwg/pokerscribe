//! What a flop is worth to two players who both play on by the file, hand against hand: every pair of starting hands on each board at once.
//!
//! [`crate::leaf`] deals one pair of hands and one board at a time. Here a board is drawn, then for each player one hand of every class that
//! the board leaves, and the betting is walked once for all 169 x 169 pairs. Boards are then the only luck, and most of it is taken out:
//! how often each hand wins at the showdown is known exactly ([`class_tables`]), so what the drawn boards gave it too much there is
//! corrected, by as much as winning the showdown is worth at that flop.
//!
//! For the patch's trainer ([`crate::patch`]), which reads no other way to play on than the file's own. The search reads [`crate::leaf`]'s
//! tables, whose biased ways to play on this has not.

use std::io::{Error, ErrorKind, Read, Write};
use std::path::Path;

use abstract_game::{preflop_class, Bucketer};
use eval::Hand;
use lbr::{combo_cards, NUM_COMBOS};
use nlhe::Card;
use rayon::prelude::*;

use crate::cards::eval_card;
use crate::preflop::{class_tables, CLASSES};
use crate::table_leaf::TableLeaves;

const MAGIC: &[u8; 8] = b"PSSHARE2";
const CELLS: usize = CLASSES * CLASSES;
/// A figure for each class.
pub(crate) type Row = [f32; CLASSES];

/// A flop start: a decision point of the file's tree, and how many hundredths of the pot each player still has behind. A pot after a foreign
/// raise is played by the file as one of its own, but with other chips behind: it bets the same shares of the pot, until the chips are in.
pub type At = (u32, u32);

/// The depth of a flop start, as in [`At`].
pub fn depth(behind: f64, pot: f64) -> u32 {
    (100.0 * behind / pot).round() as u32
}

/// What a player puts in or takes home, in pots, at a flop where `real` pots are behind, when it is `share` where the file has `own` behind.
#[derive(Clone, Copy)]
pub(crate) struct Behind {
    pub own: f32,
    pub real: f32,
}

impl Behind {
    /// Chips put in after the flop: the same share of the pot, and all of them where the file is all in.
    pub fn bet(self, x: f32) -> f32 {
        if x >= 0.999 * self.own {
            self.real
        } else {
            x.min(self.real)
        }
    }

    /// What a player takes home: less than nothing is a bet lost, more than the pot a bet won.
    pub fn share(self, x: f32) -> f32 {
        if x < 0.0 {
            -self.bet(-x)
        } else if x > 1.0 {
            1.0 + self.bet(x - 1.0)
        } else {
            x
        }
    }
}

/// The share of the pot of the player who acts first, `[first][second]` by class, at some flop starts of a file.
#[derive(Clone, Debug, Default, PartialEq)]
pub struct Shares {
    /// In order.
    pub starts: Vec<At>,
    pub values: Vec<f32>,
}

impl Shares {
    /// The table at this start with the nearest depth, if one is within a twentieth.
    pub fn at(&self, (node, depth): At) -> Option<&[f32]> {
        let from = self.starts.partition_point(|s| s.0 < node);
        let far = |s: &At| (f64::from(s.1.max(1)) / f64::from(depth.max(1))).ln().abs();
        let near = self.starts[from..].iter().enumerate().take_while(|s| s.1 .0 == node).min_by(|a, b| far(a.1).total_cmp(&far(b.1)))?;
        (far(near.1) < 0.05).then(|| &self.values[(from + near.0) * CELLS..][..CELLS])
    }

    pub fn save(&self, path: &Path) -> std::io::Result<()> {
        let mut out = std::io::BufWriter::new(std::fs::File::create(path)?);
        out.write_all(MAGIC)?;
        out.write_all(&(self.starts.len() as u32).to_le_bytes())?;
        self.starts.iter().flat_map(|s| [s.0, s.1]).try_for_each(|n| out.write_all(&n.to_le_bytes()))?;
        self.values.iter().try_for_each(|v| out.write_all(&v.to_le_bytes()))?;
        out.flush()
    }

    pub fn load(path: &Path) -> std::io::Result<Shares> {
        let mut bytes = Vec::new();
        std::fs::File::open(path)?.read_to_end(&mut bytes)?;
        let bad = || Error::new(ErrorKind::InvalidData, format!("{} holds no shares", path.display()));
        let word = |i: usize| bytes.get(8 + 4 * i..12 + 4 * i).map(|b| <[u8; 4]>::try_from(b).unwrap()).ok_or_else(bad);
        if bytes.get(..8) != Some(&MAGIC[..]) {
            return Err(bad());
        }
        let n = u32::from_le_bytes(word(0)?) as usize;
        if bytes.len() != 12 + 4 * n * (2 + CELLS) {
            return Err(bad());
        }
        let number = |i: usize| word(i).map(u32::from_le_bytes);
        let starts = (0..n).map(|i| Ok((number(1 + 2 * i)?, number(2 + 2 * i)?))).collect::<std::io::Result<Vec<_>>>()?;
        let values = (2 * n + 1..2 * n + 1 + n * CELLS).map(|i| Ok(f32::from_le_bytes(word(i)?))).collect::<std::io::Result<Vec<_>>>()?;
        starts.is_sorted().then_some(Shares { starts, values }).ok_or_else(bad)
    }
}

/// One board, and for each player (0 acts second, 1 first, as a deal's slots) a hand of every class.
pub(crate) struct Board {
    /// By street, player and class.
    pub buckets: [[[u64; CLASSES]; 2]; 3],
    /// How many hands of its class each hand stands for, as a share of all of them. 0: the board leaves none.
    pub ways: [Row; 2],
}

/// The ends of a flop's betting on one board: the chances to come there, and what the first player takes home there after a lost and
/// after a won showdown.
#[derive(Default)]
pub(crate) struct Ends {
    pub spots: Vec<Spot>,
    /// By end: the chance of each hand of the player who makes the last move to come there and make it.
    pub chances: Vec<Row>,
    pub lost: Vec<f32>,
    pub won: Vec<f32>,
}

/// A decision with moves that end the betting.
pub(crate) struct Spot {
    /// Whether it is the first player's.
    pub first_acts: bool,
    /// The chance of each hand of the other player to come there.
    pub other: Row,
    /// Its ends.
    pub moves: std::ops::Range<usize>,
}

/// The sums of some boards.
struct Sums {
    /// By start, then cell: weight x what the first player wins.
    won: Vec<f32>,
    /// By start, player and class: weight x what the first player wins x their share of the showdown.
    both: Vec<[[f64; CLASSES]; 2]>,
    /// By cell: weights, weight x share of the showdown, and x its square.
    count: Vec<[f32; 3]>,
}

impl Sums {
    fn new(starts: usize) -> Sums {
        Sums { won: vec![0.0; starts * CELLS], both: vec![[[0.0; CLASSES]; 2]; starts], count: vec![[0.0; 3]; CELLS] }
    }

    fn add(mut self, other: Sums) -> Sums {
        self.won.iter_mut().zip(&other.won).for_each(|(a, b)| *a += b);
        self.both.iter_mut().flatten().flatten().zip(other.both.iter().flatten().flatten()).for_each(|(a, b)| *a += b);
        self.count.iter_mut().flatten().zip(other.count.iter().flatten()).for_each(|(a, b)| *a += b);
        self
    }
}

/// The shares at `starts` (in pots of two), from `boards` boards.
pub fn shares<B: Bucketer + Sync>(leaves: &TableLeaves<'_, B>, starts: &[At], boards: u64, seed: u64, progress: impl Fn(u64) + Sync) -> Shares {
    let mut starts = starts.to_vec();
    starts.sort_unstable();
    starts.dedup();
    let mut hands = vec![vec![]; CLASSES];
    for c in (0..NUM_COMBOS).map(combo_cards) {
        hands[preflop_class(c) as usize].push(c);
    }
    let done = std::sync::atomic::AtomicU64::new(0);
    // Few big pieces: each holds sums for every start.
    let pieces = (2 * rayon::current_num_threads() as u64).min(boards.max(1));
    let sums = (0..pieces)
        .collect::<Vec<u64>>()
        .into_par_iter()
        .with_max_len(1)
        .map(|p| {
            let mut sums = Sums::new(starts.len());
            let mut ends = Ends::default();
            for b in (p * boards / pieces)..((p + 1) * boards / pieces) {
                one(leaves, &starts, &hands, arena::mix(seed, b), &mut ends, &mut sums);
                progress(done.fetch_add(1, std::sync::atomic::Ordering::Relaxed) + 1);
            }
            sums
        })
        .reduce(|| Sums::new(starts.len()), Sums::add);
    let equity = &class_tables().equity;
    let mut values = vec![0f32; starts.len() * CELLS];
    for (n, out) in values.chunks_exact_mut(CELLS).enumerate() {
        let won = &sums.won[n * CELLS..][..CELLS];
        // What a won showdown is worth to each class of each player: the slope within the cells.
        let mut slope = [[0f64; CLASSES]; 2];
        for (player, slope) in slope.iter_mut().enumerate() {
            for (class, s) in slope.iter_mut().enumerate() {
                let (mut top, mut below) = (sums.both[n][player][class], 0.0);
                for other in 0..CLASSES {
                    let cell = if player == 1 { class * CLASSES + other } else { other * CLASSES + class };
                    let [w, x, xx] = sums.count[cell].map(f64::from);
                    if w > 0.0 {
                        top -= f64::from(won[cell]) * x / w;
                        below += xx - x * x / w;
                    }
                }
                *s = if below > 0.0 { top / below } else { 0.0 };
            }
        }
        for (cell, v) in out.iter_mut().enumerate() {
            let (first, second) = (cell / CLASSES, cell % CLASSES);
            let [w, x, _] = sums.count[cell].map(f64::from);
            // A pair that no board left: its chance at the showdown.
            *v = if w > 0.0 {
                let worth = 0.5 * (slope[1][first] + slope[0][second]);
                (f64::from(won[cell]) / w - worth * (x / w - equity[cell])) as f32
            } else {
                equity[cell] as f32
            };
        }
    }
    Shares { starts, values }
}

/// One decision's ends: for each pair of hands `level` is a first player's figure times a second player's, and so is `half`.
struct Pairs {
    level: [Row; 2],
    half: [Row; 2],
}

/// The moves that end the betting at one decision share the other player's chances, so they are added up first and cost as much as one.
fn pairs(ends: &Ends, levels: &[f32], halves: &[f32], out: &mut Vec<Pairs>) {
    out.clear();
    for spot in &ends.spots {
        let (mut level, mut half) = ([0f32; CLASSES], [0f32; CLASSES]);
        for t in spot.moves.clone() {
            for ((l, h), c) in level.iter_mut().zip(&mut half).zip(&ends.chances[t]) {
                *l += c * levels[t];
                *h += c * halves[t];
            }
        }
        let by = |own: Row| if spot.first_acts { [own, spot.other] } else { [spot.other, own] };
        out.push(Pairs { level: by(level), half: by(half) });
    }
}

/// What the first player takes home for each pair of hands: `level`, and `half` more or less by the showdown. The decisions go by blocks, so that a block stays
/// in the nearest memory while all the first player's hands go over it.
#[inline(always)]
fn play_by_blocks(pairs: &[Pairs], ways: &Row, level: &mut [f32], half: &mut [f32]) {
    level.fill(0.0);
    half.fill(0.0);
    for block in pairs.chunks(16) {
        for first in (0..CLASSES).filter(|&c| ways[c] > 0.0) {
            let level: &mut Row = (&mut level[first * CLASSES..][..CLASSES]).try_into().expect("a row");
            let half: &mut Row = (&mut half[first * CLASSES..][..CLASSES]).try_into().expect("a row");
            for p in block {
                let (a, b) = (p.level[0][first], p.half[0][first]);
                if a == 0.0 && b == 0.0 {
                    continue;
                }
                for j in 0..CLASSES {
                    level[j] += a * p.level[1][j];
                    half[j] += b * p.half[1][j];
                }
            }
        }
    }
}

/// [`play_by_blocks`], eight figures at a time where the processor can: the same bits.
fn play(pairs: &[Pairs], ways: &Row, level: &mut [f32], half: &mut [f32]) {
    #[cfg(target_arch = "x86_64")]
    {
        #[target_feature(enable = "avx2")]
        fn wide(pairs: &[Pairs], ways: &Row, level: &mut [f32], half: &mut [f32]) {
            play_by_blocks(pairs, ways, level, half);
        }
        if std::arch::is_x86_feature_detected!("avx2") {
            // SAFETY: the processor has just said that it can.
            return unsafe { wide(pairs, ways, level, half) };
        }
    }
    play_by_blocks(pairs, ways, level, half);
}

fn one<B: Bucketer + Sync>(leaves: &TableLeaves<'_, B>, starts: &[At], hands: &[Vec<[Card; 2]>], seed: u64, ends: &mut Ends, sums: &mut Sums) {
    let mut rng = nlhe::Rng::new(seed);
    let mut draw = |n: usize| (rng.next_u64() % n as u64) as usize;
    let mut deck: [Card; 52] = std::array::from_fn(|i| i as Card);
    for i in 0..5 {
        let j = i + draw(52 - i);
        deck.swap(i, j);
    }
    let table = [deck[0], deck[1], deck[2], deck[3], deck[4]];
    let full = Hand::from_cards(&table.map(eval_card));
    let bucketer = leaves.blueprint_bucketer();
    let mut board = Board { buckets: [[[0; CLASSES]; 2]; 3], ways: [[0.0; CLASSES]; 2] };
    let mut held = [[[0 as Card; 2]; CLASSES]; 2];
    let mut strength = [[0u16; CLASSES]; 2];
    for player in 0..2 {
        for (class, all) in hands.iter().enumerate() {
            let left: Vec<[Card; 2]> = all.iter().copied().filter(|h| !table.contains(&h[0]) && !table.contains(&h[1])).collect();
            if left.is_empty() {
                continue;
            }
            let hand = left[draw(left.len())];
            board.ways[player][class] = left.len() as f32 / all.len() as f32;
            held[player][class] = hand;
            strength[player][class] = full.add(eval_card(hand[0])).add(eval_card(hand[1])).eval7().value();
            for (street, len) in [3, 4, 5].into_iter().enumerate() {
                board.buckets[street][player][class] = bucketer.bucket(hand, &table[..len]);
            }
        }
    }
    // Each pair's weight and the first player's share of the showdown: 1, a half or 0.
    let mut weight = vec![0f32; CELLS];
    let mut share = vec![0f32; CELLS];
    for first in 0..CLASSES {
        for second in 0..CLASSES {
            let (a, b) = (held[1][first], held[0][second]);
            if a.iter().any(|c| b.contains(c)) {
                continue;
            }
            let cell = first * CLASSES + second;
            weight[cell] = board.ways[1][first] * board.ways[0][second];
            share[cell] = match strength[1][first].cmp(&strength[0][second]) {
                std::cmp::Ordering::Greater => 1.0,
                std::cmp::Ordering::Equal => 0.5,
                std::cmp::Ordering::Less => 0.0,
            };
            let (w, s) = (weight[cell], share[cell]);
            sums.count[cell].iter_mut().zip([w, w * s, w * s * s]).for_each(|(c, x)| *c += x);
        }
    }
    let (mut levels, mut halves) = (vec![], vec![]);
    let (mut level, mut half) = (vec![0f32; CELLS], vec![0f32; CELLS]);
    let mut sides = vec![];
    for (n, &(node, depth)) in starts.iter().enumerate() {
        if n == 0 || starts[n - 1].0 != node {
            ends.spots.clear();
            ends.chances.clear();
            ends.lost.clear();
            ends.won.clear();
            leaves.ends_on(node, &board, ends);
        }
        let leaf = leaves.leaf_at(node).expect("a flop start in a pot of two");
        let behind = Behind { own: (leaf.behind / leaf.pot) as f32, real: depth as f32 / 100.0 };
        levels.clear();
        halves.clear();
        for (&lost, &won) in ends.lost.iter().zip(&ends.won) {
            let (lost, won) = (behind.share(lost), behind.share(won));
            levels.push((won + lost) / 2.0);
            halves.push((won - lost) / 2.0);
        }
        pairs(ends, &levels, &halves, &mut sides);
        play(&sides, &board.ways[1], &mut level, &mut half);
        let out = &mut sums.won[n * CELLS..][..CELLS];
        for first in (0..CLASSES).filter(|&c| board.ways[1][c] > 0.0) {
            let row = first * CLASSES;
            let (mut by_first, both) = (0f32, &mut sums.both[n]);
            for j in 0..CLASSES {
                let (w, s) = (weight[row + j], share[row + j]);
                let won = w * (level[row + j] + (2.0 * s - 1.0) * half[row + j]);
                out[row + j] += won;
                by_first += won * s;
                both[0][j] += f64::from(won * s);
            }
            both[1][first] += f64::from(by_first);
        }
    }
}
