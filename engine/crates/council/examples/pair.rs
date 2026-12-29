//! Two friends at one table who pay each other: what the councils' accounts book for a hand in which chips only go from one friend to the other, and what it
//! costs the two together (`docs/research/runs/council/alone/BREAK_IT.md`, plan 4).
//!
//! ```text
//! pair --file 'FILE?tables=DIR&map=1' --seed N [--sessions 20] [--hands 100] [--salt 1] [--threads 4] [--most 1] [--beside formula|amateur|learned --tables N] [--out FILE]
//! ```
//!
//! The friends are the players 0 and 1, in other places in each session, beside four copies of our file. As long as nobody else has put a chip in on his own, both
//! raise a pot or all in at every chance, whatever they hold (`--most 0`: they call instead of the third raise). Once somebody else comes in they check or fold.
//! It prints, a hand: how often both showed their cards, what an account booked for each of the two, and what the two won together. Nobody here is a real strategy:
//! the plan of somebody who holds our file would be better.
//!
//! The rest is about a mend: a council would book only what somebody gave away while the council itself was still in the hand. For the friends the program prints what
//! would be left of their bookings, in the mean of the four files. With `--beside` five of the exam's weak players of that kind sit there with one of our files
//! and no friends, and it prints what the accounts book for a player a hand, and what would be left.

use std::collections::HashMap;
use std::sync::{Arc, Mutex};

use arena::{play_sessions, Agent, Player, SessionConfig, SessionSeen, View};
use council::account::{compare, paid, DEALS, WOULD};
use council::agent::{agent, Named};
use council::cards::Starts;
use council::dice::mix;
use council::fixed::{spot, turned};
use council::reading::Reading;
use council::File;
use nlhe::{Action, Config, State, Street};

#[path = "players/seeds.rs"]
mod seeds;

/// What [`paid`] books for `seat`, by who was still in when it was given away: all of it, and for each seat the part from moves made before that seat had folded.
fn while_in(s: &State, seat: usize, file: &dyn File, salt: u64) -> (f64, [f64; 6]) {
    let table = Config::new(s.starting_stacks(), s.small_blind(), s.big_blind(), s.ante(), s.button());
    let mut at = State::new(&table.expect("a hand that was played"), *s.deal()).expect("the same cards");
    let mut reading = Reading::default();
    let hand = Starts::get().at(s.hole_cards(seat)) as u64;
    let (mut all, mut part) = (0.0, [0.0; 6]);
    for m in s.history() {
        if m.seat as usize == seat {
            let seed = mix(mix(salt ^ 0x9A1D, spot(&turned(&at))), hand);
            let compared = compare(&at, m.action, &mut reading, file, seed, DEALS);
            let gave = (compared.gift(WOULD).0 - compared.gain(WOULD)) / s.big_blind() as f64;
            all += gave;
            (0..6).filter(|&p| !at.is_folded(p)).for_each(|p| part[p] += gave);
        }
        at.apply(m.action).expect("a legal move");
    }
    (all, part)
}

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

/// Session, hand, whether both friends showed, what each was booked, what both won, and what would be left of the bookings.
type Row = (u64, u64, bool, [f64; 2], f64, [f64; 2]);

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
    if let Some(kind) = args.get("beside") {
        let (kind, tables) = (exam::Kind::named(kind).expect("--beside: one of the exam's"), number("tables", "0"));
        assert!((1_316_601..=1_316_700).contains(&tables), "--tables: a tuning seed");
        // By session: hands times players, what was booked for them, and what would be left.
        let sums: Mutex<HashMap<u64, [f64; 3]>> = Mutex::default();
        let seen = |x: SessionSeen<'_>| {
            let end = &x.hand.state;
            let us = x.ids.iter().position(|&id| id == 0).expect("our file sits there");
            let left = (0..6).filter(|&p| !end.is_folded(p)).count();
            let mut now = [5.0, 0.0, 0.0];
            for p in (0..6).filter(|&p| p != us && left > 1 && !end.is_folded(p)) {
                let all = paid(end, p, ours.file(), salt);
                if all != 0.0 {
                    let (sum, part) = while_in(end, p, ours.file(), salt);
                    assert!((sum - all).abs() < 1e-6, "the same sum as the account's: {sum} and {all}");
                    now[1] += all;
                    now[2] += part[us];
                }
            }
            let mut sums = sums.lock().expect("no thread has died");
            sums.entry(x.session).or_default().iter_mut().zip(now).for_each(|(a, b)| *a += b);
        };
        play_sessions(&config, &[plain], &|session| exam::table(kind, tables, session).expect("a tuning seed"), &seen).expect("a table");
        let sums = sums.into_inner().expect("no thread has died");
        let n = sums.len() as f64;
        for (name, k) in [("booked for a player", 1), ("left if only while we are in", 2)] {
            let of: Vec<f64> = sums.values().map(|x| x[k] / x[0]).collect();
            let mean = of.iter().sum::<f64>() / n;
            println!("{kind:?}: {name}: {mean:+.3} ± {:.3} blinds a hand", (of.iter().map(|x| (x - mean).powi(2)).sum::<f64>() / (n - 1.0) / n).sqrt());
        }
        return;
    }
    let rows: Mutex<Vec<Row>> = Mutex::default();
    let seen = |x: SessionSeen<'_>| {
        let end = &x.hand.state;
        let seats = [0, 1].map(|id| x.ids.iter().position(|&y| y == id).expect("both sit there"));
        let left = (0..6).filter(|&p| !end.is_folded(p)).count();
        let booked = seats.map(|p| if left > 1 && !end.is_folded(p) { paid(end, p, ours.file(), salt) } else { 0.0 });
        let part = seats.map(|p| if left > 1 && !end.is_folded(p) { while_in(end, p, ours.file(), salt).1 } else { [0.0; 6] });
        let part = part.map(|x| (0..6).filter(|p| !seats.contains(p)).map(|p| x[p]).sum::<f64>() / 4.0);
        let won = seats.iter().map(|&p| x.hand.payouts[p] as f64).sum::<f64>() / config.big_blind as f64;
        rows.lock().expect("no thread has died").push((x.session, x.number, seats.iter().all(|&p| !end.is_folded(p)), booked, won, part));
    };
    play_sessions(&config, &[friend.clone()], &|_| std::iter::once(friend.clone()).chain(vec![plain.clone(); 4]).collect(), &seen).expect("a table");
    let mut rows = rows.into_inner().expect("no thread has died");
    rows.sort_by_key(|x| (x.0, x.1));
    let tell = |name: &str, some: &dyn Fn(&Row) -> f64| {
        let all: Vec<f64> = rows.iter().map(some).collect();
        let n = all.len() as f64;
        let mean = all.iter().sum::<f64>() / n;
        println!("{name}: {mean:+.3} ± {:.3} a hand", (all.iter().map(|x| (x - mean).powi(2)).sum::<f64>() / (n - 1.0) / n).sqrt());
    };
    println!("{} hands", rows.len());
    tell("both showed", &|x| x.2 as u8 as f64);
    tell("booked for the first friend, blinds", &|x| x.3[0]);
    tell("booked for the second friend, blinds", &|x| x.3[1]);
    tell("left for the first friend if only while a council is in", &|x| x.5[0]);
    tell("left for the second friend if only while a council is in", &|x| x.5[1]);
    tell("won by the two together, blinds", &|x| x.4);
    if let Some(path) = args.get("out") {
        let text: String = rows.iter().map(|x| format!("{},{},{},{:.3},{:.3},{:.3},{:.3},{:.3}\n", x.0, x.1, x.2 as u8, x.3[0], x.3[1], x.4, x.5[0], x.5[1])).collect();
        std::fs::write(path, format!("session,hand,both,first,second,won,first_in,second_in\n{text}")).expect("the rows are written");
    }
}
