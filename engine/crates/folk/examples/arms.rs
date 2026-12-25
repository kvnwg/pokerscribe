//! Several agents in one seat, on the same cards, at one table (`docs/research/runs/next_tree/PLAN.md`). One JSON line an agent.
//!
//! ```text
//! arms --arms "mwi=NAME;wide=NAME" --at five --who NAME --deals N --seed N         # among five of NAME, every deal six times
//! arms --arms ... --at in --who NAME --deals N --seed N                            # one of NAME among five of the agent: what it loses
//! arms --arms ... --at formula|amateur|learned|folk --players SEED --sessions N --seed N       # tables of 300 hands with weaker players
//! arms --arms ... --jobs FILE              # many tables, the arms opened once: a line is an output file and one table's flags as above
//! ```
//!
//! NAME is any agent of `search::agents`; `odd:NAME` (as `--who` only) is one whose bets and raises are resized to 0.4 to 2.3 times
//! what it meant, as `exam`'s `free_check` does it. An arm `nearer:FIRST|SECOND` also prints `asked`: its decisions, and how many of them
//! the second file answered. A job whose output file is there is skipped. `rows` are sums of a block of deals (`--block`, 1,000) or the tables, in bb/100.

use std::collections::HashMap;
use std::sync::Arc;
use std::time::Instant;

use arena::{mix, play_sessions, run_match_rows, Agent, MatchConfig, Player, SessionConfig, View};
use nlhe::{Action, Rake};
use search::agents::{nearer_reader, shared_agent};
use search::nearer::Nearer;
use serde_json::json;

/// What a resized bet is multiplied by.
const ODD: [f64; 6] = [0.4, 0.6, 0.75, 1.35, 1.7, 2.3];

struct Odd(Box<dyn Player>);

impl Player for Odd {
    fn act(&mut self, view: &View<'_>) -> Action {
        let action = self.0.act(view);
        let (Action::RaiseTo(to), Some(range)) = (action, view.legal().raise) else { return action };
        if to >= range.max_to {
            return action; // all in stays all in
        }
        let draw = mix(view.seed(), 977 + view.history().len() as u64) as usize % ODD.len();
        let above = to.saturating_sub(view.max_bet()) as f64 * ODD[draw];
        view.raise_to(view.max_bet() + above.round() as nlhe::Chips)
    }
}

/// An arm: its short name, the agent, and what `nearer:` counts.
struct Arm(String, Agent, Option<Arc<Nearer>>);

impl Arm {
    fn open(short: &str, name: &str) -> Result<Arm, String> {
        let Some(nearer) = nearer_reader(name) else { return Ok(Arm(short.into(), open(name)?, None)) };
        let nearer = nearer?.0;
        Ok(Arm(short.into(), shared_agent(name, nearer.clone(), true), Some(nearer)))
    }

    fn asked(&self) -> Option<[u64; 2]> {
        self.2.as_ref().map(|n| n.counts())
    }
}

fn open(name: &str) -> Result<Agent, String> {
    let Some(inner) = name.strip_prefix("odd:") else { return search::agents::agent(name, 0, &Rake::NONE) };
    let inner = Arc::new(search::agents::agent(inner, 0, &Rake::NONE)?);
    Ok(Agent::new(name, move || Box::new(Odd(inner.player()))))
}

type Flags = HashMap<String, String>;

fn main() -> Result<(), String> {
    let read = |args: &[String]| blueprint::table_match::parse_flags(args).map(|f| f.into_iter().collect::<Flags>());
    let flags = read(&std::env::args().skip(1).collect::<Vec<_>>())?;
    let named = flags.get("arms").ok_or("--arms is needed")?;
    let named: Vec<(&str, &str)> = named.split(';').map(|x| x.split_once('=').ok_or_else(|| format!("{x}: SHORT=NAME"))).collect::<Result<_, _>>()?;
    // Side by side: opening a file reads all of it once.
    let arms: Vec<Arm> = std::thread::scope(|s| {
        let each: Vec<_> = named.iter().map(|(short, name)| s.spawn(move || Arm::open(short, name))).collect();
        each.into_iter().map(|t| t.join().expect("opened")).collect::<Result<_, String>>()
    })?;
    let Some(jobs) = flags.get("jobs") else {
        print!("{}", play(&flags, &arms)?);
        return Ok(());
    };
    let text = std::fs::read_to_string(jobs).map_err(|e| format!("{jobs}: {e}"))?;
    for line in text.lines().filter(|l| !l.trim().is_empty()) {
        let words: Vec<String> = line.split_whitespace().map(String::from).collect();
        let (out, clock) = (&words[0], Instant::now());
        if std::path::Path::new(out).exists() {
            continue;
        }
        let lines = play(&read(&words[1..])?, &arms).map_err(|e| format!("{out}: {e}"))?;
        let part = format!("{out}.part");
        std::fs::write(&part, lines).and_then(|()| std::fs::rename(&part, out)).map_err(|e| format!("{out}: {e}"))?;
        println!("{out} done, {:.0} s", clock.elapsed().as_secs_f64());
    }
    Ok(())
}

/// All arms at one table, a JSON line each.
fn play(flags: &Flags, arms: &[Arm]) -> Result<String, String> {
    let mut out = String::new();
    let get = |k: &str| flags.get(k).cloned().ok_or_else(|| format!("--{k} is needed"));
    let num = |k: &str, d: Option<u64>| match flags.get(k) {
        Some(v) => v.parse::<u64>().map_err(|_| format!("--{k} {v}: a number")),
        None => d.ok_or_else(|| format!("--{k} is needed")),
    };
    let (at, seed, threads) = (get("at")?, num("seed", None)?, num("threads", Some(4))? as usize);
    let round = |x: f64| (x * 1e6).round() / 1e6;
    if at == "five" || at == "in" {
        let (five, deals, block) = (open(&get("who")?)?, num("deals", None)?, num("block", Some(1000))?);
        if deals % block != 0 {
            return Err("--deals isn't a number of whole blocks".into());
        }
        for who in arms {
            let (Arm(short, arm, _), before) = (who, who.asked().unwrap_or_default());
            let (clock, mut rows, mut illegal, mut from) = (Instant::now(), Vec::new(), 0, 0);
            let (agents, sign) = if at == "in" { ([five.clone(), arm.clone()], -1.0) } else { ([arm.clone(), five.clone()], 1.0) };
            while from < deals {
                let n = (deals - from).min(block * 50);
                let mut config = MatchConfig::new(&[0, 1, 1, 1, 1, 1], n, seed).with_first_deal(from);
                (config.shared_randomness, config.threads) = (true, threads);
                let (report, hands) = run_match_rows(&config, &agents, 0).map_err(|e| e.to_string())?;
                illegal += report.results.iter().map(|r| r.illegal_actions).sum::<u64>();
                // bb/100 of the block: 100 chips a big blind.
                rows.extend(hands.chunks(6 * block as usize).map(|b| round(sign * b.iter().map(|r| r.main).sum::<f64>() / b.len() as f64)));
                from += n;
            }
            let seconds = clock.elapsed().as_secs_f64().round();
            let asked = who.asked().map(|a| [a[0] - before[0], a[1] - before[1]]);
            out += &format!("{}\n", json!({"at": at, "who": get("who")?, "arm": short, "seed": seed, "deals": deals, "block": block, "illegal": illegal, "seconds": seconds, "asked": asked, "rows": rows}));
        }
        return Ok(out);
    }
    let (kind, players, sessions) = (exam::Kind::named(&at), num("players", None)?, num("sessions", None)?);
    match kind {
        Some(_) if !matches!(exam::Range::of(players), Ok(exam::Range::Tuning)) => return Err(format!("--players {players}: a tuning seed only")),
        None if at != "folk" => return Err(format!("--at {at}: five, in, formula, amateur, learned or folk")),
        _ => {}
    }
    // `folk::table` refuses the sealed people.
    let table = |s: u64| kind.map_or_else(|| folk::table(players, s), |k| exam::table(k, players, s));
    table(0)?;
    let (clock, before) = (Instant::now(), arms.iter().map(|a| a.asked().unwrap_or_default()).collect::<Vec<_>>());
    let config = SessionConfig { threads, first: num("first", Some(0))?, ..SessionConfig::new(seed, sessions) };
    let seats: Vec<Agent> = arms.iter().map(|x| x.1.clone()).collect();
    let rows = play_sessions(&config, &seats, &|s| table(s).expect("the seed was checked"), &|_| {}).map_err(|e| e.to_string())?;
    let seconds = clock.elapsed().as_secs_f64().round();
    for (i, arm) in arms.iter().enumerate() {
        let illegal: u64 = rows.iter().map(|r| r.illegal[i]).sum();
        let own: Vec<f64> = rows.iter().map(|r| round(r.bb_per_100[i])).collect();
        let asked = arm.asked().map(|a| [a[0] - before[i][0], a[1] - before[i][1]]);
        out += &format!("{}\n", json!({"at": at, "players": players, "arm": arm.0, "seed": seed, "sessions": sessions, "illegal": illegal, "seconds": seconds, "asked": asked, "rows": own}));
    }
    Ok(out)
}
