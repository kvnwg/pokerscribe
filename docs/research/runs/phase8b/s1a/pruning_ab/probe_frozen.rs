//! A record, not compiled (it ran as engine/crates/blueprint/tests/ against the A/B checkpoints): the investigation's probe_regrets.rs unchanged, `frozen` added (declared.md, reading 2), and `counters` (reading 1: the pruning counters each checkpoint keeps, since `train` logs none).
use std::path::PathBuf;

use abstract_game::table_game::TableNext;
use blueprint::spec::TableSpec;
use blueprint::train::TableRun;
use cfr::Solver;

fn quantiles(v: &mut [f64]) -> String {
    if v.is_empty() {
        return "none".into();
    }
    v.sort_by(|a, b| a.partial_cmp(b).unwrap());
    let q = |f: f64| v[((v.len() as f64 - 1.0) * f).round() as usize];
    format!(
        "n {} min {:.0} q1e-5 {:.0} q1e-4 {:.0} q1e-3 {:.0} q1e-2 {:.0} median {:.0}",
        v.len(),
        v[0],
        q(1e-5),
        q(1e-4),
        q(1e-3),
        q(1e-2),
        q(0.5)
    )
}

#[test]
#[ignore]
fn regrets() {
    let dir = PathBuf::from(std::env::var("DIR").expect("DIR"));
    let spec = TableSpec::from_json(&std::fs::read_to_string(dir.join("spec.json")).unwrap()).unwrap();
    let p = spec.training.pruning.expect("a pruned run");
    let floor = spec.training.regret_floor.unwrap_or(f64::NEG_INFINITY);
    let run = TableRun::open(spec, &dir).unwrap();
    let t = run.solver.iterations();
    let game = run.solver.game();
    let tree = game.tree();
    let nodes = tree.len() as u64;
    println!("iterations {t} threshold {} floor {floor} warmup {}", p.threshold, p.warmup);
    // [street]: in support (avg >= 1%) regrets; their R / sqrt(mass); dominated (avg < 0.1%).
    let mut sup: Vec<Vec<f64>> = vec![Vec::new(); 3];
    let mut sup_scaled: Vec<Vec<f64>> = vec![Vec::new(); 3];
    let mut counts = [[0u64; 8]; 3];
    let mut frozen_examples = Vec::new();
    run.solver.for_each_set(|key, r, sums| {
        let node = (key % nodes) as u32;
        let nd = tree.node(node);
        let s = nd.street.index();
        if s == 3 {
            return;
        }
        let mass: f64 = sums.iter().sum();
        for (a, &x) in r.iter().enumerate() {
            if !matches!(tree.next(node, a), TableNext::Node(_)) {
                continue;
            }
            let avg = if mass > 0.0 { sums[a] / mass } else { f64::NAN };
            let c = &mut counts[s];
            c[0] += 1; // prunable pairs
            if x < p.threshold {
                c[1] += 1; // below the threshold now
                if avg >= 0.01 {
                    c[2] += 1; // ... with the average playing it >= 1%
                    if frozen_examples.len() < 12 {
                        frozen_examples.push((s, key, a, x, avg, mass, r.to_vec()));
                    }
                } else if avg >= 0.001 {
                    c[3] += 1;
                }
                if x <= floor + 1.0 {
                    c[4] += 1; // at the floor
                }
            }
            if avg >= 0.01 {
                c[5] += 1;
                sup[s].push(x);
                if mass > 0.0 {
                    sup_scaled[s].push(x / mass.sqrt());
                }
            } else if avg < 0.001 {
                c[6] += 1;
            }
            if mass == 0.0 {
                c[7] += 1;
            }
        }
    });
    for s in 0..3 {
        let c = counts[s];
        println!(
            "street {s}: prunable pairs {} | below threshold {} ({:.1}%), of them avg >= 1% {}, avg 0.1-1% {}, at the floor {} | in support (avg >= 1%) {} | dominated (avg < 0.1%) {} | no average yet {}",
            c[0], c[1], 100.0 * c[1] as f64 / c[0] as f64, c[2], c[3], c[4], c[5], c[6], c[7]
        );
        println!("  in-support regrets (bb): {}", quantiles(&mut sup[s]));
        println!("  in-support regret / sqrt(set's average mass): {}", quantiles(&mut sup_scaled[s]));
    }
    for (s, key, a, x, avg, mass, r) in frozen_examples {
        println!("  frozen in support: street {s} key {key} a{a} regret {x:.0} avg {avg:.3} mass {mass:.0} regrets {:?}", r.iter().map(|y| y.round()).collect::<Vec<_>>());
    }
}

/// Two runs of one spec (I and A): in-support regrets in both, their gap (noise), and what
/// the threshold catches.
#[test]
#[ignore]
fn pair() {
    use std::collections::HashMap;
    let dir_i = PathBuf::from(std::env::var("DIR").expect("DIR"));
    let dir_a = PathBuf::from(std::env::var("DIR2").expect("DIR2"));
    let min_mass: f64 = std::env::var("MASS").ok().and_then(|x| x.parse().ok()).unwrap_or(1000.0);
    let spec = TableSpec::from_json(&std::fs::read_to_string(dir_i.join("spec.json")).unwrap()).unwrap();
    let th = spec.training.pruning.unwrap().threshold;
    let run_a = TableRun::open(spec.clone(), &dir_a).unwrap();
    let mut a_sets: HashMap<u64, (Vec<f64>, Vec<f64>)> = HashMap::new();
    run_a.solver.for_each_set(|k, r, s| {
        a_sets.insert(k, (r.to_vec(), s.to_vec()));
    });
    drop(run_a);
    let run = TableRun::open(spec, &dir_i).unwrap();
    let game = run.solver.game();
    let tree = game.tree();
    let nodes = tree.len() as u64;
    let mut both_min: Vec<Vec<f64>> = vec![Vec::new(); 3];
    let mut gap: Vec<Vec<f64>> = vec![Vec::new(); 3];
    // [street]: pairs both in support; of them below th in I or A; below th in I (any); of
    // those, A plays >= 1% with mass; weight (I's mass x avg) below th / all.
    let mut c = [[0f64; 6]; 3];
    let mut examples = Vec::new();
    run.solver.for_each_set(|k, r, s| {
        let node = (k % nodes) as u32;
        let st = tree.node(node).street.index();
        if st == 3 {
            return;
        }
        let Some((ra, sa)) = a_sets.get(&k) else { return };
        let mi: f64 = s.iter().sum();
        let ma: f64 = sa.iter().sum();
        for (a, &x) in r.iter().enumerate() {
            if !matches!(tree.next(node, a), TableNext::Node(_)) {
                continue;
            }
            let pi = if mi > 0.0 { s[a] / mi } else { 0.0 };
            let pa = if ma > 0.0 { sa[a] / ma } else { 0.0 };
            let y = ra[a];
            c[st][4] += s[a];
            if x < th {
                c[st][2] += 1.0;
                c[st][5] += s[a];
                if pa >= 0.01 && ma >= min_mass {
                    c[st][3] += 1.0;
                    if examples.len() < 10 {
                        examples.push((st, k, a, x, pi, mi, y, pa, ma));
                    }
                }
            }
            if mi >= min_mass && ma >= min_mass && pi >= 0.01 && pa >= 0.01 {
                c[st][0] += 1.0;
                if x < th || y < th {
                    c[st][1] += 1.0;
                }
                both_min[st].push(x.min(y));
                gap[st].push((x - y) / std::f64::consts::SQRT_2);
            }
        }
    });
    println!("threshold {th}, mass >= {min_mass}");
    for st in 0..3 {
        println!(
            "street {st}: in support in both (avg >= 1%, mass >= {min_mass}) {} of which below th in either {} | below th in I {} of which A plays >= 1% {} | I's average weight on actions below th {:.2e} of {:.2e}",
            c[st][0], c[st][1], c[st][2], c[st][3], c[st][5], c[st][4]
        );
        println!("  min(R_I, R_A) in support: {}", quantiles(&mut both_min[st]));
        let mut neg: Vec<f64> = gap[st].iter().map(|g| -g.abs()).collect();
        println!("  -|R_I - R_A|/sqrt2 in support: {}", quantiles(&mut neg));
    }
    for e in examples {
        println!("  below th in I, played in A: {e:?}");
    }
}

/// Projection: regrets drifting linearly from the checkpoint to iteration TO. Edges (node,
/// action) where at least SHARE of the node's buckets would sit below the threshold, and the
/// average weight in the subtrees under them (the sets whose updates pruning cuts to 5%).
#[test]
#[ignore]
fn starved() {
    use std::collections::HashMap;
    let dir = PathBuf::from(std::env::var("DIR").expect("DIR"));
    let to: f64 = std::env::var("TO").ok().and_then(|x| x.parse().ok()).unwrap_or(1.024e9);
    let share: f64 = std::env::var("SHARE").ok().and_then(|x| x.parse().ok()).unwrap_or(0.9);
    let spec = TableSpec::from_json(&std::fs::read_to_string(dir.join("spec.json")).unwrap()).unwrap();
    let th = spec.training.pruning.unwrap().threshold;
    let run = TableRun::open(spec, &dir).unwrap();
    let t = run.solver.iterations() as f64;
    let game = run.solver.game();
    let tree = game.tree();
    let nodes = tree.len();
    let line = th * t / to;
    // per node: mass; per (node, action): buckets seen, buckets below now, below projected
    let mut mass = vec![0f64; nodes];
    let mut edge: HashMap<(u32, usize), (u32, u32, u32)> = HashMap::new();
    run.solver.for_each_set(|k, r, s| {
        let node = (k % nodes as u64) as u32;
        mass[node as usize] += s.iter().sum::<f64>();
        let river = tree.node(node).street.index() == 3;
        for (a, &x) in r.iter().enumerate() {
            if river || !matches!(tree.next(node, a), TableNext::Node(_)) {
                continue;
            }
            let e = edge.entry((node, a)).or_insert((0, 0, 0));
            e.0 += 1;
            e.1 += u32::from(x < th);
            e.2 += u32::from(x < line);
        }
    });
    // subtree mass, bottom up
    let mut sub = mass.clone();
    let mut order = Vec::with_capacity(nodes);
    let mut stack = vec![0u32];
    while let Some(n) = stack.pop() {
        order.push(n);
        for a in 0..tree.node(n).num_actions() {
            if let TableNext::Node(c) = tree.next(n, a) {
                stack.push(c);
            }
        }
    }
    for &n in order.iter().rev() {
        for a in 0..tree.node(n).num_actions() {
            if let TableNext::Node(c) = tree.next(n, a) {
                sub[n as usize] += sub[c as usize];
            }
        }
    }
    let total: f64 = mass.iter().sum();
    for (label, idx) in [("now", 1usize), ("projected", 2usize)] {
        let mut starved = 0f64;
        let mut edges = 0u64;
        let mut by_street = [0f64; 3];
        for (&(n, a), &(seen, now, proj)) in &edge {
            let below = if idx == 1 { now } else { proj };
            if seen > 0 && below as f64 >= share * seen as f64 {
                if let TableNext::Node(c) = tree.next(n, a) {
                    edges += 1;
                    starved += sub[c as usize];
                    by_street[tree.node(n).street.index()] += sub[c as usize];
                }
            }
        }
        // Nested starved subtrees are counted twice at most per level; report as an upper bound.
        println!(
            "{label} (line {:.0} bb at {t:.0} for {to:.2e}): edges with >= {:.0}% of buckets below: {edges}; average weight under them <= {:.3e} of {total:.3e} ({:.3}%), by the edge's street {:?}",
            if idx == 1 { th } else { line },
            share * 100.0,
            starved,
            100.0 * starved / total,
            by_street.map(|x| format!("{:.3}%", 100.0 * x / total))
        );
    }
}

/// What pruning froze (the pruning A/B's reading 2): by street, the prunable pairs below the
/// threshold, those of them the run's own average plays at 1% or more in a set of average
/// weight 1,000 or more, and the average weight (strategy sums) they hold, beside the weight
/// of all pairs below the threshold and of all prunable pairs.
#[test]
#[ignore]
fn frozen() {
    let dir = PathBuf::from(std::env::var("DIR").expect("DIR"));
    let min_mass = 1000.0;
    let spec = TableSpec::from_json(&std::fs::read_to_string(dir.join("spec.json")).unwrap()).unwrap();
    let p = spec.training.pruning.expect("a pruned run");
    let th = p.threshold;
    let run = TableRun::open(spec, &dir).unwrap();
    let game = run.solver.game();
    let tree = game.tree();
    let nodes = tree.len() as u64;
    // [street]: pairs, below, below and played, weight of below and played, weight below, weight of all pairs
    let mut c = [[0f64; 6]; 3];
    run.solver.for_each_set(|key, r, sums| {
        let node = (key % nodes) as u32;
        let st = tree.node(node).street.index();
        if st == 3 {
            return;
        }
        let mass: f64 = sums.iter().sum();
        for (a, &x) in r.iter().enumerate() {
            if !matches!(tree.next(node, a), TableNext::Node(_)) {
                continue;
            }
            let avg = if mass > 0.0 { sums[a] / mass } else { 0.0 };
            let cs = &mut c[st];
            cs[0] += 1.0;
            cs[5] += sums[a];
            if x < th {
                cs[1] += 1.0;
                cs[4] += sums[a];
                if avg >= 0.01 && mass >= min_mass {
                    cs[2] += 1.0;
                    cs[3] += sums[a];
                }
            }
        }
    });
    println!(
        "iterations {} threshold {th} importance_weighted {} set weight >= {min_mass}",
        run.solver.iterations(),
        p.importance_weighted
    );
    for (st, cs) in c.iter().enumerate() {
        println!(
            "street {st}: prunable pairs {:.0} | below the threshold {:.0} ({:.3}%) | of them played at 1% or more {:.0} | average weight: below and played {:.4e}, below {:.4e}, all prunable pairs {:.4e}",
            cs[0], cs[1], 100.0 * cs[1] / cs[0], cs[2], cs[3], cs[4], cs[5]
        );
    }
}

#[test]
#[ignore]
fn counters() {
    let dir = PathBuf::from(std::env::var("DIR").expect("DIR"));
    let spec = TableSpec::from_json(&std::fs::read_to_string(dir.join("spec.json")).unwrap()).unwrap();
    let p = spec.training.pruning.expect("a pruned run");
    let scale = spec.training.compact_scale.unwrap_or(1.0);
    let cap = i32::MAX as f64 / scale;
    let run = TableRun::open(spec, &dir).unwrap();
    let st = run.solver.stats();
    println!(
        "iterations {} pruned traversals {} pruned actions {} nodes touched {} (actions per pruned traversal {:.2})",
        run.solver.iterations(),
        st.pruned_traversals,
        st.pruned_actions,
        st.nodes_touched,
        st.pruned_actions as f64 / st.pruned_traversals.max(1) as f64
    );
    let game = run.solver.game();
    let tree = game.tree();
    let nodes = tree.len() as u64;
    // [street]: sets, sets with a prunable action below, of them no positive regret; max regret; at cap
    let mut c = [[0f64; 5]; 4];
    run.solver.for_each_set(|key, r, _| {
        let node = (key % nodes) as u32;
        let s = tree.node(node).street.index();
        let cs = &mut c[s];
        cs[0] += 1.0;
        // The river is never pruned.
        let below = s < 3
            && r
            .iter()
            .enumerate()
            .any(|(a, &x)| x < p.threshold && matches!(tree.next(node, a), TableNext::Node(_)));
        if below {
            cs[1] += 1.0;
            if r.iter().all(|&x| x <= 0.0) {
                cs[2] += 1.0;
            }
        }
        for &x in r {
            cs[3] = cs[3].max(x);
            if x >= cap - 1.0 {
                cs[4] += 1.0;
            }
        }
    });
    for (s, cs) in c.iter().enumerate() {
        println!(
            "street {s}: sets {:.0} | with a prunable action below the line {:.0} | of them no positive regret {:.0} | largest regret {:.0} | at the i32 cap {:.0}",
            cs[0], cs[1], cs[2], cs[3], cs[4]
        );
    }
}
