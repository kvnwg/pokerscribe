//! N0's tabular references (docs/research/runs/n0/PREREG.md, section 3): plain external-sampling
//! MCCFR (no linear weighting, no pruning, float regrets, one thread; the "ES-MCCFR" rows of
//! this crate's README) on one game, one run a seed, with the exact exploitability of the
//! average policy at 10^4, 10^5, 10^6 and 10^7 iterations.
//!
//!     cargo run --release -p cfr --example n0_reference -- leduc3 1304101 1304102 1304103
//!
//! Games: kuhn2, kuhn3, leduc2, leduc3. Prints one line a checkpoint and seed, then the median
//! over the seeds at each checkpoint, and the uniform policy's exploitability. Timing covers
//! the solver only, not the evaluation.

use std::time::Instant;

use cfr::{exploitability, Game, Mccfr, MccfrConfig, Sampling, Solver, UniformPolicy};
use toygames::{Kuhn, Leduc};

const CHECKPOINTS: &[u64] = &[10_000, 100_000, 1_000_000, 10_000_000];

fn median(mut v: Vec<f64>) -> f64 {
    v.sort_by(|a, b| a.partial_cmp(b).unwrap());
    let n = v.len();
    if n % 2 == 1 {
        v[n / 2]
    } else {
        (v[n / 2 - 1] + v[n / 2]) / 2.0
    }
}

fn run<G: Game + Copy + Sync + 'static>(name: &str, game: G, seeds: &[u64]) {
    let t0 = Instant::now();
    let uniform = exploitability(&game, &UniformPolicy);
    println!(
        "{name}: uniform policy exploitability {uniform:.6e} (evaluated in {:.1} s)",
        t0.elapsed().as_secs_f64()
    );
    let mut table: Vec<Vec<f64>> = vec![Vec::new(); CHECKPOINTS.len()];
    for &seed in seeds {
        let mut es = Mccfr::new(game, MccfrConfig::new(Sampling::External, seed));
        let mut solve = 0.0;
        for (k, &c) in CHECKPOINTS.iter().enumerate() {
            let t = Instant::now();
            es.run(c - es.iterations());
            solve += t.elapsed().as_secs_f64();
            let t = Instant::now();
            let e = exploitability(&game, &es.average_policy());
            println!(
                "{name} seed {seed} iterations {c}: exploitability {e:.6e} | {:.0} it/s | evaluated in {:.1} s",
                es.iterations() as f64 / solve,
                t.elapsed().as_secs_f64()
            );
            table[k].push(e);
        }
    }
    for (k, &c) in CHECKPOINTS.iter().enumerate() {
        println!(
            "{name} median over {} seeds at {c}: {:.6e}",
            seeds.len(),
            median(table[k].clone())
        );
    }
}

fn main() {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let game = args
        .first()
        .expect("a game: kuhn2, kuhn3, leduc2 or leduc3");
    let seeds: Vec<u64> = args[1..]
        .iter()
        .map(|s| s.parse().expect("a seed"))
        .collect();
    assert!(!seeds.is_empty(), "at least one seed");
    match game.as_str() {
        "kuhn2" => run(game, Kuhn::new(2), &seeds),
        "kuhn3" => run(game, Kuhn::new(3), &seeds),
        "leduc2" => run(game, Leduc::new(2), &seeds),
        "leduc3" => run(game, Leduc::new(3), &seeds),
        other => panic!("unknown game {other}"),
    }
}
