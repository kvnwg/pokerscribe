//! Pruning on Leduc, seed by seed: the README's "Pruning" figures.
//!
//! ```text
//! cargo run --release -p cfr --example pruning                  # both parts, about 40 minutes
//! cargo run --release -p cfr --example pruning -- seeds 1 200   # one thread, seeds 1 to 200
//! cargo run --release -p cfr --example pruning -- threads 200   # 4 threads, 200 runs
//! ```
//!
//! Every run is the four-thread pruning test's (`tests/parallel.rs`): external sampling,
//! linear weighting to 400,000 in steps of 20,000, pruning from iteration 100,000 at -10,000
//! with probability 0.95, 4 million iterations.
//!
//! - `seeds`: one thread, so each run is the same every time and the seeds pair. Each seed
//!   runs without pruning, with plain pruning and with importance-weighted pruning. The
//!   seeds are spread over the cores.
//! - `threads`: the test itself (4 threads, seed 1, importance-weighted), run again and
//!   again. The threads' timing makes every run different.

use std::sync::atomic::{AtomicU64, Ordering};
use std::sync::Mutex;
use std::time::Instant;

use cfr::{expected_values, exploitability, Mccfr, MccfrConfig, Sampling, Solver};
use toygames::Leduc;

const ITERATIONS: u64 = 4_000_000;
/// Leduc's value for player 0 (OpenSpiel, CFR+ to 4e-6).
const LEDUC_VALUE: f64 = -0.085606;
const BOUND: f64 = 2.5e-2;

fn settings(seed: u64) -> MccfrConfig {
    MccfrConfig::new(Sampling::External, seed).linear(20_000, 400_000)
}

#[derive(Clone, Copy, Debug)]
struct Run {
    expl: f64,
    value: f64,
    pruned_actions: u64,
}

fn run(cfg: MccfrConfig) -> Run {
    let game = Leduc::new(2);
    let mut solver = Mccfr::new(game, cfg);
    solver.run(ITERATIONS);
    let pol = solver.average_policy();
    Run {
        expl: exploitability(&game, &pol),
        value: expected_values(&game, &pol)[0],
        pruned_actions: solver.stats().pruned_actions,
    }
}

fn mean_sd(x: &[f64]) -> (f64, f64) {
    let n = x.len() as f64;
    let mean = x.iter().sum::<f64>() / n;
    let var = x.iter().map(|v| (v - mean).powi(2)).sum::<f64>() / (n - 1.0).max(1.0);
    (mean, var.sqrt())
}

fn summary(label: &str, runs: &[Run]) {
    let e: Vec<f64> = runs.iter().map(|r| r.expl).collect();
    let (mean, sd) = mean_sd(&e);
    let max = e.iter().cloned().fold(f64::MIN, f64::max);
    let over = |b: f64| e.iter().filter(|&&x| x > b).count();
    let fewest = runs.iter().map(|r| r.pruned_actions).min().unwrap_or(0);
    let value = runs
        .iter()
        .map(|r| (r.value - LEDUC_VALUE).abs())
        .fold(0.0, f64::max);
    println!(
        "| {label} | {mean:.3e} | {sd:.2e} | {max:.3e} | {} | {} | {fewest} | {value:.4} |",
        over(BOUND),
        over(1.8e-2)
    );
}

const HEADER: &str = "| Pruning | Mean | sd | Max | Over 2.5e-2 | Over 1.8e-2 | Fewest pruned actions | Largest value gap |\n|---|---:|---:|---:|---:|---:|---:|---:|";

/// A name and what it adds to the settings.
type Mode = (&'static str, fn(MccfrConfig) -> MccfrConfig);

fn seeds(first: u64, last: u64) {
    let modes: [Mode; 3] = [
        ("None", |c| c),
        ("Plain", |c| c.pruning(100_000, -10_000.0, 0.95)),
        ("Importance-weighted", |c| {
            c.pruning(100_000, -10_000.0, 0.95).importance_weighted()
        }),
    ];
    let n = (last - first + 1) as usize;
    let results = Mutex::new(vec![[None::<Run>; 3]; n]);
    let next = AtomicU64::new(0);
    let cores = std::thread::available_parallelism().map_or(1, |c| c.get());
    let start = Instant::now();
    std::thread::scope(|scope| {
        for _ in 0..cores {
            scope.spawn(|| loop {
                let job = next.fetch_add(1, Ordering::Relaxed) as usize;
                if job >= 3 * n {
                    break;
                }
                let (i, m) = (job / 3, job % 3);
                let seed = first + i as u64;
                let r = run(modes[m].1(settings(seed)));
                println!(
                    "seed {seed} {}: exploitability {:.4e}, value {:.6}, pruned actions {} ({:.0} s)",
                    modes[m].0,
                    r.expl,
                    r.value,
                    r.pruned_actions,
                    start.elapsed().as_secs_f64()
                );
                results.lock().unwrap()[i][m] = Some(r);
            });
        }
    });
    let results: Vec<[Run; 3]> = results
        .into_inner()
        .unwrap()
        .into_iter()
        .map(|r| r.map(Option::unwrap))
        .collect();
    println!("\nLeduc, one thread, {ITERATIONS} iterations, seeds {first} to {last}:\n\n{HEADER}");
    for (m, (label, _)) in modes.iter().enumerate() {
        let runs: Vec<Run> = results.iter().map(|r| r[m]).collect();
        summary(label, &runs);
    }
    let diff: Vec<f64> = results.iter().map(|r| r[1].expl - r[2].expl).collect();
    let (d, sd) = mean_sd(&diff);
    println!(
        "\nPaired by seed, plain minus importance-weighted: {d:+.3e} ± {:.2e} (standard error)",
        sd / (n as f64).sqrt()
    );
    let over: Vec<String> = results
        .iter()
        .enumerate()
        .filter(|(_, r)| r[1].expl > BOUND)
        .map(|(i, r)| {
            format!(
                "seed {}: {:.3e} plain, {:.3e} importance-weighted",
                first + i as u64,
                r[1].expl,
                r[2].expl
            )
        })
        .collect();
    println!("Plain over the bound: {}", over.len());
    for line in over {
        println!("  {line}");
    }
}

fn threads(runs: usize) {
    let cfg = settings(1)
        .threads(4)
        .pruning(100_000, -10_000.0, 0.95)
        .importance_weighted();
    let start = Instant::now();
    let mut all = Vec::with_capacity(runs);
    for i in 0..runs {
        let r = run(cfg);
        println!(
            "run {}: exploitability {:.4e}, value {:.6}, pruned actions {} ({:.0} s)",
            i + 1,
            r.expl,
            r.value,
            r.pruned_actions,
            start.elapsed().as_secs_f64()
        );
        all.push(r);
    }
    println!("\nLeduc, 4 threads, {ITERATIONS} iterations, seed 1, {runs} runs:\n\n{HEADER}");
    summary("Importance-weighted", &all);
}

fn main() {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let num = |i: usize, default: u64| args.get(i).map_or(default, |s| s.parse().unwrap());
    match args.first().map(String::as_str) {
        None => {
            seeds(1, 200);
            threads(200);
        }
        Some("seeds") => seeds(num(1, 1), num(2, 200)),
        Some("threads") => threads(num(1, 200) as usize),
        Some(other) => panic!("seeds or threads, not {other}"),
    }
}
