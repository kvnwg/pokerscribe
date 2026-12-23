//! One table of the exam: several versions (*arms*) in the same seat, against the same five
//! players, on the same cards. The test job (`tools/exam`) runs this once for each table and
//! keeps the line it prints; everything that decides is in its reader.
//!
//! The unit is the session (300 hands, then new players). For every arm, and for every two arms
//! the difference between them, the line has the sum and the sum of squares over sessions, so
//! that pieces of a table can be added up afterwards without rounding.

use std::collections::HashMap;
use std::time::Instant;

use arena::{mix, play_sessions, Agent, SessionConfig, SessionRow};
use serde_json::{json, Value};

use crate::tables::{table, Kind, OTHERS};

/// Who the arms play against.
pub enum Others {
    /// A new table of weak players every session.
    Weak(Kind),
    /// Five copies of one strong agent.
    Strong(Agent),
}

/// A sum and a sum of squares over sessions.
fn sums(values: impl Iterator<Item = f64>) -> Value {
    let (a, b) = values.fold((0.0, 0.0), |(a, b), x| (a + x, b + x * x));
    json!([a, b])
}

/// Opens agents by name, each file once.
#[derive(Default)]
pub struct Opener(HashMap<String, Agent>);

impl Opener {
    pub fn open(&mut self, name: &str) -> Result<Agent, String> {
        if let Some(a) = self.0.get(name) {
            return Ok(a.clone());
        }
        let a = search::agents::agent(name, 0, &nlhe::Rake::NONE)?;
        self.0.insert(name.to_string(), a.clone());
        Ok(a)
    }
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
    };
    play_sessions(&config, arms, &five, &|_| {}).map_err(|e| e.to_string())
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
