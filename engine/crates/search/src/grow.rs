//! A blind share that grows (`docs/research/runs/search_next/PLAN.md`, repair 2's second idea).
//!
//! A searcher reads its opponents by its own file: what would the file hold, doing this? At a table
//! of players who are nothing like the file that reading is worse than none. Here every player is
//! seen as one who, hand by hand, either plays like the file or plays blindly, and the share of a
//! blind guess in their range is the chance of the second.
//!
//! - In a hand, `P` is the chance that the file does everything the player has done so far, averaged
//!   over the hands they can hold (with the hand itself once it was shown), and `Q` the same for a
//!   blind player, who picks every kind of move (fold, check or call, bet or raise) equally often.
//!   The share is `b Q / (b Q + (1 - b) P)` ([`share`], [`evidence`]).
//! - `b` is the player's base share, learned over the hands of a session: the mean of the shares at
//!   the ends of the hands, the start share counted as [`Grow::weight`] hands ([`Note`]).
//!
//! Off unless a searcher's name asks for it (`blind=grow:START:WEIGHT`). It needs to know who sits
//! where: [`crate::six::Search6::knowing`] takes the base shares, and without them every opponent is a new player.

use lbr::PublicState;
use nlhe::{Card, State};

use crate::cards::{blocked, card_mask, NUM_COMBOS};
use crate::real::{config, rebuild_actions};
use crate::table::{ActionModel, TableRanges};

/// The least chance an action counts with.
pub const LEAST: f64 = 0.001;

/// No share is larger: a range is never all guess.
const MOST: f64 = 0.999;

/// The two settings.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Grow {
    /// The base share of a player never met.
    pub start: f64,
    /// How many hands the start share counts for.
    pub weight: f64,
}

impl Grow {
    /// `START:WEIGHT`.
    pub fn named(text: &str) -> Result<Grow, String> {
        let number = |x: &str| x.parse::<f64>().ok().filter(|x| x.is_finite());
        let both = text.split_once(':').and_then(|(s, w)| Some((number(s)?, number(w)?)));
        match both {
            Some((start, weight)) if start > 0.0 && start < 1.0 && weight > 0.0 => Ok(Grow { start, weight }),
            _ => Err(format!("grow:{text}: grow:START:WEIGHT, a share between 0 and 1 and a number of hands")),
        }
    }
}

/// What is known of one player.
#[derive(Clone, Copy, Debug, Default, PartialEq)]
pub struct Note {
    /// The shares at the ends of the hands, added up.
    sum: f64,
    hands: u32,
}

impl Note {
    /// The player's base share.
    pub fn base(&self, grow: &Grow) -> f64 {
        (grow.weight * grow.start + self.sum) / (grow.weight + self.hands as f64)
    }

    /// A hand is over: `evidence` is the player's in it ([`evidence`]).
    pub fn learn(&mut self, grow: &Grow, evidence: f64) {
        self.sum += share(self.base(grow), evidence);
        self.hands += 1;
    }
}

/// The share of a player of base share `base` with the `evidence` of a hand.
pub fn share(base: f64, evidence: f64) -> f64 {
    let odds = base / (1.0 - base) * evidence.exp();
    if odds.is_finite() { (odds / (1.0 + odds)).min(MOST) } else { MOST }
}

/// For every seat, how much likelier a blind player is than the file to have acted as the seat did
/// in the first `len` actions of `public`'s hand: `ln (Q / P)`. `shown` says the cards of a seat
/// that turned them up.
pub fn evidence(
    public: &PublicState<'_>,
    len: usize,
    file: &dyn ActionModel,
    shown: &dyn Fn(usize) -> Option<[Card; 2]>,
) -> Vec<f64> {
    let mut state = rebuild_actions(&config(public), &[], public.board());
    let mut ranges = TableRanges::uniform(public.num_players());
    let mut out = vec![0.0; public.num_players()];
    for m in &public.history()[..len] {
        let (seat, before) = (m.seat as usize, PublicState::new(&state));
        let chance = match shown(seat) {
            Some(hand) => {
                let mut p = [0.0];
                file.probs(&before, m.action, &[hand], &mut p);
                p[0]
            }
            None => {
                let mask = card_mask(before.board());
                let mass = |w: &[f64]| (0..NUM_COMBOS).filter(|&c| !blocked(c, mask)).map(|c| w[c]).sum::<f64>();
                let all = mass(ranges.seat(seat));
                match ranges.update(&before, m.action, file) {
                    crate::table::Update::Applied => mass(ranges.seat(seat)) / all,
                    crate::table::Update::Kept => 0.0,
                }
            }
        };
        out[seat] -= kinds(&state).ln() + chance.max(LEAST).ln();
        state.apply(m.action).expect("the public history is legal in its own table");
    }
    out
}

/// How many kinds of move there are at `state`: fold, check or call, bet or raise.
fn kinds(state: &State) -> f64 {
    let legal = state.legal_actions();
    1.0 + legal.fold as u8 as f64 + legal.raise.is_some() as u8 as f64
}
