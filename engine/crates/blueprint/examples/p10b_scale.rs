//! Part 10b's representative-scale harness (`docs/research/runs/s1b/blueprint2/p10b/PREREG.md`,
//! section 6): design B's shared game opened by the trainer, its memory measured before the
//! first iteration, then, if asked, a training session and the streamed export, each step's
//! memory and time on one JSON line.
//!
//! ```text
//! cargo run --release -p blueprint --example p10b_scale -- --spec FILE --dir RUN \
//!     [--until N] [--threads T] [--huge-pages on|off] [--every-minutes M]
//! ```
//!
//! Without `--until` (or with 0) it opens the run as `blueprint train` does
//! ([`Trainer::open`]: the bucket tables, the game with its storage groups, the dense layout and
//! the solver's arrays, allocated and not yet written), prints the resident memory and its peak
//! so far, and stops: nothing is trained or saved (the run directory gets `spec.json` and, for a
//! shared game, `groups.json`, as any open writes). With `--until N` it then trains to N
//! iterations in one session ([`Trainer::train`], a save every `--every-minutes` and at the end,
//! as `blueprint train`), and writes the strategy file block by block from the solver
//! ([`blueprint::export_streamed`], `blueprint train --streamed-export on`'s export) as
//! `strategy-N.bps` in the run directory. `--huge-pages off` leaves the solver's arrays on the
//! system's 4 KiB pages (`cfr::huge_pages`), so only the pages training writes become
//! resident; `blueprint train` always asks for huge pages. The training itself is the
//! trainer's, unchanged.
//!
//! The lines: `open` (seconds, resident and peak bytes, the game's decision points, groups,
//! information sets and slots), then with `--until` `trained` (the session as `log.jsonl` has
//! it, the checkpoint's size, resident and peak) and `exported` (seconds, the file's size,
//! information sets visited, peak).

use std::path::PathBuf;
use std::time::Instant;

use blueprint::{export_streamed, peak_resident_bytes, resident_bytes, TableRun, TableSpec};
use cfr::Solver;
use serde_json::json;

fn arg(args: &[String], name: &str) -> Option<String> {
    args.iter()
        .position(|a| a == name)
        .and_then(|i| args.get(i + 1).cloned())
}

fn main() -> Result<(), String> {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let spec_path = arg(&args, "--spec").ok_or("--spec FILE")?;
    let dir = PathBuf::from(arg(&args, "--dir").ok_or("--dir RUN")?);
    let until: u64 = arg(&args, "--until")
        .map(|s| s.parse().map_err(|_| "--until: a number"))
        .transpose()?
        .unwrap_or(0);
    let every: Option<f64> = arg(&args, "--every-minutes")
        .map(|s| s.parse().map_err(|_| "--every-minutes: a number"))
        .transpose()?;
    let huge = match arg(&args, "--huge-pages").as_deref() {
        None | Some("on") => true,
        Some("off") => false,
        Some(_) => return Err("--huge-pages: on or off".into()),
    };
    let text = std::fs::read_to_string(&spec_path).map_err(|e| format!("--spec: {e}"))?;
    let mut spec: TableSpec = serde_json::from_str(&text).map_err(|e| format!("--spec: {e}"))?;
    if let Some(t) = arg(&args, "--threads") {
        spec.training.threads = t.parse().map_err(|_| "--threads: a number")?;
    }
    cfr::signal::watch_sigterm().map_err(|e| e.to_string())?;
    cfr::huge_pages::set_enabled(huge);

    let opened = Instant::now();
    let mut run = TableRun::open(spec, &dir).map_err(|e| e.to_string())?;
    let game = run.solver.game();
    let size = game.stored_size();
    let memory = run.solver.memory();
    let line = json!({
        "step": "open",
        "seconds": opened.elapsed().as_secs_f64(),
        "resident_bytes": resident_bytes(),
        "peak_resident_bytes": peak_resident_bytes(),
        "huge_pages": huge,
        "threads": run.spec.training.threads,
        "iterations": run.solver.iterations(),
        "decision_points": game.size().tree.decisions,
        "tree_nodes": game.tree().len(),
        "tree_bytes": game.tree().bytes(),
        "groups": size.decisions,
        "group_fingerprint": game.group_map().map(|m| m.fingerprint()),
        "info_sets": memory.info_sets,
        "slots": memory.slots,
        "array_bytes": memory.regret_bytes + memory.strategy_bytes,
    });
    println!("{line}");
    if until == 0 {
        return Ok(());
    }

    let session = run.train(until, every).map_err(|e| e.to_string())?;
    let checkpoint = TableRun::checkpoint_path(&dir);
    let line = json!({
        "step": "trained",
        "session": session,
        "checkpoint_bytes": std::fs::metadata(&checkpoint).map(|m| m.len()).ok(),
        "resident_bytes": resident_bytes(),
        "peak_resident_bytes": peak_resident_bytes(),
    });
    println!("{line}");
    if session.stopped {
        return Err(format!(
            "stopped by SIGTERM at {} iterations (saved)",
            session.to
        ));
    }

    let exported = Instant::now();
    let path = dir.join(format!("strategy-{}.bps", session.to));
    let tables = run.buckets.info().clone();
    let export = export_streamed(
        &run.solver,
        None,
        Some(run.spec.clone()),
        Some(tables),
        run.train_seconds(),
        &path,
        None,
    )
    .map_err(|e| format!("{}: {e}", path.display()))?;
    let line = json!({
        "step": "exported",
        "seconds": exported.elapsed().as_secs_f64(),
        "strategy": path,
        "strategy_bytes": export.bytes,
        "info_sets": export.header.info_sets,
        "visited": export.header.visited,
        "slots": export.header.slots,
        "resident_bytes": resident_bytes(),
        "peak_resident_bytes": peak_resident_bytes(),
    });
    println!("{line}");
    Ok(())
}
