//! What a bot that thinks wins more than its plain file, by its forks (`exam::forks`): a JSON line for every table number.
//!
//! ```text
//! forks --plain NAME --arms NAME[,NAME...] --table formula|amateur|learned|strong:NAME|strong:same|lone:NAME|lone:same --seed N
//!       [--players SEED] [--first 0] [--count 1] [--hands 300] [--pairs 200] [--whole-from BB] [--threads 4]
//! ```
//!
//! An arm's name may begin with `one-hand:` for a searcher that thinks about its own hand alone (`mfocus=on`). `--players`: whose
//! weak tables (a tuning seed of the exam's). Read with `docs/research/runs/exam/thinker/read.py`.

use std::collections::HashMap;
use std::sync::Arc;
use std::time::Instant;

use exam::forks::{Arm, Five, Job, Shared, Sums};
use exam::Kind;
use rayon::prelude::*;
use serde_json::json;

fn main() -> Result<(), String> {
    let words: Vec<String> = std::env::args().skip(1).collect();
    let args: HashMap<&str, &str> = words.chunks(2).map(|x| (x[0].as_str(), x.get(1).map_or("", |v| v.as_str()))).collect();
    let need = |key: &str| args.get(key).copied().ok_or(format!("{key} is missing"));
    let number = |key: &str, usual: f64| args.get(key).map_or(Ok(usual), |x| x.parse::<f64>().map_err(|_| format!("{key}: a number")));
    let open = |name: &str| -> Result<Shared, String> { Ok(search::agents::strategy(name)?.strategy) };
    let plain = open(need("--plain")?)?;
    let names: Vec<&str> = need("--arms")?.split(',').collect();
    let mut arms = vec![];
    for name in &names {
        let (one_hand, name) = name.strip_prefix("one-hand:").map_or((false, *name), |x| (true, x));
        let plays = if name == "same" { Arc::clone(&plain) } else { open(name)? };
        arms.push(Arm { plays, one_hand });
    }
    let table = need("--table")?;
    let lone = table.starts_with("lone:");
    let five = match table.strip_prefix("strong:").or(table.strip_prefix("lone:")) {
        Some("same") => Five::Strong(Arc::clone(&plain)),
        Some(name) => Five::Strong(open(name)?),
        None => Five::Weak(Kind::named(table).ok_or(format!("no kind is called {table}"))?),
    };
    let seed = number("--seed", -1.0)?;
    if seed < 0.0 {
        return Err("--seed is missing".into());
    }
    let job = Job {
        plain,
        arms,
        five,
        lone,
        players: number("--players", 1_316_601.0)? as u64,
        seed: seed as u64,
        hands: number("--hands", 300.0)? as u64,
        pairs: number("--pairs", 200.0)? as usize,
        same_before_flop: true,
        whole_from: number("--whole-from", 0.0)?,
        last_way: false,
        pile: None,
    };
    let (first, count) = (number("--first", 0.0)? as u64, number("--count", 1.0)? as u64);
    let pool = rayon::ThreadPoolBuilder::new().num_threads(number("--threads", 4.0)? as usize).build().map_err(|e| e.to_string())?;
    let short = |x: f64| (x * 100.0).round() / 100.0;
    let arm = |s: &Sums| {
        json!({
            "chips": short(s.chips), "ways": s.ways.map(short), "noise": s.noise.map(|x| x.round()), "streets": s.streets.map(short),
            "decisions": s.decisions, "forks": s.forks, "thinking": short(s.thinking), "pricing": short(s.pricing),
        })
    };
    pool.install(|| {
        (first..first + count).collect::<Vec<u64>>().into_par_iter().with_max_len(1).try_for_each(|n| {
            let from = Instant::now();
            let row = job.row(n)?;
            println!("{}", json!({"number": n, "hands": row.hands, "seconds": short(from.elapsed().as_secs_f64()), "arms": row.arms.iter().map(arm).collect::<Vec<_>>()}));
            Ok(())
        })
    })
}
