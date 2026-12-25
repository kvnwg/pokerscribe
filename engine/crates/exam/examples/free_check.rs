//! The free check before a paid training (safeguard 2 in CLAUDE.md): two or more table strategy
//! files in one seat, on the same cards, at one table of the kinds a gate uses. One JSON line:
//! each file's result, the share of its decisions its tree couldn't follow, how it enters pots,
//! and every two files' difference.
//!
//! ```text
//! cargo run --release -p exam --example free_check -- --files a=A.bps,b=B.bps --tables DIR \
//!     --at TABLE --seed N --sessions N [--first 0] [--hands 300] [--threads 4]
//! ```
//!
//! TABLE is one of
//! - a tuning table of the simulator (`mixed`, `stations`, ...; a held-out one is refused);
//! - `formula`, `amateur` or `learned`: the exam's weak kinds, on a tuning seed only;
//! - `folk`: invented people made of single real ones (`engine/crates/folk`), on one of their open seeds;
//! - `gut`: the weak players who go by feeling (`engine/crates/gut`), on a tuning seed of the exam's;
//! - `odd:FILE.bps`: five copies of a file whose bets and raises are resized to 0.4 to 2.3 times
//!   what it meant, so nearly all of them are off everybody's menu;
//! - `bots:NAME`: five copies of a built-in test bot (`minraise`, `raise`, `jam`, ...).

use std::path::Path;
use std::sync::atomic::{AtomicU64, Ordering::Relaxed};
use std::sync::Arc;
use std::time::Instant;

use arena::{bots, mix, play_sessions, simbots, Agent, Player, SessionConfig, View};
use blueprint::{Buckets, Load, ReadRules, TableBlueprint};
use nlhe::{Action, Street};
use serde_json::{json, Map};

/// How every file plays (the rules its gates use).
const READ: &str = "never-all-in+near-all-in";
/// What a resized bet is multiplied by.
const ODD: [f64; 6] = [0.4, 0.6, 0.75, 1.35, 1.7, 2.3];

struct Odd(Box<dyn Player>);

impl Player for Odd {
    fn act(&mut self, view: &View<'_>) -> Action {
        let action = self.0.act(view);
        let (Action::RaiseTo(to), Some(range)) = (action, view.legal().raise) else {
            return action;
        };
        if to >= range.max_to {
            return action; // all in stays all in
        }
        let draw = mix(view.seed(), 977 + view.history().len() as u64) as usize % ODD.len();
        let above = to.saturating_sub(view.max_bet()) as f64 * ODD[draw];
        view.raise_to(view.max_bet() + above.round() as nlhe::Chips)
    }
}

fn open(path: &str, tables: &str) -> Result<Arc<TableBlueprint<Arc<Buckets>>>, String> {
    let read = ReadRules::parse(READ)?;
    let file = TableBlueprint::open(Path::new(path), Some(Path::new(tables)), Load::Map);
    Ok(Arc::new(
        file.map_err(|e| format!("{path}: {e}"))?
            .with_read_rules(read),
    ))
}

/// What one file did: [fold, limp, raise] when nobody was in before it, by its place (0: under
/// the gun ... 4: the small blind), and [fold, check or call, raise] after the flop.
#[derive(Default)]
struct Did {
    first_in: [[AtomicU64; 3]; 5],
    later: [AtomicU64; 3],
}

fn main() -> Result<(), String> {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let get = |k: &str| {
        args.iter()
            .position(|a| a == k)
            .and_then(|i| args.get(i + 1))
            .cloned()
    };
    let need = |k: &str| get(k).ok_or(format!("{k} is missing"));
    let number = |k: &str, or: u64| {
        get(k).map_or(Ok(or), |v| {
            v.parse().map_err(|_| format!("{k} is a number"))
        })
    };
    let (tables, at) = (need("--tables")?, need("--at")?);
    let seed: u64 = need("--seed")?.parse().map_err(|_| "--seed is a number")?;
    let config = SessionConfig {
        hands: number("--hands", 300)? as u32,
        threads: number("--threads", 4)? as usize,
        first: number("--first", 0)?,
        ..SessionConfig::new(seed, number("--sessions", 1)?)
    };

    let named = need("--files")?;
    let mut files = Vec::new();
    for f in named.split(',') {
        let (name, path) = f.split_once('=').ok_or("--files is NAME=FILE,NAME=FILE")?;
        files.push((name, open(path, &tables)?));
    }
    let arms: Vec<Agent> = files
        .iter()
        .map(|(name, b)| search::play::answering_strategy_agent(name, b.clone()))
        .collect();

    let five = |a: Agent| vec![a; 5];
    let fixed: Option<Vec<Agent>> = if let Some(file) = at.strip_prefix("odd:") {
        let base = search::play::answering_strategy_agent("odd", open(file, &tables)?);
        Some(five(Agent::new("odd", move || {
            Box::new(Odd(base.player()))
        })))
    } else if let Some(bot) = at.strip_prefix("bots:") {
        Some(five(
            bots::builtin(bot).ok_or(format!("no bot is called {bot}"))?,
        ))
    } else if let Some((others, held_out)) = simbots::table(&at) {
        if held_out {
            return Err(format!(
                "{at} is held out: it judges promotions and nothing else"
            ));
        }
        Some(others)
    } else {
        None
    };
    let kind = exam::Kind::named(&at);
    let (folk, gut) = (at == "folk", at == "gut");
    if folk && !matches!(folk::Range::of(seed), Ok(folk::Range::Tuning)) {
        return Err(format!("seed {seed}: a free check meets the folk on their open seeds only"));
    }
    if fixed.is_none() && !folk {
        if !gut {
            kind.ok_or(format!("no table is called {at}"))?;
        }
        if !matches!(exam::Range::of(seed), Ok(exam::Range::Tuning)) {
            return Err(format!(
                "seed {seed}: a free check plays the exam's kinds on tuning seeds only"
            ));
        }
    }
    let others = |s: u64| match &fixed {
        Some(table) => table.clone(),
        None if folk => folk::table(seed, s).expect("the seed was checked"),
        None if gut => gut::table(seed, s),
        None => exam::table(kind.expect("checked"), seed, s).expect("the seed was checked"),
    };

    let did: Vec<Did> = arms.iter().map(|_| Did::default()).collect();
    let started = Instant::now();
    let rows = play_sessions(&config, &arms, &others, &|seen| {
        let me = seen
            .ids
            .iter()
            .position(|&id| id == 0)
            .expect("the arm sits somewhere");
        let mut entered = false;
        for m in seen.hand.state.history() {
            let i = match m.action {
                Action::Fold => 0,
                Action::Check | Action::Call => 1,
                Action::RaiseTo(_) => 2,
            };
            let mine = m.seat as usize == me;
            if m.street != Street::Preflop {
                if mine {
                    did[seen.arm].later[i].fetch_add(1, Relaxed);
                }
            } else {
                // The button is seat 0: seat 3 is first to act, the big blind (2) is never first in.
                if mine && !entered && me != 2 {
                    did[seen.arm].first_in[(me + 3) % 6][i].fetch_add(1, Relaxed);
                }
                entered |= i != 0;
            }
        }
    })
    .map_err(|e| e.to_string())?;

    let n = rows.len() as f64;
    let mean = |v: &[f64]| {
        let m = v.iter().sum::<f64>() / n;
        let s = v.iter().map(|x| (x - m).powi(2)).sum::<f64>();
        json!([m, (s / (n - 1.0).max(1.0) / n).sqrt()])
    };
    let of = |a: usize| rows.iter().map(|r| r.bb_per_100[a]).collect::<Vec<f64>>();
    let share = |c: &[AtomicU64; 3]| {
        let v: Vec<f64> = c.iter().map(|x| x.load(Relaxed) as f64).collect();
        let all = v.iter().sum::<f64>().max(1.0);
        json!(v
            .iter()
            .map(|x| (x / all * 1e4).round() / 1e4)
            .collect::<Vec<_>>())
    };
    let (mut results, mut minus) = (Map::new(), Map::new());
    for (a, (name, file)) in files.iter().enumerate() {
        results.insert(
            name.to_string(),
            json!({
                "bb_per_100": mean(&of(a)),
                "decisions": file.decisions(),
                "off_tree_share": file.off_tree_share(),
                "illegal_at_the_table": rows.iter().map(|r| r.illegal[a]).sum::<u64>(),
                "first_in_fold_limp_raise": did[a].first_in.iter().map(&share).collect::<Vec<_>>(),
                "after_the_flop_fold_call_raise": share(&did[a].later),
            }),
        );
        for (b, (other, _)) in files.iter().enumerate().take(a) {
            let d: Vec<f64> = of(a).iter().zip(of(b)).map(|(x, y)| x - y).collect();
            minus.insert(format!("{name} minus {other}"), mean(&d));
        }
    }
    println!(
        "{}",
        json!({
            "at": at.rsplit('/').next(), "seed": seed, "sessions": rows.len(), "hands": config.hands,
            "files": results, "minus": minus, "seconds": started.elapsed().as_secs_f64(),
        })
    );
    Ok(())
}
