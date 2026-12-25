//! How a player plays, as the figures players talk about, and how much people differ in each.
//!
//! The same counting for recorded and for invented people, so the two can stand side by side.

use nlhe::{Action, State, Street};

/// The figures, in the order of [`count`].
pub const NAMES: [&str; HABITS] = [
    "plays a hand",
    "raises before the flop",
    "limps, when nobody has raised",
    "raises a raise",
    "folds to a raise of their raise",
    "bets the flop, if nobody has",
    "bets the flop after raising before it",
    "bets the turn, if nobody has",
    "bets the river, if nobody has",
    "folds to a bet on the flop",
    "folds to a bet on the turn",
    "folds to a bet on the river",
    "raises a bet after the flop",
    "sees the showdown, once on the flop",
    "wins at the showdown",
];
pub const HABITS: usize = 15;

/// Chances and times taken, for each figure.
pub type Counts = [[u32; 2]; HABITS];

/// What `seat` did in a finished hand. `won` says whether they came out ahead.
pub fn count(state: &State, seat: usize, won: bool, out: &mut Counts) {
    let mut add = |i: usize, did: bool| {
        out[i][0] += 1;
        out[i][1] += did as u32;
    };
    let (mut street, mut raises, mut last) = (Street::Preflop, 0, None);
    let (mut entered, mut raised, mut limped, mut could_limp, mut acted) = (false, false, false, false, false);
    let mut led = None;
    for m in state.history() {
        if m.street != street {
            led = last.or(led);
            (street, raises, last) = (m.street, 0, None);
        }
        let raise = matches!(m.action, Action::RaiseTo(_));
        if m.seat as usize == seat {
            let fold = m.action == Action::Fold;
            match street {
                Street::Preflop => {
                    acted = true;
                    entered |= raise || m.action == Action::Call;
                    if raises == 0 && m.action != Action::Check {
                        could_limp = true;
                        limped |= m.action == Action::Call;
                    }
                    if raises == 1 && last != Some(seat) {
                        add(3, raise);
                    }
                    if raises == 2 && raised {
                        add(4, fold);
                    }
                    raised |= raise;
                }
                _ if raises == 0 => {
                    let i = [5, 7, 8][street.index() - 1];
                    add(i, raise);
                    if i == 5 && led == Some(seat) {
                        add(6, raise);
                    }
                }
                _ => {
                    if raises == 1 {
                        add(8 + street.index(), fold);
                    }
                    add(12, raise);
                }
            }
        }
        if raise {
            raises += 1;
            last = Some(m.seat as usize);
        }
    }
    if acted {
        add(0, entered);
        add(1, raised);
    }
    if could_limp {
        add(2, limped);
    }
    let folded_early = state.history().iter().any(|m| m.seat as usize == seat && m.street == Street::Preflop && m.action == Action::Fold);
    if state.board().len() >= 3 && !folded_early {
        let shown = state.active_mask().count_ones() >= 2 && !state.is_folded(seat);
        add(13, shown);
        if shown {
            add(14, won);
        }
    }
}

/// A person's counts in every other hand, and in the hands between.
pub type Halves = [Counts; 2];

/// One figure over many people: everybody's mean, and how far people really differ.
#[derive(Clone, Copy, Debug, Default)]
pub struct Figure {
    pub mean: f64,
    pub mean_error: f64,
    /// The spread between people that repeats from one half of their hands to the other.
    pub spread: f64,
    pub spread_error: f64,
    pub people: usize,
}

/// Figure `i` over people with their weights.
///
/// The mean is what a table of these people does: everybody's chances and times count by the hand,
/// so somebody who was watched longer counts no more. For the spread a person needs `least`
/// chances in each half.
pub fn figure(people: &[(f64, Halves)], i: usize, least: u32) -> Figure {
    // Weight, chances and times taken by the hand, the rate in each half (if there are enough).
    type One = (f64, f64, f64, Option<[f64; 2]>);
    let one = |(w, h): &(f64, Halves)| -> One {
        let hands = (h[0][0][0] + h[1][0][0]).max(1) as f64;
        let sum = |k: usize| (h[0][i][k] + h[1][i][k]) as f64 / hands;
        let rates = h.iter().all(|c| c[i][0] >= least).then(|| [0, 1].map(|k: usize| h[k][i][1] as f64 / h[k][i][0] as f64));
        (*w, w * sum(0), w * sum(1), rates)
    };
    let all: Vec<One> = people.iter().filter(|p| p.0 > 0.0).map(one).collect();
    let of = |v: &mut dyn Iterator<Item = One>| -> (f64, f64) {
        let (mut chances, mut times, mut w, mut a, mut b, mut ab) = (0.0, 0.0, 0.0, 0.0, 0.0, 0.0);
        for (x, c, t, rates) in v {
            chances += c;
            times += t;
            if let Some([p, q]) = rates {
                w += x;
                a += x * p;
                b += x * q;
                ab += x * p * q;
            }
        }
        (times / chances, (ab / w - a / w * b / w).max(0.0).sqrt())
    };
    let enough = all.iter().filter(|x| x.3.is_some()).count();
    if enough < 3 {
        return Figure::default();
    }
    let (mean, spread) = of(&mut all.iter().copied());
    // The error by drawing the people again.
    let mut rng = nlhe::Rng::new(9);
    let again: Vec<(f64, f64)> = (0..200)
        .map(|_| {
            let picks: Vec<usize> = (0..all.len()).map(|_| rng.below(all.len() as u64) as usize).collect();
            of(&mut picks.iter().map(|&k| all[k]))
        })
        .collect();
    let error = |f: &dyn Fn(&(f64, f64)) -> f64| {
        let m = again.iter().map(f).sum::<f64>() / again.len() as f64;
        (again.iter().map(|x| (f(x) - m).powi(2)).sum::<f64>() / again.len() as f64).sqrt()
    };
    Figure { mean, mean_error: error(&|x| x.0), spread, spread_error: error(&|x| x.1), people: enough }
}

/// The rates of figure `i` that a tenth, half and nine tenths of the people stay under, by weight. Only for
/// figures with many chances a person: the luck of few is still in it.
pub fn tenths(people: &[(f64, Halves)], i: usize) -> [f64; 3] {
    let rate = |(w, h): &(f64, Halves)| (h[0][i][0] + h[1][i][0] > 0).then(|| ((h[0][i][1] + h[1][i][1]) as f64 / (h[0][i][0] + h[1][i][0]) as f64, *w));
    let mut all: Vec<(f64, f64)> = people.iter().filter(|p| p.0 > 0.0).filter_map(rate).collect();
    all.sort_by(|a, b| a.0.total_cmp(&b.0));
    let whole: f64 = all.iter().map(|x| x.1).sum();
    [0.1, 0.5, 0.9].map(|part| {
        let mut sum = 0.0;
        all.iter().find(|x| {
            sum += x.1;
            sum >= part * whole
        })
        .map_or(0.0, |x| x.0)
    })
}
