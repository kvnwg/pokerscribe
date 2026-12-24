//! Where a match is won and lost: each agent's result split by the street of its seat's last
//! decision in the hand.
//!
//! [`ByStreet`] is a [`Scorer`] that gives exactly [`AllInEquity`]'s scores and adds them up on the
//! side, so the match's own figures don't change. It costs a few additions a hand.

use std::collections::BTreeMap;
use std::sync::Mutex;

use arena::{AllInEquity, HandRecord, Scorer, DEFAULT_MAX_RUNOUTS};
use serde_json::{json, Value};

/// The parts, in order. A big blind that everybody folds to decides nothing.
pub const PARTS: [&str; 5] = ["preflop", "flop", "turn", "river", "no-decision"];

/// Hands, and thousandths of a chip won: whole numbers, so the sums don't depend on the order
/// the threads finish in.
type Sum = (u64, i64);

pub struct ByStreet {
    inner: AllInEquity,
    /// By agent (its place in the match's list).
    sums: Mutex<BTreeMap<usize, [Sum; PARTS.len()]>>,
}

impl Default for ByStreet {
    /// The equity `table-match` uses.
    fn default() -> ByStreet {
        ByStreet {
            inner: AllInEquity {
                max_runouts: Some(DEFAULT_MAX_RUNOUTS),
            },
            sums: Mutex::default(),
        }
    }
}

impl ByStreet {
    /// By agent and part: the hands, and the chips won in them.
    pub fn to_json(&self) -> Value {
        let sums = self.sums.lock().expect("the sums");
        sums.iter()
            .map(|(agent, parts)| {
                let parts: serde_json::Map<String, Value> = PARTS
                    .iter()
                    .zip(parts)
                    .map(|(name, (hands, won))| {
                        let part = json!({"hands": hands, "chips": *won as f64 / 1000.0});
                        (name.to_string(), part)
                    })
                    .collect();
                (agent.to_string(), Value::Object(parts))
            })
            .collect::<serde_json::Map<_, _>>()
            .into()
    }
}

impl Scorer for ByStreet {
    fn name(&self) -> String {
        self.inner.name()
    }

    fn score(&self, hand: &HandRecord<'_>, scores: &mut [f64]) {
        self.inner.score(hand, scores);
        let mut last = vec![PARTS.len() - 1; hand.agents.len()];
        for m in hand.state.history() {
            last[usize::from(m.seat)] = m.street.index();
        }
        let mut sums = self.sums.lock().expect("the sums");
        for (seat, &agent) in hand.agents.iter().enumerate() {
            let part = &mut sums.entry(agent).or_default()[last[seat]];
            part.0 += 1;
            part.1 += (scores[seat] * 1000.0).round() as i64;
        }
    }
}
