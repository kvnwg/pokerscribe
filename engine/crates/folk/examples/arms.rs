//! Several agents in one seat, on the same cards, at one table (`docs/research/runs/next_tree/PLAN.md`). One JSON line an agent.
//!
//! ```text
//! arms --arms "mwi=NAME;wide=NAME" --at five --who NAME --deals N --seed N         # among five of NAME, every deal six times
//! arms --arms ... --at in --who NAME --deals N --seed N                            # one of NAME among five of the agent: what it loses
//! arms --arms ... --at formula|amateur|learned|folk --players SEED --sessions N --seed N       # tables of 300 hands with weaker players
//! ```
//!
//! NAME is any agent of `search::agents`; `odd:NAME` (as `--who` only) is one whose bets and raises are resized to 0.4 to 2.3 times
//! what it meant, as `exam`'s `free_check` does it. An arm `nearer:FIRST|SECOND` also prints `asked`: its decisions, and how many of them
//! the second file answered. `rows` are sums of a block of deals (`--block`, 1,000) or the tables, in bb/100.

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

fn main() -> Result<(), String> {
    let flags = blueprint::table_match::parse_flags(&std::env::args().skip(1).collect::<Vec<_>>())?;
    let get = |k: &str| flags.get(k).cloned().ok_or_else(|| format!("--{k} is needed"));
    let num = |k: &str, d: Option<u64>| match flags.get(k) {
        Some(v) => v.parse::<u64>().map_err(|_| format!("--{k} {v}: a number")),
        None => d.ok_or_else(|| format!("--{k} is needed")),
    };
    let (at, seed, threads) = (get("at")?, num("seed", None)?, num("threads", Some(4))? as usize);
    let named = get("arms")?;
    let arms = named.split(';').map(|x| {
        let (short, name) = x.split_once('=').ok_or_else(|| format!("{x}: SHORT=NAME"))?;
        Arm::open(short, name)
    });
    let arms: Vec<Arm> = arms.collect::<Result<_, String>>()?;
    let round = |x: f64| (x * 1e6).round() / 1e6;
    if at == "five" || at == "in" {
        let (five, deals, block) = (open(&get("who")?)?, num("deals", None)?, num("block", Some(1000))?);
        if deals % block != 0 {
            return Err("--deals isn't a number of whole blocks".into());
        }
        for who in &arms {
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
            println!("{}", json!({"at": at, "who": get("who")?, "arm": short, "seed": seed, "deals": deals, "block": block, "illegal": illegal, "seconds": seconds, "asked": asked, "rows": rows}));
        }
        return Ok(());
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
    let clock = Instant::now();
    let config = SessionConfig { threads, first: num("first", Some(0))?, ..SessionConfig::new(seed, sessions) };
    let seats: Vec<Agent> = arms.iter().map(|x| x.1.clone()).collect();
    let rows = play_sessions(&config, &seats, &|s| table(s).expect("the seed was checked"), &|_| {}).map_err(|e| e.to_string())?;
    let seconds = clock.elapsed().as_secs_f64().round();
    for (i, arm) in arms.iter().enumerate() {
        let illegal: u64 = rows.iter().map(|r| r.illegal[i]).sum();
        let own: Vec<f64> = rows.iter().map(|r| round(r.bb_per_100[i])).collect();
        println!("{}", json!({"at": at, "players": players, "arm": arm.0, "seed": seed, "sessions": sessions, "illegal": illegal, "seconds": seconds, "asked": arm.asked(), "rows": own}));
    }
    Ok(())
}
