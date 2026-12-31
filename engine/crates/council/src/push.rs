//! Two kinds of care (`push=X[:people|:stays]`, a switch, off; `docs/research/runs/council/rest/CARE.md`).
//!
//! [`crate::agent::Trial::margin`] takes the luck of the dice off what a move seems to win. Whether a call is right hangs on what the others hold, and about that the notes
//! know a lot. Whether a raise is right hangs on how they answer it, and more dice don't help there. So a move that raises more than the file's may have a margin of its own:
//! everywhere, or only as far as the notes say that people sit there: by the kinds that foretell them ([`Against::People`]), and by how seldom they give up as well ([`Against::Stays`]).

use crate::models::Kind;
use crate::notes::Notes;

/// How often a player gives up to a bet after the flop before anything is known of him, and for how many bets that counts.
const USUAL: (f64, f64) = (0.60, 10.0);
/// Who gives up as often as the first is not raised with more care, who gives up as seldom as the second with all of it, and in between in proportion. By 6 practice evenings of
/// each kind on the lab file: `formula` gives up 68 times in 100, `learned` 58, `amateur` and the folk 53.
const GIVES_UP: (f64, f64) = (0.66, 0.54);

/// The margin for a move that raises more than the file's ([`crate::agent::Trial::push`]).
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Push {
    pub care: f64,
    pub against: Against,
}

/// Against whom.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Against {
    Everybody,
    /// As far as a kind of model made of people has foretold the player better than the kinds that aren't: by the chance of all he was seen doing, every kind as likely as the others
    /// before anything was seen.
    People,
    /// As [`Against::People`], or as far as he seldom gives up when somebody bets after the flop ([`Notes::gives_up`]) and isn't one whom the taught network foretells best, whichever is more.
    /// Why both: weaker players of our own making are foretold best by the invented kind, but give up as seldom as people; those whom the network was taught by do so too, and raising pays there.
    /// By 12 practice tables, after 300 hands, a player: `formula` 0.35, `learned` 0.34, `amateur` 0.56, the folk 0.84 (`People`: 0.01, 0.34, 0.14, 0.83).
    Stays,
}

impl Push {
    /// `X`, `X:people` or `X:stays`.
    pub fn of_word(word: &str) -> Option<Push> {
        let (care, against) = match word.split_once(':') {
            None => (word, Against::Everybody),
            Some((care, "people")) => (care, Against::People),
            Some((care, "stays")) => (care, Against::Stays),
            _ => return None,
        };
        Some(Push { care: care.parse().ok().filter(|x| (0.0..=10.0).contains(x))?, against })
    }

    /// From 0 to 1: how far this care is meant for a pot with `players`, the ones who are still in. The one whom it is meant for most decides: a raise wins the pot at once only if all give up. Nobody known: 0, but 1 where it is meant for everybody.
    pub fn how_far<'a>(&self, kinds: &[Kind], players: impl Iterator<Item = &'a Notes>) -> f64 {
        if self.against == Against::Everybody {
            return 1.0;
        }
        let of = |notes: &Notes| {
            let (people, taught) = like(kinds, notes);
            if self.against == Against::People {
                return people;
            }
            let ([met, gave_up], (usual, times), (often, seldom)) = (notes.gives_up.unwrap_or_default().map(f64::from), USUAL, GIVES_UP);
            let stays = ((often - (gave_up + usual * times) / (met + times)) / (often - seldom)).clamp(0.0, 1.0);
            people.max(stays * (1.0 - taught))
        };
        players.map(of).reduce(f64::max).unwrap_or(0.0)
    }

    /// The margin for raising more where the usual one is `margin`.
    pub fn margin<'a>(&self, margin: f64, kinds: &[Kind], players: impl Iterator<Item = &'a Notes>) -> f64 {
        margin + (self.care - margin) * self.how_far(kinds, players)
    }
}

/// The chances that the player is one of the kinds made of people, and that he is one of the taught network's, by how well each kind foretold all he was seen doing.
fn like(kinds: &[Kind], notes: &Notes) -> (f64, f64) {
    let told: Vec<f64> = (0..kinds.len()).map(|kind| notes.told(kind)).collect();
    let best = told.iter().copied().fold(f64::NEG_INFINITY, f64::max);
    let chances: Vec<f64> = told.iter().map(|x| (x - best).exp()).collect();
    let whole: f64 = chances.iter().sum();
    let of = |which: &dyn Fn(Kind) -> bool| kinds.iter().zip(&chances).filter(|x| which(*x.0)).map(|x| x.1).sum::<f64>() / whole;
    (of(&|x| matches!(x, Kind::Doubles | Kind::Amateurs | Kind::People)), of(&|x| x == Kind::Learned))
}
