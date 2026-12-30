//! Table blueprints trained on every hand of the trained player at once (`training.every_hand`,
//! `cfr::hands`): the files are today's kind of file, and the play in them agrees with today's
//! trainer's.
//!
//! - On one thread the same seed gives the same file twice, and a run stopped and resumed is
//!   the run in one session, checkpoint and file byte for byte.
//! - Situations never visited, and visited but never averaged, are exported by today's rule.
//! - Every reader takes the files: loaded and mapped, played in the arena, answered by BR6.
//! - Regrets that reach the largest number they can hold are counted, street by street.
//! - A file's fingerprint leaves out the training time and nothing else.
//! - On a small hold'em game the file ties with today's trainer's, and a best response wins no
//!   more against it, within tolerances written down before the runs
//!   (`docs/research/runs/fast_trainer/README.md`). The slow test is ignored, with a fast one
//!   beside it.
//! - With built tables (`BLUEPRINT_TABLES`, ignored without): the trainer itself, the cloud
//!   trainer's contract, and the commands on its files; a trembling hand (`training.tremble`) stays
//!   a run's own through every stop.

mod common;

use std::path::{Path, PathBuf};
use std::sync::Arc;

use abstract_game::{BoardRows, Goal, TableGame};
use blueprint::seat::answering_agent;
use blueprint::table_match::{run, OtherSeat, TableMatch};
use blueprint::{
    build_table_game, response_value, DenseSettings, FileGame, Load, PruneSettings, RegretSummary, ResponseGame,
    StrategyFile, TableBlueprint, TableSpec, Training, TrembleSettings,
};
use cfr::{Mccfr, MccfrConfig, Sampling, Solver};
use common::{table, Category};

/// A folder of the test's own, removed at the end.
struct Scratch(PathBuf);

impl Scratch {
    fn new(name: &str) -> Scratch {
        let dir = std::env::temp_dir().join(format!("every-hand-{name}-{}", std::process::id()));
        let _ = std::fs::remove_dir_all(&dir);
        std::fs::create_dir_all(&dir).unwrap();
        Scratch(dir)
    }
    fn path(&self, name: &str) -> PathBuf {
        self.0.join(name)
    }
}

impl Drop for Scratch {
    fn drop(&mut self) {
        let _ = std::fs::remove_dir_all(&self.0);
    }
}

/// The cloud trainer's numbers: whole regrets with a floor, early iterations weighing less.
fn config(sampling: Sampling, seed: u64, threads: usize, linear: [u64; 2]) -> MccfrConfig {
    MccfrConfig::new(sampling, seed)
        .threads(threads)
        .compact(100.0)
        .regret_floor(-3.1e6)
        .linear(linear[0], linear[1])
}

fn every_hand(seed: u64, threads: usize, linear: [u64; 2]) -> Mccfr<TableGame<Category>> {
    let game = table(3, 10);
    let layout = game.dense_layout().unwrap();
    let cfg = config(Sampling::EveryHand, seed, threads, linear);
    Mccfr::every_hand(game, cfg, layout)
}

fn file_of(solver: &Mccfr<TableGame<Category>>, train_seconds: f64) -> StrategyFile {
    StrategyFile::from_table_solver(solver, None, None, train_seconds).file
}

/// The summary counts what is in the solver. With so many units a big blind that regrets pass
/// the largest `i32`, it finds them at the ceiling, and none above it; with the trainer's 100
/// this short run stays far below.
#[test]
fn regrets_at_the_ceiling_are_counted() {
    for (scale, reaches) in [(100.0, false), (1e7, true)] {
        let training = Training {
            compact_scale: Some(scale),
            regret_floor: Some(-100.0),
            ..Training::default()
        };
        let game = table(3, 10);
        let layout = game.dense_layout().unwrap();
        let cfg = MccfrConfig::new(Sampling::EveryHand, 5)
            .compact(scale)
            .regret_floor(-100.0);
        let mut solver = Mccfr::every_hand(game, cfg, layout);
        solver.run(2_000);
        let ceiling = i32::MAX as f64 / scale;
        let (mut sets, mut slots, mut highest, mut top, mut floor) = (0, 0, 0f64, 0, 0);
        solver.for_each_set(|_, regrets, _| {
            sets += 1;
            for &r in regrets {
                slots += 1;
                highest = highest.max(r);
                top += (r >= 0.99 * ceiling) as u64;
                floor += (r <= -99.0) as u64;
            }
        });
        let got = RegretSummary::of(&solver, &training);
        assert_eq!((got.sets, got.slots()), (sets, slots));
        let json = got.json();
        assert_eq!(json["ceiling"].as_f64(), Some(ceiling));
        let streets = json["streets"].as_object().unwrap();
        let sum = |k: &str| {
            streets
                .values()
                .map(|s| s[k].as_u64().unwrap())
                .sum::<u64>()
        };
        assert_eq!(
            (sum("at_ceiling_count"), sum("at_floor_count")),
            (top, floor)
        );
        let max = |k: &str| {
            streets
                .values()
                .map(|s| s[k].as_f64().unwrap())
                .fold(0.0, f64::max)
        };
        assert_eq!(max("highest"), highest);
        assert!(highest <= ceiling && floor > 0, "{highest} {floor}");
        assert_eq!(top > 0, reaches, "scale {scale}: {json}");
        assert_eq!(max("above_half") > 0.0, reaches, "scale {scale}: {json}");
    }
}

#[test]
fn the_same_seed_gives_the_same_file_and_a_resume_changes_nothing() {
    let dir = Scratch::new("resume");
    let linear = [100, 800];
    let mut once = every_hand(3, 1, linear);
    once.run(1_500);
    let file = file_of(&once, 0.0);
    let mut again = every_hand(3, 1, linear);
    again.run(1_500);
    assert_eq!(file.to_bytes(), file_of(&again, 0.0).to_bytes());
    let mut other = every_hand(4, 1, linear);
    other.run(1_500);
    assert_ne!(file.probs, file_of(&other, 0.0).probs);

    // Stopped inside a weighting interval, and again after the last.
    let (a, b) = (dir.path("a.ckpt"), dir.path("b.ckpt"));
    let mut solver = every_hand(3, 1, linear);
    for stop in [250, 1_111] {
        solver.run(stop - solver.iterations());
        solver.save(&a).unwrap();
        let game = table(3, 10);
        let layout = game.dense_layout().unwrap();
        solver = Mccfr::resume_every_hand(game, layout, &a).unwrap();
        assert_eq!(solver.iterations(), stop);
    }
    solver.run(1_500 - solver.iterations());
    solver.save(&a).unwrap();
    once.save(&b).unwrap();
    assert!(std::fs::read(&a).unwrap() == std::fs::read(&b).unwrap());
    assert_eq!(file.to_bytes(), file_of(&solver, 0.0).to_bytes());
}

/// FNV-1a over 64 bits: no dependency, the same on every machine.
fn hash(bytes: &[u8]) -> u64 {
    bytes.iter().fold(0xcbf2_9ce4_8422_2325, |h, &b| {
        (h ^ b as u64).wrapping_mul(0x0000_0100_0000_01b3)
    })
}

/// Players, then the hashes of the strategy file and of the checkpoint.
const ON_MAIN: [(usize, u64, u64); 3] = [
    (2, 1675608724424013915, 15697161169120335292),
    (3, 17616448780820612861, 1628305913643833882),
    (6, 2282659581371838598, 8413744052252449045),
];

/// A spec that doesn't ask for `hands_per_deal` trains the file it trained before the setting
/// was there: the hashes of the strategy file and of the checkpoint (every regret and every
/// strategy sum) were recorded on `main` at c366ebab, whose code doesn't know the setting.
/// Nothing here may change. (Today's trainer is pinned the same way in `bp2_golden.rs`.)
#[test]
fn without_hands_per_deal_the_files_are_as_on_main() {
    let dir = Scratch::new("as-on-main");
    let training = r#"{"seed": 3, "threads": 1, "compact_scale": 100.0, "regret_floor": -3.1e6,
        "linear": [100, 800], "pruning": null, "dense": {},
        "every_hand": true}"#;
    let cfg = serde_json::from_str::<Training>(training)
        .unwrap()
        .mccfr_config();
    let mut got = Vec::new();
    for (players, stack_bb, iterations) in [(2, 20, 3_000), (3, 10, 3_000), (6, 10, 1_500)] {
        let game = table(players, stack_bb);
        let layout = game.dense_layout().unwrap();
        let mut solver = Mccfr::every_hand(game, cfg, layout);
        solver.run(iterations);
        let path = dir.path("run.ckpt");
        solver.save(&path).unwrap();
        got.push((
            players,
            hash(&file_of(&solver, 0.0).to_bytes()),
            hash(&std::fs::read(&path).unwrap()),
        ));
    }
    println!("{got:?}");
    assert_eq!(got, ON_MAIN);
}

#[test]
fn the_export_is_todays_rule_for_sets_without_an_average() {
    let mut solver = every_hand(9, 1, [100, 800]);
    solver.run(60);
    let export = StrategyFile::from_table_solver(&solver, None, None, 0.0);
    let layout = solver.game().layout();
    let groups = solver.dense_layout().unwrap().groups();
    let (mut averaged, mut from_regrets, mut empty, mut unseen) = (0u64, 0u64, 0u64, 0u64);
    solver.for_each_dense_set(0..groups, |key, regrets, sums| {
        let (bucket, block) = (key / groups as u64, (key % groups as u64) as u32);
        let start = layout.block_start(block, bucket);
        let stored = &export.file.probs[start..start + regrets.len()];
        let seen = regrets.iter().chain(sums).any(|&x| x != 0.0);
        let mut expected = vec![0u16; regrets.len()];
        let positive: Vec<f64> = regrets.iter().map(|&r| r.max(0.0)).collect();
        if sums.iter().sum::<f64>() > 0.0 {
            averaged += 1;
            blueprint::quantize(sums, &mut expected);
        } else if positive.iter().sum::<f64>() > 0.0 {
            // Visited as the trained player only: the current strategy.
            from_regrets += 1;
            blueprint::quantize(&positive, &mut expected);
        } else if seen {
            // No average, and no action with a positive regret: uniform.
            empty += 1;
        } else {
            unseen += 1;
        }
        assert_eq!(stored, expected, "block {block}, bucket {bucket}");
    });
    println!("{averaged} averaged, {from_regrets} from regrets, {empty} empty, {unseen} unseen");
    assert!(averaged > 100 && from_regrets > 100 && unseen > 100);
    assert_eq!(export.from_regrets, from_regrets);
    assert_eq!(export.file.header.visited, averaged + from_regrets);
    assert_eq!(
        averaged + from_regrets + empty + unseen,
        export.file.header.info_sets
    );
}

#[test]
fn every_reader_takes_the_file() {
    let dir = Scratch::new("readers");
    let mut solver = every_hand(6, 2, [100, 800]);
    solver.run(3_000);
    let file = file_of(&solver, 1.5);
    let path = dir.path("every.bps");
    file.save(&path).unwrap();

    // Loaded, mapped, and as the search reads it: the same numbers, of today's format.
    let loaded = StrategyFile::load(&path).unwrap();
    assert_eq!(loaded, file);
    let game = table(3, 10);
    loaded.check_game(&game).unwrap();
    let mapped = StrategyFile::open(&path, Load::Map).unwrap();
    mapped.check_game(&game).unwrap();
    let play = TableBlueprint::new(table(3, 10), loaded).unwrap();
    let mapped = TableBlueprint::from_open(table(3, 10), mapped).unwrap();
    // In the arena: every action legal and explained, and the same match from either.
    let match_of = |bp: TableBlueprint<Category>| {
        let bp = Arc::new(bp);
        let hook = |_: &str, _: &TableMatch| Some(Ok(seat(&bp)));
        let mut m = TableMatch::new(vec!["every".into(), "again".into()]);
        m.lineup = Some(vec![0, 1, 0]);
        m.deals = 200;
        m.seed = 9;
        m.threads = 2;
        run(&m, &hook).unwrap()["report"]["results"].clone()
    };
    let (a, b) = (match_of(play), match_of(mapped));
    assert_eq!(a, b);
    for r in a.as_array().unwrap() {
        assert_eq!(r["illegal_actions"], 0, "{r}");
        assert_eq!(r["aivat"]["unknown_decisions"], 0, "{r}");
        assert_eq!(r["aivat"]["unexplained_decisions"], 0, "{r}");
    }

    // BR6 trains against one and wins: a file of 50 iterations, weak enough for a short
    // response to show it.
    let mut weak = every_hand(6, 1, [100, 800]);
    weak.run(50);
    let file = file_of(&weak, 0.0);
    let game = Arc::new(table(3, 10));
    let response = ResponseGame::new(game.clone(), &file).unwrap();
    let mut br = Mccfr::new(response, MccfrConfig::new(Sampling::External, 1));
    br.run(50_000);
    let br = StrategyFile::from_file_game(&br, None, None, None, 0.0).file;
    let won = response_value(&game, &br, &file, None, 200_000, 11).unwrap();
    assert!(won.bb_per_100 > 3.0 * won.std_err, "{won:?}");
}

#[test]
fn a_fingerprint_leaves_out_the_time_and_nothing_else() {
    let dir = Scratch::new("fingerprint");
    let mut solver = every_hand(6, 1, [100, 800]);
    solver.run(200);
    let print = |name: &str, file: &StrategyFile| {
        let path = dir.path(name);
        file.save(&path).unwrap();
        StrategyFile::fingerprint(&path).unwrap()
    };
    let fast = file_of(&solver, 1.25);
    let slow = file_of(&solver, 987.5);
    assert_ne!(fast.to_bytes(), slow.to_bytes());
    let known = print("fast.bps", &fast);
    assert_eq!(known, print("slow.bps", &slow));

    // One probability, or anything else in the header, is another file.
    let mut changed = fast.clone();
    let last = changed.probs.len() - 1;
    changed.probs[last] ^= 1;
    assert_ne!(known, print("changed.bps", &changed));
    let mut longer = fast.clone();
    longer.header.iterations += 1;
    assert_ne!(known, print("longer.bps", &longer));

    // A file cut short is refused.
    let bytes = fast.to_bytes();
    let cut = dir.path("cut.bps");
    std::fs::write(&cut, &bytes[..20]).unwrap();
    assert!(StrategyFile::fingerprint(&cut).is_err());
}

#[test]
fn the_spec_is_as_before_without_it_and_checked_with_it() {
    // Off: not in the JSON, so specs and headers are as they were.
    let mut t = Training::default();
    assert!(!serde_json::to_string(&t).unwrap().contains("every_hand"));
    assert_eq!(t.mccfr_config().sampling, Sampling::External);
    t.check(true).unwrap();
    t.check(false).unwrap();
    // On: a table run with the dense layout and no pruning.
    t.every_hand = true;
    assert!(t.check(true).unwrap_err().contains("dense"));
    t.dense = Some(DenseSettings::default());
    t.check(true).unwrap();
    assert_eq!(t.mccfr_config().sampling, Sampling::EveryHand);
    assert!(t.check(false).is_err());
    let text = serde_json::to_string(&t).unwrap();
    assert!(text.contains(r#""every_hand":true"#));
    assert_eq!(serde_json::from_str::<Training>(&text).unwrap(), t);
    t.pruning = Some(PruneSettings {
        warmup: 1,
        threshold: -1.0,
        probability: 0.95,
        importance_weighted: false,
    });
    assert!(t.check(true).unwrap_err().contains("pruning"));
}

/// A wrong goal in a spec: by name, out of the JSON when not set, for tables only, and the game built from it has it.
#[test]
fn a_goal_is_named_in_the_spec() {
    let mut t = Training::default();
    assert!(!serde_json::to_string(&t).unwrap().contains("goal"));
    t.goal = Some(Goal { curious: 0.3, bored: 0.25, ..Goal::default() });
    let text = serde_json::to_string(&t).unwrap();
    assert!(text.contains(r#""goal":{"bored":0.25,"curious":0.3}"#), "{text}");
    assert_eq!(serde_json::from_str::<Training>(&text).unwrap(), t);
    t.check(true).unwrap();
    assert!(t.check(false).unwrap_err().contains("table runs only"));
    let wrong = text.replace("bored", "tired");
    assert!(serde_json::from_str::<Training>(&wrong).unwrap_err().to_string().contains("tired"));
    let mut bent = spec(Path::new(""));
    bent.training.goal = t.goal;
    assert_eq!(build_table_game(&bent, Category).unwrap().goal(), t.goal.as_ref());
    assert_eq!(build_table_game(&spec(Path::new("")), Category).unwrap().goal(), None);
    t.goal = Some(Goal { blind: 1.0, ..Goal::default() });
    assert!(t.check(true).unwrap_err().contains("blind"));
    t.goal = Some(Goal { slip: 0.1, ..Goal::default() });
    assert!(t.check(true).unwrap_err().contains("every_hand"));
    // Nobody has tried it beside hands that tremble.
    t.every_hand = true;
    t.dense = Some(DenseSettings::default());
    t.check(true).unwrap();
    t.tremble = Some(TrembleSettings { chance: 0.1, corrected: None });
    assert!(t.check(true).unwrap_err().contains("nobody has tried"));
}

/// A blueprint's seat at the arena's table.
fn seat(bp: &Arc<TableBlueprint<Category>>) -> OtherSeat {
    let seated = bp.clone();
    OtherSeat {
        make: Box::new(move |name| answering_agent(name, seated.clone())),
        label: "every".into(),
        spec: spec(Path::new("")),
        report: Box::new(|| serde_json::json!({})),
    }
}

/// A small table run on the tables in `tables`.
fn spec(tables: &Path) -> TableSpec {
    TableSpec {
        players: 3,
        stack_bb: 10,
        menu: "minimal".into(),
        abstraction: tables.to_path_buf(),
        training: Training {
            seed: 5,
            threads: 1,
            linear: Some([100, 800]),
            dense: Some(DenseSettings::default()),
            every_hand: true,
            ..Training::default()
        },
        ante: 0,
        rake: Default::default(),
        limp: None,
        share: None,
    }
}

/// One side of the agreement test.
struct Budget {
    seed: u64,
    iterations: u64,
}

/// The agreement test's numbers (`docs/research/runs/fast_trainer/README.md`).
struct Agreement {
    today: Budget,
    every: Budget,
    /// Hands of play each way, and their seed.
    play: (u64, u64),
    /// The largest edge either way, bb/100.
    tolerance: f64,
}

/// Half the difference between A among two B and B among two A on the same deals, with its
/// standard error: how much better A is.
fn edge(
    game: &TableGame<Category>,
    a: &StrategyFile,
    b: &StrategyFile,
    play: (u64, u64),
) -> (f64, f64) {
    let x = response_value(game, a, b, None, play.0, play.1).unwrap();
    let y = response_value(game, b, a, None, play.0, play.1).unwrap();
    (
        (x.bb_per_100 - y.bb_per_100) / 2.0,
        x.std_err.hypot(y.std_err) / 2.0,
    )
}

/// Trains both files, each on one thread so that every run of the test gives the same answer,
/// and holds them to the tolerance on play.
fn agree(t: &Agreement) -> (StrategyFile, StrategyFile) {
    let game = table(3, 10);
    let layout = game.dense_layout().unwrap();
    // Weighted over the first half, 100 steps, each its own way.
    let linear = |n: u64| [n / 200, n / 2];
    let one_hand = || {
        let cfg = config(
            Sampling::External,
            t.today.seed,
            1,
            linear(t.today.iterations),
        );
        let mut solver = Mccfr::dense(table(3, 10), cfg, layout.clone());
        solver.run(t.today.iterations);
        file_of(&solver, 0.0)
    };
    let rows = Arc::new(BoardRows::build(&Category, 4));
    let all_hands = |n: u64| {
        let game = table(3, 10).with_board_rows(rows.clone());
        let cfg = config(Sampling::EveryHand, t.every.seed, 1, linear(n));
        let mut solver = Mccfr::every_hand(game, cfg, layout.clone());
        solver.run(n);
        file_of(&solver, 0.0)
    };
    let (today, every, weak) = std::thread::scope(|s| {
        let today = s.spawn(one_hand);
        let weak = s.spawn(|| all_hands(t.every.iterations / 100));
        let every = all_hands(t.every.iterations);
        (today.join().unwrap(), every, weak.join().unwrap())
    });

    let (d, se) = edge(&game, &every, &today, t.play);
    println!("the new file against today's: {d:+.3} +- {se:.3} bb/100");
    assert!(se < t.tolerance / 3.0, "can't tell: {se}");
    assert!(d.abs() < t.tolerance, "{d} +- {se}");

    // The test can fail: a file from a hundredth of the iterations does.
    let (weak, se) = edge(&game, &weak, &today, t.play);
    println!("a hundredth of its iterations: {weak:+.3} +- {se:.3} bb/100");
    assert!(weak < -t.tolerance, "{weak} +- {se}");
    (every, today)
}

#[test]
fn a_small_holdem_game_agrees_with_todays_trainer() {
    let t = Agreement {
        today: Budget {
            seed: 1_316_505,
            iterations: 1_200_000,
        },
        every: Budget {
            seed: 1_316_506,
            iterations: 120_000,
        },
        play: (1_000_000, 1_316_509),
        tolerance: 3.0,
    };
    agree(&t);
}

#[test]
#[ignore = "slow: a_small_holdem_game_agrees_with_todays_trainer is its fast twin"]
fn a_small_holdem_game_agrees_with_todays_trainer_at_length() {
    let t = Agreement {
        today: Budget {
            seed: 1_316_501,
            iterations: 4_000_000,
        },
        every: Budget {
            seed: 1_316_502,
            iterations: 400_000,
        },
        play: (8_000_000, 1_316_507),
        tolerance: 1.0,
    };
    let (every, today) = agree(&t);
    let game = Arc::new(table(3, 10));
    let attack = |file: &StrategyFile| {
        let response = ResponseGame::new(game.clone(), file).unwrap();
        let cfg = MccfrConfig::new(Sampling::External, 1_316_510).threads(4);
        let mut solver = Mccfr::new(response, cfg);
        solver.run(4_000_000);
        let br = StrategyFile::from_file_game(&solver, None, None, None, 0.0).file;
        response_value(&game, &br, file, None, 4_000_000, 1_316_511).unwrap()
    };
    let (new, old) = (attack(&every), attack(&today));
    let more = new.bb_per_100 - old.bb_per_100;
    println!(
        "a best response wins {:.3} +- {:.3} against the new file, {:.3} +- {:.3} against today's",
        new.bb_per_100, new.std_err, old.bb_per_100, old.std_err
    );
    assert!(more < 3.0, "{more}: {new:?}, {old:?}");
}

/// The folder of built tables the ignored tests below run on, or `None`: nothing to check.
fn built() -> Option<PathBuf> {
    let tables = std::env::var_os("BLUEPRINT_TABLES").map(PathBuf::from);
    if tables.is_none() {
        eprintln!("BLUEPRINT_TABLES is not set: nothing to check");
    }
    tables
}

/// The trainer itself on built tables: watched, with snapshots, reports and saves on the way,
/// it is the run without them; stopped and resumed, the run in one session; and a run of one
/// kind is never resumed as the other.
#[test]
#[ignore = "needs built tables: set BLUEPRINT_TABLES to their directory"]
fn the_trainer_runs_it_on_built_tables() {
    use blueprint::{Buckets, Progress, Session, TableRun, Watch};
    use std::time::Duration;

    let Some(tables) = built() else { return };
    let buckets = Arc::new(Buckets::load(&tables).unwrap());
    let base = Scratch::new("trainer");
    let spec = spec(&tables);
    let open = |name: &str| TableRun::open_with(spec.clone(), &base.path(name), buckets.clone());
    let checkpoint = |name: &str| std::fs::read(TableRun::checkpoint_path(&base.path(name)));

    let mut plain = open("a").unwrap();
    plain.train(2_000, None).unwrap();
    let whole = plain.export().unwrap().file;
    assert_eq!(whole.header.table.as_ref(), Some(&spec));

    let mut run = open("b").unwrap();
    let (mut reports, mut shots, mut saved) = (Vec::<Progress>::new(), Vec::new(), Vec::new());
    for until in [700, 2_000] {
        run.train_watched(
            until,
            Watch {
                save_every: Duration::from_millis(100),
                report_every: Duration::from_millis(50),
                snapshots: &[300, 1_000, 1_500, 5_000],
                report: &mut |p| {
                    reports.push(p.clone());
                    Ok(())
                },
                snapshot: &mut |run| {
                    shots.push((run.solver.iterations(), run.train_seconds()));
                    Ok(())
                },
                saved: &mut |s| {
                    saved.push(s.clone());
                    Ok(())
                },
            },
        )
        .unwrap();
        // The second half on a run opened again.
        drop(run);
        run = open("b").unwrap();
        assert_eq!(run.solver.iterations(), until);
    }
    assert!(checkpoint("a").unwrap() == checkpoint("b").unwrap());
    assert_eq!(whole.probs, run.export().unwrap().file.probs);
    assert_eq!(
        shots.iter().map(|s| s.0).collect::<Vec<_>>(),
        [300, 1_000, 1_500]
    );
    assert!(shots.windows(2).all(|w| 0.0 < w[0].1 && w[0].1 < w[1].1));
    let legs = |s: &[Session]| s.iter().map(|s| (s.from, s.to)).collect::<Vec<_>>();
    assert_eq!(legs(run.sessions()), legs(&saved));
    assert_eq!(saved.first().unwrap().from, 0);
    assert!(saved.windows(2).all(|w| w[0].to == w[1].from));
    let last = reports.last().unwrap();
    assert_eq!((last.iterations, last.lock_waits), (2_000, 0));
    assert!(reports.windows(2).all(|w| w[0].visited <= w[1].visited));
    let (mut sets, mut slots) = (0, 0);
    run.solver.for_each_set(|_, regrets, _| {
        sets += 1;
        slots += regrets.len() as u64;
    });
    assert_eq!((last.visited, last.row_bytes), (sets, 12 * slots));

    // Today's trainer refuses the folder, and this one refuses today's.
    let mut other = spec.clone();
    other.training.every_hand = false;
    assert!(TableRun::open_with(other.clone(), &base.path("a"), buckets.clone()).is_err());
    let mut today = TableRun::open_with(other, &base.path("c"), buckets.clone()).unwrap();
    today.train(100, None).unwrap();
    assert!(open("c").is_err());
    // Even where only the checkpoint says so.
    std::fs::remove_file(base.path("c").join("spec.json")).unwrap();
    assert!(open("c").is_err());
}

/// A disk with no room for a second checkpoint: a save that is due is put off while training goes on,
/// the last one waits for its room, and the run is the one with room. What a killed save left behind goes.
#[test]
#[ignore = "needs built tables: set BLUEPRINT_TABLES to their directory"]
fn a_save_waits_for_room_on_the_disk() {
    use blueprint::{free_bytes, Buckets, TableRun, Watch};
    use std::sync::atomic::{AtomicU64, Ordering::SeqCst};
    use std::time::{Duration, Instant};
    static FREE: AtomicU64 = AtomicU64::new(u64::MAX);

    let Some(tables) = built() else { return };
    let buckets = Arc::new(Buckets::load(&tables).unwrap());
    let base = Scratch::new("room");
    assert!(free_bytes(&base.path(".")).unwrap() > 1 << 20);
    let open = |name: &str| TableRun::open_with(spec(&tables), &base.path(name), buckets.clone()).unwrap();
    let mut plain = open("a");
    plain.train(3_000, None).unwrap();
    let mut run = open("b");
    run.set_free(|_| Some(FREE.load(SeqCst)));
    let path = TableRun::checkpoint_path(&base.path("b"));
    let half = cfr::unfinished(&path);
    let (mut reports, mut saved) = (0, Vec::new());
    let full_since = std::cell::Cell::new(0);
    run.train_watched(
        3_000,
        Watch {
            save_every: Duration::from_millis(50),
            report_every: Duration::from_millis(20),
            snapshots: &[],
            report: &mut |p| {
                reports += 1;
                if full_since.get() > 0 && p.iterations < 3_000 {
                    assert!(p.iterations > full_since.get(), "training goes on");
                }
                if p.iterations == 3_000 {
                    // The last save waits for its own room, and for no more than that.
                    let save = std::fs::metadata(&path).unwrap().len();
                    FREE.store(save, SeqCst);
                    std::thread::spawn(move || {
                        std::thread::sleep(Duration::from_millis(1_500));
                        FREE.store(save + save / 100, SeqCst);
                    });
                }
                Ok(())
            },
            snapshot: &mut |_| Ok(()),
            saved: &mut |s| {
                saved.push((s.to, Instant::now()));
                if full_since.get() == 0 {
                    full_since.set(s.to);
                    std::fs::write(&half, b"half a save").unwrap();
                    FREE.store(std::fs::metadata(&path).unwrap().len() * 5 / 4, SeqCst);       // room for a save, but not for a strategy file too
                }
                Ok(())
            },
        },
    )
    .unwrap();
    let full_since = full_since.get();
    assert!(reports > 5, "{reports}");
    assert_eq!(saved.iter().map(|s| s.0).collect::<Vec<_>>(), [full_since, 3_000]);
    assert!(full_since < 3_000 && !half.exists());
    assert!(run.sessions().last().unwrap().seconds < (saved[1].1 - saved[0].1).as_secs_f64() - 1.0, "the wait isn't training time");
    let bytes = |name: &str| std::fs::read(TableRun::checkpoint_path(&base.path(name))).unwrap();
    assert!(bytes("a") == bytes("b"));

    // Anything else that is written waits in the same way, and not for more than it needs.
    FREE.store(1_000, SeqCst);
    run.wait_for_room("a file", 1_000).unwrap();
    let start = Instant::now();
    std::thread::spawn(|| {
        std::thread::sleep(Duration::from_millis(1_500));
        FREE.store(1_001, SeqCst);
    });
    run.wait_for_room("a file", 1_001).unwrap();
    assert!(start.elapsed() > Duration::from_millis(1_400));

    // While it waits it goes on saying so, with JSON lines: the job that reads them ends a silent trainer.
    let mut lines = Vec::new();
    run.wait_for_room_saying("a file", 1_001, Duration::from_millis(100), &mut |line| lines.push(line.clone())).unwrap();
    assert!(lines.is_empty(), "there is room");
    std::thread::spawn(|| {
        std::thread::sleep(Duration::from_millis(1_500));
        FREE.store(1_002, SeqCst);
    });
    run.wait_for_room_saying("a file", 1_002, Duration::from_millis(100), &mut |line| lines.push(line.clone())).unwrap();
    assert!((5..=15).contains(&lines.len()), "{}", lines.len());
    assert!(lines.iter().all(|x| x["event"] == "waiting for room" && x["what"] == "a file" && x["bytes"] == 1_002 && x.get("iterations").is_none()));
}

/// The cloud trainer's contract and the commands on its files, on built tables: a run stopped
/// by SIGTERM exits 75 with its state saved and goes on from there; strategies at iterations
/// listed in advance; `export` of the checkpoint, `table-match` and `respond`.
#[test]
#[cfg(unix)]
#[ignore = "needs built tables: set BLUEPRINT_TABLES to their directory"]
fn the_cloud_trainer_and_the_commands_take_it() {
    use serde_json::{json, Value};
    use std::process::{Command, Stdio};

    let Some(tables) = built() else { return };
    let base = Scratch::new("cloud");
    let (config, dir) = (base.path("config.json"), base.path("run"));
    std::fs::create_dir_all(&dir).unwrap();
    let mut spec = spec(&tables);
    spec.training.threads = 2;
    let write = |strategies: Value| {
        let c = json!({"spec": spec, "until": 60_000, "every_minutes": 0.02,
                       "report_minutes": 0.01, "strategies": strategies});
        std::fs::write(&config, c.to_string()).unwrap();
    };
    let blueprint = || Command::new(env!("CARGO_BIN_EXE_blueprint"));
    let trainer = |resume: bool| {
        let mut c = blueprint();
        c.arg("--config")
            .arg(&config)
            .arg("--checkpoint-dir")
            .arg(&dir);
        if resume {
            c.arg("--resume");
        }
        c.stdout(Stdio::piped()).stderr(Stdio::piped());
        c
    };
    let lines = |out: &[u8]| -> Vec<Value> {
        String::from_utf8_lossy(out)
            .lines()
            .map(|l| serde_json::from_str(l).unwrap())
            .collect()
    };
    // Points out of order, past the end, or given both ways, are refused.
    for bad in [
        json!({"at": [2_000, 1_000]}),
        json!({"at": [70_000]}),
        json!({"at": [1_000], "first": 10, "factor": 2}),
        json!({"first": 10}),
    ] {
        write(bad);
        assert!(!trainer(false).output().unwrap().status.success());
    }
    write(json!({"at": [1_000, 20_000]}));

    // Stopped once it has saved.
    let child = trainer(false).spawn().unwrap();
    let started = std::time::Instant::now();
    while !dir.join("checkpoint.ckpt").exists() {
        assert!(started.elapsed().as_secs() < 120, "no checkpoint");
        std::thread::sleep(std::time::Duration::from_millis(5));
    }
    let stopped = Command::new("kill").arg(child.id().to_string()).status();
    assert!(stopped.unwrap().success());
    let out = child.wait_with_output().unwrap();
    assert_eq!(out.status.code(), Some(75), "{out:?}");
    let first = lines(&out.stdout);
    let last = first.last().unwrap();
    assert_eq!(last["event"], "saved on SIGTERM");
    let at = last["iterations"].as_u64().unwrap();
    assert!(at < 60_000);

    // The rest.
    let out = trainer(true).output().unwrap();
    assert!(out.status.success(), "{out:?}");
    let second = lines(&out.stdout);
    assert_eq!(second[0]["event"], "resumed");
    assert_eq!(second[0]["iterations"], at);
    assert_eq!(second.last().unwrap()["event"], "done");
    let reports: Vec<&Value> = second
        .iter()
        .filter(|l| l["visited"].is_u64() && l["event"].is_null())
        .collect();
    for r in &reports {
        for key in [
            "iterations_per_second",
            "row_bytes",
            "resident_bytes",
            "info_sets",
        ] {
            assert!(r[key].as_f64().unwrap() > 0.0, "{key}: {r}");
        }
    }
    assert_eq!(reports.last().unwrap()["iterations"], 60_000);
    let stages = std::fs::read_to_string(dir.join("stages.jsonl")).unwrap();
    let stages = lines(stages.as_bytes());
    let points: Vec<_> = stages
        .iter()
        .map(|s| s["iterations"].as_u64().unwrap())
        .collect();
    assert_eq!(points, [1_000, 20_000, 60_000]);
    let strategy = dir.join("strategy.bps");
    for (stage, name) in
        stages
            .iter()
            .zip(["strategy-1000.bps", "strategy-20000.bps", "strategy.bps"])
    {
        let print = StrategyFile::fingerprint(&dir.join(name)).unwrap();
        assert_eq!(stage["fingerprint"], format!("{print:016x}"));
        StrategyFile::load(&dir.join(name)).unwrap();
    }

    let done = |c: &mut Command| {
        let out = c.output().unwrap();
        assert!(out.status.success(), "{out:?}");
        lines(&out.stdout)
    };
    // The checkpoint's own strategy, in memory and streamed: the trainer's last file.
    for streamed in ["off", "on"] {
        let copy = base.path("copy.bps");
        done(
            blueprint()
                .args(["export", "--streamed", streamed, "--config"])
                .arg(&config)
                .arg("--checkpoint")
                .arg(dir.join("checkpoint.ckpt"))
                .arg("--out")
                .arg(&copy),
        );
        assert_eq!(
            StrategyFile::fingerprint(&copy).unwrap(),
            StrategyFile::fingerprint(&strategy).unwrap()
        );
    }
    let early = dir.join("strategy-1000.bps");
    let both = format!("{},{}", early.display(), strategy.display());
    let line = done(blueprint().args(["table-match", "--strategies", &both, "--deals", "300"]));
    for r in line[0]["report"]["results"].as_array().unwrap() {
        assert_eq!(r["illegal_actions"], 0, "{r}");
        assert_eq!(r["aivat"]["unexplained_decisions"], 0, "{r}");
    }
    let br = base.path("br.bps");
    done(
        blueprint()
            .arg("respond")
            .arg("--strategy")
            .arg(&early)
            .arg("--out")
            .arg(&br)
            .args(["--iterations", "20000", "--threads", "2"]),
    );
    done(
        blueprint()
            .arg("respond-value")
            .arg("--strategy")
            .arg(&early)
            .arg("--response")
            .arg(&br)
            .args(["--hands", "20000"]),
    );

    // `train` with snapshots fixed in advance: its own files and lines.
    let one = base.path("spec.json");
    spec.training.threads = 1;
    std::fs::write(&one, spec.to_json()).unwrap();
    let train = |dir: &str, more: &[&str]| {
        done(
            blueprint()
                .arg("train")
                .arg("--spec")
                .arg(&one)
                .arg("--dir")
                .arg(base.path(dir))
                .args(["--until", "900"])
                .args(more),
        )
    };
    let shots = train("shots", &["--snapshots", "200,500"]);
    let plain = train("plain", &[]);
    let of = |lines: &[Value]| -> Vec<(u64, String)> {
        let written = lines.iter().filter(|l| l["strategy"].is_string());
        written
            .map(|l| {
                (
                    l["session"]["to"].as_u64().unwrap_or(0),
                    l["fingerprint"].to_string(),
                )
            })
            .collect()
    };
    assert_eq!(of(&shots).len(), 3);
    assert_eq!(
        of(&shots).last(),
        of(&plain).last(),
        "snapshots change nothing"
    );
}

/// A run goes on from another's last checkpoint, in another unit and with other discounts, as
/// the cloud trainer: only from the one it names, whole after a stop, and not under the old name.
#[test]
#[ignore = "needs built tables: set BLUEPRINT_TABLES to their directory"]
fn a_run_goes_on_from_another_ones_checkpoint() {
    use serde_json::{json, Value};
    use std::process::{Command, Output};

    let Some(tables) = built() else { return };
    let base = Scratch::new("going-on");
    let train = |dir: &str, spec: &TableSpec, until: u64, more: Value| -> Output {
        let (config, dir) = (base.path("config.json"), base.path(dir));
        std::fs::create_dir_all(&dir).unwrap();
        let mut c = json!({"spec": spec, "until": until, "strategies": {"at": [1_000]},
                           "stage_prefix": dir.file_name().unwrap().to_str().unwrap()});
        for (k, v) in more.as_object().unwrap() {
            c[k] = v.clone();
        }
        std::fs::write(&config, c.to_string()).unwrap();
        let mut c = Command::new(env!("CARGO_BIN_EXE_blueprint"));
        c.arg("--config").arg(&config).arg("--checkpoint-dir").arg(&dir).output().unwrap()
    };
    let lines = |out: &Output| -> Vec<Value> {
        assert!(out.status.success(), "{out:?}");
        let text = String::from_utf8_lossy(&out.stdout).into_owned();
        text.lines().map(|l| serde_json::from_str(l).unwrap()).collect()
    };
    let refused = |out: Output, why: &str| {
        let err = String::from_utf8_lossy(&out.stderr).into_owned();
        assert!(!out.status.success() && err.contains(why), "{err}");
    };
    let hand_over = |to: &str| {
        std::fs::create_dir_all(base.path(to)).unwrap();
        std::fs::copy(base.path("old/checkpoint.ckpt"), base.path(to).join("checkpoint.ckpt")).unwrap();
    };

    let old = spec(&tables);
    let linear = old.training.linear;
    lines(&train("old", &old, 4_000, json!({})));
    let mut new = old.clone();
    new.training.compact_scale = Some(25.0);
    new.training.regret_floor = Some(-8e7);
    new.training.linear = Some([500, 6_000]);
    let from = json!({"goes_on_from": {"iterations": 4_000, "compact_scale": 100.0,
                                       "regret_floor": old.training.regret_floor, "linear": linear}});

    refused(train("new", &new, 8_000, from.clone()), "is not there");
    hand_over("new");
    refused(train("new", &new, 8_000, json!({})), "not the spec's settings");
    let mut wrong = from.clone();
    wrong["goes_on_from"]["iterations"] = json!(3_999);
    refused(train("new", &new, 8_000, wrong), "not the one to go on from");
    let mut other = new.clone();
    other.training.seed += 1;
    std::fs::remove_file(base.path("new/spec.json")).unwrap();
    refused(train("new", &other, 8_000, from.clone()), "not the one to go on from");
    std::fs::remove_file(base.path("new/spec.json")).unwrap();
    refused(train("old", &new, 8_000, from.clone()), "holds another run");

    // In one go, and with a stop in the middle: the same file.
    let first = lines(&train("new", &new, 8_000, from.clone()));
    assert_eq!((&first[0]["event"], &first[0]["iterations"]), (&json!("resumed"), &json!(4_000)));
    assert_eq!(first[0]["goes_on_from"], from["goes_on_from"]);
    hand_over("half");
    lines(&train("half", &new, 6_000, from.clone()));
    let rest = lines(&train("half", &new, 8_000, from.clone()));
    assert_eq!(rest[0]["iterations"], 6_000);
    let last = |lines: &[Value]| {
        let stages = lines.iter().filter(|l| l["event"] == "stage");
        stages.last().unwrap()["fingerprint"].clone()
    };
    assert_eq!(last(&first), last(&rest));
    // The room above is four times as large, and nothing was cut off.
    let stage = first.iter().rfind(|l| l["event"] == "stage").unwrap();
    assert_eq!(stage["regrets"]["ceiling"], i32::MAX as f64 / 25.0);
}

/// A trembling hand is part of the run: the file's header has it, a run stopped and opened again
/// trembles on as if it had never stopped, and one that is opened with another hand, or none, is
/// refused, also on a new machine that has only the checkpoint and the log.
#[test]
#[ignore = "needs built tables: set BLUEPRINT_TABLES to their directory"]
fn a_trembling_hand_is_the_runs_own() {
    use blueprint::{Buckets, TableRun};

    let Some(tables) = built() else { return };
    let buckets = Arc::new(Buckets::load(&tables).unwrap());
    let base = Scratch::new("tremble");
    let spec_with = |tremble| {
        let mut spec = spec(&tables);
        spec.training.tremble = tremble;
        spec
    };
    let hand = |chance, corrected| Some(TrembleSettings { chance, corrected });
    let open = |spec: &TableSpec, name: &str| TableRun::open_with(spec.clone(), &base.path(name), buckets.clone());
    let probs = |name: &str, tremble, stops: &[u64]| {
        let spec = spec_with(tremble);
        for &until in stops {
            open(&spec, name).unwrap().train(until, None).unwrap();
        }
        let file = open(&spec, name).unwrap().export().unwrap().file;
        assert_eq!(file.header.table.as_ref(), Some(&spec));
        let text = serde_json::to_string(&file.header).unwrap();
        assert_eq!(text.contains("tremble"), tremble.is_some());
        file.probs
    };
    let without = probs("without", None, &[2_000]);
    for (name, tremble) in [("plain", hand(0.05, None)), ("corrected", hand(0.05, Some(0.1)))] {
        let whole = probs(name, tremble, &[2_000]);
        assert!(whole != without, "{name}");
        let stopped = format!("{name}-stopped");
        assert!(whole == probs(&stopped, tremble, &[700, 2_000]), "{name}");

        for other in [None, hand(0.02, None), hand(0.05, Some(0.2))] {
            let why = open(&spec_with(other), &stopped).err().unwrap().to_string();
            assert!(why.contains("holds another run"), "{why}");
        }
        // The new machine: no spec.json came from the bucket.
        for other in [None, hand(0.02, None), hand(0.05, Some(0.2))] {
            let _ = std::fs::remove_file(base.path(&stopped).join("spec.json"));
            let why = open(&spec_with(other), &stopped).err().unwrap().to_string();
            assert!(why.contains("keeps its trembling hand"), "{why}");
        }
        std::fs::remove_file(base.path(&stopped).join("spec.json")).unwrap();
        assert_eq!(open(&spec_with(tremble), &stopped).unwrap().solver.iterations(), 2_000);
    }
    let why = open(&spec_with(hand(0.05, None)), "without").err().unwrap().to_string();
    assert!(why.contains("holds another run"), "{why}");
}

/// The ways of `cfr::Sharing` and memory written first, on built tables: the cloud trainer takes
/// them, stops on SIGTERM and goes on, also without them, and its files come as before; a run
/// that isn't every-hand refuses them. `speeds` times the ways and finds every update again.
#[test]
#[cfg(unix)]
#[ignore = "needs built tables: set BLUEPRINT_TABLES to their directory"]
fn the_ways_to_share_rows_reach_the_cloud_trainer_and_speeds() {
    use serde_json::{json, Value};
    use std::process::{Command, Stdio};

    let Some(tables) = built() else { return };
    let base = Scratch::new("sharing");
    let (config, dir) = (base.path("config.json"), base.path("run"));
    std::fs::create_dir_all(&dir).unwrap();
    let mut spec = spec(&tables);
    spec.training.threads = 4;
    let trainer = |spec: &TableSpec, more: Value| {
        let mut c = json!({"spec": spec, "until": 60_000, "every_minutes": 0.02,
                           "report_minutes": 0.01, "strategies": {"at": [1_000]}});
        for (k, v) in more.as_object().unwrap() {
            c[k] = v.clone();
        }
        std::fs::write(&config, c.to_string()).unwrap();
        let mut c = Command::new(env!("CARGO_BIN_EXE_blueprint"));
        c.arg("--config").arg(&config);
        c.arg("--checkpoint-dir").arg(&dir);
        if dir.join("checkpoint.ckpt").exists() {
            c.arg("--resume");
        }
        c.stdout(Stdio::piped()).stderr(Stdio::piped());
        c
    };
    let lines = |out: &[u8]| -> Vec<Value> {
        let text = String::from_utf8_lossy(out).into_owned();
        let read = |l: &str| serde_json::from_str(l).unwrap();
        text.lines().map(read).collect()
    };
    let new = json!({"sharing": {"patient": true, "merge_every": 64}, "written_first": true});

    let mut other = spec.clone();
    other.training.every_hand = false;
    let refused = trainer(&other, new.clone()).output().unwrap();
    assert!(!refused.status.success());
    let why = String::from_utf8_lossy(&refused.stderr).into_owned();
    assert!(why.contains("every-hand run"), "{why}");

    let child = trainer(&spec, new.clone()).spawn().unwrap();
    let started = std::time::Instant::now();
    while !dir.join("checkpoint.ckpt").exists() {
        assert!(started.elapsed().as_secs() < 120, "no checkpoint");
        std::thread::sleep(std::time::Duration::from_millis(5));
    }
    let stopped = Command::new("kill").arg(child.id().to_string()).status();
    assert!(stopped.unwrap().success());
    let out = child.wait_with_output().unwrap();
    assert_eq!(out.status.code(), Some(75), "{out:?}");
    let first = lines(&out.stdout);
    assert_eq!(first[0]["event"], "started");
    assert_eq!(first[0]["sharing"], new["sharing"]);
    assert!(first[0]["written_first"]["bytes"].is_u64(), "{}", first[0]);
    let at = first.last().unwrap()["iterations"].as_u64().unwrap();
    assert!(at < 60_000);

    // A trembling hand is part of it, and the first line says so.
    assert!(first[0].get("tremble").is_none());
    let mut trembling = spec.clone();
    trembling.training.tremble = Some(TrembleSettings { chance: 0.02, corrected: None });
    let out = trainer(&trembling, new.clone()).output().unwrap();
    let why = String::from_utf8_lossy(&out.stderr).into_owned();
    assert!(!out.status.success() && why.contains("holds another run"), "{why}");

    // On in today's way: how the threads share rows isn't part of the run.
    let out = trainer(&spec, json!({})).output().unwrap();
    assert!(out.status.success(), "{out:?}");
    let second = lines(&out.stdout);
    assert_eq!((&second[0]["event"], &second[0]["iterations"]), (&json!("resumed"), &json!(at)));
    assert!(second[0].get("sharing").is_none() && second[0].get("written_first").is_none());
    assert_eq!(second.last().unwrap()["event"], "done");
    for name in ["strategy-1000.bps", "strategy.bps"] {
        StrategyFile::load(&dir.join(name)).unwrap();
    }

    // From the start with a trembling hand, in one go.
    std::fs::remove_dir_all(&dir).unwrap();
    let out = trainer(&trembling, new).output().unwrap();
    assert!(out.status.success(), "{out:?}");
    assert_eq!(lines(&out.stdout)[0]["tremble"], json!({"chance": 0.02}));
    let file = StrategyFile::load(&dir.join("strategy.bps")).unwrap();
    assert_eq!(file.header.table.unwrap().training.tremble, trembling.training.tremble);

    let leg = |name: &str, threads: usize, every: u32| {
        json!({"name": name, "threads": threads, "patient": every > 0, "merge_every": every,
               "tremble": (name == "two").then_some(json!({"chance": 0.1, "corrected": 0.1})),
               "pieces": [0.2, 0.2]})
    };
    (spec.training.linear, spec.training.compact_scale) = (None, Some(100.0));
    let plan = json!({"spec": spec, "starts": [
        {"name": "fresh", "legs": [leg("today", 4, 0)]},
        {"name": "count", "written_first": true, "count_updates": true,
         "legs": [leg("new", 4, 64), leg("two", 2, 7)]}]});
    let (file, out) = (base.path("plan.json"), base.path("speeds.jsonl"));
    std::fs::write(&file, plan.to_string()).unwrap();
    let mut c = Command::new(env!("CARGO_BIN_EXE_blueprint"));
    let run = c.arg("speeds").arg("--plan").arg(&file).arg("--out").arg(&out);
    let run = run.output().unwrap();
    assert!(run.status.success(), "{run:?}");
    let got = lines(&std::fs::read(&out).unwrap());
    assert_eq!(got, lines(&run.stdout));
    let events: Vec<_> = got.iter().map(|x| x["event"].as_str().unwrap()).collect();
    let expected = "game start leg speed start leg speed leg speed updates";
    assert_eq!(events.join(" "), expected);
    for x in got.iter().filter(|x| x["event"] == "speed") {
        assert!(x["rounds_per_second"].as_f64().unwrap() > 0.0, "{x}");
        assert_eq!(x["by_piece"].as_array().unwrap().len(), 2);
        assert_eq!(x["copied_points"].as_u64().unwrap() > 0, x["leg"] != "today");
        assert_eq!(x.get("tremble").is_some(), x["leg"] == "two");
    }
    let updates = got.last().unwrap();
    assert!(updates["added"]["strategies"].as_u64().unwrap() > 0);
    assert_eq!(updates["lost"]["regrets"], 0, "{updates}");
    assert!(updates["lost"]["strategies"].as_f64().unwrap().abs() < 0.5, "{updates}");
}
