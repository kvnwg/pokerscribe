//! What a bot that thinks wins more than its plain file, by its forks (`exam::forks`): a JSON line for every table number.
//!
//! ```text
//! forks --plain NAME --arms NAME[,NAME...] --seed N
//!       --table formula|amateur|learned|strong:NAME|strong:same|lone:NAME|lone:same|fcpa6|wide-t|folk:still|folk:tiny
//!       [--his NAME] [--players SEED] [--first 0] [--count 1] [--hands 300] [--pairs 200]
//!       [--ways dealt,own,all] [--whole-from BB] [--threads 4] [--each no]
//!       [--done FILE] [--minutes M]
//! ```
//!
//! The numbers are begun in their order. `--done`: what an earlier run wrote, its numbers aren't played again. `--minutes`: no number is begun
//! after so long; those that have begun are played to their end.
//!
//! An arm's name may begin with `one-hand:` for a searcher that thinks about its own hand alone (`mfocus=on`), or with `free:` for a
//! bot that doesn't play as the file before the flop. `player:` seats any agent, also one that can't say its chances. `same` is the file itself. A `council:` keeps its notes for the hands of one table
//! number, and with `salt=N` it says its chances for every hand it could hold, by the notes it had when the hand began. `both:COUNCIL|SEARCHER` is the
//! council, and the searcher where the council would play as the file. `cut:COUNCIL` is that council with a bad thinker under it: the file without
//! its moves under 10%, the exam's known bad file. `cut2:SHARE:NAME` is NAME without its moves under SHARE after the flop in pots of two alone (`exam::holes`). `trick:RULES:NAME`
//! is NAME with a habit that anybody can have, such as `bet=1bb` (`exam::tricks`). `fair:NAME` folds less to
//! bets smaller than any it knows, `even:NAME` too, by the bluff's break-even for raises as well. `--his`: what fcpa6 plays before the flop, a whole file or one cut down to that play
//! (as `search lbr6 --play`; without it, the plain file). `--whole-from`: a hand with less in the pot at the flop is looked at less often
//! and counts more. `--each no` leaves the single hands out, for long rows. `--players`: whose weak tables (a tuning seed of the exam's). `folk:still`: five of the folk's
//! open people, `folk:tiny`: the same who bet one big blind after the flop instead of checking. There `--players` is a tuning seed of the folk's, a table number is a session in
//! which their mood goes up and down with the plain file at the table, and the way `all` can't be had. `file` in a row: what the plain file wins there. Read with
//! `docs/research/runs/exam/thinker/read.py`.

use std::collections::HashMap;
use std::sync::atomic::{AtomicUsize, Ordering};
use std::sync::{Arc, Mutex};
use std::time::Instant;

use arena::Agent;
use exam::forks::{Acts, Arm, Five, Hands, Job, Plays, Remembers, Shared, Sums};
use exam::holes::Cut2;
use exam::minds::{Both, Noted};
use exam::tiny::Tiny;
use exam::tricks::{Fair, Trick};
use exam::Kind;
use lbr6::{Cut, Lbr6Config};
use serde_json::json;

fn main() -> Result<(), String> {
    let words: Vec<String> = std::env::args().skip(1).collect();
    let args: HashMap<&str, &str> = words.chunks(2).map(|x| (x[0].as_str(), x.get(1).map_or("", |v| v.as_str()))).collect();
    let need = |key: &str| args.get(key).copied().ok_or(format!("{key} is missing"));
    let number = |key: &str, usual: f64| args.get(key).map_or(Ok(usual), |x| x.parse::<f64>().map_err(|_| format!("{key}: a number")));
    // A file is opened once, however many ask for it: a large one takes half a gigabyte beside its map.
    type Opened = (Shared, Option<Arc<abstract_game::TableMenus>>);
    let opened: Mutex<HashMap<String, Opened>> = Mutex::new(HashMap::new());
    let once = |name: &str| -> Result<Opened, String> {
        let mut opened = opened.lock().expect("no other thread died");
        if let Some(had) = opened.get(name) {
            return Ok(had.clone());
        }
        let new = search::agents::strategy(name)?;
        let menu = new.table.as_ref().map(|t| Arc::new(t.game().menus().clone()));
        opened.insert(name.into(), (Arc::clone(&new.strategy), menu.clone()));
        Ok((new.strategy, menu))
    };
    let open = |name: &str| -> Result<Shared, String> {
        if let Some(trick) = name.strip_prefix("trick:") {
            return Ok(Arc::new(Trick::named(trick, |name| Ok(once(name)?.0))?));
        }
        if let Some(rest) = name.strip_prefix("fair:").or(name.strip_prefix("even:")) {
            let (file, menu) = once(rest)?;
            return Ok(Arc::new(Fair { file, even: name.starts_with("even:"), menu: menu.ok_or("fair:blueprint:FILE")? }));
        }
        let Some(cut) = name.strip_prefix("cut2:") else { return Ok(once(name)?.0) };
        let (under, name) = cut.split_once(':').ok_or("cut2:SHARE:NAME")?;
        Ok(Arc::new(Cut2 { file: once(name)?.0, under: under.parse().map_err(|_| "cut2:SHARE:NAME")? }))
    };
    let plain = open(need("--plain")?)?;
    let names: Vec<&str> = need("--arms")?.split(',').collect();
    let mut arms = vec![];
    // The attackers ask about every hand and know nobody's notes, and the council is a stranger to them: it has no notes either.
    let table = need("--table")?;
    let stranger = matches!(table, "fcpa6" | "wide-t");
    for name in &names {
        if let Some(council) = name.strip_prefix("cut:") {
            let council = search::agents::council_named(council, 0).ok_or("cut:COUNCIL")??;
            let both = Arc::new(search::both::Both::new(council, Arc::new(Cut { file: Arc::clone(&plain), under: 0.1 }))?);
            let plays = if stranger {
                Plays::Every(Arc::new(search::both::Read::new(both)))
            } else {
                Plays::Remembers(Arc::new(move || Box::new(Both::new(Arc::clone(&both))) as Box<dyn Remembers>))
            };
            arms.push(Arm { plays, same_before_flop: false });
            continue;
        }
        if name.starts_with("council:") || name.starts_with(search::both::PREFIX) {
            if stranger {
                arms.push(Arm { plays: Plays::Every(open(name)?), same_before_flop: false });
                continue;
            }
            // Read as a strategy it would know nobody here either. In a chair it keeps its notes.
            let new: Arc<dyn Fn() -> Box<dyn Remembers> + Send + Sync> = match search::agents::both_named(name, 0) {
                Some(both) => {
                    let both = both?;
                    Arc::new(move || Box::new(Both::new(Arc::clone(&both))))
                }
                None => {
                    let council = search::agents::council_named(name, 0).ok_or("a council")??;
                    Arc::new(move || Box::new(Noted::new(Arc::clone(&council))))
                }
            };
            arms.push(Arm { plays: Plays::Remembers(new), same_before_flop: false });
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
    let his = match args.get("--his") {
        Some(_) if !attacker.as_ref().is_some_and(Lbr6Config::plays_only_before_the_flop) => return Err("--his is for fcpa6: nobody else here plays a file before the flop alone".into()),
        Some(name) => Some(lbr6::opponents::play_before_the_flop(name, None, blueprint::Load::Map)?.strategy),
        None => None,
    };
    let lone = table.starts_with("lone:") || attacker.is_some();
    let five = match table.strip_prefix("strong:").or(table.strip_prefix("lone:")) {
        _ if attacker.is_some() => Five::Attacker(Arc::new(attacker.expect("he is"))),
        Some("same") => Five::Strong(Arc::clone(&plain)),
        Some(name) => Five::Strong(open(name)?),
        None if table.starts_with("folk:") => {
            let tiny = match table {
                "folk:still" => false,
                "folk:tiny" => true,
                _ => return Err(format!("{table}: folk:still or folk:tiny")),
            };
            let seed = need("--players")?.parse().map_err(|_| "--players: a seed of the folk's")?;
            Five::People(Arc::new(move |number| {
                let seat = |p: folk::Person| if tiny { Agent::new("tiny", move || Box::new(Tiny(Box::new(p.clone())))) } else { Agent::of("still", p) };
                Ok(folk::persons(seed, number, 5)?.into_iter().map(seat).collect())
            }))
        }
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
        his,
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
    let done = match args.get("--done") {
        Some(file) if std::path::Path::new(file).exists() => {
            let text = std::fs::read_to_string(file).map_err(|e| format!("{file}: {e}"))?;
            let of = |line: &str| serde_json::from_str::<serde_json::Value>(line).ok().and_then(|x| x["number"].as_u64()).ok_or(format!("{file}: a broken line"));
            text.lines().map(of).collect::<Result<Vec<u64>, String>>()?
        }
        _ => vec![],
    };
    let left: Vec<u64> = (first..first + count).filter(|n| !done.contains(n)).collect();
    let (next, start, minutes) = (AtomicUsize::new(0), Instant::now(), number("--minutes", f64::INFINITY)?);
    let wrong: Mutex<Option<String>> = Mutex::new(None);
    pool.broadcast(|_| {
        while start.elapsed().as_secs_f64() < 60.0 * minutes && wrong.lock().expect("no panic").is_none() {
            let Some(&n) = left.get(next.fetch_add(1, Ordering::Relaxed)) else { break };
            let from = Instant::now();
            let row = match job.row(n) {
                Ok(row) => row,
                Err(e) => {
                    *wrong.lock().expect("no panic") = Some(e);
                    break;
                }
            };
            let arms: Vec<_> = row.arms.iter().map(arm).collect();
            let each: Vec<Vec<_>> = row.each.iter().filter(|_| single).map(|x| x.iter().map(|h| h.map(short)).collect()).collect();
            println!("{}", json!({"number": n, "hands": row.hands, "seconds": short(from.elapsed().as_secs_f64()), "file": short(row.file), "arms": arms, "each": each}));
        }
    });
    if let Some(e) = wrong.into_inner().expect("no panic") {
        return Err(e);
    }
    // Leaf values on the spot: the ends whose betting the file can't follow are checked down.
    let [ends, lost] = search::live::worked();
    if ends > 0 {
        eprintln!("leaves worked out on the spot: {ends}, checked down because the file can't follow: {lost}");
    }
    Ok(())
}
