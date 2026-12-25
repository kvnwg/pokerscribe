//! How often the file under the council has no stored answer, and so how often the council is quiet
//! (`council::gaps`). The plain file sits at a table, and every hand is read again afterwards: no council plays.
//!
//! ```text
//! gaps --file 'plcp:FILE?tables=DIR' --table formula|amateur|learned|stations|copies --tables N --seed N
//!      [--sessions 40] [--hands 300] [--threads 4]
//! ```
//!
//! `--tables` is the exam's seed for the weak players and `--seed` the council's own for the cards, as in `lab`.
//! `stations` are five players who only check and call, `copies` five of the file itself.

use std::collections::HashMap;
use std::sync::{Arc, Mutex};

use arena::{play_sessions, Agent, SessionConfig, SessionSeen};
use council::agent::{agent, Council, Named};
use council::fixed::{turned, Followed};
use lbr::PublicState;
use nlhe::{Config, State};

/// The shares of a player's hands above which the council might be quiet.
const SHARES: [f64; 9] = [0.0, 0.001, 0.01, 0.02, 0.05, 0.1, 0.2, 0.5, 0.9];

#[derive(Clone, Copy, Default)]
struct Count {
    /// Our decisions, and those with no stored answer for our own hand.
    decisions: u64,
    ours: u64,
    /// By share: decisions at which somebody still in has moved in a bigger gap.
    quiet: [u64; SHARES.len()],
    /// The two together.
    either: [u64; SHARES.len()],
    /// Hands of the others in which they moved at all, and by share those with a bigger gap.
    hands: u64,
    read: [u64; SHARES.len()],
}

fn main() {
    let mut args: HashMap<String, String> = HashMap::new();
    let mut words = std::env::args().skip(1);
    while let Some(key) = words.next() {
        let value = words.next().unwrap_or_else(|| panic!("{key} needs a value"));
        args.insert(key.trim_start_matches("--").into(), value);
    }
    let get = |key: &str, usual: &str| args.get(key).cloned().unwrap_or(usual.into());
    let number = |key: &str, usual: &str| get(key, usual).parse::<u64>().unwrap_or_else(|_| panic!("--{key}: a number"));
    let name = get("file", "");
    let file = Named::parse(&name).and_then(|named| named.open_file()).unwrap_or_else(|e| panic!("{e}"));
    let none = Named::parse("x?kinds=none&notes=off&gate=off&salt=1&home=seat").expect("options").options;
    let plain = agent("plain", Arc::new(Council::new(Arc::clone(&file), none)));
    let (seed, weak, table) = (number("seed", "0"), number("tables", "0"), get("table", ""));
    assert!([1_317_111..=1_317_200, 1_317_781..=1_317_800, 1_317_941..=1_317_980].iter().any(|x| x.contains(&seed)), "--seed: one of the council's");
    let kind = exam::Kind::named(&table);
    assert!(kind.is_none() || (1_316_601..=1_316_700).contains(&weak), "--tables: a tuning seed");
    let five = |session: u64| -> Vec<Agent> {
        match (kind, table.as_str()) {
            (Some(kind), _) => exam::table(kind, weak, session).expect("a tuning seed"),
            (_, "stations") => vec![arena::bots::builtin("call").expect("a bot"); 5],
            (_, "copies") => vec![plain.clone(); 5],
            _ => panic!("--table: no table {table}"),
        }
    };
    let config = SessionConfig {
        hands: number("hands", "300") as u32,
        threads: number("threads", "4") as usize,
        ..SessionConfig::new(seed, number("sessions", "40"))
    };
    let game = Config::new(&[config.stack; 6], config.small_blind, config.big_blind, 0, 0).expect("a table");
    let all: Mutex<Count> = Mutex::default();
    let seen = |x: SessionSeen<'_>| {
        let us = x.ids.iter().position(|&id| id == 0).expect("we sit somewhere");
        let mut count = Count::default();
        let mut followed = Followed::default();
        let mut at = turned(&State::new(&game, *x.hand.state.deal()).expect("the same cards"));
        for m in x.hand.state.history() {
            if m.seat as usize == us {
                followed.follow(&at, us);
                let mut ours = [false];
                file.unstored(&PublicState::new(&at), &[at.hole_cards(us)], &mut ours);
                let live = (0..6).filter(|&p| p != us && !at.is_folded(p));
                let gap = live.map(|p| followed.gap(&*file, p)).fold(0.0, f64::max);
                count.decisions += 1;
                count.ours += ours[0] as u64;
                for (k, share) in SHARES.iter().enumerate() {
                    count.quiet[k] += (gap > *share) as u64;
                    count.either[k] += (gap > *share || ours[0]) as u64;
                }
            }
            at.apply(m.action).expect("a legal move");
        }
        followed.follow(&at, us);
        for p in (0..6).filter(|&p| p != us && x.hand.state.history().iter().any(|m| m.seat as usize == p)) {
            let gap = followed.gap(&*file, p);
            count.hands += 1;
            SHARES.iter().zip(&mut count.read).for_each(|(share, n)| *n += (gap > *share) as u64);
        }
        let mut all = all.lock().expect("no thread has died");
        all.decisions += count.decisions;
        all.ours += count.ours;
        all.hands += count.hands;
        for k in 0..SHARES.len() {
            all.quiet[k] += count.quiet[k];
            all.either[k] += count.either[k];
            all.read[k] += count.read[k];
        }
    };
    let rows = play_sessions(&config, std::slice::from_ref(&plain), &five, &seen).expect("a table");
    let all = *all.lock().expect("no thread has died");
    let of = |a: u64, b: u64| 100.0 * a as f64 / b.max(1) as f64;
    println!(
        "{table}, tables {weak}, cards {seed}: {} hands, {} decisions of ours, {:.3}% without a stored answer; {} hands of others",
        rows.len() as u64 * config.hands as u64, all.decisions, of(all.ours, all.decisions), all.hands
    );
    println!("a gap in more than | decisions, others' moves | decisions, ours or others' | hands of others");
    for (k, share) in SHARES.iter().enumerate() {
        let [quiet, either] = [all.quiet[k], all.either[k]].map(|n| of(n, all.decisions));
        println!("{:16.1}% | {quiet:.3}% | {either:.3}% | {:.3}%", 100.0 * share, of(all.read[k], all.hands));
    }
}
