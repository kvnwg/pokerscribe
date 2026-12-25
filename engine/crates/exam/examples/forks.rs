//! A file against searchers on it, by forks: `exam::forks` for some table numbers, a JSON line each.
//!
//! ```text
//! forks --file NAME --arms NAME[,NAME...] --table TABLE --seed S --first F --count N --hands H --times T/R/P --threads T [--whole 1]
//! ```
//!
//! NAME: a strategy's name (`blueprint:FILE?...`, `search6:FILE?...`), and `passive:NAME` for somebody who gives up in every pot of two,
//! which only checks the program. The file itself is always the first arm. TABLE: `strong:NAME`, `strong:same`, or a weak kind and
//! the seed of its players, `learned:1316700`. T/R/P: turn cards at a fork, river cards each, pairs of hands each. With
//! `--whole 1` every hand is played whole instead, the plain way. Read with `docs/research/runs/search_road/programs/forks_read.py`.

use std::collections::HashMap;
use std::sync::Arc;
use std::time::Instant;

use exam::forks::{Job, Passive, Times};
use exam::truth::{Five, Shared};
use exam::Kind;
use rayon::prelude::*;
use serde_json::json;

fn main() -> Result<(), String> {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let o: HashMap<&str, &str> = args.chunks_exact(2).map(|p| (p[0].trim_start_matches("--"), p[1].as_str())).collect();
    let get = |k: &str| o.get(k).copied().ok_or(format!("--{k} is missing"));
    let number = |k: &str| -> Result<u64, String> { get(k)?.parse().map_err(|_| format!("--{k}: not a number")) };
    let open = |name: &str| -> Result<Shared, String> {
        Ok(match name.strip_prefix("passive:") {
            Some(name) => Arc::new(Passive(search::agents::strategy(name)?.strategy)),
            None => search::agents::strategy(name)?.strategy,
        })
    };
    let file = open(get("file")?)?;
    let mut arms = vec![Arc::clone(&file)];
    for name in get("arms")?.split(',') {
        arms.push(open(name)?);
    }
    let at = get("table")?;
    let (kind, rest) = at.split_once(':').ok_or("--table strong:NAME or KIND:SEED")?;
    let (five, players) = match (kind, rest) {
        ("strong", "same") => (Five::Strong(Arc::clone(&file)), 0),
        ("strong", name) => (Five::Strong(open(name)?), 0),
        _ => (Five::Weak(Kind::named(kind).ok_or(format!("no kind is called {kind}"))?), rest.parse().map_err(|_| "KIND:SEED: not a number")?),
    };
    let times: Vec<usize> = get("times")?.split('/').filter_map(|x| x.parse().ok()).collect();
    let [turns, rivers, pairs] = times[..] else { return Err("--times T/R/P".into()) };
    let times = Times { turns, rivers, pairs };
    let job = Job { file, arms, five, players, seed: number("seed")?, hands: number("hands")?, draws: 64, times };
    let (first, count) = (number("first")?, number("count")?);
    let whole = o.contains_key("whole");
    let short = |x: f64| (x * 100.0).round() / 100.0;
    let pool = rayon::ThreadPoolBuilder::new().num_threads(number("threads")? as usize).build().map_err(|e| e.to_string())?;
    pool.install(|| {
        (first..first + count).collect::<Vec<u64>>().into_par_iter().with_max_len(1).try_for_each(|n| {
            let t0 = Instant::now();
            if whole {
                let hands = job.whole(n)?;
                let sums = |a: usize| {
                    let d = hands.iter().map(|h| h[a] - h[0]);
                    d.fold((0.0, 0.0), |(s, q), x| (s + x, q + x * x))
                };
                let arms: Vec<_> = (0..job.arms.len()).map(sums).collect();
                println!("{}", json!({"number": n, "hands": job.hands, "whole": arms, "seconds": t0.elapsed().as_secs_f64()}));
                return Ok(());
            }
            let row = job.row(n)?;
            let fork = |f: &exam::forks::Fork| {
                json!({"deal": f.deal, "street": f.street.board_len(), "pot": f.pot, "plays": f.plays,
                    "won": f.won.iter().map(|&x| short(x)).collect::<Vec<_>>(), "spread": f.spread.iter().map(|&x| x.round()).collect::<Vec<_>>()})
            };
            let line = json!({"number": n, "hands": row.hands, "alone": row.alone, "seconds": t0.elapsed().as_secs_f64(),
                "forks": row.forks.iter().map(fork).collect::<Vec<_>>()});
            println!("{line}");
            Ok(())
        })
    })
}
