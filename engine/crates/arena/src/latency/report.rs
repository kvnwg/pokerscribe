//! Timing a guarded agent on a decision set, and the report.

use std::collections::BTreeMap;
use std::path::Path;

use nlhe::Street;
use serde::Serialize;
use serde_json::{json, Value};

use super::guard::{Guarded, Source};
use super::metrics::{cgroup_delta, cgroup_snapshot, resident_bytes, usage};
use super::set::DecisionPoint;
use crate::{Player, View};

/// One timed decision.
#[derive(Clone, Debug, Serialize)]
pub struct Measured {
    pub id: String,
    pub set: String,
    pub street: &'static str,
    /// Players still in the hand (not folded) at the decision.
    pub players_in: usize,
    /// From the complete state handed over to the action back, fallback included.
    pub ms: f64,
    pub source: Source,
    /// The action played, fallback included, as [`super::set::encode_action`] writes it
    /// (`f`, `x`, `c`, `r<total>`): two runs on one set compare decision by decision.
    pub action: String,
    /// CPU seconds the whole process used during the decision (every thread).
    pub cpu_s: f64,
    pub minor_faults: u64,
    pub major_faults: u64,
    /// Resident memory just after the decision, bytes (Linux).
    pub rss_bytes: Option<u64>,
}

pub fn street_name(s: Street) -> &'static str {
    match s {
        Street::Preflop => "preflop",
        Street::Flop => "flop",
        Street::Turn => "turn",
        Street::River => "river",
    }
}

/// Times `agent` on `points`, in order. Before each point the hand is begun
/// ([`Player::begin_hand`], which waits, up to the guard's drain time, for a late decision
/// and then the start itself to finish), outside the clock; the clock covers only
/// [`Player::act`].
pub fn run_set(agent: &mut Guarded, points: &[DecisionPoint]) -> Result<Vec<Measured>, String> {
    let mut out = Vec::with_capacity(points.len());
    for p in points {
        let start = p.start()?;
        let state = p.state()?;
        agent.begin_hand(&View::new(&start, p.seat, p.view_seed));
        let view = View::new(&state, p.seat, p.view_seed);
        let u0 = usage();
        agent.act(&view);
        let u1 = usage();
        let o = agent.last().expect("a decision was made");
        out.push(Measured {
            id: p.id.clone(),
            set: p.set.clone(),
            street: street_name(state.street()),
            players_in: (0..state.num_players())
                .filter(|&s| !state.is_folded(s))
                .count(),
            ms: o.ms,
            source: o.source,
            action: super::set::encode_action(o.action),
            cpu_s: u1.cpu_s - u0.cpu_s,
            minor_faults: u1.minor_faults - u0.minor_faults,
            major_faults: u1.major_faults - u0.major_faults,
            rss_bytes: resident_bytes(),
        });
    }
    Ok(out)
}

/// The `p`th percentile (0 to 100) of `sorted` (ascending), by nearest rank: the smallest
/// value with at least p% of the values at or below it.
pub fn percentile(sorted: &[f64], p: f64) -> f64 {
    if sorted.is_empty() {
        return f64::NAN;
    }
    let rank = ((p / 100.0) * sorted.len() as f64).ceil() as usize;
    sorted[rank.clamp(1, sorted.len()) - 1]
}

fn group(ms: &[&Measured], deadline_ms: f64, threads: usize) -> Value {
    let mut t: Vec<f64> = ms.iter().map(|m| m.ms).collect();
    t.sort_by(f64::total_cmp);
    let n = t.len();
    let mut by_source: BTreeMap<String, usize> = BTreeMap::new();
    for m in ms.iter().filter(|m| m.source.is_fallback()) {
        let k = serde_json::to_value(m.source).unwrap();
        *by_source
            .entry(k.as_str().unwrap().to_string())
            .or_default() += 1;
    }
    let fallbacks: usize = by_source.values().sum();
    let wall_s: f64 = t.iter().sum::<f64>() / 1000.0;
    let cpu_s: f64 = ms.iter().map(|m| m.cpu_s).sum();
    json!({
        "n": n,
        "median_ms": percentile(&t, 50.0),
        "p95_ms": percentile(&t, 95.0),
        "p99_ms": percentile(&t, 99.0),
        "max_ms": t.last().copied().unwrap_or(f64::NAN),
        "mean_ms": if n > 0 { wall_s * 1000.0 / n as f64 } else { f64::NAN },
        "deadline_violations": t.iter().filter(|&&x| x > deadline_ms).count(),
        "fallbacks": fallbacks,
        "fallback_rate": if n > 0 { fallbacks as f64 / n as f64 } else { f64::NAN },
        "fallbacks_by_cause": by_source,
        "cpu_s": cpu_s,
        "cpu_utilization": if wall_s > 0.0 { cpu_s / (wall_s * threads as f64) } else { f64::NAN },
        "minor_faults": ms.iter().map(|m| m.minor_faults).sum::<u64>(),
        "major_faults": ms.iter().map(|m| m.major_faults).sum::<u64>(),
    })
}

/// What the caller knows about the run.
#[derive(Clone, Debug, Default, Serialize)]
pub struct RunInfo {
    pub agent: String,
    pub fallback: String,
    /// The load condition's code (`D`, `C50`, `C100`, `CA`, `M125`, `M105`, `C50+M105`).
    pub condition: String,
    pub deadline_ms: f64,
    pub guard_ms: f64,
    /// The threads the agent is meant to use (the denominator of CPU utilization).
    pub threads: usize,
    /// Loading the agent and its files, before the first decision; not on the decision
    /// clock.
    pub init_ms: f64,
    pub rss_after_init_bytes: Option<u64>,
    pub sets: Vec<String>,
}

/// The report: the run's facts, the machine, memory, the cgroup's memory events between
/// `cgroup_before` and now, and the latency groups (all, by set, street, pot type, and street
/// and pot type together).
pub fn summarize(
    info: &RunInfo,
    measured: &[Measured],
    cgroup_before: Option<&super::metrics::CgroupSnapshot>,
) -> Value {
    let threads = info.threads.max(1);
    let d = info.deadline_ms;
    let mut groups = serde_json::Map::new();
    let all: Vec<&Measured> = measured.iter().collect();
    groups.insert("all".into(), group(&all, d, threads));
    let mut keyed: BTreeMap<String, Vec<&Measured>> = BTreeMap::new();
    for m in measured {
        keyed.entry(format!("set:{}", m.set)).or_default().push(m);
        keyed
            .entry(format!("street:{}", m.street))
            .or_default()
            .push(m);
        let pot = if m.players_in > 2 {
            "multiway"
        } else {
            "two-player"
        };
        keyed.entry(format!("pot:{pot}")).or_default().push(m);
        // The two together: a search agent's budgets are set by street and pot type.
        keyed
            .entry(format!("street:{}/pot:{pot}", m.street))
            .or_default()
            .push(m);
    }
    for (k, v) in keyed {
        groups.insert(k, group(&v, d, threads));
    }
    let u = usage();
    let cgroup = cgroup_before
        .and_then(|b| cgroup_snapshot(Path::new(&b.path)).map(|a| cgroup_delta(b, &a)));
    let first = measured
        .first()
        .map(|m| json!({"id": m.id, "ms": m.ms, "source": m.source}));
    json!({
        "run": info,
        "machine": machine(),
        "memory": {
            "rss_after_init_bytes": info.rss_after_init_bytes,
            "rss_end_bytes": resident_bytes(),
            "peak_rss_bytes": u.peak_rss_bytes,
            "process_minor_faults": u.minor_faults,
            "process_major_faults": u.major_faults,
        },
        "cgroup": cgroup,
        "first_decision": first,
        "groups": groups,
        "percentiles": "nearest rank",
    })
}

/// The machine: logical CPUs and the CPU model (Linux), the OS.
pub fn machine() -> Value {
    let cpus = std::thread::available_parallelism().map(|n| n.get()).ok();
    let model = std::fs::read_to_string("/proc/cpuinfo").ok().and_then(|t| {
        t.lines()
            .find(|l| l.starts_with("model name") || l.starts_with("CPU part"))
            .and_then(|l| l.split(':').nth(1))
            .map(|s| s.trim().to_string())
    });
    json!({"cpus_available": cpus, "cpu": model, "os": std::env::consts::OS, "arch": std::env::consts::ARCH})
}
