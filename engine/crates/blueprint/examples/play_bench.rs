//! A blueprint's decisions timed one by one, with the strategy file read into memory or
//! memory-mapped (`docs/research/IDEAS.md`, A4): self-play hands from a fixed seed, every seat
//! the blueprint, each action drawn from its answer with a fixed stream of random numbers. So
//! two runs with the same seed ask the same questions, and their `fingerprint` (a hash of
//! every answer, actions and probabilities to the last bit) is the same exactly when they
//! played the same. Heads-up and table strategy files alike.
//!
//! ```text
//! cargo run --release -p blueprint --example play_bench -- --strategy FILE [--tables DIR]
//!     [--map on|off] [--hands N] [--seed S] [--first K] [--evict on|off]
//! ```
//!
//! `--evict on` (Linux) drops the file's pages from the page cache once it has opened, so
//! the first decisions read from the disk: a cold start. On macOS the check at open reads
//! around the cache (`F_NOCACHE`), so a mapped file starts cold there anyway; on Linux the
//! check leaves the file in the cache. Elsewhere it does nothing.
//!
//! The report (one JSON line): the time the file took to open, the decision times
//! (milliseconds: median, 95th and 99th percentile, most) of the first `K` decisions (500 by
//! default), when a mapped file's pages are first read, and of the rest; the fingerprint;
//! and the memory at the end, split into private memory and mapped file pages where the
//! system says (Linux), with the peak.

use std::collections::HashMap;
use std::path::{Path, PathBuf};
use std::sync::Arc;
use std::time::Instant;

use blueprint::{Blueprint, Buckets, Load, StrategyFile, TableBlueprint};
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Config, State};

fn mix(mut z: u64) -> u64 {
    z = z.wrapping_add(0x9E37_79B9_7F4A_7C15);
    z = (z ^ (z >> 30)).wrapping_mul(0xBF58_476D_1CE4_E5B9);
    z = (z ^ (z >> 27)).wrapping_mul(0x94D0_49BB_1331_11EB);
    z ^ (z >> 31)
}

fn percentile(v: &mut [f64], q: f64) -> f64 {
    if v.is_empty() {
        return f64::NAN;
    }
    v.sort_by(|a, b| a.total_cmp(b));
    v[((v.len() - 1) as f64 * q).round() as usize]
}

fn times(v: &mut [f64]) -> serde_json::Value {
    serde_json::json!({"decisions": v.len(), "ms_p50": percentile(v, 0.5),
                       "ms_p95": percentile(v, 0.95), "ms_p99": percentile(v, 0.99),
                       "ms_max": percentile(v, 1.0)})
}

/// Drops a file's pages from the page cache (Linux), but for pages a process has mapped in.
fn evict(path: &Path) {
    #[cfg(target_os = "linux")]
    {
        use std::os::unix::io::AsRawFd;
        let f = std::fs::File::open(path).expect("the file opens");
        // SAFETY: a plain system call on a file descriptor we hold open.
        let r = unsafe { libc::posix_fadvise(f.as_raw_fd(), 0, 0, libc::POSIX_FADV_DONTNEED) };
        assert_eq!(r, 0, "posix_fadvise");
    }
    #[cfg(not(target_os = "linux"))]
    let _ = path;
}

fn main() {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let opts: HashMap<&str, &str> = args
        .chunks(2)
        .map(|p| {
            (
                p[0].trim_start_matches("--"),
                p.get(1).map_or("", |s| s.as_str()),
            )
        })
        .collect();
    let path = PathBuf::from(opts.get("strategy").expect("--strategy FILE"));
    let tables = opts.get("tables").map(Path::new);
    let load = Load::named(opts.get("map").copied().unwrap_or("off")).expect("--map on or off");
    let hands: u64 = opts.get("hands").map_or(2_000, |s| s.parse().unwrap());
    let seed: u64 = opts.get("seed").map_or(1, |s| s.parse().unwrap());
    let first: usize = opts.get("first").map_or(500, |s| s.parse().unwrap());

    let started = Instant::now();
    let header = StrategyFile::read_header(&path).expect("a strategy file");
    let (strategy, players, stack): (Box<dyn Strategy + Sync>, usize, u32) = match &header.table {
        Some(spec) => {
            let bp: TableBlueprint<Arc<Buckets>> =
                TableBlueprint::open(&path, tables, load).expect("the file opens");
            (Box::new(bp), spec.players, spec.stack_bb * 100)
        }
        None => {
            let bp = Blueprint::open(&path, tables, load).expect("the file opens");
            let stack = bp.game().config().stack;
            (Box::new(bp), 2, stack)
        }
    };
    let open_seconds = started.elapsed().as_secs_f64();
    if opts.get("evict") == Some(&"on") {
        evict(&path);
    }
    let after_open = blueprint::resident_split();

    let mut ms = Vec::new();
    let mut fingerprint = 0xcbf2_9ce4_8422_2325u64;
    let mut draw = 0u64;
    let play_started = Instant::now();
    for hand in 0..hands {
        let config = Config::new(
            &vec![stack; players],
            50,
            100,
            0,
            (hand % players as u64) as usize,
        )
        .expect("a table");
        let mut state = State::from_seed(&config, mix(seed ^ hand));
        while let Some(seat) = state.current_player() {
            let mut probs = ActionProbs::new();
            let t = Instant::now();
            strategy.action_probs(
                &PublicState::new(&state),
                state.hole_cards(seat),
                &mut probs,
            );
            ms.push(t.elapsed().as_secs_f64() * 1e3);
            for &(a, p) in probs.as_slice() {
                let code = match a {
                    Action::Fold => 1,
                    Action::Check => 2,
                    Action::Call => 3,
                    Action::RaiseTo(x) => 4 + x as u64,
                };
                fingerprint = mix(fingerprint ^ code) ^ p.to_bits();
            }
            draw += 1;
            let u = (mix(seed.wrapping_mul(31) ^ draw) >> 11) as f64 / (1u64 << 53) as f64;
            state
                .apply(probs.sample(u).expect("an action"))
                .expect("a legal action");
        }
    }
    let play_seconds = play_started.elapsed().as_secs_f64();
    let k = first.min(ms.len());
    let (cold, warm) = ms.split_at_mut(k);
    println!(
        "{}",
        serde_json::json!({
            "strategy": path, "load": load.name(), "players": players, "hands": hands,
            "seed": seed, "evict": opts.get("evict") == Some(&"on"),
            "open_seconds": open_seconds, "play_seconds": play_seconds,
            "first": times(cold), "rest": times(warm),
            "fingerprint": format!("{fingerprint:016x}"),
            "resident_after_open": after_open, "resident_at_end": blueprint::resident_split(),
            "peak_resident_bytes": blueprint::peak_resident_bytes(),
        })
    );
}
