//! Real strong players through our eyes (`exam::recorded`, `docs/research/runs/real_strong/README.md`).
//!
//! ```text
//! real_strong look --hands FILE [--over NAME] [--council NAME] [--foresee NAME[,NAME...]] [--chairs all|0] [--mixes posterior,posterior+0.2]
//!       [--threads 4] [--done FILE]                                                          a JSON line for every session of the file of hands
//! real_strong deal --file NAME --table same|strong:NAME|strays:SHARE:NAME|formula|amateur|learned --lengths N[,N...] --seed N [--players SEED] [--threads 4]
//!                                                                                             the same kind of file from a table of ours
//! ```
//!
//! `strays:0.15:NAME`: strong players who now and then act as if they held any two other cards (`exam::doubt::Strays`).
//!
//! `--over`: a searcher without a blind share, for example `over:streets=river@blueprint:FILE?...`; its reading of the moves is the guess, and the shares of any
//! hand are put in here. `--foresee`: whose chances for every move are held against the moves really made, files and thinking bots (`over:...@NAME`). `--done`: what an earlier run wrote; its
//! sessions aren't looked at again. `deal`: our own file in chair 0 and five others; a new table of weak players for every session, whose lengths are given.

use std::collections::{BTreeMap, HashMap, HashSet};
use std::io::Write;
use std::sync::{Arc, Mutex};

use exam::recorded::{session, Look, Played, SEATS};
use exam::tables::OTHERS;
use exam::Kind;
use rayon::prelude::*;
use search::council_river::Mix;

fn main() -> Result<(), String> {
    let words: Vec<String> = std::env::args().skip(1).collect();
    let (what, rest) = words.split_first().ok_or("look or deal")?;
    let args: HashMap<&str, &str> = rest.chunks(2).map(|x| (x[0].as_str(), x.get(1).map_or("", |v| v.as_str()))).collect();
    let need = |key: &str| args.get(key).copied().ok_or(format!("{key} is missing"));
    let number = |key: &str, usual: Option<u64>| args.get(key).map_or(usual.ok_or(format!("{key} is missing")), |x| x.parse().map_err(|_| format!("{key}: a number")));
    // A thinking bot (`over:...@NAME`) can say its chances too.
    let open = |name: &str| match search::agents::over_reader(name) {
        Some(over) => over.map(|x| x.0 as exam::truth::Shared),
        None => search::agents::strategy(name).map(|x| x.strategy),
    };
    rayon::ThreadPoolBuilder::new().num_threads(number("--threads", Some(4))? as usize).build_global().map_err(|e| e.to_string())?;
    let out = Mutex::new(std::io::stdout());
    let say = |text: &str| {
        let mut out = out.lock().expect("no other thread died");
        writeln!(out, "{text}").and_then(|_| out.flush()).expect("somebody reads this");
    };
    match what.as_str() {
        "look" => {
            let text = std::fs::read_to_string(need("--hands")?).map_err(|e| e.to_string())?;
            let mut sessions: BTreeMap<u64, Vec<Played>> = BTreeMap::new();
            for (k, line) in text.lines().enumerate() {
                let hand = Played::of_line(line).map_err(|e| format!("line {}: {e}", k + 1))?;
                sessions.entry(hand.session).or_default().push(hand);
            }
            sessions.values_mut().for_each(|x| x.sort_by_key(|h| h.place));
            let done: HashSet<u64> = args.get("--done").and_then(|x| std::fs::read_to_string(x).ok()).map_or_else(HashSet::new, |x| {
                x.lines().filter_map(|x| serde_json::from_str::<serde_json::Value>(x).ok()?["session"].as_u64()).collect()
            });
            let council = args.get("--council").map(|name| search::agents::council_named(name, 0).ok_or("--council council:FILE...")?).transpose()?;
            let look = Look {
                over: args.get("--over").map(|name| search::agents::over_reader(name).ok_or("--over over:...@NAME")?.map(|x| x.0)).transpose()?,
                council,
                files: args.get("--foresee").map_or(Ok(vec![]), |x| x.split(',').map(open).collect::<Result<_, _>>())?,
                chairs: if args.get("--chairs").copied().unwrap_or("all") == "all" { (0..SEATS).collect() } else { vec![0] },
                mixes: args.get("--mixes").copied().unwrap_or("posterior,posterior+0.2").split(',').map(Mix::parse).collect::<Result<_, _>>()?,
            };
            let mut todo: Vec<&Vec<Played>> = sessions.iter().filter(|x| !done.contains(x.0)).map(|x| x.1).collect();
            // The long ones first, so that nobody waits for one at the end.
            todo.sort_by_key(|x| std::cmp::Reverse(x.len()));
            todo.par_iter().with_max_len(1).for_each(|hands| say(&look.session(hands).to_string()));
        }
        "deal" => {
            let file = open(need("--file")?)?;
            let (table, seed, players) = (need("--table")?, number("--seed", None)?, number("--players", Some(0))?);
            let lengths: Vec<usize> = need("--lengths")?.split(',').map(|x| x.parse().map_err(|_| "--lengths: numbers")).collect::<Result<_, _>>()?;
            let strong = match table.strip_prefix("strong:") {
                Some(name) => Some(open(name)?),
                None if table == "same" || table.starts_with("strays:") => Some(exam::doubt::strong(table, &file, &open)?),
                None => None,
            };
            let kind = Kind::named(table);
            let all: Vec<Vec<Played>> = lengths.par_iter().with_max_len(1).enumerate().map(|(k, &hands)| {
                let others = match (&strong, kind) {
                    (Some(s), _) => vec![search::play::strategy_agent("strong", Arc::clone(s)); OTHERS],
                    (None, Some(kind)) => exam::table(kind, players, k as u64)?,
                    _ => return Err(format!("{table}: same, strong:NAME, formula, amateur or learned")),
                };
                Ok(session(&file, &others, seed, k as u64, 10_000 * k as u64, hands))
            }).collect::<Result<_, String>>()?;
            all.iter().flatten().for_each(|hand| say(&hand.line()));
        }
        _ => return Err("look or deal".into()),
    }
    Ok(())
}
