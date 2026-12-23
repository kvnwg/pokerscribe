//! Invented players: soft thresholds on a hand's place among all hands on the very board. Their
//! numbers are drawn wide, so that some of them are like nobody and some like almost anybody.

use nlhe::{Action, State};

use crate::cards::{GUTSHOT, STRONG_DRAW};
use crate::dice::Dice;
use crate::spot::{drawn, raise_to, Did, Facts};

/// The least chance a model gives to anything a player may do: nobody is ever ruled out.
pub const LEAST: f64 = 0.004;

#[derive(Clone, Copy, Debug)]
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
}

fn soft(x: f64) -> f64 {
    1.0 / (1.0 + (-x).exp())
}

impl Invented {
    pub fn drawn(dice: &mut Dice) -> Invented {
        let mut u = |low: f64, high: f64| dice.between(low, high);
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
        }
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
                let tight = match f.bet / f.bb {
                    b if b < 12.0 => 1.0,
                    b if b < 30.0 => 0.6,
                    _ => 0.35,
                };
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
            _ => {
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
    }
}
