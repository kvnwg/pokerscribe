//! The first half of an attack on the council with notes: somebody acts like a weak player for a while,
//! at a table with five councils, and the councils' notes are written down after some hands. `search lbr6`
//! then strikes at councils with those notes (`frozen=FILE@SESSION@HANDS`, `council::strategy`).
//!
//! ```text
//! warm --file 'FILE?tables=DIR&map=1' --council 'salt=1' --weak formula|amateur|learned|file|limps:N
//!      --tables N --seed N [--sessions N] [--hands 50,150,300] [--write 4] [--threads 4] --out FILE
//!      [--odds FILE] [--chips FILE]
//! ```
//!
//! `file` plays our own file and `limps:N` too, but in every Nth hand it limps where it can: the cheapest thing found
//! that our file never does. `--odds` writes, after each hand and for each council and each player, the logarithm of the
//! odds that the player isn't like our file, as the gate reads them. `--chips` writes what the player won, by session.
//!
//! It prints what acting weak costs: the chips of the weak player, over all sessions, up to each number of
//! hands. The notes of the first `--write` sessions are kept. Seeds: as for `lab`.

use std::collections::HashMap;
use std::sync::{Arc, Mutex};

use arena::{play_sessions, Agent, Player, SessionConfig, SessionSeen, View};
use council::agent::{heard, Listener, Named};
use council::notes::Notes;
use council::strategy::Frozen;
use nlhe::Action;

/// The first player of the exam's table: another one every session.
struct Weak {
    kind: exam::Kind,
    tables: u64,
    now: Option<Box<dyn Player>>,
}

/// Plays our own file, but limps in every so many hands: the first chance it gets.
struct Limps {
    file: Box<dyn Player>,
    every: Option<u32>,
    since: u32,
}

impl Player for Limps {
    fn begin_session(&mut self, session: u64) {
        self.since = 0;
        self.file.begin_session(session);
    }
    fn begin_hand(&mut self, view: &View<'_>) {
        self.since += 1;
        self.file.begin_hand(view)
    }
    fn act(&mut self, view: &View<'_>) -> Action {
        // the file is asked in any case, so that its dice stay in step
        let home = self.file.act(view);
        let s = blueprint::seat::visible_state(view);
        let limp = s.street() == nlhe::Street::Preflop && s.max_bet() == s.big_blind() && view.seat() != s.big_blind_seat();
        if limp && self.every.is_some_and(|n| self.since >= n) {
            self.since = 0;
            return Action::Call;
        }
        home
    }
}

impl Player for Weak {
    fn begin_session(&mut self, session: u64) {
        let table = exam::table(self.kind, self.tables, session).expect("a tuning seed");
        let mut now = table[0].player();
        now.begin_session(session);
        self.now = Some(now);
    }
    fn begin_hand(&mut self, view: &View<'_>) {
        self.now.as_mut().expect("a session").begin_hand(view)
    }
    fn act(&mut self, view: &View<'_>) -> Action {
        self.now.as_mut().expect("a session").act(view)
    }
}

fn main() {
    let words: Vec<String> = std::env::args().skip(1).collect();
    let args: HashMap<&str, &str> = words.chunks(2).map(|x| (x[0].trim_start_matches("--"), x[1].as_str())).collect();
    let get = |key: &str, usual: &'static str| args.get(key).copied().unwrap_or(usual);
    let number = |key: &str, usual: &'static str| get(key, usual).parse::<u64>().unwrap_or_else(|_| panic!("--{key}: a number"));
    let (seed, tables) = (number("seed", "0"), number("tables", "0"));
    assert!((1_317_111..=1_317_200).contains(&seed), "--seed: one of the council's");
    assert!((1_316_601..=1_316_700).contains(&tables), "--tables: a tuning seed");
    let who = get("weak", "").to_string();
    let every = who.strip_prefix("limps:").map(|n| n.parse::<u32>().expect("--weak limps:N"));
    let kind = exam::Kind::named(&who);
    assert!(kind.is_some() || every.is_some() || who == "file", "--weak: one of the exam's kinds, file or limps:N");
    let after: Vec<u32> = get("hands", "50,150,300").split(',').map(|x| x.parse().expect("--hands: numbers")).collect();
    let write = number("write", "4");
    let sep = if get("file", "").contains('?') { '&' } else { '?' };
    let name = format!("{}{sep}{}", get("file", ""), get("council", ""));
    let council = Arc::new(Named::parse(&name).and_then(|x| x.open()).unwrap_or_else(|e| panic!("{name}: {e}")));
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
                let all = notes.iter().map(|(about, notes)| format!("{session} {hands} {me} {about} {:.3}\n", sure(notes)));
                odds.lock().expect("no thread has died").extend(all);
            }
        })
    };
    let councils = heard("council", council, Some(hear));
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
    let plain = council::agent::agent("plain", plain);
    let weak = Agent::new("weak", move || match kind {
        Some(kind) => Box::new(Weak { kind, tables, now: None }) as Box<dyn Player>,
        None => Box::new(Limps { file: plain.player(), every, since: 0 }),
    });
    play_sessions(&config, &[weak], &|_| vec![councils.clone(); 5], &seen).expect("a table");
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
    let mut lines = std::mem::take(&mut *lines.lock().expect("no thread has died"));
    lines.sort();
    std::fs::write(get("out", "notes.txt"), lines.concat()).expect("the notes are written");
}
