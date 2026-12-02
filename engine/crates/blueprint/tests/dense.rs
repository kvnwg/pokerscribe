//! Pluribus's memory layout for table runs (`blueprint::dense`, `cfr::DenseLayout`): an
//! efficiency change, so every test here is exact.
//!
//! - Where the algorithm is unchanged the run is unchanged: on one thread every regret,
//!   every preflop strategy sum, every counter and every draw is the index's, bit for bit.
//! - Where it necessarily differs (no average after the flop), the strategy file differs
//!   there only: preflop it is the index's byte for byte; after the flop it holds the current
//!   strategy (the index run's own regrets, matched), and an export averages the snapshots.
//! - Snapshots are the solver at their iteration, and taking them changes nothing.
//! - The averaged file is the plain mean of the snapshots, computed here independently, and
//!   play (`TableBlueprint`) reads exactly the file's strategy.
//! - A run that stops and resumes, even between the save at a snapshot and its file, ends
//!   with the same checkpoint, snapshots and strategy, byte for byte.
//!
//! The games are the test bucketer's (`common::Category`); the ignored test at the end runs
//! the trainer itself (`TableRun`) on built tables (`BLUEPRINT_TABLES`, as `tests/tables.rs`).

mod common;

use std::collections::HashMap;
use std::path::{Path, PathBuf};

use abstract_game::TableGame;
use blueprint::{
    decode, quantize, snapshot_name, snapshots_in, DenseSettings, Export, FileGame, Snapshots,
    StrategyFile, TableBlueprint,
};
use cfr::{Checkpoints, Mccfr, MccfrConfig, Sampling, Solver};
use common::{table, Category};

type Table = TableGame<Category>;

/// The bits of each information set's regrets and strategy sums, by key.
type Numbers = HashMap<u64, (Vec<u64>, Vec<u64>)>;

const PLAYERS: usize = 3;
const STACK: u32 = 10;

fn game() -> Table {
    table(PLAYERS, STACK)
}

/// A scratch directory, removed at the end.
struct Scratch(PathBuf);

impl Scratch {
    fn new(name: &str) -> Scratch {
        let dir =
            std::env::temp_dir().join(format!("blueprint-dense-{name}-{}", std::process::id()));
        let _ = std::fs::remove_dir_all(&dir);
        std::fs::create_dir_all(&dir).unwrap();
        Scratch(dir)
    }
    fn path(&self) -> &Path {
        &self.0
    }
}

impl Drop for Scratch {
    fn drop(&mut self) {
        let _ = std::fs::remove_dir_all(&self.0);
    }
}

/// The cloud trainer's settings scaled down (integer regrets with Pluribus's floor, linear
/// weighting, pruning that fires), and plain floats.
fn configs() -> Vec<(&'static str, MccfrConfig)> {
    let es = MccfrConfig::new(Sampling::External, 11);
    vec![
        ("floats", es),
        (
            "integers-linear-pruning",
            es.compact(100.0)
                .regret_floor(-3.1e6)
                .linear(250, 4_000)
                .pruning(1_500, -2.0, 0.95),
        ),
    ]
}

fn dense(cfg: MccfrConfig) -> Mccfr<Table> {
    let layout = game().dense_layout().expect("a table game has one");
    Mccfr::dense(game(), cfg, layout)
}

fn numbers(solver: &Mccfr<Table>) -> Numbers {
    let mut out = HashMap::new();
    for part in 0..solver.set_parts() {
        solver.for_each_set_in(part, |key, regrets, sums| {
            let bits = |x: &[f64]| x.iter().map(|v| v.to_bits()).collect::<Vec<_>>();
            assert!(out.insert(key, (bits(regrets), bits(sums))).is_none());
        });
    }
    out
}

fn export(solver: &Mccfr<Table>) -> Export {
    StrategyFile::from_table_solver(solver, None, None, 0.0)
}

/// The street of the information set with `key`.
fn street(key: u64) -> usize {
    let layout = game().layout();
    layout.street((key % layout.len() as u64) as u32)
}

#[test]
fn where_the_algorithm_is_the_same_the_run_is_the_same() {
    for (name, cfg) in configs() {
        let mut indexed = Mccfr::new(game(), cfg);
        indexed.run(6_000);
        let mut dense = dense(cfg);
        dense.run(6_000);
        assert_eq!(indexed.iterations(), dense.iterations(), "{name}");
        // The same traversals: the same draws, nodes and pruning.
        assert_eq!(indexed.stats(), dense.stats(), "{name}");
        if cfg.pruning.is_some() {
            assert!(dense.stats().pruned_traversals > 0, "{name}: pruning fired");
        }
        let (a, b) = (numbers(&indexed), numbers(&dense));
        let (mut preflop, mut later, mut missing) = (0, 0, 0);
        for (key, (regrets, sums)) in &a {
            let first = street(*key) == 0;
            match b.get(key) {
                Some((r, s)) => {
                    assert_eq!(r, regrets, "{name}: regrets of {key}");
                    if first {
                        assert_eq!(s, sums, "{name}: preflop sums of {key}");
                        preflop += 1;
                    } else {
                        assert!(s.is_empty(), "{name}: {key} keeps no sums after the flop");
                        later += 1;
                    }
                }
                None => {
                    // The dense layout can't tell a set whose numbers are all zero from one
                    // never reached.
                    missing += 1;
                    let zero = |x: &[u64]| x.iter().all(|&v| f64::from_bits(v) == 0.0);
                    assert!(zero(regrets) && (!first || zero(sums)), "{name}: {key}");
                }
            }
        }
        assert_eq!(b.len() + missing, a.len(), "{name}: no other sets");
        assert!(preflop > 100 && later > 1_000, "{name}: {preflop} {later}");
        // The memory: the layout's arrays, no index, sums preflop only.
        let (m, layout) = (dense.memory(), game().dense_layout().unwrap());
        assert_eq!(m.slots as u64, layout.slots());
        assert_eq!(m.strategy_bytes as u64, 8 * layout.sum_slots());
        assert_eq!(m.index_bytes, 24 * layout.groups());
        let file = game().layout();
        assert_eq!(layout.groups(), file.len());
        let slots = |first: bool| -> u64 {
            (0..file.len() as u32)
                .filter(|&n| (file.street(n) == 0) == first)
                .map(|n| file.buckets_at(n) * file.actions(n) as u64)
                .sum()
        };
        assert_eq!(layout.slots(), slots(true) + slots(false));
        assert_eq!(layout.sum_slots(), slots(true), "{name}: sums preflop only");
    }
}

#[test]
fn the_file_differs_only_after_the_flop_where_it_holds_the_current_strategy() {
    for (name, cfg) in configs() {
        let mut indexed = Mccfr::new(game(), cfg);
        indexed.run(6_000);
        let mut dense = dense(cfg);
        dense.run(6_000);
        let (ei, ed) = (export(&indexed), export(&dense));
        let regrets = numbers(&indexed);
        let layout = game().layout();
        let nodes = layout.len() as u64;
        let first = layout.first_info_sets();
        let (mut same_preflop, mut differ_later, mut out) = (0, 0, Vec::new());
        for node in 0..nodes as u32 {
            let a = layout.actions(node);
            for bucket in 0..layout.buckets_at(node) {
                let at = layout.start(node, bucket);
                let (x, y) = (&ei.file.probs[at..at + a], &ed.file.probs[at..at + a]);
                // Its key, and its place among all sets (for its weight).
                let set = node as u64 + bucket * nodes;
                let weight = (first[node as usize] + bucket) as usize;
                if layout.street(node) == 0 {
                    assert_eq!(x, y, "{name}: preflop {node} {bucket}");
                    assert_eq!(
                        ei.weights[weight].to_bits(),
                        ed.weights[weight].to_bits(),
                        "{name}"
                    );
                    same_preflop += 1;
                    continue;
                }
                // After the flop: regret matching on the index run's own regrets.
                out.clear();
                out.resize(a, 0u16);
                if let Some((r, _)) = regrets.get(&set) {
                    let positive: Vec<f64> =
                        r.iter().map(|&b| f64::from_bits(b).max(0.0)).collect();
                    quantize(&positive, &mut out);
                }
                assert_eq!(y, &out[..], "{name}: current strategy at {node} {bucket}");
                assert_eq!(ed.weights[weight], 0.0, "{name}: no sums, no weight");
                differ_later += (x != y) as u64;
            }
        }
        assert!(
            same_preflop > 0 && differ_later > 100,
            "{name}: {differ_later}"
        );
        // The same file otherwise: format, game, sizes, iterations.
        assert_eq!(ei.file.probs.len(), ed.file.probs.len());
        assert_eq!(
            ei.file.header.snapshots, None,
            "{name}: index files are as before"
        );
        assert_eq!(ed.file.header.snapshots, Some(vec![]), "{name}");
        let (mut hi, mut hd) = (ei.file.header.clone(), ed.file.header.clone());
        (hi.visited, hd.visited, hd.snapshots) = (0, 0, None);
        assert_eq!(hi, hd, "{name}");
    }
}

/// The plain mean of the snapshots after the flop, over the snapshots that reached each
/// set, from the files themselves; the current strategy where none did; preflop `current`.
fn mean_of(current: &StrategyFile, files: &[StrategyFile]) -> Vec<u16> {
    let layout = game().layout();
    let mut out = current.probs.clone();
    let mut weights = Vec::new();
    for node in 0..layout.len() as u32 {
        if layout.street(node) == 0 {
            continue;
        }
        let a = layout.actions(node);
        for bucket in 0..layout.buckets_at(node) {
            let at = layout.start(node, bucket);
            weights.clear();
            weights.resize(a, 0.0);
            let mut reached = 0;
            for f in files {
                let p = &f.probs[at..at + a];
                if p.iter().any(|&q| q > 0) {
                    reached += 1;
                    for (w, &q) in weights.iter_mut().zip(p) {
                        *w += q as f64 / f64::from(u16::MAX);
                    }
                }
            }
            if reached > 0 {
                for w in &mut weights {
                    *w /= reached as f64;
                }
                quantize(&weights, &mut out[at..at + a]);
            }
        }
    }
    out
}

/// [`mean_of`] as the export computes it: each set's stored integers summed over the
/// snapshots, then rounded once.
fn exact_mean_of(current: &StrategyFile, files: &[StrategyFile]) -> Vec<u16> {
    let layout = game().layout();
    let mut out = current.probs.clone();
    for node in (0..layout.len() as u32).filter(|&n| layout.street(n) > 0) {
        let a = layout.actions(node);
        for bucket in 0..layout.buckets_at(node) {
            let at = layout.start(node, bucket);
            let sums: Vec<f64> = (0..a)
                .map(|i| files.iter().map(|f| f.probs[at + i] as u64).sum::<u64>() as f64)
                .collect();
            if sums.iter().any(|&s| s > 0.0) {
                quantize(&sums, &mut out[at..at + a]);
            }
        }
    }
    out
}

#[test]
fn snapshots_are_the_solver_at_their_iteration_and_the_export_is_their_mean() {
    let (_, cfg) = configs().pop().unwrap();
    let dir = Scratch::new("snapshots");
    let settings = DenseSettings {
        first_snapshot: 1_000,
        snapshot_every: 1_500,
    };
    let snaps = Snapshots::new(settings, dir.path());
    let mut solver = dense(cfg);
    let report = snaps.train(&mut solver, 6_000, None, export).unwrap();
    assert_eq!(report.stop, cfr::Stop::Finished);
    let points = vec![1_000, 2_500, 4_000, 5_500];
    assert_eq!(snapshots_in(dir.path()).unwrap(), points);
    assert_eq!(settings.upto(6_000), points);

    // Each snapshot is the solver at its iteration, and stopping there changed nothing.
    let mut plain = dense(cfg);
    let mut files = Vec::new();
    for &t in &points {
        plain.run(t - plain.iterations());
        let f = StrategyFile::load(&dir.path().join(snapshot_name(t))).unwrap();
        assert_eq!(f.header.iterations, t);
        assert_eq!(f.header.snapshots, Some(vec![]));
        assert_eq!(f.probs, export(&plain).file.probs, "snapshot at {t}");
        files.push(f);
    }
    plain.run(6_000 - plain.iterations());
    assert_eq!(numbers(&plain), numbers(&solver));
    assert_eq!(plain.stats(), solver.stats());

    // The export: the mean of the snapshots after the flop, the average preflop.
    let current = export(&solver);
    let averaged = snaps.average(solver.game(), export(&solver)).unwrap();
    let want = mean_of(&current.file, &files);
    // The mean here is in floats: a rounding apart at most, a unit of 65,535 a set.
    let layout = game().layout();
    let (mut exact, mut off_by_one, mut sets_moved) = (0, 0, 0);
    for node in 0..layout.len() as u32 {
        let a = layout.actions(node);
        for bucket in 0..layout.buckets_at(node) {
            let at = layout.start(node, bucket);
            let (x, y) = (&averaged.file.probs[at..at + a], &want[at..at + a]);
            if layout.street(node) == 0 {
                assert_eq!(x, &current.file.probs[at..at + a], "preflop is the average");
            }
            let gap = x.iter().zip(y).map(|(&p, &q)| p.abs_diff(q)).max().unwrap();
            assert!(gap <= 1, "{node} {bucket}: {x:?} against {y:?}");
            if gap == 0 {
                exact += 1;
            } else {
                off_by_one += 1;
            }
            sets_moved += (x != &current.file.probs[at..at + a]) as u64;
        }
    }
    assert!(
        exact > 50 * off_by_one,
        "{exact} exact, {off_by_one} a unit apart"
    );
    assert!(sets_moved > 100);
    let visited = (0..layout.len() as u32)
        .flat_map(|n| (0..layout.buckets_at(n)).map(move |b| (n, b)))
        .filter(|&(n, b)| {
            let at = layout.start(n, b);
            averaged.file.probs[at..at + layout.actions(n)]
                .iter()
                .any(|&q| q > 0)
        })
        .count() as u64;
    assert_eq!(averaged.file.header.visited, visited);
    assert_eq!(averaged.file.header.snapshots, Some(points.clone()));
    assert!(averaged.from_regrets < current.from_regrets);

    // Exactly: the snapshot's integers summed and rounded once, set by set.
    assert_eq!(averaged.file.probs, exact_mean_of(&current.file, &files));

    // Play reads the file's strategy, set by set.
    let saved = dir.path().join("strategy.bps");
    averaged.file.save(&saved).unwrap();
    let loaded = StrategyFile::load(&saved).unwrap();
    assert_eq!(loaded.probs, averaged.file.probs);
    assert_eq!(loaded.header, averaged.file.header);
    let play = TableBlueprint::new(game(), loaded).unwrap();
    let mut probs = Vec::new();
    for node in 0..layout.len() as u32 {
        let a = layout.actions(node);
        for bucket in 0..layout.buckets_at(node) {
            let at = layout.start(node, bucket);
            probs.resize(a, 0.0);
            decode(&averaged.file.probs[at..at + a], &mut probs);
            let got = play.strategy(node, bucket);
            assert_eq!(
                got.iter().map(|x| x.to_bits()).collect::<Vec<_>>(),
                probs.iter().map(|x| x.to_bits()).collect::<Vec<_>>(),
                "{node} {bucket}"
            );
        }
    }
}

#[test]
fn the_snapshot_due_now_is_the_solver_itself() {
    let (_, cfg) = configs().pop().unwrap();
    let dir = Scratch::new("due-now");
    let settings = DenseSettings {
        first_snapshot: 1_000,
        snapshot_every: 1_000,
    };
    let snaps = Snapshots::new(settings, dir.path());
    let mut solver = dense(cfg);
    snaps.train(&mut solver, 3_000, None, export).unwrap();
    let with_file = snaps.average(solver.game(), export(&solver)).unwrap();
    // All three snapshots, the one at 3,000 included.
    let files: Vec<StrategyFile> = [1_000, 2_000, 3_000]
        .iter()
        .map(|&t| StrategyFile::load(&dir.path().join(snapshot_name(t))).unwrap())
        .collect();
    let current = export(&solver).file;
    assert_eq!(with_file.file.probs, exact_mean_of(&current, &files));
    assert_ne!(
        with_file.file.probs,
        exact_mean_of(&current, &files[..2]),
        "the snapshot at 3,000 counts"
    );
    assert_eq!(
        with_file.file.header.snapshots,
        Some(vec![1_000, 2_000, 3_000])
    );
    // A stop between the save at 3,000 and its snapshot file: the export is the same.
    let last = dir.path().join(snapshot_name(3_000));
    std::fs::remove_file(&last).unwrap();
    let without = snaps.average(solver.game(), export(&solver)).unwrap();
    assert_eq!(with_file.file.probs, without.file.probs);
    assert_eq!(with_file.file.header, without.file.header);
    // Before the first snapshot: the current strategy after the flop, no snapshots.
    let mut early = dense(cfg);
    early.run(999);
    let before = snaps.average(early.game(), export(&early)).unwrap();
    assert_eq!(before.file.probs, export(&early).file.probs);
    assert_eq!(before.file.header.snapshots, Some(vec![]));
    // And catching up writes the missing file, the solver's export.
    assert!(snaps.catch_up(&solver, export).unwrap());
    assert!(!snaps.catch_up(&solver, export).unwrap(), "only once");
    assert_eq!(
        StrategyFile::load(&last).unwrap().probs,
        export(&solver).file.probs
    );
}

#[test]
fn a_dense_run_resumes_bit_for_bit_even_between_a_save_and_its_snapshot() {
    let (_, cfg) = configs().pop().unwrap();
    let settings = DenseSettings {
        first_snapshot: 1_000,
        snapshot_every: 1_500,
    };
    let (a, b) = (Scratch::new("resume-a"), Scratch::new("resume-b"));
    let ckpt = |d: &Scratch| d.path().join("checkpoint.ckpt");
    let layout = game().dense_layout().unwrap();

    // In one go.
    let snaps = Snapshots::new(settings, a.path());
    let mut whole = dense(cfg);
    snaps
        .train(&mut whole, 6_000, Some(&Checkpoints::new(ckpt(&a))), export)
        .unwrap();
    let whole_export = snaps.average(whole.game(), export(&whole)).unwrap();

    // In three sessions: to 2,000 (between snapshots), to 4,000 (a snapshot, whose file is
    // then lost, as if the machine went between the save and the file), to 6,000.
    let snaps = Snapshots::new(settings, b.path());
    let saves = Checkpoints::new(ckpt(&b));
    let mut first = dense(cfg);
    snaps
        .train(&mut first, 2_000, Some(&saves), export)
        .unwrap();
    drop(first);
    let mut second = Mccfr::resume_dense(game(), layout.clone(), ckpt(&b)).unwrap();
    assert_eq!(second.iterations(), 2_000);
    snaps
        .train(&mut second, 4_000, Some(&saves), export)
        .unwrap();
    drop(second);
    std::fs::remove_file(b.path().join(snapshot_name(4_000))).unwrap();
    let mut third = Mccfr::resume_dense(game(), layout.clone(), ckpt(&b)).unwrap();
    snaps
        .train(&mut third, 6_000, Some(&saves), export)
        .unwrap();
    let pieces_export = snaps.average(third.game(), export(&third)).unwrap();

    // The same checkpoint, byte for byte; the same snapshot files; the same strategy.
    assert_eq!(
        std::fs::read(ckpt(&a)).unwrap(),
        std::fs::read(ckpt(&b)).unwrap()
    );
    assert_eq!(
        snapshots_in(a.path()).unwrap(),
        snapshots_in(b.path()).unwrap()
    );
    for t in snapshots_in(a.path()).unwrap() {
        let name = snapshot_name(t);
        assert_eq!(
            std::fs::read(a.path().join(&name)).unwrap(),
            std::fs::read(b.path().join(&name)).unwrap(),
            "{name}"
        );
    }
    assert_eq!(whole_export.file.to_bytes(), pieces_export.file.to_bytes());
    assert_eq!(whole_export.from_regrets, pieces_export.from_regrets);
}

#[test]
fn snapshots_of_another_game_or_damaged_are_refused_and_missing_ones_left_out() {
    let (_, cfg) = configs().pop().unwrap();
    let settings = DenseSettings {
        first_snapshot: 500,
        snapshot_every: 500,
    };
    let dir = Scratch::new("refused");
    let snaps = Snapshots::new(settings, dir.path());
    let mut solver = dense(cfg);
    snaps.train(&mut solver, 1_200, None, export).unwrap();
    let average = |s: &Mccfr<Table>| snaps.average(s.game(), export(s));
    assert!(average(&solver).is_ok());

    // A snapshot missing (lost with a machine): left out, and named.
    let p = dir.path().join(snapshot_name(500));
    let kept = std::fs::read(&p).unwrap();
    assert!(snaps.missing(1_200).is_empty());
    std::fs::remove_file(&p).unwrap();
    assert_eq!(snaps.missing(1_200), vec![500]);
    let without = average(&solver).unwrap();
    assert_eq!(without.file.header.snapshots, Some(vec![1_000]));
    let only = StrategyFile::load(&dir.path().join(snapshot_name(1_000))).unwrap();
    assert_eq!(
        without.file.probs,
        mean_of(&export(&solver).file, std::slice::from_ref(&only)),
        "the mean of the one left: that snapshot wherever it reached"
    );
    // Damaged.
    let mut bytes = kept.clone();
    let at = bytes.len() - 20;
    bytes[at] ^= 1;
    std::fs::write(&p, &bytes).unwrap();
    let err = average(&solver).err().expect("refused");
    assert!(err.to_string().contains("checksum"), "{err}");
    // Not a snapshot: a file of a run with the index.
    let mut indexed = Mccfr::new(game(), cfg);
    indexed.run(500);
    export(&indexed).file.save(&p).unwrap();
    let err = average(&solver).err().expect("refused");
    assert!(err.to_string().contains("not a snapshot"), "{err}");
    // Of another game.
    let other_game = table(PLAYERS, STACK + 2);
    let layout = other_game.dense_layout().unwrap();
    let mut other = Mccfr::dense(other_game, cfg, layout);
    other.run(500);
    StrategyFile::from_table_solver(&other, None, None, 0.0)
        .file
        .save(&p)
        .unwrap();
    let err = average(&solver).err().expect("refused");
    assert!(err.to_string().contains("another game"), "{err}");
    std::fs::write(&p, &kept).unwrap();
    assert!(average(&solver).is_ok());
}

/// The trainer itself on built tables (`BLUEPRINT_TABLES`, as `tests/tables.rs`): a dense
/// table run in two sessions is the run in one (checkpoint, snapshots and strategy); the
/// index run of the same spec has the same regrets and the same file preflop; `export`
/// from the checkpoint gives the trainer's strategy; the cloud trainer writes its stages
/// with the snapshots; a heads-up spec is refused.
#[test]
#[ignore = "needs built tables: set BLUEPRINT_TABLES to their directory"]
fn the_trainer_runs_the_dense_layout_on_built_tables() {
    use std::process::Command;
    use std::sync::Arc;

    use blueprint::{Buckets, PruneSettings, Run, Spec, TableRun, TableSpec, Training};

    let Some(tables) = std::env::var_os("BLUEPRINT_TABLES") else {
        eprintln!("BLUEPRINT_TABLES is not set: nothing to check");
        return;
    };
    let tables = PathBuf::from(tables);
    let buckets = Arc::new(Buckets::load(&tables).unwrap());
    let base = Scratch::new("trainer");
    let settings = DenseSettings {
        first_snapshot: 3_000,
        snapshot_every: 2_500,
    };
    let index_spec = TableSpec {
        players: 3,
        stack_bb: 10,
        menu: "minimal".into(),
        abstraction: tables.clone(),
        training: Training {
            threads: 1,
            linear: Some([1_000, 8_000]),
            pruning: Some(PruneSettings {
                warmup: 4_000,
                threshold: -2.0,
                probability: 0.95,
            }),
            ..Training::default()
        },
        ante: 0,
        rake: Default::default(),
        limp: None,
    };
    let mut spec = index_spec.clone();
    spec.training.dense = Some(settings);
    let (half, all) = (6_000, 12_000);
    let dir = |name: &str| base.path().join(name);

    // Two sessions, the second resumed from the checkpoint.
    let mut run = TableRun::open_with(spec.clone(), &dir("a"), buckets.clone()).unwrap();
    assert!(run.solver.dense_layout().is_some());
    assert_eq!(run.snapshots().unwrap().settings, settings);
    run.train(half, None).unwrap();
    drop(run);
    let mut run = TableRun::open_with(spec.clone(), &dir("a"), buckets.clone()).unwrap();
    assert_eq!(run.solver.iterations(), half);
    run.train(all, None).unwrap();
    let resumed = run.export().unwrap();
    let points = settings.upto(all);
    assert_eq!(points, vec![3_000, 5_500, 8_000, 10_500]);
    assert_eq!(snapshots_in(&dir("a")).unwrap(), points);
    assert_eq!(resumed.file.header.snapshots, Some(points.clone()));
    assert_eq!(resumed.file.header.table.as_ref(), Some(&spec));
    let m = run.solver.memory();
    let layout = run.solver.dense_layout().unwrap();
    assert_eq!(m.index_bytes, 24 * layout.groups());
    assert_eq!(m.strategy_bytes as u64, 8 * layout.sum_slots());

    // One session.
    let mut once = TableRun::open_with(spec.clone(), &dir("b"), buckets.clone()).unwrap();
    once.train(all, None).unwrap();
    let straight = once.export().unwrap();
    assert_eq!(
        resumed.file.probs, straight.file.probs,
        "a resume changes nothing"
    );
    let zeroed = |f: &StrategyFile| {
        let mut h = f.header.clone();
        h.train_seconds = 0.0;
        h
    };
    assert_eq!(zeroed(&resumed.file), zeroed(&straight.file));
    assert_eq!(
        std::fs::read(TableRun::checkpoint_path(&dir("a"))).unwrap(),
        std::fs::read(TableRun::checkpoint_path(&dir("b"))).unwrap()
    );
    for &t in &points {
        let load = |d: &str| StrategyFile::load(&dir(d).join(snapshot_name(t))).unwrap();
        let (x, y) = (load("a"), load("b"));
        assert_eq!(x.probs, y.probs, "snapshot {t}");
        assert_eq!(zeroed(&x), zeroed(&y), "snapshot {t}");
    }

    // The index run of the same spec: the same regrets, the same preflop sums and file.
    let mut indexed = TableRun::open_with(index_spec.clone(), &dir("c"), buckets.clone()).unwrap();
    indexed.train(all, None).unwrap();
    assert_eq!(indexed.solver.stats(), once.solver.stats());
    assert!(once.solver.stats().pruned_traversals > 0);
    let file_layout = once.solver.game().layout();
    let nodes = file_layout.len() as u64;
    let collect = |s: &Mccfr<blueprint::TableBlueprintGame>| {
        let mut out = HashMap::new();
        for part in 0..s.set_parts() {
            s.for_each_set_in(part, |key, r, sums| {
                let bits = |x: &[f64]| x.iter().map(|v| v.to_bits()).collect::<Vec<_>>();
                out.insert(key, (bits(r), bits(sums)));
            });
        }
        out
    };
    let (a, b) = (collect(&indexed.solver), collect(&once.solver));
    for (key, (r, s)) in &b {
        let (ir, is) = &a[key];
        assert_eq!(r, ir, "regrets of {key}");
        if file_layout.street((key % nodes) as u32) == 0 {
            assert_eq!(s, is, "preflop sums of {key}");
        }
    }
    let index_file = indexed.export().unwrap().file;
    assert_eq!(index_file.header.snapshots, None);
    for node in (0..nodes as u32).filter(|&n| file_layout.street(n) == 0) {
        let (from, to) = (
            file_layout.start(node, 0),
            file_layout.start(node, 0)
                + (file_layout.buckets_at(node) as usize) * file_layout.actions(node),
        );
        assert_eq!(index_file.probs[from..to], straight.file.probs[from..to]);
    }

    // `export` from the checkpoint: the trainer's strategy, snapshots read from the
    // checkpoint's directory.
    let out = dir("exported.bps");
    let status = Command::new(env!("CARGO_BIN_EXE_blueprint"))
        .arg("export")
        .arg("--spec")
        .arg(dir("a").join("spec.json"))
        .arg("--checkpoint")
        .arg(TableRun::checkpoint_path(&dir("a")))
        .arg("--out")
        .arg(&out)
        .status()
        .unwrap();
    assert!(status.success());
    let exported = StrategyFile::load(&out).unwrap();
    assert_eq!(exported.probs, resumed.file.probs);
    assert_eq!(exported.header.snapshots, Some(points.clone()));

    // The cloud trainer: stages carry their snapshots, the change is measured preflop.
    let mut cloud_spec = spec.clone();
    cloud_spec.training.threads = 2;
    cloud_spec.training.dense = Some(DenseSettings {
        first_snapshot: 20_000,
        snapshot_every: 20_000,
    });
    let until = 160_000u64;
    let config = dir("config.json");
    std::fs::write(
        &config,
        serde_json::json!({"spec": cloud_spec, "until": until, "every_minutes": 0.005,
                           "strategies": {"first": 40_000, "factor": 2}})
        .to_string(),
    )
    .unwrap();
    let ckdir = dir("ck");
    let out = Command::new(env!("CARGO_BIN_EXE_blueprint"))
        .arg("--config")
        .arg(&config)
        .arg("--checkpoint-dir")
        .arg(&ckdir)
        .output()
        .unwrap();
    assert!(
        out.status.success(),
        "{}",
        String::from_utf8_lossy(&out.stderr)
    );
    let text = String::from_utf8(out.stdout).unwrap();
    let lines: Vec<serde_json::Value> = text
        .lines()
        .map(|l| serde_json::from_str(l).unwrap())
        .collect();
    let stages: Vec<&serde_json::Value> = lines.iter().filter(|v| v["event"] == "stage").collect();
    assert_eq!(stages.len(), 3);
    for s in &stages {
        assert_eq!(s["change_scope"], "preflop");
        let at = s["iterations"].as_u64().unwrap();
        let want = cloud_spec.training.dense.unwrap().upto(at);
        assert_eq!(s["dense"]["snapshots"], serde_json::json!(want));
        let f = StrategyFile::load(&ckdir.join(format!("strategy-{at}.bps"))).unwrap();
        assert_eq!(f.header.snapshots, Some(want));
    }
    assert!(stages[1]["change"].as_f64().unwrap() > 0.0);
    assert_eq!(
        snapshots_in(&ckdir).unwrap(),
        cloud_spec.training.dense.unwrap().upto(until)
    );
    let file = StrategyFile::load(&ckdir.join("strategy.bps")).unwrap();
    assert_eq!(file.header.iterations, until);
    assert_eq!(file.header.snapshots.as_ref().map(|s| s.len()), Some(8));

    // Heads-up: refused.
    let heads_up = Spec {
        stack_bb: 10,
        menu: "minimal".into(),
        abstraction: tables.clone(),
        training: spec.training.clone(),
        ante: 0,
        rake: Default::default(),
    };
    let err = Run::open_with(heads_up, &dir("d"), buckets.clone())
        .err()
        .expect("refused");
    assert!(err.to_string().contains("table runs only"), "{err}");
}
