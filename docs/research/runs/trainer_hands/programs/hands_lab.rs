//! LAB, not production code: trainings of one table spec with k hands a deal, by the clock.
//!
//! hands_lab train SPEC.json WAY SEED ROUNDS SECONDS PARTS OUT.bps
//!     trains WAY for SECONDS of training time and writes OUT-1.bps ... OUT-PARTS.bps after each
//!     equal part of it (export time isn't counted). ROUNDS is the number expected: discounts
//!     run for its first 27% in 40 steps. After each file but the last it writes OUT-N.ready and
//!     waits for OUT-N.go.
//! hands_lab speed SPEC.json WAY,WAY,... SEED LEG LEGS
//!     a fresh solver a way, one after the other, LEGS legs of LEG seconds each.
//!
//! WAY: `one` is today's trainer (every player is dealt one hand), `all` the new one, a number
//! the new one with that many hands a deal.
use std::path::Path;
use std::sync::Arc;
use std::time::{Duration, Instant};

use blueprint::{export_streamed, resident_bytes, Buckets, RegretSummary, RunSpec, TableSpec};
use cfr::{Game, Mccfr, Solver};
use serde_json::json;

fn way(mut spec: TableSpec, way: &str, seed: u64, rounds: u64) -> TableSpec {
    let t = &mut spec.training;
    t.seed = seed;
    t.every_hand = way != "one";
    t.hands_per_deal = way.parse().ok();
    assert!(t.hands_per_deal.is_some() || ["one", "all"].contains(&way), "{way}");
    let interval = rounds * 27 / 100 / 40;
    t.linear = Some([interval, 40 * interval]);
    t.check(true).unwrap();
    spec
}

fn leg<G: Game + Sync>(s: &mut Mccfr<G>, seconds: f64) -> (u64, f64) {
    let (from, t) = (s.iterations(), Instant::now());
    s.train_for(stop_at(), Duration::from_secs_f64(seconds));
    (s.iterations() - from, t.elapsed().as_secs_f64())
}

/// ROUNDS_IN_ALL=N: the training ends after N rounds, however long they take.
fn stop_at() -> u64 {
    std::env::var("ROUNDS_IN_ALL").map_or(u64::MAX, |x| x.parse().unwrap())
}

fn gb() -> f64 {
    (resident_bytes().unwrap_or(0) as f64 / 1e7).round() / 100.0
}

fn main() {
    let a: Vec<String> = std::env::args().skip(1).collect();
    cfr::huge_pages::set_enabled(false);
    let spec = TableSpec::from_json(&std::fs::read_to_string(&a[1]).unwrap()).unwrap();
    let buckets = Arc::new(Buckets::load(spec.abstraction()).unwrap());
    let num = |i: usize| a[i].parse::<f64>().unwrap();
    match a[0].as_str() {
        "speed" => {
            for name in a[2].split(',') {
                let spec = way(spec.clone(), name, num(3) as u64, 1 << 40);
                let game = spec.quicken(spec.build(buckets.clone()).unwrap(), &buckets).unwrap();
                let mut s = spec.solver(game, None).unwrap();
                for i in 0..num(5) as usize {
                    let (n, took) = leg(&mut s, num(4));
                    println!("{}", json!({"way": name, "leg": i, "rounds": n, "per_second": (n as f64 / took).round(), "gb": gb()}));
                }
            }
        }
        "train" => {
            let (name, parts) = (a[2].as_str(), num(6) as usize);
            let spec = way(spec, name, num(3) as u64, num(4) as u64);
            let game = spec.quicken(spec.build(buckets.clone()).unwrap(), &buckets).unwrap();
            let mut s = spec.solver(game, None).unwrap();
            let mut seconds = 0.0;
            for part in 1..=parts {
                let until = num(5) * part as f64 / parts as f64;
                while seconds < until - 0.5 && s.iterations() < stop_at() {
                    let (n, took) = leg(&mut s, (until - seconds).min(120.0));
                    seconds += took;
                    println!("{}", json!({"way": name, "seconds": seconds.round(), "rounds": s.iterations(), "per_second": (n as f64 / took).round(), "gb": gb()}));
                }
                let base = a[7].trim_end_matches(".bps");
                let (path, t) = (format!("{base}-{part}.bps"), Instant::now());
                let e = export_streamed(&s, None, Some(spec.clone()), Some(buckets.info().clone()), seconds, Path::new(&path), None).unwrap();
                println!("{}", json!({"way": name, "file": path, "rounds": s.iterations(), "seconds": (seconds * 10.0).round() / 10.0,
                    "visited": e.header.visited, "without_average": e.from_regrets, "regrets": RegretSummary::of(&s, &spec.training).json(), "export_took": t.elapsed().as_secs_f64().round()}));
                if part < parts {
                    std::fs::write(format!("{base}-{part}.ready"), "").unwrap();
                    while !Path::new(&format!("{base}-{part}.go")).exists() {
                        std::thread::sleep(Duration::from_secs(1));
                    }
                }
            }
        }
        x => panic!("{x}"),
    }
}
