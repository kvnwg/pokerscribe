//! LBR6: local best response for No-Limit Hold'em tables of 2 to 6 players.
//!
//! Lisy and Bowling's local best response (LBR, arXiv 1612.07547; heads-up in the `lbr`
//! crate) plays against a strategy it can read: it keeps the opponent's range by Bayes' rule
//! and at each decision picks the action of highest value one step ahead, the opponent
//! answering a bet by folding or calling as its strategy does with each hand of its range,
//! then the hand checked down. What it wins is a lower bound on how much a perfect opponent
//! could win. LBR6 is the same at a table (Phase 8b's design, `docs/research/runs/phase8b/`
//! README, step S6), with one range per opponent and every pattern of folds and calls of the
//! players answering a bet weighed (`player`).
//!
//! **The approximation** (stated in every report): in a pot of three or more players, the
//! opponents' answers to a bet are taken as independent given the public actions, and so
//! are their hands at a showdown; the cards their hands share are ignored (a folded player's
//! hand does not remove its cards from the deck either). With one opponent LBR6 is `lbr`'s
//! rule exactly. The approximation touches only LBR6's choices: it is still a legal way to
//! play that sees no hidden card, so what it wins stays a lower bound on what a best
//! response wins, only possibly a looser one. Against players who call everything its
//! values come out 1 to 4.5% above what it gets with 3 to 6 players (`tests/arena.rs`).
//!
//! - [`Lbr6Config`]: what LBR6 does on each street; [`Lbr6Config::fcpa6`] (Phase 8b's
//!   design: the given strategy before the flop, fold, call, pot or all in after it),
//!   [`Lbr6Config::wide`] (LBR6-wide-T: local on every street with ROADMAP 2.6's training
//!   grid of sizes) and [`Lbr6Config::wide_h`] (LBR6-wide-H, its held-out grid, never run
//!   before a gate).
//! - [`Lbr6`]: one seat of one hand (the ranges and the decision).
//! - [`Lbr6Setup`]: LBR6 as an arena agent against any [`lbr::Strategy`]: table blueprints,
//!   the chumps, search agents through their `Strategy` implementation, and any arena agent
//!   through its agent interface alone ([`AgentStrategy`]).
//! - [`run`]: a match with duplicate deals and seat rotation, bb/100 with standard errors,
//!   with A6 (all-hands averaging, `a6`) as a second figure.
//!
//! README.md has the design, the tests and the measured speeds; the full write-up is
//! `docs/research/runs/s0/lbr6.md`.

#![allow(clippy::needless_range_loop)]

pub mod a6;
pub mod agent;
pub mod agent_strategy;
pub mod bots;
pub mod cli;
pub mod config;
pub mod cut;
pub mod decisions;
pub mod force;
pub mod lab;
pub mod lines;
pub mod no_own_limp;
pub mod opponents;
pub mod player;
pub mod runner;
pub mod showdown;

pub use a6::{players_at_flop, DealScore, Lbr6Scorer, A6};
pub use agent::{
    shared, size_label, strategy_agent, visible_state, Lbr6Player, Lbr6Setup, SizeGain, Stats,
    StatsSummary,
};
pub use agent_strategy::AgentStrategy;
pub use bots::Overfold;
pub use config::{
    bets_fcpa, bets_wide, bets_wide_h, bets_wide_h_preflop, bets_wide_preflop,
    bets_wide_preflop_named, Bet, Equity,
    Lbr6Config, StreetPolicy,
};
pub use cut::Cut;
pub use decisions::DecisionRow;
pub use force::Force;
pub use lines::{by_line, preflop_line, ByLine, LineCell, LineHand, PreflopLine, LINES};
pub use no_own_limp::NoOwnLimp;
pub use opponents::{opponent, Opponent};
pub use player::{draw_action, form_pots, raise_targets, Evaluation, Lbr6, Shared};
pub use runner::{run, ByPlayers, Figure, Lbr6Match, Lbr6Report, APPROXIMATION};
