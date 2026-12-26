//! What a bot that thinks wins more than its plain file, by its forks (`exam::forks`): a JSON line for every table number.
//!
//! ```text
//! forks --plain NAME --arms NAME[,NAME...] --seed N
//!       --table formula|amateur|learned|strong:NAME|strong:same|lone:NAME|lone:same|fcpa6|wide-t
//!       [--players SEED] [--first 0] [--count 1] [--hands 300] [--pairs 200]
//!       [--ways dealt,own,all] [--whole-from BB] [--threads 4]
//! ```
//!
//! An arm's name may begin with `one-hand:` for a searcher that thinks about its own hand alone (`mfocus=on`), or with `free:` for a
//! bot that doesn't play as the file before the flop. `player:` seats any agent, also one that can't say its chances. `same` is the file itself. A `council:` keeps its notes for the hands of one table
//! number. `both:COUNCIL|SEARCHER` is the council, and the searcher where the council would play as the file. `--players`: whose weak tables (a tuning seed of the exam's). Read with `docs/research/runs/exam/thinker/read.py`.

use std::collections::HashMap;
use std::sync::Arc;
use std::time::Instant;

use arena::View;
use exam::forks::{Acts, Arm, Five, Hands, Job, Plays, Remembers, Shared, Sums};
use exam::Kind;
use lbr::{ActionProbs, PublicState};
use lbr6::Lbr6Config;
use nlhe::Action;
use rayon::prelude::*;
use serde_json::json;

/// The council with a searcher under it: where the council would play as the file, the searcher plays; elsewhere the council's move stands.
struct Both {
    council: council::agent::Adviser,
    file: Shared,
    search: Shared,
}

impl Remembers for Both {
    fn begin_session(&mut self, session: u64) {
        self.council.begin_session(session)
    }
    fn begin_hand(&mut self, view: &View<'_>) {
        self.council.begin_hand(view)
    }
    fn chances(&mut self, view: &View<'_>) -> Vec<(Action, f64)> {
        let said = self.council.chances(view);
        let state = search::agents::visible_state(view);
        let of = |who: &Shared| {
            let mut probs = ActionProbs::new();
            who.action_probs(&PublicState::new(&state), view.hole(), &mut probs);
            probs
        };
        let file = of(&self.file);
        let quiet = said.iter().all(|x| (x.1 - file.prob(x.0)).abs() < 1e-9);
        if quiet { of(&self.search).as_slice().to_vec() } else { said }
    }
    fn end_hand(&mut self, view: &View<'_>) {
        self.council.end_hand(view)
    }
}

fn main() -> Result<(), String> {
    let words: Vec<String> = std::env::args().skip(1).collect();
    let args: HashMap<&str, &str> = words.chunks(2).map(|x| (x[0].as_str(), x.get(1).map_or("", |v| v.as_str()))).collect();
    let need = |key: &str| args.get(key).copied().ok_or(format!("{key} is missing"));
    let number = |key: &str, usual: f64| args.get(key).map_or(Ok(usual), |x| x.parse::<f64>().map_err(|_| format!("{key}: a number")));
    let open = |name: &str| -> Result<Shared, String> { Ok(search::agents::strategy(name)?.strategy) };
    let plain = open(need("--plain")?)?;
    let names: Vec<&str> = need("--arms")?.split(',').collect();
    let mut arms = vec![];
    for name in &names {
        if let Some((council, searcher)) = name.strip_prefix("both:").and_then(|x| x.split_once('|')) {
            let council = search::agents::council_named(council, 0).ok_or("both:COUNCIL|SEARCHER")??;
            let (file, searcher) = (Arc::clone(&plain), open(searcher)?);
            let new = move || {
                let council = council::agent::Adviser::new(Arc::clone(&council));
                Box::new(Both { council, file: Arc::clone(&file), search: Arc::clone(&searcher) }) as Box<dyn Remembers>
            };
            arms.push(Arm { plays: Plays::Remembers(Arc::new(new)), same_before_flop: false });
            continue;
        }
        // At this table a council keeps its notes. Read as a strategy it would know nobody.
        if let Some(council) = search::agents::council_named(name, 0) {
            let council = council?;
            let new = move || Box::new(council::agent::Adviser::new(Arc::clone(&council))) as Box<dyn Remembers>;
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
    let table = need("--table")?;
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
            let each: Vec<Vec<_>> = row.each.iter().map(|x| x.iter().map(|h| h.map(short)).collect()).collect();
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
