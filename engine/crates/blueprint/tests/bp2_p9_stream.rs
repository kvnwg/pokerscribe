//! Part 9 (E3, streamed export) of `docs/research/runs/s1b/blueprint2/INTERFACES.md`: the
//! contract.
//!
//! - The streamed file is the in-memory export's, byte for byte (header, probabilities and
//!   checksum), with the same counters, on one thread and on four; for an unshared game and
//!   for a shared one (the shared case needs part 3's dense layout), and with the cloud
//!   trainer's settings.
//! - Its change from an earlier file equals `change_from` with the in-memory weights, within
//!   1e-12 relative.
//! - An index solver is refused.
//!
//! Part 9 adds: the binary's switches (`train --streamed-export on`, `export --streamed on`)
//! on built tables write what the in-memory export writes (ignored without
//! `BLUEPRINT_TABLES`, as `tests/dense.rs`); the streamed export's spans, windows and its
//! change bit for bit are checked by `blueprint::stream`'s own tests.

mod common;

use std::path::Path;
use std::process::Command;

use abstract_game::TableGame;
use blueprint::{
    export_streamed, DenseSettings, Layout, LimpRule, OpenFile, PruneSettings, ShareRule,
    StrategyFile, TableRun, TableSpec, Training,
};
use cfr::Mccfr;
use common::bp2::{coarse, trained, trained_with, Settings};
use common::{table, Category};

fn shared(players: usize) -> TableGame<Category> {
    let g = table(players, 10);
    let map = coarse(g.tree());
    g.with_group_map(map).unwrap()
}

fn check(name: &str, solver: &Mccfr<TableGame<Category>>, before: &StrategyFile, dir: &Path) {
    let export = StrategyFile::from_table_solver(solver, None, None, 7.0);
    let want = export.file.to_bytes();
    let change = export
        .file
        .change_from(before, &Layout::of_table(solver.game()), &export.weights);
    let opened: OpenFile = before.clone().into();
    for threads in [1, 4] {
        let pool = rayon::ThreadPoolBuilder::new()
            .num_threads(threads)
            .build()
            .unwrap();
        let path = dir.join(format!("{name}-{threads}.bps"));
        let got = pool
            .install(|| export_streamed(solver, None, None, None, 7.0, &path, Some(&opened)))
            .unwrap();
        assert_eq!(
            std::fs::read(&path).unwrap(),
            want,
            "{name}, {threads} threads: the bytes"
        );
        assert_eq!(got.bytes, want.len() as u64);
        assert_eq!(got.header, export.file.header, "{name}");
        assert_eq!(got.from_regrets, export.from_regrets, "{name}");
        let c = got.change.unwrap();
        assert!(
            (c - change).abs() <= 1e-12 * change.abs().max(1e-300),
            "{name}: {c} {change}"
        );
    }
}

#[test]
fn the_streamed_file_is_the_in_memory_file_byte_for_byte() {
    let dir = std::env::temp_dir().join(format!("bp2-p9-{}", std::process::id()));
    std::fs::create_dir_all(&dir).unwrap();
    for players in [2, 3, 6] {
        let early = trained(table(players, 10), true, 300, 2);
        let before = StrategyFile::from_table_solver(&early, None, None, 0.0).file;
        check(
            &format!("plain {players}"),
            &trained(table(players, 10), true, 1_500, 2),
            &before,
            &dir,
        );
        let early = trained(shared(players), true, 300, 2);
        let before = StrategyFile::from_table_solver(&early, None, None, 0.0).file;
        check(
            &format!("shared {players}"),
            &trained(shared(players), true, 1_500, 2),
            &before,
            &dir,
        );
    }
    // The cloud trainer's settings (integer regrets, so more sets fall back to regret
    // matching; pruning): the shared game at three seats.
    let early = trained_with(shared(3), true, 300, 2, Settings::Cloud);
    let before = StrategyFile::from_table_solver(&early, None, None, 0.0).file;
    check(
        "shared 3, cloud settings",
        &trained_with(shared(3), true, 1_500, 2, Settings::Cloud),
        &before,
        &dir,
    );
    let index = trained(table(3, 10), false, 300, 2);
    assert!(export_streamed(&index, None, None, None, 0.0, &dir.join("index.bps"), None).is_err());
    let _ = std::fs::remove_dir_all(&dir);
}

/// Runs the `blueprint` binary: the JSON lines it prints, or its error.
fn blueprint(args: &[&str]) -> Result<Vec<serde_json::Value>, String> {
    let out = Command::new(env!("CARGO_BIN_EXE_blueprint"))
        .args(args)
        .output()
        .unwrap();
    if !out.status.success() {
        return Err(String::from_utf8_lossy(&out.stderr).into_owned());
    }
    Ok(String::from_utf8(out.stdout)
        .unwrap()
        .lines()
        .map(|l| serde_json::from_str(l).unwrap())
        .collect())
}

fn text(p: &Path) -> &str {
    p.to_str().unwrap()
}

/// The binary on built tables: `train --streamed-export on` writes the files `train` writes
/// in memory (but for the seconds of training their headers record) and lines with the same
/// counts and change, in two sessions, unshared and shared; `export --streamed on` writes the
/// checkpoint's file byte for byte as `export` does; specs without the dense layout and bad
/// values are refused before anything is loaded or trained.
#[test]
#[ignore = "needs built tables: set BLUEPRINT_TABLES to their directory"]
fn the_binary_streams_the_files_it_writes_in_memory() {
    let Some(tables) = std::env::var_os("BLUEPRINT_TABLES") else {
        eprintln!("BLUEPRINT_TABLES is not set: nothing to check");
        return;
    };
    let base = std::env::temp_dir().join(format!("bp2-p9-bin-{}", std::process::id()));
    let _ = std::fs::remove_dir_all(&base);
    std::fs::create_dir_all(&base).unwrap();
    let spec = |share: Option<ShareRule>, dense: bool| TableSpec {
        players: 3,
        stack_bb: 10,
        menu: "minimal".into(),
        abstraction: tables.clone().into(),
        training: Training {
            threads: 1,
            linear: Some([500, 4_000]),
            pruning: Some(PruneSettings {
                warmup: 1_000,
                threshold: -2.0,
                probability: 0.95,
                importance_weighted: false,
            }),
            dense: dense.then(DenseSettings::default),
            ..Training::default()
        },
        ante: 0,
        rake: Default::default(),
        limp: Some(LimpRule::Everyone),
        share,
    };
    let write = |name: &str, spec: &TableSpec| {
        let path = base.join(format!("{name}.json"));
        std::fs::write(&path, serde_json::to_string(spec).unwrap()).unwrap();
        path
    };
    for share in [None, Some(ShareRule::Spr13)] {
        let name = if share.is_some() { "shared" } else { "plain" };
        let spec_path = write(name, &spec(share.clone(), true));
        // The same run (one thread: the same numbers) in memory and streamed.
        let mut lines = Vec::new();
        for streamed in ["off", "on"] {
            let dir = base.join(format!("{name}-{streamed}"));
            let mut got = Vec::new();
            for until in ["2000", "4000"] {
                got.extend(
                    blueprint(&[
                        "train",
                        "--spec",
                        text(&spec_path),
                        "--dir",
                        text(&dir),
                        "--until",
                        until,
                        "--streamed-export",
                        streamed,
                    ])
                    .unwrap(),
                );
            }
            lines.push(got);
        }
        for until in [2_000, 4_000] {
            let file = |streamed: &str| {
                let dir = base.join(format!("{name}-{streamed}"));
                let mut f = StrategyFile::load(&dir.join(format!("strategy-{until}.bps"))).unwrap();
                f.header.train_seconds = 0.0;
                f
            };
            assert_eq!(file("on"), file("off"), "{name} at {until}");
        }
        assert_eq!(lines[1].len(), 2);
        for (off, on) in lines[0].iter().zip(&lines[1]) {
            for key in ["info_sets", "visited", "from_regrets", "change"] {
                assert_eq!(on[key], off[key], "{name}: {key}");
            }
            assert_eq!(on["streamed"], serde_json::json!(true));
            assert!(
                off.get("streamed").is_none(),
                "lines without it are as before"
            );
        }
        assert!(lines[1][0]["change"].is_null());
        assert!(lines[1][1]["change"].as_f64().unwrap() > 0.0, "{name}");
        assert!(lines[1][1]["from_regrets"].as_u64().unwrap() > 0, "{name}");
        // The checkpoint's file, in memory and streamed: the same bytes.
        let dir = base.join(format!("{name}-on"));
        let out = |streamed: &str| base.join(format!("{name}-export-{streamed}.bps"));
        for streamed in ["off", "on"] {
            let line = blueprint(&[
                "export",
                "--spec",
                text(&dir.join("spec.json")),
                "--checkpoint",
                text(&TableRun::checkpoint_path(&dir)),
                "--out",
                text(&out(streamed)),
                "--train-seconds",
                "7",
                "--streamed",
                streamed,
            ])
            .unwrap();
            assert_eq!(
                line[0]["streamed"].as_bool(),
                (streamed == "on").then_some(true)
            );
        }
        let bytes = std::fs::read(out("on")).unwrap();
        assert_eq!(bytes, std::fs::read(out("off")).unwrap(), "{name}");
        let file = StrategyFile::from_bytes(&bytes).unwrap();
        assert_eq!(file.header.game.groups.is_some(), share.is_some());
    }
    // Refused before anything is loaded or trained: no dense layout, or a bad value.
    let index = write("index", &spec(None, false));
    let dir = base.join("index");
    let err = blueprint(&[
        "train",
        "--spec",
        text(&index),
        "--dir",
        text(&dir),
        "--until",
        "100",
        "--streamed-export",
        "on",
    ])
    .unwrap_err();
    assert!(err.contains("training.dense"), "{err}");
    assert!(!dir.exists(), "nothing was opened");
    let missing = base.join("missing.ckpt");
    let err = blueprint(&[
        "export",
        "--spec",
        text(&index),
        "--checkpoint",
        text(&missing),
        "--out",
        text(&base.join("x.bps")),
        "--streamed",
        "on",
    ])
    .unwrap_err();
    assert!(err.contains("training.dense"), "{err}");
    let err = blueprint(&[
        "train",
        "--spec",
        text(&index),
        "--dir",
        text(&dir),
        "--until",
        "100",
        "--streamed-export",
        "yes",
    ])
    .unwrap_err();
    assert!(err.contains("on or off"), "{err}");
    let _ = std::fs::remove_dir_all(&base);
}
