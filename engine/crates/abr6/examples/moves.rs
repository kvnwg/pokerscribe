//! What does a trained ABR6 do, and what does each bet bring it? A measurement for `docs/research/runs/adapting/README.md`.
//!
//! ```text
//! moves --policy FILE --against 'blueprint:FILE?read=...' [--tables DIR] --seed N [--sessions 100] [--hands 1000] [--threads 4]
//!       [--five NAME] [--out ROWS.csv]
//! ```
//!
//! `--five`: the agent of `search::agents` that sits in the five other seats instead of the target, for example the file with a council. The target still says which
//! sizes the `menu` grid has. `--out`: a row a session with what the learner won, bb/100.
//!
//! It plays as it learned (sampled) against five of the target. Two tables:
//! - **by hand**: hands sorted by the learner's first bet or raise in them (none: what it did instead), how often, and what they brought, in big blinds for 100 of
//!   ALL its hands, so the column adds up to its winnings;
//! - **by bet**: every bet or raise, how often, the pot it was made into, how often everybody folded at once, and what the hand brought from start to end.
//!
//! A size is a share of the pot after calling; before the flop it is big blinds for the first raise and times the bet faced for later ones.

use std::collections::BTreeMap;
use std::path::Path;
use std::sync::{Arc, Mutex};

use abr6::target::as_shared;
use abr6::{agent, target, Grid, Mlp, Pick};
use abstract_game::{pot_fraction, raises_this_street};
use arena::{play_sessions, SessionConfig, SessionSeen};
use blueprint::Load;
use nlhe::{Action, State, Street};

/// How many, big blinds won in those hands, big blinds in the pots, how often everybody folded at once.
type Tally = BTreeMap<String, [f64; 4]>;

fn name(state: &State, to: u32) -> String {
    let raises = raises_this_street(state);
    let all_in = state.legal_actions().raise.is_some_and(|r| r.max_to == to);
    let street = ["preflop", "flop", "turn", "river"][state.street().index()];
    let (place, size) = if state.street() == Street::Preflop {
        match raises {
            0 => ("first raise".to_string(), format!("{:.1} bb", to as f64 / state.big_blind() as f64)),
            _ => (format!("raise {}", raises + 1), format!("{:.1} times", to as f64 / state.max_bet() as f64)),
        }
    } else {
        ((if raises == 0 { "bet" } else { "raise" }).to_string(), format!("{:.1} pot", pot_fraction(state, to)))
    };
    format!("{street}, {place}, {}", if all_in { "all in" } else { &size })
}

fn add(tally: &mut Tally, key: String, x: [f64; 4]) {
    for (a, b) in tally.entry(key).or_default().iter_mut().zip(x) {
        *a += b;
    }
}

fn main() -> Result<(), String> {
    let flags = blueprint::table_match::parse_flags(&std::env::args().skip(1).collect::<Vec<_>>())?;
    let get = |k: &str| flags.get(k).cloned().ok_or_else(|| format!("--{k} is needed"));
    let num = |k: &str, or: u64| flags.get(k).map_or(Ok(or), |x| x.parse::<u64>().map_err(|_| format!("--{k}: a number")));
    let policy = Mlp::load(Path::new(&get("policy")?))?;
    let grid = Grid::named(&policy.grid.clone().ok_or("the policy names no grid")?, false)?;
    let against = target(&get("against")?, flags.get("tables").map(Path::new), Load::Read)?;
    let other = flags.get("five").map_or_else(|| Ok(lbr6::strategy_agent("target", as_shared(&against))), |name| search::agents::agent(name, 0, &nlhe::Rake::NONE))?;
    let five = vec![other; 5];
    let learner = agent("ABR6", Arc::new(policy), grid, against, Pick::Sample);
    let config = SessionConfig {
        hands: num("hands", 1000)? as u32,
        threads: num("threads", 4)? as usize,
        ..SessionConfig::new(get("seed")?.parse().map_err(|_| "--seed: a number")?, num("sessions", 100)?)
    };
    let tallies: Mutex<[Tally; 2]> = Mutex::default();
    let seen = |s: SessionSeen<'_>| {
        let state = &s.hand.state;
        let table = nlhe::Config::new(state.starting_stacks(), state.small_blind(), state.big_blind(), state.ante(), state.button());
        let mut now = State::from_seed(&table.expect("a table"), 0);
        let (bb, won) = (state.big_blind() as f64, s.won / state.big_blind() as f64);
        let mut mine = Vec::new();
        let mut called = false;
        for (i, m) in state.history().iter().enumerate() {
            if s.ids[m.seat as usize] == 0 {
                match m.action {
                    Action::RaiseTo(to) => {
                        let alone = state.history()[i + 1..].iter().all(|m| m.action == Action::Fold);
                        mine.push((name(&now, to), [1.0, won, now.pot() as f64 / bb, f64::from(u8::from(alone))]));
                    }
                    Action::Call => called = true,
                    _ => {}
                }
            }
            now.apply(m.action).expect("it was played");
        }
        let first = mine.first().map_or_else(|| (if called { "no bet, called" } else { "no bet, no call" }).to_string(), |x| x.0.clone());
        let mut all = tallies.lock().expect("no panics");
        add(&mut all[0], first, [1.0, won, 0.0, 0.0]);
        for (key, x) in mine {
            add(&mut all[1], key, x);
        }
    };
    let rows = play_sessions(&config, &[learner], &|_| five.clone(), &seen).map_err(|e| e.to_string())?;
    if let Some(out) = flags.get("out") {
        let text: String = rows.iter().map(|r| format!("{},{:.4},{}\n", r.session, r.bb_per_100[0], r.illegal[0])).collect();
        std::fs::write(out, format!("session,learner,illegal\n{text}")).map_err(|e| format!("{out}: {e}"))?;
    }
    let hands = (config.sessions * u64::from(config.hands)) as f64;
    let mean = rows.iter().map(|r| r.bb_per_100[0]).sum::<f64>() / rows.len() as f64;
    let var = rows.iter().map(|r| (r.bb_per_100[0] - mean).powi(2)).sum::<f64>() / (rows.len().max(2) - 1) as f64;
    println!("{mean:+.1} ± {:.1} bb/100 in {hands} hands, {} illegal moves", (var / rows.len() as f64).sqrt(), rows.iter().map(|r| r.illegal[0]).sum::<u64>());
    let all = tallies.into_inner().expect("no panics");
    println!("\nBy hand, sorted by the learner's first bet: share of its hands, bb for 100 of all its hands");
    let mut by: Vec<_> = all[0].iter().collect();
    by.sort_by(|a, b| b.1[1].total_cmp(&a.1[1]));
    for (key, x) in by.iter().filter(|(_, x)| x[0] >= 0.0005 * hands) {
        println!("  {key:36} {:5.1}%  {:+8.1}", 100.0 * x[0] / hands, 100.0 * x[1] / hands);
    }
    println!("\nBy bet: how many for 100 hands, bb in the pot before it, everybody folds at once, bb the hand brings");
    let mut by: Vec<_> = all[1].iter().collect();
    by.sort_by(|a, b| b.1[0].total_cmp(&a.1[0]));
    for (key, x) in by.iter().filter(|(_, x)| x[0] >= 0.001 * hands) {
        println!("  {key:36} {:5.1}  {:6.1}  {:3.0}%  {:+7.1}", 100.0 * x[0] / hands, x[2] / x[0], 100.0 * x[3] / x[0], x[1] / x[0]);
    }
    Ok(())
}
