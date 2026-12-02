//! Solves spots and prints, for each, the iterations, the exploitability, the solve time and a
//! fingerprint of the answer bit for bit: two builds (or two settings that must not change the
//! play) give the same fingerprints exactly when they give the same solves.
//!
//! ```bash
//! cargo run --release -p subgame --example fingerprint -- ../data/answer_keys/spots/*.json
//! cargo run --release -p subgame --example fingerprint -- --threads 4 --repeats 5 --target 0.2 SPOTS...
//! ```
//!
//! The fingerprint is FNV-1a over the iterations, the exploitability, both values, the
//! exploitability trace and every probability of the strategy, as raw bits. Times are
//! whole solves (the solver's own `elapsed_ms`, tables and checks included), the median of
//! `--repeats` runs; the fingerprint must be the same on every run, and the program stops
//! if it isn't.

use std::path::PathBuf;

use subgame::{solve, Game, Solution, SolveConfig, Spot};

struct Fnv(u64);

impl Fnv {
    fn new() -> Fnv {
        Fnv(0xcbf2_9ce4_8422_2325)
    }
    fn eat(&mut self, x: u64) {
        for b in x.to_le_bytes() {
            self.0 = (self.0 ^ b as u64).wrapping_mul(0x100_0000_01b3);
        }
    }
}

fn fingerprint(s: &Solution) -> u64 {
    let mut h = Fnv::new();
    h.eat(s.iterations as u64);
    h.eat(s.exploitability.to_bits());
    h.eat(s.values[0].to_bits());
    h.eat(s.values[1].to_bits());
    for &(i, e) in &s.trace {
        h.eat(i as u64);
        h.eat(e.to_bits());
    }
    for node in &s.strategy.probs {
        h.eat(node.len() as u64);
        for p in node {
            h.eat(p.to_bits());
        }
    }
    h.0
}

fn main() {
    let mut threads = 4usize;
    let mut repeats = 1usize;
    let mut target = 0.2f64;
    let mut max_iterations = 10_000u32;
    let mut spots: Vec<PathBuf> = Vec::new();
    let mut args = std::env::args().skip(1);
    while let Some(a) = args.next() {
        let mut value = |name: &str| {
            args.next()
                .unwrap_or_else(|| panic!("{name} needs a value"))
        };
        match a.as_str() {
            "--threads" => threads = value("--threads").parse().expect("--threads N"),
            "--repeats" => repeats = value("--repeats").parse().expect("--repeats N"),
            "--target" => target = value("--target").parse().expect("--target PCT"),
            "--max-iterations" => {
                max_iterations = value("--max-iterations")
                    .parse()
                    .expect("--max-iterations N")
            }
            _ if a.starts_with("--") => panic!("unknown option {a}"),
            _ => spots.push(PathBuf::from(a)),
        }
    }
    assert!(!spots.is_empty(), "give spot files");
    let config = SolveConfig {
        target_exploitability: target / 100.0,
        max_iterations: Some(max_iterations),
        time_ms: None,
        threads,
        ..SolveConfig::default()
    };
    let mut all = Fnv::new();
    println!("spot\titerations\texploitability_pct\tms_median\tfingerprint");
    for path in &spots {
        let spot = Spot::load(path).unwrap_or_else(|e| panic!("{}: {e}", path.display()));
        let id = spot.id.clone();
        let game = Game::new(spot).unwrap_or_else(|e| panic!("{}: {e}", path.display()));
        let mut times = Vec::with_capacity(repeats);
        let mut first: Option<(u64, u32, f64)> = None;
        for _ in 0..repeats.max(1) {
            let s = solve(&game, &config);
            let f = fingerprint(&s);
            times.push(s.elapsed_ms);
            match first {
                None => first = Some((f, s.iterations, s.exploitability)),
                Some((g, _, _)) => assert_eq!(f, g, "{id}: a solve didn't repeat exactly"),
            }
        }
        times.sort_by(|a, b| a.total_cmp(b));
        let (f, iterations, e) = first.expect("one solve");
        all.eat(f);
        println!(
            "{id}\t{iterations}\t{:.4}\t{:.1}\t{f:016x}",
            100.0 * e,
            times[times.len() / 2]
        );
    }
    println!("all\t\t\t\t{:016x}", all.0);
}
