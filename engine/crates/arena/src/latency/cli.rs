//! The `latency` commands, shared by the arena's `latency` program (simple and test bots)
//! and any program that can build heavier agents (the search crate's): they pass a
//! function that turns a name into an [`Agent`] and a loading time.
//!
//! ```text
//! latency record  --agents A,B[,..] --deals N --seed S --set sample [--streets flop,turn,river]
//!                 [--stack 100] --out set.json
//! latency run     --agent A --fallback F --sets a.json[,b.json] [--deadline-ms 10000]
//!                 [--margin-ms 500] [--threads 16] [--condition D] [--cgroup auto|none|PATH]
//!                 [--ms-out ms.json] --out report.json
//! latency hardest --sets a.json[,b.json] --ms ms.json --top 100 [--name hard] --out hard.json
//! ```

use std::collections::HashMap;
use std::path::{Path, PathBuf};
use std::time::{Duration, Instant};

use nlhe::{Chips, Config};
use serde_json::json;

use super::{
    cgroup_snapshot, own_cgroup, record, resident_bytes, run_set, street_name, summarize,
    DecisionSet, Guarded, RunInfo,
};
use crate::Agent;

/// `--key value` pairs after the command word.
pub fn parse(args: &[String]) -> Result<HashMap<String, String>, String> {
    let mut opts = HashMap::new();
    let mut it = args.iter();
    while let Some(k) = it.next() {
        let k = k
            .strip_prefix("--")
            .ok_or_else(|| format!("expected --option, got {k:?}"))?;
        let v = it.next().ok_or_else(|| format!("--{k} needs a value"))?;
        opts.insert(k.to_string(), v.clone());
    }
    Ok(opts)
}

fn need<'a>(o: &'a HashMap<String, String>, k: &str) -> Result<&'a str, String> {
    o.get(k)
        .map(String::as_str)
        .ok_or_else(|| format!("--{k} is needed"))
}

fn get<T: std::str::FromStr>(o: &HashMap<String, String>, k: &str, d: T) -> Result<T, String> {
    match o.get(k) {
        None => Ok(d),
        Some(v) => v.parse().map_err(|_| format!("--{k}: can't read {v:?}")),
    }
}

/// An agent by name, and the milliseconds it took to load (files, tables).
pub type Resolve<'a> = dyn Fn(&str) -> Result<(Agent, f64), String> + 'a;

/// Runs one command (`record`, `run` or `hardest`).
pub fn main(cmd: &str, opts: &HashMap<String, String>, resolve: &Resolve) -> Result<(), String> {
    main_with(cmd, opts, resolve, &|| serde_json::Value::Null)
}

/// [`main`], with what the agents did added to `run`'s report as its `seats`, read after
/// the run (their counts: an agent that counts its decisions, such as a search agent's
/// solves and fallbacks; `null` leaves it out).
pub fn main_with(
    cmd: &str,
    opts: &HashMap<String, String>,
    resolve: &Resolve,
    seats: &dyn Fn() -> serde_json::Value,
) -> Result<(), String> {
    match cmd {
        "record" => cmd_record(opts, resolve),
        "run" => cmd_run(opts, resolve, seats),
        "hardest" => cmd_hardest(opts),
        _ => Err(format!("latency record|run|hardest, not {cmd:?}")),
    }
}

fn cmd_record(o: &HashMap<String, String>, resolve: &Resolve) -> Result<(), String> {
    let names: Vec<&str> = need(o, "agents")?.split(',').collect();
    let deals: u64 = get(o, "deals", 200)?;
    let seed: u64 = get(o, "seed", 1)?;
    let set = o.get("set").cloned().unwrap_or_else(|| "sample".into());
    let stack_bb: Chips = get(o, "stack", 100)?;
    let streets: Vec<String> = o
        .get("streets")
        .map(|s| s.split(',').map(str::to_string).collect())
        .unwrap_or_else(|| vec!["flop".into(), "turn".into(), "river".into()]);
    let n = names.len();
    if !(2..=6).contains(&n) {
        return Err("--agents names 2 to 6 agents, one a seat".into());
    }
    let (sb, bb) = (50, 100);
    let config = Config::new(&vec![stack_bb * bb; n], sb, bb, 0, 0).map_err(|e| e.to_string())?;
    let mut players = Vec::new();
    for name in &names {
        players.push(resolve(name)?.0.player());
    }
    let points = record(&mut players, &config, deals, seed, &set, |s, _| {
        streets.iter().any(|x| x == street_name(s.street()))
    });
    let out = need(o, "out")?;
    let ds = DecisionSet {
        description: format!(
            "record --agents {} --deals {deals} --seed {seed} --stack {stack_bb} --streets {}",
            names.join(","),
            streets.join(",")
        ),
        points,
    };
    ds.save(Path::new(out)).map_err(|e| e.to_string())?;
    eprintln!("{} decisions to {out}", ds.points.len());
    Ok(())
}

fn cmd_run(
    o: &HashMap<String, String>,
    resolve: &Resolve,
    seats: &dyn Fn() -> serde_json::Value,
) -> Result<(), String> {
    let deadline_ms: f64 = get(o, "deadline-ms", 10_000.0)?;
    let margin_ms: f64 = get(o, "margin-ms", 500.0)?;
    if margin_ms <= 0.0 || margin_ms >= deadline_ms {
        return Err("--margin-ms must be above 0 and under --deadline-ms".into());
    }
    let threads: usize = get(o, "threads", 1)?;
    let condition = o.get("condition").cloned().unwrap_or_else(|| "D".into());
    let sets: Vec<String> = need(o, "sets")?.split(',').map(str::to_string).collect();
    let mut points = Vec::new();
    for s in &sets {
        points.extend(DecisionSet::load(Path::new(s))?.points);
    }
    let cgroup = match o.get("cgroup").map(String::as_str).unwrap_or("auto") {
        "none" => None,
        "auto" => own_cgroup(),
        p => Some(PathBuf::from(p)),
    };
    let before = cgroup.as_deref().and_then(cgroup_snapshot);

    // Initialization, off the decision clock: loading the agent and the fallback.
    let t0 = Instant::now();
    let agent_name = need(o, "agent")?;
    let fallback_name = need(o, "fallback")?;
    let (agent, agent_load_ms) = resolve(agent_name)?;
    let (fallback, _) = resolve(fallback_name)?;
    let guard = Duration::from_secs_f64((deadline_ms - margin_ms) / 1000.0);
    let mut g = Guarded::new(agent.player(), fallback.player(), guard);
    let init_ms = t0.elapsed().as_secs_f64() * 1000.0;

    let info = RunInfo {
        agent: agent_name.into(),
        fallback: fallback_name.into(),
        condition,
        deadline_ms,
        guard_ms: deadline_ms - margin_ms,
        threads,
        init_ms: init_ms.max(agent_load_ms),
        rss_after_init_bytes: resident_bytes(),
        sets: sets.clone(),
    };
    let measured = run_set(&mut g, &points)?;
    let mut report = summarize(&info, &measured, before.as_ref());
    let seats = seats();
    if !seats.is_null() {
        report["seats"] = seats;
    }
    let text = serde_json::to_string_pretty(&report).unwrap();
    std::fs::write(need(o, "out")?, &text).map_err(|e| e.to_string())?;
    if let Some(p) = o.get("ms-out") {
        let ms: Vec<_> = measured
            .iter()
            .map(|m| {
                json!({"id": m.id, "ms": m.ms, "source": m.source, "action": m.action,
                       "cpu_s": m.cpu_s, "street": m.street, "players_in": m.players_in})
            })
            .collect();
        std::fs::write(p, serde_json::to_string(&ms).unwrap()).map_err(|e| e.to_string())?;
    }
    let all = &report["groups"]["all"];
    eprintln!(
        "{agent_name} [{}]: n {} median {:.1} ms p95 {:.1} p99 {:.1} max {:.1}; violations {}, fallbacks {}; init {:.0} ms",
        report["run"]["condition"].as_str().unwrap_or(""),
        all["n"], all["median_ms"].as_f64().unwrap_or(f64::NAN),
        all["p95_ms"].as_f64().unwrap_or(f64::NAN), all["p99_ms"].as_f64().unwrap_or(f64::NAN),
        all["max_ms"].as_f64().unwrap_or(f64::NAN), all["deadline_violations"], all["fallbacks"],
        info.init_ms,
    );
    Ok(())
}

fn cmd_hardest(o: &HashMap<String, String>) -> Result<(), String> {
    let mut set = DecisionSet::default();
    for path in need(o, "sets")?.split(',') {
        let d = DecisionSet::load(Path::new(path))?;
        set.description = format!("{}{path}: {}; ", set.description, d.description);
        set.points.extend(d.points);
    }
    let text = std::fs::read_to_string(need(o, "ms")?).map_err(|e| e.to_string())?;
    let rows: Vec<serde_json::Value> = serde_json::from_str(&text).map_err(|e| e.to_string())?;
    let ms: Vec<(String, f64)> = rows
        .iter()
        .filter_map(|r| Some((r["id"].as_str()?.to_string(), r["ms"].as_f64()?)))
        .collect();
    let top: usize = get(o, "top", 100)?;
    let name = o.get("name").cloned().unwrap_or_else(|| "hard".into());
    let hard = set.heaviest(&ms, top, &name);
    hard.save(Path::new(need(o, "out")?))
        .map_err(|e| e.to_string())?;
    eprintln!("{} decisions", hard.points.len());
    Ok(())
}
