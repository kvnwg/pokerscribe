//! Hand-written amateurs: they sort hands as people name them (top pair, a draw, nothing) and don't
//! think in shares or odds.

use nlhe::{Action, State};

use crate::dice::Dice;
use crate::spot::{check_or_call, check_or_fold, raise_to, Did, Facts};

#[derive(Clone, Copy, Debug)]
pub struct Amateur {
    /// The best share of hands it plays, raises, calls a raise with and raises again with.
    limps: f64,
    raises: f64,
    calls_raise: f64,
    reraises: f64,
    /// Calls bigger bets with a small pair.
    loves_pairs: bool,
    /// Its bets, in pots: with top pair or a bluff, and with more.
    small: f64,
    big: f64,
    /// How often it bets nothing on the river; half as often before.
    bluffs: f64,
    /// How often it raises a bet with two pair or more.
    raises_big: f64,
    /// It sees draws as people do ([`crate::cards::real_draw`]).
    pub(crate) real_draws: bool,
}

/// What an amateur holds: its place before the flop by [`crate::cards::Starts::looks`], what it sees after it
/// ([`crate::cards::seen_by_amateur`]) and whether it has a draw.
#[derive(Clone, Copy, Debug, Default)]
pub struct Holds {
    pub place: f64,
    pub made: u8,
    pub draw: bool,
}

const RAISES_ITS_BEST: f64 = 0.7;
const BETS_BIG_HANDS: f64 = 0.8;
const BETS_TOP_PAIR: f64 = 0.6;

impl Amateur {
    pub fn drawn(dice: &mut Dice) -> Amateur {
        Amateur {
            limps: dice.between(0.22, 0.70),
            raises: dice.between(0.02, 0.22),
            calls_raise: dice.between(0.12, 0.45),
            reraises: dice.between(0.005, 0.07),
            loves_pairs: dice.unit() < 0.5,
            small: dice.between(0.25, 0.65),
            big: dice.between(0.6, 1.3),
            bluffs: dice.between(0.02, 0.45),
            raises_big: dice.between(0.15, 0.85),
            real_draws: false,
        }
    }

    /// The best share of hands it stays in with, before the flop.
    fn stays(&self, f: &Facts) -> f64 {
        if f.unraised() {
            return self.limps;
        }
        self.calls_raise * if f.bet >= 20.0 * f.bb { 0.35 } else { 1.0 }
    }

    fn calls(&self, f: &Facts, h: &Holds) -> bool {
        let price = f.price();
        let pair = if self.loves_pairs { 0.34 } else { 0.22 };
        (h.made == 2 && price <= 0.40) || (h.made == 1 && price <= pair) || (h.draw && price <= 0.36)
    }

    fn bluffs(&self, river: bool) -> f64 {
        if river {
            self.bluffs
        } else {
            self.bluffs / 2.0
        }
    }

    /// The chance of each action.
    pub fn chances(&self, f: &Facts, h: &Holds, river: bool) -> [f64; 4] {
        let yes = |x: bool| if x { 1.0 } else { 0.0 };
        let (raise, stay) = if f.preflop {
            let raise = if f.unraised() {
                if h.place <= self.raises {
                    RAISES_ITS_BEST
                } else {
                    0.0
                }
            } else {
                yes(h.place <= self.reraises)
            };
            (raise, yes(h.place <= self.stays(f)))
        } else if f.free() {
            let bets = match h.made {
                0 => self.bluffs(river),
                1 => 0.0,
                2 => BETS_TOP_PAIR,
                _ => BETS_BIG_HANDS,
            };
            (bets, 1.0)
        } else if h.made >= 3 {
            (self.raises_big, 1.0)
        } else {
            (0.0, yes(self.calls(f, h)))
        };
        f.chances(raise, stay)
    }

    /// The chance of doing `did` after the flop: twice what the player sees ([`Holds::made`]), and one more with a draw.
    pub(crate) fn after(&self, f: &Facts, did: Did, river: bool) -> [f64; 8] {
        std::array::from_fn(|row| self.chances(f, &Holds { place: 0.0, made: (row / 2) as u8, draw: row % 2 == 1 }, river)[did as usize])
    }

    pub fn act(&self, s: &State, f: &Facts, h: &Holds, dice: &mut Dice) -> Action {
        let to = |x: f64| raise_to(s, f.most.min(x));
        let stay = |x: bool| if x { check_or_call(f) } else { check_or_fold(f) };
        if f.preflop {
            if f.unraised() {
                if h.place <= self.raises && dice.unit() < RAISES_ITS_BEST {
                    return to((2.5 + 2.5 * dice.unit()) * f.bb);
                }
            } else if h.place <= self.reraises {
                return to(f.bet * 3.0);
            }
            return stay(h.place <= self.stays(f));
        }
        if f.free() {
            let (often, size) = match h.made {
                0 => (self.bluffs(s.board().len() == 5), self.small),
                1 => return Action::Check,
                2 => (BETS_TOP_PAIR, self.small),
                _ => (BETS_BIG_HANDS, self.big),
            };
            if dice.unit() < often {
                return to(f.bet + f.bb.max(size * f.pot));
            }
            return Action::Check;
        }
        if h.made >= 3 {
            return if dice.unit() < self.raises_big { to(f.bet * 2.8 + f.pot * 0.3) } else { Action::Call };
        }
        stay(self.calls(f, h))
    }

    /// Its bet or raise with this hand, whatever made it raise.
    pub(crate) fn raise(&self, s: &State, f: &Facts, h: &Holds, dice: &mut Dice) -> Action {
        let to = match (f.preflop, f.unraised(), f.free()) {
            (true, true, _) => (2.5 + 2.5 * dice.unit()) * f.bb,
            (true, false, _) => f.bet * 3.0,
            (false, _, true) => f.bet + f.bb.max(if h.made >= 3 { self.big } else { self.small } * f.pot),
            (false, _, false) => f.bet * 2.8 + f.pot * 0.3,
        };
        raise_to(s, f.most.min(to))
    }
}
