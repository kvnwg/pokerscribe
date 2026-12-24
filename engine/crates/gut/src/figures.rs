//! How often players fold, call and raise by street, how many hands they play, and what they show
//! down. The same program counts our players and real people.

use arena::ranker::to_eval;
use eval::{Category, Hand};
use nlhe::{Action, State, Street};

/// Counts over the seats somebody asked for.
#[derive(Clone, Debug, Default, PartialEq)]
pub struct Figures {
    /// Hands dealt to those seats; played by choice; raised; raised a raise, and chances to.
    pub hands: u64,
    pub played: u64,
    pub raised: u64,
    pub reraised: [u64; 2],
    /// First to come in before the flop: only called, raised.
    pub first_in: [u64; 2],
    /// Decisions before the flop: raise, call, fold, check.
    pub preflop: [u64; 4],
    /// Flop, turn, river: bet, check when nobody has bet; fold, call, raise against a bet.
    pub free: [[u64; 2]; 3],
    pub facing: [[u64; 3]; 3],
    /// Bets by size: under 0.4 of the pot, to 0.7, to 1.1, more.
    pub sizes: [u64; 4],
    /// Saw a flop; of those saw a showdown; of those won it.
    pub flops: u64,
    pub showdowns: u64,
    pub won: u64,
    /// The hands that won at a showdown: high card, pair, two pair, three, straight, flush, better.
    pub winners: [u64; 7],
    /// How those hands started: a pair, an ace, two high cards, suited (without the ones before),
    /// the rest.
    pub starts: [u64; 5],
}

/// The names of [`Figures::percent`].
pub const NAMES: [&str; 40] = [
    "hands played", "hands raised", "raises a raise when possible", "first in: only calls",
    "before the flop: raise", "before the flop: call", "before the flop: fold",
    "flop: bet when nobody has", "turn: bet when nobody has", "river: bet when nobody has",
    "flop, facing a bet: fold", "flop, facing a bet: call", "flop, facing a bet: raise",
    "turn, facing a bet: fold", "turn, facing a bet: call", "turn, facing a bet: raise",
    "river, facing a bet: fold", "river, facing a bet: call", "river, facing a bet: raise",
    "bets under 0.4 of the pot", "bets of 0.4 to 0.7", "bets of 0.7 to 1.1", "bets above 1.1",
    "of flops seen: went to a showdown", "of showdowns: won", "bets and raises for each call, times 100",
    "winner showed: high card", "winner showed: a pair", "winner showed: two pair", "winner showed: three of a kind",
    "winner showed: a straight", "winner showed: a flush", "winner showed: better",
    "winner started with: a pair", "winner started with: an ace", "winner started with: two high cards",
    "winner started with: suited, lower", "winner started with: anything else",
    "of hands: saw a flop", "of hands: saw a showdown",
];

/// The figures the players are judged by (DECISIONS.md): all but the bet sizes, the starts and the
/// ones that follow from others.
pub fn is_judged(i: usize) -> bool {
    matches!(i, 0..=1 | 4..=18 | 23..=24 | 26..=32)
}

impl Figures {
    /// Adds a finished hand, for the seats `who` accepts. `shown` says whose cards are known (a
    /// player who throws the cards away at a showdown has lost).
    pub fn add(&mut self, state: &State, who: impl Fn(usize) -> bool, shown: impl Fn(usize) -> bool) {
        let n = state.num_players();
        let bb = state.big_blind();
        let seats = (0..n).filter(|&s| who(s));
        self.hands += seats.clone().count() as u64;
        let (mut played, mut raised) = ([false; 6], [false; 6]);
        let (mut street, mut raises, mut calls) = (Street::Preflop, 0, 0);
        let mut pot = state.small_blind() + bb + state.ante() * n as u32;
        for m in state.history() {
            if m.street != street {
                (street, raises) = (m.street, 0);
            }
            let s = m.seat as usize;
            let raise = matches!(m.action, Action::RaiseTo(_));
            if who(s) && street == Street::Preflop {
                let i = match m.action {
                    Action::RaiseTo(_) => 0,
                    Action::Call => 1,
                    Action::Fold => 2,
                    Action::Check => 3,
                };
                self.preflop[i] += 1;
                played[s] |= i < 2;
                raised[s] |= i == 0;
                if raises == 1 && i < 3 {
                    self.reraised[1] += 1;
                    self.reraised[0] += raise as u64;
                }
                if raises == 0 && calls == 0 && i < 2 {
                    self.first_in[raise as usize] += 1;
                }
            } else if who(s) {
                let k = street.index() - 1;
                if raises == 0 {
                    self.free[k][!raise as usize] += 1;
                    if raise {
                        let share = m.added as f64 / pot as f64;
                        self.sizes[[0.4, 0.7, 1.1].iter().filter(|&&c| share >= c).count()] += 1;
                    }
                } else {
                    let i = if raise { 2 } else { (m.action == Action::Call) as usize };
                    self.facing[k][i] += 1;
                }
            }
            raises += raise as u32;
            calls += (m.action == Action::Call) as u32;
            pot += m.added;
        }
        self.played += played.iter().filter(|&&x| x).count() as u64;
        self.raised += raised.iter().filter(|&&x| x).count() as u64;
        if !state.saw_flop() {
            return;
        }
        // Who folded before the flop didn't see it.
        let mut out = [false; 6];
        for m in state.history().iter().filter(|m| m.street == Street::Preflop && m.action == Action::Fold) {
            out[m.seat as usize] = true;
        }
        self.flops += seats.clone().filter(|&s| !out[s]).count() as u64;
        if state.active_mask().count_ones() < 2 {
            return;
        }
        let strength = |s: usize| {
            let hole = state.hole_cards(s);
            state.deal().board.iter().chain(&hole).fold(Hand::new(), |h, &c| h.add(to_eval(c))).eval()
        };
        let best = (0..n).filter(|&s| !state.is_folded(s) && shown(s)).map(strength).max();
        for s in seats.filter(|&s| !state.is_folded(s)) {
            self.showdowns += 1;
            if !shown(s) || Some(strength(s)) != best {
                continue;
            }
            self.won += 1;
            let class = strength(s).category();
            self.winners[(class as usize).min(Category::FullHouse as usize)] += 1;
            let hole = state.hole_cards(s);
            let (a, b) = (hole[0] / 4, hole[1] / 4);
            let start = if a == b {
                0
            } else if a.max(b) == 12 {
                1
            } else if a.min(b) >= 8 {
                2
            } else if hole[0] % 4 == hole[1] % 4 {
                3
            } else {
                4
            };
            self.starts[start] += 1;
        }
    }

    pub fn merge(&mut self, o: &Figures) {
        fn add(a: &mut [u64], b: &[u64]) {
            a.iter_mut().zip(b).for_each(|(x, y)| *x += y);
        }
        for (a, b) in [
            (&mut self.hands, o.hands), (&mut self.played, o.played), (&mut self.raised, o.raised),
            (&mut self.flops, o.flops), (&mut self.showdowns, o.showdowns), (&mut self.won, o.won),
        ] {
            *a += b;
        }
        add(&mut self.reraised, &o.reraised);
        add(&mut self.first_in, &o.first_in);
        add(&mut self.preflop, &o.preflop);
        add(&mut self.sizes, &o.sizes);
        add(&mut self.winners, &o.winners);
        add(&mut self.starts, &o.starts);
        for k in 0..3 {
            add(&mut self.free[k], &o.free[k]);
            add(&mut self.facing[k], &o.facing[k]);
        }
    }

    /// The figures in percent, in the order of [`NAMES`].
    pub fn percent(&self) -> Vec<f64> {
        let of = |a: u64, b: u64| 100.0 * a as f64 / b.max(1) as f64;
        let share = |v: &[u64], i: usize| of(v[i], v.iter().sum());
        let mut x = vec![of(self.played, self.hands), of(self.raised, self.hands), of(self.reraised[0], self.reraised[1]), share(&self.first_in, 0)];
        x.extend((0..3).map(|i| share(&self.preflop, i)));
        x.extend((0..3).map(|k| share(&self.free[k], 0)));
        x.extend((0..9).map(|i| share(&self.facing[i / 3], i % 3)));
        x.extend((0..4).map(|i| share(&self.sizes, i)));
        x.push(of(self.showdowns, self.flops));
        x.push(of(self.won, self.showdowns));
        let bets: u64 = self.free.iter().map(|f| f[0]).chain(self.facing.iter().map(|f| f[2])).sum();
        x.push(of(bets, self.facing.iter().map(|f| f[1]).sum()));
        x.extend((0..7).map(|i| share(&self.winners, i)));
        x.extend((0..5).map(|i| share(&self.starts, i)));
        x.push(of(self.flops, self.hands));
        x.push(of(self.showdowns, self.hands));
        x
    }
}
