//! Part 3 (dense training layout indexed by group) of
//! `docs/research/runs/s1b/blueprint2/INTERFACES.md`: the contract, un-gated by part 3.
//!
//! - The dense layout of a shared game has a group per storage group (its sets, actions and
//!   seat), so a dense key is the game's information set key.
//! - A permuted identity trains dense as the unshared game does, number for number, on two,
//!   three and six seats, with the small blind's limp and with every seat's, with the
//!   defaults and with the cloud trainer's settings (integer regrets, the floor, linear
//!   weighting, pruning: ROADMAP 13 (1)(a); review finding 6 of #242).
//! - A shared game trains dense as it trains on the index, every regret and strategy sum bit
//!   for bit, and exports the same file byte for byte (ROADMAP 13 (a)), on the same games and
//!   settings.
//! - A shared dense run stopped and resumed twice is the run in one session, checkpoint and
//!   file byte for byte (ROADMAP 13 (d)); a checkpoint is refused by another layout.
//! - Unshared runs are unchanged: `tests/bp2_golden.rs` and `tests/dense.rs` stay green.
//!
//! Part 3 adds (after the contract): a shared layout has each street's buckets with uneven
//! counts and trains as the index there; a shared run's memory counts groups; a map changed
//! between stop and resume is refused by the groups record beside the checkpoint
//! (`groups.json`, review finding 9 of #242), with either layout, though the checkpoint alone
//! would take it; a spec with another `share` is refused; and, on built tables, the trainer
//! itself does all of it.

mod common;

use std::path::{Path, PathBuf};

use abstract_game::{GroupMap, Street, TableGame, TableTree};
use blueprint::train::{check_groups, check_saved_spec, groups_path, open_groups, GROUPS_FILE};
use blueprint::{FileGame, GroupsInfo, ShareRule, StrategyFile, TableSpec, Training};
use cfr::{Mccfr, MccfrConfig, Sampling, Solver};
use common::bp2::{
    coarse, config, numbers, reversed, same_numbers_reversed, table_limps, table_uneven,
    trained_with, Settings, SETTINGS,
};
use common::{table, Category};

fn shared(players: usize) -> TableGame<Category> {
    let g = table(players, 10);
    let map = coarse(g.tree());
    g.with_group_map(map).unwrap()
}

#[test]
fn the_dense_layout_of_a_shared_game_has_a_group_per_storage_group() {
    let g = shared(3);
    let layout = g.dense_layout().unwrap();
    assert_eq!(layout.groups(), g.groups());
    let buckets = g.buckets();
    for id in 0..g.groups() as u32 {
        let shape = g.group_shape(id);
        let group = layout.group(id as usize);
        assert_eq!(group.sets, buckets[shape.street.index()], "group {id}");
        assert_eq!(group.actions, shape.actions as usize, "group {id}");
        assert_eq!(group.player, shape.player as usize, "group {id}");
        assert!(group.average);
    }
    assert_eq!(layout.info_sets() as u128, g.info_sets());
}

/// The unshared games an equivalence test runs on: two, three and six seats with the small
/// blind's limp, three and six with every seat's (ROADMAP 13 (1)(a)).
fn games() -> Vec<(String, Box<dyn Fn() -> TableGame<Category>>)> {
    let mut out: Vec<(String, Box<dyn Fn() -> TableGame<Category>>)> = Vec::new();
    for players in [2, 3, 6] {
        out.push((
            format!("{players} seats"),
            Box::new(move || table(players, 10)),
        ));
    }
    for players in [3, 6] {
        out.push((
            format!("{players} seats, every seat limps"),
            Box::new(move || table_limps(players, 10)),
        ));
    }
    out
}

#[test]
fn a_permuted_identity_trains_dense_as_the_unshared_game_does() {
    // With the defaults and the cloud trainer's settings (review finding 6 of #242).
    for (what, game) in games() {
        for settings in SETTINGS {
            let plain = trained_with(game(), true, 1_500, 9, settings);
            let g = game();
            let map = reversed(g.tree());
            let perm = trained_with(g.with_group_map(map).unwrap(), true, 1_500, 9, settings);
            assert_eq!(plain.stats(), perm.stats(), "{what}, {settings:?}");
            if settings == Settings::Cloud {
                assert!(plain.stats().pruned_actions > 0, "{what}: pruning ran");
            }
            let nodes = plain.game().tree().len() as u64;
            same_numbers_reversed(nodes, &numbers(&plain), &numbers(&perm));
        }
    }
}

#[test]
fn a_shared_game_trains_dense_as_on_the_index() {
    // Coarse sharing, where members of a group meet different lines and so differ in what
    // pruning skips: with the defaults and the cloud trainer's settings.
    for (what, game) in games() {
        for settings in SETTINGS {
            let what = format!("{what}, {settings:?}");
            let shared = || {
                let g = game();
                let map = coarse(g.tree());
                g.with_group_map(map).unwrap()
            };
            let index = trained_with(shared(), false, 1_500, 4, settings);
            let dense = trained_with(shared(), true, 1_500, 4, settings);
            assert_eq!(index.stats(), dense.stats(), "{what}");
            if settings == Settings::Cloud {
                assert!(index.stats().pruned_actions > 0, "{what}: pruning ran");
            }
            let (a, b) = (numbers(&index), numbers(&dense));
            let zero = |x: &[u64]| x.iter().all(|&v| f64::from_bits(v) == 0.0);
            for (key, (r, s)) in &a {
                match b.get(key) {
                    Some(v) => assert_eq!(v, &(r.clone(), s.clone()), "{what}: {key}"),
                    None => assert!(zero(r) && zero(s), "{what}: {key}"),
                }
            }
            assert!(b.keys().all(|k| a.contains_key(k)), "{what}: no other sets");
            let x = StrategyFile::from_table_solver(&index, None, None, 0.0);
            let y = StrategyFile::from_table_solver(&dense, None, None, 0.0);
            assert_eq!(x.file.to_bytes(), y.file.to_bytes(), "{what}: the file");
        }
    }
}

#[test]
fn a_shared_dense_run_stopped_and_resumed_is_the_run_in_one_session() {
    let dir = std::env::temp_dir().join(format!("bp2-p3-{}", std::process::id()));
    std::fs::create_dir_all(&dir).unwrap();
    let cfg = MccfrConfig::new(Sampling::External, 13)
        .compact(100.0)
        .regret_floor(-3.1e6)
        .linear(250, 4_000)
        .pruning(1_500, -2.0, 0.95);
    let n = 3_000;
    let layout = shared(3).dense_layout().unwrap();
    let mut whole = Mccfr::dense(shared(3), cfg, layout.clone());
    whole.run(n);
    let path = dir.join("shared.ckpt");
    let mut first = Mccfr::dense(shared(3), cfg, layout.clone());
    first.run(n / 3);
    first.save(&path).unwrap();
    drop(first);
    let mut second = Mccfr::resume_dense(shared(3), layout.clone(), &path).unwrap();
    second.run(n / 3 + 1);
    second.save(&path).unwrap();
    drop(second);
    let mut third = Mccfr::resume_dense(shared(3), layout.clone(), &path).unwrap();
    third.run(n - third.iterations());
    assert_eq!(third.stats(), whole.stats());
    assert_eq!(numbers(&third), numbers(&whole));
    let (a, b) = (dir.join("a.ckpt"), dir.join("b.ckpt"));
    third.save(&a).unwrap();
    whole.save(&b).unwrap();
    assert_eq!(std::fs::read(&a).unwrap(), std::fs::read(&b).unwrap());
    // The unshared game's layout refuses the shared checkpoint.
    let plain = table(3, 10).dense_layout().unwrap();
    assert!(Mccfr::resume_dense(table(3, 10), plain, &a).is_err());
    let _ = std::fs::remove_dir_all(&dir);
}

// ---- Part 3's own tests ------------------------------------------------------------------

/// A directory of its own under the system's temporary directory, removed when dropped.
struct Scratch(PathBuf);

impl Scratch {
    fn new(name: &str) -> Scratch {
        let dir = std::env::temp_dir().join(format!("bp2-p3-{name}-{}", std::process::id()));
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

/// [`coarse`] with the groups of two preflop decision points of one seat and one number of
/// actions swapped (each is a group of its own there): the same group shapes in the same
/// order, so the same dense layout and the same fingerprint for it, but another assignment.
/// What a rule corrected under the same spec text could do to a run between two sessions.
fn swapped(tree: &TableTree) -> GroupMap {
    let map = coarse(tree);
    let mut assignment = map.assignment().to_vec();
    let preflop: Vec<u32> = (0..tree.len() as u32)
        .filter(|&id| tree.node(id).street == Street::Preflop)
        .collect();
    let (x, y) = preflop
        .iter()
        .flat_map(|&x| preflop.iter().map(move |&y| (x, y)))
        .find(|&(x, y)| {
            let (a, b) = (tree.node(x), tree.node(y));
            x < y && a.player == b.player && a.num_actions() == b.num_actions()
        })
        .expect("two preflop decision points of one seat and one number of actions");
    assignment.swap(x as usize, y as usize);
    GroupMap::from_assignment(tree, assignment).unwrap()
}

fn swapped_game(players: usize) -> TableGame<Category> {
    let g = table(players, 10);
    let map = swapped(g.tree());
    g.with_group_map(map).unwrap()
}

#[test]
fn a_shared_layout_has_each_street_s_buckets_and_trains_as_the_index() {
    // Design B's flop, turn and river have different bucket counts (1,000, 200, 200): a
    // group's sets are its own street's, and the run is still the index's.
    let shared_uneven = || {
        let g = table_uneven(3, 10);
        let map = coarse(g.tree());
        g.with_group_map(map).unwrap()
    };
    let g = shared_uneven();
    let layout = g.dense_layout().unwrap();
    let buckets = g.buckets();
    assert_eq!(buckets, [169, 9, 5, 3]);
    let mut seen = [false; 4];
    for id in 0..g.groups() as u32 {
        let street = g.group_shape(id).street.index();
        seen[street] = true;
        assert_eq!(
            layout.group(id as usize).sets,
            buckets[street],
            "group {id}"
        );
    }
    assert_eq!(seen, [true; 4], "every street has a group");
    assert_eq!(layout.info_sets() as u128, g.info_sets());
    for settings in SETTINGS {
        let index = trained_with(shared_uneven(), false, 1_500, 4, settings);
        let dense = trained_with(shared_uneven(), true, 1_500, 4, settings);
        assert_eq!(index.stats(), dense.stats(), "{settings:?}");
        let (a, b) = (numbers(&index), numbers(&dense));
        let zero = |x: &[u64]| x.iter().all(|&v| f64::from_bits(v) == 0.0);
        for (key, (r, s)) in &a {
            match b.get(key) {
                Some(v) => assert_eq!(v, &(r.clone(), s.clone()), "{settings:?}: {key}"),
                None => assert!(zero(r) && zero(s), "{settings:?}: {key}"),
            }
        }
        assert!(b.keys().all(|k| a.contains_key(k)), "{settings:?}");
        let x = StrategyFile::from_table_solver(&index, None, None, 0.0);
        let y = StrategyFile::from_table_solver(&dense, None, None, 0.0);
        assert_eq!(
            x.file.to_bytes(),
            y.file.to_bytes(),
            "{settings:?}: the file"
        );
    }
}

#[test]
fn a_shared_run_s_memory_counts_groups() {
    let plain = table(6, 10);
    let g = shared(6);
    assert!(g.groups() < plain.groups());
    assert!(g.info_sets() < plain.info_sets());
    let dense = trained_with(shared(6), true, 500, 3, Settings::Cloud);
    let m = dense.memory();
    let layout = dense.dense_layout().unwrap();
    assert_eq!(layout.groups(), g.groups());
    assert_eq!(m.info_sets as u128, g.info_sets());
    assert_eq!(m.slots as u64, layout.slots());
    assert_eq!(m.index_bytes, 24 * g.groups(), "a 24-byte record a group");
    // The index counts the groups' information sets it met.
    let index = trained_with(shared(6), false, 500, 3, Settings::Cloud);
    let met = index.memory().info_sets;
    assert!(met > 0 && met as u128 <= g.info_sets());
    assert_eq!(met, numbers(&index).len());
    // The game's own size report is over groups.
    let stored = g.stored_size();
    assert_eq!(stored.decision_points(), g.groups() as u128);
    assert_eq!(stored.info_sets(g.buckets()), g.info_sets());
}

#[test]
fn a_map_changed_between_stop_and_resume_is_refused() {
    let cfg = config(Settings::Cloud, 21);
    let original = GroupsInfo::of_table(&shared(3));
    let changed = GroupsInfo::of_table(&swapped_game(3));
    assert!(original.is_some() && changed.is_some());
    assert_ne!(original, changed, "another assignment, another record");
    // The swap keeps every group's shape, so the dense layout and its fingerprint are the
    // same: the checkpoint alone cannot tell the two maps apart.
    let layout = shared(3).dense_layout().unwrap();
    assert_eq!(swapped_game(3).dense_layout().unwrap(), layout);
    for dense in [true, false] {
        let what = if dense { "dense" } else { "index" };
        let dir = Scratch::new(what);
        let ckpt = dir.path().join("checkpoint.ckpt");
        let record = dir.path().join(GROUPS_FILE);
        assert_eq!(groups_path(&ckpt), record);
        // A fresh run records its groups before its first save.
        open_groups(dir.path(), original.as_ref()).unwrap();
        let text = std::fs::read_to_string(&record).unwrap();
        assert_eq!(serde_json::from_str::<GroupsInfo>(&text).ok(), original);
        let names = || -> Vec<String> {
            let mut n: Vec<String> = std::fs::read_dir(dir.path())
                .unwrap()
                .map(|e| e.unwrap().file_name().to_string_lossy().into_owned())
                .collect();
            n.sort();
            n
        };
        assert_eq!(
            names(),
            vec![GROUPS_FILE.to_string()],
            "{what}: no temporary file"
        );
        let mut first = if dense {
            Mccfr::dense(shared(3), cfg, layout.clone())
        } else {
            Mccfr::new(shared(3), cfg)
        };
        first.run(1_200);
        first.save(&ckpt).unwrap();
        drop(first);
        // The checkpoint alone takes the changed map.
        let taken = if dense {
            Mccfr::resume_dense(swapped_game(3), layout.clone(), &ckpt)
        } else {
            Mccfr::resume(swapped_game(3), &ckpt)
        };
        assert!(taken.is_ok(), "{what}: cfr's checkpoint cannot tell");
        // The record refuses it, and the unshared game.
        let err = open_groups(dir.path(), changed.as_ref()).unwrap_err();
        assert!(
            err.to_string().contains("other storage groups"),
            "{what}: {err}"
        );
        let err = check_groups(&ckpt, changed.as_ref()).unwrap_err();
        assert!(
            err.to_string().contains("other storage groups"),
            "{what}: {err}"
        );
        let err = open_groups(dir.path(), None).unwrap_err();
        assert!(err.to_string().contains("shares none"), "{what}: {err}");
        // The same groups resume, and the run goes on as one session would.
        open_groups(dir.path(), original.as_ref()).unwrap();
        assert_eq!(std::fs::read_to_string(&record).unwrap(), text, "unchanged");
        let mut second = if dense {
            Mccfr::resume_dense(shared(3), layout.clone(), &ckpt).unwrap()
        } else {
            Mccfr::resume(shared(3), &ckpt).unwrap()
        };
        second.run(2_400 - second.iterations());
        let mut whole = if dense {
            Mccfr::dense(shared(3), cfg, layout.clone())
        } else {
            Mccfr::new(shared(3), cfg)
        };
        whole.run(2_400);
        assert_eq!(second.stats(), whole.stats(), "{what}");
        assert_eq!(numbers(&second), numbers(&whole), "{what}");
        // A shared checkpoint without its record is refused.
        std::fs::remove_file(&record).unwrap();
        let err = open_groups(dir.path(), original.as_ref()).unwrap_err();
        assert!(err.to_string().contains("no record"), "{what}: {err}");
        assert!(check_groups(&ckpt, original.as_ref()).is_err());
        // An unshared checkpoint has none, and an unshared game reads it.
        open_groups(dir.path(), None).unwrap();
        // A record that is not one is refused.
        std::fs::write(&record, "{\"count\": 3}").unwrap();
        let err = check_groups(&ckpt, original.as_ref()).unwrap_err();
        assert!(err.to_string().contains("not a record"), "{what}: {err}");
    }
}

#[test]
fn a_fresh_run_s_record_follows_its_game() {
    // Without a checkpoint nothing is resumed: a shared game (re)writes the record, an
    // unshared one removes a stale record, so `groups.json` is there exactly when the game
    // shares storage.
    let dir = Scratch::new("fresh");
    let record = dir.path().join(GROUPS_FILE);
    let changed = GroupsInfo::of_table(&swapped_game(3));
    let original = GroupsInfo::of_table(&shared(3));
    open_groups(dir.path(), changed.as_ref()).unwrap();
    open_groups(dir.path(), original.as_ref()).unwrap();
    let text = std::fs::read_to_string(&record).unwrap();
    assert_eq!(serde_json::from_str::<GroupsInfo>(&text).ok(), original);
    open_groups(dir.path(), None).unwrap();
    assert!(!record.exists());
    open_groups(dir.path(), None).unwrap();
    assert!(!record.exists());
    // A checkpoint elsewhere (as `blueprint export` reads one): its record is beside it.
    let other = dir.path().join("00000042-run.ckpt");
    assert_eq!(groups_path(&other), record);
    std::fs::write(&other, b"not read here").unwrap();
    assert!(check_groups(&other, None).is_ok());
    assert!(check_groups(&other, original.as_ref()).is_err());
}

fn table_spec(share: Option<ShareRule>, threads: usize) -> TableSpec {
    TableSpec {
        players: 3,
        stack_bb: 10,
        menu: "minimal".into(),
        abstraction: PathBuf::from("/tables/k10"),
        training: Training {
            threads,
            ..Training::default()
        },
        ante: 0,
        rake: Default::default(),
        limp: None,
        share,
    }
}

#[test]
fn a_run_is_resumed_only_with_its_spec_s_share() {
    let dir = Scratch::new("spec");
    let spr13 = Some(ShareRule::Spr13);
    let unshared = table_spec(None, 4);
    // No spec saved: anything goes.
    check_saved_spec(&table_spec(spr13.clone(), 4), dir.path()).unwrap();
    let save = |spec: &TableSpec| {
        let text = serde_json::to_string_pretty(spec).unwrap();
        std::fs::write(dir.path().join("spec.json"), text).unwrap();
    };
    save(&unshared);
    check_saved_spec(&table_spec(None, 64), dir.path()).unwrap();
    for other in [
        spr13.clone(),
        Some(ShareRule::Spr6),
        Some(ShareRule::parse("bands:2+4").unwrap()),
    ] {
        let err = check_saved_spec(&table_spec(other.clone(), 4), dir.path()).unwrap_err();
        assert!(err.to_string().contains("another run"), "{other:?}: {err}");
    }
    save(&table_spec(spr13.clone(), 4));
    check_saved_spec(&table_spec(spr13.clone(), 1), dir.path()).unwrap();
    assert!(check_saved_spec(&unshared, dir.path()).is_err());
    assert!(check_saved_spec(&table_spec(Some(ShareRule::Spr6), 4), dir.path()).is_err());
}

/// The trainer itself on built tables (`BLUEPRINT_TABLES`, as `tests/dense.rs`), with a group
/// map chosen outside the spec text (a test's [`blueprint::RunSpec`], as a rule corrected
/// under the same spec text would be): a shared run, dense and index, writes `groups.json`
/// before its first save; two sessions are one, checkpoint byte for byte; dense is the
/// index; its log counts groups; a resume with another map, without the record, or with the
/// unshared game is refused.
#[test]
#[ignore = "needs built tables: set BLUEPRINT_TABLES to their directory"]
fn the_trainer_records_and_checks_the_groups_on_built_tables() {
    use std::sync::Arc;

    use blueprint::{
        build_table_game, Buckets, DenseSettings, Export, LimpRule, PruneSettings, RunSpec,
        TableBlueprintGame, TablesInfo, Trainer,
    };
    use serde::{Deserialize, Deserializer, Serialize, Serializer};

    #[derive(Clone, Copy, Debug, PartialEq, Eq)]
    enum Map {
        Unshared,
        Coarse,
        Swapped,
    }

    /// A table spec whose game gets `map`, which its JSON leaves out.
    #[derive(Clone, Debug)]
    struct Mapped {
        table: TableSpec,
        map: Map,
    }
    impl PartialEq for Mapped {
        fn eq(&self, other: &Mapped) -> bool {
            self.table == other.table
        }
    }
    impl Serialize for Mapped {
        fn serialize<S: Serializer>(&self, s: S) -> Result<S::Ok, S::Error> {
            self.table.serialize(s)
        }
    }
    impl<'de> Deserialize<'de> for Mapped {
        fn deserialize<D: Deserializer<'de>>(d: D) -> Result<Mapped, D::Error> {
            Ok(Mapped {
                table: TableSpec::deserialize(d)?,
                map: Map::Unshared,
            })
        }
    }
    impl RunSpec for Mapped {
        type Game = TableBlueprintGame;
        const TABLE: bool = true;
        fn training(&self) -> &Training {
            &self.table.training
        }
        fn training_mut(&mut self) -> &mut Training {
            &mut self.table.training
        }
        fn abstraction(&self) -> &Path {
            &self.table.abstraction
        }
        fn build(&self, buckets: Arc<Buckets>) -> std::io::Result<TableBlueprintGame> {
            let g = build_table_game(&self.table, buckets)?;
            let map = match self.map {
                Map::Unshared => return Ok(g),
                Map::Coarse => coarse(g.tree()),
                Map::Swapped => swapped(g.tree()),
            };
            Ok(g.with_group_map(map).unwrap())
        }
        fn export(
            &self,
            solver: &Mccfr<TableBlueprintGame>,
            tables: TablesInfo,
            train_seconds: f64,
        ) -> Export {
            StrategyFile::from_table_solver(
                solver,
                Some(self.table.clone()),
                Some(tables),
                train_seconds,
            )
        }
    }

    let Some(tables) = std::env::var_os("BLUEPRINT_TABLES") else {
        eprintln!("BLUEPRINT_TABLES is not set: nothing to check");
        return;
    };
    let tables = PathBuf::from(tables);
    let buckets = Arc::new(Buckets::load(&tables).unwrap());
    let base = Scratch::new("trainer");
    let dir = |name: &str| base.path().join(name);
    let mut table = table_spec(None, 1);
    table.abstraction = tables.clone();
    table.limp = Some(LimpRule::Everyone);
    table.training.linear = Some([1_000, 8_000]);
    table.training.pruning = Some(PruneSettings {
        warmup: 3_000,
        threshold: -2.0,
        probability: 0.95,
        importance_weighted: false,
    });
    let spec = |dense: bool, map: Map| {
        let mut t = table.clone();
        if dense {
            t.training.dense = Some(DenseSettings::default());
        }
        Mapped { table: t, map }
    };
    let open = |dense: bool, map: Map, name: &str| {
        Trainer::open_with(spec(dense, map), &dir(name), buckets.clone())
    };
    let (half, all) = (5_000, 10_000);
    let game = spec(false, Map::Coarse).build(buckets.clone()).unwrap();
    let groups = GroupsInfo::of_table(&game).unwrap();
    assert!((groups.count as usize) < game.tree().len());

    // Dense, in two sessions: the record is written before the first save.
    let run = open(true, Map::Coarse, "a").unwrap();
    let record = dir("a").join(GROUPS_FILE);
    let read = |p: &Path| serde_json::from_str::<GroupsInfo>(&std::fs::read_to_string(p).unwrap());
    assert_eq!(read(&record).unwrap(), groups);
    assert_eq!(
        run.solver.dense_layout().unwrap().groups(),
        groups.count as usize
    );
    let mut run = run;
    let session = run.train(half, None).unwrap();
    assert_eq!(session.groups, Some(groups.count));
    assert_eq!(session.info_sets as u128, run.solver.game().info_sets());
    drop(run);
    let mut run = open(true, Map::Coarse, "a").unwrap();
    assert_eq!(run.solver.iterations(), half);
    run.train(all, None).unwrap();
    let resumed = run.export().unwrap();
    assert!(run.solver.stats().pruned_actions > 0, "pruning ran");
    // Every line of the log counts the groups.
    let log = std::fs::read_to_string(dir("a").join("log.jsonl")).unwrap();
    assert_eq!(log.lines().count(), 2);
    for line in log.lines() {
        let v: serde_json::Value = serde_json::from_str(line).unwrap();
        assert_eq!(v["groups"], groups.count);
    }

    // One session: the same checkpoint and strategy.
    let mut once = open(true, Map::Coarse, "b").unwrap();
    once.train(all, None).unwrap();
    let straight = once.export().unwrap();
    assert_eq!(resumed.file.probs, straight.file.probs);
    let ckpt = |name: &str| Trainer::<Mapped>::checkpoint_path(&dir(name));
    assert_eq!(
        std::fs::read(ckpt("a")).unwrap(),
        std::fs::read(ckpt("b")).unwrap()
    );

    // The index layout: the same numbers and probabilities, and its own record.
    let mut indexed = open(false, Map::Coarse, "c").unwrap();
    indexed.train(all, None).unwrap();
    assert_eq!(read(&dir("c").join(GROUPS_FILE)).unwrap(), groups);
    assert_eq!(numbers(&indexed.solver), numbers(&once.solver));
    assert_eq!(indexed.export().unwrap().file.probs, straight.file.probs);

    // Another map under the same spec text, with either layout: refused.
    for (dense, name) in [(true, "a"), (false, "c")] {
        let err = open(dense, Map::Swapped, name).err().expect("refused");
        assert!(err.to_string().contains("other storage groups"), "{err}");
        let err = open(dense, Map::Unshared, name).err().expect("refused");
        assert!(err.to_string().contains("shares none"), "{err}");
        assert!(open(dense, Map::Coarse, name).is_ok());
    }
    // A shared checkpoint without its record: refused.
    std::fs::remove_file(&record).unwrap();
    let err = open(true, Map::Coarse, "a").err().expect("refused");
    assert!(err.to_string().contains("no record"), "{err}");
    // An unshared run has none, before and after its first save.
    let mut plain = open(true, Map::Unshared, "d").unwrap();
    assert!(!dir("d").join(GROUPS_FILE).exists());
    let session = plain.train(1_000, None).unwrap();
    assert_eq!(session.groups, None);
    let log = std::fs::read_to_string(dir("d").join("log.jsonl")).unwrap();
    assert!(!log.contains("groups"), "{log}");
    drop(plain);
    assert!(open(true, Map::Unshared, "d").is_ok());
    assert!(open(true, Map::Coarse, "d").is_err());
}
