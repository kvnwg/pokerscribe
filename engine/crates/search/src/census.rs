//! The census of a table strategy file (ROADMAP 4.2 and 4.5, (b)'s cost; Phase 8b's check P1):
//! the file in every seat at blueprint speed, counting how hands reach each round and with how
//! many players ([`Census`]: the shares, f and m of the cost model) and the decisions by round
//! and by the players in at the round's start ([`Decisions`]): what a searcher's cost depends
//! on, since a round is solved with the players at its start. `search census`.
//!
//! The counts come from a [`Scorer`] that records every finished hand and passes the score on
//! to all-in equity unchanged ([`CensusScorer`]), so the match is the arena's own.

use std::path::{Path, PathBuf};
use std::sync::{Arc, Mutex};
use std::time::Instant;

use arena::{AllInEquity, HandRecord, MatchConfig, Scorer};
use blueprint::table_match::match_spec;
use blueprint::{Load, ReadRules, TableBlueprint};
use nlhe::{Action, State};
use serde::{Deserialize, Serialize};
use serde_json::{json, Value};

use crate::table::Census;

/// Decisions by round (0 preflop, 1 flop, 2 turn, 3 river) and by the players in at the
/// round's start (2 to 6 used; the preflop's are the players dealt in, so every preflop
/// decision of a six-max hand counts at six).
#[derive(Clone, Debug, Default, PartialEq, Eq, Serialize, Deserialize)]
pub struct Decisions {
    pub by_round: [[u64; 7]; 4],
}

impl Decisions {
    /// Counts the decisions of a hand from its state (normally over).
    pub fn record(&mut self, state: &State) {
        let n = state.num_players();
        let history = state.history();
        for m in history.iter() {
            let round = m.street.index();
            let folded = history
                .iter()
                .filter(|x| x.street.index() < round && x.action == Action::Fold)
                .count();
            self.by_round[round][n - folded] += 1;
        }
    }

    /// Adds another count.
    pub fn add(&mut self, other: &Decisions) {
        for r in 0..4 {
            for k in 0..7 {
                self.by_round[r][k] += other.by_round[r][k];
            }
        }
    }

    /// Every decision of round `round`.
    pub fn round(&self, round: usize) -> u64 {
        self.by_round[round].iter().sum()
    }

    /// The decisions of round `round` with three players or more at its start.
    pub fn multiway(&self, round: usize) -> u64 {
        self.by_round[round][3..].iter().sum()
    }
}

/// Records every finished hand's [`Census`] and [`Decisions`], and scores it as all-in equity
/// does: the match's figures are the arena's own.
pub struct CensusScorer {
    pub inner: AllInEquity,
    counts: Mutex<(Census, Decisions)>,
}

impl CensusScorer {
    pub fn new(inner: AllInEquity) -> CensusScorer {
        CensusScorer {
            inner,
            counts: Mutex::new((Census::default(), Decisions::default())),
        }
    }

    /// The counts so far.
    pub fn counts(&self) -> (Census, Decisions) {
        self.counts.lock().expect("the census lock").clone()
    }
}

impl Scorer for CensusScorer {
    fn name(&self) -> String {
        self.inner.name()
    }

    fn score(&self, hand: &HandRecord<'_>, scores: &mut [f64]) {
        {
            let mut c = self.counts.lock().expect("the census lock");
            c.0.record(hand.state);
            c.1.record(hand.state);
        }
        self.inner.score(hand, scores);
    }
}

/// What `search census` measures: `--strategy FILE[?read=RULES]`, `--deals` (20,000),
/// `--seed` (1), `--threads` (0: every core), `--tables DIR`, `--map on|off` (off).
#[derive(Clone, Debug)]
pub struct CensusRun {
    pub strategy: String,
    pub tables: Option<PathBuf>,
    pub deals: u64,
    pub seed: u64,
    pub threads: usize,
    pub load: Load,
}

/// Plays the file in every seat and returns the line `search census` prints: the counts,
/// their shares a hand, f and m, and the match's speed.
pub fn run(c: &CensusRun) -> Result<Value, String> {
    let started = Instant::now();
    let (path, rule) = ReadRules::split(&c.strategy).map_err(|e| format!("--strategy: {e}"))?;
    let path = Path::new(path);
    let spec = match_spec(path, false, false)?;
    let bp = TableBlueprint::open(path, c.tables.as_deref(), c.load)
        .map_err(|e| format!("{}: {e}", path.display()))?
        .with_read_rules(rule);
    let bp = Arc::new(bp);
    let agent = blueprint::seat::answering_agent("0:census", Arc::clone(&bp));
    let mut config = MatchConfig::new(&vec![0; spec.players], c.deals, c.seed);
    config.stack = spec
        .stack_bb
        .checked_mul(config.big_blind)
        .ok_or("the file's stack is too large")?;
    config.threads = c.threads;
    let load_seconds = started.elapsed().as_secs_f64();
    let scorer = CensusScorer::new(AllInEquity {
        max_runouts: config.max_runouts,
    });
    let report = arena::run_match_scored(&config, &[agent], &scorer).map_err(|e| e.to_string())?;
    let seconds = started.elapsed().as_secs_f64();
    let (census, decisions) = scorer.counts();
    Ok(line(
        c,
        &census,
        &decisions,
        &report,
        load_seconds,
        seconds,
        &bp,
        rule,
    ))
}

#[allow(clippy::too_many_arguments)]
fn line<B: abstract_game::Bucketer + Sync>(
    c: &CensusRun,
    census: &Census,
    decisions: &Decisions,
    report: &arena::MatchReport,
    load_seconds: f64,
    seconds: f64,
    bp: &TableBlueprint<B>,
    rule: ReadRules,
) -> Value {
    let hands = census.hands.max(1) as f64;
    let players = (census.seat_hands as f64 / hands).round() as usize;
    let rounds = ["preflop", "flop", "turn", "river"];
    let a_hand: Vec<Value> = (0..4)
        .map(|r| {
            json!({
                "round": rounds[r],
                "decisions": decisions.round(r) as f64 / hands,
                "multiway": decisions.multiway(r) as f64 / hands,
                "by_players": (2..7)
                    .map(|k| decisions.by_round[r][k] as f64 / hands)
                    .collect::<Vec<_>>(),
            })
        })
        .collect();
    let postflop: u64 = (1..4).map(|r| decisions.round(r)).sum();
    let multiway: u64 = (1..4).map(|r| decisions.multiway(r)).sum();
    let shares = |counts: &[[u64; 7]; 3]| -> Vec<Value> {
        (0..3)
            .map(|r| {
                json!({
                    "round": rounds[r + 1],
                    "by_players": (2..7)
                        .map(|k| counts[r][k] as f64 / hands)
                        .collect::<Vec<_>>(),
                })
            })
            .collect()
    };
    json!({
        "command": "census",
        "strategy": c.strategy,
        "read": (rule != ReadRules::default()).then(|| rule.name()),
        "deals": c.deals,
        "seed": c.seed,
        "hands": census.hands,
        "players": players,
        "load_seconds": load_seconds,
        "seconds": seconds,
        "hands_per_second": census.hands as f64 / (seconds - load_seconds).max(1e-9),
        "peak_resident_bytes": blueprint::peak_resident_bytes(),
        "f": census.f(),
        "m": census.m(),
        "f_acting": census.f_acting(),
        "m_acting": census.m_acting(),
        "dealt_share": shares(&census.dealt),
        "played_share": shares(&census.played),
        "decisions_a_hand": a_hand,
        "postflop_decisions_a_hand": postflop as f64 / hands,
        "multiway_decisions_a_hand": multiway as f64 / hands,
        "postflop_decisions_a_seat_hand": postflop as f64 / hands / players.max(1) as f64,
        "multiway_decisions_a_seat_hand": multiway as f64 / hands / players.max(1) as f64,
        "off_tree": {"decisions": bp.decisions(), "share": bp.off_tree_share()},
        "census": census,
        "decisions": decisions,
        "scoring": report.scoring,
    })
}
