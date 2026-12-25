//! Which bets a bot makes among five of itself, for `docs/research/runs/outside_bot/WHERE.md`: one JSON line a place and size.
//!
//! ```text
//! bet_sizes --agent plcp:FILE?tables=DIR --deals N --seed N --threads N
//! ```
//!
//! A place is the street and how many raises it has had. A size before the flop's first raise is what it raises to in big blinds, and
//! elsewhere what it adds to a call, as a share of the pot after that call, rounded to 0.05. All in is a size of its own.

use std::collections::BTreeMap;
use std::sync::{Arc, Mutex};

use arena::{run_match, Agent, MatchConfig, Player, View};
use lbr::PublicState;
use nlhe::{Action, Street};
use search::agents::{agent, visible_state};

type Counts = Arc<Mutex<BTreeMap<(usize, usize, String), u64>>>;

struct Counted(Box<dyn Player>, Counts);

impl Player for Counted {
    fn act(&mut self, view: &View<'_>) -> Action {
        let action = self.0.act(view);
        if let Action::RaiseTo(to) = action {
            let state = visible_state(view);
            let public = PublicState::new(&state);
            let me = public.current_player().expect("it acts");
            let raises = public.history().iter().filter(|m| m.street == public.street() && matches!(m.action, Action::RaiseTo(_))).count();
            let (call, limps) = (public.max_bet(), public.history().iter().filter(|m| m.action == Action::Call).count());
            let size = if to == public.bets()[me] + public.stacks()[me] {
                "all in".into()
            } else if public.street() == Street::Preflop && raises == 0 {
                format!("to {:.1} big blinds{}", f64::from(to) / 100.0, if limps > 0 { " after a limp" } else { "" })
            } else {
                let share = f64::from(to - call) / f64::from(public.pot() + call - public.bets()[me]);
                format!("{:.2} pot", (share * 20.0).round() / 20.0)
            };
            *self.1.lock().unwrap().entry((public.street().index(), raises, size)).or_default() += 1;
        }
        action
    }
}

fn main() -> Result<(), String> {
    let flags = blueprint::table_match::parse_flags(&std::env::args().skip(1).collect::<Vec<_>>())?;
    let get = |k: &str| flags.get(k).cloned().ok_or_else(|| format!("--{k} is needed"));
    let num = |k: &str| get(k)?.parse::<u64>().map_err(|e| format!("--{k}: {e}"));
    let (bot, counts) = (agent(&get("agent")?, 0, &nlhe::Rake::NONE)?, Counts::default());
    let counted = {
        let counts = counts.clone();
        Agent::new("counted", move || Box::new(Counted(bot.player(), counts.clone())))
    };
    let mut config = MatchConfig::new(&[0; 6], num("deals")?, num("seed")?);
    config.threads = num("threads")? as usize;
    run_match(&config, &[counted]).map_err(|e| e.to_string())?;
    for ((street, raises, size), n) in counts.lock().unwrap().iter() {
        println!("{}", serde_json::json!({"street": street, "raises": raises, "size": size, "times": n}));
    }
    Ok(())
}
