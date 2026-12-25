//! `folk play` with every session's figures, for bots that are compared session by session across machines, and for a council on trial.
//!
//! ```text
//! seats --agent NAME[,NAME...] --seed N [--sessions 200] [--first 0] [--hands 300] [--threads 0]
//! ```
//!
//! One JSON line a session, `{"session", "bb_per_100": [one for each agent], "illegal": [...]}`, in the order of the sessions. All agents
//! have the same seat, cards and people. A council's name may hold the words of a trial (`agree=off`, `council::agent::Trial::split`).
//! Without one it is opened by its name, as everywhere. These are the tables of `docs/research/runs/council/folk/on_b/lab.diff`, to the last digit.
//!
//! **Only the tuning people.** The sealed ones have no way in here.

use std::sync::Arc;

use arena::{mix, play_sessions, Agent, SessionConfig};
use council::agent::{Named, Trial, PREFIX};
use folk::Range;
use serde_json::json;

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

fn main() -> Result<(), String> {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let mut got = std::collections::HashMap::new();
    for pair in args.chunks(2) {
        match pair {
            [key, value] if ["--agent", "--seed", "--sessions", "--first", "--hands", "--threads"].contains(&key.as_str()) => got.insert(key.as_str(), value.as_str()),
            _ => return Err(format!("{}: not one of --agent, --seed, --sessions, --first, --hands, --threads with a value", pair[0])),
        };
    }
    let number = |key: &str, usual: Option<u64>| match got.get(key) {
        Some(x) => x.parse::<u64>().map_err(|_| format!("{key} {x} is not a number")),
        None => usual.ok_or(format!("{key} is missing")),
    };
    let seed = number("--seed", None)?;
    if Range::of(seed)? != Range::Tuning {
        return Err(format!("{seed}: these people are sealed, and this program never plays them"));
    }
    let arms = got.get("--agent").ok_or("--agent is missing")?.split(',').map(seat).collect::<Result<Vec<_>, _>>()?;
    let config = SessionConfig {
        first: number("--first", Some(0))?,
        hands: number("--hands", Some(300))? as u32,
        threads: number("--threads", Some(0))? as usize,
        ..SessionConfig::new(mix(seed, 7), number("--sessions", Some(200))?)
    };
    let table = |s: u64| folk::table(seed, s).expect("the seed was checked");
    let rows = play_sessions(&config, &arms, &table, &|_| {}).map_err(|e| e.to_string())?;
    for (s, r) in rows.iter().enumerate() {
        println!("{}", json!({"session": config.first + s as u64, "bb_per_100": r.bb_per_100, "illegal": r.illegal}));
    }
    Ok(())
}
