//! `seats`, and what the house would take from each bot's pots: the same tables, played without a rake, with the rake counted beside them.
//!
//! ```text
//! rake --agent NAME[,NAME...] --seed N [--sessions 200] [--first 0] [--hands 300] [--threads 0] [--others NAME]
//! ```
//!
//! One JSON line a session, `{"session", "bb_per_100": [one for each agent], "rake": [...], "illegal": [...]}`, in the order of the sessions. All agents
//! have the same seat, cards and people. A council's name may hold the words of a trial (`agree=off`, `council::agent::Trial::split`).
//! Without one it is opened by its name, as everywhere. These are the tables of `docs/research/runs/council/folk/on_b/lab.diff`, to the last digit.
//!
//! **Only the tuning people.** The sealed ones have no way in here.

use std::sync::{Arc, Mutex};

use arena::{mix, play_sessions, Agent, SessionConfig, SessionSeen};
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
            [key, value] if ["--agent", "--seed", "--sessions", "--first", "--hands", "--threads", "--others"].contains(&key.as_str()) => got.insert(key.as_str(), value.as_str()),
            _ => return Err(format!("{}: not one of --agent, --seed, --sessions, --first, --hands, --threads, --others with a value", pair[0])),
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
    // `--others NAME`: five of that bot sit there instead of the people.
    let others = got.get("--others").map(|n| seat(n)).transpose()?;
    let table = |s: u64| match &others {
        Some(bot) => vec![bot.clone(); 5],
        None => folk::table(seed, s).expect("the seed was checked"),
    };
    // Nobody at the table knows of the rake, so the play is the same with it and without, to the last chip: it is only counted.
    let house = format::Rake::K1.at(config.big_blind).map_err(|e| e.to_string())?;
    let paid = Mutex::new(vec![vec![0i64; arms.len()]; config.sessions as usize]);
    let count = |s: SessionSeen<'_>| {
        let seat = s.ids.iter().position(|&id| id == 0).expect("the bot sits somewhere");
        let after = s.hand.state.raked_payouts(&arena::EvalRanker, &house).expect("the hand is over");
        paid.lock().expect("no panics")[(s.session - config.first) as usize][s.arm] += s.hand.payouts[seat] - after[seat];
    };
    let rows = play_sessions(&config, &arms, &table, &count).map_err(|e| e.to_string())?;
    let paid = paid.into_inner().expect("no panics");
    for (s, r) in rows.iter().enumerate() {
        println!("{}", json!({"session": config.first + s as u64, "bb_per_100": r.bb_per_100, "rake": paid[s].iter().map(|&x| 100.0 * x as f64 / config.big_blind as f64 / config.hands as f64).collect::<Vec<_>>(), "illegal": r.illegal}));
    }
    Ok(())
}
