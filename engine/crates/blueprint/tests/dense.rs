//! Pluribus's memory layout for table runs (`blueprint::dense`, `cfr::DenseLayout`) with the
//! full average everywhere (Kevin, 2 Dec 2026): an efficiency change, so every test here is
//! exact (ROADMAP section 13, condition (a): every regret and strategy sum bit for bit; (d):
//! stopped and resumed bit for bit).
//!
//! - On one thread the dense run is the index's: the same counters and draws, every regret
//!   and every strategy sum bit for bit, and the strategy file byte for byte with the same
//!   weights. On tables of 2, 3 and 6 players, with the cloud trainer's settings scaled down
//!   (integer regrets, the floor, linear weighting, pruning that fires) and plain floats,
//!   limps off and on, with the test bucketer's counts and with k200's bucket count after the
//!   flop.
//! - A dense run stopped and resumed twice is the run in one session: the same numbers, the
//!   same checkpoint and the same file, byte for byte.
//! - The first version's snapshot settings are read but refused for training, and its files
//!   (with a header's `snapshots`) still load.
//!
//! The ignored tests run the trainer itself (`TableRun`) on built tables (`BLUEPRINT_TABLES`,
//! as `tests/tables.rs`): the same in two sessions as in one, the same as the index run of
//! the same spec, `export` from the checkpoint, the cloud trainer's stages; and the index's
//! run on `six-lean` with 6 players at full size, at 100 big blinds without limps and at 50
//! with them (at 100 with them the dense arrays are 15.3 GB, more than a 15 GB container).

mod common;

use std::collections::HashMap;
use std::path::{Path, PathBuf};

use abstract_game::{preflop_class, Bucketer, Card, Street, TableGame, TableMenus};
use blueprint::{
    with_limp, DenseSettings, Export, FileGame, LimpRule, StrategyFile, TableBlueprint,
};
use cfr::{Mccfr, MccfrConfig, Sampling, Solver};
use common::{table_menus, Category};

/// The bits of each information set's regrets and strategy sums, by key.
type Numbers = HashMap<u64, (Vec<u64>, Vec<u64>)>;

const STACK: u32 = 10;

/// A bucketer with `self.0` buckets on each street after the flop (a hash of the cards, the
/// same for any order of them) and the 169 starting hands before it: k200's bucket count.
#[derive(Clone, Copy, Debug)]
struct Hashed(u64);

impl Bucketer for Hashed {
    fn num_buckets(&self, street: Street) -> u64 {
        if street == Street::Preflop {
            169
        } else {
            self.0
        }
    }

    fn bucket(&self, hole: [Card; 2], board: &[Card]) -> u64 {
        if board.is_empty() {
            return preflop_class(hole) as u64;
        }
        let mut hole = hole;
        hole.sort_unstable();
        let mut board = board.to_vec();
        board.sort_unstable();
        let mut x: u64 = 0xcbf2_9ce4_8422_2325;
        for &c in hole.iter().chain(&[u8::MAX]).chain(&board) {
            x ^= c as u64;
            x = x.wrapping_mul(0x0000_0100_0000_01b3);
        }
        (x ^ (x >> 29)) % self.0
    }
}

fn menus(limps: bool) -> TableMenus {
    with_limp(table_menus(), limps.then_some(LimpRule::Everyone))
}

fn game<B: Bucketer>(players: usize, limps: bool, bucketer: B) -> TableGame<B> {
    TableGame::new(players, STACK, &menus(limps), bucketer, 1 << 22).unwrap()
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
/// weighting, pruning that fires).
fn cloud(seed: u64) -> MccfrConfig {
    MccfrConfig::new(Sampling::External, seed)
        .compact(100.0)
        .regret_floor(-3.1e6)
        .linear(250, 4_000)
        .pruning(1_500, -2.0, 0.95)
}

fn floats(seed: u64) -> MccfrConfig {
    MccfrConfig::new(Sampling::External, seed)
}

fn iterations() -> u64 {
    if cfg!(debug_assertions) {
        2_000
    } else {
        6_000
    }
}

fn numbers<G: cfr::Game + Sync>(solver: &Mccfr<G>) -> Numbers {
    let mut out = HashMap::new();
    for part in 0..solver.set_parts() {
        solver.for_each_set_in(part, |key, regrets, sums| {
            let bits = |x: &[f64]| x.iter().map(|v| v.to_bits()).collect::<Vec<_>>();
            assert!(out.insert(key, (bits(regrets), bits(sums))).is_none());
        });
    }
    out
}

fn export<B: Bucketer + Sync>(solver: &Mccfr<TableGame<B>>) -> Export {
    StrategyFile::from_table_solver(solver, None, None, 0.0)
}

fn dense<B: Bucketer + Sync>(game: TableGame<B>, cfg: MccfrConfig) -> Mccfr<TableGame<B>> {
    let layout = game.dense_layout().expect("a table game has one");
    Mccfr::dense(game, cfg, layout)
}

/// What [`same_run`] counted.
#[derive(Debug, Default)]
struct Counted {
    sets: usize,
    /// Sets after the flop with a strategy sum that isn't zero: the average the first version
    /// of the layout didn't keep.
    later_sums: usize,
    /// Sets the index met with every number zero, which the dense layout can't tell from sets
    /// never reached.
    zero: usize,
}

/// `dense` ran as `indexed` did, bit for bit: the same iterations, counters and draws, every
/// regret and every strategy sum, no other sets, and the same strategy file byte for byte
/// with the same weights. The dense run holds the layout's arrays, sums for every slot.
fn same_run<B: Bucketer + Sync>(
    name: &str,
    indexed: &Mccfr<TableGame<B>>,
    dense: &Mccfr<TableGame<B>>,
) -> Counted {
    assert_eq!(indexed.iterations(), dense.iterations(), "{name}");
    assert_eq!(
        indexed.stats(),
        dense.stats(),
        "{name}: the same traversals"
    );
    let file = indexed.game().layout();
    let nodes = file.len() as u64;
    let (a, b) = (numbers(indexed), numbers(dense));
    let zero = |x: &[u64]| x.iter().all(|&v| f64::from_bits(v) == 0.0);
    let mut counted = Counted {
        sets: a.len(),
        ..Counted::default()
    };
    for (key, (regrets, sums)) in &a {
        match b.get(key) {
            Some((r, s)) => {
                assert_eq!(r, regrets, "{name}: regrets of {key}");
                assert_eq!(s, sums, "{name}: strategy sums of {key}");
                if file.block_street((key % nodes) as u32) > 0 && !zero(sums) {
                    counted.later_sums += 1;
                }
            }
            None => {
                counted.zero += 1;
                assert!(zero(regrets) && zero(sums), "{name}: {key}");
            }
        }
    }
    assert_eq!(b.len() + counted.zero, a.len(), "{name}: no other sets");
    let (x, y) = (export(indexed), export(dense));
    assert_eq!(x.file.to_bytes(), y.file.to_bytes(), "{name}: the file");
    let bits = |w: &[f64]| w.iter().map(|v| v.to_bits()).collect::<Vec<_>>();
    assert_eq!(bits(&x.weights), bits(&y.weights), "{name}: the weights");
    assert_eq!(x.from_regrets, y.from_regrets, "{name}");
    assert_eq!(x.file.header.snapshots, None, "{name}");
    // The memory: the layout's arrays, no index, a sum for every slot.
    let layout = dense.dense_layout().expect("dense");
    let m = dense.memory();
    assert_eq!(
        layout.sum_slots(),
        layout.slots(),
        "{name}: sums everywhere"
    );
    assert_eq!(m.slots as u64, layout.slots(), "{name}");
    assert_eq!(m.strategy_bytes as u64, 8 * layout.sum_slots(), "{name}");
    assert_eq!(m.index_bytes, 24 * layout.groups(), "{name}");
    assert_eq!(layout.groups(), file.len(), "{name}");
    counted
}

fn compare<B: Bucketer + Sync + Copy>(
    name: &str,
    players: usize,
    limps: bool,
    bucketer: B,
    cfg: MccfrConfig,
) -> Counted {
    let mut indexed = Mccfr::new(game(players, limps, bucketer), cfg);
    indexed.run(iterations());
    let mut dense = dense(game(players, limps, bucketer), cfg);
    dense.run(iterations());
    if cfg.pruning.is_some() {
        assert!(dense.stats().pruned_traversals > 0, "{name}: pruning fired");
    }
    let counted = same_run(name, &indexed, &dense);
    assert!(counted.later_sums > 100, "{name}: {counted:?}");
    counted
}

#[test]
fn on_one_thread_the_dense_run_is_the_index_run_bit_for_bit() {
    for players in [2, 3, 6] {
        for limps in [false, true] {
            let name = format!("{players} players, limps {limps}, cloud settings");
            compare(&name, players, limps, Category, cloud(11));
        }
    }
    compare("3 players, plain floats", 3, false, Category, floats(11));
    compare(
        "3 players, limps, plain floats",
        3,
        true,
        Category,
        floats(12),
    );
    // The limps are in the tree: more decision points with them, but heads-up, where the only
    // seat to limp first in is the small blind, whom the menu already lets limp.
    for players in [2, 3, 6] {
        let (off, on) = (
            game(players, false, Category).layout().len(),
            game(players, true, Category).layout().len(),
        );
        if players == 2 {
            assert_eq!(on, off);
        } else {
            assert!(on > off, "{players} players: {on} against {off}");
        }
    }
}

#[test]
fn with_k200s_bucket_count_the_dense_run_is_the_index_run_bit_for_bit() {
    for players in [2, 6] {
        for limps in [false, true] {
            let name = format!("{players} players, limps {limps}, 200 buckets");
            let counted = compare(&name, players, limps, Hashed(200), cloud(21));
            let layout = game(players, limps, Hashed(200)).dense_layout().unwrap();
            // Most of the layout is never reached in a short run: the dense arrays hold it
            // all, unwritten.
            assert!(
                (counted.sets as u64) < layout.info_sets(),
                "{name}: {counted:?}"
            );
        }
    }
}

#[test]
fn a_dense_run_stopped_and_resumed_is_the_run_in_one_session() {
    let dir = Scratch::new("resume");
    for (name, players, cfg) in [("3 players", 3, cloud(13)), ("6 players", 6, cloud(14))] {
        let make = || game(players, true, Category);
        let layout = make().dense_layout().unwrap();
        let n = iterations();
        let mut whole = dense(make(), cfg);
        whole.run(n);

        let path = dir.path().join(format!("{players}.ckpt"));
        let mut first = dense(make(), cfg);
        first.run(n / 3);
        first.save(&path).unwrap();
        let at_save = numbers(&first);
        drop(first);
        let mut second = Mccfr::resume_dense(make(), layout.clone(), &path).unwrap();
        assert_eq!(second.config(), &cfg, "{name}");
        assert_eq!(numbers(&second), at_save, "{name}: loading changes nothing");
        // Across the pruning warmup and linear weighting's steps.
        second.run(n / 3 + 1);
        second.save(&path).unwrap();
        drop(second);
        let mut third = Mccfr::resume_dense(make(), layout.clone(), &path).unwrap();
        third.run(n - third.iterations());
        assert_eq!(third.iterations(), n);
        assert_eq!(third.stats(), whole.stats(), "{name}");
        assert_eq!(numbers(&third), numbers(&whole), "{name}");
        let (a, b) = (
            dir.path().join(format!("{players}-a.ckpt")),
            dir.path().join(format!("{players}-b.ckpt")),
        );
        third.save(&a).unwrap();
        whole.save(&b).unwrap();
        assert_eq!(
            std::fs::read(&a).unwrap(),
            std::fs::read(&b).unwrap(),
            "{name}: the checkpoint"
        );
        assert_eq!(
            export(&third).file.to_bytes(),
            export(&whole).file.to_bytes(),
            "{name}: the file"
        );
        // And the index's layout refuses the dense checkpoint.
        assert!(Mccfr::resume(make(), &a).is_err(), "{name}");
    }
}

#[test]
fn the_first_versions_snapshot_settings_are_refused_and_its_files_still_load() {
    // Today's setting: `"dense": {}`.
    let today: DenseSettings = serde_json::from_str("{}").unwrap();
    assert_eq!(today, DenseSettings::default());
    assert!(today.check().is_ok());
    assert_eq!(serde_json::to_string(&today).unwrap(), "{}");
    // The first version's, from its specs and files: read, refused for training.
    let old: DenseSettings =
        serde_json::from_str(r#"{"first_snapshot": 3000, "snapshot_every": 2500}"#).unwrap();
    assert_eq!(old.first_snapshot, Some(3_000));
    let err = old.check().unwrap_err();
    assert!(err.contains("dropped"), "{err}");
    assert!(serde_json::from_str::<DenseSettings>(r#"{"every": 1}"#).is_err());
    // A file of the first version (its header lists the snapshots it averaged) loads.
    let dir = Scratch::new("old-file");
    let mut solver = dense(game(3, false, Category), cloud(5));
    solver.run(500);
    let mut file = export(&solver).file;
    file.header.snapshots = Some(vec![200, 400]);
    let path = dir.path().join("old.bps");
    file.save(&path).unwrap();
    let loaded = StrategyFile::load(&path).unwrap();
    assert_eq!(loaded.header.snapshots, Some(vec![200, 400]));
    assert_eq!(loaded.probs, file.probs);
    TableBlueprint::new(game(3, false, Category), loaded).unwrap();
}

/// The trainer itself on built tables (`BLUEPRINT_TABLES`, as `tests/tables.rs`): a dense
/// table run in two sessions is the run in one (checkpoint and strategy); the index run of
/// the same spec has the same regrets, sums and file; `export` from the checkpoint gives the
/// trainer's strategy; the cloud trainer writes its stages; the first version's snapshot
/// settings and a heads-up spec are refused.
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
                importance_weighted: false,
            }),
            ..Training::default()
        },
        ante: 0,
        rake: Default::default(),
        limp: Some(LimpRule::Everyone),
        share: None,
    };
    let mut spec = index_spec.clone();
    spec.training.dense = Some(DenseSettings::default());
    let (half, all) = (6_000, 12_000);
    let dir = |name: &str| base.path().join(name);

    // Two sessions, the second resumed from the checkpoint.
    let mut run = TableRun::open_with(spec.clone(), &dir("a"), buckets.clone()).unwrap();
    assert!(run.solver.dense_layout().is_some());
    run.train(half, None).unwrap();
    drop(run);
    let mut run = TableRun::open_with(spec.clone(), &dir("a"), buckets.clone()).unwrap();
    assert_eq!(run.solver.iterations(), half);
    run.train(all, None).unwrap();
    let resumed = run.export().unwrap();
    assert_eq!(resumed.file.header.snapshots, None);
    assert_eq!(resumed.file.header.table.as_ref(), Some(&spec));
    let m = run.solver.memory();
    let layout = run.solver.dense_layout().unwrap();
    assert_eq!(m.index_bytes, 24 * layout.groups());
    assert_eq!(layout.sum_slots(), layout.slots());
    assert_eq!(m.strategy_bytes as u64, 8 * layout.sum_slots());
    // No snapshot files.
    assert!(std::fs::read_dir(dir("a")).unwrap().all(|e| !e
        .unwrap()
        .file_name()
        .to_string_lossy()
        .starts_with("snapshot")));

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

    // The index run of the same spec: every regret and sum, and the file but for the spec
    // its header records.
    let mut indexed = TableRun::open_with(index_spec.clone(), &dir("c"), buckets.clone()).unwrap();
    indexed.train(all, None).unwrap();
    assert!(once.solver.stats().pruned_traversals > 0);
    let counted = same_run("trainer", &indexed.solver, &once.solver);
    assert!(counted.later_sums > 100, "{counted:?}");
    let index_file = indexed.export().unwrap();
    assert_eq!(index_file.file.probs, straight.file.probs);
    let bits = |w: &[f64]| w.iter().map(|v| v.to_bits()).collect::<Vec<_>>();
    assert_eq!(bits(&index_file.weights), bits(&straight.weights));
    let mut header = zeroed(&index_file.file);
    header.table = Some(spec.clone());
    assert_eq!(header, zeroed(&straight.file));

    // `export` from the checkpoint: the trainer's strategy.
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
    assert_eq!(exported.header.snapshots, None);

    // The cloud trainer: its stages with the layout's size, and the change over the whole
    // file as for the index.
    let mut cloud_spec = spec.clone();
    cloud_spec.training.threads = 2;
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
        assert!(s.get("change_scope").is_none(), "{s}");
        assert_eq!(s["dense"]["sum_slots"], s["dense"]["slots"], "{s}");
        let at = s["iterations"].as_u64().unwrap();
        let f = StrategyFile::load(&ckdir.join(format!("strategy-{at}.bps"))).unwrap();
        assert_eq!(f.header.snapshots, None);
    }
    assert!(stages[1]["change"].as_f64().unwrap() > 0.0);
    let file = StrategyFile::load(&ckdir.join("strategy.bps")).unwrap();
    assert_eq!(file.header.iterations, until);

    // The first version's settings: refused, by the trainer and by `export`.
    let mut old = spec.clone();
    old.training.dense = Some(DenseSettings {
        first_snapshot: Some(3_000),
        snapshot_every: Some(2_500),
    });
    let err = TableRun::open_with(old.clone(), &dir("e"), buckets.clone())
        .err()
        .expect("refused");
    assert!(err.to_string().contains("dropped"), "{err}");
    std::fs::write(dir("old.json"), serde_json::to_string(&old).unwrap()).unwrap();
    let refused = Command::new(env!("CARGO_BIN_EXE_blueprint"))
        .arg("export")
        .arg("--spec")
        .arg(dir("old.json"))
        .arg("--checkpoint")
        .arg(TableRun::checkpoint_path(&dir("a")))
        .arg("--out")
        .arg(dir("never.bps"))
        .output()
        .unwrap();
    assert!(!refused.status.success());
    assert!(String::from_utf8_lossy(&refused.stderr).contains("dropped"));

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

/// At full size on built tables: `six-lean` with 6 players, the cloud trainer's settings with
/// their weighting and pruning brought forward into a short run, one thread, at 100 big blinds
/// without limps and at `DENSE_FULL_LIMP_STACK` (50 by default) with everyone's limps: at 100
/// with them the dense arrays are 15.3 GB (`blueprint size`), more than the 15 GB container
/// this ran in; at 50, 5.2 GB. The dense run is the index's, every regret and sum, and the
/// file byte for byte (`DENSE_FULL_ITERATIONS`, 200,000 by default).
#[test]
#[ignore = "needs built tables: set BLUEPRINT_TABLES to their directory"]
fn on_built_tables_at_full_size_the_dense_run_is_the_index_run() {
    use std::sync::Arc;

    use blueprint::{build_table_game, Buckets, PruneSettings, TableSpec, Training};

    let Some(tables) = std::env::var_os("BLUEPRINT_TABLES") else {
        eprintln!("BLUEPRINT_TABLES is not set: nothing to check");
        return;
    };
    let iterations: u64 = std::env::var("DENSE_FULL_ITERATIONS")
        .ok()
        .map(|s| s.parse().unwrap())
        .unwrap_or(200_000);
    let limp_stack: u32 = std::env::var("DENSE_FULL_LIMP_STACK")
        .ok()
        .map(|s| s.parse().unwrap())
        .unwrap_or(50);
    let buckets = Arc::new(Buckets::load(Path::new(&tables)).unwrap());
    for (stack_bb, limp) in [(100, None), (limp_stack, Some(LimpRule::Everyone))] {
        let spec = TableSpec {
            players: 6,
            stack_bb,
            menu: "six-lean".into(),
            abstraction: PathBuf::from(&tables),
            training: Training {
                seed: 1,
                threads: 1,
                linear: Some([iterations / 40, iterations / 2]),
                pruning: Some(PruneSettings {
                    warmup: iterations / 4,
                    threshold: -3.0e6,
                    probability: 0.95,
                    importance_weighted: false,
                }),
                ..Training::default()
            },
            ante: 0,
            rake: Default::default(),
            limp,
            share: None,
        };
        let name = format!("six-lean {stack_bb}bb, limp {limp:?}, {iterations} iterations");
        let cfg = spec.training.mccfr_config();
        let game = || build_table_game(&spec, buckets.clone()).unwrap();
        let started = std::time::Instant::now();
        let mut indexed = Mccfr::new(game(), cfg);
        indexed.run(iterations);
        let index_seconds = started.elapsed().as_secs_f64();
        let started = std::time::Instant::now();
        let mut dense = dense(game(), cfg);
        dense.run(iterations);
        let dense_seconds = started.elapsed().as_secs_f64();
        assert!(dense.stats().pruned_traversals > 0, "{name}: pruning fired");
        let counted = same_run(&name, &indexed, &dense);
        eprintln!(
            "{name}: {} sets met, {} with sums after the flop, {} zero; {index_seconds:.1} s \
             with the index, {dense_seconds:.1} s dense",
            counted.sets, counted.later_sums, counted.zero
        );
        assert!(counted.later_sums > 10_000, "{name}: {counted:?}");
    }
}
