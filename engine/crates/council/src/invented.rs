//! Invented players: soft thresholds on a hand's place among all hands on the very board. Their
//! numbers are drawn wide, so that some of them are like nobody and some like almost anybody.

use std::sync::{Arc, OnceLock};

use nlhe::{Action, State};

use crate::cards::{Starts, GUTSHOT, STARTS, STRONG_DRAW};
use crate::dice::Dice;
use crate::spot::{drawn, raise_to, Did, Facts};

/// The least chance a model gives to anything a player may do: nobody is ever ruled out.
pub const LEAST: f64 = 0.004;

#[derive(Clone, Debug)]
pub struct Invented {
    limp: f64,
    open: f64,
    open_often: f64,
    reraise: f64,
    call_raise: f64,
    /// How soft the thresholds are before the flop, and after it.
    soft_start: f64,
    soft: f64,
    bet: f64,
    bet_often: f64,
    bluff: f64,
    call: f64,
    /// How much more a hand must be worth to call a bigger bet.
    call_price: f64,
    raise: f64,
    raise_often: f64,
    /// What a draw counts for.
    strong_draw: f64,
    gutshot: f64,
    /// Bets, in pots, from the first to the second.
    size: (f64, f64),
    kept: Arc<Kept>,
}

/// Chances worked out once: before the flop, and after it when nobody has bet, a spot has only a few
/// cases for these players.
#[derive(Debug)]
struct Kept {
    /// By case and what was done, then by starting hand.
    before: [OnceLock<Box<[f64; STARTS]>>; 64],
    /// The same for [`ROWS`] when checking is free.
    free: [OnceLock<Box<[f64; ROWS]>>; 8],
}

/// Hands after the flop by hundredths of their place and by draw ([`crate::cards::OnBoard::row`]).
pub const ROWS: usize = 3 * 101;

fn soft(x: f64) -> f64 {
    1.0 / (1.0 + (-x).exp())
}

impl Invented {
    pub fn drawn(dice: &mut Dice) -> Invented {
        Invented::by(|low, high| dice.between(low, high))
    }

    /// Somebody of a wide crowd: every number has a middle that `crowd` draws from bounds half as wide again on both sides, and this player is somewhere around it. The same `crowd` for
    /// everybody of a crowd. Only for practice (`docs/research/runs/council/answers/README.md`).
    pub fn of_crowd(mut crowd: Dice, dice: &mut Dice) -> Invented {
        let spread = crowd.between(0.1, 0.8);
        Invented::by(|low, high| {
            let half = 0.5 * (high - low);
            let (least, most) = ((low - half).max(0.25 * low), if high <= 1.0 { (high + half).min(1.0) } else { high + half });
            let middle = crowd.between(least, most);
            (middle + spread * (high - low) * (dice.unit() - 0.5)).clamp(least, most)
        })
    }

    fn by(mut u: impl FnMut(f64, f64) -> f64) -> Invented {
        let limp = u(0.10, 0.75);
        Invented {
            limp,
            open: (limp + 0.03) * u(0.05, 1.0),
            open_often: u(0.6, 1.0),
            reraise: u(0.005, 0.14),
            call_raise: limp * u(0.2, 0.9),
            soft_start: u(0.015, 0.07),
            bet: u(0.5, 0.95),
            bet_often: u(0.15, 1.0),
            bluff: u(0.0, 0.5),
            call: u(0.2, 0.85),
            call_price: u(0.0, 1.5),
            raise: u(0.8, 0.99),
            raise_often: u(0.1, 1.0),
            soft: u(0.02, 0.10),
            strong_draw: u(0.45, 0.9),
            gutshot: u(0.3, 0.7),
            size: (u(0.25, 0.65), u(0.65, 1.4)),
            kept: Arc::new(Kept {
                before: std::array::from_fn(|_| OnceLock::new()),
                free: std::array::from_fn(|_| OnceLock::new()),
            }),
        }
    }

    /// How a bet before the flop frightens: the number of the case and what thresholds shrink to.
    fn tight(f: &Facts) -> (usize, f64) {
        match f.bet / f.bb {
            b if b < 12.0 => (0, 1.0),
            b if b < 30.0 => (1, 0.6),
            _ => (2, 0.35),
        }
    }

    /// The chance of doing `did` before the flop, by starting hand.
    pub fn before(&self, f: &Facts, did: Did) -> &[f64; STARTS] {
        let bet = if f.unraised() { 3 } else { Invented::tight(f).0 };
        let case = (bet * 2 + f.free() as usize) * 2 + f.can_raise as usize;
        self.kept.before[case * 4 + did as usize].get_or_init(|| {
            let places = &Starts::get().places;
            Box::new(std::array::from_fn(|k| self.chances(f, places[k])[did as usize].max(LEAST)))
        })
    }

    /// The chance of doing `did` after the flop, for the `rows` that count (the others stay 0).
    pub fn after(&self, f: &Facts, did: Did, rows: &[u16]) -> [f64; ROWS] {
        let chance = |row: usize| {
            let x = self.worth((row % 101) as f64 / 100.0, (row / 101) as u8);
            self.chances(f, x)[did as usize].max(LEAST)
        };
        if f.free() {
            let kept = &self.kept.free[f.can_raise as usize * 4 + did as usize];
            return **kept.get_or_init(|| Box::new(std::array::from_fn(chance)));
        }
        let mut all = [0.0; ROWS];
        rows.iter().for_each(|&r| all[r as usize] = chance(r as usize));
        all
    }

    /// What a hand counts for after the flop: its place, or more with a draw.
    pub fn worth(&self, place: f64, draw: u8) -> f64 {
        match draw {
            STRONG_DRAW => place.max(self.strong_draw),
            GUTSHOT => place.max(self.gutshot),
            _ => place,
        }
    }

    /// The chance of each action ([`Did`]). `x`: before the flop the hand's place (0 the best),
    /// after it [`Invented::worth`] (1 the best).
    pub fn chances(&self, f: &Facts, x: f64) -> [f64; 4] {
        let (raise, stay) = if f.preflop {
            if f.unraised() {
                (self.open_often * soft((self.open - x) / self.soft_start), soft((self.limp - x) / self.soft_start))
            } else {
                let tight = Invented::tight(f).1;
                (
                    soft((self.reraise * tight - x) / (0.5 * self.soft_start * tight)),
                    soft((self.call_raise * tight - x) / (self.soft_start * tight)),
                )
            }
        } else if f.free() {
            let bets = self.bet_often * soft((x - self.bet) / self.soft) + self.bluff * soft((0.4 - x) / 0.1);
            (bets.min(0.97), 1.0)
        } else {
            let needs = self.call + self.call_price * (f.price() - 0.25);
            (self.raise_often * soft((x - self.raise) / (0.5 * self.soft)), soft((x - needs) / self.soft))
        };
        f.chances(raise, stay)
    }

    pub fn act(&self, s: &State, f: &Facts, x: f64, dice: &mut Dice) -> Action {
        let picked = drawn(&self.chances(f, x), dice.unit(), Did::Raise as usize);
        let z = dice.unit();
        match picked {
            0 => Action::Fold,
            1 => Action::Check,
            2 => Action::Call,
            _ => self.raise(s, f, z),
        }
    }

    /// Its bet or raise, with a number `z` from 0 to 1 for the size.
    pub(crate) fn raise(&self, s: &State, f: &Facts, z: f64) -> Action {
        let to = if f.preflop {
            if f.unraised() {
                (2.5 + 1.5 * z) * f.bb
            } else {
                f.bet * 3.0
            }
        } else if f.free() {
            f.bet + f.bb.max((self.size.0 + (self.size.1 - self.size.0) * z) * f.pot)
        } else {
            f.bet * 3.0 + f.pot * 0.2
        };
        raise_to(s, f.most.min(to))
    }
}
