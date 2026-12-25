//! People fold to big bets more often than our models think: `docs/research/runs/council/big_bets/README.md`. One correction for that, the same for every
//! player and at every table. **Off unless a name asks for it** (`shy=...`, [`crate::agent::Trial::shy`]): the frozen councils don't.
//!
//! After the flop and against a bet, a hand that a share u of all hands beat on this board stays in with exp(-c u) of the chance that the model gives it. So
//! the best hand is never let go, and the worst ones go first. c is one number for each size of bet.

use crate::models::Kind;
use crate::spot::Facts;

/// Sizes of a bet that are told apart: up to 0.6, 1, 1.5, 3 and 6 pots, and more. The bounds are a little higher, so that rounding doesn't lift a bet of the
/// pot into the next class.
pub const SIZES: usize = 6;
const EDGES: [f64; SIZES - 1] = [0.61, 1.01, 1.51, 3.01, 6.01];

/// Which size the bet has that the player faces, if any: what they have to add over the pot before it, and only chips that they can win or lose.
pub fn size(f: &Facts) -> Option<usize> {
    if f.free() {
        return None;
    }
    let too_much = (f.bet - f.most).max(0.0);
    let x = f.to_call / (f.pot - too_much - f.to_call).max(1e-9);
    Some(EDGES.iter().filter(|&&edge| x >= edge).count())
}

/// The correction of one model: c by size of bet, never below 0.
#[derive(Clone, Copy, Debug, Default, PartialEq)]
pub struct Shy(pub [f64; SIZES]);

impl Shy {
    /// c at this spot; `None` where nothing is corrected.
    pub fn at(&self, f: &Facts) -> Option<f64> {
        if f.preflop { None } else { size(f).map(|k| self.0[k]).filter(|&c| c > 0.0) }
    }

    fn of_words(words: &str) -> Option<Shy> {
        let all: Option<Vec<f64>> = words.split(':').map(|x| x.parse().ok().filter(|x| (0.0..=50.0).contains(x))).collect();
        all?.try_into().ok().map(Shy)
    }
}

/// How much of a chance to stay in is left for a hand that beats a share `place` of all hands.
#[inline]
pub fn left(c: f64, place: f64) -> f64 {
    (-c * (1.0 - place)).exp()
}

/// The corrections of a council's kinds, in the order of [`Kind::ALL`]. Others have none.
#[derive(Clone, Copy, Debug, Default, PartialEq)]
pub struct ByKind(pub [Shy; Kind::ALL.len()]);

impl ByKind {
    /// `C:C:C:C:C:C` for all kinds, or `G0:0:1:2:3:4_T...` for each one's own.
    pub fn of_words(words: &str) -> Option<ByKind> {
        if let Some(shy) = Shy::of_words(words) {
            return Some(ByKind([shy; Kind::ALL.len()]));
        }
        let mut all = ByKind::default();
        for word in words.split('_') {
            let kind = Kind::of_letter(word.chars().next()?)?;
            all.0[Kind::ALL.iter().position(|x| *x == kind)?] = Shy::of_words(&word[1..])?;
        }
        Some(all)
    }

    pub fn of(&self, kind: Kind) -> Shy {
        Kind::ALL.iter().position(|x| *x == kind).map_or(Shy::default(), |i| self.0[i])
    }
}
