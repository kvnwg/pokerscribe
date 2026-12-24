//! How often players fold, call and raise: the figures a table of weak players is held beside
//! real people's with.

use nlhe::{Action, Move, Street};

/// Counts of decisions: before the flop raise, call, fold, check; when nobody has bet after the
/// flop bet, check; facing a bet after the flop fold, call, raise.
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq)]
pub struct Counts {
    pub preflop: [u64; 4],
    pub free: [u64; 2],
    pub facing: [u64; 3],
}

impl Counts {
    /// Adds the moves of a hand made by the seats `who` accepts.
    pub fn add(&mut self, history: &[Move], who: impl Fn(usize) -> bool) {
        let (mut street, mut bet) = (Street::Preflop, false);
        for m in history {
            if m.street != street {
                (street, bet) = (m.street, false);
            }
            let raise = matches!(m.action, Action::RaiseTo(_));
            if who(m.seat as usize) {
                if street == Street::Preflop {
                    let i = match m.action {
                        Action::RaiseTo(_) => 0,
                        Action::Call => 1,
                        Action::Fold => 2,
                        Action::Check => 3,
                    };
                    self.preflop[i] += 1;
                } else if bet {
                    let i = if raise { 2 } else { (m.action == Action::Call) as usize };
                    self.facing[i] += 1;
                } else {
                    self.free[!raise as usize] += 1;
                }
            }
            bet |= raise;
        }
    }

    pub fn merge(&mut self, other: &Counts) {
        let add = |a: &mut [u64], b: &[u64]| a.iter_mut().zip(b).for_each(|(x, y)| *x += y);
        add(&mut self.preflop, &other.preflop);
        add(&mut self.free, &other.free);
        add(&mut self.facing, &other.facing);
    }

    /// In percent: raise, call, fold before the flop; bet when nobody has; fold, call, raise
    /// facing a bet.
    pub fn percent(&self) -> [f64; 7] {
        let share = |v: &[u64], i: usize| 100.0 * v[i] as f64 / v.iter().sum::<u64>().max(1) as f64;
        [
            share(&self.preflop, 0),
            share(&self.preflop, 1),
            share(&self.preflop, 2),
            share(&self.free, 0),
            share(&self.facing, 0),
            share(&self.facing, 1),
            share(&self.facing, 2),
        ]
    }
}

/// The names of [`Counts::percent`]'s figures.
pub const NAMES: [&str; 7] = [
    "pre raise",
    "pre call",
    "pre fold",
    "bet, checked to",
    "faced: fold",
    "faced: call",
    "faced: raise",
];

/// Real players at tables of 2 to 10 in 2009 (the audit of 23 Dec 2026, its appendix, section 4).
pub const REAL_ALL_TABLES: [f64; 7] = [14.0, 14.0, 69.0, 36.0, 53.0, 37.0, 10.0];

/// Real players at six-player tables: the 92,331 hands behind the tuning range's learned players
/// (`data/README.md`, `exam people`).
pub const REAL_SIX: [f64; 7] = [14.0, 11.0, 73.0, 35.0, 55.0, 35.0, 10.0];
