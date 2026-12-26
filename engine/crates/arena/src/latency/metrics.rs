//! What the process and its cgroup used: CPU time, page faults, memory, memory events.

use std::collections::BTreeMap;
use std::path::{Path, PathBuf};

use serde::Serialize;

/// The process's own use, from `getrusage(RUSAGE_SELF)`: every thread, late ones included. All 0
/// where there is no such call (Windows): not measured there.
#[derive(Clone, Copy, Debug, Default, PartialEq, Serialize)]
pub struct Usage {
    /// User plus system CPU seconds.
    pub cpu_s: f64,
    pub minor_faults: u64,
    /// Faults that read from disk: a sign of memory pressure (or of first touches of
    /// memory-mapped files).
    pub major_faults: u64,
    /// Peak resident memory, bytes (`VmHWM` on Linux, else `ru_maxrss`).
    pub peak_rss_bytes: u64,
}

#[cfg(not(unix))]
pub fn usage() -> Usage {
    Usage::default()
}

#[cfg(unix)]
pub fn usage() -> Usage {
    // SAFETY: getrusage fills the struct it is given; zeroed is a valid rusage.
    let mut ru: libc::rusage = unsafe { std::mem::zeroed() };
    let ok = unsafe { libc::getrusage(libc::RUSAGE_SELF, &mut ru) } == 0;
    if !ok {
        return Usage::default();
    }
    let secs = |t: libc::timeval| t.tv_sec as f64 + t.tv_usec as f64 / 1e6;
    // ru_maxrss is in kilobytes on Linux, bytes on macOS.
    let scale = if cfg!(target_os = "macos") { 1 } else { 1024 };
    Usage {
        cpu_s: secs(ru.ru_utime) + secs(ru.ru_stime),
        minor_faults: ru.ru_minflt as u64,
        major_faults: ru.ru_majflt as u64,
        peak_rss_bytes: status_kb("VmHWM:").unwrap_or(ru.ru_maxrss as u64 * scale),
    }
}

/// A `kB` line of `/proc/self/status`, in bytes (Linux only).
fn status_kb(key: &str) -> Option<u64> {
    let text = std::fs::read_to_string("/proc/self/status").ok()?;
    text.lines()
        .find_map(|l| l.strip_prefix(key))
        .and_then(|v| v.trim().trim_end_matches("kB").trim().parse::<u64>().ok())
        .map(|kb| kb * 1024)
}

/// Resident memory now, bytes (`VmRSS`; Linux only).
pub fn resident_bytes() -> Option<u64> {
    status_kb("VmRSS:")
}

/// This process's cgroup directory: the v2 one (`0::/path`), else the v1 memory one.
pub fn own_cgroup() -> Option<PathBuf> {
    let text = std::fs::read_to_string("/proc/self/cgroup").ok()?;
    let mut v1 = None;
    for line in text.lines() {
        let mut parts = line.splitn(3, ':');
        let (_, controllers, path) = (parts.next()?, parts.next()?, parts.next()?);
        let path = path.trim_start_matches('/');
        if controllers.is_empty() {
            let dir = Path::new("/sys/fs/cgroup").join(path);
            if dir.join("memory.events").exists() {
                return Some(dir);
            }
        } else if controllers.split(',').any(|c| c == "memory") {
            v1 = Some(Path::new("/sys/fs/cgroup/memory").join(path));
        }
    }
    v1.filter(|d| d.exists())
}

/// A cgroup's memory counters at one moment. v2 files (`memory.events`, `memory.stat`,
/// `memory.peak`, `memory.current`, `memory.max`) or their v1 counterparts.
#[derive(Clone, Debug, Default, PartialEq, Serialize)]
pub struct CgroupSnapshot {
    pub path: String,
    pub version: u8,
    /// The limit, bytes (`None`: no limit).
    pub limit_bytes: Option<u64>,
    pub current_bytes: Option<u64>,
    pub peak_bytes: Option<u64>,
    /// v2 `memory.events` (`low`, `high`, `max`, `oom`, `oom_kill`); v1: `failcnt` and the
    /// `oom_kill` of `memory.oom_control`.
    pub events: BTreeMap<String, u64>,
    /// The reclaim and fault counters of `memory.stat` (`pgscan`, `pgsteal`, `pgfault`,
    /// `pgmajfault`, `workingset_refault*`, ...).
    pub stat: BTreeMap<String, u64>,
}

fn read_u64(p: &Path) -> Option<u64> {
    std::fs::read_to_string(p).ok()?.trim().parse().ok()
}

fn read_pairs(p: &Path) -> BTreeMap<String, u64> {
    let Ok(text) = std::fs::read_to_string(p) else {
        return BTreeMap::new();
    };
    text.lines()
        .filter_map(|l| {
            let mut it = l.split_whitespace();
            Some((it.next()?.to_string(), it.next()?.parse().ok()?))
        })
        .collect()
}

const STAT_KEYS: &[&str] = &[
    "pgscan",
    "pgsteal",
    "pgfault",
    "pgmajfault",
    "workingset_refault",
    "workingset_refault_anon",
    "workingset_refault_file",
    "pgscan_direct",
    "pgsteal_direct",
    "total_pgfault",
    "total_pgmajfault",
];

pub fn cgroup_snapshot(dir: &Path) -> Option<CgroupSnapshot> {
    if !dir.exists() {
        return None;
    }
    let stat: BTreeMap<String, u64> = read_pairs(&dir.join("memory.stat"))
        .into_iter()
        .filter(|(k, _)| STAT_KEYS.contains(&k.as_str()))
        .collect();
    let mut s = CgroupSnapshot {
        path: dir.display().to_string(),
        stat,
        ..Default::default()
    };
    if dir.join("memory.events").exists() {
        s.version = 2;
        s.limit_bytes = read_u64(&dir.join("memory.max"));
        s.current_bytes = read_u64(&dir.join("memory.current"));
        s.peak_bytes = read_u64(&dir.join("memory.peak"));
        s.events = read_pairs(&dir.join("memory.events"));
    } else {
        s.version = 1;
        // v1 reports "no limit" as a huge number.
        s.limit_bytes = read_u64(&dir.join("memory.limit_in_bytes")).filter(|&b| b < (1u64 << 60));
        s.current_bytes = read_u64(&dir.join("memory.usage_in_bytes"));
        s.peak_bytes = read_u64(&dir.join("memory.max_usage_in_bytes"));
        if let Some(f) = read_u64(&dir.join("memory.failcnt")) {
            s.events.insert("failcnt".into(), f);
        }
        if let Some(k) = read_pairs(&dir.join("memory.oom_control")).get("oom_kill") {
            s.events.insert("oom_kill".into(), *k);
        }
    }
    Some(s)
}

/// What changed between two snapshots of the same cgroup: counters as differences, the
/// limit and the peak as read at the end.
pub fn cgroup_delta(before: &CgroupSnapshot, after: &CgroupSnapshot) -> serde_json::Value {
    let diff = |a: &BTreeMap<String, u64>, b: &BTreeMap<String, u64>| {
        b.iter()
            .map(|(k, v)| (k.clone(), v.saturating_sub(*a.get(k).unwrap_or(&0))))
            .collect::<BTreeMap<String, u64>>()
    };
    serde_json::json!({
        "path": after.path,
        "version": after.version,
        "limit_bytes": after.limit_bytes,
        "peak_bytes": after.peak_bytes,
        "current_bytes": after.current_bytes,
        "events": diff(&before.events, &after.events),
        "stat": diff(&before.stat, &after.stat),
    })
}
