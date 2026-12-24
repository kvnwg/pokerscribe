//! What search on the river does on top of the outside bot's file, before a match: how many decisions it searches, how many
//! it leaves to the bot, what the bot has stored there, and the time.
//!
//! ```text
//! river_look FILE?tables=DIR OPTIONS TABLE STREAM SEED SESSIONS HANDS THREADS
//! ```
//!
//! TABLE: a weak kind, or `strong:NAME`. OPTIONS: what `over:` takes. It plays the bot as it is and with search on the same
//! cards and prints one line.

use std::path::Path;
use std::sync::Mutex;
use std::time::Instant;

use arena::{SessionConfig, SessionSeen};
use exam::play::{open, play_seen, Others};
use lbr::PublicState;
use nlhe::{Config, State, Street};
use outside::plcp::reader::{agent_beside, Reader};
use serde_json::json;

#[derive(Default)]
struct Seen {
    /// What each arm won, by (session, hand).
    won: [std::collections::BTreeMap<(u64, usize), (f64, bool)>; 2],
    next: std::collections::BTreeMap<(u64, usize), usize>,
    /// The searching arm's own river decisions: two at the river's start or more, and whether the file has an answer.
    two: u64,
    more: u64,
    two_not_stored: u64,
    two_lost: u64,
}

/// (two players at the river's start, stored, lost) for each river decision of `seat`.
fn rivers(reader: &Reader, end: &State, seat: usize) -> Vec<(bool, bool, bool)> {
    let config = Config::new(end.starting_stacks(), 50, 100, 0, end.button()).expect("a table");
    let mut s = State::new(&config, *end.deal()).expect("a deal");
    let (mut out, mut two) = (Vec::new(), None);
    for m in end.history() {
        if s.street() == Street::River {
            let two = *two.get_or_insert(s.active_mask().count_ones() == 2);
            if m.seat as usize == seat {
                let public = PublicState::new(&s);
                let at = reader.situation(&public);
                out.push((two, reader.answer(&at, s.hole_cards(seat), s.board()).stored, at.lost()));
            }
        }
        s.apply(m.action).expect("it was played");
    }
    out
}

fn main() -> Result<(), String> {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let [file, options, table, numbers @ ..] = args.as_slice() else {
        return Err("river_look FILE?tables=DIR OPTIONS TABLE STREAM SEED SESSIONS HANDS THREADS".into());
    };
    let number = |i: usize| -> Result<u64, String> {
        numbers.get(i).ok_or("too few arguments")?.parse().map_err(|_| "not a number".to_string())
    };
    let (path, tables) = file.split_once("?tables=").ok_or("FILE?tables=DIR")?;
    let reader = Reader::open(Path::new(path), Path::new(tables)).map_err(|e| e.to_string())?;
    let name = format!("over:{options}@plcp:{file}");
    let (over, _) = search::agents::over_reader(&name).ok_or("not a searcher's name")??;
    let mut arms = open(&[&format!("plcp:{file}")])?;
    arms.push(agent_beside(&name, over.clone()));
    let others = match table.strip_prefix("strong:") {
        Some(name) => Others::Strong(open(&[name])?.remove(0)),
        None => Others::weak(table)?,
    };
    let config = SessionConfig { hands: number(3)? as u32, threads: number(4)? as usize, ..SessionConfig::new(number(1)?, number(2)?) };
    let all = Mutex::new(Seen::default());
    let started = Instant::now();
    let rows = play_seen(&config, number(0)?, &others, &arms, &|x: SessionSeen<'_>| {
        let seat = x.ids.iter().position(|&id| id == 0).expect("the arm sits somewhere");
        let found = rivers(&reader, &x.hand.state, seat);
        let mut all = all.lock().expect("no panics");
        let hand = all.next.entry((x.session, x.arm)).or_default();
        let at = (x.session, *hand);
        *hand += 1;
        all.won[x.arm].insert(at, (x.won, found.iter().any(|f| f.0)));
        if x.arm == 1 {
            all.two += found.iter().filter(|f| f.0).count() as u64;
            all.more += found.iter().filter(|f| !f.0).count() as u64;
            all.two_not_stored += found.iter().filter(|f| f.0 && !f.1).count() as u64;
            all.two_lost += found.iter().filter(|f| f.0 && f.2).count() as u64;
        }
    })?;
    let seconds = started.elapsed().as_secs_f64();
    let all = all.into_inner().expect("no panics");
    let differ = all.won[0].iter().filter(|(k, v)| (v.0 - all.won[1][k].0).abs() > 1e-9);
    let (with, without): (Vec<_>, Vec<_>) = differ.partition(|(k, v)| v.1 && all.won[1][k].1);
    let c = over.counts();
    let bb: Vec<f64> = (0..2).map(|a| rows.iter().map(|r| r.bb_per_100[a]).sum::<f64>() / rows.len() as f64).collect();
    println!("{}", json!({
        "table": table, "sessions": rows.len(), "hands": all.won[0].len(), "seconds": seconds, "threads": config.threads,
        "illegal": rows.iter().flat_map(|r| &r.illegal).sum::<u64>(),
        "bb_per_100": bb,
        "river decisions, two players": all.two, "more": all.more,
        "of the two: nothing stored": all.two_not_stored, "of those: lost": all.two_lost,
        "asked": c.decisions, "searched": c.searched, "solves": c.solves, "left to the file": c.left,
        "hands that differ": with.len(), "hands that differ without a searched river": without.len(),
    }));
    Ok(())
}
