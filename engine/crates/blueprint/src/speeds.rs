//! `blueprint speeds`: how fast the every-hand trainer runs in several ways, in one process
//! (`docs/research/runs/many_cores/`).
//!
//! A plan has *starts*, each a new solver with untouched memory, and each start has *legs*,
//! trained one after the other on that solver. So the first leg of a start is a training's first
//! minute, and the legs after it compare ways on the same warmed-up memory. The game is built
//! once. Every leg gives one line of JSON.

use std::path::Path;
use std::sync::Arc;
use std::time::{Duration, Instant};

use cfr::{Mccfr, Sharing, Solver};
use rayon::prelude::*;
use serde::{Deserialize, Serialize};
use serde_json::{json, Value};

use crate::buckets::Buckets;
use crate::spec::{TableSpec, TrembleSettings, WeakSeatsSettings};
use crate::weak_seats;
use crate::train::{anon_huge_bytes, resident_bytes, RunSpec};

#[derive(Clone, Debug, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Plan {
    /// A table spec with `every_hand`. Its `threads` are the legs' to say.
    pub spec: TableSpec,
    /// Whether the arrays are marked for huge pages (`cfr::huge_pages`).
    #[serde(default = "yes")]
    pub huge_pages: bool,
    pub starts: Vec<Start>,
}

fn yes() -> bool {
    true
}

/// A new solver.
#[derive(Clone, Debug, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Start {
    pub name: String,
    /// The arrays get their memory before the first round (`cfr::Mccfr::write_first`).
    #[serde(default)]
    pub written_first: bool,
    /// Count what every thread adds, and compare it with what the arrays hold after each leg. The
    /// regrets have no floor then: one that stops at it would look like a lost update.
    #[serde(default)]
    pub count_updates: bool,
    pub legs: Vec<Leg>,
}

#[derive(Clone, Debug, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Leg {
    pub name: String,
    pub threads: usize,
    /// `cfr::Sharing`: both left out is today's way.
    #[serde(default)]
    pub patient: bool,
    #[serde(default)]
    pub merge_every: u32,
    /// The others' hands tremble in this leg (`cfr::Tremble`).
    #[serde(default)]
    pub tremble: Option<TrembleSettings>,
    /// Some of the others are weak players in this leg ([`crate::weak_seats`]).
    #[serde(default)]
    pub weak_seats: Option<WeakSeatsSettings>,
    /// The leg is trained in pieces, each with a speed of its own in the line, so that a jam
    /// that comes or goes shows.
    pub pieces: Vec<f64>,
}

/// What the process has used so far: page faults that needed no disk and those that did, and how
/// often its threads waited (voluntary) or were taken off their core (involuntary), and their
/// processor seconds in the program and in the system.
#[derive(Clone, Copy, Debug, Default, PartialEq, Serialize)]
pub struct Usage {
    pub minor_faults: i64,
    pub major_faults: i64,
    pub voluntary_switches: i64,
    pub involuntary_switches: i64,
    pub user_seconds: f64,
    pub system_seconds: f64,
}

impl Usage {
    /// The process's usage now, `None` elsewhere than on 64-bit Linux.
    pub fn now() -> Option<Usage> {
        #[cfg(all(target_os = "linux", target_pointer_width = "64"))]
        {
            // `struct rusage`: two times of two longs each, then 14 longs.
            extern "C" {
                fn getrusage(who: std::ffi::c_int, usage: *mut [i64; 18]) -> std::ffi::c_int;
            }
            let mut r = [0i64; 18];
            // SAFETY: `RUSAGE_SELF` is 0, and the array is as large as the structure.
            if unsafe { getrusage(0, &mut r) } != 0 {
                return None;
            }
            let seconds = |i: usize| r[i] as f64 + r[i + 1] as f64 / 1e6;
            Some(Usage {
                user_seconds: seconds(0),
                system_seconds: seconds(2),
                minor_faults: r[8],
                major_faults: r[9],
                voluntary_switches: r[16],
                involuntary_switches: r[17],
            })
        }
        #[cfg(not(all(target_os = "linux", target_pointer_width = "64")))]
        None
    }

    fn since(self, before: Usage) -> Usage {
        Usage {
            minor_faults: self.minor_faults - before.minor_faults,
            major_faults: self.major_faults - before.major_faults,
            voluntary_switches: self.voluntary_switches - before.voluntary_switches,
            involuntary_switches: self.involuntary_switches - before.involuntary_switches,
            user_seconds: self.user_seconds - before.user_seconds,
            system_seconds: self.system_seconds - before.system_seconds,
        }
    }
}

type TableSolver = Mccfr<<TableSpec as RunSpec>::Game>;

/// What the arrays hold: the regrets as whole numbers, and the strategy sums.
fn held(solver: &TableSolver, scale: f64) -> (i64, f64) {
    (0..solver.set_parts())
        .into_par_iter()
        .map(|part| {
            let (mut regrets, mut sums) = (0i64, 0f64);
            solver.for_each_set_in(part, |_, r, q| {
                regrets += r.iter().map(|x| (x * scale).round() as i64).sum::<i64>();
                sums += q.iter().sum::<f64>();
            });
            (regrets, sums)
        })
        .reduce(|| (0, 0.0), |a, b| (a.0 + b.0, a.1 + b.1))
}

/// Runs the plan and gives `line` a value when a start's memory is ready, when a leg begins
/// (`"event": "leg"`, with the process's id, for a profiler), and when it has ended.
pub fn run(plan: &Plan, mut line: impl FnMut(&Value) -> Result<(), String>) -> Result<(), String> {
    let spec = &plan.spec;
    if !spec.training.every_hand || spec.training.linear.is_some() {
        return Err("speeds takes an `every_hand` spec without `linear`".into());
    }
    if spec.training.tremble.is_some() || spec.training.weak_seats.is_some() {
        return Err("speeds: `tremble` and `weak_seats` are each leg's to say, not the spec's".into());
    }
    for tremble in plan.starts.iter().flat_map(|s| &s.legs).filter_map(|l| l.tremble) {
        tremble.check()?;
    }
    let scale = spec.training.compact_scale;
    if scale.is_none() && plan.starts.iter().any(|s| s.count_updates) {
        return Err("count_updates needs whole numbers: `compact_scale`".into());
    }
    cfr::huge_pages::set_enabled(plan.huge_pages);
    let text = |e: std::io::Error| e.to_string();
    let buckets = Arc::new(Buckets::load(Path::new(spec.abstraction())).map_err(text)?);
    let timer = Instant::now();
    let game = spec.build(buckets.clone()).map_err(text)?;
    let mut game = Some(spec.quicken(game, &buckets).map_err(text)?);
    line(
        &json!({"event": "game", "seconds": timer.elapsed().as_secs_f64(),
                 "resident_bytes": resident_bytes(), "cores": rayon::current_num_threads()}),
    )?;
    for start in &plan.starts {
        let mut spec = spec.clone();
        if start.count_updates {
            spec.training.regret_floor = None;
        }
        let timer = Instant::now();
        let mut solver = spec
            .solver(game.take().expect("handed on"), None)
            .map_err(text)?;
        let made = timer.elapsed().as_secs_f64();
        let bytes = if start.written_first {
            solver.write_first(rayon::current_num_threads())
        } else {
            0
        };
        line(&json!({
            "event": "start",
            "start": start.name,
            "solver_seconds": made,
            "written_first_bytes": bytes,
            "written_first_seconds": timer.elapsed().as_secs_f64() - made,
            "resident_bytes": resident_bytes(),
            "anon_huge_bytes": anon_huge_bytes(),
        }))?;
        if start.count_updates {
            solver.count_updates();
        }
        for leg in &start.legs {
            solver.set_threads(leg.threads);
            solver.set_sharing(Sharing {
                patient: leg.patient,
                merge_every: leg.merge_every,
            });
            solver.set_tremble(leg.tremble.map(Into::into));
            solver.set_visitors(leg.weak_seats.as_ref().map(weak_seats::asked_for).transpose()?);
            line(
                &json!({"event": "leg", "start": start.name, "leg": leg.name,
                         "pid": std::process::id()}),
            )?;
            line(&run_leg(&mut solver, start, leg)?)?;
        }
        if start.count_updates {
            let (regrets, strategies) = held(&solver, scale.expect("checked above"));
            let added = solver.added();
            line(&json!({
                "event": "updates",
                "start": start.name,
                "added": {"regrets": added.regrets, "strategies": added.strategies},
                "held": {"regrets": regrets, "strategies": strategies},
                "lost": {"regrets": added.regrets - regrets,
                         "strategies": added.strategies as f64 - strategies},
            }))?;
        }
        game = Some(solver.into_game());
    }
    Ok(())
}

fn run_leg(solver: &mut TableSolver, start: &Start, leg: &Leg) -> Result<Value, String> {
    let counters = |s: &TableSolver| (s.iterations(), s.nodes_touched(), s.lock_waits());
    let (from, used) = (counters(solver), Usage::now());
    let mut speeds = Vec::new();
    let mut seconds = 0.0;
    for &piece in &leg.pieces {
        let time = Duration::try_from_secs_f64(piece).map_err(|e| format!("a leg's piece: {e}"))?;
        let (at, timer) = (solver.iterations(), Instant::now());
        solver.train_for(u64::MAX, time);
        let took = timer.elapsed().as_secs_f64();
        seconds += took;
        speeds.push(((solver.iterations() - at) as f64 / took).round());
    }
    let to = counters(solver);
    let rounds = (to.0 - from.0) as f64;
    let (points, merges) = solver.copies();
    let used = Usage::now()
        .zip(used)
        .map(|(now, before)| now.since(before));
    let mut line = json!({
        "event": "speed",
        "start": start.name,
        "leg": leg.name,
        "threads": leg.threads,
        "patient": leg.patient,
        "merge_every": leg.merge_every,
        "written_first": start.written_first,
        "from_round": from.0,
        "seconds": seconds,
        "rounds_per_second": rounds / seconds,
        "by_piece": speeds,
        "nodes_per_second": (to.1 - from.1) as f64 / seconds,
        "waits_per_round": (to.2 - from.2) as f64 / rounds.max(1.0),
        "copied_points": points,
        "merges_per_round": merges as f64 / rounds.max(1.0),
        "usage": used,
        "resident_bytes": resident_bytes(),
        "anon_huge_bytes": anon_huge_bytes(),
    });
    if let Some(tremble) = leg.tremble {
        line["tremble"] = json!(tremble);
    }
    if let Some(weak) = &leg.weak_seats {
        line["weak_seats"] = json!(weak);
    }
    Ok(line)
}
