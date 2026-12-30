//! What a council believed when it left the file's move, and what the same models say if they are asked anew: **a measurement**, off by default
//! ([`crate::agent::Trial::diary`]). `docs/research/runs/council/huge_bets/PLAN.md`.
//!
//! It is written after the move is chosen, from the same deals, and changes nothing about it.

use std::cell::RefCell;

use nlhe::{Action, Card, State};

use crate::cards::mask;
use crate::deals::{dealt, Ours, Round, Way};
use crate::dice::mix;
use crate::fixed::{each, Clock, Followed, Others, Results, Stream, MOST};
use crate::rule::{pick, LOOKS};

/// Two moves with one hand of ours, as the average of the kinds sees them. In chips, over the whole hand.
#[derive(Clone, Copy, Debug, Default, PartialEq)]
pub struct Reckoned {
    /// What the first gains over the second, and its standard error.
    pub gain: f64,
    pub error: f64,
    /// Our chips at the end after each.
    pub worth: [f64; 2],
    /// How often the pot is ours just as it is: for a bet, that everybody folds to it.
    pub at_once: [f64; 2],
    /// What each kind alone sees: the gain and its standard error, by the kind's place in the library. 0 where there is no such kind.
    pub by_kind: [[f64; 2]; KINDS],
}

/// The most kinds that a council may ask.
pub const KINDS: usize = 6;

/// A move of a council's that isn't the file's.
#[derive(Clone, Debug, PartialEq)]
pub struct Entry {
    /// The council's move and the file's.
    pub moves: [Action; 2],
    /// By the deals on which it was chosen.
    pub then: Reckoned,
    /// By others, [`crate::agent::Trial::diary`] times as many.
    pub anew: Reckoned,
    /// How well each kind foretold everybody still in, in the hands before this one: a logarithm, by the kind's place in the library. Only differences mean
    /// something.
    pub told: [f64; KINDS],
}

thread_local! {
    static DIARY: RefCell<Vec<Entry>> = const { RefCell::new(vec![]) };
}

pub(crate) fn write(entry: Entry) {
    DIARY.with_borrow_mut(|all| all.push(entry));
}

/// The entries of this thread since the last time.
pub fn take() -> Vec<Entry> {
    DIARY.take()
}

/// Our chips if everybody still in folds.
pub fn at_once(s: &State, us: usize) -> i32 {
    s.pot() as i32 - s.committed()[us] as i32
}

/// `moves` with `hand` at `s`, as [`crate::fixed::judge_by`] reckons them on the average of the kinds in `order`: with its own `seed` and `times` 1 on the
/// very deals on which it chose. `own` is our file if it is one of the plans ([`crate::fixed::Weighing::by_file`]), `real` is [`crate::fixed::Weighing::real_draws`]. `None` if a kind has too few deals that leave us our cards.
#[allow(clippy::too_many_arguments)]
pub fn reckon(s: &State, others: &Others<'_>, order: &[usize], hand: [Card; 2], moves: [Action; 2], (own, real): (Option<&dyn crate::File>, bool), followed: &mut Followed, seed: u64, times: f64) -> Option<Reckoned> {
    let us = s.current_player().expect("our turn");
    let looks = LOOKS.map(|n| (n as f64 * times).round() as usize);
    let (hands, masks) = ([hand], [mask(&hand)]);
    let (mut ours, mut probs, clock) = (Ours::new(&hands, real), lbr::ActionProbs::new(), Clock::default());
    let folded = crate::playout::lost(s, us) as i32;
    let pot = at_once(s, us);
    let mut all = Reckoned::default();
    let mut squares = 0.0;
    for &kind in order {
        let suspects = &others.of_kind(kind, followed).suspects;
        let deal = |seed| {
            dealt(s, others.live(), seed, |k, dice| {
                let (model, hands) = pick(&suspects[k], dice);
                (Some(model), hands)
            })
            .feeling(others.moods())
        };
        let mut stream = Stream { deals: vec![], seed: mix(seed, 1 + kind as u64), deal, clock: &clock, most: (MOST as f64 * times).round() as usize };
        let mut results = Results::new(1, 2, crate::playout::PLANS.len() + own.is_some() as usize, folded, looks);
        let (mut from, mut open) = ([0], [true]);
        for (second, look) in looks.into_iter().enumerate() {
            if second == 1 {
                (0..2).for_each(|slot| results.look_again(slot, folded));
            }
            each(&mut stream, &masks, &mut open, &mut from, look, |deal, with| {
                let mut ways: Vec<Way> = vec![];
                for (slot, &next) in moves.iter().enumerate().filter(|x| *x.1 != Action::Fold) {
                    ways.extend(results.places(slot).map(|(plan, place)| Way { hand: 0, plan, to: (place + with[0].1) as u32, next }));
                }
                Round { us, deal, ours: &mut ours, file: None, own, anew: None, guests: None, results: &mut results.chips, probs: &mut probs }.play(&mut ways);
            });
        }
        if !open[0] {
            return None;
        }
        let (gain, error) = results.gain(0, 0, 1);
        all.gain += gain;
        all.by_kind[kind] = [gain, error];
        squares += error * error;
        for slot in 0..2 {
            let line: Vec<i32> = results.best(slot).concat();
            let share = |n: f64| n / line.len() as f64;
            all.worth[slot] += share(line.iter().map(|&x| x as f64).sum());
            all.at_once[slot] += share(line.iter().filter(|&&x| x == pot).count() as f64);
        }
    }
    let n = order.len() as f64;
    Some(Reckoned { gain: all.gain / n, error: squares.sqrt() / n, worth: all.worth.map(|x| x / n), at_once: all.at_once.map(|x| x / n), by_kind: all.by_kind })
}
