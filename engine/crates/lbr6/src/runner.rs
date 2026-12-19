//! An LBR6 match: LBR6 in one seat, the opponents in the others, every deal replayed with
//! the lineup rotated so LBR6 plays it from every seat (the arena's duplicate play), all-in
//! equity, and bb/100 with its standard error over deals.
//!
//! Three figures come out for LBR6, all from the same hands: the real chips, the arena's
//! all-in equity (the main figure, as every match of the project), and with A6 on, A6's
//! all-hands averaging, with its paired difference from the main figure (which should be 0
//! within its standard error: A6 has no bias) and the ratio of their standard errors.

use std::sync::Arc;
use std::time::Instant;

use arena::{
    run_match_scored, Agent, AllInEquity, ArenaError, MatchConfig, MatchReport, SeatResult,
};
use serde::Serialize;

use crate::a6::{DealScore, Lbr6Scorer, A6};
use crate::agent::{strategy_agent, Lbr6Setup, StatsSummary};
use crate::config::Lbr6Config;
use crate::decisions::DecisionRow;
use crate::lines::{self, ByLine, LineHand};
use crate::opponents::Opponent;

/// LBR6's approximation in multiway pots, as every report states it.
pub const APPROXIMATION: &str = "In pots of three or more players LBR6 takes the opponents' \
answers to a bet, and their hands at a showdown, as independent given the public actions: the \
cards their hands share (and a folded hand's cards) are ignored. Heads-up it is lbr's rule \
exactly. The approximation touches only LBR6's choices (against players who call everything \
its values come out 1 to 4.5% above what it gets with 3 to 6 players): it is still a legal \
way to play that sees no hidden card, so what it wins is a lower bound on what a best \
response wins against these opponents, possibly a looser one.";

/// A figure in big blinds per 100 hands with its standard error over deals (`None` with
/// fewer than 2 deals).
#[derive(Clone, Copy, Debug, PartialEq, Serialize)]
pub struct Figure {
    pub bb_per_100: f64,
    pub se: Option<f64>,
}

impl Figure {
    /// The figure from per-deal values in chips (each the average over the deal's replays).
    pub fn of(per_deal: &[f64], big_blind: f64) -> Figure {
        let n = per_deal.len() as f64;
        let scale = 100.0 / big_blind;
        let mean = per_deal.iter().sum::<f64>() / n.max(1.0);
        let se = (per_deal.len() >= 2).then(|| {
            let var = per_deal.iter().map(|x| (x - mean).powi(2)).sum::<f64>() / (n - 1.0);
            (var / n).sqrt() * scale
        });
        Figure {
            bb_per_100: mean * scale,
            se,
        }
    }

    /// The figure over its standard error.
    pub fn z(&self) -> Option<f64> {
        self.se.filter(|&s| s > 0.0).map(|s| self.bb_per_100 / s)
    }
}

/// What a match is: the arena's settings (`lineup` is set by [`run`]), whether A6 scores
/// LBR6's hands, and whether the report breaks LBR6's result down by the line the hand took
/// before the flop (`crate::lines`; off by default, and then the report is as without it).
#[derive(Clone, Debug)]
pub struct Lbr6Match {
    pub arena: MatchConfig,
    pub a6: bool,
    pub by_line: bool,
}

/// LBR6's result in the hands where `players` saw the flop (0: no flop).
#[derive(Clone, Copy, Debug, PartialEq, Serialize)]
pub struct ByPlayers {
    pub players: usize,
    pub hands: u64,
    /// What these hands add to LBR6's all-in equity figure (the rows add up to it).
    pub contribution: Figure,
    /// LBR6's win rate in these hands alone (contribution over their share of the hands).
    pub bb_per_100_in_these: f64,
}

/// An LBR6 match's report.
#[derive(Clone, Debug, Serialize)]
pub struct Lbr6Report {
    pub settings: Lbr6Config,
    /// The opponents by place clockwise from LBR6 (one name: every place).
    pub against: Vec<String>,
    /// LBR6's own strategy before the flop under `fcpa6` (its `play`), if any.
    pub plays: Option<String>,
    pub players: usize,
    pub deals: u64,
    /// The first deal played (a shard of a longer run, `--first-deal`): left out when 0.
    #[serde(skip_serializing_if = "is_zero")]
    pub first_deal: u64,
    /// One stream at this rotation (`--rotation`, `arena::MatchConfig::fixed_rotation`):
    /// left out for duplicate play.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub rotation: Option<usize>,
    /// Hands LBR6 played: deals times replays.
    pub hands: u64,
    pub replays_per_deal: usize,
    pub stack_bb: f64,
    pub rake: Option<String>,
    pub seed: u64,
    pub approximation: String,
    /// The real chips.
    pub actual: Figure,
    /// All-in equity: the main figure.
    pub all_in_equity: Figure,
    /// A6 (all-hands averaging), when on.
    pub a6: Option<Figure>,
    /// A6 less all-in equity, paired by deal (0 within its standard error: no bias).
    pub a6_minus_all_in_equity: Option<Figure>,
    /// A6's standard error over all-in equity's.
    pub a6_se_ratio: Option<f64>,
    /// Hands A6 averaged (a showdown with LBR6 in).
    pub a6_hands: u64,
    /// LBR6's all-in equity figure by the players who saw the flop (ROADMAP 2.2: reported,
    /// not judged).
    pub by_players_at_flop: Vec<ByPlayers>,
    /// LBR6's result in each seat (the arena's figure: A6 when on, else all-in equity).
    pub by_seat: Vec<SeatResult>,
    /// LBR6's result by the line the hand took before the flop, with the players at the flop
    /// and with LBR6's position (`--by-line on`; left out otherwise).
    #[serde(skip_serializing_if = "Option::is_none")]
    pub by_line: Option<ByLine>,
    /// Every hand of LBR6's for the breakdown by line, deal by deal (`--line-rows`); empty
    /// unless `by_line`, and never in the JSON.
    #[serde(skip)]
    pub line_hands: Vec<LineHand>,
    /// Every local decision of LBR6's with what it realized (`--decision-rows`,
    /// `crate::decisions`); empty unless the setup keeps them, and never in the JSON.
    #[serde(skip)]
    pub decision_rows: Vec<DecisionRow>,
    /// Illegal actions by LBR6 (always 0) and by the opponents.
    pub illegal_lbr6: u64,
    pub illegal_opponents: u64,
    pub stats: StatsSummary,
    pub seconds: f64,
    pub threads: usize,
    pub hands_per_second: f64,
    pub hands_per_second_per_thread: f64,
}

impl Lbr6Report {
    /// The main line: LBR6's win rate, and A6's beside it.
    pub fn summary(&self) -> String {
        let fmt = |f: &Figure| match f.se {
            Some(se) => format!("{:+.1} ± {:.1} bb/100", f.bb_per_100, se),
            None => format!("{:+.1} bb/100", f.bb_per_100),
        };
        let shard = if self.first_deal > 0 {
            format!(" from deal {}", self.first_deal)
        } else {
            String::new()
        };
        let mut s = format!(
            "LBR6 {} against {} ({} players, {} deals{shard}, {} hands): {} (all-in equity), {} \
             actual",
            self.settings.name,
            self.against.join(","),
            self.players,
            self.deals,
            self.hands,
            fmt(&self.all_in_equity),
            fmt(&self.actual),
        );
        if let (Some(a6), Some(d)) = (&self.a6, &self.a6_minus_all_in_equity) {
            s += &format!(
                "; A6 {} (A6 minus all-in equity {}, SE ratio {:.2})",
                fmt(a6),
                fmt(d),
                self.a6_se_ratio.unwrap_or(f64::NAN)
            );
        }
        s += &format!(
            "; {:.1} hands/s on {} threads ({:.2} a thread)",
            self.hands_per_second, self.threads, self.hands_per_second_per_thread
        );
        s
    }
}

fn is_zero(x: &u64) -> bool {
    *x == 0
}

/// Plays LBR6 (`setup`) against `opponents` (by place clockwise from LBR6; one stands for
/// every place) with the arena's settings in `m`. Returns the report, every deal's figures
/// (in chips, sums over the deal's replays) and the arena's own report.
pub fn run(
    setup: &Lbr6Setup,
    opponents: &[Opponent],
    plays: Option<&str>,
    m: &Lbr6Match,
) -> Result<(Lbr6Report, Vec<DealScore>, MatchReport), ArenaError> {
    let n = m.arena.players();
    if opponents.is_empty() || (opponents.len() != 1 && opponents.len() != n - 1) {
        return Err(ArenaError::Config(format!(
            "{} opponents for a table of {n}: give one, or one per place",
            opponents.len()
        )));
    }
    let mut config = m.arena.clone();
    config.lineup = (0..n)
        .map(|place| {
            if place == 0 {
                0
            } else if opponents.len() == 1 {
                1
            } else {
                place
            }
        })
        .collect();
    let mut agents: Vec<Agent> = vec![setup.agent(&format!("LBR6 {}", setup.config.name))];
    for (k, o) in opponents.iter().enumerate() {
        let name = format!("{} (place {})", o.name, k + 1);
        agents.push(match &o.seat {
            Some(seat) => seat(&name),
            None => strategy_agent(&name, Arc::clone(&o.strategy)),
        });
    }
    let plain = config.all_in_equity.then_some(AllInEquity {
        max_runouts: config.max_runouts,
    });
    let a6 = m.a6.then(|| A6 {
        opponents: setup.opponents.clone(),
        max_runouts: config.max_runouts,
    });
    let mut scorer = Lbr6Scorer::new(plain, a6, 0, config.deals).with_first_deal(config.first_deal);
    if m.by_line {
        scorer = scorer.with_lines();
    }
    if setup.decision_rows {
        scorer = scorer.with_decisions();
    }
    let started = Instant::now();
    let report = run_match_scored(&config, &agents, &scorer)?;
    let seconds = started.elapsed().as_secs_f64();
    let deals = scorer.deals();

    let bb = config.big_blind as f64;
    let per = |f: fn(&DealScore) -> f64| -> Vec<f64> {
        deals.iter().map(|d| f(d) / d.hands.max(1) as f64).collect()
    };
    let actual = Figure::of(&per(|d| d.actual), bb);
    let all_in_equity = Figure::of(&per(|d| d.plain), bb);
    let (a6, diff, ratio) = if m.a6 {
        let a6 = Figure::of(&per(|d| d.a6), bb);
        let diff = Figure::of(&per(|d| d.a6 - d.plain), bb);
        let ratio = match (a6.se, all_in_equity.se) {
            (Some(a), Some(p)) if p > 0.0 => Some(a / p),
            _ => None,
        };
        (Some(a6), Some(diff), ratio)
    } else {
        (None, None, None)
    };
    let total_hands: u64 = deals.iter().map(|d| d.hands as u64).sum();
    let by_players = (0..=n)
        .filter_map(|k| {
            let hands: u64 = deals.iter().map(|d| d.hands_by_players[k] as u64).sum();
            (hands > 0).then(|| {
                let per: Vec<f64> = deals
                    .iter()
                    .map(|d| d.by_players[k] / d.hands.max(1) as f64)
                    .collect();
                let contribution = Figure::of(&per, bb);
                ByPlayers {
                    players: k,
                    hands,
                    contribution,
                    bb_per_100_in_these: contribution.bb_per_100 * total_hands as f64
                        / hands as f64,
                }
            })
        })
        .collect();
    let lbr6 = report.result_of(0).expect("LBR6's result");
    let illegal_opponents = report
        .results
        .iter()
        .skip(1)
        .map(|r| r.illegal_actions)
        .sum();
    let threads = report.timing.threads.max(1);
    let hands = report.hands;
    let (by_line, line_hands) = if m.by_line {
        let all = scorer.line_hands();
        let b = lines::by_line(&all, n, bb, m.a6);
        (Some(b), all.into_iter().flatten().collect())
    } else {
        (None, Vec::new())
    };
    let out = Lbr6Report {
        settings: (*setup.config).clone(),
        against: opponents.iter().map(|o| o.name.clone()).collect(),
        plays: plays.map(str::to_string),
        players: n,
        deals: config.deals,
        first_deal: config.first_deal,
        rotation: config.rotation,
        hands,
        replays_per_deal: report.replays_per_deal,
        stack_bb: config.stack as f64 / bb,
        rake: report.rake.as_ref().map(|r| r.structure.clone()),
        seed: config.seed,
        approximation: APPROXIMATION.to_string(),
        actual,
        all_in_equity,
        a6,
        a6_minus_all_in_equity: diff,
        a6_se_ratio: ratio,
        a6_hands: deals.iter().map(|d| d.averaged as u64).sum(),
        by_players_at_flop: by_players,
        by_seat: lbr6.by_seat.clone(),
        by_line,
        line_hands,
        decision_rows: scorer.decision_rows(),
        illegal_lbr6: lbr6.illegal_actions,
        illegal_opponents,
        stats: setup.stats.summary(),
        seconds,
        threads,
        hands_per_second: hands as f64 / seconds,
        hands_per_second_per_thread: hands as f64 / seconds / threads as f64,
    };
    Ok((out, deals, report))
}
