//! What a bot that thinks wins more than its plain file, by its forks (`exam::forks`): a JSON line for every table number.
//!
//! ```text
//! forks --plain NAME --arms NAME[,NAME...] --seed N
//!       --table formula|amateur|learned|strong:NAME|strong:same|lone:NAME|lone:same|fcpa6|wide-t
//!       [--players SEED] [--first 0] [--count 1] [--hands 300] [--pairs 200]
//!       [--ways dealt,own,all] [--whole-from BB] [--threads 4] [--each no]
//! ```
//!
//! An arm's name may begin with `one-hand:` for a searcher that thinks about its own hand alone (`mfocus=on`), or with `free:` for a
//! bot that doesn't play as the file before the flop. `player:` seats any agent, also one that can't say its chances. `same` is the file itself. A `council:` keeps its notes for the hands of one table
//! number, and with `salt=N` it says its chances for every hand it could hold, by the notes it had when the hand began. `both:COUNCIL|SEARCHER` is the
//! council, and the searcher where the council would play as the file. `--whole-from`: a hand with less in the pot at the flop is looked at less often
//! and counts more. `--each no` leaves the single hands out, for long rows. `--players`: whose weak tables (a tuning seed of the exam's). Read with
//! `docs/research/runs/exam/thinker/read.py`.

use std::collections::HashMap;
use std::sync::Arc;
use std::time::Instant;

use exam::forks::{Acts, Arm, Five, Hands, Job, Plays, Remembers, Shared, Sums};
use exam::minds::{Both, Noted, Under};
use exam::Kind;
use lbr6::Lbr6Config;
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
    // The attackers ask about every hand and know nobody's notes, and the council is a stranger to them: it has no notes either.
    let table = need("--table")?;
    let stranger = matches!(table, "fcpa6" | "wide-t");
    for name in &names {
        let (council, searcher) = name.strip_prefix("both:").and_then(|x| x.split_once('|')).map_or((*name, None), |x| (x.0, Some(x.1)));
        if council.starts_with("council:") {
            let searcher = searcher.map(open).transpose()?;
            if stranger {
                let council = open(council)?;
                let plays = searcher.map_or(Arc::clone(&council), |s| Arc::new(Under::new(council, Arc::clone(&plain), s)));
                arms.push(Arm { plays: Plays::Every(plays), same_before_flop: false });
                continue;
            }
            // Read as a strategy it would know nobody here either. In a chair it keeps its notes.
            let (council, file) = (search::agents::council_named(council, 0).ok_or("a council")??, Arc::clone(&plain));
            let new = move || match &searcher {
                Some(s) => Box::new(Both::new(Arc::clone(&council), Arc::clone(&file), Arc::clone(s))) as Box<dyn Remembers>,
                None => Box::new(Noted::new(Arc::clone(&council))),
            };
            arms.push(Arm { plays: Plays::Remembers(Arc::new(new)), same_before_flop: false });
            continue;
        }
        if let Some(name) = name.strip_prefix("player:") {
            let agent = search::agents::agent(name, 0, &nlhe::Rake::NONE)?;
            let new = move || Box::new(Acts(agent.player())) as Box<dyn Remembers>;
            arms.push(Arm { plays: Plays::Remembers(Arc::new(new)), same_before_flop: false });
            continue;
        }
        let (free, name) = name.strip_prefix("free:").map_or((false, *name), |x| (true, x));
        let (one, name) = name.strip_prefix("one-hand:").map_or((false, name), |x| (true, x));
        let plays = if name == "same" { Arc::clone(&plain) } else { open(name)? };
        arms.push(Arm { plays: if one { Plays::One(plays) } else { Plays::Every(plays) }, same_before_flop: !free });
    }
    let attacker = match table {
        "fcpa6" => Some(Lbr6Config::fcpa6()),
        "wide-t" => Some(Lbr6Config::wide()),
        _ => None,
    };
    let lone = table.starts_with("lone:") || attacker.is_some();
    let five = match table.strip_prefix("strong:").or(table.strip_prefix("lone:")) {
        _ if attacker.is_some() => Five::Attacker(Arc::new(attacker.expect("he is"))),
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
        ways: (0..3).filter(|&w| args.get("--ways").is_none_or(|x| x.split(',').any(|y| y == ["dealt", "own", "all"][w]))).map(|w| Hands::WAYS[w]).collect(),
        whole_from: number("--whole-from", 0.0)?,
    };
    let (first, count) = (number("--first", 0.0)? as u64, number("--count", 1.0)? as u64);
    let pool = rayon::ThreadPoolBuilder::new().num_threads(number("--threads", 4.0)? as usize).build().map_err(|e| e.to_string())?;
    let short = |x: f64| (x * 100.0).round() / 100.0;
    let single = args.get("--each") != Some(&"no");
    let arm = |s: &Sums| {
        json!({
            "chips": short(s.chips), "ways": s.ways.map(short), "noise": s.noise.map(|x| x.round()), "streets": s.streets.map(short),
            "decisions": s.decisions, "forks": s.forks, "odd": s.odd, "thinking": short(s.thinking), "pricing": short(s.pricing),
        })
    };
    pool.install(|| {
        (first..first + count).collect::<Vec<u64>>().into_par_iter().with_max_len(1).try_for_each(|n| {
            let from = Instant::now();
            let row = job.row(n)?;
            let arms: Vec<_> = row.arms.iter().map(arm).collect();
            let each: Vec<Vec<_>> = row.each.iter().filter(|_| single).map(|x| x.iter().map(|h| h.map(short)).collect()).collect();
            println!("{}", json!({"number": n, "hands": row.hands, "seconds": short(from.elapsed().as_secs_f64()), "arms": arms, "each": each}));
            Ok::<(), String>(())
        })
    })?;
    // Leaf values on the spot: the ends whose betting the file can't follow are checked down.
    let [ends, lost] = search::live::worked();
    if ends > 0 {
        eprintln!("leaves worked out on the spot: {ends}, checked down because the file can't follow: {lost}");
    }
    Ok(())
}
