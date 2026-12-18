//! LBR6's speed against a lab table blueprint (`blueprint`'s `six_max_lab` example), with
//! the lab's own buckets or with a stand-in for the cost of real bucket tables, for the
//! projection of a reading on Mark 3 (`docs/research/runs/s0/lbr6.md`, "Speed").
//!
//! ```text
//! cargo run --release -p lbr6 --example speed -- --file DIR/strategy-N.bps \
//!     [--settings fcpa6,wide-t] [--deals N] [--threads T] [--seed S] [--cost lab|real]
//!     [--a6 on|off] [--load read|map] [--out FILE]
//! ```
//!
//! With `--cost real` every bucket after the flop is looked up as a real table does it (the
//! abstraction crate's hand index for the street, then a read from a table of one byte per
//! canonical hand, 1.3M on the flop, 14M on the turn and 123M on the river, filled at
//! random) on top of the lab's own bucket, which stays the answer, so the play is the same
//! bit for bit and only the time changes. It also counts the lookups.

use std::path::PathBuf;
use std::sync::atomic::{AtomicU64, Ordering};
use std::sync::Arc;
use std::time::Instant;

use abstract_game::{Bucketer, Card, Street};
use abstraction::isomorphism::HandIndexer;
use arena::MatchConfig;
use blueprint::Load;
use lbr6::lab::{open_with, Category};
use lbr6::{run, Lbr6Config, Lbr6Match, Lbr6Setup, Opponent, Shared};
use serde_json::json;

/// The lab's buckets, with the work of a real table's lookup done beside them.
#[derive(Clone)]
struct RealCost {
    tables: Arc<Vec<(HandIndexer, Vec<u8>)>>,
    lookups: Arc<[AtomicU64; 4]>,
}

impl RealCost {
    fn new() -> RealCost {
        let mut tables = Vec::new();
        let mut x = 0x9E37_79B9_7F4A_7C15u64;
        for board in [3u8, 4, 5] {
            let indexer = HandIndexer::new(&[2, board]);
            let mut table = vec![0u8; indexer.size() as usize];
            for b in table.iter_mut() {
                x ^= x << 13;
                x ^= x >> 7;
                x ^= x << 17;
                *b = (x % 200) as u8;
            }
            tables.push((indexer, table));
        }
        RealCost {
            tables: Arc::new(tables),
            lookups: Arc::new(Default::default()),
        }
    }
}

impl Bucketer for RealCost {
    fn num_buckets(&self, street: Street) -> u64 {
        Category.num_buckets(street)
    }

    fn bucket(&self, hole: [Card; 2], board: &[Card]) -> u64 {
        self.lookups[board.len().saturating_sub(2).min(3)].fetch_add(1, Ordering::Relaxed);
        let lab = Category.bucket(hole, board);
        if board.is_empty() {
            return lab;
        }
        let (indexer, table) = &self.tables[board.len() - 3];
        let mut cards = [0u8; 7];
        cards[..2].copy_from_slice(&hole);
        cards[2..2 + board.len()].copy_from_slice(board);
        let real = table[indexer.index(&cards[..2 + board.len()]) as usize];
        // Keep the read: the table's answer is computed and dropped, the lab's is kept.
        std::hint::black_box(real);
        lab
    }
}

fn main() {
    let mut file: Option<PathBuf> = None;
    let mut settings = "fcpa6,wide-t".to_string();
    let mut deals = 500u64;
    let mut threads = 1usize;
    let mut seed = 1u64;
    let mut cost = "lab".to_string();
    let mut a6 = true;
    let mut load = Load::Map;
    let mut out: Option<PathBuf> = None;
    let mut args = std::env::args().skip(1);
    while let Some(flag) = args.next() {
        let value = args
            .next()
            .unwrap_or_else(|| panic!("{flag} needs a value"));
        match flag.as_str() {
            "--file" => file = Some(value.into()),
            "--settings" => settings = value,
            "--deals" => deals = value.parse().expect("a number"),
            "--threads" => threads = value.parse().expect("a number"),
            "--seed" => seed = value.parse().expect("a number"),
            "--cost" => cost = value,
            "--a6" => a6 = value == "on",
            "--load" => load = Load::named(&value).expect("read or map"),
            "--out" => out = Some(value.into()),
            _ => panic!("unknown flag {flag}"),
        }
    }
    let file = file.expect("--file");
    let started = Instant::now();
    let (strategy, counter): (Shared, Option<RealCost>) = match cost.as_str() {
        "lab" => (Arc::new(open_with(&file, load, Category).unwrap()), None),
        "real" => {
            let bucketer = RealCost::new();
            (
                Arc::new(open_with(&file, load, bucketer.clone()).unwrap()),
                Some(bucketer),
            )
        }
        _ => panic!("--cost lab or real"),
    };
    let setup_seconds = started.elapsed().as_secs_f64();

    // The cost of one lookup, each street, on random hands.
    let mut per_lookup = Vec::new();
    if let Some(b) = &counter {
        let mut x = 12345u64;
        for board_len in [3usize, 4, 5] {
            let n = 2_000_000;
            let mut hands = Vec::with_capacity(1000);
            while hands.len() < 1000 {
                x = x
                    .wrapping_mul(6364136223846793005)
                    .wrapping_add(1442695040888963407);
                let mut cards = Vec::new();
                let mut y = x;
                while cards.len() < 2 + board_len {
                    let c = (y % 52) as u8;
                    y = y / 52 + (y >> 40).wrapping_mul(7919);
                    if !cards.contains(&c) {
                        cards.push(c);
                    }
                    if y == 0 {
                        y = x ^ 0xABCDEF;
                    }
                }
                hands.push(cards);
            }
            for (name, real) in [("lab", false), ("real", true)] {
                let t = Instant::now();
                let mut sum = 0u64;
                for k in 0..n {
                    let c = &hands[k % hands.len()];
                    let hole = [c[0], c[1]];
                    sum += if real {
                        b.bucket(hole, &c[2..])
                    } else {
                        Category.bucket(hole, &c[2..])
                    };
                }
                std::hint::black_box(sum);
                per_lookup.push(json!({"board": board_len, "bucketer": name,
                    "ns": t.elapsed().as_secs_f64() * 1e9 / n as f64}));
            }
        }
        for l in b.lookups.iter() {
            l.store(0, Ordering::Relaxed);
        }
    }

    let mut results = Vec::new();
    for name in settings.split(',') {
        let config = Lbr6Config::named(name).unwrap_or_else(|| panic!("settings {name}"));
        let play = config.plays().then(|| Arc::clone(&strategy));
        let setup = Lbr6Setup::new(config, vec![Arc::clone(&strategy)], play);
        let mut arena = MatchConfig::new(&[0; 6], deals, seed);
        arena.threads = threads;
        let opponents = vec![Opponent::new(
            file.display().to_string(),
            Arc::clone(&strategy),
        )];
        if let Some(b) = &counter {
            for l in b.lookups.iter() {
                l.store(0, Ordering::Relaxed);
            }
        }
        let (report, _, _) = run(
            &setup,
            &opponents,
            None,
            &Lbr6Match {
                arena,
                a6,
                by_line: false,
            },
        )
        .unwrap();
        let lookups: Option<Vec<f64>> = counter.as_ref().map(|b| {
            b.lookups
                .iter()
                .map(|l| l.load(Ordering::Relaxed) as f64 / report.hands as f64)
                .collect()
        });
        println!("{} [{cost}]", report.summary());
        results.push(json!({
            "settings": name, "cost": cost, "deals": deals, "hands": report.hands,
            "threads": report.threads, "seconds": report.seconds,
            "hands_per_second_per_thread": report.hands_per_second_per_thread,
            "lookups_per_hand_by_board_len_0_3_4_5": lookups,
            "stats": report.stats,
            "all_in_equity": report.all_in_equity, "a6": report.a6,
            "by_players_at_flop": report.by_players_at_flop,
        }));
    }
    let all = json!({"file": file, "cost": cost, "load": format!("{load:?}"),
        "setup_seconds": setup_seconds, "per_lookup": per_lookup, "results": results,
        "peak_resident_bytes": blueprint::peak_resident_bytes()});
    let text = serde_json::to_string_pretty(&all).unwrap();
    match out {
        Some(path) => std::fs::write(path, text + "\n").unwrap(),
        None => println!("{text}"),
    }
}
