//! Do two training runs with the same seed stay paired when the algorithm changes?
//! `docs/research/EVALUATION.md`, "Matched seeds". A measurement, not part of the solver.
//!
//! ```text
//! cargo run --release -p cfr --example crn -- 1 100 1000000   # seeds 1 to 100, 1M iterations
//! ```
//!
//! A small external-sampling MCCFR on two-player Leduc, written here so that its random
//! numbers can be drawn two ways:
//!
//! - `sequential`: one stream for the whole run, as the `cfr` crate draws them (chance and the
//!   opponents' sampled actions in the order the traversal meets them). One change of
//!   strategy that alters a sampled action changes how many numbers the rest of the run
//!   draws, so every later draw moves.
//! - `keyed`: every draw is a hash of (seed, iteration, traverser, the history so far), so a
//!   node met in the same iteration by two runs gets the same number however each got there
//!   (common random numbers with streams synchronized by the history).
//!
//! Variants, each run with the same seeds:
//! - `base`: regret matching, the average of the opponents' sampled-node strategies (as the
//!   crate's external sampling keeps it).
//! - `linavg`: the same regrets, the average weighted by the iteration. Only the output
//!   changes, never a draw: the control.
//! - `rmplus`: regrets floored at zero after each update. The trajectory changes.
//! - `linear`: regret updates weighted by the iteration (Linear CFR's weighting). The
//!   trajectory changes.
//!
//! For each variant: mean and sd of exploitability over the seeds, and its correlation with
//! `base` on the same seed; `base` against `base` on seed + 1,000,000 is the independent
//! reference. Output: one line per run, then the summary.

use std::collections::HashMap;
use std::sync::atomic::{AtomicUsize, Ordering};
use std::sync::Mutex;

use cfr::{exploitability, Game, InfoKey, Node, Rng, TabularPolicy};
use toygames::Leduc;

#[derive(Clone, Copy, PartialEq, Debug)]
enum Stream {
    Sequential,
    Keyed,
}

#[derive(Clone, Copy, PartialEq, Debug)]
enum Variant {
    Base,
    LinAvg,
    RmPlus,
    Linear,
}

const VARIANTS: [Variant; 4] = [
    Variant::Base,
    Variant::LinAvg,
    Variant::RmPlus,
    Variant::Linear,
];

fn mix(mut z: u64) -> u64 {
    z = z.wrapping_add(0x9E37_79B9_7F4A_7C15);
    z = (z ^ (z >> 30)).wrapping_mul(0xBF58_476D_1CE4_E5B9);
    z = (z ^ (z >> 27)).wrapping_mul(0x94D0_49BB_1331_11EB);
    z ^ (z >> 31)
}

struct Entry {
    player: usize,
    regret: Vec<f64>,
    sum: Vec<f64>,
}

struct Run<'g> {
    game: &'g Leduc,
    variant: Variant,
    stream: Stream,
    seed: u64,
    rng: Rng,
    table: HashMap<InfoKey, Entry>,
    t: u64,
}

impl<'g> Run<'g> {
    fn uniform(&mut self, player: usize, history: u64) -> f64 {
        match self.stream {
            Stream::Sequential => self.rng.next_f64(),
            Stream::Keyed => {
                let k = mix(mix(mix(self.seed) ^ self.t) ^ (player as u64)) ^ history;
                (mix(k) >> 11) as f64 * (1.0 / (1u64 << 53) as f64)
            }
        }
    }

    fn pick(x: f64, probs: &[f64]) -> usize {
        let mut x = x;
        for (i, &p) in probs.iter().enumerate() {
            if x < p {
                return i;
            }
            x -= p;
        }
        probs
            .iter()
            .rposition(|&p| p > 0.0)
            .unwrap_or(probs.len() - 1)
    }

    fn walk(&mut self, s: &<Leduc as Game>::State, player: usize, history: u64) -> f64 {
        let game = self.game;
        match game.node(s) {
            Node::Terminal => game.utility(s, player),
            Node::Chance => {
                let mut out = Vec::new();
                game.chance_outcomes(s, &mut out);
                let probs: Vec<f64> = out.iter().map(|o| o.1).collect();
                let i = Self::pick(self.uniform(player, history), &probs);
                let a = out[i].0;
                let mut c = s.clone();
                game.apply(&mut c, a);
                self.walk(&c, player, mix(history ^ (a as u64 + 1)))
            }
            Node::Player(q) => {
                let mut actions = Vec::new();
                game.legal_actions(s, &mut actions);
                let n = actions.len();
                let key = game.info_key(s);
                let e = self.table.entry(key).or_insert_with(|| Entry {
                    player: q,
                    regret: vec![0.0; n],
                    sum: vec![0.0; n],
                });
                let mut probs = vec![0.0; n];
                cfr::policy::regret_matching(&e.regret, &mut probs);
                if q == player {
                    let mut values = vec![0.0; n];
                    let mut v = 0.0;
                    for i in 0..n {
                        let mut c = s.clone();
                        game.apply(&mut c, actions[i]);
                        values[i] = self.walk(&c, player, mix(history ^ (actions[i] as u64 + 1)));
                        v += probs[i] * values[i];
                    }
                    let w = if self.variant == Variant::Linear {
                        self.t as f64
                    } else {
                        1.0
                    };
                    let e = self.table.get_mut(&key).unwrap();
                    for i in 0..n {
                        e.regret[i] += w * (values[i] - v);
                        if self.variant == Variant::RmPlus && e.regret[i] < 0.0 {
                            e.regret[i] = 0.0;
                        }
                    }
                    v
                } else {
                    let w = if self.variant == Variant::LinAvg {
                        self.t as f64
                    } else {
                        1.0
                    };
                    for i in 0..n {
                        e.sum[i] += w * probs[i];
                    }
                    let i = Self::pick(self.uniform(player, history), &probs);
                    let mut c = s.clone();
                    game.apply(&mut c, actions[i]);
                    self.walk(&c, player, mix(history ^ (actions[i] as u64 + 1)))
                }
            }
        }
    }

    fn train(game: &'g Leduc, variant: Variant, stream: Stream, seed: u64, iters: u64) -> f64 {
        let mut run = Run {
            game,
            variant,
            stream,
            seed,
            rng: Rng::new(seed),
            table: HashMap::new(),
            t: 0,
        };
        let root = game.root();
        for t in 1..=iters {
            run.t = t;
            for p in 0..game.num_players() {
                run.walk(&root, p, 0);
            }
        }
        let mut pol = TabularPolicy::new();
        for (&key, e) in &run.table {
            let total: f64 = e.sum.iter().sum();
            let probs: Vec<f64> = if total > 0.0 {
                e.sum.iter().map(|x| x / total).collect()
            } else {
                vec![1.0 / e.sum.len() as f64; e.sum.len()]
            };
            pol.insert(key, e.player, &probs);
        }
        exploitability(game, &pol)
    }
}

fn mean_sd(x: &[f64]) -> (f64, f64) {
    let n = x.len() as f64;
    let m = x.iter().sum::<f64>() / n;
    let v = x.iter().map(|a| (a - m).powi(2)).sum::<f64>() / (n - 1.0);
    (m, v.sqrt())
}

fn corr(x: &[f64], y: &[f64]) -> f64 {
    let (mx, sx) = mean_sd(x);
    let (my, sy) = mean_sd(y);
    let n = x.len() as f64;
    x.iter()
        .zip(y)
        .map(|(a, b)| (a - mx) * (b - my))
        .sum::<f64>()
        / ((n - 1.0) * sx * sy)
}

fn main() {
    let args: Vec<u64> = std::env::args()
        .skip(1)
        .map(|a| a.parse().unwrap())
        .collect();
    let (first, last, iters) = match args.as_slice() {
        [a, b, c] => (*a, *b, *c),
        _ => (1, 100, 1_000_000),
    };
    let game = Leduc::new(2);
    let seeds: Vec<u64> = (first..=last).collect();
    // Jobs: (seed index, stream, variant index or 4 for base on the other seed).
    let mut jobs = Vec::new();
    for i in 0..seeds.len() {
        for stream in [Stream::Sequential, Stream::Keyed] {
            for v in 0..5 {
                jobs.push((i, stream, v));
            }
        }
    }
    let results = Mutex::new(HashMap::new());
    let next = AtomicUsize::new(0);
    let cores = std::thread::available_parallelism().map_or(1, |c| c.get());
    std::thread::scope(|scope| {
        for _ in 0..cores {
            scope.spawn(|| loop {
                let j = next.fetch_add(1, Ordering::Relaxed);
                if j >= jobs.len() {
                    break;
                }
                let (i, stream, v) = jobs[j];
                let (variant, seed) = if v < 4 {
                    (VARIANTS[v], seeds[i])
                } else {
                    (Variant::Base, seeds[i] + 1_000_000)
                };
                let e = Run::train(&game, variant, stream, seed, iters);
                println!(
                    "seed {} {:?} {:?} {}: exploitability {:.6e}",
                    seeds[i],
                    stream,
                    variant,
                    if v < 4 { "same" } else { "other" },
                    e
                );
                results.lock().unwrap().insert((i, stream as u8, v), e);
            });
        }
    });
    let r = results.into_inner().unwrap();
    println!("\nLeduc, {iters} iterations, seeds {first} to {last}, one thread a run\n");
    println!("| Streams | Variant | Mean | sd | Corr. with base, same seed | sd of the paired difference | sd if unpaired |");
    println!("|---|---|---:|---:|---:|---:|---:|");
    for stream in [Stream::Sequential, Stream::Keyed] {
        let get =
            |v: usize| -> Vec<f64> { (0..seeds.len()).map(|i| r[&(i, stream as u8, v)]).collect() };
        let base = get(0);
        for v in 1..5 {
            let x = get(v);
            let (m, sd) = mean_sd(&x);
            let d: Vec<f64> = x.iter().zip(&base).map(|(a, b)| a - b).collect();
            let (_, sdd) = mean_sd(&d);
            let (_, sdb) = mean_sd(&base);
            let name = if v < 4 {
                format!("{:?}", VARIANTS[v])
            } else {
                "Base, other seed".to_string()
            };
            println!(
                "| {:?} | {} | {:.4e} | {:.3e} | {:+.3} | {:.3e} | {:.3e} |",
                stream,
                name,
                m,
                sd,
                corr(&x, &base),
                sdd,
                (sd * sd + sdb * sdb).sqrt()
            );
        }
        let (m, sd) = mean_sd(&base);
        println!("| {:?} | Base | {:.4e} | {:.3e} | | | |", stream, m, sd);
    }
}
