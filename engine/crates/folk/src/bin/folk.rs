//! The folk's tools: play an agent against them, look at how they play, and prepare recorded hands
//! for the trainer. See README.md.

use std::collections::HashMap;
use std::sync::Mutex;
use std::time::Instant;

use arena::{mix, play_sessions, Agent, SessionConfig, SessionSeen};
use folk::habits::{count, figure, Halves, HABITS, NAMES};
use folk::tables::{persons, solid, OTHERS};
use folk::Range;
use rayon::prelude::*;
use serde_json::json;

const USAGE: &str = "usage:
  folk play --agent NAME[,NAME...] --seed N [--sessions 200] [--first 0] [--hands 300] [--threads 0] [--open-sealed WHY]
            NAME: tag, lbr-call, a strategy file, or any other the exam can seat (search::agents)
  folk habits --seed N [--tables 300] [--hands 600] [--open-sealed WHY]
  folk habits --lines FOLDER --people FILE --weights FILE
  folk read --lines FOLDER --people FILE --out FOLDER [--most 1200]";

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
    /// The seed; a sealed one is opened if a reason is given.
    fn seed(&self) -> Result<u64, String> {
        let seed = self.need("--seed")?.parse().map_err(|_| "--seed is a number")?;
        Range::of(seed)?;
        if let Some(why) = self.get("--open-sealed") {
            folk::open_sealed(why)?;
        }
        folk::table(seed, 0).map(|_| seed)
    }
}

/// The mean and its standard error over sessions.
fn mean(v: &[f64]) -> (f64, f64) {
    let n = v.len() as f64;
    let m = v.iter().sum::<f64>() / n;
    (m, (v.iter().map(|x| (x - m).powi(2)).sum::<f64>() / (n - 1.0).max(1.0) / n).sqrt())
}

fn play(args: &Args) -> Result<(), String> {
    let seed = args.seed()?;
    let names: Vec<&str> = args.need("--agent")?.split(',').collect();
    let arms = names.iter().map(|n| search::agents::agent(n, 0, &nlhe::Rake::NONE)).collect::<Result<Vec<_>, _>>()?;
    let config = SessionConfig {
        first: args.number("--first", 0)?,
        hands: args.number("--hands", 300)? as u32,
        threads: args.number("--threads", 0)? as usize,
        ..SessionConfig::new(mix(seed, 7), args.number("--sessions", 200)?)
    };
    let started = Instant::now();
    let table = |s: u64| folk::table(seed, s).expect("the seed was checked");
    let rows = play_sessions(&config, &arms, &table, &|_| {}).map_err(|e| e.to_string())?;
    let seconds = started.elapsed().as_secs_f64();
    for (a, name) in names.iter().enumerate() {
        let (m, e) = mean(&rows.iter().map(|r| r.bb_per_100[a]).collect::<Vec<_>>());
        let illegal: u64 = rows.iter().map(|r| r.illegal[a]).sum();
        println!("{}", json!({"agent": name, "seed": seed, "sessions": rows.len(), "hands": config.hands, "bb_per_100": m, "error": e, "illegal": illegal, "seconds": seconds}));
    }
    Ok(())
}

/// Six of the folk at every table, watched.
fn invented(args: &Args) -> Result<Vec<(f64, Halves)>, String> {
    let seed = args.seed()?;
    let hands = args.number("--hands", 600)? as u32;
    let one = |number: u64| -> Vec<(f64, Halves)> {
        let six = persons(seed, number, OTHERS + 1).expect("the seed was checked");
        let mut all: Vec<Agent> = six.into_iter().enumerate().map(|(i, p)| Agent::of(i.to_string(), p)).collect();
        let last = all.pop().expect("six players");
        let config = SessionConfig { hands, threads: 1, ..SessionConfig::new(mix(mix(seed, 11), number), 1) };
        let seen = Mutex::new(vec![(1.0, Halves::default()); OTHERS + 1]);
        let watch = |s: SessionSeen<'_>| {
            let mut seen = seen.lock().expect("no panics");
            for (seat, &id) in s.ids.iter().enumerate() {
                count(&s.hand.state, seat, s.hand.payouts[seat] > 0, &mut seen[id as usize].1[s.number as usize % 2]);
            }
        };
        play_sessions(&config, &[last], &|_| all.clone(), &watch).expect("a good table");
        seen.into_inner().expect("no panics")
    };
    let range = Range::of(seed)?;
    eprintln!("solid people have {:.3} of the seats ({})", solid(range)?, range.name());
    Ok((0..args.number("--tables", 300)?).into_par_iter().flat_map_iter(one).collect())
}

/// The people list and the lines of recorded hands.
fn lines(args: &Args) -> Result<(String, Vec<String>), String> {
    let open = |p: &std::path::Path| std::fs::read_to_string(p).map_err(|e| format!("{}: {e}", p.display()));
    let mut files: Vec<_> = std::fs::read_dir(args.need("--lines")?).map_err(|e| e.to_string())?.flatten().map(|f| f.path()).collect();
    files.retain(|f| f.extension().is_some_and(|e| e == "txt"));
    files.sort();
    Ok((open(args.need("--people")?.as_ref())?, files.iter().map(|f| open(f)).collect::<Result<_, _>>()?))
}

/// The list has one hash a line; those that end in `*` are learned from.
fn numbered(list: &str) -> HashMap<&str, u32> {
    list.lines().enumerate().map(|(i, l)| (l.trim_end_matches('*'), i as u32)).collect()
}

fn habits(args: &Args) -> Result<(), String> {
    let people = if args.get("--lines").is_some() {
        let (list, texts) = lines(args)?;
        let weights = std::fs::read_to_string(args.need("--weights")?).map_err(|e| e.to_string())?;
        let weights: Vec<f64> = weights.lines().map(|l| l.parse().map_err(|_| "a weight is a number")).collect::<Result<_, _>>()?;
        folk::read::watch(&texts, &numbered(&list), &weights)
    } else {
        invented(args)?
    };
    let of: Vec<_> = (0..HABITS).into_par_iter().map(|i| figure(&people, i, 6)).collect();
    println!("| Figure | mean | spread between people | people |\n| --- | --- | --- | --- |");
    for (name, f) in NAMES.iter().zip(of) {
        println!("| {name} | {:.1} ± {:.1} | {:.1} ± {:.1} | {} |", 100.0 * f.mean, 100.0 * f.mean_error, 100.0 * f.spread, 100.0 * f.spread_error, f.people);
    }
    Ok(())
}

fn read(args: &Args) -> Result<(), String> {
    let (list, texts) = lines(args)?;
    let wanted: Vec<bool> = list.lines().map(|l| l.ends_with('*')).collect();
    let out = args.need("--out")?;
    std::fs::create_dir_all(out).map_err(|e| e.to_string())?;
    folk::read::write(&texts, &numbered(&list), &wanted, args.number("--most", 1200)? as usize, &folk::read::FOLK, out.as_ref()).map_err(|e| e.to_string())
}

fn main() -> Result<(), String> {
    let mut words = std::env::args().skip(1);
    let what = words.next().unwrap_or_default();
    let args = Args(words.collect());
    match what.as_str() {
        "play" => play(&args),
        "habits" => habits(&args),
        "read" => read(&args),
        _ => Err(USAGE.into()),
    }
}
