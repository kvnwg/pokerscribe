//! The `exam` program's commands, as a library, so that `trainer exam ...` can play a weak table too (`crates/trainer`).

use std::sync::Mutex;
use std::time::Instant;

use arena::{mix, play_sessions, SessionConfig, SessionSeen};
use blueprint::table_match::OtherSeat;
use crate::learn;
use crate::people::People;
use crate::play::{open_arms, ByAnswer, Others};
use crate::shares::{Counts, NAMES, REAL_ALL_TABLES, REAL_SIX};
use crate::tables::{players, Kind, Range, OTHERS};

const USAGE: &str = "usage:
  exam tables --seed N [--kind formula|amateur|learned] [--tables 20] [--hands 3000] [--open-sealed WHY]
  exam play --seed N --table formula|amateur|learned|strong:AGENT|lone:AGENT|mixed:N:KIND:AGENT|old:NAME --arms AGENT[,AGENT...]
            --sessions N [--first 0] [--stream 0] [--hands 300] [--threads 0] [--keep 0] [--open-sealed WHY]
            strong: each arm alone among five of AGENT. lone: AGENT alone among five of each arm,
            and the figures are AGENT's. old: one of the simulator's seven tuning tables.
            mixed: each arm among N weak players of KIND and copies of AGENT (stack_sizes). No exam plays it
            --keep: the first so many sessions are also kept by themselves
            --stacks 50: everybody has 50 big blinds, not 100. --stacks drawn:20,50,100,250: each seat's is
            drawn for every hand (docs/research/runs/stack_sizes). No exam does that
            --own 200: the arm itself has 200 big blinds, whatever the others have. No exam does that
            --chairs 5: five players sit there, the arm and the first four of the others, and the other chair is
            empty (docs/research/runs/empty_chair). No exam does that, and lone: doesn't
  exam learn --hands LINES[,LINES...] --out FILE [--types 12] [--rounds 12]
  exam score --hands LINES[,LINES...] --people FILE[,FILE...]
  exam people --hands LINES[,LINES...] [--least 100]
  AGENT of --table and of --arms may be outside:127.0.0.1:PORT[-LAST_PORT], a bot of somebody else
  (crates/outside). As an arm its line also has what it won by how it answered (outside_arms, by_answer)
  learn, score and people count players with 50 to 250 big blinds: --stacks LOW:HIGH for others
  (a stack nobody recorded reads 9999)";

struct Args(Vec<String>);

impl Args {
    fn get(&self, key: &str) -> Option<&str> {
        let i = self.0.iter().position(|a| a == key)?;
        self.0.get(i + 1).map(String::as_str)
    }
    fn need(&self, key: &str) -> Result<&str, String> {
        self.get(key).ok_or(format!("{key} is missing\n{USAGE}"))
    }
    fn number(&self, key: &str, usual: u64) -> Result<u64, String> {
        self.get(key).map_or(Ok(usual), |x| x.parse().map_err(|_| format!("{key} {x} is not a number")))
    }
}

/// The seed's range, refused if it is sealed and no reason is given.
fn opened(args: &Args, seed: u64) -> Result<Range, String> {
    let range = Range::of(seed)?;
    if range == Range::Sealed && args.get("--open-sealed").is_none() {
        return Err("sealed seeds wait for the final validation: --open-sealed WHY opens them".into());
    }
    Ok(range)
}

fn line(name: &str, x: [f64; 7]) {
    println!("| {name} | {} |", x.map(|v| format!("{v:.0}")).join(" | "));
}

fn tables(args: &Args) -> Result<(), String> {
    let seed = args.need("--seed")?.parse().map_err(|_| "--seed is a number")?;
    let range = opened(args, seed)?;
    let count = args.number("--tables", 20)?;
    let hands = args.number("--hands", 3000)? as u32;
    let kinds = match args.get("--kind") {
        Some(k) => vec![Kind::named(k).ok_or(format!("no kind is called {k}"))?],
        None => Kind::ALL.to_vec(),
    };
    println!("{count} tables a kind of seed {seed} ({}), {hands} hands each; percent of decisions\n", range.name());
    println!("| Table | {} |\n|---|{}", NAMES.join(" | "), "---|".repeat(NAMES.len()));
    for kind in kinds {
        let mut all = Counts::default();
        for number in 0..count {
            let mut six = players(kind, seed, number, OTHERS + 1)?;
            let sixth = six.pop().expect("six players");
            let config = SessionConfig { hands: 100, ..SessionConfig::new(mix(seed, number), hands as u64 / 100) };
            let counts = Mutex::new(Counts::default());
            let seen = |s: SessionSeen<'_>| {
                counts.lock().expect("no panics").add(s.hand.state.history(), |seat| s.ids[seat] > 0);
            };
            play_sessions(&config, &[sixth], &|_| six.clone(), &seen).map_err(|e| e.to_string())?;
            let counts = counts.into_inner().expect("no panics");
            line(&format!("{} {number}", kind.name()), counts.percent());
            all.merge(&counts);
        }
        line(&format!("**{}, all**", kind.name()), all.percent());
    }
    line("**real people, six players**", REAL_SIX);
    line("**real people, tables of 2 to 10**", REAL_ALL_TABLES);
    Ok(())
}

fn play(args: &Args) -> Result<(), String> {
    let seed = args.need("--seed")?.parse().map_err(|_| "--seed is a number")?;
    opened(args, seed)?;
    let started = Instant::now();
    let table = args.need("--table")?;
    let mut names: Vec<&str> = args.need("--arms")?.split(',').collect();
    let mixed = Others::mixed(table).transpose()?;
    let (strong, lone) = (table.strip_prefix("strong:").or(mixed.map(|x| x.2)), table.strip_prefix("lone:"));
    // One file under two names is there to read exactly 0: then a bot is really asked twice. Alone among five
    // of each arm it is asked twice too: the arms play one after the other.
    let twice = names.iter().enumerate().any(|(i, n)| names[..i].contains(n));
    let outside = strong.or(lone).and_then(|s| s.strip_prefix("outside:"));
    let outside = outside.map(|at| outside::seat(at, lone.is_none() && !twice)).transpose()?;
    names.extend(strong.or(lone).filter(|_| outside.is_none()));
    let mut arms = open_arms(&names)?;
    let named = strong.or(lone).map(|_| match &outside {
        Some(bot) => (bot.make)(table),
        None => arms.agents.pop().expect("it was opened last"),
    });
    let (arms, guests) = (arms.agents, arms.guests);
    let places: Vec<usize> = guests.iter().map(|g| g.0).collect();
    let by_answer = ByAnswer::default();
    let seen = |s: SessionSeen<'_>| by_answer.seen(&places, &s);
    let config = SessionConfig {
        first: args.number("--first", 0)?,
        stacks: crate::tables::stacks(args.get("--stacks"))?,
        own: args.get("--own").map(|x| x.parse().ok().filter(|n| *n > 0).map(|n: u32| n * 100).ok_or(format!("--own {x}: big blinds"))).transpose()?,
        hands: args.number("--hands", 300)? as u32,
        threads: args.number("--threads", 0)? as usize,
        ..SessionConfig::new(seed, args.number("--sessions", 1)?)
    };
    let opened = started.elapsed().as_secs_f64();
    let stream = args.number("--stream", 0)?;
    let chairs = args.number("--chairs", OTHERS as u64 + 1)? as usize;
    let others = |others: Others| others.at(chairs);
    let rows = match (named, lone) {
        (Some(_), Some(_)) if chairs != OTHERS + 1 => return Err("--chairs: not with lone:, where all six are there".into()),
        (Some(one), Some(_)) => crate::play::lone(&config, stream, &one, &arms)?,
        (Some(five), None) => {
            let those = match mixed {
                Some((weak, kind, _)) => Others::Mixed(kind, weak, five),
                None => Others::Strong(five),
            };
            crate::play::play_seen(&config, stream, &others(those)?, &arms, &seen)?
        }
        (None, _) => crate::play::play_seen(&config, stream, &others(Others::weak(table)?)?, &arms, &seen)?,
    };
    let mut line = crate::play::report(&rows, arms.len(), started);
    line["opened"] = opened.into();
    line["hands"] = config.hands.into();
    line["first"] = config.first.into();
    if let Some(stacks) = args.get("--stacks") {
        line["stacks"] = stacks.into();
    }
    if let Some(own) = args.get("--own") {
        line["own"] = own.into();
    }
    if chairs != OTHERS + 1 {
        line["chairs"] = chairs.into();
    }
    if let keep @ 1.. = args.number("--keep", 0)? as usize {
        line["kept"] = crate::play::kept(&rows, arms.len(), keep);
    }
    if let Some(bot) = outside {
        line["outside"] = (bot.report)();
    }
    if !guests.is_empty() {
        let of = |(a, bot): &(usize, OtherSeat)| {
            let mut told = (bot.report)();
            told["arm"] = (*a).into();
            if lone.is_none() {
                told["by_answer"] = by_answer.to_json(*a, &config);
            }
            told
        };
        line["outside_arms"] = guests.iter().map(of).collect();
    }
    println!("{line}");
    Ok(())
}

fn hands(args: &Args) -> Result<learn::Hands, String> {
    let (low, high) = args.get("--stacks").unwrap_or("50:250").split_once(':').ok_or("--stacks is LOW:HIGH")?;
    let bound = |x: &str| x.parse::<f64>().map_err(|_| format!("--stacks: {x} is not a number"));
    let stacks = (bound(low)?, bound(high)?);
    let mut text = String::new();
    for (i, path) in args.need("--hands")?.split(',').enumerate() {
        // Player numbers of different files are different people.
        let one = std::fs::read_to_string(path).map_err(|e| format!("{path}: {e}"))?;
        for l in one.lines() {
            let f: Vec<&str> = l.splitn(3, '|').collect();
            if let [file, who, rest] = f[..] {
                let who: Vec<String> = who.split(' ').map(|p| (p.parse::<u32>().unwrap_or(0) + 10_000_000 * i as u32).to_string()).collect();
                text += &format!("{file}|{}|{rest}\n", who.join(" "));
            }
        }
    }
    let hands = learn::read(&text, stacks);
    let shown = hands.moves.len();
    eprintln!("{shown} hands, {} player-hands, last street seen {:?}", hands.rows.len(), learn::streets(&hands));
    Ok(hands)
}

/// Every command of the `exam` program. `words`: what stands behind the program's name.
pub fn main_with(mut words: impl Iterator<Item = String>) -> Result<(), String> {
    let what = words.next().unwrap_or_default();
    let args = Args(words.collect());
    match what.as_str() {
        "tables" => tables(&args),
        "play" => play(&args),
        "learn" => {
            let hands = hands(&args)?;
            let told = |round, bits| eprintln!("round {round}: {bits:.4} bits a player-hand");
            let people = learn::fit(&hands, args.number("--types", 12)? as usize, args.number("--rounds", 12)? as usize, &told);
            eprintln!("shares {:?}", people.types.iter().map(|t| (100.0 * t.weight).round()).collect::<Vec<_>>());
            std::fs::write(args.need("--out")?, people.to_bytes()).map_err(|e| e.to_string())
        }
        "score" => {
            let hands = hands(&args)?;
            for path in args.need("--people")?.split(',') {
                let bytes = std::fs::read(path).map_err(|e| format!("{path}: {e}"))?;
                println!("{path}: {:.4} bits a player-hand", learn::score(&hands, &People::from_bytes(&bytes)?));
            }
            Ok(())
        }
        "people" => {
            let hands = hands(&args)?;
            let mut counts = Counts::default();
            hands.moves.iter().for_each(|m| counts.add(m, |_| true));
            println!("| | {} |\n|---|{}", NAMES.join(" | "), "---|".repeat(NAMES.len()));
            line("these files, six players", counts.percent());
            let all = learn::habits(&hands, args.number("--least", 100)? as usize);
            type Of = fn(&[f64; 3]) -> f64;
            let figures: [(&str, Of); 5] = [
                ("plays, of hands", |h| h[0]),
                ("raises, of hands", |h| h[1]),
                ("raises a raise, of hands", |h| h[2]),
                ("raises, of hands played", |h| h[1] / h[0].max(1e-9)),
                ("raises a raise, of hands raised", |h| h[2] / h[1].max(1e-9)),
            ];
            for (name, of) in figures {
                let mut v: Vec<f64> = all.iter().map(of).collect();
                v.sort_by(f64::total_cmp);
                let at = |q: f64| 100.0 * v.get((q * v.len() as f64) as usize).copied().unwrap_or(f64::NAN);
                println!("{name}: 5% {:.1}, 25% {:.1}, half {:.1}, 75% {:.1}, 95% {:.1}, {} players", at(0.05), at(0.25), at(0.5), at(0.75), at(0.95), v.len());
            }
            Ok(())
        }
        _ => Err(USAGE.into()),
    }
}
