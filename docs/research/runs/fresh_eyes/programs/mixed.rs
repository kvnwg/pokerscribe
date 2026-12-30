//! What a council wins at a table where only some of the five others are weak (../README.md, part 3). Copied into
//! `engine/crates/folk/examples/` for the run by `mixed.sh`; it changes nothing there.
//!
//!     mixed --agent NAME[,NAME...] --strong NAME --weak N --seed N [--sessions 200] [--first 0] [--hands 300] [--threads 0]
//!
//! As `seats`, but only N of the five are people of the folk (tuning seeds only); the others are copies of the strong bot.
//! The weak seats move by one place from one table to the next, so nobody always sits behind them. One JSON line a session.
use arena::{mix, play_sessions, Agent, SessionConfig};
use council::agent::{Named, Trial, PREFIX};
use folk::Range;
use serde_json::json;
use std::sync::Arc;

fn seat(name: &str) -> Result<Agent, String> {
    if let Some((file, words)) = name.strip_prefix(PREFIX).and_then(|rest| rest.split_once('?')) {
        let (trial, options) = Trial::split(words)?;
        if trial != Trial::default() {
            let council = Named::parse(&format!("{file}?{options}"))?.open()?.on_trial(trial);
            return Ok(council::agent::agent(name, Arc::new(council)));
        }
    }
    search::agents::agent(name, 0, &nlhe::Rake::NONE)
}

/// Which of the five seats are weak at table `s`: N of them, spread out, one place further at every table.
fn weak(n: usize, s: u64) -> [bool; 5] {
    const ORDER: [usize; 5] = [0, 2, 4, 1, 3];
    let mut out = [false; 5];
    ORDER[..n].iter().for_each(|x| out[(x + s as usize) % 5] = true);
    out
}

fn main() -> Result<(), String> {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let got: std::collections::HashMap<&str, &str> = args.chunks(2).map(|p| (p[0].as_str(), p[1].as_str())).collect();
    let number = |key: &str, usual: u64| got.get(key).map_or(Ok(usual), |x| x.parse::<u64>().map_err(|_| format!("{key} {x}")));
    let (seed, n) = (number("--seed", 0)?, number("--weak", 5)? as usize);
    if Range::of(seed)? != Range::Tuning || n > 5 {
        return Err("a tuning seed, and at most five weak players".into());
    }
    let arms = got["--agent"].split(',').map(seat).collect::<Result<Vec<_>, _>>()?;
    let strong = seat(got["--strong"])?;
    let config = SessionConfig {
        first: number("--first", 0)?,
        hands: number("--hands", 300)? as u32,
        threads: number("--threads", 0)? as usize,
        ..SessionConfig::new(mix(seed, 7), number("--sessions", 200)?)
    };
    let table = |s: u64| -> Vec<Agent> {
        let (five, w) = (folk::table(seed, s).expect("the seed was checked"), weak(n, s));
        five.into_iter().enumerate().map(|(i, x)| if w[i] { x } else { strong.clone() }).collect()
    };
    let rows = play_sessions(&config, &arms, &table, &|_| {}).map_err(|e| e.to_string())?;
    for (s, r) in rows.iter().enumerate() {
        println!("{}", json!({"weak": n, "session": config.first + s as u64, "bb_per_100": r.bb_per_100, "illegal": r.illegal}));
    }
    Ok(())
}
