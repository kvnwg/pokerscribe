//! The bucket tables in a blueprint run.
//!
//! The first test uses the abstraction crate's small fixture tables (a 20-card deck) and
//! runs everywhere. The ignored ones need built tables for the full deck: set
//! `BLUEPRINT_TABLES` to their directory, or they do nothing and pass (so that a run of
//! every ignored test stays green without them). The nightly workflow (`rust-slow.yml`)
//! builds k10 and k50 and sets `BLUEPRINT_TABLES` and `BLUEPRINT_OTHER_TABLES`:
//!
//! ```text
//! BLUEPRINT_TABLES=~/abstraction/k10 cargo test --release -p blueprint --test tables -- --ignored
//! ```

use std::path::{Path, PathBuf};
use std::sync::Arc;

use abstract_game::{Bucketer, Street};
use abstraction::Abstraction;
use blueprint::{tables_info, Blueprint, Buckets, Run, Spec, TableRun, TableSpec, Training};
use cfr::{Rng, Solver};
use lbr::{play_match, LbrConfig, MatchConfig};

fn fixture() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join("../abstraction/tests/fixtures/small")
}

#[test]
fn small_deck_tables_are_described_and_refused() {
    let abstraction = Abstraction::load(&fixture()).unwrap();
    let info = tables_info(&abstraction);
    // Preflop, every class of two hole cards is its own bucket: 25 with 5 ranks.
    let ranks = abstraction.deck().ranks() as u64;
    assert_eq!(ranks, 5);
    assert_eq!(info.buckets[0], ranks * ranks);
    assert!(
        info.buckets[1..].iter().all(|&b| b > 1 && b <= 12),
        "{info:?}"
    );
    for (checksum, street) in info.checksums.iter().zip([
        abstraction::Street::Flop,
        abstraction::Street::Turn,
        abstraction::Street::River,
    ]) {
        assert_eq!(checksum, &abstraction.table(street).unwrap().checksum());
        assert_eq!(checksum.len(), 16);
    }
    assert!(
        info.river_feature.starts_with("ochs"),
        "{}",
        info.river_feature
    );
    // The abstract game deals 52 cards: a blueprint refuses tables for fewer.
    let err = Buckets::load(&fixture()).err().expect("refused");
    assert!(err.to_string().contains("deck of 5 ranks"), "{err}");
}

#[test]
#[ignore = "needs built tables: set BLUEPRINT_TABLES to their directory"]
fn a_run_trains_resumes_saves_and_plays() {
    let Some(dir) = std::env::var_os("BLUEPRINT_TABLES") else {
        eprintln!("BLUEPRINT_TABLES is not set: nothing to check");
        return;
    };
    let tables = PathBuf::from(dir);
    let buckets = Arc::new(Buckets::load(&tables).unwrap());

    // The adapter gives the tables' own buckets.
    let abstraction = buckets.abstraction();
    let mut rng = Rng::new(1);
    for _ in 0..2_000 {
        let mut deck: Vec<u8> = (0..52).collect();
        for i in 0..7 {
            let j = i + rng.below(52 - i);
            deck.swap(i, j);
        }
        let hole = [deck[0], deck[1]];
        for n in [0, 3, 4, 5] {
            let board = &deck[2..2 + n];
            assert_eq!(
                buckets.bucket(hole, board),
                abstraction.bucket(&hole, board) as u64
            );
        }
    }
    assert_eq!(buckets.num_buckets(Street::Preflop), 169);

    // Train, stop, resume: the iterations carry on and the log has both sessions.
    let run_dir = std::env::temp_dir().join(format!("blueprint-run-{}", std::process::id()));
    let _ = std::fs::remove_dir_all(&run_dir);
    let spec = Spec {
        stack_bb: 10,
        menu: "minimal".into(),
        abstraction: tables.clone(),
        training: Training {
            threads: 2,
            linear: Some([10_000, 50_000]),
            ..Training::default()
        },
        ante: 0,
        rake: Default::default(),
    };
    let mut run = Run::open_with(spec.clone(), &run_dir, buckets.clone()).unwrap();
    let first = run.train(40_000, None).unwrap();
    assert_eq!((first.from, first.to), (0, 40_000));
    drop(run);
    let mut run = Run::open_with(spec.clone(), &run_dir, buckets.clone()).unwrap();
    assert_eq!(run.solver.iterations(), 40_000);
    let second = run.train(80_000, None).unwrap();
    assert_eq!((second.from, second.to), (40_000, 80_000));
    assert_eq!(run.sessions().len(), 2);
    assert!(second.bytes_per_info_set > 0.0 && second.info_sets > 0);
    // Another spec in the same directory is refused.
    let other = Spec {
        stack_bb: 11,
        ..spec.clone()
    };
    assert!(Run::open_with(other, &run_dir, buckets.clone()).is_err());

    // Saved, loaded with its tables, played against LBR.
    let export = run.export().unwrap();
    assert!(export.file.header.tables.is_some());
    let path = run_dir.join("strategy.bps");
    export.file.save(&path).unwrap();
    let blueprint = Blueprint::load(&path, None).unwrap();
    let table = MatchConfig {
        stack: 1_000,
        ..MatchConfig::acpc(400, 3)
    };
    let r = play_match(&blueprint, &LbrConfig::default(), &table);
    assert!(r.bb_per_100.is_finite());
    assert!(blueprint.decisions() > 0);
    // The file refuses tables other than its own.
    if let Some(other) = std::env::var_os("BLUEPRINT_OTHER_TABLES") {
        let err = Blueprint::load(&path, Some(Path::new(&other)))
            .err()
            .expect("refused");
        assert!(err.to_string().contains("not the ones"), "{err}");
    }
    std::fs::remove_dir_all(&run_dir).unwrap();
}

/// The `tools/cloud` trainer contract (its README, "The trainer"): progress lines, a save
/// and exit code 75 on SIGTERM, `--resume` carrying on, exit 0 and a strategy at the end.
#[test]
#[ignore = "needs built tables: set BLUEPRINT_TABLES to their directory"]
fn the_cloud_trainer_keeps_the_contract() {
    use std::io::{BufRead, BufReader};
    use std::process::{Command, Stdio};

    let Some(tables) = std::env::var_os("BLUEPRINT_TABLES") else {
        eprintln!("BLUEPRINT_TABLES is not set: nothing to check");
        return;
    };
    let dir = std::env::temp_dir().join(format!("blueprint-cloud-{}", std::process::id()));
    let _ = std::fs::remove_dir_all(&dir);
    std::fs::create_dir_all(&dir).unwrap();
    let spec = Spec {
        stack_bb: 10,
        menu: "minimal".into(),
        abstraction: PathBuf::from(tables),
        training: Training {
            threads: 2,
            ..Training::default()
        },
        ante: 0,
        rake: Default::default(),
    };
    let until = 6_000_000u64;
    let config = dir.join("config.json");
    std::fs::write(
        &config,
        serde_json::json!({"spec": spec, "until": until, "every_minutes": 0.01}).to_string(),
    )
    .unwrap();
    let ckdir = dir.join("ck");
    let trainer = |resume: bool| {
        let mut c = Command::new(env!("CARGO_BIN_EXE_blueprint"));
        c.arg("--config")
            .arg(&config)
            .arg("--checkpoint-dir")
            .arg(&ckdir);
        if resume {
            c.arg("--resume");
        }
        c.args(["--threads", "2"]).stdout(Stdio::piped());
        c
    };
    let progress = |line: &str| -> Option<u64> {
        let v: serde_json::Value = serde_json::from_str(line).expect("JSON lines");
        assert_eq!(v["target_iterations"], until);
        v.get("event")
            .is_none()
            .then(|| v["iterations"].as_u64().unwrap())
    };

    // --resume with nothing to resume is an error, not a fresh start.
    assert!(!trainer(true).status().unwrap().success());

    // Started, two progress lines (each after a save), then SIGTERM.
    let mut child = trainer(false).spawn().unwrap();
    let mut lines = BufReader::new(child.stdout.take().unwrap()).lines();
    let first = lines.next().unwrap().unwrap();
    assert!(first.contains("\"started\""), "{first}");
    let mut seen = Vec::new();
    while seen.len() < 2 {
        seen.extend(progress(&lines.next().unwrap().unwrap()));
    }
    assert!(Run::checkpoint_path(&ckdir).exists());
    let killed = Command::new("kill")
        .args(["-TERM", &child.id().to_string()])
        .status()
        .unwrap();
    assert!(killed.success());
    let mut last = *seen.last().unwrap();
    for line in lines {
        last = progress(&line.unwrap()).unwrap_or(last);
    }
    let status = child.wait().unwrap();
    assert_eq!(status.code(), Some(75), "a stop saves and exits with 75");
    assert!(last < until, "stopped before the end");

    // Resumed: it carries on from the save and finishes.
    let out = trainer(true).output().unwrap();
    assert!(out.status.success());
    let text = String::from_utf8(out.stdout).unwrap();
    let mut lines = text.lines();
    let resumed: serde_json::Value = serde_json::from_str(lines.next().unwrap()).unwrap();
    assert_eq!(resumed["event"], "resumed");
    assert_eq!(resumed["iterations"].as_u64(), Some(last));
    let finished: serde_json::Value = serde_json::from_str(text.lines().last().unwrap()).unwrap();
    assert_eq!(finished["event"], "done");
    assert_eq!(finished["iterations"].as_u64(), Some(until));
    let file = blueprint::StrategyFile::load(&ckdir.join("strategy.bps")).unwrap();
    assert_eq!(file.header.iterations, until);
    std::fs::remove_dir_all(&dir).unwrap();
}

/// The cloud trainer's strategy files at fixed stages: one file and one `stages.jsonl` line
/// per stage, the change measured from the second stage on, through a SIGTERM and a resume;
/// `strategy.bps` at the end; and `export` from the last checkpoint gives the same strategy.
#[test]
#[ignore = "needs built tables: set BLUEPRINT_TABLES to their directory"]
fn the_cloud_trainer_writes_strategies_at_stages() {
    use std::io::{BufRead, BufReader};
    use std::process::{Command, Stdio};

    let Some(tables) = std::env::var_os("BLUEPRINT_TABLES") else {
        eprintln!("BLUEPRINT_TABLES is not set: nothing to check");
        return;
    };
    let dir = std::env::temp_dir().join(format!("blueprint-stages-{}", std::process::id()));
    let _ = std::fs::remove_dir_all(&dir);
    std::fs::create_dir_all(&dir).unwrap();
    let spec = Spec {
        stack_bb: 10,
        menu: "minimal".into(),
        abstraction: PathBuf::from(tables),
        training: Training {
            threads: 2,
            linear: Some([100_000, 1_000_000]),
            pruning: Some(blueprint::PruneSettings {
                warmup: 1_000_000,
                threshold: -1_000.0,
                probability: 0.95,
                importance_weighted: false,
            }),
            ..Training::default()
        },
        ante: 0,
        rake: Default::default(),
    };
    let until = 4_000_000u64;
    let stages = [500_000u64, 1_000_000, 2_000_000, 4_000_000];
    let config = dir.join("config.json");
    std::fs::write(
        &config,
        serde_json::json!({"spec": spec, "until": until, "every_minutes": 0.005,
                           "strategies": {"first": 500_000, "factor": 2}})
        .to_string(),
    )
    .unwrap();
    let ckdir = dir.join("ck");
    let trainer = |resume: bool| {
        let mut c = Command::new(env!("CARGO_BIN_EXE_blueprint"));
        c.arg("--config")
            .arg(&config)
            .arg("--checkpoint-dir")
            .arg(&ckdir);
        if resume {
            c.arg("--resume");
        }
        c.stdout(Stdio::piped());
        c
    };

    // Train past the first stage, then SIGTERM.
    let mut child = trainer(false).spawn().unwrap();
    let mut lines = BufReader::new(child.stdout.take().unwrap()).lines();
    let first: serde_json::Value = serde_json::from_str(&lines.next().unwrap().unwrap()).unwrap();
    assert_eq!(first["event"], "started");
    assert_eq!(first["stages"], serde_json::json!(stages));
    loop {
        let v: serde_json::Value = serde_json::from_str(&lines.next().unwrap().unwrap()).unwrap();
        if v["event"] == "stage" {
            assert_eq!(v["iterations"].as_u64(), Some(stages[0]));
            assert!(
                v["change"].is_null(),
                "nothing to compare the first stage with"
            );
            break;
        }
    }
    let killed = Command::new("kill")
        .args(["-TERM", &child.id().to_string()])
        .status()
        .unwrap();
    assert!(killed.success());
    for line in lines {
        line.unwrap();
    }
    assert_eq!(child.wait().unwrap().code(), Some(75));

    // Resumed to the end.
    let out = trainer(true).output().unwrap();
    assert!(out.status.success());
    let text = String::from_utf8(out.stdout).unwrap();
    let done: serde_json::Value = serde_json::from_str(text.lines().last().unwrap()).unwrap();
    assert_eq!(done["event"], "done");

    // One file and one line per stage (the last one is the end), each change measured
    // against the stage before.
    let log = std::fs::read_to_string(ckdir.join("stages.jsonl")).unwrap();
    let lines: Vec<serde_json::Value> = log
        .lines()
        .map(|l| serde_json::from_str(l).unwrap())
        .collect();
    let at: Vec<u64> = lines
        .iter()
        .map(|v| v["iterations"].as_u64().unwrap())
        .collect();
    assert_eq!(at, stages);
    for (k, v) in lines.iter().enumerate() {
        let file =
            blueprint::StrategyFile::load(&ckdir.join(format!("strategy-{}.bps", stages[k])))
                .unwrap();
        assert_eq!(file.header.iterations, stages[k]);
        let regrets = &v["regrets"]["streets"];
        assert!(regrets["preflop"]["slots"].as_u64().unwrap() > 0, "{v}");
        assert!(v["regrets"]["threshold"].as_f64() == Some(-1_000.0), "{v}");
        if k == 0 {
            continue;
        }
        let change = v["change"].as_f64().unwrap();
        assert!(change > 0.0 && change < 1.0, "{v}");
        assert_eq!(v["change_from"], format!("strategy-{}.bps", stages[k - 1]));
    }
    // Pruning was on after its warm-up.
    assert!(lines[3]["pruning"]["pruned_traversals"].as_u64().unwrap() > 0);
    let last = blueprint::StrategyFile::load(&ckdir.join("strategy.bps")).unwrap();
    assert_eq!(last.header.iterations, until);

    // export: the same strategy from the checkpoint, off the run.
    let exported = dir.join("exported.bps");
    let out = Command::new(env!("CARGO_BIN_EXE_blueprint"))
        .arg("export")
        .arg("--config")
        .arg(&config)
        .arg("--checkpoint")
        .arg(Run::checkpoint_path(&ckdir))
        .arg("--out")
        .arg(&exported)
        .output()
        .unwrap();
    assert!(
        out.status.success(),
        "{}",
        String::from_utf8_lossy(&out.stderr)
    );
    let again = blueprint::StrategyFile::load(&exported).unwrap();
    assert_eq!(again.probs, last.probs);
    assert_eq!(again.header.iterations, until);
    std::fs::remove_dir_all(&dir).unwrap();
}

/// A small gate plan: stages double until the stop rule holds, every result is logged, and
/// a plan started again reads its results back instead of redoing them.
#[test]
#[ignore = "needs built tables: set BLUEPRINT_TABLES to their directory"]
fn a_gate_plan_trains_in_stages_measures_and_resumes() {
    use blueprint::gate::{run_plan, LbrPlan, Plan, PlannedRun, StopRule};

    let Some(tables) = std::env::var_os("BLUEPRINT_TABLES") else {
        eprintln!("BLUEPRINT_TABLES is not set: nothing to check");
        return;
    };
    let dir = std::env::temp_dir().join(format!("blueprint-gate-{}", std::process::id()));
    let _ = std::fs::remove_dir_all(&dir);
    let spec = Spec {
        stack_bb: 10,
        menu: "minimal".into(),
        abstraction: PathBuf::from(tables),
        training: Training {
            threads: 2,
            ..Training::default()
        },
        ante: 0,
        rake: Default::default(),
    };
    let lbr = |seed| LbrPlan {
        hands: 400,
        seed,
        settings: vec!["fc34".into(), "fcpa34".into()],
    };
    let mut plan = Plan {
        dir: dir.clone(),
        first: 50_000,
        max: 400_000,
        save_every_minutes: None,
        stage_lbr: lbr(5),
        final_lbr: lbr(6),
        // Never met: every stage up to `max` is trained.
        stop: StopRule {
            relative: -1e9,
            sigmas: -1e9,
            max_change: Some(0.0),
        },
        runs: vec![PlannedRun {
            name: "a".into(),
            spec,
        }],
        final_readings: vec!["check-or-call".into()],
    };
    run_plan(&plan).unwrap();
    let run = dir.join("a");
    let lines = |name: &str| -> Vec<serde_json::Value> {
        std::fs::read_to_string(run.join(name))
            .unwrap()
            .lines()
            .map(|l| serde_json::from_str(l).unwrap())
            .collect()
    };
    let stages: Vec<u64> = lines("stages.jsonl")
        .iter()
        .map(|v| v["stage"].as_u64().unwrap())
        .collect();
    assert_eq!(stages, [50_000, 100_000, 200_000, 400_000]);
    assert!(lines("stages.jsonl")[1]["change"].as_f64().unwrap() > 0.0);
    assert_eq!(lines("lbr.jsonl").len(), 8);
    let lbr_line = &lines("lbr.jsonl")[0];
    assert!(
        lbr_line["extra"]["decisions"].as_u64().unwrap() > 0,
        "{lbr_line}"
    );
    let progress = lines("progress.jsonl");
    assert_eq!(progress.len(), 3);
    assert!(progress.iter().all(|p| p["converged"] == false));
    // Both settings with the default reading, then with small bets read as checks or calls.
    assert_eq!(lines("final.jsonl").len(), 4);
    assert_eq!(
        lines("final.jsonl")[2]["extra"]["small_bets"],
        "check-or-call"
    );
    let done: serde_json::Value =
        serde_json::from_str(&std::fs::read_to_string(run.join("done.json")).unwrap()).unwrap();
    assert_eq!(done["stage"], 400_000);
    assert_eq!(done["reason"], "reached the largest stage");

    // Started again, nothing is redone; with the done marker gone, the stages and LBR
    // results are read back and only the decision is made again.
    run_plan(&plan).unwrap();
    assert_eq!(lines("stages.jsonl").len(), 4);
    std::fs::remove_file(run.join("done.json")).unwrap();
    plan.stop = StopRule {
        relative: 0.0,
        sigmas: 1e9,
        max_change: None,
    };
    run_plan(&plan).unwrap();
    assert_eq!(lines("stages.jsonl").len(), 4);
    assert_eq!(lines("lbr.jsonl").len(), 8);
    let done: serde_json::Value =
        serde_json::from_str(&std::fs::read_to_string(run.join("done.json")).unwrap()).unwrap();
    assert_eq!(
        done["stage"], 100_000,
        "the looser rule stops after the first doubling"
    );
    assert_eq!(done["reason"], "converged");
    // The final measurement is of that stage's strategy, not read back from the first run.
    let finals = lines("final.jsonl");
    assert_eq!(finals.len(), 8);
    assert_eq!(finals[5]["extra"]["stage"], 100_000);
    assert_ne!(finals[5]["bb_per_100"], finals[1]["bb_per_100"]);
    std::fs::remove_dir_all(&dir).unwrap();
}

/// A table run (Phase 8) trains, stops and resumes like a heads-up one: on one thread a run
/// in two sessions is the run in one, to the last probability. Its directory refuses any
/// other spec, heads-up ones included, and its file says what it is.
#[test]
#[ignore = "needs built tables: set BLUEPRINT_TABLES to their directory"]
fn a_table_run_resumes_to_the_same_strategy() {
    let Some(dir) = std::env::var_os("BLUEPRINT_TABLES") else {
        eprintln!("BLUEPRINT_TABLES is not set: nothing to check");
        return;
    };
    let tables = PathBuf::from(dir);
    let buckets = Arc::new(Buckets::load(&tables).unwrap());
    let base = std::env::temp_dir().join(format!("blueprint-table-run-{}", std::process::id()));
    let _ = std::fs::remove_dir_all(&base);
    let spec = TableSpec {
        players: 3,
        stack_bb: 10,
        menu: "minimal".into(),
        abstraction: tables.clone(),
        training: Training {
            threads: 1,
            linear: Some([2_000, 8_000]),
            ..Training::default()
        },
        ante: 0,
        rake: Default::default(),
        limp: None,
        share: None,
    };
    let (half, all) = (6_000, 12_000);
    let mut run = TableRun::open_with(spec.clone(), &base.join("a"), buckets.clone()).unwrap();
    assert_eq!(run.solver.game().players(), 3);
    run.train(half, None).unwrap();
    drop(run);
    let mut run = TableRun::open_with(spec.clone(), &base.join("a"), buckets.clone()).unwrap();
    assert_eq!(run.solver.iterations(), half);
    let second = run.train(all, None).unwrap();
    assert_eq!((second.from, second.to), (half, all));
    assert_eq!(run.sessions().len(), 2);
    let resumed = run.export().unwrap().file;

    let mut once = TableRun::open_with(spec.clone(), &base.join("b"), buckets.clone()).unwrap();
    once.train(all, None).unwrap();
    let straight = once.export().unwrap().file;
    assert_eq!(resumed.probs, straight.probs, "a resume changes nothing");
    assert_eq!(resumed.header.table.as_ref(), Some(&spec));
    assert!(resumed.header.spec.is_none());
    assert_eq!(resumed.header.game.players, 3);
    assert_eq!(resumed.header.iterations, all);
    assert!(resumed.header.tables.is_some());
    assert!(resumed.header.visited > 0);

    // Another table, or the heads-up game, in the same directory: refused.
    let four = TableSpec {
        players: 4,
        ..spec.clone()
    };
    assert!(TableRun::open_with(four, &base.join("a"), buckets.clone()).is_err());
    let heads_up = Spec {
        stack_bb: 10,
        menu: "minimal".into(),
        abstraction: tables.clone(),
        training: spec.training.clone(),
        ante: 0,
        rake: Default::default(),
    };
    let err = Run::open_with(heads_up.clone(), &base.join("a"), buckets.clone())
        .err()
        .expect("refused");
    assert!(err.to_string().contains("another run"), "{err}");
    // And a heads-up run's directory refuses a table spec.
    drop(Run::open_with(heads_up, &base.join("c"), buckets.clone()).unwrap());
    let err = TableRun::open_with(spec, &base.join("c"), buckets.clone())
        .err()
        .expect("refused");
    assert!(err.to_string().contains("another run"), "{err}");
    std::fs::remove_dir_all(&base).unwrap();
}

/// The cloud trainer on a table spec: the same contract as heads-up (`started`, progress,
/// stages with their change, `done`, `strategy.bps`), the seats in the first line, and
/// `export` from the checkpoint gives the file the trainer wrote.
#[test]
#[ignore = "needs built tables: set BLUEPRINT_TABLES to their directory"]
fn the_cloud_trainer_trains_a_table() {
    use std::process::Command;

    let Some(tables) = std::env::var_os("BLUEPRINT_TABLES") else {
        eprintln!("BLUEPRINT_TABLES is not set: nothing to check");
        return;
    };
    let dir = std::env::temp_dir().join(format!("blueprint-cloud-table-{}", std::process::id()));
    let _ = std::fs::remove_dir_all(&dir);
    std::fs::create_dir_all(&dir).unwrap();
    let spec = TableSpec {
        players: 3,
        stack_bb: 10,
        menu: "minimal".into(),
        abstraction: PathBuf::from(tables),
        training: Training {
            threads: 2,
            ..Training::default()
        },
        ante: 0,
        rake: Default::default(),
        limp: None,
        share: None,
    };
    let until = 400_000u64;
    let config = dir.join("config.json");
    std::fs::write(
        &config,
        serde_json::json!({"spec": spec, "until": until, "every_minutes": 0.005,
                           "strategies": {"first": 100_000, "factor": 2}})
        .to_string(),
    )
    .unwrap();
    let ckdir = dir.join("ck");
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
    assert_eq!(lines[0]["event"], "started");
    assert_eq!(lines[0]["players"], 3);
    assert_eq!(
        lines[0]["stages"],
        serde_json::json!([100_000, 200_000, 400_000])
    );
    assert!(lines[0]["huge_pages"]["marked"].as_bool().unwrap());
    let stages: Vec<&serde_json::Value> = lines.iter().filter(|v| v["event"] == "stage").collect();
    assert_eq!(stages.len(), 3);
    assert!(stages[0]["change"].is_null());
    assert!(stages[1]["change"].as_f64().unwrap() > 0.0);
    assert!(
        stages[2]["regrets"]["streets"]["flop"]["slots"]
            .as_u64()
            .unwrap()
            > 0
    );
    let done = lines.last().unwrap();
    assert_eq!(done["event"], "done");
    assert_eq!(done["iterations"].as_u64(), Some(until));
    let file = blueprint::StrategyFile::load(&ckdir.join("strategy.bps")).unwrap();
    assert_eq!(file.header.iterations, until);
    assert_eq!(file.header.table.as_ref(), Some(&spec));

    // `export` reads a table config and gives the same strategy from the checkpoint.
    let exported = dir.join("exported.bps");
    let status = Command::new(env!("CARGO_BIN_EXE_blueprint"))
        .arg("export")
        .arg("--config")
        .arg(&config)
        .arg("--checkpoint")
        .arg(ckdir.join("checkpoint.ckpt"))
        .arg("--out")
        .arg(&exported)
        .status()
        .unwrap();
    assert!(status.success());
    let again = blueprint::StrategyFile::load(&exported).unwrap();
    assert_eq!(again.probs, file.probs);
    assert_eq!(again.header.table, file.header.table);
    std::fs::remove_dir_all(&dir).unwrap();
}

/// The cloud trainer with `stage_prefix` (S1b Route L's job), trained in two segments as the
/// job trains it: `until` the first reading stage, then `--resume` with a later `until`. Its
/// stage files are `<prefix>-<iterations>.bps`; another run's `strategy-*.bps` in the same
/// folder (tools/cloud's REUSE_ARTIFACTS puts Mark 3's there) is neither compared with nor
/// overwritten; the second segment's first stage is compared with the first segment's last;
/// a resume from an older checkpoint keeps the stage files already on the disk; and a prefix
/// that isn't a plain name is refused.
#[test]
#[ignore = "needs built tables: set BLUEPRINT_TABLES to their directory"]
fn the_cloud_trainer_names_its_stages_with_a_prefix() {
    use std::process::Command;

    let Some(tables) = std::env::var_os("BLUEPRINT_TABLES") else {
        eprintln!("BLUEPRINT_TABLES is not set: nothing to check");
        return;
    };
    let dir = std::env::temp_dir().join(format!("blueprint-prefix-{}", std::process::id()));
    let _ = std::fs::remove_dir_all(&dir);
    std::fs::create_dir_all(&dir).unwrap();
    let spec = TableSpec {
        players: 3,
        stack_bb: 10,
        menu: "minimal".into(),
        abstraction: PathBuf::from(tables),
        training: Training {
            threads: 2,
            ..Training::default()
        },
        ante: 0,
        rake: Default::default(),
        limp: None,
        share: None,
    };
    let ckdir = dir.join("ck");
    std::fs::create_dir_all(&ckdir).unwrap();
    // Another run's files, under the default names of this run's stages.
    let foreign = b"not this run's strategy";
    for at in [100_000u64, 200_000, 400_000] {
        std::fs::write(ckdir.join(format!("strategy-{at}.bps")), foreign).unwrap();
    }
    let segment = |until: u64, prefix: &str, resume: bool| {
        let config = dir.join(format!("config-{until}-{}.json", prefix.len()));
        std::fs::write(
            &config,
            serde_json::json!({"spec": spec, "until": until, "every_minutes": 0.005,
                               "strategies": {"first": 100_000, "factor": 2},
                               "stage_prefix": prefix})
            .to_string(),
        )
        .unwrap();
        let mut c = Command::new(env!("CARGO_BIN_EXE_blueprint"));
        c.arg("--config")
            .arg(&config)
            .arg("--checkpoint-dir")
            .arg(&ckdir);
        if resume {
            c.arg("--resume");
        }
        c.output().unwrap()
    };
    let lines = |out: &std::process::Output| -> Vec<serde_json::Value> {
        String::from_utf8(out.stdout.clone())
            .unwrap()
            .lines()
            .map(|l| serde_json::from_str(l).unwrap())
            .collect()
    };

    // A prefix that isn't a plain name is refused before anything is trained.
    let bad = segment(200_000, "../x", false);
    assert!(!bad.status.success());
    assert!(String::from_utf8_lossy(&bad.stderr).contains("stage_prefix"));
    assert!(!ckdir.join("checkpoint.ckpt").exists());

    // First segment: until 200,000 (stages 100,000 and 200,000).
    let first = segment(200_000, "route-l", false);
    assert!(
        first.status.success(),
        "{}",
        String::from_utf8_lossy(&first.stderr)
    );
    let one = lines(&first);
    let stages: Vec<&serde_json::Value> = one.iter().filter(|v| v["event"] == "stage").collect();
    assert_eq!(stages.len(), 2);
    assert_eq!(stages[0]["strategy"], "route-l-100000.bps");
    assert!(
        stages[0]["change"].is_null(),
        "the foreign file is not compared with"
    );
    assert_eq!(stages[1]["strategy"], "route-l-200000.bps");
    assert_eq!(stages[1]["change_from"], "route-l-100000.bps");
    assert!(stages[1]["change"].as_f64().unwrap() > 0.0);
    assert_eq!(one.last().unwrap()["event"], "done");
    let after_first = dir.join("after-first.ckpt");
    std::fs::copy(ckdir.join("checkpoint.ckpt"), &after_first).unwrap();

    // Second segment: --resume to 400,000; its stage is compared with the first's last.
    let second = segment(400_000, "route-l", true);
    assert!(
        second.status.success(),
        "{}",
        String::from_utf8_lossy(&second.stderr)
    );
    let two = lines(&second);
    assert_eq!(two[0]["event"], "resumed");
    assert_eq!(two[0]["iterations"].as_u64(), Some(200_000));
    let stages: Vec<&serde_json::Value> = two.iter().filter(|v| v["event"] == "stage").collect();
    assert_eq!(stages.len(), 1);
    assert_eq!(stages[0]["strategy"], "route-l-400000.bps");
    assert_eq!(stages[0]["change_from"], "route-l-200000.bps");
    let done = two.last().unwrap();
    assert_eq!(done["event"], "done");
    assert_eq!(done["iterations"].as_u64(), Some(400_000));

    // A resume from an older checkpoint (the first segment's, as after a machine lost before
    // its last save reached the bucket) passes the 400,000 stage again: the file there, which
    // may have been read, is kept and not written again.
    let kept = std::fs::read(ckdir.join("route-l-400000.bps")).unwrap();
    std::fs::copy(&after_first, ckdir.join("checkpoint.ckpt")).unwrap();
    let third = segment(800_000, "route-l", true);
    assert!(
        third.status.success(),
        "{}",
        String::from_utf8_lossy(&third.stderr)
    );
    let three = lines(&third);
    assert_eq!(three[0]["iterations"].as_u64(), Some(200_000));
    let stages: Vec<&serde_json::Value> = three.iter().filter(|v| v["event"] == "stage").collect();
    assert_eq!(stages.len(), 1);
    assert_eq!(stages[0]["strategy"], "route-l-800000.bps");
    assert_eq!(stages[0]["change_from"], "route-l-400000.bps");
    assert_eq!(
        std::fs::read(ckdir.join("route-l-400000.bps")).unwrap(),
        kept,
        "a stage file on the disk is never written again"
    );
    for at in [100_000u64, 200_000, 400_000, 800_000] {
        let f = blueprint::StrategyFile::load(&ckdir.join(format!("route-l-{at}.bps"))).unwrap();
        assert_eq!(f.header.iterations, at);
        if at < 800_000 {
            assert_eq!(
                std::fs::read(ckdir.join(format!("strategy-{at}.bps"))).unwrap(),
                foreign,
                "the other run's file is untouched"
            );
        }
    }
    std::fs::remove_dir_all(&dir).unwrap();
}

/// `blueprint table-match` on the files of a small table run: the later stage among two of
/// the earlier, and a file against itself. Every action legal, every decision corrected by
/// AIVAT (none unknown or unexplained), the same seed the same match on 1 and 3 threads, a
/// file named twice loaded once, the same file with read rules a second agent, and what it
/// refuses (a lineup of the wrong size, an agent not given, a heads-up file, an unknown read
/// rule).
#[test]
#[ignore = "needs built tables: set BLUEPRINT_TABLES to their directory"]
fn table_match_plays_strategy_files_in_the_arena() {
    use std::process::Command;

    let Some(tables) = std::env::var_os("BLUEPRINT_TABLES") else {
        eprintln!("BLUEPRINT_TABLES is not set: nothing to check");
        return;
    };
    let dir = std::env::temp_dir().join(format!("blueprint-table-match-{}", std::process::id()));
    let _ = std::fs::remove_dir_all(&dir);
    std::fs::create_dir_all(&dir).unwrap();
    let spec = TableSpec {
        players: 3,
        stack_bb: 10,
        menu: "minimal".into(),
        abstraction: PathBuf::from(&tables),
        training: Training {
            threads: 2,
            ..Training::default()
        },
        ante: 0,
        rake: Default::default(),
        limp: None,
        share: None,
    };
    let config = dir.join("config.json");
    std::fs::write(
        &config,
        serde_json::json!({"spec": spec, "until": 200_000, "every_minutes": 10.0,
                           "strategies": {"first": 50_000, "factor": 4}})
        .to_string(),
    )
    .unwrap();
    let ckdir = dir.join("ck");
    let trained = Command::new(env!("CARGO_BIN_EXE_blueprint"))
        .arg("--config")
        .arg(&config)
        .arg("--checkpoint-dir")
        .arg(&ckdir)
        .output()
        .unwrap();
    assert!(
        trained.status.success(),
        "{}",
        String::from_utf8_lossy(&trained.stderr)
    );
    let early = ckdir.join("strategy-50000.bps");
    let late = ckdir.join("strategy-200000.bps");
    let play = |args: &[&str]| {
        let out = Command::new(env!("CARGO_BIN_EXE_blueprint"))
            .arg("table-match")
            .args(args)
            .output()
            .unwrap();
        let text = String::from_utf8(out.stdout).unwrap();
        let err = String::from_utf8_lossy(&out.stderr).into_owned();
        (out.status.success(), text, err)
    };
    let files = format!("{},{}", early.display(), late.display());
    let report_of = |threads: &str| {
        let (ok, text, err) = play(&[
            "--strategies",
            &files,
            "--deals",
            "300",
            "--seed",
            "41",
            "--threads",
            threads,
        ]);
        assert!(ok, "{err}");
        let line: serde_json::Value = serde_json::from_str(text.trim()).unwrap();
        assert_eq!(line["command"], "table-match");
        assert_eq!(line["lineup"], serde_json::json!([1, 0, 0]));
        assert!(line["peak_resident_bytes"].as_u64().unwrap() > 0);
        line["report"].clone()
    };
    let one = report_of("1");
    let three = report_of("3");
    assert_eq!(one["results"], three["results"]);
    assert_eq!(one["players"], 3);
    assert_eq!(one["hands"], 900);
    for r in one["results"].as_array().unwrap() {
        assert_eq!(r["illegal_actions"], 0, "{r}");
        let a = &r["aivat"];
        assert!(a["corrected_decisions"].as_u64().unwrap() > 300, "{a}");
        assert_eq!(a["unknown_decisions"], 0, "{a}");
        assert_eq!(a["unexplained_decisions"], 0, "{a}");
    }
    assert_eq!(one["results"][1]["seats"], 1);
    assert!(one["results"][1]["agent"]
        .as_str()
        .unwrap()
        .ends_with("strategy-200000.bps"));

    // A file against itself: loaded once, the same memory as one file alone.
    let same = format!("{},{}", late.display(), late.display());
    let (ok, text, err) = play(&["--strategies", &same, "--deals", "100", "--seed", "43"]);
    assert!(ok, "{err}");
    let line: serde_json::Value = serde_json::from_str(text.trim()).unwrap();
    assert_eq!(line["report"]["agents"].as_array().unwrap().len(), 2);

    // Read rules (`FILE?read=never-all-in`, `blueprint::ReadRules`): the same file with and
    // without them is two agents, named apart, both explained by AIVAT; the line lists the
    // names as given.
    let ruled = format!("{}?read=never-all-in", late.display());
    let pair = format!("{ruled},{}", late.display());
    let (ok, text, err) = play(&["--strategies", &pair, "--deals", "100", "--seed", "43"]);
    assert!(ok, "{err}");
    let line: serde_json::Value = serde_json::from_str(text.trim()).unwrap();
    assert_eq!(line["strategies"][0].as_str().unwrap(), ruled);
    let results = line["report"]["results"].as_array().unwrap();
    let agent = |k: usize| results[k]["agent"].as_str().unwrap().to_string();
    assert!(
        agent(0).ends_with("strategy-200000.bps?read=never-all-in"),
        "{}",
        agent(0)
    );
    assert!(agent(1).ends_with("strategy-200000.bps"), "{}", agent(1));
    for r in results {
        assert_eq!(r["illegal_actions"], 0, "{r}");
        assert_eq!(r["aivat"]["unknown_decisions"], 0, "{r}");
        assert_eq!(r["aivat"]["unexplained_decisions"], 0, "{r}");
    }
    // One off-tree entry for each file and rule set, in the order given: the decisions each
    // answered and the share of them off the tree.
    let off = line["off_tree"].as_array().unwrap();
    assert_eq!(off.len(), 2, "{off:?}");
    assert_eq!(off[0]["file"], "strategy-200000.bps");
    assert_eq!(off[0]["read"], "never-all-in");
    assert!(off[1]["read"].is_null(), "{off:?}");
    for o in off {
        assert!(o["decisions"].as_u64().unwrap() > 0, "{o}");
        let share = o["off_tree_share"].as_f64().unwrap();
        assert!((0.0..=1.0).contains(&share), "{o}");
    }

    // What it refuses.
    let bad = format!("{}?read=sometimes,{}", late.display(), late.display());
    let (ok, _, err) = play(&["--strategies", &bad, "--deals", "10"]);
    assert!(!ok && err.contains("never-all-in"), "{err}");
    let (ok, _, err) = play(&["--strategies", &files, "--lineup", "1,0", "--deals", "10"]);
    assert!(!ok && err.contains("--lineup: 2 places"), "{err}");
    let (ok, _, err) = play(&["--strategies", &files, "--lineup", "2,0,0", "--deals", "10"]);
    assert!(!ok && err.contains("agent 2"), "{err}");
    let (ok, _, err) = play(&["--strategies", &late.display().to_string(), "--deals", "10"]);
    assert!(!ok && err.contains("two files or more"), "{err}");
    std::fs::remove_dir_all(&dir).unwrap();
}

/// `blueprint latency`: the latency harness (`arena::latency::cli`) with table strategy files
/// as agents. A decision set recorded with a file and the arena's bots, then timed for the
/// file with and without read rules (`FILE?read=...`, `blueprint::ReadRules`): every decision
/// of the set is timed, the file answers every one itself (no fallback, no deadline
/// violation at a 10 s deadline), the same seed records the same set, and the report has the
/// percentiles ROADMAP 2.12 asks for. Unknown agents and bad options are refused.
#[test]
#[ignore = "needs built tables: set BLUEPRINT_TABLES to their directory"]
fn latency_times_table_files_with_and_without_read_rules() {
    use std::process::Command;

    let Some(tables) = std::env::var_os("BLUEPRINT_TABLES") else {
        eprintln!("BLUEPRINT_TABLES is not set: nothing to check");
        return;
    };
    let dir = std::env::temp_dir().join(format!("blueprint-latency-{}", std::process::id()));
    let _ = std::fs::remove_dir_all(&dir);
    std::fs::create_dir_all(&dir).unwrap();
    let spec = TableSpec {
        players: 3,
        stack_bb: 100,
        menu: "minimal".into(),
        abstraction: PathBuf::from(&tables),
        training: Training {
            threads: 2,
            ..Training::default()
        },
        ante: 0,
        rake: Default::default(),
        limp: None,
        share: None,
    };
    let config = dir.join("config.json");
    std::fs::write(
        &config,
        serde_json::json!({"spec": spec, "until": 100_000, "every_minutes": 10.0}).to_string(),
    )
    .unwrap();
    let ckdir = dir.join("ck");
    let trained = Command::new(env!("CARGO_BIN_EXE_blueprint"))
        .arg("--config")
        .arg(&config)
        .arg("--checkpoint-dir")
        .arg(&ckdir)
        .output()
        .unwrap();
    assert!(
        trained.status.success(),
        "{}",
        String::from_utf8_lossy(&trained.stderr)
    );
    let file = ckdir.join("strategy.bps");
    let latency = |args: &[&str]| {
        let out = Command::new(env!("CARGO_BIN_EXE_blueprint"))
            .arg("latency")
            .args(args)
            .output()
            .unwrap();
        (
            out.status.success(),
            String::from_utf8_lossy(&out.stderr).into_owned(),
        )
    };
    let me = format!("blueprint:{}", file.display());
    let agents = format!("{me},random,tag");
    let record = |out: &Path| {
        let (ok, err) = latency(&[
            "record",
            "--agents",
            &agents,
            "--deals",
            "40",
            "--seed",
            "5",
            "--streets",
            "preflop,flop,turn,river",
            "--out",
            &out.display().to_string(),
        ]);
        assert!(ok, "{err}");
        std::fs::read_to_string(out).unwrap()
    };
    let set = dir.join("set.json");
    let first = record(&set);
    assert_eq!(
        first,
        record(&dir.join("again.json")),
        "the same seed, the same set"
    );
    let points: serde_json::Value = serde_json::from_str(&first).unwrap();
    let n = points["points"].as_array().unwrap().len();
    assert!(n > 100, "{n} decisions");
    for (name, map) in [
        (me.clone(), "on"),
        (format!("{me}?read=never-all-in+last-node"), "on"),
        (format!("{me}?read=last-node"), "off"),
    ] {
        let report = dir.join("report.json");
        let (ok, err) = latency(&[
            "run",
            "--agent",
            &name,
            "--fallback",
            "call",
            "--sets",
            &set.display().to_string(),
            "--deadline-ms",
            "10000",
            "--map",
            map,
            "--out",
            &report.display().to_string(),
        ]);
        assert!(ok, "{name}: {err}");
        let r: serde_json::Value =
            serde_json::from_str(&std::fs::read_to_string(&report).unwrap()).unwrap();
        let all = &r["groups"]["all"];
        assert_eq!(all["n"].as_u64().unwrap() as usize, n, "{name}: {all}");
        assert_eq!(all["fallbacks"], 0, "{name}: {all}");
        assert_eq!(all["deadline_violations"], 0, "{name}: {all}");
        for k in ["median_ms", "p95_ms", "p99_ms", "max_ms"] {
            assert!(all[k].as_f64().unwrap() >= 0.0, "{name}: {k} {all}");
        }
        assert_eq!(r["run"]["agent"], name.as_str());
        assert_eq!(r["run"]["guard_ms"].as_f64().unwrap(), 9_500.0);
    }
    let (ok, err) = latency(&[
        "run",
        "--agent",
        "nobody",
        "--fallback",
        "call",
        "--sets",
        &set.display().to_string(),
        "--out",
        &dir.join("x.json").display().to_string(),
    ]);
    assert!(!ok && err.contains("unknown agent"), "{err}");
    let bad = format!("{me}?read=sometimes");
    let (ok, err) = latency(&[
        "run",
        "--agent",
        &bad,
        "--fallback",
        "call",
        "--sets",
        &set.display().to_string(),
        "--out",
        &dir.join("x.json").display().to_string(),
    ]);
    assert!(!ok && err.contains("never-all-in"), "{err}");
    let (ok, err) = latency(&[
        "run",
        "--agent",
        &me,
        "--fallback",
        "call",
        "--sets",
        &set.display().to_string(),
        "--map",
        "maybe",
        "--out",
        &dir.join("x.json").display().to_string(),
    ]);
    assert!(!ok && err.contains("--map"), "{err}");
    std::fs::remove_dir_all(&dir).unwrap();
}
