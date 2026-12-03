//! Batched MCCFR beside plain external sampling, seed by seed: the README's figures.
//!
//! ```text
//! cargo run --release -p cfr --example batched -- kuhn2 2000000 1,64     # exploitability
//! cargo run --release -p cfr --example batched -- kuhn3 16000000 1,8,64  # NashConv
//! ```
//!
//! Every run is linear up to 100,000 iterations (plain external sampling in Pluribus's steps
//! of 100), on one thread; seeds 11 to 15 (Kuhn 3) or 1 to 5 (Kuhn 2).

use cfr::{
    exploitability, nash_conv, BatchConfig, BatchedMccfr, Mccfr, MccfrConfig, Sampling, Solver,
};
use toygames::Kuhn;

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let game = args.get(1).map_or("kuhn3", String::as_str);
    let iterations: u64 = args.get(2).map_or(16_000_000, |s| s.parse().unwrap());
    let batches: Vec<usize> = args
        .get(3)
        .map_or("1,8,64", String::as_str)
        .split(',')
        .map(|b| b.parse().unwrap())
        .collect();
    let (players, seeds) = match game {
        "kuhn2" => (2, 1..=5u64),
        "kuhn3" => (3, 11..=15u64),
        g => panic!("kuhn2 or kuhn3, not {g}"),
    };
    let measure = |policy: &cfr::TabularPolicy| {
        let g = Kuhn::new(players);
        if players == 2 {
            exploitability(&g, policy)
        } else {
            nash_conv(&g, policy)
        }
    };
    let mut rows: Vec<(String, Vec<f64>)> = Vec::new();
    for &b in &batches {
        let values = seeds
            .clone()
            .map(|seed| {
                let cfg = BatchConfig::new(seed).batch(b).linear_until(Some(100_000));
                let mut s = BatchedMccfr::new(Kuhn::new(players), cfg);
                s.run(iterations);
                measure(&s.average_policy())
            })
            .collect();
        rows.push((format!("batched, batches of {b}"), values));
    }
    let plain = seeds
        .clone()
        .map(|seed| {
            let cfg = MccfrConfig::new(Sampling::External, seed).linear(100, 100_000);
            let mut s = Mccfr::new(Kuhn::new(players), cfg);
            s.run(iterations);
            measure(&s.average_policy())
        })
        .collect();
    rows.push(("plain external sampling".into(), plain));
    println!("{game}, {iterations} iterations, seeds {seeds:?}");
    for (name, mut v) in rows {
        let shown: Vec<String> = v.iter().map(|x| format!("{x:.2e}")).collect();
        v.sort_by(f64::total_cmp);
        println!(
            "{name}: {} (median {:.2e})",
            shown.join(", "),
            v[v.len() / 2]
        );
    }
}
