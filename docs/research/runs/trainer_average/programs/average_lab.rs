//! LAB, not production code: several averages collected from one every-hand training, and the
//! price of each. Needs `side_by_side.patch` (docs/research/runs/trainer_average/programs/).
//!
//! average_lab train SPEC.json OUT POINT,POINT,... [NAME,...]
//!     trains with today's average (A) and B, C, D beside it. At each point writes a strategy
//!     file for each NAME (A, B, C, D, L; all by default) and a file `ready-POINT`, then waits
//!     for `go-POINT` before it goes on.
//! average_lab speed SPEC.json WAYS WARM LEG LEGS
//!     one solver a way (A, B, C, D) in one process, each trained for WARM rounds, then LEGS
//!     turns of LEG seconds each, alternating. A line for each turn.
use std::path::Path;
use std::sync::Arc;
use std::time::{Duration, Instant};

use blueprint::file::FileGame;
use blueprint::{export_streamed, Buckets, RunSpec, TableSpec};
use cfr::{Average, Read, Solver};
use serde_json::json;

fn way(name: &str) -> Average {
    let range = |every, growing| Average::Range { every, growing };
    match name {
        "A" => Average::Dealt,
        "B" => range(1, false),
        "C" => range(1, true),
        "D" => range(4, false),
        "E" => range(4, true),
        // As a side average: the dealt hand with weight t.
        "F" => Average::Dealt,
        x => panic!("{x}"),
    }
}

fn gb(x: Option<u64>) -> f64 {
    (x.unwrap_or(0) as f64 / 1e7).round() / 100.0
}

fn main() {
    let a: Vec<String> = std::env::args().skip(1).collect();
    cfr::huge_pages::set_enabled(std::env::var("HUGE").is_ok());
    let spec = TableSpec::from_json(&std::fs::read_to_string(&a[1]).unwrap()).unwrap();
    let buckets = Arc::new(Buckets::load(spec.abstraction()).unwrap());
    let build = || {
        let game = spec.build(buckets.clone()).unwrap();
        spec.quicken(game, &buckets).unwrap()
    };
    match a[0].as_str() {
        "train" => {
            let out = Path::new(&a[2]);
            std::fs::create_dir_all(out).unwrap();
            let points: Vec<u64> = a[3].split(',').map(|x| x.parse().unwrap()).collect();
            let names: Vec<&str> = a.get(4).map_or("A,B,C,D,E,F,L", |x| x).split(',').collect();
            let mut s = spec.solver(build(), None).unwrap();
            let sides: Vec<&str> = names.iter().copied().filter(|n| !["A", "L"].contains(n)).collect();
            for side in &sides {
                s.add_side(way(side));
            }
            let mut seconds = 0.0;
            for &point in &points {
                loop {
                    let (from, t) = (s.iterations(), Instant::now());
                    let done = s.train_for(point, Duration::from_secs(60)).is_some();
                    let took = t.elapsed().as_secs_f64();
                    seconds += took;
                    println!(
                        "{}",
                        json!({"rounds": s.iterations(), "seconds": seconds.round(),
                            "per_second": ((s.iterations() - from) as f64 / took).round(),
                            "gb": gb(blueprint::resident_bytes()), "waits": s.lock_waits()})
                    );
                    if done {
                        break;
                    }
                }
                for &name in &names {
                    s.set_read(match name {
                        "A" => Read::Own,
                        "L" => Read::None,
                        n => Read::Side(sides.iter().position(|x| *x == n).unwrap()),
                    });
                    let path = out.join(format!("{name}-{point}.bps"));
                    let t = Instant::now();
                    let e = export_streamed(
                        &s,
                        None,
                        Some(spec.clone()),
                        Some(buckets.info().clone()),
                        seconds,
                        &path,
                        None,
                    )
                    .unwrap();
                    println!(
                        "{}",
                        json!({"file": name, "rounds": point, "visited": e.header.visited,
                            "without_average": e.from_regrets, "took": t.elapsed().as_secs_f64().round()})
                    );
                }
                std::fs::write(out.join(format!("ready-{point}")), "").unwrap();
                while !out.join(format!("go-{point}")).exists() {
                    std::thread::sleep(Duration::from_secs(1));
                }
            }
        }
        "speed" => {
            let ways: Vec<&str> = a[2].split(',').collect();
            let (warm, leg, legs): (u64, f64, usize) =
                (a[3].parse().unwrap(), a[4].parse().unwrap(), a[5].parse().unwrap());
            let mut solvers = Vec::new();
            for name in &ways {
                let before = gb(blueprint::resident_bytes());
                let game = build();
                let layout = game.dense_layout().unwrap();
                let cfg = spec.training.mccfr_config().average(way(name));
                let mut s = cfr::Mccfr::every_hand(game, cfg, layout);
                let t = Instant::now();
                s.train_for(warm, Duration::from_secs(1 << 20));
                println!(
                    "{}",
                    json!({"way": name, "warm": warm, "seconds": t.elapsed().as_secs_f64(),
                        "gb_added": gb(blueprint::resident_bytes()) - before})
                );
                solvers.push(s);
            }
            for turn in 0..legs {
                for (name, s) in ways.iter().zip(&mut solvers) {
                    let (from, waits, t) = (s.iterations(), s.lock_waits(), Instant::now());
                    s.train_for(u64::MAX, Duration::from_secs_f64(leg));
                    let (n, took) = (s.iterations() - from, t.elapsed().as_secs_f64());
                    println!(
                        "{}",
                        json!({"way": name, "turn": turn, "rounds": n, "per_second": n as f64 / took,
                            "waits_a_round": (s.lock_waits() - waits) as f64 / n as f64})
                    );
                }
            }
        }
        x => panic!("{x}"),
    }
}
