//! Which sizes do others bet? Counts every bet and raise that the five others make at a table, for choosing the sizes of the next
//! tree (`docs/research/runs/next_tree/PLAN.md`). One JSON line: place -> size -> [how many, the big blinds in the pots together].
//!
//! ```text
//! folk_bet_sizes --at formula|amateur|learned|folk --players SEED --seed N --sessions N [--arm tag] [--threads 4]
//! folk_bet_sizes --at five --who AGENT --seed N --sessions N          # six of one agent
//! ```
//!
//! A place is `street.first|raise|again.two|more` (how many bets stand on this street, players still in), before the flop
//! `open.0`, `open.limped`, `3bet`, `4bet`. A size is a share of the pot after the call (`p0.50`); for an open what it is in big
//! blinds (`b2.5`), less 1.5 for each limper after the first word `open.limped`; for a 3-bet or 4-bet times the bet faced (`x3.0`).
//! `a` is all in.

use std::collections::BTreeMap;
use std::sync::Mutex;

use abstract_game::{pot_fraction, raises_this_street};
use arena::{play_sessions, Agent, SessionConfig, SessionSeen};
use nlhe::{Action, State, Street};
use serde_json::json;

type Tally = BTreeMap<String, BTreeMap<String, [f64; 2]>>;

/// Who has called the big blind so far, before any raise.
fn limpers(state: &State) -> usize {
    let limped = |&i: &usize| i != state.big_blind_seat() && !state.is_folded(i) && state.bets()[i] == state.max_bet();
    (0..state.num_players()).filter(limped).count()
}

/// The place and the size of a raise to `to` in `state`.
fn size(state: &State, to: u32) -> (String, String) {
    let raises = raises_this_street(state);
    let all_in = state.legal_actions().raise.is_some_and(|r| r.max_to == to);
    let bb = state.big_blind() as f64;
    let (place, size) = if state.street() == Street::Preflop {
        let limped = limpers(state);
        match raises {
            0 if limped == 0 => ("open.0".to_string(), format!("b{:.1}", to as f64 / bb)),
            0 => ("open.limped".to_string(), format!("b{:.1}", to as f64 / bb - 1.5 * limped as f64)),
            _ => (format!("{}bet", (raises + 2).min(5)), format!("x{:.1}", to as f64 / state.max_bet() as f64)),
        }
    } else {
        let within = (0..state.num_players()).filter(|&i| !state.is_folded(i)).count();
        let street = ["", "flop", "turn", "river"][state.street().index()];
        let place = format!("{street}.{}.{}", ["first", "raise", "again"][raises.min(2)], if within == 2 { "two" } else { "more" });
        (place, format!("p{:.2}", (pot_fraction(state, to) * 20.0).round() / 20.0))
    };
    (place, if all_in { "a".into() } else { size })
}

fn main() -> Result<(), String> {
    let flags = blueprint::table_match::parse_flags(&std::env::args().skip(1).collect::<Vec<_>>())?;
    let get = |k: &str| flags.get(k).cloned().ok_or_else(|| format!("--{k} is needed"));
    let num = |k: &str| get(k)?.parse::<u64>().map_err(|_| format!("--{k}: a number"));
    let at = get("at")?;
    let kind = exam::Kind::named(&at);
    let players = if at == "five" { 0 } else { num("players")? };
    if kind.is_some() && !matches!(exam::Range::of(players), Ok(exam::Range::Tuning)) {
        return Err(format!("--players {players}: the exam's kinds on a tuning seed only"));
    }
    let arm = flags.get("arm").cloned().unwrap_or("tag".into());
    let one = |name: &str| search::agents::agent(name, 0, &nlhe::Rake::NONE);
    let who = if at == "five" { Some(one(&get("who")?)?) } else { None };
    let arm: Agent = who.clone().map_or_else(|| one(&arm), Ok)?;
    let table = |s: u64| -> Result<Vec<Agent>, String> {
        match (&who, kind) {
            (Some(w), _) => Ok(vec![w.clone(); 5]),
            (None, Some(kind)) => exam::table(kind, players, s),
            // Refuses the sealed people.
            (None, None) => folk::table(players, s),
        }
    };
    table(0)?;
    let config = SessionConfig {
        threads: flags.get("threads").map_or(Ok(4), |x| x.parse()).map_err(|_| "--threads: a number")?,
        ..SessionConfig::new(num("seed")?, num("sessions")?)
    };
    let tally: Mutex<Tally> = Mutex::default();
    let seen = |s: SessionSeen<'_>| {
        let state = &s.hand.state;
        let cards = nlhe::Config::new(state.starting_stacks(), state.small_blind(), state.big_blind(), state.ante(), state.button());
        let mut now = State::from_seed(&cards.expect("a table"), 0);
        for m in state.history() {
            if let (Action::RaiseTo(to), true) = (m.action, s.ids[m.seat as usize] != 0) {
                let (place, size) = size(&now, to);
                let pot = (now.pot() + now.max_bet() - now.bets()[m.seat as usize]) as f64 / now.big_blind() as f64;
                let mut tally = tally.lock().expect("no panics");
                let slot = tally.entry(place).or_default().entry(size).or_default();
                *slot = [slot[0] + 1.0, slot[1] + pot];
            }
            now.apply(m.action).expect("it was played");
        }
    };
    play_sessions(&config, &[arm], &|s| table(s).expect("the seed was checked"), &seen).map_err(|e| e.to_string())?;
    let hands = config.sessions * u64::from(config.hands);
    println!("{}", json!({"at": at, "players": players, "seed": config.seed, "hands": hands, "bets": *tally.lock().expect("no panics")}));
    Ok(())
}
