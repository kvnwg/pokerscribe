//! Two friends at one table who pay each other: what the councils' accounts book for a hand in which chips only go from one friend to the other, and what it
//! costs the two together (`docs/research/runs/council/alone/BREAK_IT.md`, plan 4).
//!
//! ```text
//! pair --file 'FILE?tables=DIR&map=1' --seed N [--sessions 20] [--hands 100] [--salt 1] [--threads 4] [--most 1] [--out FILE]
//! ```
//!
//! The friends are the players 0 and 1, in other places in each session, beside four copies of our file. As long as nobody else has put a chip in on his own, both
//! raise a pot or all in at every chance, whatever they hold (`--most 0`: they call instead of the third raise). Once somebody else comes in they check or fold.
//! It prints, a hand: how often both showed their cards, what an account booked for each of the two, and what the two won together. Nobody here is a real strategy:
//! the plan of somebody who holds our file would be better.

use std::collections::HashMap;
use std::sync::{Arc, Mutex};

use arena::{play_sessions, Agent, Player, SessionConfig, SessionSeen, View};
use council::account::paid;
use council::agent::{agent, Named};
use nlhe::{Action, Street};

#[path = "players/seeds.rs"]
mod seeds;

struct Friend {
    most: bool,
}

impl Player for Friend {
    fn act(&mut self, view: &View<'_>) -> Action {
        let friend = |seat: usize| view.player_id(seat).is_some_and(|id| id < 2);
        let strangers = view.history().iter().any(|m| !friend(m.seat as usize) && !matches!(m.action, Action::Fold));
        let other = (0..view.num_players()).find(|&p| p != view.seat() && friend(p)).expect("two friends");
        if strangers || view.is_folded(other) {
            return view.check_or_fold();
        }
        let raises = view.history().iter().filter(|m| matches!(m.action, Action::RaiseTo(_))).count();
        if view.street() != Street::Preflop || raises > 1 && !self.most {
            return view.check_or_call();
        }
        let call = view.to_call();
        let pot = view.max_bet() + view.pot() + call;
        if view.legal().raise.is_some() { view.raise_to(pot) } else { view.check_or_call() }
    }
}

fn main() {
    let words: Vec<String> = std::env::args().skip(1).collect();
    let args: HashMap<&str, &str> = words.chunks(2).map(|x| (x[0].trim_start_matches("--"), x[1].as_str())).collect();
    let get = |key: &str, usual: &'static str| args.get(key).copied().unwrap_or(usual);
    let number = |key: &str, usual: &'static str| get(key, usual).parse::<u64>().unwrap_or_else(|_| panic!("--{key}: a number"));
    let seed = number("seed", "0");
    assert!(seeds::ours(seed), "--seed: one of the council's");
    let (salt, most) = (number("salt", "1"), number("most", "1") == 1);
    let ours = Arc::new(Named::parse(&format!("{}&salt=1&home=seat&kinds=none&notes=off&gate=off", get("file", ""))).and_then(|x| x.open()).expect("the file"));
    let plain = agent("plain", Arc::clone(&ours));
    let friend = Agent::new("friend", move || Box::new(Friend { most }) as Box<dyn Player>);
    let config = SessionConfig { hands: number("hands", "100") as u32, threads: number("threads", "4") as usize, ..SessionConfig::new(seed, number("sessions", "20")) };
    // A hand: whether both showed, what each was booked, what both won.
    let rows: Mutex<Vec<(u64, u64, bool, [f64; 2], f64)>> = Mutex::default();
    let seen = |x: SessionSeen<'_>| {
        let end = &x.hand.state;
        let seats = [0, 1].map(|id| x.ids.iter().position(|&y| y == id).expect("both sit there"));
        let left = (0..6).filter(|&p| !end.is_folded(p)).count();
        let booked = seats.map(|p| if left > 1 && !end.is_folded(p) { paid(end, p, ours.file(), salt) } else { 0.0 });
        let won = seats.iter().map(|&p| x.hand.payouts[p] as f64).sum::<f64>() / config.big_blind as f64;
        rows.lock().expect("no thread has died").push((x.session, x.number, seats.iter().all(|&p| !end.is_folded(p)), booked, won));
    };
    play_sessions(&config, &[friend.clone()], &|_| std::iter::once(friend.clone()).chain(vec![plain.clone(); 4]).collect(), &seen).expect("a table");
    let mut rows = rows.into_inner().expect("no thread has died");
    rows.sort_by_key(|x| (x.0, x.1));
    let tell = |name: &str, some: &dyn Fn(&(u64, u64, bool, [f64; 2], f64)) -> f64| {
        let all: Vec<f64> = rows.iter().map(some).collect();
        let n = all.len() as f64;
        let mean = all.iter().sum::<f64>() / n;
        println!("{name}: {mean:+.3} ± {:.3} a hand", (all.iter().map(|x| (x - mean).powi(2)).sum::<f64>() / (n - 1.0) / n).sqrt());
    };
    println!("{} hands", rows.len());
    tell("both showed", &|x| x.2 as u8 as f64);
    tell("booked for the first friend, blinds", &|x| x.3[0]);
    tell("booked for the second friend, blinds", &|x| x.3[1]);
    tell("won by the two together, blinds", &|x| x.4);
    if let Some(path) = args.get("out") {
        let text: String = rows.iter().map(|x| format!("{},{},{},{:.3},{:.3},{:.3}\n", x.0, x.1, x.2 as u8, x.3[0], x.3[1], x.4)).collect();
        std::fs::write(path, format!("session,hand,both,first,second,won\n{text}")).expect("the rows are written");
    }
}
