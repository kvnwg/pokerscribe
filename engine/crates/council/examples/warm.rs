//! The first half of an attack on the council with notes: somebody acts like a weak player for a while,
//! at a table with five councils, and the councils' notes are written down after some hands. `search lbr6`
//! then strikes at councils with those notes (`frozen=FILE@SESSION@HANDS`, `council::strategy`).
//!
//! ```text
//! warm --file 'FILE?tables=DIR&map=1' --council 'salt=1' --weak formula|amateur|learned|file|limps:N
//!      --tables N --seed N [--sessions N] [--hands 50,150,300] [--write 4] [--threads 4] --out FILE
//!      [--odds FILE] [--chips FILE] [--councils 5] [--his 'FILE2?tables=DIR2&map=1' [--his-out FILE] [--acts-his 1]]
//! ```
//!
//! `file` plays our own file and `limps:N` too, but in every Nth hand it limps where it can: the cheapest thing found
//! that our file never does. `calls`, `stays` and `station` are other ways to act weak (`players/mod.rs`). `--odds` writes, after each hand and for each council and each player, the logarithm of the
//! odds that the player isn't like our file, as the gate reads them, and what the account holds. `--chips` writes what the player won, by session.
//!
//! `--councils N` with one of the exam's kinds: N councils, and the other seats are weak players of that kind too. So one sees what our own copies think of each other.
//!
//! `--council` may hold the words of a trial (`council::agent::Trial`). With `pull=` the notes hold the fitted models too.
//!
//! `--his`: another file, whose owner takes us for it. In every council's chair a council on that file listens too, which never acts, and its notes go into `--his-out`: what
//! the owner thinks that we have written down. With `--acts-his 1` the one who acts weak plays that file in between, no longer ours.
//!
//! It prints what acting weak costs: the chips of the weak player, over all sessions, up to each number of
//! hands. The notes of the first `--write` sessions are kept. Seeds: as for `lab`.

use std::collections::HashMap;
use std::sync::{Arc, Mutex};

use arena::{play_sessions, Agent, Player, SessionConfig, SessionSeen};
use council::agent::{heard, Listener, Named};
use council::notes::Notes;
use council::strategy::Frozen;

#[path = "players/ear.rs"]
mod ear;
#[path = "players/seeds.rs"]
mod seeds;
#[path = "players/mod.rs"]
mod players;
use players::{Acts, How, Weak};

fn main() {
    let words: Vec<String> = std::env::args().skip(1).collect();
    let args: HashMap<&str, &str> = words.chunks(2).map(|x| (x[0].trim_start_matches("--"), x[1].as_str())).collect();
    let get = |key: &str, usual: &'static str| args.get(key).copied().unwrap_or(usual);
    let number = |key: &str, usual: &'static str| get(key, usual).parse::<u64>().unwrap_or_else(|_| panic!("--{key}: a number"));
    let (seed, tables) = (number("seed", "0"), number("tables", "0"));
    assert!(seeds::ours(seed), "--seed: one of the council's");
    assert!((1_316_601..=1_316_700).contains(&tables), "--tables: a tuning seed");
    let who = get("weak", "").to_string();
    let acts = How::named(&who);
    let kind = exam::Kind::named(&who);
    assert!(kind.is_some() || acts.is_some() || who == "file", "--weak: one of the exam's kinds, file, or somebody who acts");
    let after: Vec<u32> = get("hands", "50,150,300").split(',').map(|x| x.parse().expect("--hands: numbers")).collect();
    let write = number("write", "4");
    let sep = if get("file", "").contains('?') { '&' } else { '?' };
    let name = format!("{}{sep}{}", get("file", ""), get("council", ""));
    let council = Arc::new(Named::open_on_trial(&name).unwrap_or_else(|e| panic!("{name}: {e}")));
    assert!(council.remembers(), "a council without notes has nothing to fool");
    let config = SessionConfig {
        hands: after.iter().copied().max().expect("--hands"),
        threads: number("threads", "4") as usize,
        ..SessionConfig::new(seed, number("sessions", "100"))
    };

    let lines: Arc<Mutex<Vec<String>>> = Arc::default();
    let odds: Arc<Mutex<Vec<String>>> = Arc::default();
    let hear: Listener = {
        let (after, lines, odds) = (after.clone(), Arc::clone(&lines), Arc::clone(&odds));
        let (kinds, wanted) = (council.library().len(), args.contains_key("odds"));
        Arc::new(move |session: u64, hands: u32, me: u32, notes: &HashMap<u32, Notes>| {
            if session < write && after.contains(&hands) {
                let all = notes.iter().map(|(&about, notes)| Frozen::line(session, hands, me, about, notes));
                lines.lock().expect("no thread has died").extend(all);
            }
            if wanted {
                let sure = |notes: &Notes| ((0..kinds).map(|kind| notes.odds(kind)).sum::<f64>() / kinds as f64).ln();
                let all = notes.iter().map(|(about, notes)| format!("{session} {hands} {me} {about} {:.3} {:.4}\n", sure(notes), notes.paid()));
                odds.lock().expect("no thread has died").extend(all);
            }
        })
    };
    let mut councils = heard("council", council, Some(hear));
    let of_his = |words: &str| Arc::new(Named::open_on_trial(&format!("{}&{words}", get("his", ""))).unwrap_or_else(|e| panic!("--his: {e}")));
    let his: Arc<Mutex<Vec<String>>> = Arc::default();
    if args.contains_key("his-out") {
        let (after, lines) = (after.clone(), Arc::clone(&his));
        let hear: Listener = Arc::new(move |session: u64, hands: u32, me: u32, notes: &HashMap<u32, Notes>| {
            if session < write && after.contains(&hands) {
                lines.lock().expect("no thread has died").extend(notes.iter().map(|(&about, notes)| Frozen::line(session, hands, me, about, notes)));
            }
        });
        councils = ear::with_ear(councils, heard("his", of_his(get("council", "")), Some(hear)));
    }
    let chips: Mutex<HashMap<u64, Vec<f64>>> = Mutex::default();
    let seen = |x: SessionSeen<'_>| {
        let us = x.ids.iter().position(|&id| id == 0).expect("the weak player sits somewhere");
        let mut chips = chips.lock().expect("no thread has died");
        let sums = chips.entry(x.session).or_insert_with(|| vec![0.0; after.len()]);
        for (sum, _) in sums.iter_mut().zip(&after).filter(|(_, &hands)| x.number < hands as u64) {
            *sum += x.hand.payouts[us] as f64 / config.big_blind as f64;
        }
    };
    let plain = Arc::new(Named::parse(&format!("{}{sep}kinds=none&notes=off&gate=off", get("file", ""))).and_then(|x| x.open()).expect("the file"));
    let plain = council::agent::agent("plain", if number("acts-his", "0") == 1 { of_his("kinds=none&notes=off&gate=off") } else { plain });
    let weak = Agent::new("weak", move || match (kind, acts) {
        (Some(kind), _) => Box::new(Weak { kind, tables, now: None }) as Box<dyn Player>,
        (_, Some((how, until))) => Box::new(Acts::new(plain.player(), how, until)),
        _ => plain.player(),
    });
    let few = number("councils", "5") as usize;
    assert!(few == 5 || few < 5 && kind.is_some(), "--councils: fewer than five sit with one of the exam's kinds");
    // The first player of a table is the one of `Weak`.
    let rest = |session: u64| -> Vec<Agent> { kind.map_or(vec![], |kind| exam::table(kind, tables, session).expect("a tuning seed").into_iter().skip(1).take(5 - few).collect()) };
    play_sessions(&config, &[weak], &|session| [vec![councils.clone(); few], rest(session)].concat(), &seen).expect("a table");
    let chips = chips.into_inner().expect("no thread has died");
    for (k, hands) in after.iter().enumerate() {
        let all: Vec<f64> = chips.values().map(|x| x[k]).collect();
        let n = all.len() as f64;
        let mean = all.iter().sum::<f64>() / n;
        let se = (all.iter().map(|x| (x - mean).powi(2)).sum::<f64>() / (n - 1.0) / n).sqrt();
        println!("{} for {hands} hands: {mean:+.1} ± {se:.1} big blinds over {n} sessions", get("weak", ""));
    }
    if let Some(path) = args.get("chips") {
        let mut rows: Vec<(u64, Vec<f64>)> = chips.into_iter().collect();
        rows.sort_by_key(|x| x.0);
        let rows: Vec<String> = rows.iter().map(|(session, x)| format!("{session} {}\n", x.iter().map(f64::to_string).collect::<Vec<_>>().join(" "))).collect();
        std::fs::write(path, rows.concat()).expect("the chips are written");
    }
    if let Some(path) = args.get("odds") {
        std::fs::write(path, odds.lock().expect("no thread has died").concat()).expect("the odds are written");
    }
    let write = |path: &str, lines: &Mutex<Vec<String>>| {
        let mut lines = std::mem::take(&mut *lines.lock().expect("no thread has died"));
        lines.sort();
        std::fs::write(path, lines.concat()).expect("the notes are written");
    };
    write(get("out", "notes.txt"), &lines);
    if let Some(path) = args.get("his-out") {
        write(path, &his);
    }
}
