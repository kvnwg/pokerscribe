//! What a player gives away, and how rarely we let such a hand come to its end: step 2b of `docs/research/runs/council/unshown/README.md`. No council is at the table.
//!
//! ```text
//! unshown_own --file 'FILE?tables=DIR&map=1' --who formula|...|file|limps:1|...|file:STRANGER?... --tables N --seed N [--first 0] [--sessions N] [--hands 300]
//!             [--price 100] [--threads 4] --out FILE
//! ```
//!
//! Tables, players and gifts as in `unshown`. "We" are our file in one seat: beside a weak kind its only one, beside anybody else one of the five copies.
//!
//! One line for each hand of a counted player in which a gift or a gain was found: session, player, hand, whether the cards were shown at the end, the gifts, our
//! decisions after the player's first one, as long as the player was in. A gift: its place among the hand's moves, street, strict gift and gain in big blinds. One of our decisions: its
//! place, street, the chances of our range to fold, to check or call, and to bet or raise, with the player's own cards out of it, what we did (`f`, `p`, `a`), and how many others were in
//! beside the two of us.

use std::collections::HashMap;
use std::io::Write;
use std::sync::{Arc, Mutex};

use arena::{mix, play_sessions, Agent, SessionConfig, SessionSeen};
use council::account::{compare, WOULD};
use council::agent::{agent, Council, Named};
use council::cards::{mask, Starts, HANDS};
use council::reading::Reading;
use council::File;
use gut::Gut;
use lbr::{ActionProbs, PublicState};
use nlhe::{Action, Config, State};

#[path = "players/mod.rs"]
#[allow(dead_code)]
mod players;
#[path = "players/seeds.rs"]
mod seeds;
use players::{Acts, How};

/// One of our decisions, as somebody sees it who knows everything but our cards.
struct Ours {
    place: usize,
    street: usize,
    /// By two-card hand: how likely we hold it and came here (0 with a card of the board), and the chances of the three kinds of move with it.
    weights: Vec<f64>,
    chances: Vec<[f64; 3]>,
    did: usize,
    live: u32,
}

/// Fold, check or call, bet or raise.
fn sort(a: Action) -> usize {
    match a {
        Action::Fold => 0,
        Action::Check | Action::Call => 1,
        Action::RaiseTo(_) => 2,
    }
}

/// Our decisions in a hand, `us` being our seat.
fn ours(end: &State, game: &Config, us: usize, file: &dyn File) -> Vec<Ours> {
    let hands = &Starts::get().hands;
    let mut at = State::new(game, *end.deal()).expect("the same cards");
    let mut weights = vec![1.0; HANDS];
    let mut out = vec![];
    let mut probs = ActionProbs::new();
    for (place, m) in end.history().iter().enumerate() {
        if m.seat as usize == us {
            let board = mask(at.board());
            let public = PublicState::new(&at);
            let mut chances = vec![[0.0; 3]; HANDS];
            let mut same = vec![0.0; HANDS];
            for (i, hand) in hands.iter().enumerate() {
                if board & mask(hand) != 0 {
                    weights[i] = 0.0;
                }
                if weights[i] <= 0.0 {
                    continue;
                }
                probs.clear();
                file.chances(&public, *hand, &mut probs);
                let all: f64 = probs.as_slice().iter().map(|x| x.1.max(0.0)).sum();
                for &(a, x) in probs.as_slice() {
                    chances[i][sort(a)] += x.max(0.0) / all;
                    same[i] += if a == m.action { x.max(0.0) / all } else { 0.0 };
                }
            }
            let live = (0..6).filter(|&p| p != us && !at.is_folded(p)).count() as u32;
            out.push(Ours { place, street: at.street().index(), weights: weights.clone(), chances, did: sort(m.action), live });
            weights.iter_mut().zip(same).for_each(|(w, x)| *w *= x);
        }
        at.apply(m.action).expect("a legal move");
    }
    out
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
    let ours_file: Arc<Council> = open(get("file", ""));
    let plain = agent("plain", Arc::clone(&ours_file));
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
        let us = x.ids.iter().position(|&id| id == if weak { 0 } else { 1 }).expect("we sit somewhere");
        let mut own: Option<Vec<Ours>> = None;
        for seat in (0..6).filter(|&p| (x.ids[p] != 0) == weak) {
            let shown = !end.is_folded(seat) && (0..6).any(|p| p != seat && !end.is_folded(p));
            let mut at = State::new(&game, *end.deal()).expect("the same cards");
            let mut reading = Reading::default();
            let (mut gifts, mut first, mut last) = (vec![], None, end.history().len());
            for (k, m) in end.history().iter().enumerate() {
                if m.seat as usize == seat {
                    let y = compare(&at, m.action, &mut reading, ours_file.file(), mix(mix(x.seeds[seat], 80), k as u64), price);
                    let (gift, gain) = (y.gift(WOULD).0 / bb, y.gain(WOULD) / bb);
                    first = first.or(Some(k));
                    if m.action == Action::Fold {
                        last = k;
                    }
                    if gift + gain > 0.0 {
                        gifts.push(format!("{k}:{}:{gift:.4}:{gain:.4}", at.street().index()));
                    }
                }
                at.apply(m.action).expect("a legal move");
            }
            if gifts.is_empty() {
                continue;
            }
            let own = own.get_or_insert_with(|| ours(end, &game, us, ours_file.file()));
            let (first, dead) = (first.expect("a gift is a move"), mask(&end.hole_cards(seat)));
            let after = own.iter().filter(|o| o.place > first && o.place < last).map(|o| {
                let mut sums = [0.0; 3];
                for (i, _) in Starts::get().hands.iter().enumerate().filter(|(i, h)| o.weights[*i] > 0.0 && dead & mask(&h[..]) == 0) {
                    sums.iter_mut().zip(o.chances[i]).for_each(|(sum, x)| *sum += o.weights[i] * x);
                }
                let all = sums.iter().sum::<f64>().max(f64::MIN_POSITIVE);
                let [f, p, a] = sums.map(|x| x / all);
                format!("{}:{}:{f:.4}:{p:.4}:{a:.4}:{}:{}", o.place, o.street, ["f", "p", "a"][o.did], o.live - 1)
            });
            let after: Vec<String> = after.collect();
            text += &format!("{},{},{},{},{},{}\n", x.session, x.ids[seat], x.number, shown as u8, gifts.join(" "), after.join(" "));
        }
        lines.lock().expect("no thread has died").push((x.session, x.number, text));
    };
    let from = std::time::Instant::now();
    // the plain file on the same cards beside it: what the way to play really costs
    let rows = play_sessions(&config, &[arm, plain.clone()], &table, &seen).expect("a table");
    let mut lines = lines.into_inner().expect("no thread has died");
    lines.sort_by_key(|x| (x.0, x.1));
    let mut out = std::io::BufWriter::new(std::fs::File::create(get("out", "unshown_own.csv")).expect("a file"));
    writeln!(out, "session,player,hand,shown,gifts,ours").expect("written");
    lines.iter().for_each(|x| out.write_all(x.2.as_bytes()).expect("written"));
    let lost: Vec<f64> = rows.iter().map(|x| (x.bb_per_100[1] - x.bb_per_100[0]) * config.hands as f64 / 100.0).collect();
    let (n, mean) = (lost.len() as f64, lost.iter().sum::<f64>() / lost.len() as f64);
    let error = (lost.iter().map(|x| (x - mean).powi(2)).sum::<f64>() / (n - 1.0) / n).sqrt();
    println!("{who}: {mean:.1} ± {error:.1} big blinds a session less than our file in the same seat");
    println!("{who}: {} sessions of {} hands, {:.0} s", config.sessions, config.hands, from.elapsed().as_secs_f64());
}
