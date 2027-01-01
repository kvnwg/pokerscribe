//! `search quality`: is a searcher any good, asked before anybody pays for a match
//! (`docs/research/runs/search_next/PLAN.md`). Three checks on one page, for free and without the
//! luck of a match's cards:
//!
//! - [`spots`]: what the play of one round gives up against a best reply, on real spots;
//! - [`reading`]: how well the searcher guesses the others' cards;
//! - [`decisions`]: thin rows and all-ins in its own play.
//!
//! [`turns`] is no part of the page: the slow judge of one question, whether turns with three players
//! should stop at the river card. Nor is [`rest`]: what the rest of a river is worth to several ways of playing it against
//! somebody whose hands and habits are known (`docs/research/runs/search_next/river/TRUTH.md`).
//!
//! The bars are the plan's and are printed beside each figure. The hands come from the seven
//! tuning tables and from copies of the file, never from a held-out table ([`hands`]).
//! [`vector`] is the reference for rivers with three players.
//!
//! Nothing here changes how a searcher plays: the checks call the functions its play calls.

pub mod decisions;
pub mod hands;
pub mod open;
pub mod page;
pub mod reading;
pub mod rest;
pub mod spots;
pub mod turns;
pub mod vector;

/// The fewest spots of a kind, or hands at a table, that a bar is read on.
pub const FEWEST: usize = 10;
/// The fewest decisions, or rows, that bar C is read on.
pub const FEWEST_DECISIONS: u64 = 50;

/// A mean and its standard error.
#[derive(Clone, Copy, Debug, Default, PartialEq)]
pub struct Mean {
    pub mean: f64,
    pub se: f64,
}

impl Mean {
    /// Of equally weighted figures.
    pub fn of(x: &[f64]) -> Mean {
        Mean::ratio(x.iter().map(|&x| (x, 1.0)))
    }

    /// Of a sum over a count when both come in groups `(sum, count)`: the groups are what
    /// varies, not the items inside them.
    pub fn ratio(groups: impl Iterator<Item = (f64, f64)>) -> Mean {
        let groups: Vec<(f64, f64)> = groups.filter(|g| g.1 > 0.0).collect();
        let k = groups.len() as f64;
        let count: f64 = groups.iter().map(|g| g.1).sum();
        if k < 2.0 {
            let mean = groups.first().map_or(0.0, |g| g.0 / g.1);
            return Mean { mean, se: 0.0 };
        }
        let mean = groups.iter().map(|g| g.0).sum::<f64>() / count;
        let off: f64 = groups.iter().map(|g| (g.0 - mean * g.1).powi(2)).sum();
        Mean {
            mean,
            se: (off * k / (k - 1.0)).sqrt() / count,
        }
    }
}
