//! How much a table blueprint's two-player leaf tables differ among the turn-start nodes
//! that share a start state (`docs/research/runs/phase8b/leaf_starts/PLAN.md`, fixed before
//! the data): option D would give each node its group's reach-weighted mean table instead
//! of its own.
//!
//! - A node's start state: its two seats (out of position, in position), the chips each has
//!   in and the pot (the folded seats' chips by their total).
//! - A node's weight: its betting line's probability under the blueprint, each action's
//!   probability averaged over the acting seat's holdings (before the flop over the 169
//!   classes by their combos, after it over the flop buckets equally).
//! - M(node): the mean over the table's cells and lanes of |v_node - v_group|, in shares of
//!   the pot.
//!
//! ```text
//! cargo run --release -p search --example leaf_spread -- --strategy FILE [--tables DIR]
//!     [--leaf FILE.leaf] [--out FILE.json]
//! ```

use std::collections::hash_map::DefaultHasher;
use std::collections::HashMap;
use std::hash::{Hash, Hasher};
use std::path::PathBuf;

use abstract_game::{class_combos, table_root, Bucketer, TableNext, PREFLOP_CLASSES};
use blueprint::TableBlueprint;
use nlhe::{State, Street};
use search::leaf::{LeafTables, Start};
use search::table_leaf::TableLeaves;
use serde_json::json;

fn main() {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let opt = |k: &str| {
        args.windows(2)
            .find(|w| w[0] == format!("--{k}"))
            .map(|w| w[1].clone())
    };
    let strategy = PathBuf::from(opt("strategy").expect("--strategy FILE"));
    let tables = opt("tables").map(PathBuf::from);
    let leaf_path = opt("leaf").map(PathBuf::from).unwrap_or_else(|| {
        let mut s = strategy.as_os_str().to_owned();
        s.push(".leaf");
        PathBuf::from(s)
    });
    let bp = TableBlueprint::load(&strategy, tables.as_deref()).expect("the strategy file");
    let leaf = LeafTables::load(&leaf_path).expect("the leaf tables");
    let (buckets, lanes) = (leaf.header.buckets, leaf.header.lanes);
    let cells = buckets * buckets;

    // The build's own list of leaves (two seats in at the turn's start).
    let leaves = TableLeaves::new(&bp, Start::Turn);

    // Each turn-start node's reach proxy.
    let game = bp.game();
    let root = table_root(game.players(), game.stack_bb()).expect("the table");
    let mut reach: HashMap<u32, f64> = HashMap::new();
    walk(&bp, 0, &root, 1.0, &mut reach);

    // Groups by start state.
    type Key = (usize, usize, u64, u64);
    let mut groups: HashMap<Key, Vec<usize>> = HashMap::new();
    for (i, l) in leaves.leaves().iter().enumerate() {
        let key = (
            l.seats[0],
            l.seats[1],
            l.committed.round() as u64,
            l.pot.round() as u64,
        );
        groups.entry(key).or_default().push(i);
    }

    // A check beyond the plan: do a group's nodes have the same subtree (who acts, the
    // actions, and at each end the two seats' chips and the pot)? D can share a table only
    // between nodes whose subtrees match.
    let shapes: Vec<u64> = leaves
        .leaves()
        .iter()
        .map(|l| {
            let mut h = DefaultHasher::new();
            shape(&bp, l.node, l.seats, &mut h);
            h.finish()
        })
        .collect();
    let mut mixed = (0usize, 0usize, 0f64); // groups, nodes, reach
    let mut by_shape: HashMap<(Key, u64), Vec<usize>> = HashMap::new();
    for (key, members) in &groups {
        let mut distinct: Vec<u64> = members.iter().map(|&i| shapes[i]).collect();
        distinct.sort_unstable();
        distinct.dedup();
        if distinct.len() > 1 {
            mixed.0 += 1;
            mixed.1 += members.len();
            mixed.2 += members
                .iter()
                .map(|&i| reach.get(&leaves.leaves()[i].node).copied().unwrap_or(0.0))
                .sum::<f64>();
        }
        for &i in members {
            by_shape.entry((*key, shapes[i])).or_default().push(i);
        }
    }
    let mut shape_check = json!({
        "groups_with_more_than_one_subtree": mixed.0,
        "nodes_in_them": mixed.1,
        "reach_in_them": mixed.2,
        "groups_by_start_state_and_subtree": by_shape.len(),
        "of_them_shared": by_shape.values().filter(|g| g.len() > 1).count(),
    });

    // Each node's M against its group's reach-weighted mean table.
    type Row = (f64, f64, usize, f64); // (M, weight, group size, pot in bb)
    let bb_chips = 100.0; // the table's chips a big blind (table_root: blinds 50/100)
    let spread = |groups: Vec<(Key, &Vec<usize>)>| {
        let mut rows: Vec<Row> = Vec::new();
        let mut worst: Option<(f64, u32, Key)> = None;
        let mut table = vec![0f32; cells * lanes];
        let read = |node: u32, out: &mut [f32]| {
            let t = leaf.node(node).expect("every leaf has a table");
            for bb in 0..buckets {
                for sb in 0..buckets {
                    let c = bb * buckets + sb;
                    t.cell(bb, sb, &mut out[c * lanes..(c + 1) * lanes]);
                }
            }
        };
        for (key, members) in groups {
            let w: Vec<f64> = members
                .iter()
                .map(|&i| reach.get(&leaves.leaves()[i].node).copied().unwrap_or(0.0))
                .collect();
            let total: f64 = w.iter().sum();
            if members.len() == 1 {
                rows.push((0.0, w[0], 1, key.3 as f64 / bb_chips));
                continue;
            }
            let mut mean = vec![0f64; cells * lanes];
            for (k, &i) in members.iter().enumerate() {
                read(leaves.leaves()[i].node, &mut table);
                // Reach-weighted; equal weights if the whole group has none.
                let wk = if total > 0.0 {
                    w[k] / total
                } else {
                    1.0 / members.len() as f64
                };
                for (m, &v) in mean.iter_mut().zip(&table) {
                    *m += wk * v as f64;
                }
            }
            for (k, &i) in members.iter().enumerate() {
                let node = leaves.leaves()[i].node;
                read(node, &mut table);
                let m: f64 = table
                    .iter()
                    .zip(&mean)
                    .map(|(&v, &g)| (v as f64 - g).abs())
                    .sum::<f64>()
                    / (cells * lanes) as f64;
                rows.push((m, w[k], members.len(), key.3 as f64 / bb_chips));
                if worst.is_none_or(|(wm, _, _)| m > wm) {
                    worst = Some((m, node, key));
                }
            }
        }
        (rows, worst)
    };
    let (rows, worst) = spread(groups.iter().map(|(k, m)| (*k, m)).collect());
    let (rows_by_shape, _) = spread(by_shape.iter().map(|((k, _), m)| (*k, m)).collect());

    let summary = |rows: &[Row], pick: &dyn Fn(&Row) -> bool, weighted: bool| {
        let mut v: Vec<(f64, f64)> = rows
            .iter()
            .filter(|r| pick(r))
            .map(|r| (r.0, if weighted { r.1 } else { 1.0 }))
            .collect();
        v.sort_by(|a, b| a.0.total_cmp(&b.0));
        let total: f64 = v.iter().map(|x| x.1).sum();
        let mean = v.iter().map(|x| x.0 * x.1).sum::<f64>() / total.max(f64::MIN_POSITIVE);
        let q = |p: f64| {
            let mut acc = 0.0;
            for &(m, w) in &v {
                acc += w;
                if acc >= p * total {
                    return m;
                }
            }
            v.last().map_or(0.0, |x| x.0)
        };
        json!({"nodes": v.len(), "weight": total, "mean": mean,
               "p50": q(0.5), "p90": q(0.9), "p99": q(0.99)})
    };
    let all = |_: &Row| true;
    let shared = |r: &Row| r.2 > 1;
    let bands = [
        (0.0, 5.0),
        (5.0, 10.0),
        (10.0, 20.0),
        (20.0, 50.0),
        (50.0, 1e9),
    ];
    let by_pot: Vec<_> = bands
        .iter()
        .map(|&(lo, hi)| {
            let pick = move |r: &Row| r.3 >= lo && r.3 < hi;
            json!({"pot_bb": [lo, hi], "reach_weighted": summary(&rows, &pick, true)})
        })
        .collect();
    // With D's groups split by subtree as well (beyond the plan).
    shape_check["by_start_state_and_subtree"] = json!({
        "reach_weighted": summary(&rows_by_shape, &all, true),
        "equal_weights": summary(&rows_by_shape, &all, false),
    });
    let reach_found = leaves
        .leaves()
        .iter()
        .filter(|l| reach.contains_key(&l.node))
        .count();
    let out = json!({
        "strategy": strategy.display().to_string(),
        "leaf": leaf_path.display().to_string(),
        "buckets": buckets,
        "lanes": lanes,
        "cell_deals": leaf.header.cell_deals,
        "nodes": leaves.leaves().len(),
        "multiway_turn_starts": leaves.multiway(),
        "groups": groups.len(),
        "groups_shared": groups.values().filter(|g| g.len() > 1).count(),
        "nodes_in_shared_groups": rows.iter().filter(|r| r.2 > 1).count(),
        "reach_found": reach_found,
        "reach_total": rows.iter().map(|r| r.1).sum::<f64>(),
        "reach_weighted": {"all": summary(&rows, &all, true),
                           "shared": summary(&rows, &shared, true)},
        "equal_weights": {"all": summary(&rows, &all, false),
                          "shared": summary(&rows, &shared, false)},
        "by_pot": by_pot,
        "worst": worst.map(|(m, node, k)| json!({"m": m, "node": node,
            "seats": [k.0, k.1], "committed": k.2, "pot": k.3})),
        "subtree_check_beyond_the_plan": shape_check,
    });
    let text = serde_json::to_string_pretty(&out).unwrap();
    println!("{text}");
    if let Some(p) = opt("out") {
        std::fs::write(p, text).expect("--out");
    }
}

/// A leaf's subtree into `h`: at each decision point who acts, the street and the actions in
/// order; at each end the two seats' chips, the pot, and which of the two are still in.
fn shape<B: Bucketer + Sync>(
    bp: &TableBlueprint<B>,
    id: u32,
    seats: [usize; 2],
    h: &mut DefaultHasher,
) {
    let tree = bp.game().tree();
    let node = *tree.node(id);
    (node.player, node.street).hash(h);
    let actions: Vec<_> = tree.actions(id).collect();
    actions.len().hash(h);
    for (i, a) in actions.into_iter().enumerate() {
        format!("{a:?}").hash(h);
        match tree.next(id, i) {
            TableNext::Node(next) => {
                0u8.hash(h);
                shape(bp, next, seats, h);
            }
            TableNext::End(e) => {
                let end = tree.endings()[e as usize];
                let pot: u64 = end.committed.iter().map(|&c| c as u64).sum();
                let two = (1u8 << seats[0]) | (1u8 << seats[1]);
                (
                    1u8,
                    end.committed[seats[0]],
                    end.committed[seats[1]],
                    pot,
                    end.contenders & two,
                )
                    .hash(h);
            }
        }
    }
}

/// Every turn-start node's line probability, each action averaged over the acting seat's
/// holdings (before the flop by class combos, after it over the buckets equally).
fn walk<B: Bucketer + Sync>(
    bp: &TableBlueprint<B>,
    id: u32,
    state: &State,
    p: f64,
    reach: &mut HashMap<u32, f64>,
) {
    let tree = bp.game().tree();
    let node = *tree.node(id);
    if node.street == Street::Turn {
        *reach.entry(id).or_default() += p;
        return;
    }
    let n = node.num_actions();
    let mut avg = vec![0f64; n];
    let mut probs = vec![0f64; n];
    if node.street == Street::Preflop {
        for class in 0..PREFLOP_CLASSES {
            bp.strategy_into(id, class as u64, &mut probs);
            let w = class_combos(class as u8) as f64 / 1326.0;
            for (a, &q) in avg.iter_mut().zip(&probs) {
                *a += w * q;
            }
        }
    } else {
        let k = bp.game().bucketer().num_buckets(node.street);
        for b in 0..k {
            bp.strategy_into(id, b, &mut probs);
            for (a, &q) in avg.iter_mut().zip(&probs) {
                *a += q / k as f64;
            }
        }
    }
    let actions: Vec<_> = tree.actions(id).collect();
    for (i, action) in actions.into_iter().enumerate() {
        if let TableNext::Node(next) = tree.next(id, i) {
            if avg[i] <= 0.0 {
                continue;
            }
            let mut s = state.clone();
            s.apply(action).expect("the tree holds legal lines");
            walk(bp, next, &s, p * avg[i], reach);
        }
    }
}
