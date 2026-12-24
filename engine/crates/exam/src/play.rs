//! One table of the exam: several versions (*arms*) in the same seat, against the same five
//! players, on the same cards. The test job (`tools/exam`) runs this once for each table and
//! keeps the line it prints; everything that decides is in its reader.
//!
//! [`lone`] is the other seating: one player stays in the seat, and the five others are copies of
//! each arm in turn. The figures are then what that one player wins from five of the arm.
//!
//! The unit is the session (300 hands, then new players). For every arm, and for every two arms
//! the difference between them, the line has the sum and the sum of squares over sessions, so
//! that pieces of a table can be added up afterwards without rounding.

use std::collections::{BTreeMap, BTreeSet};
use std::time::Instant;

use arena::{mix, play_sessions, Agent, SessionConfig, SessionRow};
use serde_json::{json, Value};

use crate::tables::{old_table, table, Kind, OTHERS};

/// Who the arms play against.
pub enum Others {
    /// A new table of weak players every session.
    Weak(Kind),
    /// Five copies of one strong agent.
    Strong(Agent),
    /// The same five players every session: an old table ([`crate::tables::old_table`]).
    Five(Vec<Agent>),
}

impl Others {
    /// The weak players a table's name stands for: one of the three kinds, or `old:NAME`.
    pub fn weak(name: &str) -> Result<Others, String> {
        match name.strip_prefix("old:") {
            Some(old) => old_table(old).map(Others::Five),
            None => Kind::named(name).map(Others::Weak).ok_or(format!("no kind is called {name}")),
        }
    }
}

/// A sum and a sum of squares over sessions.
fn sums(values: impl Iterator<Item = f64>) -> Value {
    let (a, b) = values.fold((0.0, 0.0), |(a, b), x| (a + x, b + x * x));
    json!([a, b])
}

/// Opens agents by name: each name once, all at the same time (a file takes seconds to open).
pub fn open(names: &[&str]) -> Result<Vec<Agent>, String> {
    let one = |name: &str| search::agents::agent(name, 0, &nlhe::Rake::NONE);
    let once: BTreeSet<&str> = names.iter().copied().collect();
    let opened: BTreeMap<&str, Result<Agent, String>> = std::thread::scope(|scope| {
        let going: Vec<_> = once.iter().map(|&n| (n, scope.spawn(move || one(n)))).collect();
        going.into_iter().map(|(n, t)| (n, t.join().expect("no panics"))).collect()
    });
    names.iter().map(|n| opened[n].clone()).collect()
}

/// The table's sessions, played by every arm. `config.seed` is the exam's seed and names the
/// players. The cards also depend on `stream`, the table's number in its test, so that two tables
/// of one test never share them and their errors can be added up.
pub fn play(config: &SessionConfig, stream: u64, others: &Others, arms: &[Agent]) -> Result<Vec<SessionRow>, String> {
    let seed = config.seed;
    let config = SessionConfig { seed: mix(mix(seed, 7), stream), ..config.clone() };
    let five = |s: u64| match others {
        Others::Weak(kind) => table(*kind, seed, s).expect("the seed was checked"),
        Others::Strong(agent) => vec![agent.clone(); OTHERS],
        Others::Five(five) => five.clone(),
    };
    play_sessions(&config, arms, &five, &|_| {}).map_err(|e| e.to_string())
}

/// The other seating: `one` sits alone among five copies of each arm, every arm on the same cards.
/// A row's figures are what `one` wins from five of each arm, so a higher one is worse for the arm.
pub fn lone(config: &SessionConfig, stream: u64, one: &Agent, arms: &[Agent]) -> Result<Vec<SessionRow>, String> {
    let mut rows: Vec<SessionRow> = Vec::new();
    for five in arms {
        let of_this = play(config, stream, &Others::Strong(five.clone()), std::slice::from_ref(one))?;
        if rows.is_empty() {
            rows = of_this;
            continue;
        }
        for (row, new) in rows.iter_mut().zip(of_this) {
            row.bb_per_100.extend(new.bb_per_100);
            row.illegal.extend(new.illegal);
        }
    }
    Ok(rows)
}

/// The first `keep` sessions by themselves: each arm's bb/100 in every one, to three digits. A player
/// who sits the same sessions elsewhere (B0, `tools/exam/b0.py`) is compared with them one by one.
pub fn kept(rows: &[SessionRow], arms: usize, keep: usize) -> Value {
    let round = |x: f64| (x * 1000.0).round() / 1000.0;
    (0..arms).map(|a| rows.iter().take(keep).map(|r| round(r.bb_per_100[a])).collect::<Vec<_>>()).collect()
}

/// The line the job keeps.
pub fn report(rows: &[SessionRow], arms: usize, started: Instant) -> Value {
    let of = |a: usize| rows.iter().map(move |r| r.bb_per_100[a]);
    let pairs = (0..arms).flat_map(|a| (a + 1..arms).map(move |b| (a, b)));
    json!({
        "sessions": rows.len(),
        "arms": (0..arms).map(|a| sums(of(a))).collect::<Vec<_>>(),
        // Arm a minus arm b, by the same sessions.
        "minus": pairs.map(|(a, b)| json!({"a": a, "b": b, "sums": sums(of(a).zip(of(b)).map(|(x, y)| x - y))})).collect::<Vec<_>>(),
        "illegal": (0..arms).map(|a| rows.iter().map(|r| r.illegal[a]).sum::<u64>()).collect::<Vec<_>>(),
        "seconds": started.elapsed().as_secs_f64(),
    })
}
