//! Warm starts measured (A3(c) of `docs/research/IDEAS.md`) on solves again after a change
//! of the menu, as the search solves again when an opponent bets a size its tree doesn't
//! have.
//!
//! For each spot, a solve before, then the solve after cold and warm from it
//! (`WarmStart::mapped`: every node reached by the same actions takes its strategy; the
//! nodes below a new action start from nothing), for each `--warm` value of `T` (`prev`:
//! the solve before's own iteration count). Which solve is before and which after:
//!
//! - by default, before is the spot with IP's first bet sizes changed (with two or more
//!   the largest left out, with one 1.5 times as large) and after is the spot itself (so
//!   the answer keys hold for it);
//! - `--add X`: before is the spot, after is the spot with an IP bet of X times the pot
//!   added to the first street's (as the search adds an opponent's size);
//! - `--same`: both are the spot (with `--before-target PCT`, before is solved to PCT).
//!
//! How the warm start is set (`WarmStart`): `--regrets values` (Brown and Sandholm),
//! `strategy:LAMBDA` (the default, LAMBDA 1) or `transfer:SCALE` (the solve before's own
//! regrets, times SCALE), `--average` (the strategy sums start as `T` iterations of σ),
//! `--count` (the iteration count starts at `T`).
//!
//! ```bash
//! cargo run --release -p subgame --example warm -- --warm 4,16,prev --target 0.2 \
//!     --threads 4 --repeats 3 [--add 0.4] [--method dcfr] ../data/answer_keys/spots/*.json
//! ```
//!
//! Output: one tab-separated line per spot and start. `ms` is the solve's own time (median
//! of `--repeats`), `map_ms` the time to carry the strategy over; `iterations` are the ones
//! run (a warm start's own count left out); NashConv is twice the exploitability (two
//! players, zero-sum); `covered` is the share of decision nodes the warm start covers.

use std::path::PathBuf;
use std::time::Instant;

use subgame::{
    solve, solve_warm, Game, Method, Play, Precision, Solution, SolveConfig, Solver, Spot,
};
use subgame::{WarmRegrets, WarmStart, IP};

fn before(spot: &Spot) -> Spot {
    let mut s = spot.clone();
    let bets = &mut s.sizes[IP].bets;
    if bets.len() >= 2 {
        bets.pop();
    } else if let Some(b) = bets.first_mut() {
        *b = (*b * 1.5 * 100.0).round() / 100.0;
    }
    s.id = format!("{}-before", spot.id);
    s.expected = Vec::new();
    s
}

fn main() {
    let mut threads = 4usize;
    let mut repeats = 1usize;
    let mut target = 0.2f64;
    let mut max_iterations = 10_000u32;
    let mut method = Method::DCFR;
    let mut precision = Precision::F64;
    let mut warms: Vec<String> = vec!["8".into(), "32".into(), "prev".into()];
    let mut regrets = WarmRegrets::default();
    let mut average = false;
    let mut count = false;
    let mut same = false;
    let mut add: Option<f64> = None;
    let mut before_target: Option<f64> = None;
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
            "--method" => {
                method = Method::named(&value("--method")).unwrap_or_else(|e| panic!("{e}"))
            }
            "--precision" => {
                precision = Precision::named(&value("--precision")).expect("--precision f64 or f32")
            }
            "--average" => average = true,
            "--count" => count = true,
            "--same" => same = true,
            "--add" => add = Some(value("--add").parse().expect("--add FRACTION")),
            "--before-target" => {
                before_target = Some(value("--before-target").parse().expect("--before-target PCT"))
            }
            "--warm" => warms = value("--warm").split(',').map(str::to_string).collect(),
            "--regrets" => {
                regrets = match value("--regrets").as_str() {
                    "values" => WarmRegrets::Values,
                    s if s.starts_with("transfer:") => WarmRegrets::Transfer(
                        s["transfer:".len()..].parse().expect("--regrets transfer:SCALE"),
                    ),
                    s => WarmRegrets::Strategy(
                        s.strip_prefix("strategy:")
                            .and_then(|l| l.parse().ok())
                            .expect("--regrets values or strategy:LAMBDA"),
                    ),
                }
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
        method,
        precision,
    };
    println!("spot\tstart\titerations\tms\tmap_ms\texploitability_pct\tnashconv_pct\tconverged\tcovered\tbefore_iterations");
    for path in &spots {
        let mut spot = Spot::load(path).unwrap_or_else(|e| panic!("{}: {e}", path.display()));
        let id = spot.id.clone();
        let old_spot = if same || add.is_some() { spot.clone() } else { before(&spot) };
        if let Some(x) = add {
            // the solve after has IP's sizes and one more
            let bets = &mut spot.sizes[IP].bets;
            if !bets.iter().any(|b| (b - x).abs() < 1e-9) {
                bets.push(x);
                bets.sort_by(|a, b| a.total_cmp(b));
            }
            spot.expected = Vec::new();
        }
        let old_game = Game::new(old_spot).unwrap_or_else(|e| panic!("{id}: {e}"));
        let game = Game::new(spot).unwrap_or_else(|e| panic!("{id}: {e}"));
        let old = solve(
            &old_game,
            &SolveConfig {
                target_exploitability: before_target.unwrap_or(target) / 100.0,
                ..config.clone()
            },
        );
        let decisions = game.tree.nodes.iter().filter(|n| n.player().is_some()).count();
        // For a transfer, the solve before's regrets: its iterations run again on a solver
        // (the same numbers, the solves being exact repeats).
        let old_regrets = match regrets {
            WarmRegrets::Transfer(_) => {
                let run = || {
                    let mut s = Solver::with_method(&old_game, method);
                    s.parallel = threads > 1 && old_game.is_turn();
                    for _ in 0..old.iterations {
                        s.iterate();
                    }
                    s.regrets()
                };
                if threads > 1 && old_game.is_turn() {
                    rayon::ThreadPoolBuilder::new()
                        .num_threads(threads)
                        .build()
                        .expect("a thread pool")
                        .install(run)
                } else {
                    run()
                }
            }
            _ => Vec::new(),
        };
        let mut starts: Vec<(String, Option<u32>)> = vec![("cold".into(), None)];
        for w in &warms {
            let t = if w == "prev" { old.iterations } else { w.parse().expect("--warm N,N,prev") };
            starts.push((format!("warm{w}"), Some(t)));
        }
        for (name, t) in starts {
            let t_map = Instant::now();
            let warm = t.map(|t| {
                let base = match regrets {
                    WarmRegrets::Transfer(c) => WarmStart::transferred(
                        &old_game,
                        &old.strategy,
                        &old_regrets,
                        &game,
                        t,
                        c,
                    ),
                    _ => WarmStart::mapped(&old_game, &old.strategy, &game, t),
                };
                WarmStart {
                    regrets,
                    average,
                    count,
                    ..base
                }
            });
            let map_ms = t_map.elapsed().as_secs_f64() * 1000.0;
            let mut times = Vec::new();
            let mut first: Option<Solution> = None;
            for _ in 0..repeats.max(1) {
                let s = solve_warm(&game, &config, Play::Average, warm.as_ref());
                times.push(s.elapsed_ms);
                if first.is_none() {
                    first = Some(s);
                }
            }
            times.sort_by(|a, b| a.total_cmp(b));
            let s = first.expect("one solve");
            let covered = warm.as_ref().map_or(0, |w| w.covered());
            println!(
                "{id}\t{name}\t{}\t{:.1}\t{:.1}\t{:.4}\t{:.4}\t{}\t{:.3}\t{}",
                s.iterations,
                times[times.len() / 2],
                if warm.is_some() { map_ms } else { 0.0 },
                100.0 * s.exploitability,
                200.0 * s.exploitability,
                s.converged,
                covered as f64 / decisions as f64,
                old.iterations,
            );
        }
    }
}
