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

const MAGIC: &[u8; 8] = b"PSSHARE1";
const CELLS: usize = CLASSES * CLASSES;
/// A figure for each class.
pub(crate) type Row = [f32; CLASSES];

/// The share of the pot of the player who acts first, `[first][second]` by class, at some flop starts of a file.
#[derive(Clone, Debug, Default, PartialEq)]
pub struct Shares {
    /// Decision points of the file's tree, in order.
    pub nodes: Vec<u32>,
    pub values: Vec<f32>,
}

impl Shares {
    pub fn node(&self, node: u32) -> Option<&[f32]> {
        self.nodes.binary_search(&node).ok().map(|i| &self.values[i * CELLS..][..CELLS])
    }

    pub fn save(&self, path: &Path) -> std::io::Result<()> {
        let mut out = std::io::BufWriter::new(std::fs::File::create(path)?);
        out.write_all(MAGIC)?;
        out.write_all(&(self.nodes.len() as u32).to_le_bytes())?;
        self.nodes.iter().try_for_each(|n| out.write_all(&n.to_le_bytes()))?;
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
        if bytes.len() != 12 + 4 * n * (1 + CELLS) {
            return Err(bad());
        }
        let nodes = (1..=n).map(|i| Ok(u32::from_le_bytes(word(i)?))).collect::<std::io::Result<Vec<_>>>()?;
        let values = (n + 1..n + 1 + n * CELLS).map(|i| Ok(f32::from_le_bytes(word(i)?))).collect::<std::io::Result<Vec<_>>>()?;
        nodes.is_sorted().then_some(Shares { nodes, values }).ok_or_else(bad)
    }
}

/// One board, and for each player (0 acts second, 1 first, as a deal's slots) a hand of every class.
pub(crate) struct Board {
    /// By street, player and class.
    pub buckets: [[[u64; CLASSES]; 2]; 3],
    /// How many hands of its class each hand stands for, as a share of all of them. 0: the board leaves none.
    pub ways: [Row; 2],
}

/// The ends of a flop's betting on one board: the chances of both to come there, and what the first player wins there on average over a
/// won and a lost showdown, and half the difference.
#[derive(Default)]
pub(crate) struct Ends {
    pub first: Vec<Row>,
    pub second: Vec<Row>,
    pub level: Vec<f32>,
    pub half: Vec<f32>,
}

/// The sums of some boards.
struct Sums {
    /// By node, then cell: weight x what the first player wins.
    won: Vec<f32>,
    /// By node, player and class: weight x what the first player wins x their share of the showdown.
    both: Vec<[[f64; CLASSES]; 2]>,
    /// By cell: weights, weight x share of the showdown, and x its square.
    count: Vec<[f32; 3]>,
}

impl Sums {
    fn new(nodes: usize) -> Sums {
        Sums { won: vec![0.0; nodes * CELLS], both: vec![[[0.0; CLASSES]; 2]; nodes], count: vec![[0.0; 3]; CELLS] }
    }

    fn add(mut self, other: Sums) -> Sums {
        self.won.iter_mut().zip(&other.won).for_each(|(a, b)| *a += b);
        self.both.iter_mut().flatten().flatten().zip(other.both.iter().flatten().flatten()).for_each(|(a, b)| *a += b);
        self.count.iter_mut().flatten().zip(other.count.iter().flatten()).for_each(|(a, b)| *a += b);
        self
    }
}

/// The shares at `nodes` (flop starts in pots of two), from `boards` boards.
pub fn shares<B: Bucketer + Sync>(leaves: &TableLeaves<'_, B>, nodes: &[u32], boards: u64, seed: u64, progress: impl Fn(u64) + Sync) -> Shares {
    let mut nodes = nodes.to_vec();
    nodes.sort_unstable();
    nodes.dedup();
    let mut hands = vec![vec![]; CLASSES];
    for c in (0..NUM_COMBOS).map(combo_cards) {
        hands[preflop_class(c) as usize].push(c);
    }
    let done = std::sync::atomic::AtomicU64::new(0);
    // Few big pieces: each holds sums for every node.
    let pieces = (2 * rayon::current_num_threads() as u64).min(boards.max(1));
    let sums = (0..pieces)
        .collect::<Vec<u64>>()
        .into_par_iter()
        .with_max_len(1)
        .map(|p| {
            let mut sums = Sums::new(nodes.len());
            let mut ends = Ends::default();
            for b in (p * boards / pieces)..((p + 1) * boards / pieces) {
                one(leaves, &nodes, &hands, arena::mix(seed, b), &mut ends, &mut sums);
                progress(done.fetch_add(1, std::sync::atomic::Ordering::Relaxed) + 1);
            }
            sums
        })
        .reduce(|| Sums::new(nodes.len()), Sums::add);
    let equity = &class_tables().equity;
    let mut values = vec![0f32; nodes.len() * CELLS];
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
        let (paid, pot) = leaves.paid_and_pot(nodes[n]);
        for (cell, v) in out.iter_mut().enumerate() {
            let (first, second) = (cell / CLASSES, cell % CLASSES);
            let [w, x, _] = sums.count[cell].map(f64::from);
            // A pair that no board left: its chance at the showdown.
            *v = if w > 0.0 {
                let worth = 0.5 * (slope[1][first] + slope[0][second]);
                ((f64::from(won[cell]) / w - worth * (x / w - equity[cell]) + paid) / pot) as f32
            } else {
                equity[cell] as f32
            };
        }
    }
    Shares { nodes, values }
}

fn one<B: Bucketer + Sync>(leaves: &TableLeaves<'_, B>, nodes: &[u32], hands: &[Vec<[Card; 2]>], seed: u64, ends: &mut Ends, sums: &mut Sums) {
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
    for (n, &node) in nodes.iter().enumerate() {
        ends.first.clear();
        ends.second.clear();
        ends.level.clear();
        ends.half.clear();
        leaves.ends_on(node, &board, ends);
        let out = &mut sums.won[n * CELLS..][..CELLS];
        for first in (0..CLASSES).filter(|&c| board.ways[1][c] > 0.0) {
            let (mut level, mut half) = ([0f32; CLASSES], [0f32; CLASSES]);
            for (t, second) in ends.second.iter().enumerate() {
                let come = ends.first[t][first];
                if come == 0.0 {
                    continue;
                }
                let (a, b) = (come * ends.level[t], come * ends.half[t]);
                for j in 0..CLASSES {
                    level[j] += a * second[j];
                    half[j] += b * second[j];
                }
            }
            let row = first * CLASSES;
            let (mut by_first, both) = (0f32, &mut sums.both[n]);
            for j in 0..CLASSES {
                let (w, s) = (weight[row + j], share[row + j]);
                let won = w * (level[j] + (2.0 * s - 1.0) * half[j]);
                out[row + j] += won;
                by_first += won * s;
                both[0][j] += f64::from(won * s);
            }
            both[1][first] += f64::from(by_first);
        }
    }
}
