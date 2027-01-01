//! Evenings of our plain file among five simulated weak players of one crowd, as rows for a learner: what our chair saw of everybody else ([`council::crowd::Lesson`]). The learner is
//! `tools/council/crowd/learn.py`; why and how: `docs/research/runs/council/crowd/README.md`. Nobody opens a player's book here: only the moves and the hands that were turned up count.
//!
//! ```text
//! cargo run --release -p council --example lesson -- --file "FILE?tables=CARDS&..." --table formula --tables 1316611 --seed 1323431 --first 0 --sessions 10 --out ROWS
//! ```
//!
//! `--table` is formula, amateur, learned, folk or gut; `--tables` is the seed of the people, **never one of the judging ranges**: who is counted later must not have taught. Each
//! session has five people of its own. ROWS gets [`Lesson::EACH`] numbers of four bytes a decision.
//!
//! With `--heard crowd=FILE+FILE...` in the place of `--out` it teaches nothing and says who would be heard: after 30, 100 and 300 hands of each evening the part of the average that these
//! tables have together (`council::agent::Council::hears`), and how it is shared among them.

use std::collections::HashMap;
use std::io::Write;
use std::sync::{Arc, Mutex};

use arena::{play_sessions, Agent, SessionConfig, SessionSeen};
use council::agent::{agent, Council, Known, Named, Trial};
use council::crowd::Lesson;
use council::notes::Notes;

#[path = "players/seeds.rs"]
mod seeds;

fn main() {
    let mut args: HashMap<String, String> = HashMap::new();
    let mut words = std::env::args().skip(1);
    while let Some(key) = words.next() {
        let value = words.next().unwrap_or_else(|| panic!("{key} needs a value"));
        args.insert(key.trim_start_matches("--").into(), value);
    }
    let get = |key: &str| args.get(key).unwrap_or_else(|| panic!("--{key} is needed"));
    let number = |key: &str, usual: u64| args.get(key).map_or(usual, |x| x.parse().unwrap_or_else(|_| panic!("--{key}: a number")));
    let (seed, people, table) = (number("seed", 0), number("tables", 0), get("table").as_str());
    assert!(seeds::ours(seed), "--seed: one of the council's");
    let open = if table == "folk" { folk::Range::Tuning.seeds() } else { exam::Range::Tuning.seeds() };
    assert!(open.contains(&people), "--tables: a tuning seed, people of the judging ranges teach nobody");
    let agents = |session: u64| -> Vec<Agent> {
        match table {
            "folk" => folk::table(people, session).expect("a tuning seed"),
            "gut" => gut::tables::table(people, session),
            _ => exam::table(exam::Kind::named(table).unwrap_or_else(|| panic!("--table: no kind {table}")), people, session).expect("a tuning seed"),
        }
    };
    let file = Named::parse(get("file")).and_then(|x| x.open_file()).unwrap_or_else(|e| panic!("{e}"));
    let options = Named::parse("file?kinds=none&notes=off&gate=off").expect("the plain file").options;
    let plain = agent("plain", Arc::new(Council::new(Arc::clone(&file), options)));
    let config = SessionConfig { first: number("first", 0), hands: number("hands", 300) as u32, threads: number("threads", 1) as usize, ..SessionConfig::new(seed, number("sessions", 10)) };
    if let Some(words) = args.get("heard") {
        let trial = Trial::split(&format!("agree=off&{words}")).unwrap_or_else(|e| panic!("{e}")).0;
        let council = Council::new(file, Named::parse("file?salt=1&notes=on&gate=off").expect("a council").options).on_trial(trial);
        // By session what is known of each of the five, in the order of their numbers.
        let known: Mutex<HashMap<u64, Vec<Notes>>> = Mutex::default();
        let lines: Mutex<Vec<String>> = Mutex::default();
        let seen = |x: SessionSeen<'_>| {
            let mut five = known.lock().expect("no thread has died").remove(&x.session).unwrap_or_else(|| (0..5).map(|_| Notes::new(council.library())).collect());
            let us = x.ids.iter().position(|&id| id == 0).expect("we sit somewhere");
            (0..x.ids.len()).filter(|&p| p != us).for_each(|p| council.add_crowd(&mut five[x.ids[p] as usize - 1], &x.hand.state, us, p));
            if [30, 100, 300].contains(&(x.number + 1)) {
                let at_the_table: Known = std::array::from_fn(|p| five.get(p));
                let (counts, part) = council.hears(&at_the_table).unwrap_or((vec![], 0.0));
                let whole: f64 = counts.iter().sum();
                lines.lock().expect("no thread has died").push(format!("{table},{:06},{:03},{part:.3}{}", x.session, x.number + 1, counts.iter().map(|x| format!(",{:.3}", x / whole)).collect::<String>()));
            }
            known.lock().expect("no thread has died").insert(x.session, five);
        };
        play_sessions(&config, &[plain], &agents, &seen).expect("a table");
        let mut lines = lines.into_inner().expect("no thread has died");
        lines.sort();
        println!("table,session,hands,part,by table of {words}\n{}", lines.join("\n"));
        return;
    }
    // By session and hand, so that the rows don't hang on which thread was first.
    let all: Mutex<Vec<((u64, u64), Vec<f32>)>> = Mutex::default();
    let seen = |x: SessionSeen<'_>| {
        let mut lesson = Lesson::default();
        lesson.hand(x.session, x.number as usize, &x.hand.state, x.ids);
        if !lesson.0.is_empty() {
            all.lock().expect("no thread has died").push(((x.session, x.number), lesson.0));
        }
    };
    play_sessions(&config, &[plain], &agents, &seen).expect("a table");
    let mut all = all.into_inner().expect("no thread has died");
    all.sort_by_key(|x| x.0);
    let mut out = std::io::BufWriter::new(std::fs::File::create(get("out")).expect("the rows can be written"));
    all.iter().flat_map(|x| &x.1).for_each(|x| out.write_all(&x.to_le_bytes()).expect("written"));
    out.flush().expect("written");
    let rows = all.iter().map(|x| x.1.len()).sum::<usize>() / Lesson::EACH;
    println!("{table}, people {people}, cards {seed}: {} evenings from {}, {rows} decisions of others", config.sessions, config.first);
}
