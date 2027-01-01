//! Whole evenings in plain chips: any bots by their names, one after the other in the same chair, with the same cards, people and dice.
//!
//! ```text
//! evenings --agent NAME[,NAME...] --table folk|gut|formula|amateur|learned --players N [--seed N] [--first 0] [--sessions 1] [--hands 300] [--threads 4]
//! ```
//!
//! One JSON line an evening, in order: `{"session", "bb_per_100": [one for each bot], "illegal": [...]}`. `--players`: a seed of the people (a tuning seed of the exam's or the folk's, any of
//! `gut`'s). `--seed`: the cards' seed; without it, that of `folk/examples/seats.rs` for the same people, so that a row stands beside the older rows of other bots to the digit.
//!
//! **Only the people to try things on.** The judging and the sealed ones have no way in here.

use arena::{mix, play_sessions, Agent, SessionConfig};
use exam::Kind;
use serde_json::json;

fn main() -> Result<(), String> {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let mut got = std::collections::HashMap::new();
    for pair in args.chunks(2) {
        match pair {
            [key, value] if ["--agent", "--table", "--players", "--seed", "--sessions", "--first", "--hands", "--threads"].contains(&key.as_str()) => got.insert(key.as_str(), value.as_str()),
            _ => return Err(format!("{}: not one of --agent, --table, --players, --seed, --sessions, --first, --hands, --threads with a value", pair[0])),
        };
    }
    let number = |key: &str, usual: Option<u64>| match got.get(key) {
        Some(x) => x.parse::<u64>().map_err(|_| format!("{key} {x} is not a number")),
        None => usual.ok_or(format!("{key} is missing")),
    };
    let (kind, players) = (*got.get("--table").ok_or("--table is missing")?, number("--players", None)?);
    let open = match kind {
        "folk" => folk::Range::of(players)? == folk::Range::Tuning,
        "gut" => true,
        _ => exam::Range::of(players)? == exam::Range::Tuning,
    };
    if !open {
        return Err(format!("{players}: these people are for judging or sealed, and this program never plays them"));
    }
    let table = |s: u64| -> Result<Vec<Agent>, String> {
        match kind {
            "folk" => folk::table(players, s),
            "gut" => Ok(gut::tables::table(players, s)),
            _ => exam::tables::table(Kind::named(kind).ok_or(format!("no kind is called {kind}"))?, players, s),
        }
    };
    let config = SessionConfig {
        first: number("--first", Some(0))?,
        hands: number("--hands", Some(300))? as u32,
        threads: number("--threads", Some(4))? as usize,
        ..SessionConfig::new(number("--seed", Some(mix(players, 7)))?, number("--sessions", Some(1))?)
    };
    table(config.first)?;
    let bots = got.get("--agent").ok_or("--agent is missing")?.split(',').map(|name| search::agents::agent(name, 0, &nlhe::Rake::NONE)).collect::<Result<Vec<_>, _>>()?;
    let rows = play_sessions(&config, &bots, &|s| table(s).expect("the people were checked"), &|_| {}).map_err(|e| e.to_string())?;
    for (s, r) in rows.iter().enumerate() {
        println!("{}", json!({"session": config.first + s as u64, "bb_per_100": r.bb_per_100, "illegal": r.illegal}));
    }
    Ok(())
}
