//! `blueprint`: train a heads-up blueprint, save it, measure it with LBR.
//!
//! ```text
//! blueprint train --spec FILE --dir RUN --until N [--every-minutes M] [--threads T]
//!                 [--streamed-export on|off] [--snapshots N1,N2,...] [--report-minutes R]
//! blueprint lbr --strategy FILE[,FILE...] [--tables DIR] [--hands N] [--seed S] [--settings LIST]
//!               [--small-bets smallest|check-or-call] [--map on|off]
//! blueprint reference --stack BB [--hands N] [--seed S] [--settings LIST]
//! blueprint bench --spec FILE [--seconds S] [--warmup S] [--threads 1,2,4] [--players N]
//!                 [--huge-pages on|off]
//! blueprint speeds --plan FILE [--out FILE]
//! blueprint size --stack BB --menu NAME --buckets B [--players N [--limp RULE] [--share RULE]]
//! blueprint compare --a DEALS --b DEALS
//! blueprint gate --plan FILE
//! blueprint info FILE
//! blueprint export (--config FILE | --spec FILE) --checkpoint CKPT --out FILE [--tables DIR]
//!                  [--streamed on|off]
//! blueprint respond --strategy FILE --out FILE (--seconds S | --iterations N) [--seat K]
//!                   [--threads T] [--seed S] [--linear I,U] [--value-hands N] [--tables DIR]
//! blueprint respond-value --strategy FILE --response FILE [--hands N] [--seed S] [--seat K]
//! blueprint table-match --strategies FILE[?read=RULES],FILE[,...] [--lineup I,J,...]
//!                       [--deals N] [--seed S]
//!                       [--threads T] [--tables DIR] [--aivat on|off]
//!                       [--shared-randomness on|off] [--out FILE] [--rows FILE] [--map on|off]
//! blueprint post-process --strategy FILE --out FILE --how purify|threshold:T [--tables DIR]
//! blueprint post-process --strategy FILE --out FILE --how before-the-flop
//! blueprint pack --strategy FILE --out FILE
//! blueprint unpack --packed FILE --out FILE
//! blueprint small look IN
//! blueprint small make|check|undo IN OUT
//! blueprint latency record|run|hardest --option value ... (agents blueprint:FILE[?read=RULES])
//! blueprint --config FILE --checkpoint-dir DIR [--resume] [--threads T]
//! ```
//!
//! `lbr` and `reference` take `--deals DIR` to keep every deal's result there (one file per
//! strategy and setting), for `compare`: the difference between two matches on the same
//! deals with its paired standard error. `gate` runs a whole plan (`blueprint::gate`).
//!
//! The last form is the trainer contract of `tools/cloud` (its README, "The trainer"), for
//! a long run on a rented machine. The config file is JSON: `{"spec": {...}, "until": N,
//! "every_minutes": M}` (a [`Spec`], the iterations to reach, and how often to save, 10
//! minutes if left out). It trains in the checkpoint directory as `train` does, saves
//! `checkpoint.ckpt` about every M minutes and prints a progress line after each save. On
//! SIGTERM it saves and exits with 75; when it reaches N it writes `strategy.bps` there
//! and exits with 0. With `"strategies": {"first": F, "factor": K}` it also writes the
//! strategy at fixed stages, F, F x K, F x K x K, ... and N, as `strategy-<iterations>.bps`
//! in the checkpoint directory, each with a line in `stages.jsonl` there: how much the
//! strategy changed since the stage before, how far the regrets have fallen, and what
//! pruning skipped (see `stage`).
//!
//! The stages can be listed instead, `"strategies": {"at": [N1, N2, ...]}`. With
//! `"report_minutes": R` a progress line comes every R minutes, whether or not a save is due:
//! iterations a second, the situations visited, the memory their numbers take and the memory
//! of the whole process; stages are then written as the run passes them, with no save first.
//!
//! `"goes_on_from": {"iterations": N, "compact_scale": S, "regret_floor": F, "linear": [I, U]}`
//! trains on from another run's checkpoint of N iterations, copied into the folder: only the
//! regrets' unit, their floor and the discounts may differ in the new spec
//! (`Trainer::open_from`). Without such a checkpoint there it is an error, never a start from
//! nothing.
//!
//! **Every hand at once** (`"every_hand": true` in a table spec's `training`, with
//! `"dense": {}`; `cfr::hands`): each traversal updates every hand the trained player could
//! hold instead of the one it was dealt. `train`, the cloud trainer, `export` and `bench` take
//! it, and its files are strategy files like any other. It reports each minute unless told
//! otherwise. `train --snapshots N1,N2,...` writes the strategy at those iterations too, and
//! `--report-minutes R` sets the reports, for either way of training.
//!
//! `small` turns a strategy file into its small form (`blueprint::small`): the same numbers, a fraction
//! of the room, and every command that plays a file takes it. `look` says what the file holds and how small
//! it would be, and writes nothing. `make` writes OUT, `check` asks every number of IN in OUT and
//! fails if one differs, `undo` makes the ordinary file again, byte for byte. All cores
//! (`RAYON_NUM_THREADS` for fewer).
//!
//! `train`, the stages and `info` give each strategy file's fingerprint: a hash of the file
//! without the time its training took (`StrategyFile::fingerprint`), so that two runs with the
//! same result show it.
//!
//! `size` and `bench` take `--players N` (2 to 6) for a table game
//! ([`abstract_game::TableGame`]): the menu is then a table menu (`six-lean` and the others
//! in [`abstract_game::TABLE_MENU_NAMES`]) or a heads-up menu used at every pot size. `size`
//! adds the memory a run would need; `bench` trains the table game as it would the
//! heads-up one (`--huge-pages off` to measure without huge pages), with Pluribus's memory
//! layout if the spec's `training.dense` asks for it. Who may limp is the menu's rule, or
//! the spec's `limp` (`nobody`, `small_blind` or `everyone`; ROADMAP 4.1 item 1), which
//! `size` takes as `--limp`.
//!
//! With shared storage (design B's E4a: a table spec's `share`, which `size` takes as
//! `--share spr13|spr6|bands:...`) the information sets, slots and memory are counted over the
//! storage groups, not the decision points: `size` builds the full tree and its groups (as a
//! run does, so it takes the tree's memory) and reports the tree's decision points beside the
//! groups; `bench` trains the shared game; the trainer's lines (`train`, the cloud trainer's
//! stages and its `log.jsonl`) record the groups.
//!
//! Table games train for real as heads-up ones do: `train`, the cloud trainer and `export`
//! take a table spec ([`crate::TableSpec`], a spec with `players`) wherever they take a
//! spec, and write table strategy files. `respond` trains BR6 against a table strategy file
//! and `respond-value` measures it (`blueprint::respond`). `table-match` plays table strategy
//! files against each other in the arena (six-max duplicate with AIVAT, as the Phase 8 gate
//! does), for a machine that has this binary and no Python.
//!
//! `lbr` and `table-match` play at a table with no rake and no ante: a strategy file trained
//! with a rake or an ante (Phase 10) is refused there unless `--any-rake 1` or `--any-ante 1`
//! asks for it (`blueprint::check_rake`, `blueprint::check_ante`). `gate` plays LBR at each
//! spec's rake and refuses a spec with an ante (`blueprint::gate::lbr_table`).
//!
//! `post-process` writes a table strategy file thresholded (actions under T dropped, the rest
//! renormalized) or purified (the most likely action only), for Phase 8's check A5
//! (`blueprint::post`).
//!
//! `export` writes the strategy file of any saved checkpoint, off the machine that trained
//! it: the spec (a trainer config or a run's `spec.json`), the checkpoint, and the bucket
//! tables (`--tables`, or the directory the spec names), with either memory layout
//! (`training.dense` in a table spec, `blueprint::dense`). A shared run's checkpoint needs its
//! `groups.json` beside it, as a resume does (`blueprint::train::check_groups`).
//!
//! `train --streamed-export on` and `export --streamed on` write the strategy file block by
//! block from the solver (`blueprint::stream`, design B's E3), without the file or a weight
//! per information set in memory: the same file, byte for byte, and the same counts, change
//! included (`train` measures it against the run's last export, mapped). They need the dense
//! layout (`training.dense`) and refuse a spec without it before anything is loaded or
//! trained; their lines say `"streamed": true`. Off by default: the export is made in memory
//! as before.
//!
//! `lbr` and `table-match` take `--map on` to memory-map the strategy files instead of
//! reading them into memory (`blueprint::Load`, IDEAS.md A4): the same play, bit for bit,
//! in a fraction of the memory. Off by default.
//!
//! Every command prints one JSON object per result on standard output.

use std::any::Any;
use std::collections::HashMap;
use std::fs;
use std::io::Write;
use std::path::{Path, PathBuf};
use std::process::ExitCode;
use std::sync::Arc;
use std::time::{Duration, Instant};

use abstract_game::{
    count_table, count_table_for_sharing, table_root, table_root_with_ante, uniform_traversal,
    BoardRows, GameConfig, GroupMap, TableGame, TableRules, TableSize, TableTree,
};
use crate::{
    build_game, export_streamed, gate, lbr_match, menu, peak_resident_bytes, table_menus,
    with_limp, Blueprint, Buckets, Deals, FileGame, GoesOnFrom, LimpRule, Load, RegretSummary,
    RunSpec, ShareRule, SmallBets, Spec, StrategyFile, StreamedExport, TableSpec, TablesInfo, Trainer, Watch, MAX_TABLE_DECISIONS,
};
use cfr::{signal, Game, Mccfr, Solver, Stop};
use lbr::{AlwaysCall, LbrConfig, MatchConfig, Strategy, UniformRandom};
use serde::de::DeserializeOwned;
use serde_json::json;

struct Args {
    map: HashMap<String, String>,
}

impl Args {
    fn parse(items: &[String]) -> Result<Args, String> {
        let mut map = HashMap::new();
        let mut it = items.iter();
        while let Some(key) = it.next() {
            let Some(name) = key.strip_prefix("--") else {
                return Err(format!("expected an option, got {key:?}"));
            };
            let value = it.next().ok_or_else(|| format!("--{name} needs a value"))?;
            map.insert(name.to_string(), value.clone());
        }
        Ok(Args { map })
    }

    fn get(&self, name: &str) -> Option<&str> {
        self.map.get(name).map(|s| s.as_str())
    }

    fn need(&self, name: &str) -> Result<&str, String> {
        self.get(name)
            .ok_or_else(|| format!("--{name} is required"))
    }

    fn num<T: std::str::FromStr>(&self, name: &str, default: T) -> Result<T, String> {
        match self.get(name) {
            None => Ok(default),
            Some(v) => v
                .replace('_', "")
                .parse()
                .map_err(|_| format!("--{name}: {v:?} is not a number")),
        }
    }
}

/// `--any-rake 1`: a strategy trained with a rake may play in this command's unraked
/// matches anyway (Phase 10, section 3.2; [`crate::check_rake`]).
fn any_rake(a: &Args) -> Result<bool, String> {
    match a.num("any-rake", 0u32)? {
        0 => Ok(false),
        1 => Ok(true),
        x => Err(format!("--any-rake: 0 or 1, not {x}")),
    }
}

/// `--any-ante 1`: a strategy trained with an ante may play in this command's matches,
/// which have none, anyway (Phase 10; [`crate::check_ante`]).
fn any_ante(a: &Args) -> Result<bool, String> {
    match a.num("any-ante", 0u32)? {
        0 => Ok(false),
        1 => Ok(true),
        x => Err(format!("--any-ante: 0 or 1, not {x}")),
    }
}

fn lbr_settings(list: &str) -> Result<Vec<(&'static str, &'static str, LbrConfig)>, String> {
    let names: Vec<&str> = match list {
        "paper" => vec!["fc14", "fc34", "fcpa34", "b56_14", "b56_34"],
        other => other.split(',').collect(),
    };
    names
        .iter()
        .map(|&n| {
            let (long, config) =
                gate::lbr_setting(n).ok_or_else(|| format!("unknown LBR setting {n:?}"))?;
            let short: &'static str = match n {
                "fcpa34" => "fcpa34",
                "fcpa14" => "fcpa14",
                "fc34" => "fc34",
                "fc14" => "fc14",
                "b56_34" => "b56_34",
                _ => "b56_14",
            };
            Ok((short, long, config))
        })
        .collect()
}

fn table(stack_bb: u32, hands: u64, seed: u64) -> MatchConfig {
    MatchConfig {
        stack: stack_bb * 100,
        ..MatchConfig::acpc(hands, seed)
    }
}

fn append(path: Option<&str>, line: &serde_json::Value) -> Result<(), String> {
    println!("{line}");
    if let Some(p) = path {
        let mut f = fs::OpenOptions::new()
            .create(true)
            .append(true)
            .open(p)
            .map_err(|e| e.to_string())?;
        writeln!(f, "{line}").map_err(|e| e.to_string())?;
    }
    Ok(())
}

/// A spec's JSON is a table spec's ([`TableSpec`]) when it names its `players`.
fn is_table_spec(spec: &serde_json::Value) -> bool {
    spec.get("players").is_some()
}

/// Reads a spec of either kind from JSON text.
fn read_spec<S: DeserializeOwned>(value: serde_json::Value, what: &str) -> Result<S, String> {
    serde_json::from_value(value).map_err(|e| format!("{what}: {e}"))
}

fn train(a: &Args) -> Result<(), String> {
    let text = fs::read_to_string(a.need("spec")?).map_err(|e| format!("--spec: {e}"))?;
    let value: serde_json::Value =
        serde_json::from_str(&text).map_err(|e| format!("--spec: {e}"))?;
    if is_table_spec(&value) {
        train_with::<TableSpec>(read_spec(value, "--spec")?, a)
    } else {
        train_with::<Spec>(read_spec(value, "--spec")?, a)
    }
}

fn train_with<S: RunSpec + 'static>(mut spec: S, a: &Args) -> Result<(), String> {
    if let Some(t) = a.get("threads") {
        spec.training_mut().threads = t.parse().map_err(|_| "--threads: a number")?;
    }
    let streamed = streamed_option(a, "streamed-export", &spec)?;
    let dir = PathBuf::from(a.need("dir")?);
    let until: u64 = a.num("until", 0)?;
    let every = a.get("every-minutes").map(|m| m.parse::<f64>()).transpose();
    let every = every.map_err(|_| "--every-minutes: a number")?;
    // Reports as it goes, and snapshots at iterations fixed in advance: when asked for, and
    // reports always for an every-hand run, whose iterations are long.
    let snapshots = numbers(a.get("snapshots").unwrap_or(""), "--snapshots")?;
    if !snapshots.is_empty() {
        check_points(&snapshots, until).map_err(|e| format!("--snapshots: {e}"))?;
    }
    let report_minutes: f64 = a.num("report-minutes", 1.0)?;
    if report_minutes.is_nan() || report_minutes <= 0.0 {
        return Err("--report-minutes must be more than 0".into());
    }
    let watched =
        !snapshots.is_empty() || a.get("report-minutes").is_some() || spec.training().every_hand;
    signal::watch_sigterm().map_err(|e| e.to_string())?;
    let opened = Instant::now();
    let mut run = Trainer::open(spec, &dir).map_err(|e| e.to_string())?;
    let open_seconds = opened.elapsed().as_secs_f64();
    if !watched {
        let session = run.train(until, every).map_err(|e| e.to_string())?;
        let mut line = write_strategy(&run, &dir, streamed)?;
        line["session"] = json!(session);
        line["open_seconds"] = json!(open_seconds);
        return append(Some(&dir.join("stages.jsonl").to_string_lossy()), &line);
    }
    let stages = dir.join("stages.jsonl").to_string_lossy().into_owned();
    let other = |e: String| std::io::Error::other(e);
    let mut session = None;
    run.train_watched(
        until,
        Watch {
            save_every: every.map_or(Duration::MAX, minutes),
            report_every: minutes(report_minutes),
            snapshots: &snapshots,
            report: &mut |p| {
                let mut line = json!(p);
                line["command"] = json!("train");
                line["event"] = json!("progress");
                line["target_iterations"] = json!(until);
                append(None, &line).map_err(other)
            },
            snapshot: &mut |run| {
                let mut line = write_strategy(run, &dir, streamed).map_err(other)?;
                line["event"] = json!("snapshot");
                append(Some(&stages), &line).map_err(other)
            },
            saved: &mut |s| {
                session = Some(s.clone());
                Ok(())
            },
        },
    )
    .map_err(|e| e.to_string())?;
    let mut line = write_strategy(&run, &dir, streamed)?;
    line["session"] = json!(session);
    line["open_seconds"] = json!(open_seconds);
    append(Some(&stages), &line)
}

/// A list of whole numbers with commas between them; `what` names it in an error.
fn numbers(list: &str, what: &str) -> Result<Vec<u64>, String> {
    list.split(',')
        .filter(|x| !x.trim().is_empty())
        .map(|x| x.trim().parse().map_err(|_| format!("{what}: {x:?}")))
        .collect()
}

/// Refuses snapshot points that don't rise from above 0 to at most `until`.
fn check_points(points: &[u64], until: u64) -> Result<(), String> {
    let rise = points.windows(2).all(|w| w[0] < w[1]);
    let within = points.first().is_some_and(|&p| p > 0) && points.last() <= Some(&until);
    if rise && within {
        Ok(())
    } else {
        Err(format!(
            "{points:?} must rise, from above 0 to at most {until}"
        ))
    }
}

/// A number of minutes, above 0, as a duration.
fn minutes(m: f64) -> Duration {
    Duration::try_from_secs_f64(m * 60.0).unwrap_or(Duration::MAX)
}

/// Writes the strategy of `run` as it is now to `strategy-<iterations>.bps` in `dir`, and
/// gives its line of `stages.jsonl`: the file, its fingerprint and how far the strategy moved
/// since the last one this run wrote.
fn write_strategy<S: RunSpec + 'static>(
    run: &Trainer<S>,
    dir: &Path,
    streamed: bool,
) -> Result<serde_json::Value, String> {
    let exported = Instant::now();
    let name = format!("strategy-{}.bps", run.solver.iterations());
    let path = dir.join(&name);
    // How far the strategy moved since the last export of this run.
    let latest = dir.join("latest.txt");
    let previous = match fs::read_to_string(&latest) {
        Ok(prev) if prev.trim() != name => Some(dir.join(prev.trim())),
        _ => None,
    };
    // The same record either way: the streamed export's numbers are the in-memory one's.
    let export = if streamed {
        let tables = run.buckets.info().clone();
        streamed_export(
            &run.spec,
            &run.solver,
            tables,
            run.train_seconds(),
            &path,
            previous.as_deref(),
        )?
    } else {
        let export = run.export().map_err(|e| e.to_string())?;
        let layout = run.solver.game().layout();
        let bytes = export.file.save(&path).map_err(|e| e.to_string())?;
        let change = match previous {
            Some(prev) => {
                let before = StrategyFile::load(&prev).map_err(|e| e.to_string())?;
                Some(export.file.change_from(&before, &layout, &export.weights))
            }
            None => None,
        };
        StreamedExport {
            header: export.file.header,
            bytes,
            from_regrets: export.from_regrets,
            change,
        }
    };
    fs::write(&latest, &name).map_err(|e| e.to_string())?;
    let mut line = json!({
        "command": "train",
        "dir": dir,
        "export_seconds": exported.elapsed().as_secs_f64(),
        "strategy": path,
        "strategy_bytes": export.bytes,
        "fingerprint": fingerprint(&path)?,
        "info_sets": export.header.info_sets,
        "visited": export.header.visited,
        "from_regrets": export.from_regrets,
        "train_seconds": export.header.train_seconds,
        "change": export.change,
        "peak_resident_bytes": peak_resident_bytes(),
    });
    if streamed {
        line["streamed"] = json!(true);
    }
    dense_fields(run, &mut line);
    groups_fields(run, &mut line);
    Ok(line)
}

/// A strategy file's fingerprint (`StrategyFile::fingerprint`: the file without the time its
/// training took) as the lines and `info` give it.
fn fingerprint(path: &Path) -> Result<String, String> {
    let print = StrategyFile::fingerprint(path).map_err(|e| format!("{}: {e}", path.display()))?;
    Ok(format!("{print:016x}"))
}

/// `--NAME on|off` for the streamed export (off when left out), refused when on for a spec
/// without the dense layout, whose blocks it writes in order: before anything is loaded or
/// trained, not after.
fn streamed_option<S: RunSpec>(a: &Args, name: &str, spec: &S) -> Result<bool, String> {
    let on = on_off(a, name, false)?;
    if on {
        needs_dense(&format!("--{name} on"), spec)?;
    }
    Ok(on)
}

fn needs_dense<S: RunSpec>(what: &str, spec: &S) -> Result<(), String> {
    if spec.training().dense.is_none() {
        return Err(format!(
            "{what} writes the strategy file in the dense layout's order: the spec needs \
             `training.dense`"
        ));
    }
    Ok(())
}

/// The streamed export (`blueprint::export_streamed`, design B's E3) of `solver` to `path`,
/// with `spec` in the header where [`RunSpec::export`] puts it (a heads-up spec as `spec`, a
/// table spec as `table`) and the change from the earlier file `before`, mapped, when given:
/// the in-memory export's file and numbers, without the file or the weights in memory.
fn streamed_export<S: RunSpec + 'static>(
    spec: &S,
    solver: &Mccfr<S::Game>,
    tables: TablesInfo,
    train_seconds: f64,
    path: &Path,
    before: Option<&Path>,
) -> Result<StreamedExport, String> {
    let spec: &dyn Any = spec;
    let (heads_up, table) = (
        spec.downcast_ref::<Spec>().cloned(),
        spec.downcast_ref::<TableSpec>().cloned(),
    );
    if heads_up.is_none() && table.is_none() {
        return Err("the streamed export takes a heads-up or a table spec".into());
    }
    let before = before
        .map(|p| StrategyFile::open(p, Load::Map).map_err(|e| format!("{}: {e}", p.display())))
        .transpose()?;
    export_streamed(
        solver,
        heads_up,
        table,
        Some(tables),
        train_seconds,
        path,
        before.as_ref(),
    )
    .map_err(|e| format!("{}: {e}", path.display()))
}

/// With Pluribus's memory layout (`training.dense`): the layout's size (its groups are the
/// storage groups when the game shares storage). Lines of runs with the index are as before.
fn dense_fields<S: RunSpec>(run: &Trainer<S>, line: &mut serde_json::Value) {
    let Some(layout) = run.solver.dense_layout() else {
        return;
    };
    line["dense"] = json!({
        "groups": layout.groups(),
        "info_sets": layout.info_sets(),
        "slots": layout.slots(),
        "sum_slots": layout.sum_slots(),
    });
}

/// With shared storage: the groups record (count, rule, fingerprint), the tree's decision
/// points and the groups by street, which the line's information sets and slots count over.
/// Lines of unshared runs are as before.
fn groups_fields<S: RunSpec>(run: &Trainer<S>, line: &mut serde_json::Value) {
    let game = run.solver.game();
    let Some(groups) = game.game_info().groups else {
        return;
    };
    let layout = game.layout();
    let mut by_street = [0u64; 4];
    for block in 0..layout.len() as u32 {
        by_street[layout.block_street(block)] += 1;
    }
    line["groups"] = json!({
        "count": groups.count,
        "share": groups.share,
        "fingerprint": groups.fingerprint,
        "by_street": by_street,
        "decision_points": layout.nodes(),
    });
}

fn measure(
    strategy: &dyn Strategy,
    who: &str,
    stack_bb: u32,
    a: &Args,
    extra: impl Fn() -> serde_json::Value,
    reset: impl Fn(),
) -> Result<(), String> {
    let hands: u64 = a.num("hands", 100_000)?;
    let seed: u64 = a.num("seed", 1)?;
    for (short, name, config) in lbr_settings(a.get("settings").unwrap_or("fcpa34"))? {
        let config = match a.get("sampled-preflop") {
            Some(b) => config.with_sampled_preflop(b.parse().map_err(|_| "--sampled-preflop")?),
            None => config,
        };
        reset();
        let start = Instant::now();
        let deals = lbr_match(strategy, &config, &table(stack_bb, hands, seed));
        let seconds = start.elapsed().as_secs_f64();
        let r = deals.result();
        let saved = match a.get("deals") {
            Some(dir) => {
                fs::create_dir_all(dir).map_err(|e| e.to_string())?;
                let file: String = who
                    .chars()
                    .map(|c| {
                        if c.is_ascii_alphanumeric() || c == '-' {
                            c
                        } else {
                            '_'
                        }
                    })
                    .collect();
                let path = Path::new(dir).join(format!("{file}.{short}.s{seed}.deals"));
                deals.save(&path).map_err(|e| e.to_string())?;
                Some(path)
            }
            None => None,
        };
        let line = json!({
            "command": "lbr",
            "strategy": who,
            "setting": name,
            "stack_bb": stack_bb,
            "hands": r.hands,
            "seed": seed,
            "bb_per_100": r.bb_per_100,
            "std_err": r.std_err,
            "button_bb_per_100": r.button_bb_per_100,
            "big_blind_bb_per_100": r.big_blind_bb_per_100,
            "seconds": seconds,
            "hands_per_second": r.hands as f64 / seconds,
            "deals_file": saved,
            "extra": extra(),
        });
        append(a.get("out"), &line)?;
    }
    Ok(())
}

/// `lbr`. `--strategy` may name several files, comma-separated (with as many `--label`s):
/// they are measured one after the other in this process, so LBR's exact preflop win
/// probabilities, worked out the first time each starting hand comes up (minutes), are
/// worked out once for all of them.
fn lbr_command(a: &Args) -> Result<(), String> {
    let paths: Vec<&str> = a.need("strategy")?.split(',').collect();
    let labels: Vec<&str> = match a.get("label") {
        Some(l) => l.split(',').collect(),
        None => paths.clone(),
    };
    if labels.len() != paths.len() {
        return Err(format!(
            "--label: {} labels for {} strategies",
            labels.len(),
            paths.len()
        ));
    }
    let tables = a.get("tables").map(PathBuf::from);
    let small_bets = match a.get("small-bets") {
        None => SmallBets::default(),
        Some(name) => SmallBets::parse(name)
            .ok_or_else(|| format!("--small-bets: smallest or check-or-call, not {name:?}"))?,
    };
    let load = load_option(a)?;
    for (path, label) in paths.iter().zip(labels) {
        let path = PathBuf::from(path);
        let blueprint = Blueprint::open(&path, tables.as_deref(), load)
            .map_err(|e| e.to_string())?
            .with_small_bets(small_bets);
        // LBR's table has no rake.
        crate::check_rake(
            &blueprint.game().config().rake,
            &nlhe::Rake::NONE,
            any_rake(a)?,
        )
        .map_err(|e| format!("{}: {e} (--any-rake 1)", path.display()))?;
        // Nor an ante.
        crate::check_ante(blueprint.game().config().ante, 0, any_ante(a)?)
            .map_err(|e| format!("{}: {e} (--any-ante 1)", path.display()))?;
        let stack_bb = blueprint.game().config().stack / blueprint.game().config().big_blind;
        // Mapped, the header alone (the blueprint has checked the file); read, the whole file
        // as before, so a read run's figures (its peak memory) are what they were.
        let header = if load.is_map() {
            StrategyFile::read_header(&path)
        } else {
            StrategyFile::open(&path, load).map(|f| f.header)
        }
        .map_err(|e| e.to_string())?;
        measure(
            &blueprint,
            label,
            stack_bb,
            a,
            || {
                json!({
                    "iterations": header.iterations,
                    "train_seconds": header.train_seconds,
                    "decisions": blueprint.decisions(),
                    "off_tree_share": blueprint.off_tree_share(),
                    "small_bets": small_bets.name(),
                })
            },
            || blueprint.reset_counters(),
        )?;
    }
    Ok(())
}

fn reference(a: &Args) -> Result<(), String> {
    let stack_bb: u32 = a.num("stack", 20)?;
    let strategies: [(&str, &dyn Strategy); 3] = [
        ("always call", &AlwaysCall),
        ("random action", &UniformRandom::Actions),
        ("random kind of action", &UniformRandom::Kinds),
    ];
    for (name, s) in strategies {
        measure(s, name, stack_bb, a, || json!({}), || {})?;
    }
    Ok(())
}

/// The menus of a table game: a table menu by name, else a heads-up menu at every pot.
fn players(a: &Args) -> Result<Option<usize>, String> {
    a.get("players")
        .map(|p| match p.parse() {
            Ok(n @ 2..=6) => Ok(n),
            _ => Err(format!("--players: 2 to 6, not {p:?}")),
        })
        .transpose()
}

/// Iterations and nodes in `seconds`, after a warmup of `warmup` seconds.
struct Timing {
    warmup_iterations: u64,
    iterations: f64,
    nodes: f64,
    seconds: f64,
}

fn time<G: Game + Sync>(solver: &mut Mccfr<G>, seconds: f64, warmup: f64) -> Timing {
    // Warm up: the first iterations mostly add information sets.
    solver.train_for(u64::MAX, Duration::from_secs_f64(warmup));
    let (it0, nodes0) = (solver.iterations(), solver.nodes_touched());
    let start = Instant::now();
    solver.train_for(u64::MAX, Duration::from_secs_f64(seconds));
    Timing {
        warmup_iterations: it0,
        iterations: (solver.iterations() - it0) as f64,
        nodes: (solver.nodes_touched() - nodes0) as f64,
        seconds: start.elapsed().as_secs_f64(),
    }
}

fn bench(a: &Args) -> Result<(), String> {
    let text = fs::read_to_string(a.need("spec")?).map_err(|e| format!("--spec: {e}"))?;
    let value: serde_json::Value =
        serde_json::from_str(&text).map_err(|e| format!("--spec: {e}"))?;
    // A table spec benches its table (unless --players says otherwise), with its limp rule.
    // A table spec's `share` (shared storage) is benched too: its game is the shared one.
    let (spec, seats, limp, share) = if is_table_spec(&value) {
        let t: TableSpec = read_spec(value, "--spec")?;
        let spec = Spec {
            stack_bb: t.stack_bb,
            menu: t.menu,
            abstraction: t.abstraction,
            training: t.training,
            ante: t.ante,
            rake: t.rake,
        };
        (spec, Some(t.players), t.limp, t.share)
    } else {
        (read_spec::<Spec>(value, "--spec")?, None, None, None)
    };
    let seconds: f64 = a.num("seconds", 30.0)?;
    let warmup: f64 = a.num("warmup", 10.0)?;
    let players = players(a)?.or(seats);
    let max_decisions: usize = a.num("max-decisions", 50_000_000)?;
    cfr::huge_pages::set_enabled(huge_pages(a)?);
    spec.training.check(players.is_some())?;
    let buckets = Arc::new(Buckets::load(&spec.abstraction).map_err(|e| e.to_string())?);
    let threads: Vec<usize> = a
        .get("threads")
        .unwrap_or("1,2,4")
        .split(',')
        .map(|t| t.parse().map_err(|_| format!("--threads: {t:?}")))
        .collect::<Result<_, _>>()?;
    for t in threads {
        let mut cfg = spec.training.mccfr_config();
        cfg.threads = t;
        // The huge pages and the resident memory are measured while the solver is alive.
        let (timing, memory, table, (huge, resident), lock_waits, regrets) = match players {
            None => {
                let game = build_game(&spec, buckets.clone()).map_err(|e| e.to_string())?;
                let mut solver = Mccfr::new(game, cfg);
                (
                    time(&mut solver, seconds, warmup),
                    solver.memory(),
                    json!(null),
                    (huge_pages_report(), crate::resident_bytes()),
                    0,
                    RegretSummary::of(&solver, &spec.training),
                )
            }
            Some(n) => {
                let menus = with_limp(table_menus(&spec.menu)?, limp);
                let rules = TableRules {
                    ante: spec.ante,
                    rake: crate::rake_chips(&spec.rake)?,
                };
                let build = match &share {
                    Some(_) => TableGame::for_sharing,
                    None => TableGame::with_rules,
                };
                let game = build(
                    n,
                    spec.stack_bb,
                    rules,
                    &menus,
                    buckets.clone(),
                    max_decisions,
                )
                .map_err(|e| e.to_string())?;
                let game = match &share {
                    Some(rule) => game
                        .shared(&rule.spec())
                        .map_err(|e| format!("share {rule}: {e}"))?,
                    None => game,
                };
                let root =
                    table_root_with_ante(n, spec.stack_bb, spec.ante).map_err(|e| e.to_string())?;
                let uniform: f64 = (0..n).map(|p| uniform_traversal(&root, &menus, p)).sum();
                let mut table = json!({
                    "players": n,
                    "tree_bytes": game.tree().bytes(),
                    "info_sets_in_game": game.info_sets() as f64,
                    // A traversal passes n + 3 chance nodes (each seat's cards, the flop,
                    // the turn, the river) before the betting starts.
                    "chance_nodes_per_iteration": (n * (n + 3)) as f64,
                    "betting_nodes_per_iteration_uniform": uniform,
                });
                // Shared storage: the information sets above are the groups'.
                if let Some(rule) = &share {
                    table["share"] = json!(rule);
                    table["groups"] = json!(game.groups());
                    table["decision_points"] = json!(game.tree().len());
                }
                // Pluribus's memory layout if the spec asks for it (`training.dense`).
                let mut solver = match game
                    .dense_layout()
                    .filter(|_| spec.training.dense.is_some())
                {
                    Some(layout) if spec.training.every_hand => {
                        cfr::hands::fits(&game, &layout, spec.training.hands_per_deal)?;
                        let rows = BoardRows::build(&buckets, rayon::current_num_threads());
                        Mccfr::every_hand(game.with_board_rows(Arc::new(rows)), cfg, layout)
                    }
                    Some(layout) => Mccfr::dense(game, cfg, layout),
                    None => Mccfr::new(game, cfg),
                };
                let timing = time(&mut solver, seconds, warmup);
                let alive = (huge_pages_report(), crate::resident_bytes());
                let regrets = RegretSummary::of(&solver, &spec.training);
                (
                    timing,
                    solver.memory(),
                    table,
                    alive,
                    solver.lock_waits(),
                    regrets,
                )
            }
        };
        let (it, s) = (timing.iterations, timing.seconds);
        let line = json!({
            "command": "bench",
            "spec": spec,
            "threads": t,
            "iterations": it,
            "seconds": s,
            "iterations_per_second": it / s,
            "iterations_per_second_per_thread": it / s / t as f64,
            "nodes_per_second": timing.nodes / s,
            "nodes_per_iteration": timing.nodes / it,
            "lock_waits": lock_waits,
            "regrets": regrets.json(),
            "warmup_iterations": timing.warmup_iterations,
            "info_sets": memory.info_sets,
            "slots": memory.slots,
            "bytes_per_info_set": memory.bytes_per_info_set(),
            "table": table,
            "huge_pages": huge,
            "resident_bytes": resident,
        });
        append(a.get("out"), &line)?;
    }
    Ok(())
}

/// `speeds --plan FILE [--out FILE]`: the every-hand trainer's speed in several ways
/// (`blueprint::speeds`), a line of JSON for each.
fn speeds(a: &Args) -> Result<(), String> {
    let text = fs::read_to_string(a.need("plan")?).map_err(|e| format!("--plan: {e}"))?;
    let plan: crate::speeds::Plan =
        serde_json::from_str(&text).map_err(|e| format!("--plan: {e}"))?;
    crate::speeds::run(&plan, |line| append(a.get("out"), line))
}

/// `--huge-pages on|off`: whether the solver's big arrays are marked for huge pages
/// (`cfr::huge_pages`), on unless turned off.
fn huge_pages(a: &Args) -> Result<bool, String> {
    match a.get("huge-pages").unwrap_or("on") {
        "on" => Ok(true),
        "off" => Ok(false),
        other => Err(format!("--huge-pages: on or off, not {other:?}")),
    }
}

/// Huge pages as the process has them: marking on or off, the system's setting, the bytes
/// marked and the bytes the kernel backs with huge pages.
fn huge_pages_report() -> serde_json::Value {
    json!({
        "marked": cfr::huge_pages::enabled(),
        "system": cfr::huge_pages::system_setting(),
        "advised_bytes": cfr::huge_pages::advised_bytes(),
        "anon_huge_bytes": crate::anon_huge_bytes(),
    })
}

fn size(a: &Args) -> Result<(), String> {
    let stack: u32 = a.num("stack", 200)?;
    let name = a.need("menu")?;
    let b: u64 = a.num("buckets", 200)?;
    let buckets = [169, b, b, b];
    if let Some(players) = players(a)? {
        return table_size(a, players, stack, name, buckets);
    }
    let menus = menu(name).ok_or_else(|| format!("unknown menu {name:?}"))?;
    let size = GameConfig::new(stack, menus)
        .tree_size()
        .map_err(|e| e.to_string())?;
    let info_sets = size.info_sets(buckets);
    let slots = size.regrets(buckets);
    let line = json!({
        "command": "size",
        "stack_bb": stack,
        "menu": name,
        "buckets": buckets,
        "decision_points": size.decisions.map(|x| x as f64),
        "actions": size.actions.map(|x| x as f64),
        "info_sets": info_sets as f64,
        "info_sets_by_street": (0..4).map(|s| (size.decisions[s] * buckets[s] as u128) as f64).collect::<Vec<_>>(),
        "slots": slots as f64,
        "slots_per_info_set": slots as f64 / info_sets as f64,
    });
    append(a.get("out"), &line)
}

/// `size --players N`: the table game's counts and the memory a run of it would take.
///
/// The memory figures follow `cfr` as it is: 4 bytes of regret and 8 of strategy sum a slot
/// (`compact_scale` set), and a key index of 16-byte cells that doubles when it is three
/// quarters full (so 21 to 43 bytes an information set on a fresh run; a resumed run sizes
/// it at 2 to 4 cells an information set, 32 to 64 bytes). "dense" is the layout Pluribus
/// used (`training.dense`, `blueprint::dense`): regrets (4 bytes a slot) and strategy sums
/// (8) in arrays laid out by the tree, so no index, and a 24-byte record a decision point;
/// its checkpoint holds the whole arrays (not the records). The dense arrays cover the whole
/// tree, so the figure is an upper bound: pages of information sets play never reaches are
/// never written and take no memory.
///
/// With `--share RULE` (shared storage, design B's E4a) the tree is built and its storage
/// groups with it (`GroupMap::build`, as a run builds them), and every figure that counts
/// what is stored (information sets, slots, the memory) counts groups, a 24-byte dense record
/// a group; the tree's decision points and actions, multiway share and street starts stay
/// the tree's. Building the tree takes its memory (design B's: about 5.7 GB).
fn table_size(
    a: &Args,
    players: usize,
    stack: u32,
    name: &str,
    buckets: [u64; 4],
) -> Result<(), String> {
    let limp = a.get("limp").map(LimpRule::parse).transpose()?;
    let share = a.get("share").map(ShareRule::parse).transpose()?;
    let menus = with_limp(table_menus(name)?, limp);
    menus.validate().map_err(|e| format!("{name}: {e:?}"))?;
    let root = table_root(players, stack).map_err(|e| e.to_string())?;
    let start = Instant::now();
    let size = match share {
        Some(_) => count_table_for_sharing(&root, &menus),
        None => count_table(&root, &menus),
    };
    let uniform: f64 = (0..players)
        .map(|p| uniform_traversal(&root, &menus, p))
        .sum();
    let map = match &share {
        Some(rule) => {
            let decisions = size.tree.decision_points();
            if decisions > MAX_TABLE_DECISIONS as u128 {
                return Err(format!(
                    "--share: the tree has {decisions} decision points, more than a run builds \
                     ({MAX_TABLE_DECISIONS})"
                ));
            }
            let tree = TableTree::build_for_sharing(&root, &menus, &nlhe::Rake::NONE);
            let map = GroupMap::build(&tree, &root, &menus, &rule.spec())
                .map_err(|e| format!("--share {rule}: {e}"))?;
            Some(map)
        }
        None => None,
    };
    let seconds = start.elapsed().as_secs_f64();
    let mut line = table_size_line(players, stack, name, buckets, &size, map.as_ref(), uniform);
    line["seconds"] = json!(seconds);
    // Only when asked, so the line is as before for the menu's own rule.
    if let Some(rule) = limp {
        line["limp"] = json!(rule);
    }
    append(a.get("out"), &line)
}

/// [`table_size`]'s line (but `seconds` and `limp`) for a tree of `size`, stored by
/// decision point, or by the groups of `map` (a map for that tree) when given.
fn table_size_line(
    players: usize,
    stack: u32,
    name: &str,
    buckets: [u64; 4],
    size: &TableSize,
    map: Option<&GroupMap>,
    uniform: f64,
) -> serde_json::Value {
    let t = &size.tree;
    // What is stored: the decision points, or the storage groups.
    let stored = map.map_or(*t, |m| m.size());
    let info_sets = stored.info_sets(buckets) as f64;
    let slots = stored.regrets(buckets) as f64;
    let records = stored.decision_points() as f64;
    let gb = |bytes: f64| (bytes / 1e7).round() / 100.0;
    let mut line = json!({
        "command": "size",
        "players": players,
        "stack_bb": stack,
        "menu": name,
        "buckets": buckets,
        "decision_points": t.decisions.map(|x| x as f64),
        "actions": t.actions.map(|x| x as f64),
        "info_sets": info_sets,
        "info_sets_by_street": (0..4).map(|s| (stored.decisions[s] * buckets[s] as u128) as f64).collect::<Vec<_>>(),
        "slots": slots,
        "slots_per_info_set": slots / info_sets,
        // The tree's: the share of its slots in pots of three or more.
        "multiway_share": size.multiway_slots(buckets) as f64 / size.slots(buckets) as f64,
        "actions_by_players_in": (0..4).map(|s| size.actions_by_players[s][2..].iter().map(|&x| x as f64).collect::<Vec<_>>()).collect::<Vec<_>>(),
        "street_starts": size.starts.map(|s| s.iter().sum::<u64>()),
        "betting_nodes_per_iteration_uniform": uniform,
        "memory_gb": {
            "regrets_and_sums": gb(12.0 * slots),
            "index_fresh": [gb(21.3 * info_sets), gb(42.7 * info_sets)],
            // A resume sizes the index as the fresh run had it (cfr's `for_restore`).
            "index_resumed": [gb(21.3 * info_sets), gb(42.7 * info_sets)],
            "dense": gb(12.0 * slots + 24.0 * records),
            "checkpoint_file": gb(19.0 * info_sets + 12.0 * slots),
            // The arrays only: a checkpoint records the layout by its fingerprint.
            "dense_checkpoint_file": gb(12.0 * slots),
            "strategy_file": gb(2.0 * slots),
        },
    });
    // Shared storage only, so the line is as before without it.
    if let Some(map) = map {
        line["share"] = json!(map.spec().map(ShareRule::of));
        line["groups"] = json!(stored.decisions.map(|x| x as f64));
        line["group_actions"] = json!(stored.actions.map(|x| x as f64));
        line["classes"] = json!(map.classes());
        line["fingerprint"] = json!(map.fingerprint());
    }
    line
}

fn gate_command(a: &Args) -> Result<(), String> {
    let text = fs::read_to_string(a.need("plan")?).map_err(|e| format!("--plan: {e}"))?;
    let plan: gate::Plan = serde_json::from_str(&text).map_err(|e| format!("--plan: {e}"))?;
    signal::watch_sigterm().map_err(|e| e.to_string())?;
    gate::run_plan(&plan).map_err(|e| e.to_string())
}

fn compare(a: &Args) -> Result<(), String> {
    let x = Deals::load(Path::new(a.need("a")?)).map_err(|e| e.to_string())?;
    let y = Deals::load(Path::new(a.need("b")?)).map_err(|e| e.to_string())?;
    let (d, se) = x.minus(&y)?;
    let line = json!({
        "command": "compare",
        "a": a.need("a")?,
        "b": a.need("b")?,
        "a_bb_per_100": x.result().bb_per_100,
        "b_bb_per_100": y.result().bb_per_100,
        "difference": d,
        "std_err": se,
        "z": d / se,
    });
    append(a.get("out"), &line)
}

fn info(path: &Path) -> Result<(), String> {
    let file = StrategyFile::open(path, Load::Map).map_err(|e| e.to_string())?;
    let mut line = json!(file.header);
    line["fingerprint"] = json!(fingerprint(path)?);
    println!(
        "{}",
        serde_json::to_string_pretty(&line).expect("valid JSON")
    );
    Ok(())
}

/// The `--config` file of the cloud trainer, for a heads-up [`Spec`] or a [`TableSpec`].
#[derive(serde::Deserialize)]
#[serde(deny_unknown_fields, bound = "S: DeserializeOwned")]
struct CloudConfig<S> {
    spec: S,
    until: u64,
    #[serde(default = "ten_minutes")]
    every_minutes: f64,
    /// Strategy files at fixed stages of the run, if given.
    #[serde(default)]
    strategies: Option<Stages>,
    /// Whether the solver's big arrays are marked for huge pages (`cfr::huge_pages`).
    #[serde(default = "yes")]
    huge_pages: bool,
    /// The stage files' names, `<stage_prefix>-<iterations>.bps` (default `strategy`), so a
    /// run can keep its stage files beside another run's in the same folder (S1b Route L's
    /// job: Mark 3's `strategy-*.bps`, put there by tools/cloud's REUSE_ARTIFACTS).
    #[serde(default = "strategy_prefix")]
    stage_prefix: String,
    /// A progress line this often, with the situations visited and the memory, and stages
    /// written without a checkpoint first (`Trainer::train_watched`). Left out: a line after
    /// each save, as before, except for an every-hand run, which reports each minute.
    #[serde(default)]
    report_minutes: Option<f64>,
    /// Write the strategy files block by block, as `train --streamed-export on`: the same
    /// files and lines, without a file and its weights in memory. Needs `training.dense`.
    #[serde(default)]
    streamed_export: bool,
    /// Every-hand runs: how the threads share the busiest rows (`cfr::Sharing`), and whether the
    /// arrays get their memory before the first round (`cfr::Mccfr::write_first`). They change
    /// how fast a run is, not what it learns from, so they are not the spec's; a restart may
    /// change them. Left out: as before.
    #[serde(default)]
    sharing: Option<SharingSettings>,
    #[serde(default)]
    written_first: bool,
    /// The checkpoint in the folder is another run's, which goes on here with this spec's
    /// `compact_scale`, `regret_floor` and `linear` (`Trainer::open_from`).
    #[serde(default)]
    goes_on_from: Option<GoesOnFrom>,
}

#[derive(serde::Deserialize, Clone, Copy)]
#[serde(deny_unknown_fields)]
struct SharingSettings {
    patient: bool,
    merge_every: u32,
    /// For measuring only: the threads take turns on this many cores (`cfr::Mccfr::take_turns`).
    #[serde(default)]
    cores: usize,
}

fn strategy_prefix() -> String {
    "strategy".into()
}

fn yes() -> bool {
    true
}

/// The JSON of a trainer config, and whether its spec is a table spec.
fn read_config(path: &str) -> Result<(serde_json::Value, bool), String> {
    let text = fs::read_to_string(path).map_err(|e| format!("--config: {e}"))?;
    let value: serde_json::Value =
        serde_json::from_str(&text).map_err(|e| format!("--config: {e}"))?;
    let table = value.get("spec").is_some_and(is_table_spec);
    Ok((value, table))
}

/// Where a run writes its strategy files, fixed in advance: at `first` iterations, then at
/// every `factor` times that (`factor` 2: at each doubling), or at the iterations listed in
/// `at`; and at the end.
#[derive(serde::Deserialize, Clone, Debug)]
#[serde(deny_unknown_fields)]
struct Stages {
    #[serde(default)]
    first: u64,
    #[serde(default)]
    factor: u64,
    #[serde(default)]
    at: Vec<u64>,
}

impl Stages {
    fn check(&self, until: u64) -> Result<(), String> {
        if !self.at.is_empty() {
            if (self.first, self.factor) != (0, 0) {
                return Err("strategies takes `first` and `factor`, or `at`, not both".into());
            }
            return check_points(&self.at, until).map_err(|e| format!("strategies.at: {e}"));
        }
        if self.first == 0 || self.factor < 2 {
            return Err("strategies needs a first stage above 0 and a factor of 2 or more".into());
        }
        Ok(())
    }

    /// The stages up to and including `until` (which is always the last one).
    fn upto(&self, until: u64) -> Vec<u64> {
        if !self.at.is_empty() {
            let before = self.at.iter().copied().filter(|&s| s < until);
            return before.chain([until]).collect();
        }
        let mut out = Vec::new();
        let mut at = self.first;
        while at < until {
            out.push(at);
            at = at.saturating_mul(self.factor);
        }
        out.push(until);
        out
    }
}

/// A stage's strategy file: `<prefix>-<iterations>.bps`.
fn stage_file(prefix: &str, iterations: u64) -> String {
    format!("{prefix}-{iterations}.bps")
}

/// Refuses a stage prefix that isn't a plain file name (letters, digits, `-` and `_`).
fn check_stage_prefix(prefix: &str) -> Result<(), String> {
    let plain = !prefix.is_empty()
        && prefix
            .chars()
            .all(|c| c.is_ascii_alphanumeric() || c == '-' || c == '_');
    if plain {
        Ok(())
    } else {
        Err(format!(
            "--config: stage_prefix {prefix:?} is not a plain name (letters, digits, - and _)"
        ))
    }
}

fn ten_minutes() -> f64 {
    10.0
}

/// Exit code after a stop asked for by SIGTERM: the state is saved, start again with
/// `--resume` (EX_TEMPFAIL, as `tools/cloud` suggests).
const STOPPED: u8 = 75;

/// Pruning's counters so far: traversals that pruned, and actions they skipped.
fn pruning_counters<S: RunSpec>(run: &Trainer<S>) -> serde_json::Value {
    let stats = run.solver.stats();
    json!({"pruned_traversals": stats.pruned_traversals, "pruned_actions": stats.pruned_actions,
           "nodes_touched": stats.nodes_touched})
}

/// Writes the strategy of the run as it is now, as the stage `strategy-<iterations>.bps`
/// in `dir`, and a line in `dir/stages.jsonl`. The change is measured against the latest
/// earlier stage whose file is in `dir` (the stage before, unless a file is missing).
/// `streamed`: written block by block ([`streamed_export`]), the change measured with it, so
/// `measure_seconds` is then in `export_seconds`; everything else is the same.
fn stage<S: RunSpec + 'static>(
    run: &Trainer<S>,
    dir: &Path,
    stages: &[u64],
    until: u64,
    prefix: &str,
    streamed: bool,
) -> Result<serde_json::Value, String> {
    let at = run.solver.iterations();
    let name = stage_file(prefix, at);
    let path = dir.join(&name);
    let before = stages
        .iter()
        .rev()
        .copied()
        .filter(|&s| s < at)
        .find(|&s| dir.join(stage_file(prefix, s)).exists());
    let earlier = before.map(|b| dir.join(stage_file(prefix, b)));
    // Two bytes a slot and the header.
    run.wait_for_room(&name, 2 * run.solver.memory().slots as u64 + (1 << 20)).map_err(|e| e.to_string())?;
    let started = Instant::now();
    let (export, export_seconds, measured) = if streamed {
        // Under a temporary name first: a stage file on the disk is taken as whole, and a stop
        // in the middle of a large one must not leave half of it.
        let part = dir.join(format!("{name}.part"));
        let export = streamed_export(
            &run.spec,
            &run.solver,
            run.buckets.info().clone(),
            run.train_seconds(),
            &part,
            earlier.as_deref(),
        )?;
        fs::rename(&part, &path).map_err(|e| e.to_string())?;
        (export, started.elapsed().as_secs_f64(), Instant::now())
    } else {
        let export = run.export().map_err(|e| e.to_string())?;
        let bytes = export.file.save(&path).map_err(|e| e.to_string())?;
        let export_seconds = started.elapsed().as_secs_f64();
        let measured = Instant::now();
        let change = match earlier {
            Some(p) => {
                let earlier = StrategyFile::load(&p).map_err(|e| e.to_string())?;
                let layout = run.solver.game().layout();
                Some(export.file.change_from(&earlier, &layout, &export.weights))
            }
            None => None,
        };
        let export = StreamedExport {
            header: export.file.header,
            bytes,
            from_regrets: export.from_regrets,
            change,
        };
        (export, export_seconds, measured)
    };
    let mut line = json!({
        "event": "stage",
        "iterations": at,
        "target_iterations": until,
        "strategy": name,
        "strategy_bytes": export.bytes,
        "fingerprint": fingerprint(&path)?,
        "export_seconds": export_seconds,
        "change": export.change,
        "change_from": before.map(|b| stage_file(prefix, b)),
        "info_sets": export.header.info_sets,
        "visited": export.header.visited,
        "from_regrets": export.from_regrets,
        "train_seconds": export.header.train_seconds,
        "regrets": RegretSummary::of(&run.solver, run.spec.training()).json(),
        "pruning": pruning_counters(run),
        "measure_seconds": measured.elapsed().as_secs_f64(),
        "resident_bytes": crate::resident_bytes(),
        "peak_resident_bytes": peak_resident_bytes(),
    });
    if streamed {
        line["streamed"] = json!(true);
    }
    dense_fields(run, &mut line);
    groups_fields(run, &mut line);
    append(Some(&dir.join("stages.jsonl").to_string_lossy()), &line)?;
    Ok(line)
}

/// The `tools/cloud` trainer: see the module documentation.
fn cloud(items: &[String]) -> Result<ExitCode, String> {
    let resume = items.iter().any(|s| s == "--resume");
    let rest: Vec<String> = items.iter().filter(|s| *s != "--resume").cloned().collect();
    let a = Args::parse(&rest)?;
    for key in a.map.keys() {
        if !["config", "checkpoint-dir", "threads"].contains(&key.as_str()) {
            return Err(format!("the trainer takes no --{key}"));
        }
    }
    let (value, table) = read_config(a.need("config")?)?;
    if table {
        cloud_with::<TableSpec>(read_spec(value, "--config")?, &a, resume)
    } else {
        cloud_with::<Spec>(read_spec(value, "--config")?, &a, resume)
    }
}

fn cloud_with<S: RunSpec + 'static>(
    mut config: CloudConfig<S>,
    a: &Args,
    resume: bool,
) -> Result<ExitCode, String> {
    if !(config.every_minutes.is_finite() && config.every_minutes > 0.0) {
        return Err("--config: every_minutes must be more than 0".into());
    }
    if let Some(s) = &config.strategies {
        s.check(config.until)
            .map_err(|e| format!("--config: {e}"))?;
    }
    if config
        .report_minutes
        .is_some_and(|m| m.is_nan() || m <= 0.0)
    {
        return Err("--config: report_minutes must be more than 0".into());
    }
    check_stage_prefix(&config.stage_prefix)?;
    let streamed = config.streamed_export;
    if streamed {
        needs_dense("streamed_export", &config.spec).map_err(|e| format!("--config: {e}"))?;
        if config.strategies.is_none() {
            return Err("--config: streamed_export writes the files of `strategies`".into());
        }
    }
    if let Some(t) = a.get("threads") {
        config.spec.training_mut().threads = t.parse().map_err(|_| "--threads: a number")?;
    }
    let dir = PathBuf::from(a.need("checkpoint-dir")?);
    let checkpoint = Trainer::<S>::checkpoint_path(&dir);
    if resume && !checkpoint.exists() {
        return Err(format!(
            "--resume, but {} is not there",
            checkpoint.display()
        ));
    }
    signal::watch_sigterm().map_err(|e| e.to_string())?;
    cfr::huge_pages::set_enabled(config.huge_pages);
    let until = config.until;
    let stages = config
        .strategies
        .as_ref()
        .map(|s| s.upto(until))
        .unwrap_or_default();
    // An every-hand run reports each minute unless told otherwise; the others when asked to.
    let every_hand = config.spec.training().every_hand;
    let report_minutes = config.report_minutes.or(every_hand.then_some(1.0));
    let prefix = config.stage_prefix.clone();
    if (config.sharing.is_some() || config.written_first) && !every_hand {
        return Err("--config: sharing and written_first are for an every-hand run".into());
    }
    let buckets = Buckets::load(config.spec.abstraction()).map_err(|e| e.to_string())?;
    let from = config.goes_on_from.as_ref();
    let mut run = Trainer::open_from(config.spec, &dir, Arc::new(buckets), from)
        .map_err(|e| e.to_string())?;
    if let Some(s) = config.sharing {
        run.solver.set_sharing(cfr::Sharing {
            patient: s.patient,
            merge_every: s.merge_every,
        });
        run.solver.take_turns(s.cores);
    }
    let written = config.written_first.then(|| {
        let timer = Instant::now();
        let bytes = run.solver.write_first(run.spec.training().threads);
        json!({"bytes": bytes, "seconds": timer.elapsed().as_secs_f64()})
    });
    let started_at = run.solver.iterations();
    let mut event = json!({
        "event": if started_at > 0 { "resumed" } else { "started" },
        "iterations": started_at,
        "target_iterations": until,
        "threads": run.spec.training().threads,
        "stages": stages,
        "players": run.solver.game().num_players(),
        "huge_pages": huge_pages_report(),
    });
    // Only when asked for, so the line is as before without them.
    if let Some(s) = config.sharing {
        event["sharing"] = json!({"patient": s.patient, "merge_every": s.merge_every});
        if s.cores > 0 {
            event["sharing"]["cores"] = json!(s.cores);
        }
    }
    if let Some(written) = written {
        event["written_first"] = written;
    }
    if let Some(from) = &config.goes_on_from {
        event["goes_on_from"] = json!(from);
    }
    if let Some(tremble) = run.spec.training().tremble {
        event["tremble"] = json!(tremble);
    }
    if let Some(weak) = &run.spec.training().weak_seats {
        event["weak_seats"] = json!(weak);
    }
    // Shared storage only (the progress lines' information sets are then the groups'), so
    // the line is as before without it.
    if let Some(groups) = run.solver.game().game_info().groups {
        event["groups"] = json!(groups);
    }
    append(None, &event)?;
    // A stop that came between a stage's save and its strategy file: write the file now.
    if started_at < until
        && stages.contains(&started_at)
        && !dir.join(stage_file(&prefix, started_at)).exists()
    {
        stage(&run, &dir, &stages, until, &prefix, streamed)?;
    }
    if let Some(m) = report_minutes {
        let every = minutes(config.every_minutes);
        let stop = watched(
            &mut run,
            &dir,
            &stages,
            until,
            &prefix,
            streamed,
            [every, minutes(m)],
        )?;
        if stop == Stop::Requested {
            return Ok(ExitCode::from(STOPPED));
        }
    }
    // Each session trains for about `every_minutes` (and never past the next stage) and
    // ends with a save (cfr saves when a train call returns), then reports. The first one
    // is short, to measure the speed.
    let mut chunk = 1_000_000u64;
    while run.solver.iterations() < until {
        let at = run.solver.iterations();
        let next = stages.iter().copied().find(|&s| s > at).unwrap_or(until);
        let s = run
            .train(until.min(at.saturating_add(chunk)).min(next), None)
            .map_err(|e| e.to_string())?;
        append(
            None,
            &json!({
                "iterations": s.to,
                "target_iterations": until,
                "iterations_per_second": s.iterations_per_second,
                "nodes_per_second": s.nodes_per_second,
                "info_sets": s.info_sets,
                "table_bytes": s.table_bytes,
                "resident_bytes": s.resident_bytes,
                "anon_huge_bytes": crate::anon_huge_bytes(),
                "save_seconds": s.longest_save_seconds,
                "stopped": s.stopped,
                "pruning": pruning_counters(&run),
            }),
        )?;
        if s.stopped || (signal::stop_requested() && s.to < until) {
            // Saved at s.to. A stage reached just now gets its file when the run resumes.
            append(
                None,
                &json!({"event": "saved on SIGTERM", "iterations": s.to, "target_iterations": until}),
            )?;
            return Ok(ExitCode::from(STOPPED));
        }
        // A stage file already on the disk is kept: a run resumed from an older checkpoint
        // (one lost with a machine, the stage file put back from the bucket) passes a stage it
        // wrote before, and that file may already have been read.
        if s.to == next
            && s.to < until
            && !stages.is_empty()
            && !dir.join(stage_file(&prefix, s.to)).exists()
        {
            stage(&run, &dir, &stages, until, &prefix, streamed)?;
        }
        if s.iterations_per_second > 0.0 {
            chunk = ((s.iterations_per_second * config.every_minutes * 60.0) as u64).max(1_000);
        }
    }
    let path = dir.join("strategy.bps");
    let bytes = if stages.is_empty() {
        let export = run.export().map_err(|e| e.to_string())?;
        export.file.save(&path).map_err(|e| e.to_string())?
    } else {
        // The last stage is the end: its file is strategy.bps too (a hard link, so no
        // second copy on the disk).
        if !dir.join(stage_file(&prefix, until)).exists() {
            stage(&run, &dir, &stages, until, &prefix, streamed)?;
        }
        let last = dir.join(stage_file(&prefix, until));
        let _ = fs::remove_file(&path);
        if fs::hard_link(&last, &path).is_err() {
            fs::copy(&last, &path).map_err(|e| e.to_string())?;
        }
        fs::metadata(&path).map_err(|e| e.to_string())?.len()
    };
    append(
        None,
        &json!({
            "event": "done",
            "iterations": run.solver.iterations(),
            "target_iterations": until,
            "train_seconds": run.train_seconds(),
            "strategy": path,
            "strategy_bytes": bytes,
            "peak_resident_bytes": peak_resident_bytes(),
        }),
    )?;
    Ok(ExitCode::SUCCESS)
}

/// The cloud trainer's training with a line every `report`: a stage's file is written as the
/// run passes it, and a checkpoint every `save` and at the end.
fn watched<S: RunSpec + 'static>(
    run: &mut Trainer<S>,
    dir: &Path,
    stages: &[u64],
    until: u64,
    prefix: &str,
    streamed: bool,
    [save, report]: [Duration; 2],
) -> Result<Stop, String> {
    let other = |e: String| std::io::Error::other(e);
    let stop = run
        .train_watched(
            until,
            Watch {
                save_every: save,
                report_every: report,
                snapshots: stages,
                report: &mut |p| {
                    let mut line = json!(p);
                    line["target_iterations"] = json!(until);
                    line["anon_huge_bytes"] = json!(crate::anon_huge_bytes());
                    append(None, &line).map_err(other)
                },
                snapshot: &mut |run| {
                    // A stage file already on the disk is kept, as below.
                    if !dir
                        .join(stage_file(prefix, run.solver.iterations()))
                        .exists()
                    {
                        stage(run, dir, stages, until, prefix, streamed).map_err(other)?;
                    }
                    Ok(())
                },
                saved: &mut |s| {
                    let line = json!({
                        "event": if s.stopped { "saved on SIGTERM" } else { "saved" },
                        "iterations": s.to,
                        "target_iterations": until,
                        "save_seconds": s.longest_save_seconds,
                    });
                    append(None, &line).map_err(other)
                },
            },
        )
        .map_err(|e| e.to_string())?;
    Ok(stop)
}

/// `export`: the strategy file of a saved checkpoint (see the module documentation).
fn export(a: &Args) -> Result<(), String> {
    let spec = match (a.get("config"), a.get("spec")) {
        (Some(c), None) => {
            let (mut value, _) = read_config(c)?;
            value["spec"].take()
        }
        (None, Some(p)) => {
            let text = fs::read_to_string(p).map_err(|e| format!("--spec: {e}"))?;
            serde_json::from_str(&text).map_err(|e| format!("--spec: {e}"))?
        }
        _ => return Err("export takes --config (a trainer config) or --spec, one of them".into()),
    };
    if is_table_spec(&spec) {
        export_with::<TableSpec>(read_spec(spec, "the spec")?, a)
    } else {
        export_with::<Spec>(read_spec(spec, "the spec")?, a)
    }
}

fn export_with<S: RunSpec + 'static>(spec: S, a: &Args) -> Result<(), String> {
    let checkpoint = PathBuf::from(a.need("checkpoint")?);
    let out = PathBuf::from(a.need("out")?);
    let streamed = streamed_option(a, "streamed", &spec)?;
    let tables = a
        .get("tables")
        .map(PathBuf::from)
        .unwrap_or(spec.abstraction().to_path_buf());
    let started = Instant::now();
    let buckets =
        Arc::new(Buckets::load(&tables).map_err(|e| format!("{}: {e}", tables.display()))?);
    let game = spec.build(buckets.clone()).map_err(|e| e.to_string())?;
    // A shared game's checkpoint is read only with the groups it was trained with
    // (`groups.json` beside it), as a resume does.
    crate::train::check_groups(&checkpoint, game.game_info().groups.as_ref())
        .map_err(|e| e.to_string())?;
    let solver = spec
        .solver(game, Some(&checkpoint))
        .map_err(|e| format!("{}: {e}", checkpoint.display()))?;
    let train_seconds: f64 = a.num("train-seconds", 0.0)?;
    let resumed = started.elapsed().as_secs_f64();
    let timer = Instant::now();
    let (bytes, header, export_seconds, save_seconds) = if streamed {
        let tables = buckets.info().clone();
        let s = streamed_export(&spec, &solver, tables, train_seconds, &out, None)?;
        // Made and written in one pass: no save of its own.
        (s.bytes, s.header, timer.elapsed().as_secs_f64(), None)
    } else {
        let exported = spec.export(&solver, buckets.info().clone(), train_seconds);
        let export_seconds = timer.elapsed().as_secs_f64();
        let timer = Instant::now();
        let bytes = exported.file.save(&out).map_err(|e| e.to_string())?;
        let saved = timer.elapsed().as_secs_f64();
        (bytes, exported.file.header, export_seconds, Some(saved))
    };
    let mut line = json!({
        "command": "export",
        "checkpoint": checkpoint,
        "strategy": out,
        "strategy_bytes": bytes,
        "iterations": header.iterations,
        "info_sets": header.info_sets,
        "visited": header.visited,
        "threads": rayon::current_num_threads(),
        "resume_seconds": resumed,
        "export_seconds": export_seconds,
        "save_seconds": save_seconds,
        "seconds": started.elapsed().as_secs_f64(),
        "peak_resident_bytes": peak_resident_bytes(),
    });
    if streamed {
        line["streamed"] = json!(true);
    }
    append(a.get("log"), &line)
}

/// `post-process`: a table strategy file thresholded or purified (`blueprint::post`), written
/// as a strategy file of the same game with the post-processing in its header. One JSON line:
/// what changed, over the file and by street.
///
/// `--how before-the-flop` makes another kind of file, not for play: the tree with the numbers
/// before the flop only (`blueprint::before_flop`). It needs no bucket tables.
fn post_process(a: &Args) -> Result<(), String> {
    let path = PathBuf::from(a.need("strategy")?);
    let out = PathBuf::from(a.need("out")?);
    let cut = a.need("how")? == "before-the-flop";
    let how = if cut { None } else { Some(crate::PostProcess::parse(a.need("how")?)?) };
    if fs::canonicalize(&path).ok() == fs::canonicalize(&out).ok() || path == out {
        return Err("--out must be another file than --strategy".into());
    }
    let Some(how) = how else { return cut_before_the_flop(a, &path, &out) };
    let tables = a.get("tables").map(PathBuf::from);
    let started = Instant::now();
    let (_, game, mut file) =
        crate::load_table_file(&path, tables.as_deref()).map_err(|e| e.to_string())?;
    let layout = file.check_game(&game)?;
    let loaded = started.elapsed().as_secs_f64();
    let (all, streets) = file.post_process(&layout, how)?;
    let bytes = file.save(&out).map_err(|e| e.to_string())?;
    let by_street: Vec<serde_json::Value> = streets
        .iter()
        .zip(["preflop", "flop", "turn", "river"])
        .map(|(s, name)| {
            json!({"street": name, "visited": s.visited, "changed": s.changed,
                   "mean_moved": s.mean_moved()})
        })
        .collect();
    let line = json!({
        "command": "post-process",
        "strategy": path,
        "out": out,
        "how": how,
        "bytes": bytes,
        "iterations": file.header.iterations,
        "info_sets": file.header.info_sets,
        "visited": all.visited,
        "changed": all.changed,
        "mean_moved": all.mean_moved(),
        "by_street": by_street,
        "threads": rayon::current_num_threads(),
        "load_seconds": loaded,
        "seconds": started.elapsed().as_secs_f64(),
        "peak_resident_bytes": peak_resident_bytes(),
    });
    append(a.get("log"), &line)
}

/// `post-process --how before-the-flop`. One JSON line, with both files' fingerprints.
fn cut_before_the_flop(a: &Args, path: &Path, out: &Path) -> Result<(), String> {
    let started = Instant::now();
    let file = crate::before_flop::cut(path).map_err(|e| e.to_string())?;
    let bytes = file.save(out).map_err(|e| e.to_string())?;
    let line = json!({
        "command": "post-process",
        "strategy": path,
        "out": out,
        "how": file.header.post,
        "of": fingerprint(path)?,
        "fingerprint": fingerprint(out)?,
        "bytes": bytes,
        "iterations": file.header.iterations,
        "info_sets": file.header.info_sets,
        "visited": file.header.visited,
        "seconds": started.elapsed().as_secs_f64(),
        "peak_resident_bytes": peak_resident_bytes(),
    });
    append(a.get("log"), &line)
}

/// `pack`: a file made by `post-process --how before-the-flop`, as small as it gets
/// (`blueprint::pack`). It is written only after it was unpacked again to the same bytes.
fn pack(a: &Args) -> Result<(), String> {
    let path = PathBuf::from(a.need("strategy")?);
    let out = PathBuf::from(a.need("out")?);
    let bytes = fs::read(&path).map_err(|e| format!("{}: {e}", path.display()))?;
    let file = StrategyFile::from_bytes(&bytes).map_err(|e| format!("{}: {e}", path.display()))?;
    let packed = crate::pack::pack(&file).map_err(|e| e.to_string())?;
    if crate::pack::unpack(&packed).map_err(|e| e.to_string())?.to_bytes() != bytes {
        return Err(format!("{} doesn't come back the same", path.display()));
    }
    fs::write(&out, &packed).map_err(|e| format!("{}: {e}", out.display()))?;
    let line = json!({"command": "pack", "strategy": path, "out": out, "fingerprint": fingerprint(&path)?,
                      "bytes": bytes.len(), "packed_bytes": packed.len()});
    append(a.get("log"), &line)
}

/// `unpack`: the strategy file that was packed, byte for byte.
fn unpack(a: &Args) -> Result<(), String> {
    let path = PathBuf::from(a.need("packed")?);
    let out = PathBuf::from(a.need("out")?);
    let packed = fs::read(&path).map_err(|e| format!("{}: {e}", path.display()))?;
    let file = crate::pack::unpack(&packed).map_err(|e| format!("{}: {e}", path.display()))?;
    let bytes = file.save(&out).map_err(|e| e.to_string())?;
    let line = json!({"command": "unpack", "packed": path, "out": out, "fingerprint": fingerprint(&out)?,
                      "bytes": bytes, "packed_bytes": packed.len()});
    append(a.get("log"), &line)
}

/// `small look|make|check|undo`: strategy files in the small form (`blueprint::small`). One JSON line each. `check`
/// fails if one number differs, or if anything else isn't as it should be.
fn small(args: &[String]) -> Result<(), String> {
    use crate::small::make;
    let started = Instant::now();
    let args: Vec<&str> = args.iter().map(|a| a.as_str()).collect();
    let named = |path: &str, e: std::io::Error| format!("{path}: {e}");
    let of_made = |x: make::Made, line: &mut serde_json::Value| {
        let (all, rows) = (x.all, |n: u64| n as f64 / (x.all.never + x.all.one_move + x.all.mixed) as f64);
        line["old_bytes"] = json!(x.old_bytes);
        line["small_bytes"] = json!(x.new_bytes);
        line["times_smaller"] = json!(x.old_bytes as f64 / x.new_bytes as f64);
        line["rows_never_reached"] = json!(rows(all.never));
        line["rows_with_one_move"] = json!(rows(all.one_move));
        line["rows_mixed"] = json!(rows(all.mixed));
        line["directory_bytes"] = json!(x.directory_bytes);
        line["all"] = json!(all);
        line["by_street"] = json!(x.by_street);
    };
    let mut line = json!({"command": format!("small {}", args.first().unwrap_or(&"")), "in": args.get(1), "out": args.get(2)});
    let mut wrong = None;
    match args[..] {
        ["look", file] => of_made(make::look(Path::new(file)).map_err(|e| named(file, e))?, &mut line),
        ["make" | "undo", _, out] | ["cut", _, out, _] if Path::new(out).exists() => return Err(format!("{out} is there already")),
        ["make", file, out] => {
            of_made(make::make(Path::new(file), Path::new(out)).map_err(|e| named(file, e))?, &mut line)
        }
        ["check", file, small] => {
            let found = make::check(Path::new(file), Path::new(small)).map_err(|e| format!("{file} and {small}: {e}"))?;
            line["numbers"] = json!(found.numbers);
            line["different"] = json!(found.different);
            line["problems"] = json!(found.problems);
            line["the_same"] = json!(found.is_same());
            if !found.is_same() {
                let first = found.first.iter().chain(&found.problems).cloned().collect::<Vec<_>>().join("; ");
                wrong = Some(format!("{small} is NOT the same as {file}: {} numbers differ. {first}", found.different));
            }
        }
        ["cut", file, out, until] => {
            let until = until.parse().map_err(|_| "small cut IN OUT 1|2|3".to_string())?;
            let [before, after] = make::cut(Path::new(file), Path::new(out), until).map_err(|e| named(file, e))?;
            (line["whole_bytes"], line["bytes"], line["until"]) = (json!(before), json!(after), json!(until));
        }
        ["undo", file, out] => {
            line["bytes"] = json!(make::undo(Path::new(file), Path::new(out)).map_err(|e| named(file, e))?);
        }
        _ => return Err("small look IN, small make IN OUT, small check IN OUT, small undo IN OUT, or small cut IN OUT 1|2|3 (IN in the small form; only before the flop, up to the flop, up to the turn)".into()),
    }
    line["threads"] = json!(rayon::current_num_threads());
    line["seconds"] = json!(started.elapsed().as_secs_f64());
    line["peak_resident_bytes"] = json!(peak_resident_bytes());
    append(None, &line)?;
    wrong.map_or(Ok(()), Err)
}

/// `--seat K`: a seat of the table, or every seat when left out.
fn seat(a: &Args, players: usize) -> Result<Option<usize>, String> {
    a.get("seat")
        .map(|k| match k.parse::<usize>() {
            Ok(k) if k < players => Ok(k),
            _ => Err(format!("--seat: 0 to {}, not {k:?}", players - 1)),
        })
        .transpose()
}

/// `respond`: trains BR6, a best response to a table strategy file in its abstract game
/// (`blueprint::respond`), for a fixed time or number of iterations, and writes it as a
/// strategy file of the same game. The response trains with the file's integer regrets and
/// floor, a seed of its own, linear weighting only if asked for (`--linear INTERVAL,UNTIL`)
/// and no pruning. With `--value-hands N` it then plays N hands of the response against the
/// file in the abstract game (`respond-value`).
fn respond(a: &Args) -> Result<(), String> {
    let path = PathBuf::from(a.need("strategy")?);
    let out = PathBuf::from(a.need("out")?);
    let tables = a.get("tables").map(PathBuf::from);
    let started = Instant::now();
    let (spec, game, file) =
        crate::load_table_file(&path, tables.as_deref()).map_err(|e| e.to_string())?;
    let seat = seat(a, game.players())?;
    let seconds: Option<f64> = a
        .get("seconds")
        .map(|s| s.parse())
        .transpose()
        .map_err(|_| "--seconds: a number")?;
    let iterations: Option<u64> = a
        .get("iterations")
        .map(|s| s.parse())
        .transpose()
        .map_err(|_| "--iterations: a number")?;
    if seconds.is_some() == iterations.is_some() {
        return Err("respond takes --seconds or --iterations, one of them".into());
    }
    let threads: usize = a.num(
        "threads",
        std::thread::available_parallelism().map_or(1, |n| n.get()),
    )?;
    let mut training = spec.training.of_a_response(a.num("seed", 1)?, threads);
    if let Some(l) = a.get("linear") {
        let parts: Vec<u64> = l
            .split(',')
            .map(|x| x.parse().map_err(|_| format!("--linear: {l:?}")))
            .collect::<Result<_, _>>()?;
        let [interval, until] = parts[..] else {
            return Err("--linear: INTERVAL,UNTIL".into());
        };
        training.linear = Some([interval, until]);
    }
    let game = Arc::new(game);
    let mut response = crate::ResponseGame::new(game.clone(), &file)?;
    if let Some(k) = seat {
        response = response.seat(k);
    }
    let mut solver = Mccfr::new(response, training.mccfr_config());
    let prepared = started.elapsed().as_secs_f64();
    let trained = Instant::now();
    match (seconds, iterations) {
        (Some(s), _) => {
            let mut chunk = 10_000u64;
            while trained.elapsed().as_secs_f64() < s {
                let before = Instant::now();
                solver.run(chunk);
                // About a second a chunk, so the budget is kept to about a second.
                let took = before.elapsed().as_secs_f64().max(1e-3);
                chunk = ((chunk as f64 / took) as u64).clamp(1_000, 100_000_000);
            }
        }
        (None, Some(n)) => solver.run(n),
        _ => unreachable!("checked above"),
    }
    let train_seconds = trained.elapsed().as_secs_f64();
    let export = StrategyFile::from_file_game(
        &solver,
        None,
        Some(crate::TableSpec {
            training: training.clone(),
            ..spec
        }),
        file.header.tables.clone(),
        train_seconds,
    );
    let bytes = export.file.save(&out).map_err(|e| e.to_string())?;
    let value_hands: u64 = a.num("value-hands", 0)?;
    let value = if value_hands > 0 {
        let v = crate::response_value(
            &game,
            &export.file,
            &file,
            seat,
            value_hands,
            a.num("value-seed", 8401)?,
        )?;
        json!(v)
    } else {
        json!(null)
    };
    let line = json!({
        "command": "respond",
        "strategy": path,
        "response": out,
        "response_bytes": bytes,
        "seat": seat,
        "threads": threads,
        "seed": training.seed,
        "linear": training.linear,
        "iterations": solver.iterations(),
        "train_seconds": train_seconds,
        "prepare_seconds": prepared,
        "nodes_per_second": solver.nodes_touched() as f64 / train_seconds.max(1e-9),
        "info_sets": export.file.header.info_sets,
        "visited": export.file.header.visited,
        "value": value,
        "peak_resident_bytes": peak_resident_bytes(),
    });
    append(a.get("log"), &line)
}

/// `respond-value`: what a response (`--response`, from `respond`) wins against a table
/// strategy (`--strategy`, the one it answers or another of the same game) in the abstract
/// game, over `--hands` hands from `--seed`, every seat or `--seat`.
fn respond_value(a: &Args) -> Result<(), String> {
    let path = PathBuf::from(a.need("strategy")?);
    let tables = a.get("tables").map(PathBuf::from);
    let (_, game, file) =
        crate::load_table_file(&path, tables.as_deref()).map_err(|e| e.to_string())?;
    let response_path = PathBuf::from(a.need("response")?);
    let response = StrategyFile::load(&response_path).map_err(|e| e.to_string())?;
    let seat = seat(a, game.players())?;
    let started = Instant::now();
    let hands: u64 = a.num("hands", 1_000_000)?;
    let seed: u64 = a.num("seed", 8401)?;
    let v = crate::response_value(&game, &response, &file, seat, hands, seed)?;
    let line = json!({
        "command": "respond-value",
        "strategy": path,
        "response": response_path,
        "seat": seat,
        "seed": seed,
        "value": v,
        "seconds": started.elapsed().as_secs_f64(),
    });
    append(a.get("log"), &line)
}

/// `--map on|off`: whether strategy files are memory-mapped rather than read into memory
/// (`blueprint::Load`; off by default). The same play either way.
fn load_option(a: &Args) -> Result<crate::Load, String> {
    Ok(if on_off(a, "map", false)? {
        crate::Load::Map
    } else {
        crate::Load::Read
    })
}

/// An option that is `on` or `off` (`default` when it isn't given).
fn on_off(a: &Args, name: &str, default: bool) -> Result<bool, String> {
    match a.get(name) {
        None => Ok(default),
        Some("on") => Ok(true),
        Some("off") => Ok(false),
        Some(other) => Err(format!("--{name}: on or off, not {other:?}")),
    }
}

/// `latency record|run|hardest`: the latency harness (`arena::latency::cli`; the arena's
/// README, "Latency") with table strategy files as agents, for the decision speed every major
/// engine version reports (ROADMAP 2.12: reported, never a gate). An agent named
/// `blueprint:FILE[?read=RULES]` is that file, as `blueprint::latency` opens it.
fn latency(args: &[String]) -> Result<(), String> {
    crate::latency::command(args, &crate::latency::files_only)
}

/// The whole program. A binary of its own calls it when it brings something that this crate can't have (the `trainer`
/// crate's weak players, [`crate::weak_seats::bring`]).
pub fn main() -> ExitCode {
    let args: Vec<String> = std::env::args().skip(1).collect();
    // The cloud trainer has no command word: its first argument is an option.
    if args.first().is_some_and(|s| s.starts_with("--")) {
        return match cloud(&args) {
            Ok(code) => code,
            Err(e) => {
                eprintln!("blueprint: {e}");
                ExitCode::FAILURE
            }
        };
    }
    let result = match args.first().map(|s| s.as_str()) {
        Some("info") if args.len() == 2 => info(Path::new(&args[1])),
        Some("latency") => latency(&args[1..]),
        Some("small") => small(&args[1..]),
        // `table-match` is the library's (`blueprint::table_match`, which the search crate's
        // `search table-match` shares).
        Some("table-match") => {
            crate::table_match::command(&args[1..], &crate::table_match::files_only)
        }
        Some(cmd) => Args::parse(&args[1..]).and_then(|a| match cmd {
            "train" => train(&a),
            "lbr" => lbr_command(&a),
            "reference" => reference(&a),
            "bench" => bench(&a),
            "speeds" => speeds(&a),
            "size" => size(&a),
            "compare" => compare(&a),
            "gate" => gate_command(&a),
            "export" => export(&a),
            "respond" => respond(&a),
            "respond-value" => respond_value(&a),
            "post-process" => post_process(&a),
            "pack" => pack(&a),
            "unpack" => unpack(&a),
            _ => Err(format!("unknown command {cmd:?}")),
        }),
        None => Err(
            "a command: train, lbr, reference, bench, speeds, size, compare, gate, export, \
                     respond, respond-value, table-match, post-process, pack, unpack, small, latency or info"
                .into(),
        ),
    };
    match result {
        Ok(()) => ExitCode::SUCCESS,
        Err(e) => {
            eprintln!("blueprint: {e}");
            ExitCode::FAILURE
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use abstract_game::TableMenus;

    #[test]
    fn stages_grow_by_the_factor_and_end_at_the_end() {
        let s = Stages {
            first: 1_000_000,
            factor: 2,
            at: vec![],
        };
        assert_eq!(
            s.upto(8_000_000),
            vec![1_000_000, 2_000_000, 4_000_000, 8_000_000]
        );
        assert_eq!(
            s.upto(5_000_000),
            vec![1_000_000, 2_000_000, 4_000_000, 5_000_000]
        );
        assert_eq!(s.upto(500_000), vec![500_000]);
        assert_eq!(stage_file("strategy", 2_000_000), "strategy-2000000.bps");
        assert_eq!(stage_file("route-l", 2_000_000), "route-l-2000000.bps");
        assert!(check_stage_prefix("route-l").is_ok());
        assert!(check_stage_prefix("strategy").is_ok());
        for bad in ["", "../x", "a/b", "a.b", "a b"] {
            assert!(check_stage_prefix(bad).is_err(), "{bad:?}");
        }
    }

    #[test]
    fn stages_can_be_listed_and_must_rise_to_the_end() {
        let read = |text: &str| serde_json::from_str::<Stages>(text).unwrap();
        let listed = read(r#"{"at": [10, 300, 2000]}"#);
        listed.check(5_000).unwrap();
        assert_eq!(listed.upto(5_000), vec![10, 300, 2_000, 5_000]);
        listed.check(2_000).unwrap();
        assert_eq!(listed.upto(2_000), vec![10, 300, 2_000]);
        read(r#"{"first": 10, "factor": 2}"#).check(5).unwrap();
        for bad in [
            r#"{"at": [0, 10]}"#,
            r#"{"at": [10, 10]}"#,
            r#"{"at": [300, 10]}"#,
            r#"{"at": [10, 5001]}"#,
            r#"{"at": [10], "first": 10, "factor": 2}"#,
            r#"{"at": [], "first": 10}"#,
            r#"{"first": 10, "factor": 1}"#,
            "{}",
        ] {
            assert!(read(bad).check(5_000).is_err(), "{bad}");
        }
    }

    fn args(items: &[&str]) -> Args {
        Args::parse(&items.iter().map(|s| s.to_string()).collect::<Vec<_>>()).unwrap()
    }

    #[test]
    fn table_menus_and_players_are_read() {
        assert_eq!(
            table_menus("six-lean"),
            Ok(TableMenus::by_name("six-lean").unwrap())
        );
        assert_eq!(
            table_menus("standard"),
            Ok(TableMenus::from_menus(&menu("standard").unwrap()))
        );
        assert!(table_menus("six-huge").is_err());
        assert_eq!(players(&args(&[])), Ok(None));
        assert_eq!(players(&args(&["--players", "6"])), Ok(Some(6)));
        for bad in ["1", "7", "six"] {
            assert!(players(&args(&["--players", bad])).is_err(), "{bad}");
        }
    }

    #[test]
    fn size_of_a_table_game_counts_it_and_its_memory() {
        let dir = std::env::temp_dir().join(format!("blueprint-size-{}", std::process::id()));
        fs::create_dir_all(&dir).unwrap();
        let out = dir.join("size.jsonl");
        let out_s = out.to_str().unwrap();
        let a = args(&[
            "--players",
            "6",
            "--stack",
            "100",
            "--menu",
            "six-test",
            "--out",
            out_s,
        ]);
        size(&a).unwrap();
        // The heads-up form of the same command still counts the heads-up game.
        size(&args(&[
            "--stack", "20", "--menu", "standard", "--out", out_s,
        ]))
        .unwrap();
        // Limps by every seat: a larger tree, the rule in the line; a bad rule is refused.
        let limps = |rule: &str| {
            args(&[
                "--players",
                "6",
                "--stack",
                "100",
                "--menu",
                "six-test",
                "--limp",
                rule,
                "--out",
                out_s,
            ])
        };
        size(&limps("everyone")).unwrap();
        assert!(size(&limps("all")).unwrap_err().contains("everyone"));
        let lines: Vec<serde_json::Value> = fs::read_to_string(&out)
            .unwrap()
            .lines()
            .map(|l| serde_json::from_str(l).unwrap())
            .collect();
        fs::remove_dir_all(&dir).unwrap();
        let six = &lines[0];
        // The figures abstract_game's test pins for six-test at 100bb and 200 buckets.
        assert_eq!(six["players"], 6);
        assert_eq!(six["info_sets"], 11_145_292.0);
        assert_eq!(
            six["decision_points"],
            json!([668.0, 1684.0, 23790.0, 29688.0])
        );
        let slots = six["slots"].as_f64().unwrap();
        let info = six["info_sets"].as_f64().unwrap();
        let m = &six["memory_gb"];
        let near =
            |x: &serde_json::Value, want: f64| (x.as_f64().unwrap() - want / 1e9).abs() < 0.006;
        assert!(near(&m["regrets_and_sums"], 12.0 * slots));
        assert!(near(&m["strategy_file"], 2.0 * slots));
        assert!(near(&m["checkpoint_file"], 19.0 * info + 12.0 * slots));
        assert!(near(&m["index_fresh"][0], 21.3 * info));
        assert_eq!(m["index_resumed"], m["index_fresh"]);
        let share = six["multiway_share"].as_f64().unwrap();
        assert!(share > 0.5 && share < 0.8, "{share}");
        assert!(six["betting_nodes_per_iteration_uniform"].as_f64().unwrap() > 6.0);
        assert!(six.get("limp").is_none());
        let everyone = &lines[2];
        assert_eq!(everyone["limp"], "everyone");
        assert!(everyone["info_sets"].as_f64().unwrap() > 2.0 * info);
        let hu = &lines[1];
        assert!(hu.get("players").is_none());
        let want = GameConfig::new(20, menu("standard").unwrap())
            .tree_size()
            .unwrap();
        assert_eq!(hu["info_sets"], want.info_sets([169, 200, 200, 200]) as f64);
    }

    #[test]
    fn size_counts_storage_groups_for_shared_storage() {
        use abstract_game::Street;
        let menus = table_menus("six-test").unwrap();
        let root = table_root(6, 100).unwrap();
        let counted = count_table(&root, &menus);
        let tree = TableTree::build(&root, &menus);
        let buckets = [169, 200, 200, 200];
        let line = |map: Option<&GroupMap>| {
            table_size_line(6, 100, "six-test", buckets, &counted, map, 1.0)
        };
        let plain = line(None);
        assert!(plain.get("groups").is_none() && plain.get("share").is_none());
        // Every decision point its own group: what is stored is the unshared game's.
        let identity = GroupMap::identity(&tree);
        let same = line(Some(&identity));
        for key in [
            "decision_points",
            "actions",
            "info_sets",
            "info_sets_by_street",
            "slots",
            "slots_per_info_set",
            "multiway_share",
            "memory_gb",
        ] {
            assert_eq!(same[key], plain[key], "{key}");
        }
        assert_eq!(same["groups"], plain["decision_points"]);
        // Real sharing (preflop alone, later decision points by seat, street and number of
        // actions): information sets, slots and memory over the groups; the tree's own
        // counts as they were.
        let mut ids: HashMap<(u32, u8, usize, usize), u32> = HashMap::new();
        let assignment = (0..tree.len() as u32)
            .map(|id| {
                let n = tree.node(id);
                let alone = if n.street == Street::Preflop {
                    id
                } else {
                    u32::MAX
                };
                let next = ids.len() as u32;
                *ids.entry((alone, n.player, n.street.index(), n.num_actions()))
                    .or_insert(next)
            })
            .collect();
        let map = GroupMap::from_assignment(&tree, assignment).unwrap();
        let stored = map.size();
        let shared = line(Some(&map));
        for key in [
            "decision_points",
            "actions",
            "multiway_share",
            "street_starts",
        ] {
            assert_eq!(shared[key], plain[key], "{key}");
        }
        let info = stored.info_sets(buckets) as f64;
        let slots = stored.regrets(buckets) as f64;
        assert_eq!(shared["info_sets"], info);
        assert_eq!(shared["slots"], slots);
        assert!(info < plain["info_sets"].as_f64().unwrap() / 10.0);
        assert_eq!(shared["groups"], json!(stored.decisions.map(|x| x as f64)));
        assert_eq!(
            shared["group_actions"],
            json!(stored.actions.map(|x| x as f64))
        );
        assert_eq!(shared["fingerprint"], map.fingerprint());
        assert_eq!(
            shared["share"],
            serde_json::Value::Null,
            "an assignment has no rule"
        );
        let m = &shared["memory_gb"];
        let near =
            |x: &serde_json::Value, want: f64| (x.as_f64().unwrap() - want / 1e9).abs() < 0.006;
        let groups = stored.decision_points() as f64;
        assert!(near(&m["dense"], 12.0 * slots + 24.0 * groups));
        assert!(near(&m["index_fresh"][0], 21.3 * info));
        assert!(near(&m["checkpoint_file"], 19.0 * info + 12.0 * slots));
        // A rule that is not one is refused before anything is built.
        let bad: Vec<&str> = "--players 6 --stack 100 --menu six-test --share spr7"
            .split(' ')
            .collect();
        let err = size(&args(&bad)).unwrap_err();
        assert!(err.contains("share rule"), "{err}");
    }
}
