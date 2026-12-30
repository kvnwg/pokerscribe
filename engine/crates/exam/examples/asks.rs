//! What people answer to a bet of one big blind after the flop, and what a bot wins that makes such bets, in whole evenings really played
//! (`docs/research/runs/council/alone/one_blind/README.md`). `forks` is far calmer, but there nobody at the table may answer to what the bot did in an earlier hand.
//!
//! ```text
//! asks --arms NAME[,NAME...] --table formula|amateur|learned|strong:NAME|folk|bait:N:FOLDS[<SHARE]:pot|least|himself:NAME --seed N
//!      [--players SEED] [--sessions 10] [--hands 300] [--first 0] [--threads 4] [--rows FILE]
//! ```
//!
//! Every arm sits among the same five others for whole sessions, on the same cards. `trick:RULES:FILE` is a file with a habit (`exam::tricks`). `bait:N:...`: N of the five
//! copies of NAME fold to the first FOLDS questions on purpose (with `<0.3` only hands that beat less than so many of all hands), and then raise (`exam::bait`).
//!
//! It prints, by arm, the mean in bb/100 and what it wins more than the last arm, with standard errors over sessions. Then a JSON line for the first arm's questions by street,
//! number of players, size of the pot (in big blinds, the lower end) and place (1: he has acted on this street already): how often they folded, called and raised.
//! `--rows`: every session's figures, a line each.

use std::collections::{BTreeMap, HashMap};
use std::sync::{Arc, Mutex};

use arena::{Agent, Player, SessionConfig, SessionSeen};
use exam::bait::Bait;
use exam::play::open;
use exam::tricks::Trick;
use nlhe::{Action, Config, State, Street};
use serde_json::json;

/// The lower ends of the pots' sizes.
const POTS: [f64; 7] = [0.0, 4.0, 6.0, 9.0, 15.0, 30.0, 60.0];

fn main() -> Result<(), String> {
    let words: Vec<String> = std::env::args().skip(1).collect();
    let args: HashMap<&str, &str> = words.chunks(2).map(|x| (x[0].as_str(), x.get(1).map_or("", |v| v.as_str()))).collect();
    let need = |key: &str| args.get(key).copied().ok_or(format!("{key} is missing"));
    let number = |key: &str, usual: u64| args.get(key).map_or(Ok(usual), |x| x.parse::<u64>().map_err(|_| format!("{key}: a number")));
    let overs: Mutex<HashMap<String, (Arc<search::both::Searcher>, nlhe::Chips)>> = Mutex::default();
    let agent = |name: &str| -> Result<Agent, String> {
        if let Some(trick) = name.strip_prefix("trick:") {
            let trick: search::agents::Shared = Arc::new(Trick::named(trick, |x| search::agents::strategy(x).map(|x| x.strategy))?);
            return Ok(search::agents::shared_agent("trick", trick, false));
        }
        // Arms that think with the same words on the same file do it once for both.
        let over = |name: &str| {
            if let Some(had) = overs.lock().expect("no panic").get(name) {
                return Ok(Clone::clone(had));
            }
            let new = search::agents::over_reader(name).ok_or(format!("{name}: not a searcher's name"))??;
            overs.lock().expect("no panic").insert(name.into(), new.clone());
            Ok(new)
        };
        let file = |name: &str| search::agents::strategy(name).map(|x| (x.strategy, x.ante));
        if let Some(ask) = search::agents::ask_over(name, 0, file, over) {
            return ask.map(|(words, under)| search::ask::agent(name, words, under));
        }
        if let Some(both) = search::agents::both_over(name, 0, file, over) {
            return both.map(|both| search::both::agent(name, both));
        }
        Ok(open(&[name])?.remove(0))
    };
    let arms = need("--arms")?.split(',').map(agent).collect::<Result<Vec<_>, _>>()?;
    let (table, seed, players) = (need("--table")?, need("--seed")?.parse::<u64>().map_err(|_| "--seed")?, number("--players", 1_316_671)?);
    let mut config = SessionConfig::new(seed, number("--sessions", 10)?);
    (config.first, config.hands, config.threads) = (number("--first", 0)?, number("--hands", 300)? as u32, number("--threads", 4)? as usize);
    type Counts = BTreeMap<(usize, usize, usize, bool), [u64; 3]>;
    let all: Mutex<Counts> = Mutex::default();
    let seen = |x: SessionSeen<'_>| {
        if x.arm > 0 {
            return;
        }
        let end = &x.hand.state;
        let mut s = State::new(&Config::new(end.starting_stacks(), end.small_blind(), end.big_blind(), 0, end.button()).expect("a table"), end.deal().clone()).expect("a table");
        let mut asked: Option<(usize, usize, usize)> = None;
        let mut out = vec![];
        for m in end.history() {
            let seat = m.seat as usize;
            if let Some((street, still, pot)) = asked.filter(|a| a.0 == s.street() as usize) {
                let acted = s.history().iter().any(|h| h.street == s.street() && h.seat == m.seat);
                let how = match m.action {
                    Action::Fold => 0,
                    Action::RaiseTo(_) => 2,
                    _ => 1,
                };
                out.push(((street, still, pot, acted), how));
                if how == 2 {
                    asked = None;
                }
            } else {
                asked = None;
            }
            if x.ids[seat] == 0 && s.street() != Street::Preflop && s.max_bet() == 0 && m.action == Action::RaiseTo(s.big_blind()) {
                let still = (0..s.num_players()).filter(|&k| !s.is_folded(k)).count();
                let pot = s.pot() as f64 / s.big_blind() as f64;
                asked = Some((s.street() as usize, still.min(4), POTS.iter().rposition(|&p| p <= pot).expect("from 0")));
            }
            s.apply(m.action).expect("a legal move");
        }
        let mut all = all.lock().expect("no panic");
        out.into_iter().for_each(|(key, how)| all.entry(key).or_default()[how] += 1);
    };
    let five: Box<dyn Fn(u64) -> Vec<Agent> + Sync> = if table == "folk" {
        Box::new(|s| folk::persons(players, s, 5).expect("a seed of the folk's").into_iter().map(|p| Agent::of("folk", p)).collect())
    } else if let Some(name) = table.strip_prefix("strong:") {
        let five = vec![agent(name)?; 5];
        Box::new(move |_| five.clone())
    } else if let Some(rest) = table.strip_prefix("bait:") {
        let (n, rest) = rest.split_once(':').ok_or("bait:N:FOLDS[<SHARE]:pot|least|himself:NAME")?;
        let (n, (folds, under, after, name)) = (n.parse::<usize>().ok().filter(|n| *n <= 5).ok_or("bait: how many of the five")?, Bait::named(rest)?);
        let himself = agent(name)?;
        let who = himself.clone();
        let bait = Agent::new("bait", move || Box::new(Bait { who: who.player(), folds, under, after, done: 0 }) as Box<dyn Player>);
        // One chair further in every session.
        Box::new(move |s| (0..5).map(|k| if (k + s) % 5 < n as u64 { bait.clone() } else { himself.clone() }).collect())
    } else {
        let kind = exam::Kind::named(table).ok_or("no such table")?;
        exam::tables::table(kind, players, 0)?;
        Box::new(move |s| exam::tables::table(kind, players, s).expect("a seed of the exam's"))
    };
    let rows = arena::play_sessions(&config, &arms, &*five, &seen).map_err(|e| e.to_string())?;
    let mean = |x: &dyn Fn(&arena::SessionRow) -> f64| {
        let n = rows.len() as f64;
        let m = rows.iter().map(x).sum::<f64>() / n;
        let short = |x: f64| (x * 1e3).round() / 1e3;
        [short(m), short((rows.iter().map(|r| (x(r) - m).powi(2)).sum::<f64>() / (n - 1.0) / n).sqrt())]
    };
    let last = arms.len() - 1;
    let all_arms: Vec<_> = (0..=last).map(|a| json!([mean(&|r| r.bb_per_100[a]), mean(&|r| r.bb_per_100[a] - r.bb_per_100[last])])).collect();
    let illegal: u64 = rows.iter().flat_map(|r| &r.illegal).sum();
    println!("{}", json!({"table": table.split(':').next(), "sessions": rows.len(), "arms": all_arms, "illegal": illegal}));
    if let Some(file) = args.get("--rows") {
        let text: String = rows.iter().map(|r| format!("{}\n", json!([r.session, r.bb_per_100]))).collect();
        std::fs::write(file, text).map_err(|e| format!("{file}: {e}"))?;
    }
    for ((street, still, pot, acted), n) in all.into_inner().expect("no panic") {
        println!("{}", json!([street, still, POTS[pot], acted as u8, n[0], n[1], n[2]]));
    }
    Ok(())
}
