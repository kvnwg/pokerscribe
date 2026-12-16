//! Decision latency: the harness that measures decision speed, which is reported for every
//! major engine version and never a gate (Kevin, 3 Dec 2026; `docs/research/README.md`,
//! "Decision speed"; `docs/research/ROADMAP.md` 2.12).
//!
//! - [`DecisionSet`]: decisions saved to a file (the deal's seed and the actions before
//!   them), so every agent and every load condition is timed on exactly the same states.
//!   [`record`] makes one by playing hands; [`DecisionSet::heaviest`] picks the slowest
//!   decisions of a report as a hard set.
//! - [`Guarded`]: any [`crate::Player`] behind a deadline. The agent decides on a thread of
//!   its own; if it has not answered by the guard time, a fallback player (the blueprint for
//!   a search agent) answers instead, so a legal action comes back before the deadline even
//!   when the agent is late, stuck or panics. Every decision says where its action came from
//!   ([`Source`]). It is a [`crate::Player`] itself, so strength is measured with the
//!   deadline on, fallbacks included. The agent sees every call in order through one queue:
//!   the start and end of a hand wait behind a late decision and are never dropped.
//! - [`run_set`] times a guarded agent on a decision set: the clock starts when the
//!   initialized agent is handed a complete state and stops when the action is back.
//!   [`summarize`] reports, overall and by set, street, pot type, and street and pot type
//!   together: sample size; median,
//!   p95, p99 and maximum; deadline violations; fallbacks by cause; CPU utilization; page
//!   faults; resident and peak memory; and, under a cgroup, its memory events (reclaim, OOM).
//!   Initialization (loading files and tables) is timed apart by the caller.
//! - [`testbots`]: slow, stuck and panicking players, only for checking the guard.
//!
//! Wall-clock deadlines make a match depend on the machine: a guarded match repeats exactly
//! only when no decision reaches the guard. Rule 4 is unchanged: offline simulation and
//! authorized benchmarks only.

pub mod cli;
mod guard;
mod metrics;
mod report;
mod set;
pub mod testbots;

pub use guard::{Guarded, Outcome, Source};
pub use metrics::{
    cgroup_delta, cgroup_snapshot, own_cgroup, resident_bytes, usage, CgroupSnapshot, Usage,
};
pub use report::{machine, percentile, run_set, street_name, summarize, Measured, RunInfo};
pub use set::{decode_action, encode_action, postflop, record, DecisionPoint, DecisionSet};
