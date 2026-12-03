//! A record, not compiled: it ran as engine/crates/blueprint/tests/zz_branch.rs on the probe build.
//! Branches of a saved table run with pruning switched (the pruning audit, step 2): each part
//! loads the run from its checkpoint, sets the pruning arm, trains ITERS more iterations
//! without saving, and appends one JSON line to OUT. The run's folder is only read (and its
//! spec.json written back unchanged by `TableRun::open`).
//!
//!   BASE=<run dir> ARMS="none;plain:-300000;iw:-300000" ORDER="1,0,0,1" ITERS=2000000 \
//!   THREADS=4 STREETS=0 OUT=<file> LABEL=<name> cargo test --release -p blueprint \
//!   --test zz_branch -- --ignored --nocapture branch
use std::io::Write;
use std::path::PathBuf;
use std::sync::atomic::Ordering;
use std::time::Instant;

use abstract_game::table_game::TableNext;
use blueprint::spec::TableSpec;
use blueprint::train::TableRun;
use cfr::mccfr::{Pruning, PROBE_COUNT_STREETS, PROBE_STREET_OF};
use cfr::Solver;

fn cpu_seconds() -> f64 {
    // utime and stime of the whole process, fields 14 and 15, in clock ticks (100 a second).
    let s = std::fs::read_to_string("/proc/self/stat").unwrap();
    let rest = &s[s.rfind(')').unwrap() + 2..];
    let f: Vec<&str> = rest.split_whitespace().collect();
    (f[11].parse::<f64>().unwrap() + f[12].parse::<f64>().unwrap()) / 100.0
}

fn env(k: &str) -> String {
    std::env::var(k).unwrap_or_else(|_| panic!("{k}"))
}

#[test]
#[ignore]
fn branch() {
    let base = PathBuf::from(env("BASE"));
    let arms: Vec<String> = env("ARMS").split(';').map(|s| s.to_string()).collect();
    let order: Vec<usize> = env("ORDER").split(',').map(|s| s.parse().unwrap()).collect();
    let iters: u64 = env("ITERS").parse().unwrap();
    let threads: usize = env("THREADS").parse().unwrap();
    let streets = env("STREETS") == "1";
    let out = PathBuf::from(env("OUT"));
    let label = env("LABEL");
    PROBE_COUNT_STREETS.store(streets, Ordering::Relaxed);
    let spec_text = std::fs::read_to_string(base.join("spec.json")).unwrap();
    for (part, &a) in order.iter().enumerate() {
        let arm = &arms[a];
        let spec = TableSpec::from_json(&spec_text).unwrap();
        let warmup = spec.training.pruning.map_or(0, |p| p.warmup);
        let load = Instant::now();
        let mut run = TableRun::open(spec, &base).unwrap();
        let load_s = load.elapsed().as_secs_f64();
        assert_eq!(std::fs::read_to_string(base.join("spec.json")).unwrap(), spec_text);
        run.solver.set_threads(threads);
        let (kind, threshold) = match arm.split_once(':') {
            None => (arm.as_str(), f64::NEG_INFINITY),
            Some((k, t)) => (k, t.parse::<f64>().unwrap()),
        };
        let pruning = match kind {
            "none" => None,
            "plain" | "iw" => Some(Pruning {
                warmup,
                threshold,
                probability: 0.95,
                importance_weighted: kind == "iw",
            }),
            _ => panic!("arm {arm}"),
        };
        run.solver.probe_set_pruning(pruning);
        let game = run.solver.game();
        let tree = game.tree();
        let nodes = tree.len() as u64;
        let street_of: Vec<u8> = (0..nodes as u32).map(|n| tree.node(n).street.index() as u8).collect();
        let _ = PROBE_STREET_OF.set(Box::new(move |key| street_of[(key % nodes) as usize] as usize));
        // Exposure at the start: prunable pairs (not the river, the child not terminal) and
        // those below this arm's line, by street.
        let mut pairs = [0u64; 4];
        let mut below = [0u64; 4];
        run.solver.for_each_set(|key, r, _| {
            let node = (key % nodes) as u32;
            let s = tree.node(node).street.index();
            if s == 3 {
                return;
            }
            for (i, &x) in r.iter().enumerate() {
                if matches!(tree.next(node, i), TableNext::Node(_)) {
                    pairs[s] += 1;
                    if x < threshold {
                        below[s] += 1;
                    }
                }
            }
        });
        let info_before = run.solver.memory().info_sets;
        let st0 = run.solver.stats();
        let (n0, p0) = run.solver.probe_street_counts();
        let it0 = run.solver.iterations();
        let cpu0 = cpu_seconds();
        let t = Instant::now();
        run.solver.train(it0 + iters, None).unwrap();
        let secs = t.elapsed().as_secs_f64();
        let cpu = cpu_seconds() - cpu0;
        let st1 = run.solver.stats();
        let (n1, p1) = run.solver.probe_street_counts();
        let done = (run.solver.iterations() - it0) as f64;
        let mem = run.solver.memory();
        let per = |a: [u64; 4], b: [u64; 4]| -> Vec<f64> { (0..4).map(|i| (b[i] - a[i]) as f64 / done).collect() };
        let line = serde_json::json!({
            "label": label, "base": base.display().to_string(), "part": part, "arm": arm,
            "threads": threads, "from": it0, "iterations": done, "load_seconds": load_s,
            "seconds": secs, "cpu_seconds": cpu,
            "iterations_per_second": done / secs,
            "cpu_hours_per_million": cpu / 3600.0 / (done / 1e6),
            "nodes_per_iteration": (st1.nodes_touched - st0.nodes_touched) as f64 / done,
            "nodes_per_second": (st1.nodes_touched - st0.nodes_touched) as f64 / secs,
            "pruned_traversal_share": (st1.pruned_traversals - st0.pruned_traversals) as f64 / (done * 6.0),
            "pruned_actions_per_iteration": (st1.pruned_actions - st0.pruned_actions) as f64 / done,
            "streets_counted": streets,
            "player_nodes_per_iteration_by_street": per(n0, n1),
            "pruned_actions_per_iteration_by_street": per(p0, p1),
            "prunable_pairs_by_street": pairs, "below_line_by_street": below,
            "info_sets_before": info_before, "info_sets_after": mem.info_sets,
            "table_bytes": mem.index_bytes + mem.regret_bytes + mem.strategy_bytes,
        });
        println!("{line}");
        let mut f = std::fs::OpenOptions::new().create(true).append(true).open(&out).unwrap();
        writeln!(f, "{line}").unwrap();
    }
}
