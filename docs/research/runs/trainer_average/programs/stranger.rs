//! LAB: trains the spec with the project's own trainer, no checkpoint (the dense one of this
//! tree takes 35 GB), and writes the strategy file. stranger SPEC.json OUT.bps ROUNDS
use std::sync::Arc;
use std::time::{Duration, Instant};

use blueprint::{export_streamed, Buckets, RunSpec, TableSpec};
use cfr::Solver;

fn main() {
    let a: Vec<String> = std::env::args().skip(1).collect();
    cfr::huge_pages::set_enabled(false);
    let spec = TableSpec::from_json(&std::fs::read_to_string(&a[0]).unwrap()).unwrap();
    let buckets = Arc::new(Buckets::load(spec.abstraction()).unwrap());
    let game = spec.quicken(spec.build(buckets.clone()).unwrap(), &buckets).unwrap();
    let mut s = spec.solver(game, None).unwrap();
    let (until, t) = (a[2].parse::<u64>().unwrap(), Instant::now());
    while s.train_for(until, Duration::from_secs(60)).is_none() {
        println!("{} rounds, {:.0} s, {:.2} GB", s.iterations(), t.elapsed().as_secs_f64(),
            blueprint::resident_bytes().unwrap_or(0) as f64 / 1e9);
    }
    let seconds = t.elapsed().as_secs_f64();
    let e = export_streamed(&s, None, Some(spec.clone()), Some(buckets.info().clone()), seconds,
        std::path::Path::new(&a[1]), None).unwrap();
    println!("{} rounds, {seconds:.0} s, visited {}, without average {}", s.iterations(), e.header.visited, e.from_regrets);
}
