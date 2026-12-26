//! How much doubt search should have of its guess of the others' hands, in chips: `exam::doubt` for some table numbers, a JSON line each.
//!
//! ```text
//! doubt OVER_NAME TABLE SEED FIRST COUNT HANDS THREADS RIVERS DRAWS [RARE 0.002] shares TURN/RIVER [TURN/RIVER...]
//! ```
//!
//! OVER_NAME: `over:OPTIONS@NAME`, today's searcher, which plays the flop for all. TABLE: a strategy's name, `same` for the seat's own file, and
//! `strays:SHARE:` before either for players who now and then play as if they held other cards. RIVERS: how many river cards stand for all when a turn is worked out.
//! DRAWS: how many rivers are drawn from a searched turn. TURN/RIVER:
//! blind shares, the first those that the others are held against. Read with `docs/research/runs/real_strong/programs/doubt.py`.

use std::sync::Arc;
use std::time::Instant;

use exam::doubt::{Job, Part, Row, Shared, Shares, Strays};
use rayon::prelude::*;
use serde_json::{json, Value};

fn part(p: &Part) -> Value {
    let short = |x: &f64| (x * 1e4).round() / 1e4;
    let all = |x: &[f64]| x.iter().map(short).collect::<Vec<_>>();
    json!({ "deal": p.deal, "pot": p.pot, "share": short(&p.share), "gains": all(&p.gains), "bits": all(&p.bits), "rare": short(&p.rare), "solves": p.solves })
}

fn main() -> Result<(), String> {
    let mut args: Vec<String> = std::env::args().skip(1).collect();
    let usage = "doubt OVER_NAME TABLE SEED FIRST COUNT HANDS THREADS RIVERS DRAWS [RARE] shares TURN/RIVER...";
    let at = args.iter().position(|a| a == "shares").ok_or(usage)?;
    let pair = |x: &String| -> Option<Shares> { x.split_once('/').and_then(|(a, b)| Some([a.parse().ok()?, b.parse().ok()?])) };
    let shares = args.split_off(at)[1..].iter().map(|x| pair(x).ok_or(format!("{x}: TURN/RIVER, two shares"))).collect::<Result<Vec<_>, String>>()?;
    let [name, table, numbers @ ..] = args.as_slice() else { return Err(usage.into()) };
    let number = |i: usize| numbers.get(i).ok_or(usage.to_string())?.parse::<u64>().map_err(|_| "not a number".to_string());
    let (seed, first, count, hands, threads, rivers, draws) = (number(0)?, number(1)?, number(2)?, number(3)?, number(4)?, number(5)?, number(6)?);
    let rare = numbers.get(7).map_or(Ok(0.002), |x| x.parse().map_err(|_| "RARE is a share"))?;
    if shares.is_empty() || rivers < 3 || draws < 1 {
        return Err(usage.into());
    }
    let (over, _) = search::agents::over_reader(name).ok_or("not a searcher's name")??;
    let (stray, who) = match table.strip_prefix("strays:") {
        Some(rest) => {
            let (share, who) = rest.split_once(':').ok_or("strays:SHARE:TABLE")?;
            (Some(share.parse::<f64>().ok().filter(|x| *x > 0.0 && *x < 1.0).ok_or("strays: a share")?), who)
        }
        None => (None, table.as_str()),
    };
    let mut five: Shared = match who {
        "same" => Arc::clone(over.base()),
        who => search::agents::strategy(who)?.strategy,
    };
    if let Some(share) = stray {
        five = Arc::new(Strays::new(five, share));
    }
    let job = Job { over, shares, five, seed, hands, rivers: rivers as usize, draws: draws as usize, rare };
    let pool = rayon::ThreadPoolBuilder::new().num_threads(threads as usize).build().map_err(|e| e.to_string())?;
    pool.install(|| {
        (first..first + count).collect::<Vec<u64>>().into_par_iter().with_max_len(1).try_for_each(|n| {
            let started = Instant::now();
            let Row { number, hands, turns, rivers } = job.row(n)?;
            let all = |x: &[Part]| x.iter().map(part).collect::<Vec<_>>();
            println!("{}", json!({ "number": number, "hands": hands, "seconds": started.elapsed().as_secs_f64(), "turns": all(&turns), "rivers": all(&rivers) }));
            Ok(())
        })
    })
}
