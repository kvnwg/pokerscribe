//! How a table strategy plays before the flop against itself: how often each seat limps and
//! raises, and how often hands reach a flop of three or more players, by line
//! (`lbr6::lines`). The Route L diagnosis's item 3
//! (`docs/research/runs/s1b/blueprint2/route_l/diagnosis/PREREG.md`, section 4.4).
//!
//! ```text
//! cargo run --release -p lbr6 --example preflop_lines -- --strategy SPEC [--tables DIR]
//!     [--deals N] [--seed S] [--threads T] [--out FILE]
//! ```
//!
//! SPEC is an opponent as `lbr6 --against` names one (`blueprint:FILE?read=RULES`). The
//! strategy sits in all six seats (one hand a deal, no duplicate replays) and every hand is
//! counted. By position (button 0), with the chances each count is out of:
//!
//! - `first_in`: everyone before the seat folded and nobody limped or raised (the small blind
//!   then completes, raises or folds; the big blind never gets this chance);
//! - `behind_limpers`: nobody has raised and at least one seat limped (the big blind checks or
//!   raises there);
//! - each with `limp` (a call of the big blind), `raise` and `fold` (the big blind's check
//!   counts as neither).
//!
//! And for the whole table: the hands by line, by players at the flop, and the share of flops
//! of three or more players in each line.

use std::path::PathBuf;
use std::sync::Mutex;

use arena::{run_match_scored, HandRecord, MatchConfig, Scorer};
use blueprint::Load;
use lbr6::{opponent, players_at_flop, preflop_line, strategy_agent, LINES};
use nlhe::{Action, Street, MAX_PLAYERS};
use serde_json::json;

#[derive(Clone, Copy, Default)]
struct Spot {
    chances: u64,
    limp: u64,
    raise: u64,
    fold: u64,
}

#[derive(Default)]
struct Tally {
    hands: u64,
    first_in: [Spot; MAX_PLAYERS],
    behind: [Spot; MAX_PLAYERS],
    /// Hands by line and players at the flop.
    lines: [[u64; MAX_PLAYERS + 1]; 5],
}

struct Counter {
    tally: Mutex<Tally>,
}

impl Scorer for Counter {
    fn name(&self) -> String {
        "preflop counts".into()
    }

    fn score(&self, hand: &HandRecord<'_>, _scores: &mut [f64]) {
        let state = hand.state;
        let n = state.num_players();
        let button = state.button();
        let mut raised = false;
        let mut limpers = 0usize;
        let mut t = self.tally.lock().expect("not poisoned");
        t.hands += 1;
        for m in state.history() {
            if m.street != Street::Preflop {
                break;
            }
            let pos = (m.seat as usize + n - button) % n;
            if !raised {
                let spot = if limpers == 0 {
                    &mut t.first_in[pos]
                } else {
                    &mut t.behind[pos]
                };
                spot.chances += 1;
                match m.action {
                    Action::Call => spot.limp += 1,
                    Action::RaiseTo(_) => spot.raise += 1,
                    Action::Fold => spot.fold += 1,
                    Action::Check => {}
                }
            }
            match m.action {
                Action::Call if !raised => limpers += 1,
                Action::RaiseTo(_) => raised = true,
                _ => {}
            }
        }
        t.lines[preflop_line(state).index()][players_at_flop(state)] += 1;
    }
}

fn main() {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let get = |flag: &str| {
        args.iter()
            .position(|a| a == flag)
            .and_then(|i| args.get(i + 1).cloned())
    };
    let spec = get("--strategy").expect("--strategy SPEC");
    let tables = get("--tables").map(PathBuf::from);
    let deals: u64 = get("--deals").map_or(50_000, |x| x.parse().expect("--deals"));
    let seed: u64 = get("--seed").map_or(1, |x| x.parse().expect("--seed"));
    let threads: usize = get("--threads").map_or(0, |x| x.parse().expect("--threads"));
    let players = 6;

    let o = opponent(&spec, tables.as_deref(), Load::Map).expect("the strategy");
    let agents = vec![strategy_agent("self", o.strategy)];
    let mut config = MatchConfig::new(&vec![0; players], deals, seed);
    config.duplicate = false;
    config.all_in_equity = false;
    config.threads = threads;
    let counter = Counter {
        tally: Mutex::new(Tally::default()),
    };
    let report = run_match_scored(&config, &agents, &counter).expect("the match");
    let t = counter.tally.into_inner().expect("not poisoned");

    let spot = |s: &Spot| {
        let rate = |k: u64| {
            if s.chances == 0 {
                serde_json::Value::Null
            } else {
                json!(k as f64 / s.chances as f64)
            }
        };
        json!({"chances": s.chances, "limp": s.limp, "raise": s.raise, "fold": s.fold,
               "limp_rate": rate(s.limp), "raise_rate": rate(s.raise), "fold_rate": rate(s.fold)})
    };
    let by_position: Vec<_> = (0..players)
        .map(|p| {
            let limps = t.first_in[p].limp + t.behind[p].limp;
            json!({
                "position": arena::position_name(players, p),
                "first_in": spot(&t.first_in[p]),
                "behind_limpers": spot(&t.behind[p]),
                "limps_per_hand": limps as f64 / t.hands as f64,
            })
        })
        .collect();
    let lines: Vec<_> = LINES
        .iter()
        .map(|&l| {
            let row = &t.lines[l.index()];
            let all: u64 = row.iter().sum();
            let three: u64 = row[3..].iter().sum();
            json!({
                "line": l.name(),
                "hands": all,
                "share": all as f64 / t.hands as f64,
                "by_players_at_flop": row,
                "three_or_more": three,
                "three_or_more_share_of_line": if all > 0 { json!(three as f64 / all as f64) } else { json!(null) },
            })
        })
        .collect();
    let mut by_players = [0u64; MAX_PLAYERS + 1];
    for row in &t.lines {
        for (k, x) in row.iter().enumerate() {
            by_players[k] += x;
        }
    }
    let three: u64 = by_players[3..].iter().sum();
    let flops: u64 = by_players[2..].iter().sum();
    let out = json!({
        "strategy": spec,
        "deals": deals,
        "seed": seed,
        "hands": t.hands,
        "illegal": report.results.iter().map(|r| r.illegal_actions).sum::<u64>(),
        "by_position": by_position,
        "lines": lines,
        "by_players_at_flop": by_players,
        "flops": flops,
        "three_or_more": three,
        "three_or_more_share_of_hands": three as f64 / t.hands as f64,
        "three_or_more_share_of_flops": three as f64 / flops.max(1) as f64,
        "seconds": report.timing.seconds,
    });
    let text = serde_json::to_string_pretty(&out).expect("json");
    match get("--out") {
        Some(path) => std::fs::write(&path, text + "\n").expect("--out"),
        None => println!("{text}"),
    }
}
