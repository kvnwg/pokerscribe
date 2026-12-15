//! Part 6 (E5) of `docs/research/runs/s1b/blueprint2/INTERFACES.md`, beyond its contract
//! (`tests/bp2_p6_leaf.rs`): the cloud job's parts follow the plan and its header records the
//! groups and cells; the job's fingerprint tells a group-keyed build, tables at every member
//! and cells apart; a plan a file can't hold is refused; cells are for turn starts only; an
//! `Arc` of the leaves plans as the leaves do.

mod bp2;

use std::path::Path;
use std::sync::Arc;

use bp2::{blueprint, FiveCells, Kind, Scratch};
use nlhe::Rake;
use search::cells::{Cells, CellsInfo};
use search::leaf::{
    build, build_reference, check_groups, BuildConfig, LeafGame, LeafGroups, LeafPlan, LeafTables,
    Representative, Start, MODICUM_LANES,
};
use search::leaf_job::{run, JobConfig, JobEnd};
use search::table_leaf::TableLeaves;

const DEALS: u64 = 1_200;
const SEED: u64 = 21;

fn build_config(start: Start) -> BuildConfig {
    BuildConfig {
        deals: DEALS,
        seed: SEED,
        block: 500,
        lanes: MODICUM_LANES,
        start,
        rake: Rake::NONE,
    }
}

fn job(strategy: &Path, start: Start) -> JobConfig {
    JobConfig {
        strategy: strategy.to_path_buf(),
        tables: None,
        deals: DEALS,
        seed: SEED,
        lanes: MODICUM_LANES,
        part_nodes: 2,
        out: None,
        start,
        rake: Default::default(),
        cells: None,
    }
}

fn five() -> CellsInfo {
    CellsInfo {
        buckets: 5,
        flop_checksum: "five".into(),
        turn_checksum: "category".into(),
    }
}

fn bits(values: &[f32]) -> Vec<u32> {
    values.iter().map(|v| v.to_bits()).collect()
}

/// The job's table file, run to the end in `dir`.
fn job_tables<G: LeafGame + ?Sized>(game: &G, config: &JobConfig, dir: &Path) -> LeafTables {
    let end = run(game, config, dir, false, &|| false, &mut |_| {}).unwrap();
    let JobEnd::Done(path) = end else {
        panic!("not done")
    };
    LeafTables::load(&path).unwrap()
}

#[test]
fn the_job_s_parts_are_the_one_piece_build_of_the_plan() {
    for kind in [Kind::Reversed, Kind::Coarse] {
        for start in [Start::Turn, Start::Flop] {
            let dir = Scratch::new(&format!("p6-job-{kind:?}-{}", start.name()));
            let (bp, path) = blueprint(kind, &dir.0);
            let map = bp.game().group_map().unwrap();
            let leaves = TableLeaves::new(&bp, start);
            let plan = leaves.leaf_plan(start);
            assert!(plan.check().is_ok());
            assert!(
                plan.keys.len() > 2,
                "{kind:?} {start:?}: more than one part"
            );
            let one = build(&leaves, &path, &build_config(start), |_| {}).unwrap();
            // The parallel build is the sequential walk of the plan's decision points.
            assert_eq!(
                bits(&one.file_values()),
                bits(&build_reference(
                    &leaves,
                    &plan.solve_at,
                    &build_config(start)
                )),
                "{kind:?} {start:?}"
            );
            let work = dir.0.join("work");
            let got = job_tables(&leaves, &job(&path, start), &work);
            assert_eq!(got.header.nodes, plan.keys, "{kind:?} {start:?}");
            assert_eq!(got.header.groups, plan.groups, "{kind:?} {start:?}");
            assert_eq!(got.header.cells, None);
            assert_eq!(got.header.strategy_hash, one.header.strategy_hash);
            assert_eq!(bits(&got.file_values()), bits(&one.file_values()));
            assert!(check_groups(&got.header, Some(map)).is_ok());
            // Every two-seat start finds its group's table.
            for n in leaves.leaf_nodes(start) {
                assert!(got.node(map.group_of(n)).is_some(), "node {n}");
            }
            // Tables at every member are another build: the checkpoint refuses them.
            let every = TableLeaves::new(&bp, start).every_member();
            let err = run(
                &every,
                &job(&path, start),
                &work,
                true,
                &|| false,
                &mut |_| {},
            )
            .unwrap_err();
            assert!(err.contains("another build"), "{err}");
            // Run to the end in a folder of their own, they are keyed by decision point.
            let all = job_tables(&every, &job(&path, start), &dir.0.join("every"));
            let groups = all.header.groups.clone().unwrap();
            assert_eq!(groups.representative, Representative::EveryMember);
            assert_eq!(all.header.nodes, every.leaf_nodes(start));
            assert_eq!(groups.representatives, all.header.nodes);
            assert!(check_groups(&all.header, Some(map)).is_ok());
            // A group's table is its representative's own, bit for bit (the same deals).
            for (&key, &rep) in plan.keys.iter().zip(&plan.solve_at) {
                let (a, b) = (got.table(key, 0).unwrap(), all.table(rep, 0).unwrap());
                assert_eq!(bits(&a), bits(&b), "group {key} at node {rep}");
            }
        }
    }
}

#[test]
fn the_job_records_its_cells() {
    let dir = Scratch::new("p6-job-cells");
    let (bp, path) = blueprint(Kind::Plain, &dir.0);
    let leaves =
        TableLeaves::new(&bp, Start::Turn).with_cells(Cells::new(Arc::new(FiveCells), five()));
    assert_eq!(leaves.leaf_cells(Start::Turn), 5);
    let one = build(&leaves, &path, &build_config(Start::Turn), |_| {}).unwrap();
    assert_eq!(one.header.buckets, 5);
    assert_eq!(one.header.cells, Some(five()));
    assert_eq!(one.header.groups, None);
    let work = dir.0.join("work");
    let got = job_tables(&leaves, &job(&path, Start::Turn), &work);
    assert_eq!(got.header.cells, Some(five()));
    assert_eq!(got.header.buckets, 5);
    assert_eq!(got.header.nodes, one.header.nodes);
    assert_eq!(bits(&got.file_values()), bits(&one.file_values()));
    // The file has the keyed magic, and the same build without cells is another build.
    let bytes = std::fs::read(work.join(job(&path, Start::Turn).out_name())).unwrap();
    assert_eq!(&bytes[..8], b"PSLEAF2\n");
    let plain = TableLeaves::new(&bp, Start::Turn);
    let err = run(
        &plain,
        &job(&path, Start::Turn),
        &work,
        true,
        &|| false,
        &mut |_| {},
    )
    .unwrap_err();
    assert!(err.contains("another build"), "{err}");
}

#[test]
fn cells_are_for_turn_starts() {
    let config = JobConfig {
        cells: Some("cells".into()),
        out: None,
        ..job(Path::new("s.bps"), Start::Flop)
    };
    let err = config.check().unwrap_err();
    assert!(err.contains("cells"), "{err}");
    assert!(JobConfig {
        start: Start::Turn,
        ..config.clone()
    }
    .check()
    .is_ok());
    // Left out of the config when there are none, so older configs read and write the same.
    let text = serde_json::to_string(&job(Path::new("s.bps"), Start::Turn)).unwrap();
    assert!(!text.contains("cells"), "{text}");
    let back: JobConfig = serde_json::from_str(&serde_json::to_string(&config).unwrap()).unwrap();
    assert_eq!(back.cells, config.cells);
}

#[test]
#[should_panic(expected = "cells index turn tables")]
fn a_flop_start_takes_no_cells() {
    let dir = Scratch::new("p6-flop-cells");
    let (bp, _) = blueprint(Kind::Plain, &dir.0);
    let _ = TableLeaves::new(&bp, Start::Flop).with_cells(Cells::new(Arc::new(FiveCells), five()));
}

#[test]
fn an_unshared_blueprint_is_planned_as_before() {
    let dir = Scratch::new("p6-unshared");
    let (bp, _) = blueprint(Kind::Plain, &dir.0);
    for start in [Start::Turn, Start::Flop] {
        let plain = TableLeaves::new(&bp, start);
        let every = TableLeaves::new(&bp, start).every_member();
        let want = LeafPlan {
            keys: plain.leaf_nodes(start),
            solve_at: plain.leaf_nodes(start),
            groups: None,
        };
        assert_eq!(plain.leaf_plan(start), want);
        assert_eq!(every.leaf_plan(start), want);
        assert!(plain.groups().is_none());
        assert_eq!(plain.leaf_cells_info(), None);
    }
}

#[test]
fn an_arc_plans_as_the_leaves_do() {
    let dir = Scratch::new("p6-arc");
    let (bp, _) = blueprint(Kind::Coarse, &dir.0);
    let direct = TableLeaves::new(&bp, Start::Turn);
    let want = direct.leaf_plan(Start::Turn);
    assert!(want.groups.is_some());
    let arc = Arc::new(TableLeaves::new(&bp, Start::Turn));
    assert_eq!(arc.leaf_plan(Start::Turn), want);
    let celled = Arc::new(
        TableLeaves::new(&bp, Start::Turn).with_cells(Cells::new(Arc::new(FiveCells), five())),
    );
    assert_eq!(celled.leaf_cells_info(), Some(five()));
    assert_eq!(celled.leaf_cells(Start::Turn), 5);
}

#[test]
fn a_coarse_plan_solves_each_group_at_one_of_its_starts() {
    let dir = Scratch::new("p6-coarse-plan");
    let (bp, _) = blueprint(Kind::Coarse, &dir.0);
    let map = bp.game().group_map().unwrap();
    for start in [Start::Turn, Start::Flop] {
        let leaves = TableLeaves::new(&bp, start);
        let plan = leaves.leaf_plan(start);
        let groups = leaves.groups().unwrap();
        assert_eq!(plan.keys, groups.keys().copied().collect::<Vec<_>>());
        for ((&key, &rep), members) in plan.keys.iter().zip(&plan.solve_at).zip(groups.values()) {
            assert_eq!(map.group_of(rep), key);
            let leaf = leaves.leaf_at(rep).expect("a two-seat start");
            assert_eq!(leaf.node, rep);
            assert!(members.iter().any(|m| m.node == rep));
            // The members are in stack-to-pot order.
            assert!(members
                .windows(2)
                .all(|w| w[0].behind / w[0].pot <= w[1].behind / w[1].pot));
        }
    }
}

#[test]
fn a_plan_a_file_cannot_hold_is_refused() {
    let groups = |representative, representatives: Vec<u32>| {
        Some(LeafGroups {
            fingerprint: 7,
            representative,
            representatives,
        })
    };
    let ok = LeafPlan {
        keys: vec![1, 4],
        solve_at: vec![30, 12],
        groups: groups(Representative::MedianSpr, vec![30, 12]),
    };
    assert!(ok.check().is_ok());
    let bad = [
        // A key for each table.
        LeafPlan {
            solve_at: vec![30],
            ..ok.clone()
        },
        // Two tables keyed alike.
        LeafPlan {
            keys: vec![4, 4],
            ..ok.clone()
        },
        // The representatives are where the tables are solved.
        LeafPlan {
            groups: groups(Representative::MedianSpr, vec![12, 30]),
            ..ok.clone()
        },
        // Tables at every member are keyed by the member.
        LeafPlan {
            groups: groups(Representative::EveryMember, vec![30, 12]),
            ..ok.clone()
        },
        // Tables keyed by decision point are solved there.
        LeafPlan {
            groups: None,
            ..ok.clone()
        },
    ];
    for plan in bad {
        assert!(plan.check().is_err(), "{plan:?}");
    }
}
