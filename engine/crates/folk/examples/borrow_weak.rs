//! The versions of `docs/research/runs/outside_bot/WHERE.md` among weaker players: one seat, everybody on the same cards against the same
//! five people. One JSON line a table of 300 hands.
//!
//! ```text
//! borrow_weak --ours FILE.bps --tables DIR --other plcp:FILE?tables=DIR --versions "none;all;river" \
//!     --at formula|amateur|learned|folk --players SEED --seed N --sessions N [--first 0] [--threads 4]
//! ```
//!
//! `--players` is the people's own seed: the exam's kinds on a tuning seed only, the folk's open people only. `--seed` deals the
//! cards. Versions as `borrow_lead` takes them (`engine/crates/search/examples`).

use std::path::Path;
use std::sync::Arc;

use arena::{play_sessions, Agent, SessionConfig};
use blueprint::{Load, ReadRules, TableBlueprint};
use search::borrow::{agent, Borrow, Kind};
use serde_json::json;

fn main() -> Result<(), String> {
    let flags = blueprint::table_match::parse_flags(&std::env::args().skip(1).collect::<Vec<_>>())?;
    let get = |k: &str| flags.get(k).cloned().ok_or_else(|| format!("--{k} is needed"));
    let num = |k: &str, d: Option<u64>| match flags.get(k) {
        Some(v) => v.parse::<u64>().map_err(|_| format!("--{k} {v}: a number")),
        None => d.ok_or_else(|| format!("--{k} is needed")),
    };
    let (at, players) = (get("at")?, num("players", None)?);
    let kind = exam::Kind::named(&at);
    match (kind, at.as_str()) {
        (Some(_), _) if !matches!(exam::Range::of(players), Ok(exam::Range::Tuning)) => {
            return Err(format!("--players {players}: the exam's kinds on a tuning seed only"))
        }
        (Some(_), _) | (None, "folk") => {}
        _ => return Err(format!("--at {at}: formula, amateur, learned or folk")),
    }
    // Refuses the sealed people.
    folk_or(kind, players, 0)?;
    let file = TableBlueprint::open(Path::new(&get("ours")?), Some(Path::new(&get("tables")?)), Load::Map).map_err(|e| e.to_string())?;
    let ours = Arc::new(file.with_read_rules(ReadRules::parse("never-all-in+near-all-in")?));
    let menus = Arc::new(ours.game().menus().clone());
    let other = search::agents::strategy(&get("other")?)?.strategy;
    let names = get("versions")?;
    let mut seats = Vec::new();
    for version in names.split(';') {
        let (kind, sizes) = version.strip_suffix("@sizes").map_or((version, false), |k| (k, true));
        let borrow = Arc::new(Borrow::new(ours.clone(), other.clone(), menus.clone(), Kind::parse(kind)?, sizes));
        seats.push((version, borrow));
    }
    let arms: Vec<Agent> = seats.iter().map(|(name, b)| agent(name, b.clone())).collect();
    let (first, sessions) = (num("first", Some(0))?, num("sessions", None)?);
    let config = SessionConfig { first, threads: num("threads", Some(4))? as usize, ..SessionConfig::new(num("seed", None)?, sessions) };
    let table = |s: u64| folk_or(kind, players, s).expect("the seed was checked");
    let rows = play_sessions(&config, &arms, &table, &|_| {}).map_err(|e| e.to_string())?;
    let counts: Vec<[u64; 2]> = seats.iter().map(|(_, b)| b.counts()).collect();
    println!("{}", json!({"at": at, "versions": names, "players": players, "seed": config.seed, "decisions_and_borrowed": counts}));
    for r in rows {
        println!("{}", json!({"session": r.session, "bb100": r.bb_per_100, "illegal": r.illegal.iter().sum::<u64>()}));
    }
    Ok(())
}

/// Table `number` of the exam's kind, or of the folk.
fn folk_or(kind: Option<exam::Kind>, players: u64, number: u64) -> Result<Vec<Agent>, String> {
    match kind {
        Some(kind) => exam::table(kind, players, number),
        None => folk::table(players, number),
    }
}
