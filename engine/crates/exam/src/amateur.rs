//! Hand-written amateurs: players who go by what their cards look like and by habit.
//!
//! They have nothing in common with the simulator's formula, which turns every hand into one
//! strength number. An amateur likes suited, connected and high cards more than they deserve,
//! limps, has a favourite bet size, slow-plays or not, calls with "a pair" up to some price,
//! chases, and now and then calls the river to see. Every habit is a number of its own, drawn
//! for each player from the ranges in [`Amateur::drawn`]. The ranges are written from common
//! knowledge of such players and checked only against real people's shares of actions
//! (`exam tables`), never against the held-out bots.

use arena::{Player, View};
use nlhe::{Action, Rng, Street};

use crate::people::unit;
use crate::spot::{draw, kind_of_hand};

/// One player's habits.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Amateur {
    /// The share of starting hands the player wants to see a flop with.
    pub plays: f64,
    /// The share worth a raise, and the chance of only limping or calling with one.
    pub raises: f64,
    pub limps_anyway: f64,
    /// How much of `plays` still calls a raise.
    pub sticks: f64,
    /// The share of hands that raise again.
    pub reraises: f64,
    /// The first raise in big blinds.
    pub open: f64,
    /// The chance of betting a big hand, top pair, a smaller pair, a draw, nothing, and nothing
    /// after having raised before the flop.
    pub bets: [f64; 6],
    /// The favourite bet, as a share of the pot, and how far it strays.
    pub size: f64,
    pub stray: f64,
    /// The highest price (the call's share of the final pot) paid with top pair, a smaller
    /// pair, a strong draw and a gutshot.
    pub pays: [f64; 4],
    /// The chance of raising a bet with a big hand, and with a strong draw.
    pub raises_big: f64,
    pub semi_bluff: f64,
    /// The chance of calling a river bet with a losing hand, to see.
    pub curious: f64,
}

/// How good a starting hand looks: high cards, a pair, the same suit, close together.
fn looks(hole: [nlhe::Card; 2]) -> f64 {
    let (a, b) = ((hole[0] / 4) as f64, (hole[1] / 4) as f64);
    let (high, low) = (a.max(b), a.min(b));
    let gap = high - low;
    let face = if low >= 8.0 { 3.0 } else { 0.0 };
    let suited = if hole[0] % 4 == hole[1] % 4 { 5.0 } else { 0.0 };
    let ace = if high == 12.0 { 3.0 } else { 0.0 };
    if gap == 0.0 {
        16.0 + 1.6 * high
    } else {
        high + 0.7 * low + face + suited + ace + (4.0 - gap).max(0.0) * 0.8
    }
}

/// The share of all starting hands that look at least as good.
pub fn rank(hole: [nlhe::Card; 2]) -> f64 {
    static ALL: std::sync::OnceLock<Vec<f64>> = std::sync::OnceLock::new();
    let all = ALL.get_or_init(|| {
        let pairs = (0..52u8).flat_map(|a| (0..a).map(move |b| [a, b]));
        let mut v: Vec<f64> = pairs.map(looks).collect();
        v.sort_by(f64::total_cmp);
        v
    });
    let mine = looks(hole);
    1.0 - all.partition_point(|&x| x < mine) as f64 / all.len() as f64
}

impl Amateur {
    /// A player with habits drawn from the ranges.
    pub fn drawn(rng: &mut Rng) -> Amateur {
        let mut u = |a: f64, b: f64| a + (b - a) * unit(rng);
        let plays = u(0.15, 0.55);
        Amateur {
            plays,
            raises: plays * u(0.15, 0.85),
            limps_anyway: u(0.0, 0.5),
            sticks: u(0.25, 0.8),
            reraises: u(0.01, 0.07),
            open: u(2.0, 5.0),
            bets: [u(0.6, 1.0), u(0.45, 0.95), u(0.1, 0.55), u(0.15, 0.65), u(0.02, 0.35), u(0.25, 0.85)],
            size: u(0.3, 1.0),
            stray: u(0.0, 0.3),
            pays: [u(0.3, 0.5), u(0.15, 0.36), u(0.2, 0.4), u(0.05, 0.25)],
            raises_big: u(0.2, 0.9),
            semi_bluff: u(0.0, 0.25),
            curious: u(0.0, 0.12),
        }
    }

    fn preflop(&self, view: &View<'_>, rng: &mut Rng) -> Action {
        let (bb, bet) = (view.big_blind() as f64, view.max_bet() as f64);
        let share = rank(view.hole());
        if bet <= bb {
            if share <= self.raises && unit(rng) >= self.limps_anyway {
                let limps = view.history().iter().filter(|m| m.action == Action::Call).count();
                return view.raise_to(((self.open + limps as f64) * bb).round() as u32);
            }
            return if share <= self.plays { view.check_or_call() } else { view.check_or_fold() };
        }
        // A bigger raise scares some hands away; one's own money in the pot brings some back.
        let scare = (3.5 * bb / bet).clamp(0.08, 1.0).sqrt();
        let paid = view.bets()[view.seat()] as f64 / bet;
        if share <= self.reraises * scare {
            return view.raise_to((3.0 * bet).round() as u32);
        }
        if share <= self.plays * (self.sticks * scare).max(0.8 * paid) {
            view.check_or_call()
        } else {
            view.check_or_fold()
        }
    }

    fn postflop(&self, view: &View<'_>, rng: &mut Rng) -> Action {
        let kind = kind_of_hand(view.hole(), view.board());
        let drawing = draw(view.hole(), view.board());
        let class = match kind {
            21.. => 0,
            15..=20 => 1,
            9..=14 => 2,
            _ if drawing == 2 => 3,
            _ => 4,
        };
        let pot = view.pot() as f64;
        if view.to_call() == 0 {
            let raised = view.history().iter().rfind(|m| m.street == Street::Preflop && matches!(m.action, Action::RaiseTo(_)));
            let led = raised.is_some_and(|m| m.seat as usize == view.seat());
            let habit = if class == 4 && led && view.street() == Street::Flop { 5 } else { class };
            if unit(rng) >= self.bets[habit] {
                return Action::Check;
            }
            let size = self.size + self.stray * (2.0 * unit(rng) - 1.0);
            return view.raise_to((size.max(0.1) * pot).max(view.big_blind() as f64).round() as u32);
        }
        let owed = view.to_call() as f64;
        let price = owed / (pot + owed);
        let raise = |view: &View<'_>| view.raise_to((2.8 * view.max_bet() as f64).round() as u32);
        let pays = match class {
            0 if unit(rng) < self.raises_big => return raise(view),
            0 => return Action::Call,
            1 => self.pays[0],
            2 => self.pays[1],
            3 if unit(rng) < self.semi_bluff => return raise(view),
            3 => self.pays[2],
            _ if drawing == 1 => self.pays[3],
            _ => 0.0,
        };
        let river = view.street() == Street::River;
        if price <= pays || (river && unit(rng) < self.curious) {
            Action::Call
        } else {
            Action::Fold
        }
    }
}

impl Player for Amateur {
    fn act(&mut self, view: &View<'_>) -> Action {
        let mut rng = view.rng();
        if view.street() == Street::Preflop {
            self.preflop(view, &mut rng)
        } else {
            self.postflop(view, &mut rng)
        }
    }
}
