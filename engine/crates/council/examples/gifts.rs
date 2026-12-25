//! What a player gives away, and how much of it can be seen: the test of "pay first with shown cards"
//! (docs/research/runs/council/PLAN.md). No council is at the table.
//!
//! ```text
//! gifts --file 'FILE?tables=DIR&map=1' --who formula,amateur,learned,file,limps:1,limps:1:20,file:STRANGER?...
//!       --tables N --seed N [--sessions N] [--hands 300] [--price 100] [--shown 400] [--threads 4] --out FILE
//! ```
//!
//! Each player of `--who` sits down with five copies of our file, all with the same cards. `limps:N:M` stops limping
//! after M hands; more ways of acting weak are in `players/mod.rs`.
//!
//! **The gift** of a decision: what our file's move is worth there (the average over its chances), minus what the
//! player's move is worth, played out with the player's own cards. Everybody plays on by our file. The others' cards
//! are drawn from what our file would hold after their moves. Their real cards would be wrong: a bluff would
//! count as a gift when it is called, and nobody would see the same bluff when it works.
//!
//! **The strict gift** counts a move only if it is worth less than every move our file would make there with that hand (a
//! chance of 5% or more, or of `--line`), and only by the difference to the worst of them. The clear gift is the same, if it is above two
//! errors of its own play-outs. **The gain** is the other way round: how much better the move is than the best of them. The account of
//! `pays=` holds the strict gifts less the gains, from hands with shown cards (`council::account`).
//!
//! One line a hand, in big blinds: the gift, the play-outs' own error in it, the strict and the clear gift, the gain, whether the
//! player's cards were shown at the end, and what the player won.

use std::collections::HashMap;
use std::sync::{Arc, Mutex};

use arena::{mix, play_sessions, Agent, Player, SessionConfig, SessionSeen};
use council::agent::{agent, Council, Named};
use council::account::{compare, WOULD};
use council::reading::Reading;
use nlhe::{Config, State};

#[path = "players/mod.rs"]
mod players;
use players::{Acts, How, Weak};

fn main() {
    let words: Vec<String> = std::env::args().skip(1).collect();
    let args: HashMap<&str, &str> = words.chunks(2).map(|x| (x[0].trim_start_matches("--"), x[1].as_str())).collect();
    let get = |key: &str, usual: &'static str| args.get(key).copied().unwrap_or(usual);
    let number = |key: &str, usual: &'static str| get(key, usual).parse::<u64>().unwrap_or_else(|_| panic!("--{key}: a number"));
    let (seed, tables) = (number("seed", "0"), number("tables", "0"));
    assert!([1_317_111..=1_317_200, 1_317_781..=1_317_800, 1_317_941..=1_317_980].iter().any(|x| x.contains(&seed)), "--seed: one of the council's");
    assert!((1_316_601..=1_316_700).contains(&tables), "--tables: a tuning seed");
    let open = |name: &str| {
        let name = format!("{name}{}kinds=none&notes=off&gate=off", if name.contains('?') { '&' } else { '?' });
        Arc::new(Named::parse(&name).and_then(|x| x.open()).unwrap_or_else(|e| panic!("{name}: {e}")))
    };
    let ours: Arc<Council> = open(get("file", ""));
    let plain = agent("plain", Arc::clone(&ours));
    let names: Vec<&str> = get("who", "").split(',').collect();
    let arms: Vec<Agent> = names
        .iter()
        .map(|&who| {
            let plain = plain.clone();
            if let Some(kind) = exam::Kind::named(who) {
                return Agent::new(who, move || Box::new(Weak { kind, tables, now: None }) as Box<dyn Player>);
            }
            if let Some((how, until)) = How::named(who) {
                return Agent::new(who, move || Box::new(Acts::new(plain.player(), how, until)));
            }
            match who.strip_prefix("file:") {
                Some(stranger) => agent("stranger", open(stranger)),
                None => {
                    assert_eq!(who, "file", "--who: nobody of that name");
                    plain
                }
            }
        })
        .collect();
    let config = SessionConfig {
        hands: number("hands", "300") as u32,
        threads: number("threads", "4") as usize,
        ..SessionConfig::new(seed, number("sessions", "100"))
    };
    let would: f64 = args.get("line").map_or(WOULD, |x| x.parse().expect("--line: a number"));
    let (price, more) = (number("price", "100"), number("shown", "400"));
    let game = Config::new(&[config.stack; 6], config.small_blind, config.big_blind, 0, 0).expect("a table");
    let lines: Mutex<Vec<(usize, u64, u64, String)>> = Mutex::default();
    let seen = |x: SessionSeen<'_>| {
        let us = x.ids.iter().position(|&id| id == 0).expect("the player sits somewhere");
        let end = &x.hand.state;
        let shown = !end.is_folded(us) && (0..6).any(|p| p != us && !end.is_folded(p));
        let mut at = State::new(&game, *end.deal()).expect("the same cards");
        let mut reading = Reading::default();
        // the gift, its variance, the strict and the clear one, and the gain
        let mut sum = [0.0; 5];
        for (k, m) in end.history().iter().enumerate() {
            if m.seat as usize == us {
                let n = if shown { more } else { price };
                let seed = mix(mix(x.seeds[us], 80), k as u64);
                let x = compare(&at, m.action, &mut reading, ours.file(), seed, n);
                let (strict, its) = x.gift(would);
                let clear = if strict > 2.0 * its.sqrt() { strict } else { 0.0 };
                let all = [x.mean, x.variance, strict, clear, x.gain(would)];
                sum.iter_mut().zip(all).for_each(|(sum, x)| *sum += x);
            }
            at.apply(m.action).expect("a legal move");
        }
        let bb = config.big_blind as f64;
        let name = if names[x.arm].starts_with("file:") { "stranger" } else { names[x.arm] };
        let [gift, variance, strict, clear, gain] = sum;
        let numbers = [gift, variance.sqrt(), strict, clear, gain].map(|x| format!("{:.4}", x / bb)).join(",");
        let won = x.hand.payouts[us] as f64 / bb;
        let line = format!("{name},{},{},{numbers},{},{won:.3}\n", x.session, x.number, shown as u8);
        lines.lock().expect("no thread has died").push((x.arm, x.session, x.number, line));
    };
    let from = std::time::Instant::now();
    play_sessions(&config, &arms, &|_| vec![plain.clone(); 5], &seen).expect("a table");
    let mut lines = lines.into_inner().expect("no thread has died");
    lines.sort_by_key(|x| (x.0, x.1, x.2));
    let text: String = lines.into_iter().map(|x| x.3).collect();
    std::fs::write(get("out", "gifts.csv"), format!("who,session,hand,gift,error,strict,clear,gain,shown,won\n{text}")).expect("the hands are written");
    println!("{} players, {} sessions of {} hands, {:.0} s", names.len(), config.sessions, config.hands, from.elapsed().as_secs_f64());
}
