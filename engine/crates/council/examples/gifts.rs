//! What a player gives away, and how much of it can be seen: the test of "pay first with shown cards"
//! (docs/research/runs/council/PLAN.md). No council is at the table.
//!
//! ```text
//! gifts --file 'FILE?tables=DIR&map=1' --who formula,amateur,learned,file,limps:1,limps:1:20,file:STRANGER?...
//!       --tables N --seed N [--sessions N] [--hands 300] [--price 100] [--shown 400] [--threads 4] --out FILE
//! ```
//!
//! Each player of `--who` sits down with five copies of our file, all with the same cards. `limps:N:M` stops limping
//! after M hands.
//!
//! **The gift** of a decision: what our file's move is worth there (the average over its chances), minus what the
//! player's move is worth, played out with the player's own cards. Everybody plays on by our file. The others' cards
//! are drawn from what our file would hold after their moves. Their real cards would be wrong: a bluff would
//! count as a gift when it is called, and nobody would see the same bluff when it works.
//!
//! **The strict gift** counts a move only if it is worth less than every move our file would make there with that hand (a
//! chance of 5% or more), and only by the difference to the worst of them. The clear gift is the same, if it is above two
//! errors of its own play-outs.
//!
//! One line a hand, in big blinds: the gift, the play-outs' own error in it, the strict and the clear gift, whether the
//! player's cards were shown at the end, and what the player won.

use std::collections::HashMap;
use std::sync::{Arc, Mutex};

use arena::{mix, play_sessions, Agent, Player, SessionConfig, SessionSeen};
use council::agent::{agent, Council, Named};
use council::dice::Dice;
use council::playout::{against_copies, dealt, lost};
use council::reading::Reading;
use council::File;
use lbr::{ActionProbs, PublicState};
use nlhe::{Action, Config, State};

#[path = "players/mod.rs"]
mod players;
use players::{Limps, Weak};

/// A move of our file with less chance than this isn't one it would make, for the strict book.
const WOULD: f64 = 0.05;

/// What a move gives away, in chips.
#[derive(Clone, Copy, Default)]
struct Gift {
    /// Against the average of our file's moves, and this figure's variance.
    mean: f64,
    variance: f64,
    /// Against the worst move our file would make, 0 if the move isn't worse than that one.
    strict: f64,
    /// The same, but 0 unless it is more than two errors of its own play-outs.
    clear: f64,
}

/// What `did` gives away at `s`, over `n` deals.
fn gift(s: &State, did: Action, reading: &mut Reading, file: &dyn File, seed: u64, n: u64) -> Gift {
    let us = s.current_player().expect("a decision");
    reading.follow(s, us, file);
    let mut probs = ActionProbs::new();
    file.chances(&PublicState::new(s), s.hole_cards(us), &mut probs);
    let all: f64 = probs.as_slice().iter().map(|x| x.1.max(0.0)).sum();
    let mut moves: Vec<(Action, f64)> = probs.as_slice().iter().map(|x| (x.0, x.1.max(0.0) / all)).filter(|x| x.1 > 1e-9).collect();
    if moves.len() == 1 && moves[0].0 == did {
        return Gift::default();
    }
    let own = moves.iter().position(|x| x.0 == did).unwrap_or(moves.len());
    if own == moves.len() {
        moves.push((did, 0.0));
    }
    let (table, _) = reading.table(s, &[]);
    let mut worth = vec![0.0; moves.len()];
    let (mut sum, mut squares) = (0.0, 0.0);
    // by move of the file: what the player's move is worth less, and its square
    let mut less = vec![(0.0, 0.0); moves.len()];
    for hand in 0..n {
        let deal = dealt(s, us, &table.live, &mut Dice::new(mix(seed, hand)), |k, _| &table.copies[k]);
        for (worth, &(action, _)) in worth.iter_mut().zip(&moves) {
            *worth = if action == Action::Fold {
                lost(s, us)
            } else {
                let mut after = deal.clone();
                after.apply(action).expect("a legal move");
                against_copies(after, us, file, mix(seed ^ 0xABCD, hand), &mut probs)
            };
        }
        let mut one = 0.0;
        for ((x, &w), &(_, chance)) in less.iter_mut().zip(&worth).zip(&moves) {
            let d = w - worth[own];
            one += chance * d;
            x.0 += d;
            x.1 += d * d;
        }
        sum += one;
        squares += one * one;
    }
    let n = n as f64;
    let read = |(sum, squares): (f64, f64)| (sum / n, (squares / n - (sum / n).powi(2)) / (n - 1.0));
    let (mean, variance) = read((sum, squares));
    let would = less.iter().zip(&moves).filter(|x| x.1 .1 >= WOULD).map(|x| read(*x.0));
    let (strict, its) = would.min_by(|a, b| a.0.total_cmp(&b.0)).expect("a move our file would make");
    let strict = strict.max(0.0);
    Gift { mean, variance, strict, clear: if strict > 2.0 * its.sqrt() { strict } else { 0.0 } }
}

fn main() {
    let words: Vec<String> = std::env::args().skip(1).collect();
    let args: HashMap<&str, &str> = words.chunks(2).map(|x| (x[0].trim_start_matches("--"), x[1].as_str())).collect();
    let get = |key: &str, usual: &'static str| args.get(key).copied().unwrap_or(usual);
    let number = |key: &str, usual: &'static str| get(key, usual).parse::<u64>().unwrap_or_else(|_| panic!("--{key}: a number"));
    let (seed, tables) = (number("seed", "0"), number("tables", "0"));
    assert!((1_317_111..=1_317_200).contains(&seed), "--seed: one of the council's");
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
            if let Some(limps) = who.strip_prefix("limps:") {
                let mut numbers = limps.split(':').map(|x| x.parse::<u32>().expect("limps:N or limps:N:M"));
                let (every, until) = (numbers.next(), numbers.next().unwrap_or(u32::MAX));
                return Agent::new(who, move || Box::new(Limps { file: plain.player(), every, since: 0, until, hands: 0 }));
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
    let (price, more) = (number("price", "100"), number("shown", "400"));
    let game = Config::new(&[config.stack; 6], config.small_blind, config.big_blind, 0, 0).expect("a table");
    let lines: Mutex<Vec<(usize, u64, u64, String)>> = Mutex::default();
    let seen = |x: SessionSeen<'_>| {
        let us = x.ids.iter().position(|&id| id == 0).expect("the player sits somewhere");
        let end = &x.hand.state;
        let shown = !end.is_folded(us) && (0..6).any(|p| p != us && !end.is_folded(p));
        let mut at = State::new(&game, *end.deal()).expect("the same cards");
        let mut reading = Reading::default();
        let mut sum = Gift::default();
        for (k, m) in end.history().iter().enumerate() {
            if m.seat as usize == us {
                let n = if shown { more } else { price };
                let gift = gift(&at, m.action, &mut reading, ours.file(), mix(mix(x.seeds[us], 80), k as u64), n);
                sum.mean += gift.mean;
                sum.variance += gift.variance;
                sum.strict += gift.strict;
                sum.clear += gift.clear;
            }
            at.apply(m.action).expect("a legal move");
        }
        let bb = config.big_blind as f64;
        let name = if names[x.arm].starts_with("file:") { "stranger" } else { names[x.arm] };
        let line = format!(
            "{name},{},{},{:.4},{:.4},{:.4},{:.4},{},{:.3}\n",
            x.session,
            x.number,
            sum.mean / bb,
            sum.variance.sqrt() / bb,
            sum.strict / bb,
            sum.clear / bb,
            shown as u8,
            x.hand.payouts[us] as f64 / bb
        );
        lines.lock().expect("no thread has died").push((x.arm, x.session, x.number, line));
    };
    let from = std::time::Instant::now();
    play_sessions(&config, &arms, &|_| vec![plain.clone(); 5], &seen).expect("a table");
    let mut lines = lines.into_inner().expect("no thread has died");
    lines.sort_by_key(|x| (x.0, x.1, x.2));
    let text: String = lines.into_iter().map(|x| x.3).collect();
    std::fs::write(get("out", "gifts.csv"), format!("who,session,hand,gift,error,strict,clear,shown,won\n{text}")).expect("the hands are written");
    println!("{} players, {} sessions of {} hands, {:.0} s", names.len(), config.sessions, config.hands, from.elapsed().as_secs_f64());
}
