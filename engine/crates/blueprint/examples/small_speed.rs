//! How long one question to a strategy file takes, as an ordinary file and in the small form
//! (`docs/research/runs/small_own_file/`):
//!
//! ```text
//! cargo run --release -p blueprint --example small_speed -- FILE.bps QUESTIONS SEED read|map
//! ```
//!
//! Random decisions that training reached, on one thread: one card group of each, then all groups of others. Prints
//! microseconds a question by street. With `map` and an empty file cache it shows what the disk costs.

use std::path::Path;
use std::time::Instant;

use blueprint::small::make::layout_of;
use blueprint::{Load, StrategyFile};

fn main() {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let [file, questions, seed, load] = &args[..] else { panic!("FILE QUESTIONS SEED read|map") };
    let (questions, seed): (usize, u64) = (questions.parse().unwrap(), seed.parse().unwrap());
    let open = StrategyFile::open(Path::new(file), Load::named(load).expect("read or map")).unwrap();
    let layout = layout_of(&open.header).unwrap();
    let mut asked = 0u64;
    let mut next = || {
        asked += 1;
        arena::mix(seed, asked)
    };
    for (street, name) in ["preflop", "flop", "turn", "river"].into_iter().enumerate() {
        for all in [false, true] {
            let (mut micros, mut found, mut sum) = (0.0, 0, 0u64);
            while found < questions {
                let decision = (next() % layout.len() as u64) as u32;
                if layout.block_street(decision) != street {
                    continue;
                }
                let group = next() % layout.block_buckets(decision);
                let started = Instant::now();
                let seen = if all {
                    open.probs.rows(&layout, decision, |x| x.iter().map(|&q| q as u64).sum::<u64>())
                } else {
                    open.probs.row(&layout, decision, group, |x| x.iter().map(|&q| q as u64).sum::<u64>())
                };
                let took = started.elapsed().as_secs_f64() * 1e6;
                // A decision that was never reached costs only its place in the index, and is left out.
                if seen > 0 {
                    (micros, found, sum) = (micros + took, found + 1, sum + seen);
                }
            }
            let what = if all { "all groups" } else { "one group" };
            println!("{{\"street\":\"{name}\",\"question\":\"{what}\",\"microseconds\":{:.2},\"questions\":{found},\"sum\":{sum}}}", micros / found as f64);
        }
    }
}
