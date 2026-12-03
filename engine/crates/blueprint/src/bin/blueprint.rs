//! `blueprint`: train a heads-up blueprint, save it, measure it with LBR.
//!
//! ```text
//! blueprint train --spec FILE --dir RUN --until N [--every-minutes M] [--threads T]
//! blueprint lbr --strategy FILE[,FILE...] [--tables DIR] [--hands N] [--seed S] [--settings LIST]
//!               [--small-bets smallest|check-or-call] [--map on|off]
//! blueprint reference --stack BB [--hands N] [--seed S] [--settings LIST]
//! blueprint bench --spec FILE [--seconds S] [--warmup S] [--threads 1,2,4] [--players N]
//!                 [--huge-pages on|off]
//! blueprint size --stack BB --menu NAME --buckets B [--players N [--limp RULE]]
//! blueprint compare --a DEALS --b DEALS
//! blueprint gate --plan FILE
//! blueprint info FILE
//! blueprint export (--config FILE | --spec FILE) --checkpoint CKPT --out FILE [--tables DIR]
//! blueprint respond --strategy FILE --out FILE (--seconds S | --iterations N) [--seat K]
//!                   [--threads T] [--seed S] [--linear I,U] [--value-hands N] [--tables DIR]
//! blueprint respond-value --strategy FILE --response FILE [--hands N] [--seed S] [--seat K]
//! blueprint table-match --strategies FILE[?read=RULES],FILE[,...] [--lineup I,J,...]
//!                       [--deals N] [--seed S]
//!                       [--threads T] [--tables DIR] [--aivat on|off]
//!                       [--shared-randomness on|off] [--out FILE] [--rows FILE] [--map on|off]
//! blueprint post-process --strategy FILE --out FILE --how purify|threshold:T [--tables DIR]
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
//! `size` and `bench` take `--players N` (2 to 6) for a table game
//! ([`abstract_game::TableGame`]): the menu is then a table menu (`six-lean` and the others
//! in [`abstract_game::TABLE_MENU_NAMES`]) or a heads-up menu used at every pot size. `size`
//! adds the memory a run would need; `bench` trains the table game as it would the
//! heads-up one (`--huge-pages off` to measure without huge pages), with Pluribus's memory
//! layout if the spec's `training.dense` asks for it. Who may limp is the menu's rule, or
//! the spec's `limp` (`nobody`, `small_blind` or `everyone`; ROADMAP 4.1 item 1), which
//! `size` takes as `--limp`.
//!
//! Table games train for real as heads-up ones do: `train`, the cloud trainer and `export`
//! take a table spec ([`blueprint::TableSpec`], a spec with `players`) wherever they take a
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
//! (`training.dense` in a table spec, `blueprint::dense`).
//!
//! `lbr` and `table-match` take `--map on` to memory-map the strategy files instead of
//! reading them into memory (`blueprint::Load`, IDEAS.md A4): the same play, bit for bit,
//! in a fraction of the memory. Off by default.
//!
//! Every command prints one JSON object per result on standard output.

use std::collections::HashMap;
use std::fs;
use std::io::Write;
use std::path::{Path, PathBuf};
use std::process::ExitCode;
use std::sync::Arc;
use std::time::Instant;

use abstract_game::{
    count_table, table_root, table_root_with_ante, uniform_traversal, GameConfig, TableGame,
    TableRules,
};
use blueprint::{
    build_game, gate, lbr_match, menu, peak_resident_bytes, table_menus, with_limp, Blueprint,
    Buckets, Deals, FileGame, LimpRule, RunSpec, SmallBets, Spec, StrategyFile, TableSpec, Trainer,
};
use cfr::{signal, Game, Mccfr, Solver};
use lbr::{AlwaysCall, LbrConfig, MatchConfig, Strategy, UniformRandom};
use rayon::prelude::*;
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
/// matches anyway (Phase 10, section 3.2; [`blueprint::check_rake`]).
fn any_rake(a: &Args) -> Result<bool, String> {
    match a.num("any-rake", 0u32)? {
        0 => Ok(false),
        1 => Ok(true),
        x => Err(format!("--any-rake: 0 or 1, not {x}")),
    }
}

/// `--any-ante 1`: a strategy trained with an ante may play in this command's matches,
/// which have none, anyway (Phase 10; [`blueprint::check_ante`]).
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

fn train_with<S: RunSpec>(mut spec: S, a: &Args) -> Result<(), String> {
    if let Some(t) = a.get("threads") {
        spec.training_mut().threads = t.parse().map_err(|_| "--threads: a number")?;
    }
    let dir = PathBuf::from(a.need("dir")?);
    let until: u64 = a.num("until", 0)?;
    let every = a.get("every-minutes").map(|m| m.parse::<f64>()).transpose();
    let every = every.map_err(|_| "--every-minutes: a number")?;
    signal::watch_sigterm().map_err(|e| e.to_string())?;
    let opened = Instant::now();
    let mut run = Trainer::open(spec, &dir).map_err(|e| e.to_string())?;
    let open_seconds = opened.elapsed().as_secs_f64();
    let session = run.train(until, every).map_err(|e| e.to_string())?;
    let exported = Instant::now();
    let export = run.export().map_err(|e| e.to_string())?;
    let layout = run.solver.game().layout();
    let name = format!("strategy-{}.bps", session.to);
    let path = dir.join(&name);
    let bytes = export.file.save(&path).map_err(|e| e.to_string())?;
    // How far the strategy moved since the last export of this run.
    let latest = dir.join("latest.txt");
    let change = match fs::read_to_string(&latest) {
        Ok(prev) if prev.trim() != name => {
            let before = StrategyFile::load(&dir.join(prev.trim())).map_err(|e| e.to_string())?;
            Some(export.file.change_from(&before, &layout, &export.weights))
        }
        _ => None,
    };
    fs::write(&latest, &name).map_err(|e| e.to_string())?;
    let mut line = json!({
        "command": "train",
        "dir": dir,
        "session": session,
        "open_seconds": open_seconds,
        "export_seconds": exported.elapsed().as_secs_f64(),
        "strategy": path,
        "strategy_bytes": bytes,
        "info_sets": export.file.header.info_sets,
        "visited": export.file.header.visited,
        "from_regrets": export.from_regrets,
        "train_seconds": export.file.header.train_seconds,
        "change": change,
        "peak_resident_bytes": peak_resident_bytes(),
    });
    dense_fields(&run, &mut line);
    append(Some(&dir.join("stages.jsonl").to_string_lossy()), &line)
}

/// With Pluribus's memory layout (`training.dense`): the layout's size. Lines of runs with
/// the index are as before.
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
        blueprint::check_rake(
            &blueprint.game().config().rake,
            &nlhe::Rake::NONE,
            any_rake(a)?,
        )
        .map_err(|e| format!("{}: {e} (--any-rake 1)", path.display()))?;
        // Nor an ante.
        blueprint::check_ante(blueprint.game().config().ante, 0, any_ante(a)?)
            .map_err(|e| format!("{}: {e} (--any-ante 1)", path.display()))?;
        let stack_bb = blueprint.game().config().stack / blueprint.game().config().big_blind;
        // Mapped, the header alone (the blueprint has checked the file); read, the whole file
        // as before, so a read run's figures (its peak memory) are what they were.
        let header = if load.is_map() {
            StrategyFile::read_header(&path)
        } else {
            StrategyFile::load(&path).map(|f| f.header)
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
    let start = Instant::now();
    let mut chunk = 1_000u64;
    while start.elapsed().as_secs_f64() < warmup {
        solver.run(chunk);
        chunk = (chunk * 2).min(200_000);
    }
    let (it0, nodes0) = (solver.iterations(), solver.nodes_touched());
    let start = Instant::now();
    while start.elapsed().as_secs_f64() < seconds {
        solver.run(chunk);
    }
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
    let (spec, seats, limp) = if is_table_spec(&value) {
        let t: TableSpec = read_spec(value, "--spec")?;
        let spec = Spec {
            stack_bb: t.stack_bb,
            menu: t.menu,
            abstraction: t.abstraction,
            training: t.training,
            ante: t.ante,
            rake: t.rake,
        };
        (spec, Some(t.players), t.limp)
    } else {
        (read_spec::<Spec>(value, "--spec")?, None, None)
    };
    let seconds: f64 = a.num("seconds", 30.0)?;
    let warmup: f64 = a.num("warmup", 10.0)?;
    let players = players(a)?.or(seats);
    let max_decisions: usize = a.num("max-decisions", 50_000_000)?;
    cfr::huge_pages::set_enabled(huge_pages(a)?);
    if let Some(d) = spec.training.dense {
        d.check()?;
    }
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
        let (timing, memory, table, (huge, resident)) = match players {
            None => {
                if spec.training.dense.is_some() {
                    return Err("the dense layout (`training.dense`) is for table runs only".into());
                }
                let game = build_game(&spec, buckets.clone()).map_err(|e| e.to_string())?;
                let mut solver = Mccfr::new(game, cfg);
                (
                    time(&mut solver, seconds, warmup),
                    solver.memory(),
                    json!(null),
                    (huge_pages_report(), blueprint::resident_bytes()),
                )
            }
            Some(n) => {
                let menus = with_limp(table_menus(&spec.menu)?, limp);
                let rules = TableRules {
                    ante: spec.ante,
                    rake: blueprint::rake_chips(&spec.rake)?,
                };
                let game = TableGame::with_rules(
                    n,
                    spec.stack_bb,
                    rules,
                    &menus,
                    buckets.clone(),
                    max_decisions,
                )
                .map_err(|e| e.to_string())?;
                let root =
                    table_root_with_ante(n, spec.stack_bb, spec.ante).map_err(|e| e.to_string())?;
                let uniform: f64 = (0..n).map(|p| uniform_traversal(&root, &menus, p)).sum();
                let table = json!({
                    "players": n,
                    "tree_bytes": game.tree().bytes(),
                    "info_sets_in_game": game.info_sets() as f64,
                    // A traversal passes n + 3 chance nodes (each seat's cards, the flop,
                    // the turn, the river) before the betting starts.
                    "chance_nodes_per_iteration": (n * (n + 3)) as f64,
                    "betting_nodes_per_iteration_uniform": uniform,
                });
                // Pluribus's memory layout if the spec asks for it (`training.dense`).
                let mut solver = match game
                    .dense_layout()
                    .filter(|_| spec.training.dense.is_some())
                {
                    Some(layout) => Mccfr::dense(game, cfg, layout),
                    None => Mccfr::new(game, cfg),
                };
                let timing = time(&mut solver, seconds, warmup);
                let alive = (huge_pages_report(), blueprint::resident_bytes());
                (timing, solver.memory(), table, alive)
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
        "anon_huge_bytes": blueprint::anon_huge_bytes(),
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
fn table_size(
    a: &Args,
    players: usize,
    stack: u32,
    name: &str,
    buckets: [u64; 4],
) -> Result<(), String> {
    let limp = a.get("limp").map(LimpRule::parse).transpose()?;
    let menus = with_limp(table_menus(name)?, limp);
    menus.validate().map_err(|e| format!("{name}: {e:?}"))?;
    let root = table_root(players, stack).map_err(|e| e.to_string())?;
    let start = Instant::now();
    let size = count_table(&root, &menus);
    let uniform: f64 = (0..players)
        .map(|p| uniform_traversal(&root, &menus, p))
        .sum();
    let seconds = start.elapsed().as_secs_f64();
    let t = &size.tree;
    let info_sets = size.info_sets(buckets) as f64;
    let slots = size.slots(buckets) as f64;
    let decisions = t.decisions.iter().sum::<u128>() as f64;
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
        "info_sets_by_street": (0..4).map(|s| (t.decisions[s] * buckets[s] as u128) as f64).collect::<Vec<_>>(),
        "slots": slots,
        "slots_per_info_set": slots / info_sets,
        "multiway_share": size.multiway_slots(buckets) as f64 / slots,
        "actions_by_players_in": (0..4).map(|s| size.actions_by_players[s][2..].iter().map(|&x| x as f64).collect::<Vec<_>>()).collect::<Vec<_>>(),
        "street_starts": size.starts.map(|s| s.iter().sum::<u64>()),
        "betting_nodes_per_iteration_uniform": uniform,
        "memory_gb": {
            "regrets_and_sums": gb(12.0 * slots),
            "index_fresh": [gb(21.3 * info_sets), gb(42.7 * info_sets)],
            // A resume sizes the index as the fresh run had it (cfr's `for_restore`).
            "index_resumed": [gb(21.3 * info_sets), gb(42.7 * info_sets)],
            "dense": gb(12.0 * slots + 24.0 * decisions),
            "checkpoint_file": gb(19.0 * info_sets + 12.0 * slots),
            // The arrays only: a checkpoint records the layout by its fingerprint.
            "dense_checkpoint_file": gb(12.0 * slots),
            "strategy_file": gb(2.0 * slots),
        },
        "seconds": seconds,
    });
    // Only when asked, so the line is as before for the menu's own rule.
    if let Some(rule) = limp {
        line["limp"] = json!(rule);
    }
    append(a.get("out"), &line)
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
    let file = StrategyFile::load(path).map_err(|e| e.to_string())?;
    println!(
        "{}",
        serde_json::to_string_pretty(&file.header).expect("valid JSON")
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

/// Where a run writes its strategy files: at `first` iterations, then at every `factor`
/// times that (`factor` 2: at each doubling), and at the end.
#[derive(serde::Deserialize, Clone, Copy, Debug)]
#[serde(deny_unknown_fields)]
struct Stages {
    first: u64,
    factor: u64,
}

impl Stages {
    /// The stages up to and including `until` (which is always the last one).
    fn upto(&self, until: u64) -> Vec<u64> {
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

fn stage_name(iterations: u64) -> String {
    format!("strategy-{iterations}.bps")
}

fn ten_minutes() -> f64 {
    10.0
}

/// Exit code after a stop asked for by SIGTERM: the state is saved, start again with
/// `--resume` (EX_TEMPFAIL, as `tools/cloud` suggests).
const STOPPED: u8 = 75;

/// How far the regrets have fallen, street by street: what negative-regret pruning can
/// skip. For each street, the regret slots met so far, the share below -1,000, -10,000,
/// -100,000 and -1,000,000 big blinds, below the run's pruning threshold, and at the floor
/// (within a big blind of it), and the lowest regret.
fn regret_summary<S: RunSpec>(run: &Trainer<S>) -> serde_json::Value {
    let layout = run.solver.game().layout();
    let nodes = layout.len() as u64;
    let levels = [-1e3, -1e4, -1e5, -1e6];
    let threshold = run.spec.training().pruning.map(|p| p.threshold);
    let floor = run.spec.training().regret_floor;
    #[derive(Default, Clone)]
    struct Street {
        slots: u64,
        below: [u64; 4],
        below_threshold: u64,
        at_floor: u64,
        lowest: f64,
    }
    impl Street {
        fn add(mut self, o: &Street) -> Street {
            self.slots += o.slots;
            for (a, b) in self.below.iter_mut().zip(o.below) {
                *a += b;
            }
            self.below_threshold += o.below_threshold;
            self.at_floor += o.at_floor;
            self.lowest = self.lowest.min(o.lowest);
            self
        }
    }
    // The solver's parts on every core; counts and a minimum, so any order gives the same.
    let solver = &run.solver;
    let streets = (0..solver.set_parts())
        .into_par_iter()
        .map(|part| {
            let mut streets = vec![Street::default(); 4];
            solver.for_each_set_in(part, |key, regrets, _sums| {
                let node = (key % nodes) as u32;
                let st = &mut streets[layout.street(node)];
                for &r in regrets {
                    st.slots += 1;
                    for (count, level) in st.below.iter_mut().zip(levels) {
                        *count += (r < level) as u64;
                    }
                    if let Some(t) = threshold {
                        st.below_threshold += (r < t) as u64;
                    }
                    if let Some(f) = floor {
                        st.at_floor += (r <= f + 1.0) as u64;
                    }
                    st.lowest = st.lowest.min(r);
                }
            });
            streets
        })
        .reduce(
            || vec![Street::default(); 4],
            |a, b| a.into_iter().zip(&b).map(|(x, y)| x.add(y)).collect(),
        );
    let names = ["preflop", "flop", "turn", "river"];
    let by_street: serde_json::Map<String, serde_json::Value> = streets
        .iter()
        .zip(names)
        .map(|(st, name)| {
            let share = |n: u64| n as f64 / st.slots.max(1) as f64;
            (
                name.to_string(),
                json!({
                    "slots": st.slots,
                    "below_1e3": share(st.below[0]),
                    "below_1e4": share(st.below[1]),
                    "below_1e5": share(st.below[2]),
                    "below_1e6": share(st.below[3]),
                    "below_threshold": threshold.map(|_| share(st.below_threshold)),
                    "at_floor": share(st.at_floor),
                    "lowest": st.lowest,
                }),
            )
        })
        .collect();
    json!({"threshold": threshold, "floor": floor, "streets": by_street})
}

/// Pruning's counters so far: traversals that pruned, and actions they skipped.
fn pruning_counters<S: RunSpec>(run: &Trainer<S>) -> serde_json::Value {
    let stats = run.solver.stats();
    json!({"pruned_traversals": stats.pruned_traversals, "pruned_actions": stats.pruned_actions,
           "nodes_touched": stats.nodes_touched})
}

/// Writes the strategy of the run as it is now, as the stage `strategy-<iterations>.bps`
/// in `dir`, and a line in `dir/stages.jsonl`. The change is measured against the latest
/// earlier stage whose file is in `dir` (the stage before, unless a file is missing).
fn stage<S: RunSpec>(
    run: &Trainer<S>,
    dir: &Path,
    stages: &[u64],
    until: u64,
) -> Result<serde_json::Value, String> {
    let at = run.solver.iterations();
    let started = Instant::now();
    let export = run.export().map_err(|e| e.to_string())?;
    let name = stage_name(at);
    let bytes = export
        .file
        .save(&dir.join(&name))
        .map_err(|e| e.to_string())?;
    let export_seconds = started.elapsed().as_secs_f64();
    let before = stages
        .iter()
        .rev()
        .copied()
        .filter(|&s| s < at)
        .find(|&s| dir.join(stage_name(s)).exists());
    let measured = Instant::now();
    let change = match before {
        Some(b) => {
            let earlier =
                StrategyFile::load(&dir.join(stage_name(b))).map_err(|e| e.to_string())?;
            let layout = run.solver.game().layout();
            Some(export.file.change_from(&earlier, &layout, &export.weights))
        }
        None => None,
    };
    let mut line = json!({
        "event": "stage",
        "iterations": at,
        "target_iterations": until,
        "strategy": name,
        "strategy_bytes": bytes,
        "export_seconds": export_seconds,
        "change": change,
        "change_from": before.map(stage_name),
        "info_sets": export.file.header.info_sets,
        "visited": export.file.header.visited,
        "from_regrets": export.from_regrets,
        "train_seconds": export.file.header.train_seconds,
        "regrets": regret_summary(run),
        "pruning": pruning_counters(run),
        "measure_seconds": measured.elapsed().as_secs_f64(),
        "resident_bytes": blueprint::resident_bytes(),
        "peak_resident_bytes": peak_resident_bytes(),
    });
    dense_fields(run, &mut line);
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

fn cloud_with<S: RunSpec>(
    mut config: CloudConfig<S>,
    a: &Args,
    resume: bool,
) -> Result<ExitCode, String> {
    if !(config.every_minutes.is_finite() && config.every_minutes > 0.0) {
        return Err("--config: every_minutes must be more than 0".into());
    }
    if let Some(s) = config.strategies {
        if s.first == 0 || s.factor < 2 {
            return Err(
                "--config: strategies needs a first stage above 0 and a factor of 2 or more".into(),
            );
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
    let stages = config.strategies.map(|s| s.upto(until)).unwrap_or_default();
    let mut run = Trainer::open(config.spec, &dir).map_err(|e| e.to_string())?;
    let started_at = run.solver.iterations();
    append(
        None,
        &json!({
            "event": if started_at > 0 { "resumed" } else { "started" },
            "iterations": started_at,
            "target_iterations": until,
            "threads": run.spec.training().threads,
            "stages": stages,
            "players": run.solver.game().num_players(),
            "huge_pages": huge_pages_report(),
        }),
    )?;
    // A stop that came between a stage's save and its strategy file: write the file now.
    if started_at < until
        && stages.contains(&started_at)
        && !dir.join(stage_name(started_at)).exists()
    {
        stage(&run, &dir, &stages, until)?;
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
                "anon_huge_bytes": blueprint::anon_huge_bytes(),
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
        if s.to == next && s.to < until && !stages.is_empty() {
            stage(&run, &dir, &stages, until)?;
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
        if !dir.join(stage_name(until)).exists() {
            stage(&run, &dir, &stages, until)?;
        }
        let last = dir.join(stage_name(until));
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

fn export_with<S: RunSpec>(spec: S, a: &Args) -> Result<(), String> {
    let checkpoint = PathBuf::from(a.need("checkpoint")?);
    let out = PathBuf::from(a.need("out")?);
    let tables = a
        .get("tables")
        .map(PathBuf::from)
        .unwrap_or(spec.abstraction().to_path_buf());
    let started = Instant::now();
    let buckets =
        Arc::new(Buckets::load(&tables).map_err(|e| format!("{}: {e}", tables.display()))?);
    let game = spec.build(buckets.clone()).map_err(|e| e.to_string())?;
    let dense = spec.training().dense;
    if let Some(d) = dense {
        d.check()?;
    }
    let solver = match dense {
        Some(_) => {
            let layout = game
                .dense_layout()
                .ok_or("the dense layout (`training.dense`) is for table runs only")?;
            Mccfr::resume_dense(game, layout, &checkpoint)
        }
        None => Mccfr::resume(game, &checkpoint),
    }
    .map_err(|e| format!("{}: {e}", checkpoint.display()))?;
    let train_seconds: f64 = a.num("train-seconds", 0.0)?;
    let resumed = started.elapsed().as_secs_f64();
    let timer = Instant::now();
    let exported = spec.export(&solver, buckets.info().clone(), train_seconds);
    let export_seconds = timer.elapsed().as_secs_f64();
    let timer = Instant::now();
    let bytes = exported.file.save(&out).map_err(|e| e.to_string())?;
    let line = json!({
        "command": "export",
        "checkpoint": checkpoint,
        "strategy": out,
        "strategy_bytes": bytes,
        "iterations": exported.file.header.iterations,
        "info_sets": exported.file.header.info_sets,
        "visited": exported.file.header.visited,
        "threads": rayon::current_num_threads(),
        "resume_seconds": resumed,
        "export_seconds": export_seconds,
        "save_seconds": timer.elapsed().as_secs_f64(),
        "seconds": started.elapsed().as_secs_f64(),
        "peak_resident_bytes": peak_resident_bytes(),
    });
    append(a.get("log"), &line)
}

/// `post-process`: a table strategy file thresholded or purified (`blueprint::post`), written
/// as a strategy file of the same game with the post-processing in its header. One JSON line:
/// what changed, over the file and by street.
fn post_process(a: &Args) -> Result<(), String> {
    let path = PathBuf::from(a.need("strategy")?);
    let out = PathBuf::from(a.need("out")?);
    let how = blueprint::PostProcess::parse(a.need("how")?)?;
    if fs::canonicalize(&path).ok() == fs::canonicalize(&out).ok() || path == out {
        return Err("--out must be another file than --strategy".into());
    }
    let tables = a.get("tables").map(PathBuf::from);
    let started = Instant::now();
    let (_, game, mut file) =
        blueprint::load_table_file(&path, tables.as_deref()).map_err(|e| e.to_string())?;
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
        blueprint::load_table_file(&path, tables.as_deref()).map_err(|e| e.to_string())?;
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
    let mut training = blueprint::Training {
        seed: a.num("seed", 1)?,
        threads,
        linear: None,
        pruning: None,
        ..spec.training.clone()
    };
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
    let mut response = blueprint::ResponseGame::new(game.clone(), &file)?;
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
        Some(blueprint::TableSpec {
            training: training.clone(),
            ..spec
        }),
        file.header.tables.clone(),
        train_seconds,
    );
    let bytes = export.file.save(&out).map_err(|e| e.to_string())?;
    let value_hands: u64 = a.num("value-hands", 0)?;
    let value = if value_hands > 0 {
        let v = blueprint::response_value(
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
        blueprint::load_table_file(&path, tables.as_deref()).map_err(|e| e.to_string())?;
    let response_path = PathBuf::from(a.need("response")?);
    let response = StrategyFile::load(&response_path).map_err(|e| e.to_string())?;
    let seat = seat(a, game.players())?;
    let started = Instant::now();
    let hands: u64 = a.num("hands", 1_000_000)?;
    let seed: u64 = a.num("seed", 8401)?;
    let v = blueprint::response_value(&game, &response, &file, seat, hands, seed)?;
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
fn load_option(a: &Args) -> Result<blueprint::Load, String> {
    Ok(if on_off(a, "map", false)? {
        blueprint::Load::Map
    } else {
        blueprint::Load::Read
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

/// `table-match`: table strategy files against each other in the arena, as Phase 8's gate
/// plays them: duplicate (every deal once in each rotation of the lineup), all-in equity, and
/// AIVAT beside the main figure (`--aivat off` leaves it out), each file seated with
/// `blueprint::seat`. `--strategies` lists the agents, files of one table game; the same file
/// twice plays it against itself (it is loaded once, and every seat shares a file). `--lineup`
/// is the agent at each place, by default the second at one place and the first at the others,
/// so the second's result is the one to read. A file written `FILE?read=RULES` plays with
/// those read rules (`blueprint::ReadRules`, ROADMAP 4.1 item 2; loaded apart from the same file
/// without them). One JSON line: the arena's report, the time the files took to load, and the
/// peak memory.
fn table_match(a: &Args) -> Result<(), String> {
    let list = a.need("strategies")?;
    let names: Vec<&str> = list.split(',').filter(|s| !s.is_empty()).collect();
    let mut paths: Vec<PathBuf> = Vec::new();
    let mut rules: Vec<blueprint::ReadRules> = Vec::new();
    for name in &names {
        let (path, r) =
            blueprint::ReadRules::split(name).map_err(|e| format!("--strategies: {e}"))?;
        paths.push(PathBuf::from(path));
        rules.push(r);
    }
    if paths.len() < 2 {
        return Err(
            "--strategies: two files or more (the same file twice plays it against itself)".into(),
        );
    }
    let tables = a.get("tables").map(PathBuf::from);
    let deals: u64 = a.num("deals", 10_000)?;
    let seed: u64 = a.num("seed", 1)?;
    let load = load_option(a)?;
    let started = Instant::now();
    type Loaded = (
        PathBuf,
        blueprint::ReadRules,
        Arc<blueprint::TableBlueprint<Arc<Buckets>>>,
        TableSpec,
    );
    let mut loaded: Vec<Loaded> = Vec::new();
    let mut agents = Vec::new();
    for (i, (path, rule)) in paths.iter().zip(&rules).enumerate() {
        let k = match loaded.iter().position(|(p, r, _, _)| p == path && r == rule) {
            Some(k) => k,
            None => {
                let spec = blueprint::TableBlueprint::spec_of(path)
                    .map_err(|e| format!("{}: {e}", path.display()))?
                    .ok_or_else(|| format!("{}: not a table strategy file", path.display()))?;
                // The match has no rake.
                blueprint::check_rake(
                    &blueprint::rake_chips(&spec.rake)?,
                    &nlhe::Rake::NONE,
                    any_rake(a)?,
                )
                .map_err(|e| format!("{}: {e} (--any-rake 1)", path.display()))?;
                // Nor an ante.
                blueprint::check_ante(spec.ante, 0, any_ante(a)?)
                    .map_err(|e| format!("{}: {e} (--any-ante 1)", path.display()))?;
                let bp = blueprint::TableBlueprint::open(path, tables.as_deref(), load)
                    .map_err(|e| format!("{}: {e}", path.display()))?
                    .with_read_rules(*rule);
                loaded.push((path.clone(), *rule, Arc::new(bp), spec));
                loaded.len() - 1
            }
        };
        let mut file = path.file_name().map_or_else(
            || path.display().to_string(),
            |n| n.to_string_lossy().into(),
        );
        if *rule != blueprint::ReadRules::default() {
            file = format!("{file}?read={}", rule.name());
        }
        agents.push(blueprint::seat::answering_agent(
            &format!("{i}:{file}"),
            Arc::clone(&loaded[k].2),
        ));
    }
    let first = loaded[0].3.clone();
    for (path, _, _, spec) in &loaded[1..] {
        if (spec.players, spec.stack_bb) != (first.players, first.stack_bb) {
            return Err(format!(
                "{}: {} players at {} bb, the first file {} at {} bb",
                path.display(),
                spec.players,
                spec.stack_bb,
                first.players,
                first.stack_bb
            ));
        }
    }
    let load_seconds = started.elapsed().as_secs_f64();
    let lineup: Vec<usize> = match a.get("lineup") {
        Some(l) => l
            .split(',')
            .map(|x| x.parse().map_err(|_| format!("--lineup: {l:?}")))
            .collect::<Result<_, _>>()?,
        None => arena::MatchConfig::one_against_the_rest(first.players, 1, 1).lineup,
    };
    if lineup.len() != first.players {
        return Err(format!(
            "--lineup: {} places, the files are for {} players",
            lineup.len(),
            first.players
        ));
    }
    if let Some(&i) = lineup.iter().find(|&&i| i >= agents.len()) {
        return Err(format!(
            "--lineup: agent {i}, but {} are given",
            agents.len()
        ));
    }
    let mut config = arena::MatchConfig::new(&lineup, deals, seed);
    config.stack = first
        .stack_bb
        .checked_mul(config.big_blind)
        .ok_or("the files' stack is too large")?;
    config.threads = a.num("threads", 0)?;
    config.shared_randomness = on_off(a, "shared-randomness", false)?;
    if on_off(a, "aivat", true)? {
        config.aivat = Some(arena::Aivat::default());
    }
    // --rows: every hand of the agent at the first place of the lineup (the one being
    // measured), for tools/variance.py. The report is the same either way.
    let report = match a.get("rows") {
        None => arena::run_match(&config, &agents).map_err(|e| e.to_string())?,
        Some(rows_path) => {
            let (report, rows) =
                arena::run_match_rows(&config, &agents, lineup[0]).map_err(|e| e.to_string())?;
            let header = json!({
                "agent": lineup[0],
                "agents": names,
                "config": config,
            });
            arena::save_rows(Path::new(rows_path), header, &rows)
                .map_err(|e| format!("{rows_path}: {e}"))?;
            report
        }
    };
    if let Some(out) = a.get("out") {
        report
            .save(Path::new(out))
            .map_err(|e| format!("{out}: {e}"))?;
    }
    let mut line = json!({
        "command": "table-match",
        "strategies": names,
        "lineup": lineup,
        "deals": deals,
        "seed": seed,
        "load_seconds": load_seconds,
        "seconds": started.elapsed().as_secs_f64(),
        "peak_resident_bytes": peak_resident_bytes(),
        "report": report,
    });
    // Each file and rule set opened (one entry however many seats play it): the decisions it
    // answered and the share of them off the abstract tree (safeguard 2's free checks report
    // it). AIVAT's questions to the agents count too, so read it as a share.
    line["off_tree"] = json!(loaded
        .iter()
        .map(|(path, rule, bp, _)| json!({
            "file": path.file_name().map(|n| n.to_string_lossy().to_string()),
            "read": (*rule != blueprint::ReadRules::default()).then(|| rule.name()),
            "decisions": bp.decisions(),
            "off_tree_share": bp.off_tree_share(),
        }))
        .collect::<Vec<_>>());
    if load.is_map() {
        // Mapped files: say so, with the memory now split into private and mapped pages.
        line["load"] = json!(load.name());
        line["resident_now"] = json!(blueprint::resident_split());
    }
    append(a.get("log"), &line)
}

/// `latency record|run|hardest`: the latency harness (`arena::latency::cli`; the arena's
/// README, "Latency") with table strategy files as agents, for the decision speed every major
/// engine version reports (ROADMAP 2.12: reported, never a gate). An agent named
/// `blueprint:FILE[?read=RULES]` is the file seated as the arena seats it
/// (`blueprint::seat::answering_agent`), with its play-time read rules
/// (`blueprint::ReadRules`); `--tables DIR` gives its bucket tables (default: the file's own)
/// and `--map off` reads it into memory instead of mapping it (mapped by default, as Mark 3
/// is played). Each file and rule set is opened once, however many seats name it, and its
/// opening is timed as the agent's initialization, off the decision clock. Every other name
/// is one of the arena's bots or the harness's test bots. The harness plays without a rake
/// or an ante, so a file trained with either is refused.
fn latency(args: &[String]) -> Result<(), String> {
    type Opened = Arc<blueprint::TableBlueprint<Arc<Buckets>>>;
    let Some(cmd) = args.first() else {
        return Err(
            "latency record|run|hardest --option value ... (the arena's README, \
                    \"Latency\")"
                .into(),
        );
    };
    let opts = arena::latency::cli::parse(&args[1..])?;
    let tables = opts.get("tables").map(PathBuf::from);
    let load = match opts.get("map").map(String::as_str) {
        None | Some("on") => blueprint::Load::Map,
        Some("off") => blueprint::Load::Read,
        Some(other) => return Err(format!("--map: on or off, not {other:?}")),
    };
    let opened: std::cell::RefCell<Vec<(PathBuf, blueprint::ReadRules, Opened)>> =
        std::cell::RefCell::new(Vec::new());
    let resolve = |name: &str| -> Result<(arena::Agent, f64), String> {
        let Some(rest) = name.strip_prefix("blueprint:") else {
            return arena::bots::builtin(name)
                .or_else(|| arena::latency::testbots::by_name(name))
                .map(|a| (a, 0.0))
                .ok_or_else(|| format!("unknown agent {name:?}"));
        };
        let t0 = Instant::now();
        let (path, rules) =
            blueprint::ReadRules::split(rest).map_err(|e| format!("{name}: {e}"))?;
        let path = PathBuf::from(path);
        let known = opened
            .borrow()
            .iter()
            .find(|(p, r, _)| *p == path && *r == rules)
            .map(|(_, _, b)| Arc::clone(b));
        let bp = match known {
            Some(b) => b,
            None => {
                let spec = blueprint::TableBlueprint::spec_of(&path)
                    .map_err(|e| format!("{}: {e}", path.display()))?
                    .ok_or_else(|| format!("{}: not a table strategy file", path.display()))?;
                blueprint::check_rake(
                    &blueprint::rake_chips(&spec.rake)?,
                    &nlhe::Rake::NONE,
                    false,
                )
                .map_err(|e| format!("{}: {e}", path.display()))?;
                blueprint::check_ante(spec.ante, 0, false)
                    .map_err(|e| format!("{}: {e}", path.display()))?;
                let b: Opened = Arc::new(
                    blueprint::TableBlueprint::open(&path, tables.as_deref(), load)
                        .map_err(|e| format!("{}: {e}", path.display()))?
                        .with_read_rules(rules),
                );
                opened.borrow_mut().push((path, rules, Arc::clone(&b)));
                b
            }
        };
        let agent = blueprint::seat::answering_agent(name, bp);
        Ok((agent, t0.elapsed().as_secs_f64() * 1000.0))
    };
    arena::latency::cli::main(cmd, &opts, &resolve)
}

fn main() -> ExitCode {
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
        Some(cmd) => Args::parse(&args[1..]).and_then(|a| match cmd {
            "train" => train(&a),
            "lbr" => lbr_command(&a),
            "reference" => reference(&a),
            "bench" => bench(&a),
            "size" => size(&a),
            "compare" => compare(&a),
            "gate" => gate_command(&a),
            "export" => export(&a),
            "respond" => respond(&a),
            "respond-value" => respond_value(&a),
            "table-match" => table_match(&a),
            "post-process" => post_process(&a),
            _ => Err(format!("unknown command {cmd:?}")),
        }),
        None => Err(
            "a command: train, lbr, reference, bench, size, compare, gate, export, \
                     respond, respond-value, table-match, post-process, latency or info"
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
        assert_eq!(stage_name(2_000_000), "strategy-2000000.bps");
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
                "--players", "6", "--stack", "100", "--menu", "six-test", "--limp", rule, "--out",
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
}
