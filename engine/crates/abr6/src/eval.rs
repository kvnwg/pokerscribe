//! ABR6's evaluation match: the trained policy in one seat, the target in every other, every
//! deal replayed with the lineup rotated so ABR6 plays it from every seat (the arena's
//! duplicate play), scored by LBR6's scorer: the real chips, the arena's all-in equity (the
//! main figure, as every match of the project) and A6's all-hands averaging, which is unbiased
//! for any player whose actions depend only on its own cards and what is public, as ABR6's do.
//! The value it reports, in big blinds per 100 hands with its standard error over deals, is
//! a lower bound on the target's exploitability at this table, as LBR6's is.

use std::sync::Arc;
use std::time::Instant;

use arena::{run_match_scored, AllInEquity, ArenaError, MatchConfig};
use lbr6::{strategy_agent, Figure, Lbr6Scorer, A6};
use serde::Serialize;

use crate::agent::{agent, Pick};
use crate::grid::Grid;
use crate::mlp::Mlp;
use crate::target::{as_shared, SharedTarget};

/// An evaluation's report.
#[derive(Clone, Debug, Serialize)]
pub struct EvalReport {
    pub policy: String,
    pub against: String,
    pub grid: String,
    pub pick: String,
    pub players: usize,
    pub deals: u64,
    pub hands: u64,
    pub stack_bb: f64,
    pub seed: u64,
    /// The real chips.
    pub actual: Figure,
    /// All-in equity: the arena's main figure.
    pub all_in_equity: Figure,
    /// A6, when on.
    pub a6: Option<Figure>,
    /// A6 less all-in equity, paired by deal (0 within its standard error: no bias).
    pub a6_minus_all_in_equity: Option<Figure>,
    /// ABR6's result in each seat (the arena's figure: A6 when on, else all-in equity).
    pub by_seat: Vec<arena::SeatResult>,
    pub illegal_abr6: u64,
    pub illegal_target: u64,
    pub seconds: f64,
    pub threads: usize,
    /// Every deal's figures, in deal order (chips summed over the deal's replays); never in
    /// the JSON (the program's `--deal-rows` writes them as LBR6's do).
    #[serde(skip)]
    pub per_deal: Vec<lbr6::DealScore>,
}

impl EvalReport {
    pub fn summary(&self) -> String {
        let fmt = |f: &Figure| match f.se {
            Some(se) => format!("{:+.1} ± {:.1} bb/100", f.bb_per_100, se),
            None => format!("{:+.1} bb/100", f.bb_per_100),
        };
        let mut s = format!(
            "ABR6 ({}, {} grid, {}) against {} ({} players, {} deals, {} hands): {} (all-in \
             equity), {} actual",
            self.policy,
            self.grid,
            self.pick,
            self.against,
            self.players,
            self.deals,
            self.hands,
            fmt(&self.all_in_equity),
            fmt(&self.actual)
        );
        if let (Some(a6), Some(d)) = (&self.a6, &self.a6_minus_all_in_equity) {
            s += &format!("; A6 {} (A6 minus all-in equity {})", fmt(a6), fmt(d));
        }
        s += &format!("; {:.0} s on {} threads", self.seconds, self.threads);
        s
    }
}

/// What to evaluate.
pub struct Evaluation<'a> {
    pub policy: Arc<Mlp>,
    pub policy_name: &'a str,
    pub target: SharedTarget,
    pub against: &'a str,
    pub grid: Grid,
    pub pick: Pick,
    pub a6: bool,
}

/// Plays the evaluation match. `config.lineup` is set here (ABR6 agent 0, the target 1).
pub fn evaluate(ev: &Evaluation<'_>, config: &MatchConfig) -> Result<EvalReport, ArenaError> {
    let n = config.players();
    let mut config = config.clone();
    config.lineup = (0..n).map(|place| usize::from(place != 0)).collect();
    let shared = as_shared(&ev.target);
    let agents = vec![
        agent(
            "ABR6",
            Arc::clone(&ev.policy),
            ev.grid.clone(),
            Arc::clone(&ev.target),
            ev.pick,
        ),
        strategy_agent(ev.against, Arc::clone(&shared)),
    ];
    let plain = config.all_in_equity.then_some(AllInEquity {
        max_runouts: config.max_runouts,
    });
    let a6 = ev.a6.then(|| A6 {
        opponents: vec![Arc::clone(&shared)],
        max_runouts: config.max_runouts,
    });
    let scorer = Lbr6Scorer::new(plain, a6, 0, config.deals).with_first_deal(config.first_deal);
    let started = Instant::now();
    let report = run_match_scored(&config, &agents, &scorer)?;
    let seconds = started.elapsed().as_secs_f64();
    let deals = scorer.deals();
    let bb = config.big_blind as f64;
    let per = |f: fn(&lbr6::DealScore) -> f64| -> Vec<f64> {
        deals.iter().map(|d| f(d) / d.hands.max(1) as f64).collect()
    };
    let actual = Figure::of(&per(|d| d.actual), bb);
    let all_in_equity = Figure::of(&per(|d| d.plain), bb);
    let (a6, diff) = if ev.a6 {
        (
            Some(Figure::of(&per(|d| d.a6), bb)),
            Some(Figure::of(&per(|d| d.a6 - d.plain), bb)),
        )
    } else {
        (None, None)
    };
    let me = report.result_of(0).expect("ABR6's result");
    Ok(EvalReport {
        policy: ev.policy_name.to_string(),
        against: ev.against.to_string(),
        grid: ev.grid.name.clone(),
        pick: match ev.pick {
            Pick::Sample => "sampled".into(),
            Pick::Greedy => "greedy".into(),
        },
        players: n,
        deals: config.deals,
        hands: report.hands,
        stack_bb: config.stack as f64 / bb,
        seed: config.seed,
        actual,
        all_in_equity,
        a6,
        a6_minus_all_in_equity: diff,
        by_seat: me.by_seat.clone(),
        illegal_abr6: me.illegal_actions,
        illegal_target: report
            .results
            .iter()
            .skip(1)
            .map(|r| r.illegal_actions)
            .sum(),
        seconds,
        threads: report.timing.threads.max(1),
        per_deal: deals,
    })
}
