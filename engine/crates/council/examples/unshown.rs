//! What a player gives away, by street and by whether the cards were turned up at the end: step 1 of
//! `docs/research/runs/council/unshown/README.md`. No council is at the table.
//!
//! ```text
//! unshown --file 'FILE?tables=DIR&map=1' --who formula|amateur|learned|gut|folk|file|limps:1|...|file:STRANGER?...
//!         --tables N --seed N [--first 0] [--sessions N] [--hands 300] [--price 100] [--threads 4] --out FILE
//! ```
//!
//! A weak kind sits as in the exam: five of it beside our file, and every one of the five is counted. Anybody else sits alone beside five copies of our
//! file. The gifts are the account's (`council::account`): the strict one and the gain, priced with the player's own cards.
//!
//! One line a decision: session, player, hand, the player's how manieth decision of the hand, street, the player's place (0: the button) and starting hand (0 the
//! best of 169), what everybody did before (preflop only), the move and its size in big blinds, the average gift and its variance, the strict gift, the gain, all in big
//! blinds, and whether the cards were shown at the end. Printed: what the player in question wins less than our file on the same cards, in chips.

use std::collections::HashMap;
use std::io::Write;
use std::sync::{Arc, Mutex};

use arena::{mix, play_sessions, Agent, SessionConfig, SessionSeen};
use council::account::{compare, WOULD};
use council::agent::{agent, Council, Named};
use council::cards::Starts;
use council::reading::Reading;
use gut::Gut;
use nlhe::{Action, Config, State, Street};

#[path = "players/mod.rs"]
#[allow(dead_code)]
mod players;
#[path = "players/seeds.rs"]
mod seeds;
use players::{Acts, How};

/// The moves before the flop, for everybody to see: seat by seat from the first to act, `f`, `c`, `x` or the raise in tenths of a big blind.
fn line(s: &State) -> String {
    let bb = s.big_blind() as f64;
    let word = |a: Action| match a {
        Action::Fold => "f".into(),
        Action::Check => "x".into(),
        Action::Call => "c".into(),
        Action::RaiseTo(to) => format!("r{:.0}", 10.0 * to as f64 / bb),
    };
    s.history().iter().map(|m| word(m.action)).collect::<Vec<String>>().join("-")
}

fn main() {
    let words: Vec<String> = std::env::args().skip(1).collect();
    let args: HashMap<&str, &str> = words.chunks(2).map(|x| (x[0].trim_start_matches("--"), x[1].as_str())).collect();
    let get = |key: &str, usual: &'static str| args.get(key).copied().unwrap_or(usual);
    let number = |key: &str, usual: &'static str| get(key, usual).parse::<u64>().unwrap_or_else(|_| panic!("--{key}: a number"));
    let (seed, tables, price) = (number("seed", "0"), number("tables", "0"), number("price", "100"));
    assert!(seeds::ours(seed), "--seed: one of the council's");
    let open = |name: &str| {
        let name = format!("{name}{}kinds=none&notes=off&gate=off", if name.contains('?') { '&' } else { '?' });
        Arc::new(Named::parse(&name).and_then(|x| x.open()).unwrap_or_else(|e| panic!("{name}: {e}")))
    };
    let ours: Arc<Council> = open(get("file", ""));
    let plain = agent("plain", Arc::clone(&ours));
    let who = get("who", "file");
    let kind = exam::Kind::named(who);
    let (gut, folk) = (who == "gut", who == "folk");
    if gut || kind.is_some() {
        assert!((1_316_601..=1_316_700).contains(&tables), "--tables: a tuning seed");
    }
    if folk {
        assert!(folk::Range::Tuning.seeds().contains(&tables), "--tables: a tuning seed of the folk");
    }
    let weak = gut || folk || kind.is_some();
    let arm = if weak {
        plain.clone()
    } else if let Some((how, until)) = How::named(who) {
        let plain = plain.clone();
        Agent::new(who, move || Box::new(Acts::new(plain.player(), how, until)))
    } else if let Some(stranger) = who.strip_prefix("file:") {
        agent("stranger", open(stranger))
    } else {
        assert_eq!(who, "file", "--who: nobody of that name");
        plain.clone()
    };
    let table = |session: u64| -> Vec<Agent> {
        match kind {
            Some(kind) => exam::table(kind, tables, session).expect("a tuning seed"),
            None if folk => folk::table(tables, session).expect("a tuning seed"),
            None if gut => (0..5).map(|seat| Agent::of("gut", Gut::new(gut::tables::traits(tables, session, seat)))).collect(),
            None => vec![plain.clone(); 5],
        }
    };
    let config = SessionConfig {
        first: number("first", "0"),
        hands: number("hands", "300") as u32,
        threads: number("threads", "4") as usize,
        ..SessionConfig::new(seed, number("sessions", "30"))
    };
    let game = Config::new(&[config.stack; 6], config.small_blind, config.big_blind, 0, 0).expect("a table");
    let lines: Mutex<Vec<(u64, u64, String)>> = Mutex::default();
    let seen = |x: SessionSeen<'_>| {
        if x.arm > 0 {
            return;
        }
        let end = &x.hand.state;
        let bb = config.big_blind as f64;
        let mut text = String::new();
        for seat in (0..6).filter(|&p| (x.ids[p] != 0) == weak) {
            let shown = !end.is_folded(seat) && (0..6).any(|p| p != seat && !end.is_folded(p));
            let start = Starts::get().start[Starts::get().at(end.hole_cards(seat))];
            let place = (seat + 6 - end.button()) % 6;
            let mut at = State::new(&game, *end.deal()).expect("the same cards");
            let (mut reading, mut turn) = (Reading::default(), 0);
            for (k, m) in end.history().iter().enumerate() {
                if m.seat as usize == seat {
                    let y = compare(&at, m.action, &mut reading, ours.file(), mix(mix(x.seeds[seat], 80), k as u64), price);
                    let street = at.street().index();
                    let before = if at.street() == Street::Preflop { line(&at) } else { String::new() };
                    let (word, size) = match m.action {
                        Action::Fold => ('f', 0.0),
                        Action::Check => ('x', 0.0),
                        Action::Call => ('c', 0.0),
                        Action::RaiseTo(to) => ('r', to as f64 / bb),
                    };
                    let numbers = [y.mean / bb, y.variance / bb / bb, y.gift(WOULD).0 / bb, y.gain(WOULD) / bb].map(|x| format!("{x:.4}")).join(",");
                    text += &format!(
                        "{},{},{},{turn},{street},{place},{start},{before},{word},{size:.2},{numbers},{}\n",
                        x.session, x.ids[seat], x.number, shown as u8
                    );
                    turn += 1;
                }
                at.apply(m.action).expect("a legal move");
            }
        }
        lines.lock().expect("no thread has died").push((x.session, x.number, text));
    };
    let from = std::time::Instant::now();
    // the plain file on the same cards beside it: what the way to play really costs
    let rows = play_sessions(&config, &[arm, plain.clone()], &table, &seen).expect("a table");
    let mut lines = lines.into_inner().expect("no thread has died");
    lines.sort_by_key(|x| (x.0, x.1));
    let mut out = std::io::BufWriter::new(std::fs::File::create(get("out", "unshown.csv")).expect("a file"));
    writeln!(out, "session,player,hand,turn,street,place,start,before,move,size,gift,variance,strict,gain,shown").expect("written");
    lines.iter().for_each(|x| out.write_all(x.2.as_bytes()).expect("written"));
    let lost: Vec<f64> = rows.iter().map(|x| (x.bb_per_100[1] - x.bb_per_100[0]) * config.hands as f64 / 100.0).collect();
    let (n, mean) = (lost.len() as f64, lost.iter().sum::<f64>() / lost.len() as f64);
    let error = (lost.iter().map(|x| (x - mean).powi(2)).sum::<f64>() / (n - 1.0) / n).sqrt();
    println!("{who}: {mean:.1} ± {error:.1} big blinds a session less than our file in the same seat");
    println!("{who}: {} sessions of {} hands, {:.0} s", config.sessions, config.hands, from.elapsed().as_secs_f64());
}
