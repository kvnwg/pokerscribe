//! The real layout (200 card groups) on a small machine: a few rounds, so that few pages are touched; the streamed file; and every touched
//! row's numbers in the file against the solver's. No checkpoint: it would be 137 GB. Not part of the build: put it in a program of its own that
//! uses the crates blueprint and cfr, and run it with CONFIG ROUNDS FILE (60 rounds take 16 GB), after `sysctl vm.overcommit_memory=1`.
use blueprint::{export_streamed, FileGame, Load, StrategyFile, TableSpec, Trainer};
use std::{path::Path, time::{Duration, Instant}};
fn main() {
    let a: Vec<String> = std::env::args().collect();
    let config: serde_json::Value = serde_json::from_str(&std::fs::read_to_string(&a[1]).unwrap()).unwrap();
    let spec: TableSpec = serde_json::from_value(config["spec"].clone()).unwrap();
    let (rounds, out): (u64, &Path) = (a[2].parse().unwrap(), Path::new(&a[3]));
    let t = Instant::now();
    let dir = std::env::temp_dir().join(format!("whole-{}", std::process::id()));
    let mut run = Trainer::open(spec.clone(), &dir).unwrap();
    run.solver.set_sharing(cfr::Sharing { patient: true, merge_every: 64 });
    let layout = run.solver.game().layout();
    println!("open {:?}: {} places, {} situations, {} decision points", t.elapsed(), layout.slots(), layout.info_sets(), layout.len());
    let t = Instant::now();
    run.solver.train_for(rounds, Duration::from_secs(3600));
    println!("trained {} rounds in {:?}", cfr::Solver::iterations(&run.solver), t.elapsed());
    let (t, blocks) = (Instant::now(), layout.len() as u64);
    let (mut rows, mut touched, mut highest, mut above) = (Vec::new(), 0u64, 0usize, 0u64);
    for part in 0..run.solver.set_parts() {
        run.solver.for_each_set_in(part, |key, regrets, sums| {
            if regrets.iter().all(|&r| r == 0.0) && sums.iter().all(|&s| s == 0.0) { return; }
            touched += 1;
            let (block, bucket) = ((key % blocks) as u32, key / blocks);
            let start = layout.block_start(block, bucket);
            highest = highest.max(start);
            above += (start as u64 >= 1 << 33) as u64;
            let mut q = vec![0u16; regrets.len()];
            if sums.iter().sum::<f64>() > 0.0 { blueprint::quantize(sums, &mut q) } else {
                let p: Vec<f64> = regrets.iter().map(|r| r.max(0.0)).collect();
                if p.iter().sum::<f64>() > 0.0 { blueprint::quantize(&p, &mut q) }
            }
            rows.push((block, bucket, q));
        });
    }
    println!("walked in {:?}: {touched} situations touched, the highest place {highest}, {above} at or above 2^33", t.elapsed());
    let t = Instant::now();
    let e = export_streamed(&run.solver, None, Some(spec), Some(run.buckets.info().clone()), 1.0, out, None).unwrap();
    println!("wrote {} bytes in {:?}", e.bytes, t.elapsed());
    drop(run);
    let file = StrategyFile::open(out, Load::Map).unwrap();
    let wrong = rows.iter().filter(|(block, bucket, q)| file.probs.row(&layout, *block, *bucket, |x| x != &q[..])).count();
    println!("{} rows compared with the file, {wrong} differ; visited in the file {}", rows.len(), file.header.visited);
    let _ = std::fs::remove_dir_all(dir);
    assert!(wrong == 0 && above > 0 && !rows.is_empty());
}
