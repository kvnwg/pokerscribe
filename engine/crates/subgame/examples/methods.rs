//! The update rules side by side (A3(b) of `docs/research/IDEAS.md`): for each spot and each
//! method, a solve to the target as the solver runs it (iterations, the solve's time, the
//! exploitability and NashConv of the strategy handed back), and with `--exact` the first
//! iteration at which the average strategy is at or under the target, checked after every
//! iteration.
//!
//! ```bash
//! cargo run --release -p subgame --example methods -- --methods dcfr,dcfr+,pcfr+,pdcfr+ \
//!     --target 0.2 --threads 4 --repeats 3 [--precision f32] ../data/answer_keys/spots/*.json
//! ```
//!
//! Output: one tab-separated line per spot and method. `ms` is the solver's own time (tables
//! and exploitability checks included), the median of `--repeats` runs. NashConv is the sum
//! of both players' best-response gains, as a share of the pot: twice the exploitability
//! here, since the game is zero-sum with two players. `fingerprint` is FNV-1a over every
//! bit of the answer, as in the `fingerprint` example of A1: the default method gives the
//! fingerprint the solver gave before the methods existed.

use std::path::PathBuf;

use subgame::{solve, Game, Method, Precision, Solution, SolveConfig, Solver, Spot};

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

/// The first iteration whose average strategy is at or under `target`, checking after
/// every iteration, up to `max`.
fn exact_iterations(
    game: &Game,
    method: Method,
    precision: Precision,
    target: f64,
    max: u32,
    threads: usize,
) -> Option<u32> {
    match precision {
        Precision::F64 => exact_stored::<f64>(game, method, target, max, threads),
        Precision::F32 => exact_stored::<f32>(game, method, target, max, threads),
    }
}

fn exact_stored<F: subgame::cfr::Store>(
    game: &Game,
    method: Method,
    target: f64,
    max: u32,
    threads: usize,
) -> Option<u32> {
    let run = || {
        let mut solver = Solver::<F>::stored(game, method);
        solver.parallel = threads > 1 && game.is_turn();
        for _ in 0..max {
            solver.iterate();
            if solver.exploitability() <= target {
                return Some(solver.iterations);
            }
        }
        None
    };
    if threads > 1 && game.is_turn() {
        rayon::ThreadPoolBuilder::new()
            .num_threads(threads)
            .build()
            .expect("a thread pool")
            .install(run)
    } else {
        run()
    }
}

fn main() {
    let mut threads = 4usize;
    let mut repeats = 1usize;
    let mut target = 0.2f64;
    let mut max_iterations = 10_000u32;
    let mut exact = false;
    let mut precision = Precision::F64;
    let mut methods: Vec<(String, Method)> = vec![("dcfr".into(), Method::DCFR)];
    let mut spots: Vec<PathBuf> = Vec::new();
    let mut args = std::env::args().skip(1);
    while let Some(a) = args.next() {
        let mut value = |name: &str| args.next().unwrap_or_else(|| panic!("{name} needs a value"));
        match a.as_str() {
            "--threads" => threads = value("--threads").parse().expect("--threads N"),
            "--repeats" => repeats = value("--repeats").parse().expect("--repeats N"),
            "--target" => target = value("--target").parse().expect("--target PCT"),
            "--max-iterations" => {
                max_iterations = value("--max-iterations").parse().expect("--max-iterations N")
            }
            "--exact" => exact = true,
            "--precision" => {
                precision = Precision::named(&value("--precision")).expect("--precision f64 or f32")
            }
            "--methods" => {
                // separated by ';' when a method has parameters (dcfr+:alpha=2,gamma=3)
                let text = value("--methods");
                let sep = if text.contains(';') { ';' } else { ',' };
                methods = text
                    .split(sep)
                    .map(|m| (m.to_string(), Method::named(m).unwrap_or_else(|e| panic!("{e}"))))
                    .collect();
            }
            _ if a.starts_with("--") => panic!("unknown option {a}"),
            _ => spots.push(PathBuf::from(a)),
        }
    }
    assert!(!spots.is_empty(), "give spot files");
    println!("spot\tmethod\titerations\tms\texploitability_pct\tnashconv_pct\tconverged\texact_iterations\tfingerprint");
    for path in &spots {
        let spot = Spot::load(path).unwrap_or_else(|e| panic!("{}: {e}", path.display()));
        let id = spot.id.clone();
        let game = Game::new(spot).unwrap_or_else(|e| panic!("{}: {e}", path.display()));
        for (name, method) in &methods {
            let config = SolveConfig {
                target_exploitability: target / 100.0,
                max_iterations: Some(max_iterations),
                time_ms: None,
                threads,
                method: *method,
                precision,
            };
            let mut times = Vec::new();
            let mut first: Option<Solution> = None;
            for _ in 0..repeats.max(1) {
                let s = solve(&game, &config);
                times.push(s.elapsed_ms);
                match &first {
                    None => first = Some(s),
                    Some(f) => assert_eq!(
                        fingerprint(f),
                        fingerprint(&s),
                        "{id} {name}: a solve didn't repeat exactly"
                    ),
                }
            }
            times.sort_by(|a, b| a.total_cmp(b));
            let s = first.expect("one solve");
            let exact_text = if exact {
                exact_iterations(&game, *method, precision, target / 100.0, max_iterations, threads)
                    .map_or("-".to_string(), |i| i.to_string())
            } else {
                String::new()
            };
            println!(
                "{id}\t{name}\t{}\t{:.1}\t{:.4}\t{:.4}\t{}\t{exact_text}\t{:016x}",
                s.iterations,
                times[times.len() / 2],
                100.0 * s.exploitability,
                200.0 * s.exploitability,
                s.converged,
                fingerprint(&s)
            );
        }
    }
}
