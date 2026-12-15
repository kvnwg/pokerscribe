//! The leaf table job, the plan job and Phase 9's data job through the `search` binary, on a
//! blueprint trained with built bucket tables (and the leaf table job on a table blueprint's
//! file, Phase 8b): the `tools/cloud` trainer contract (`search
//! --config ... --checkpoint-dir ... [--resume]`), `search leaf`, `search valuedata` and the
//! agent with a value network. Ignored: set `BLUEPRINT_TABLES` to built tables (the
//! nightly workflow, `rust-slow.yml`, sets it to k10), or it does nothing and passes.
//!
//! ```text
//! BLUEPRINT_TABLES=~/abstraction/k10 cargo test --release -p search --test cloud_job -- --ignored
//! ```

use std::io::{BufRead, BufReader};
use std::path::{Path, PathBuf};
use std::process::{Command, Stdio};
use std::sync::Arc;

use blueprint::{Blueprint, Buckets, Run, Spec, TableBlueprint, TableRun, TableSpec, Training};
use search::leaf::{build, BuildConfig, LeafGame, LeafTables, Start, BOTH_LANES};
use search::table_leaf::TableLeaves;

/// A small blueprint (10 big blinds, the minimal menu) trained with `tables`, saved in `dir`.
/// The file names a folder for its tables that is gone afterwards (a link to `tables`), as a
/// file trained on another machine does, so every load below needs `--tables`.
fn small_blueprint(tables: &Path, dir: &Path) -> PathBuf {
    let named = dir.join("tables-on-another-machine");
    std::os::unix::fs::symlink(tables, &named).unwrap();
    let buckets = Arc::new(Buckets::load(&named).unwrap());
    let spec = Spec {
        stack_bb: 10,
        menu: "minimal".into(),
        abstraction: named.clone(),
        training: Training {
            threads: 2,
            ..Training::default()
        },
        ante: 0,
        rake: Default::default(),
    };
    let mut run = Run::open_with(spec, &dir.join("run"), buckets).unwrap();
    run.train(200_000, None).unwrap();
    let path = dir.join("strategy.bps");
    run.export().unwrap().file.save(&path).unwrap();
    std::fs::remove_file(&named).unwrap();
    assert!(
        Blueprint::load(&path, None).is_err(),
        "the folder the file names is gone"
    );
    path
}

#[test]
#[ignore = "needs built tables: set BLUEPRINT_TABLES to their directory"]
fn the_leaf_job_keeps_the_cloud_trainer_contract() {
    let Some(tables) = std::env::var_os("BLUEPRINT_TABLES") else {
        eprintln!("BLUEPRINT_TABLES is not set: nothing to check");
        return;
    };
    let tables = PathBuf::from(tables);
    let dir = std::env::temp_dir().join(format!("search-cloud-job-{}", std::process::id()));
    let _ = std::fs::remove_dir_all(&dir);
    std::fs::create_dir_all(&dir).unwrap();
    let strategy = small_blueprint(&tables, &dir);
    let deals = 300_000u64;
    let config = dir.join("leaf.json");
    std::fs::write(
        &config,
        serde_json::json!({"strategy": strategy, "tables": tables, "deals": deals, "seed": 5,
                           "part_nodes": 1, "out": "small.leaf"})
        .to_string(),
    )
    .unwrap();
    let ckdir = dir.join("ck");
    let job = |resume: bool| {
        let mut c = Command::new(env!("CARGO_BIN_EXE_search"));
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
    let line = |s: &str| -> serde_json::Value { serde_json::from_str(s).expect("JSON lines") };

    // --resume with nothing to resume is an error, and so is an option it doesn't take.
    assert!(!job(true).status().unwrap().success());
    let bad = Command::new(env!("CARGO_BIN_EXE_search"))
        .args(["--config", "x", "--checkpoint-dir", "y", "--hands", "3"])
        .output()
        .unwrap();
    assert!(!bad.status.success());

    // Started; SIGTERM once a part is done.
    let mut child = job(false).spawn().unwrap();
    let mut lines = BufReader::new(child.stdout.take().unwrap()).lines();
    let first = line(&lines.next().unwrap().unwrap());
    assert_eq!(first["event"], "started");
    let parts = first["parts"].as_u64().unwrap();
    assert!(parts >= 3, "{parts} parts: too few to stop in the middle");
    let target = parts * deals;
    assert_eq!(first["target_iterations"].as_u64(), Some(target));
    loop {
        let v = line(&lines.next().unwrap().unwrap());
        if v["parts_done"].as_u64().unwrap_or(0) >= 1 {
            break;
        }
    }
    assert!(ckdir.join("leaf.ckpt").exists());
    assert!(Command::new("kill")
        .args(["-TERM", &child.id().to_string()])
        .status()
        .unwrap()
        .success());
    let mut last = serde_json::Value::Null;
    for l in lines {
        last = line(&l.unwrap());
    }
    assert_eq!(
        child.wait().unwrap().code(),
        Some(75),
        "a stop exits with 75"
    );
    assert_eq!(last["event"], "saved on SIGTERM");
    let saved = last["parts_done"].as_u64().unwrap();
    assert!(saved >= 1 && saved < parts, "{saved} of {parts} parts");

    // Resumed: it goes on from the parts done and finishes.
    let out = job(true).output().unwrap();
    assert!(out.status.success());
    let text = String::from_utf8(out.stdout).unwrap();
    let resumed = line(text.lines().next().unwrap());
    assert_eq!(resumed["event"], "resumed");
    assert_eq!(resumed["parts_done"].as_u64(), Some(saved));
    assert_eq!(resumed["iterations"].as_u64(), Some(saved * deals));
    let done = line(text.lines().last().unwrap());
    assert_eq!(done["event"], "done");
    assert_eq!(done["iterations"].as_u64(), Some(target));

    // The tables are a build in one piece's, bit for bit.
    let bp = Blueprint::load(&strategy, Some(&tables)).unwrap();
    let one = build(
        &bp,
        &strategy,
        &BuildConfig {
            deals,
            seed: 5,
            ..Default::default()
        },
        |_| {},
    )
    .unwrap();
    let job_tables = LeafTables::load(&ckdir.join("small.leaf")).unwrap();
    assert!(job_tables.file_values() == one.file_values());
    assert_eq!(job_tables.header.strategy_hash, one.header.strategy_hash);

    // `search leaf` builds the same next to the strategy file, and deletes its parts;
    // without --tables it can't find them.
    let missing = Command::new(env!("CARGO_BIN_EXE_search"))
        .arg("leaf")
        .arg("--strategy")
        .arg(&strategy)
        .args(["--deals", "1000"])
        .output()
        .unwrap();
    assert!(!missing.status.success());
    let local = Command::new(env!("CARGO_BIN_EXE_search"))
        .arg("leaf")
        .arg("--strategy")
        .arg(&strategy)
        .arg("--tables")
        .arg(&tables)
        .args([
            "--deals",
            &deals.to_string(),
            "--seed",
            "5",
            "--threads",
            "2",
        ])
        .output()
        .unwrap();
    assert!(
        local.status.success(),
        "{}",
        String::from_utf8_lossy(&local.stderr)
    );
    let leaf = search::leaf_path(&strategy);
    assert!(LeafTables::load(&leaf).unwrap().file_values() == one.file_values());
    let mut work = strategy.as_os_str().to_owned();
    work.push(".leaf-parts");
    assert!(!Path::new(&work).exists(), "the parts are deleted");
    // The search agent plays with the tables given and the leaf tables next to the file.
    let agent =
        search::SearchAgent::load_with(&strategy, Some(&tables), search::Settings::default())
            .unwrap();
    assert!(agent.leaf.is_some());
    let bench = Command::new(env!("CARGO_BIN_EXE_search"))
        .arg("bench")
        .arg("--strategy")
        .arg(&strategy)
        .arg("--tables")
        .arg(&tables)
        .args(["--hands", "4", "--seed", "1", "--threads", "2"])
        .output()
        .unwrap();
    assert!(
        bench.status.success(),
        "{}",
        String::from_utf8_lossy(&bench.stderr)
    );
    // `--leaf FILE` names the tables (the job's copy here), and `match --against search`
    // plays two search agents, side B with its own `--b-` settings, named search-b.
    let report = dir.join("two.json");
    let two = Command::new(env!("CARGO_BIN_EXE_search"))
        .arg("match")
        .arg("--strategy")
        .arg(&strategy)
        .arg("--tables")
        .arg(&tables)
        .arg("--leaf")
        .arg(ckdir.join("small.leaf"))
        .args(["--against", "search", "--b-flop-iterations", "10"])
        .args(["--deals", "4", "--seed", "3", "--threads", "2", "--out"])
        .arg(&report)
        .output()
        .unwrap();
    assert!(
        two.status.success(),
        "{}",
        String::from_utf8_lossy(&two.stderr)
    );
    let two: serde_json::Value = serde_json::from_slice(&std::fs::read(&report).unwrap()).unwrap();
    assert_eq!(two["agents"], serde_json::json!(["search", "search-b"]));
    // The checks job's f16 step (PR #60's Part B): side B holds its tables in f16, both
    // seats share their random numbers, and the reports say so.
    let report = dir.join("f16.json");
    let f16 = Command::new(env!("CARGO_BIN_EXE_search"))
        .arg("match")
        .arg("--strategy")
        .arg(&strategy)
        .arg("--tables")
        .arg(&tables)
        .arg("--leaf")
        .arg(ckdir.join("small.leaf"))
        .args(["--against", "search", "--b-leaf-values", "f16"])
        .args(["--shared-randomness", "1"])
        .args(["--deals", "4", "--seed", "3", "--threads", "2", "--out"])
        .arg(&report)
        .output()
        .unwrap();
    assert!(
        f16.status.success(),
        "{}",
        String::from_utf8_lossy(&f16.stderr)
    );
    let f16: serde_json::Value = serde_json::from_slice(&std::fs::read(&report).unwrap()).unwrap();
    assert_eq!(f16["agents"], serde_json::json!(["search", "search-b"]));
    assert_eq!(f16["config"]["shared_randomness"], serde_json::json!(true));
    assert_eq!(two["config"]["shared_randomness"], serde_json::json!(false));
    for (values, want) in [("f16", "f16"), ("f32", "f32")] {
        let out = dir.join(format!("bench-{values}.json"));
        let bench = Command::new(env!("CARGO_BIN_EXE_search"))
            .arg("bench")
            .arg("--strategy")
            .arg(&strategy)
            .arg("--tables")
            .arg(&tables)
            .arg("--leaf")
            .arg(ckdir.join("small.leaf"))
            .args(["--leaf-values", values])
            .args(["--hands", "2", "--seed", "1", "--threads", "2"])
            .arg("--out")
            .arg(&out)
            .output()
            .unwrap();
        assert!(
            bench.status.success(),
            "{}",
            String::from_utf8_lossy(&bench.stderr)
        );
        let b: serde_json::Value = serde_json::from_slice(&std::fs::read(&out).unwrap()).unwrap();
        assert_eq!(
            b["leaf_values"],
            serde_json::json!(want),
            "the bench says how it held them"
        );
    }
    let no_leaf = Command::new(env!("CARGO_BIN_EXE_search"))
        .arg("bench")
        .arg("--strategy")
        .arg(&strategy)
        .arg("--tables")
        .arg(&tables)
        .arg("--leaf")
        .arg(dir.join("missing.leaf"))
        .args(["--hands", "1"])
        .output()
        .unwrap();
    assert!(!no_leaf.status.success(), "a missing --leaf is refused");
    // `search serve` loads the same agent and answers a line at a time (`search::serve`):
    // the button acts first before the flop, on the table of the file (10 big blinds).
    let mut serve = Command::new(env!("CARGO_BIN_EXE_search"))
        .arg("serve")
        .arg("--strategy")
        .arg(&strategy)
        .arg("--tables")
        .arg(&tables)
        .args(["--threads", "2", "--flop-iterations", "20"])
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .spawn()
        .unwrap();
    {
        use std::io::Write;
        let mut input = serve.stdin.take().unwrap();
        for line in [
            r#"{"cmd": "info"}"#,
            r#"{"cmd": "new_hand"}"#,
            r#"{"cmd": "act", "seat": 1, "hole": ["As", "Kd"], "board": [], "actions": []}"#,
            r#"{"cmd": "act", "seat": 0, "hole": ["As", "Kd"], "board": [], "actions": []}"#,
            r#"{"cmd": "equity", "holes": [["As", "Ad"], ["Kc", "Kd"]],
                "board": ["2h", "7d", "9c", "Js", "3s"], "actions": ["r1000", "c"]}"#,
        ] {
            writeln!(input, "{}", line.replace('\n', " ")).unwrap();
        }
    }
    let out = serve.wait_with_output().unwrap();
    assert!(out.status.success());
    let answers: Vec<serde_json::Value> = String::from_utf8(out.stdout)
        .unwrap()
        .lines()
        .map(|l| serde_json::from_str(l).unwrap())
        .collect();
    assert_eq!(answers.len(), 5);
    assert_eq!(answers[0]["agent"], "search");
    assert_eq!(answers[0]["stack"], 1000);
    assert_eq!(answers[0]["settings"]["flop_iterations"], 20);
    assert_eq!(answers[1]["ok"], true);
    let total: f64 = answers[2]["probs"]
        .as_array()
        .unwrap()
        .iter()
        .map(|p| p[1].as_f64().unwrap())
        .sum();
    assert!((total - 1.0).abs() < 1e-6, "{}", answers[2]);
    assert!(answers[3]["error"].is_string(), "not seat 0's turn");
    assert!(answers[4]["equity"][0].as_f64().unwrap() > 500.0);
    // With the preflop search on, the agent doesn't load without its preflop leaf tables;
    // `search leaf --start flop` builds them next to the file, and then it does.
    let preflop_bench = || {
        Command::new(env!("CARGO_BIN_EXE_search"))
            .arg("bench")
            .arg("--strategy")
            .arg(&strategy)
            .arg("--tables")
            .arg(&tables)
            .args(["--preflop", "on", "--rescale", "4"])
            .args(["--hands", "4", "--seed", "1", "--threads", "2"])
            .output()
            .unwrap()
    };
    let without = preflop_bench();
    assert!(!without.status.success());
    assert!(String::from_utf8_lossy(&without.stderr).contains(".pfleaf"));
    // The same with `--leaf FILE`: the preflop tables are still the strategy file's.
    let leaf_bench = || {
        Command::new(env!("CARGO_BIN_EXE_search"))
            .arg("bench")
            .arg("--strategy")
            .arg(&strategy)
            .arg("--tables")
            .arg(&tables)
            .arg("--leaf")
            .arg(ckdir.join("small.leaf"))
            .args(["--preflop", "on", "--rescale", "4"])
            .args(["--hands", "4", "--seed", "1", "--threads", "2"])
            .output()
            .unwrap()
    };
    let without = leaf_bench();
    assert!(!without.status.success());
    assert!(String::from_utf8_lossy(&without.stderr).contains(".pfleaf"));
    // A misspelt switch is refused rather than leaving the preflop search off.
    let misspelt = Command::new(env!("CARGO_BIN_EXE_search"))
        .arg("bench")
        .arg("--strategy")
        .arg(&strategy)
        .arg("--tables")
        .arg(&tables)
        .args(["--preflop-search", "on", "--hands", "1", "--seed", "1"])
        .output()
        .unwrap();
    assert!(!misspelt.status.success());
    assert!(String::from_utf8_lossy(&misspelt.stderr).contains("--preflop-search"));
    let pfleaf = Command::new(env!("CARGO_BIN_EXE_search"))
        .arg("leaf")
        .arg("--strategy")
        .arg(&strategy)
        .arg("--tables")
        .arg(&tables)
        .args([
            "--start",
            "flop",
            "--deals",
            "20000",
            "--seed",
            "5",
            "--threads",
            "2",
        ])
        .output()
        .unwrap();
    assert!(
        pfleaf.status.success(),
        "{}",
        String::from_utf8_lossy(&pfleaf.stderr)
    );
    assert!(search::preflop_leaf_path(&strategy).exists());
    for with in [preflop_bench(), leaf_bench()] {
        assert!(
            with.status.success(),
            "{}",
            String::from_utf8_lossy(&with.stderr)
        );
    }
    std::fs::remove_dir_all(&dir).unwrap();
}

/// The plan job (`search::plan_job`) through the binary: a config with a gate is a plan;
/// SIGTERM in the middle of the gate match exits 75 at once (the chunk being played is
/// given up), and `--resume` goes on and ends with every step's results and exit 0.
/// A small table blueprint (three players at 10 big blinds, the minimal menu) trained with
/// `tables`, saved in `dir`, naming a folder for its tables that is gone afterwards.
fn small_table_blueprint(tables: &Path, dir: &Path) -> PathBuf {
    let named = dir.join("table-tables-on-another-machine");
    std::os::unix::fs::symlink(tables, &named).unwrap();
    let buckets = Arc::new(Buckets::load(&named).unwrap());
    let spec = TableSpec {
        players: 3,
        stack_bb: 10,
        menu: "minimal".into(),
        abstraction: named.clone(),
        training: Training {
            threads: 2,
            ..Training::default()
        },
        ante: 0,
        rake: Default::default(),
        limp: None,
        share: None,
    };
    let mut run = TableRun::open_with(spec, &dir.join("table-run"), buckets).unwrap();
    run.train(60_000, None).unwrap();
    let path = dir.join("table.bps");
    run.export().unwrap().file.save(&path).unwrap();
    std::fs::remove_file(&named).unwrap();
    path
}

#[test]
#[ignore = "needs built tables: set BLUEPRINT_TABLES to their directory"]
fn a_table_strategy_file_s_leaf_tables_build_through_the_job_and_search_leaf() {
    let Some(tables) = std::env::var_os("BLUEPRINT_TABLES") else {
        eprintln!("BLUEPRINT_TABLES is not set: nothing to check");
        return;
    };
    let tables = PathBuf::from(tables);
    let dir = std::env::temp_dir().join(format!("search-table-leaf-{}", std::process::id()));
    let _ = std::fs::remove_dir_all(&dir);
    std::fs::create_dir_all(&dir).unwrap();
    let strategy = small_table_blueprint(&tables, &dir);
    let deals = 40_000u64;
    let config = dir.join("leaf.json");
    std::fs::write(
        &config,
        serde_json::json!({"strategy": strategy, "tables": tables, "deals": deals, "seed": 5,
                           "lanes": 16, "part_nodes": 3, "out": "table.leaf"})
        .to_string(),
    )
    .unwrap();
    let ckdir = dir.join("ck");
    let out = Command::new(env!("CARGO_BIN_EXE_search"))
        .arg("--config")
        .arg(&config)
        .arg("--checkpoint-dir")
        .arg(&ckdir)
        .args(["--threads", "2"])
        .output()
        .unwrap();
    assert!(
        out.status.success(),
        "{}",
        String::from_utf8_lossy(&out.stderr)
    );
    let text = String::from_utf8(out.stdout).unwrap();
    let lines: Vec<serde_json::Value> =
        text.lines().map(|l| serde_json::from_str(l).unwrap()).collect();
    // The table's leaves are said first (a line without iterations, which the trainer
    // contract's progress reading skips), then the job runs as for a heads-up file.
    assert_eq!(lines[0]["event"], "table leaves");
    assert_eq!(lines[0]["players"], 3);
    assert!(lines[0].get("iterations").is_none());
    let leaves = lines[0]["leaves"].as_u64().unwrap();
    assert!(leaves > 3, "{leaves}");
    assert_eq!(lines[1]["event"], "started");
    assert_eq!(lines[1]["turn_starts"].as_u64(), Some(leaves));
    assert_eq!(lines.last().unwrap()["event"], "done");

    // The tables are a build in one piece's, bit for bit.
    let bp = TableBlueprint::load(&strategy, Some(&tables)).unwrap();
    let game = TableLeaves::new(&bp, Start::Turn);
    assert_eq!(game.leaves().len() as u64, leaves);
    let one = build(
        &game,
        &strategy,
        &BuildConfig {
            deals,
            seed: 5,
            lanes: BOTH_LANES,
            ..Default::default()
        },
        |_| {},
    )
    .unwrap();
    let job_tables = LeafTables::load(&ckdir.join("table.leaf")).unwrap();
    assert!(job_tables.file_values() == one.file_values());
    assert_eq!(job_tables.header.nodes, game.leaf_nodes(Start::Turn));
    assert_eq!(job_tables.header.buckets, 10);
    assert_eq!(job_tables.header.strategy_hash, one.header.strategy_hash);

    // `search leaf` builds the same next to the strategy file.
    let local = Command::new(env!("CARGO_BIN_EXE_search"))
        .arg("leaf")
        .arg("--strategy")
        .arg(&strategy)
        .arg("--tables")
        .arg(&tables)
        .args([
            "--deals",
            &deals.to_string(),
            "--seed",
            "5",
            "--lanes",
            "16",
            "--threads",
            "2",
        ])
        .output()
        .unwrap();
    assert!(
        local.status.success(),
        "{}",
        String::from_utf8_lossy(&local.stderr)
    );
    let leaf = search::leaf_path(&strategy);
    assert!(LeafTables::load(&leaf).unwrap().file_values() == one.file_values());
    std::fs::remove_dir_all(&dir).ok();
}

#[test]
#[ignore = "needs built tables: set BLUEPRINT_TABLES to their directory"]
fn the_plan_job_keeps_the_cloud_trainer_contract() {
    let Some(tables) = std::env::var_os("BLUEPRINT_TABLES") else {
        eprintln!("BLUEPRINT_TABLES is not set: nothing to check");
        return;
    };
    let tables = PathBuf::from(tables);
    let dir = std::env::temp_dir().join(format!("search-cloud-plan-{}", std::process::id()));
    let _ = std::fs::remove_dir_all(&dir);
    std::fs::create_dir_all(&dir).unwrap();
    let strategy = small_blueprint(&tables, &dir);
    let agent = |play: &str| {
        serde_json::json!({"leaf_choice": "both", "play": play, "flop_iterations": 40,
                           "turn_iterations": 16, "river_iterations": 60})
    };
    let config = dir.join("plan.json");
    std::fs::write(
        &config,
        serde_json::json!({
            "strategy": strategy, "tables": tables,
            "leaf": {"deals": 20000, "seed": 5, "lanes": 16, "part_nodes": 2},
            "agent": agent("average"),
            "bench": {"hands": 4, "seed": 581, "threads": 2,
                      "bound_ms": {"flop": 600000, "turn": 600000, "river": 600000}},
            "pilot": {"deals": 16, "seed": 501},
            "size": {"edge_bb_per_100": 10, "z": 2.5, "step": 16, "min": 32, "max": 32},
            "gate": {"chunk": 16, "seed": 600, "pass_z": 2.5, "measure": "aivat"},
            "variants": [{"name": "final", "agent": agent("final"), "chunks": 1, "seed": 900}],
            "lbr": {"hands": 4, "chunks": 1, "settings": [{"name": "fcpa14", "seed": 560}]},
            "repeat": {"seed": 700}
        })
        .to_string(),
    )
    .unwrap();
    let ckdir = dir.join("ck");
    let job = |resume: bool| {
        let mut c = Command::new(env!("CARGO_BIN_EXE_search"));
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
    let line = |s: &str| -> serde_json::Value { serde_json::from_str(s).expect("JSON lines") };
    // SIGTERM once the gate match is playing.
    let mut child = job(false).spawn().unwrap();
    let mut lines = BufReader::new(child.stdout.take().unwrap()).lines();
    assert_eq!(line(&lines.next().unwrap().unwrap())["event"], "started");
    loop {
        let v = line(&lines.next().unwrap().unwrap());
        if v["step"] == "size" {
            break;
        }
    }
    assert!(ckdir.join("plan.ckpt").exists() && ckdir.join("pilot.json").exists());
    let asked = std::time::Instant::now();
    assert!(Command::new("kill")
        .args(["-TERM", &child.id().to_string()])
        .status()
        .unwrap()
        .success());
    let mut last = serde_json::Value::Null;
    for l in lines {
        last = line(&l.unwrap());
    }
    assert_eq!(child.wait().unwrap().code(), Some(75));
    assert!(asked.elapsed().as_secs_f64() < 5.0, "it stops at once");
    assert_eq!(last["event"], "saved on SIGTERM");
    assert_eq!(last["step"], "gate");
    // Resumed: it ends with every step played.
    let out = job(true).output().unwrap();
    assert!(out.status.success());
    let text = String::from_utf8(out.stdout).unwrap();
    assert_eq!(line(text.lines().next().unwrap())["event"], "resumed");
    assert_eq!(line(text.lines().last().unwrap())["event"], "done");
    for f in [
        "bench.json",
        "pilot.json",
        "size.json",
        "match-01.json",
        "match-02.json",
        "gate.json",
        "variant-final.json",
        "compare-fcpa14-1.json",
        "end.json",
    ] {
        assert!(ckdir.join(f).exists(), "{f}");
    }
    std::fs::remove_dir_all(&dir).unwrap();
}

/// Phase 9 through the binary: `search netfile`, the agent with a value network at the
/// flop's leaves (`--leaf-source`, `--value-net`) and its refusals, and the data job under
/// the `tools/cloud` trainer contract (SIGTERM after a harvest chunk exits 75, the resume
/// finishes) giving the same files as `search valuedata` on one thread.
#[test]
#[ignore = "needs built tables: set BLUEPRINT_TABLES to their directory"]
fn value_networks_and_the_data_job_keep_the_command_line_contract() {
    let Some(tables) = std::env::var_os("BLUEPRINT_TABLES") else {
        eprintln!("BLUEPRINT_TABLES is not set: nothing to check");
        return;
    };
    let tables = PathBuf::from(tables);
    let dir = std::env::temp_dir().join(format!("search-cloud-valuedata-{}", std::process::id()));
    let _ = std::fs::remove_dir_all(&dir);
    std::fs::create_dir_all(&dir).unwrap();
    let strategy = small_blueprint(&tables, &dir);
    let search = || Command::new(env!("CARGO_BIN_EXE_search"));

    // Untrained networks of both kinds the agent takes.
    let net = |kind: &str| {
        let path = dir.join(format!("{kind}.psvnet"));
        let out = search()
            .args(["netfile", "--kind", kind, "--hidden", "32,32", "--seed", "1", "--out"])
            .arg(&path)
            .output()
            .unwrap();
        assert!(out.status.success(), "{}", String::from_utf8_lossy(&out.stderr));
        assert!(valuenet::Net::load(&path).is_ok(), "{kind}");
        path
    };
    let (fnet, tnet) = (net("flop_end"), net("turn"));
    let bench = |extra: &[&std::ffi::OsStr]| {
        search()
            .arg("bench")
            .arg("--strategy")
            .arg(&strategy)
            .arg("--tables")
            .arg(&tables)
            .args(["--hands", "4", "--seed", "7", "--threads", "2"])
            .args(["--flop-iterations", "20", "--turn-iterations", "8", "--river-iterations", "30"])
            .args(extra)
            .output()
            .unwrap()
    };
    let os = |s: &'static str| std::ffi::OsStr::new(s);
    for (source, file) in [("fnet", &fnet), ("tnet", &tnet)] {
        let out = bench(&[os("--leaf-source"), os(source), os("--value-net"), file.as_os_str()]);
        assert!(out.status.success(), "{source}: {}", String::from_utf8_lossy(&out.stderr));
        let report: serde_json::Value = serde_json::from_slice(&out.stdout).expect("the report");
        assert!(report.is_object(), "{source}");
    }
    // A network of the wrong kind, a network without a source that takes one, a source
    // without its network: each refused.
    for (extra, says) in [
        (vec![os("--leaf-source"), os("tnet"), os("--value-net"), fnet.as_os_str()], "needs a turn network, not a flop_end one"),
        (vec![os("--value-net"), fnet.as_os_str()], "--value-net needs"),
        (vec![os("--leaf-source"), os("fnet")], "need --value-net"),
    ] {
        let out = bench(&extra);
        assert!(!out.status.success(), "{extra:?}");
        let err = String::from_utf8_lossy(&out.stderr);
        assert!(err.contains(says), "{extra:?}: {err}");
    }

    // The data job.
    let config = dir.join("data.json");
    std::fs::write(
        &config,
        serde_json::json!({
            "valuedata": 1, "strategy": strategy, "tables": tables,
            "leaf": {"deals": 20000, "seed": 5, "lanes": 16, "part_nodes": 4},
            "agent": {"leaf_choice": "both", "play": "average", "flop_iterations": 30,
                      "turn_iterations": 12, "river_iterations": 40, "prune": 0.02},
            "harvest": [{"set": "train", "seed": 11, "deals": 40, "chunk": 20},
                        {"set": "test", "seed": 12, "deals": 20, "chunk": 20}],
            "random": [{"set": "train", "seed": 21, "count": 2},
                       {"set": "test", "seed": 22, "count": 1}],
            "select": {"train": 3, "test": 2},
            "solve": {"target": 0.02, "iterations": 30, "prune": 0.001, "shard": 2},
            "noise": {"count": 1, "target": 0.01, "iterations": 60}
        })
        .to_string(),
    )
    .unwrap();
    let ckdir = dir.join("ck");
    let job = |resume: bool| {
        let mut c = search();
        c.arg("--config").arg(&config).arg("--checkpoint-dir").arg(&ckdir);
        if resume {
            c.arg("--resume");
        }
        c.args(["--threads", "2"]).stdout(Stdio::piped());
        c
    };
    let line = |s: &str| -> serde_json::Value { serde_json::from_str(s).expect("JSON lines") };
    // SIGTERM once the first harvest chunk is written.
    let mut child = job(false).spawn().unwrap();
    let mut lines = BufReader::new(child.stdout.take().unwrap()).lines();
    loop {
        let v = line(&lines.next().expect("a harvest chunk").unwrap());
        if v["step"] == "harvest" {
            break;
        }
    }
    assert!(ckdir.join("valuedata.ckpt").exists());
    let asked = std::time::Instant::now();
    assert!(Command::new("kill")
        .args(["-TERM", &child.id().to_string()])
        .status()
        .unwrap()
        .success());
    let mut last = serde_json::Value::Null;
    for l in lines {
        last = line(&l.unwrap());
    }
    assert_eq!(child.wait().unwrap().code(), Some(75));
    assert!(asked.elapsed().as_secs_f64() < 5.0, "it stops at once");
    assert_eq!(last["event"], "saved on SIGTERM");
    assert!(!ckdir.join("manifest.json").exists());
    // A fresh start over the checkpoint is refused; the resume finishes.
    assert_ne!(job(false).output().unwrap().status.code(), Some(0));
    let out = job(true).output().unwrap();
    assert!(out.status.success());
    let text = String::from_utf8(out.stdout).unwrap();
    assert_eq!(line(text.lines().next().unwrap())["event"], "resumed");
    assert_eq!(line(text.lines().last().unwrap())["event"], "done");
    // `search valuedata` in another folder on one thread writes the same files.
    let work = dir.join("work");
    let out = search()
        .args(["valuedata", "--threads", "1", "--config"])
        .arg(&config)
        .arg("--work")
        .arg(&work)
        .output()
        .unwrap();
    assert!(out.status.success(), "{}", String::from_utf8_lossy(&out.stderr));
    let manifest = |d: &Path| -> serde_json::Value {
        serde_json::from_slice(&std::fs::read(d.join("manifest.json")).unwrap()).unwrap()
    };
    let (a, b) = (manifest(&ckdir), manifest(&work));
    assert_eq!(a["files"], b["files"]);
    assert_eq!(a["counts"], b["counts"]);
    assert!(a["files"].as_object().unwrap().keys().any(|k| k.ends_with(".vex")), "{a}");
    std::fs::remove_dir_all(&dir).unwrap();
}
