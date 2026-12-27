//! How often does a council start from the plain file under its patch (`patch-open=plain`) at the weak tables, and against how many hands of one and the same player?
//! For `docs/research/runs/preflop_search/README.md`, part 9: it says what `patch-hands=N` leaves of it.
//!
//! ```text
//! patch_hands --bot 'council:FILE?...&patch=PATCH&patch-open=plain' --table formula|amateur|learned [--tables 1316671] --seed N [--first 0] --sessions N [--hands 300] [--threads 4]
//! ```
//!
//! One council with five weak players, whole sessions. A row for each session: the hands with an open council, those that started from the file under the patch, and by player in how many hands that was
//! against him, the most first. Seeds: the block `patch-open`.

use std::collections::HashMap;
use std::sync::{Arc, Mutex};

use arena::{play_sessions, SessionConfig, SessionSeen};
use council::notes::Notes;

fn main() {
    let words: Vec<String> = std::env::args().skip(1).collect();
    let args: HashMap<&str, &str> = words.chunks(2).map(|x| (x[0].trim_start_matches("--"), x[1].as_str())).collect();
    let need = |key: &str| *args.get(key).unwrap_or_else(|| panic!("--{key} is needed"));
    let number = |key: &str, or: u64| args.get(key).map_or(or, |x| x.parse().unwrap_or_else(|_| panic!("--{key}: a number")));
    let seed: u64 = need("seed").parse().expect("--seed: a number");
    assert!((1_320_061..=1_320_080).contains(&seed), "--seed: one of the block patch-open");
    let kind = exam::Kind::named(need("table")).expect("--table: one of the exam's kinds");
    let tables = number("tables", 1_316_671);
    assert!((1_316_601..=1_316_700).contains(&tables), "--tables: a tuning seed");
    let council = search::agents::council_named(need("bot"), 0).expect("--bot: a council").unwrap_or_else(|e| panic!("{e}"));
    let config = SessionConfig { hands: number("hands", 300) as u32, first: number("first", 0), threads: number("threads", 4) as usize, ..SessionConfig::new(seed, number("sessions", 40)) };
    // By session: open hands, hands from the file under the patch, and by player.
    type Row = ([u32; 2], Vec<u32>);
    let rows: Arc<Mutex<HashMap<u64, Row>>> = Arc::default();
    let hear = {
        let rows = Arc::clone(&rows);
        move |session: u64, _: u32, _: u32, notes: &HashMap<u32, Notes>| {
            let mut by: Vec<u32> = notes.values().map(Notes::under).collect();
            by.sort_by(|a, b| b.cmp(a));
            rows.lock().expect("no thread has died").entry(session).or_default().1 = by;
        }
    };
    let bot = council::agent::heard("council", council, Some(Arc::new(hear)));
    let seen = |x: SessionSeen<'_>| {
        let played = council::second::take(0).expect("a council with notes");
        let mut rows = rows.lock().expect("no thread has died");
        let row = rows.entry(x.session).or_default();
        row.0[0] += played.open as u32;
        row.0[1] += played.under as u32;
    };
    play_sessions(&config, &[bot], &|session| exam::table(kind, tables, session).expect("a tuning seed"), &seen).expect("a table");
    let mut rows: Vec<(u64, Row)> = rows.lock().expect("no thread has died").drain().collect();
    rows.sort();
    for (session, ([open, under], by)) in rows {
        println!(r#"{{"kind":"{}","session":{session},"hands":{},"open":{open},"under":{under},"by":{by:?}}}"#, need("table"), config.hands);
    }
}
