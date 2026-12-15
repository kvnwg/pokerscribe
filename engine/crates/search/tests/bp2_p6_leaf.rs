//! Part 6 (E5, leaf tables per shared two-player turn and flop start) of
//! `docs/research/runs/s1b/blueprint2/INTERFACES.md`: the contract. Gated until part 6 lands
//! (after part 5); part 6 removes the gate and every test here passes.
//!
//! - An unshared blueprint's plan is today's: a table per turn start, keyed and solved there,
//!   no `groups` in the header (`tests/bp2_golden.rs` keeps the values).
//! - A shared blueprint's tables are keyed by storage group (increasing), each solved at a
//!   representative member: the two-seat start of the group with the median stack-to-pot
//!   ratio (ties to the lowest node id). With a permuted identity every table holds the
//!   unshared table of its node, bit for bit, and the header records the groups. All of it
//!   for turn starts (`.leaf`) and for flop starts (`.pfleaf`, the preflop solve's tables;
//!   review finding 4 of #242).
//! - Tables solved at every member (`Representative::EveryMember`, the reference for the
//!   representative's error) are keyed by decision point and hold the unshared tables.
//! - Cells: tables built with the blueprint's own flop buckets as cells are today's tables,
//!   bit for bit, with `cells` in the header; with other cells a table has their count.

#![cfg(feature = "bp2-contracts")]

mod bp2;

use std::collections::HashMap;
use std::sync::Arc;

use abstract_game::Street;
use bp2::{blueprint, Category, FiveCells, Kind, Scratch, STACK_BB};
use nlhe::Rake;
use search::cells::{Cells, CellsInfo};
use search::leaf::{build_reference, BuildConfig, LeafGame, Representative, Start, BOTH_LANES};
use search::table_leaf::TableLeaves;

fn config() -> BuildConfig {
    config_at(Start::Turn)
}

fn config_at(start: Start) -> BuildConfig {
    BuildConfig {
        deals: 1_000,
        seed: 11,
        block: 1_000,
        lanes: BOTH_LANES,
        start,
        rake: Rake::NONE,
    }
}

/// Each table's values, by the decision point it was solved at.
fn by_node(nodes: &[u32], q: &[f32]) -> HashMap<u32, Vec<u32>> {
    let size = q.len() / nodes.len();
    nodes
        .iter()
        .enumerate()
        .map(|(i, &n)| {
            (
                n,
                q[i * size..(i + 1) * size]
                    .iter()
                    .map(|v| v.to_bits())
                    .collect(),
            )
        })
        .collect()
}

#[test]
fn a_permuted_identity_s_tables_are_the_unshared_tables_keyed_by_group() {
    for start in [Start::Turn, Start::Flop] {
        permuted(start);
    }
}

fn permuted(start: Start) {
    let dir = Scratch::new(&format!("p6-perm-{}", start.name()));
    let (plain, _) = blueprint(Kind::Plain, &dir.0);
    let (perm, perm_path) = blueprint(Kind::Reversed, &dir.0);
    let lp = TableLeaves::new(&plain, start);
    let plan = lp.leaf_plan(start);
    assert_eq!(plan.keys, lp.leaf_nodes(start));
    assert!(!plan.keys.is_empty(), "{start:?}");
    assert_eq!(plan.solve_at, plan.keys);
    assert_eq!(plan.groups, None);

    let lr = TableLeaves::new(&perm, start);
    let shared = lr.leaf_plan(start);
    let map = perm.game().group_map().unwrap();
    let groups = shared.groups.clone().expect("group keys");
    assert_eq!(groups.fingerprint, map.fingerprint());
    assert_eq!(groups.representative, Representative::MedianSpr);
    assert_eq!(groups.representatives, shared.solve_at);
    assert!(shared.keys.windows(2).all(|w| w[0] < w[1]), "keys increase");
    for (k, &n) in shared.keys.iter().zip(&shared.solve_at) {
        assert_eq!(map.group_of(n), *k);
    }
    let mut nodes = shared.solve_at.clone();
    nodes.sort_unstable();
    assert_eq!(nodes, plan.keys, "the same starts");

    let cfg = config_at(start);
    let a = by_node(&plan.solve_at, &build_reference(&lp, &plan.solve_at, &cfg));
    let b = by_node(
        &shared.solve_at,
        &build_reference(&lr, &shared.solve_at, &cfg),
    );
    assert_eq!(a, b, "{start:?}");

    let tables = search::leaf::build(&lr, &perm_path, &cfg, |_| {}).unwrap();
    assert_eq!(tables.header.start, start);
    assert_eq!(tables.header.nodes, shared.keys);
    assert_eq!(tables.header.groups, shared.groups);
    assert_eq!(tables.header.cells, None);
    assert!(search::leaf::check_groups(&tables.header, Some(map)).is_ok());
    for &n in &plan.keys {
        assert!(tables.node(map.group_of(n)).is_some(), "node {n}");
    }
}

#[test]
fn a_shared_group_is_solved_at_its_median_stack_to_pot_member() {
    for start in [Start::Turn, Start::Flop] {
        median(start);
    }
}

fn median(start: Start) {
    let dir = Scratch::new(&format!("p6-coarse-{}", start.name()));
    let (bp, _) = blueprint(Kind::Coarse, &dir.0);
    let leaves = TableLeaves::new(&bp, start);
    let plan = leaves.leaf_plan(start);
    let map = bp.game().group_map().unwrap();
    let stack = (STACK_BB * 100) as f64;
    let mut members: HashMap<u32, Vec<u32>> = HashMap::new();
    for n in leaves.leaf_nodes(start) {
        members.entry(map.group_of(n)).or_default().push(n);
    }
    let mut keys: Vec<u32> = members.keys().copied().collect();
    keys.sort_unstable();
    assert_eq!(plan.keys, keys, "{start:?}");
    assert!(
        members.values().any(|m| m.len() > 1),
        "{start:?}: real sharing"
    );
    for (k, &rep) in plan.keys.iter().zip(&plan.solve_at) {
        let mut m = members[k].clone();
        let spr = |n: u32| {
            let (committed, pot) = leaves.committed_and_pot(n);
            (stack - committed) / pot
        };
        m.sort_by(|&x, &y| spr(x).partial_cmp(&spr(y)).unwrap().then(x.cmp(&y)));
        assert_eq!(rep, m[(m.len() - 1) / 2], "{start:?}: group {k}");
    }
}

#[test]
fn tables_at_every_member_are_the_unshared_tables() {
    // The reference the representative's error is measured against: a shared blueprint's
    // tables solved at every member, keyed by decision point, with the groups recorded.
    let dir = Scratch::new("p6-every");
    let (plain, _) = blueprint(Kind::Plain, &dir.0);
    let (perm, _) = blueprint(Kind::Reversed, &dir.0);
    let lp = TableLeaves::new(&plain, Start::Turn);
    let lr = TableLeaves::new(&perm, Start::Turn).every_member();
    let plan = lr.leaf_plan(Start::Turn);
    let groups = plan.groups.clone().expect("the groups recorded");
    assert_eq!(groups.representative, Representative::EveryMember);
    assert!(!groups.keyed_by_group());
    assert_eq!(plan.keys, lp.leaf_nodes(Start::Turn));
    assert_eq!(plan.solve_at, plan.keys);
    assert_eq!(groups.representatives, plan.keys);
    let cfg = config();
    assert_eq!(
        by_node(&plan.keys, &build_reference(&lr, &plan.keys, &cfg)),
        by_node(&plan.keys, &build_reference(&lp, &plan.keys, &cfg))
    );
}

#[test]
fn cells_index_the_tables() {
    let dir = Scratch::new("p6-cells");
    let (bp, path) = blueprint(Kind::Plain, &dir.0);
    let plain = TableLeaves::new(&bp, Start::Turn);
    let nodes = plain.leaf_nodes(Start::Turn);
    let want = build_reference(&plain, &nodes, &config());
    let own = CellsInfo {
        buckets: 9,
        flop_checksum: "category".into(),
        turn_checksum: "category".into(),
    };
    let with =
        TableLeaves::new(&bp, Start::Turn).with_cells(Cells::new(Arc::new(Category), own.clone()));
    assert_eq!(with.leaf_cells(Start::Turn), 9);
    assert_eq!(with.leaf_cells_info(), Some(own.clone()));
    let got = build_reference(&with, &nodes, &config());
    assert!(want
        .iter()
        .zip(&got)
        .all(|(a, b)| a.to_bits() == b.to_bits()));
    let tables = search::leaf::build(&with, &path, &config(), |_| {}).unwrap();
    assert_eq!(tables.header.cells, Some(own));

    let five = CellsInfo {
        buckets: 5,
        flop_checksum: "five".into(),
        turn_checksum: "category".into(),
    };
    let other =
        TableLeaves::new(&bp, Start::Turn).with_cells(Cells::new(Arc::new(FiveCells), five));
    assert_eq!(other.leaf_cells(Start::Turn), 5);
    let q = build_reference(&other, &nodes, &config());
    assert_eq!(q.len(), nodes.len() * BOTH_LANES * 25);
    assert!(q.iter().all(|v| v.is_finite()));
    let _ = Street::Flop;
}
