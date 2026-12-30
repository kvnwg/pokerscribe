//! Single people (the letter P): one small network and a style of their own for every invented person, by the maker of
//! `engine/crates/folk` (`engine/crates/folknet`). Off unless its letter is asked for.
//!
//! A person's moods come from what everybody at the table sees: the chips they won or lost in every hand since they sat down, and
//! whether they entered it ([`crate::notes::Notes::past`]).
//!
//! **Whose network it is decides what may be done with it.** `data/README.md` has the rule: a council's models never learn from the
//! hands that the exam's people come from. The folk's own network did. So it is no part of the council, and only a measuring program can lend
//! it to one ([`Source`], `examples/room.rs`). The council's own people ([`own`]) come from five other sites.

use std::sync::{Arc, OnceLock};

use arena::View;
use folknet::held::{kind, start, KINDS, STARTS as SORTS};
use folknet::net::{Net, Stance, INSIDE};
use folknet::spot::{AFTER, BEFORE, MOODS};
use folknet::{numbers, raise, NUMBERS};
use nlhe::{Action, Card, Rng, State};

use crate::cards::{mask, Starts, STARTS};
use crate::dice::{mix, Dice};
use crate::invented::LEAST;
use crate::spot::{Did, Facts, Seen};

/// What somebody has been through at the table, as the network reads it.
pub type Moods = [f32; MOODS];
/// The spot as the network sees it, with room for the moods.
pub type Sight = [f32; NUMBERS];

/// People in the library.
pub const PEOPLE: usize = 200;

/// Where a council's people come from.
#[derive(Clone, Debug)]
pub struct Source {
    pub net: Arc<Net>,
    pub count: usize,
}

/// The council's own people, for a council whose name asks for them: learned from other sites than the folk's (`data/README.md`).
pub fn own() -> Option<Source> {
    static NET: OnceLock<Arc<Net>> = OnceLock::new();
    let net = NET.get_or_init(|| Arc::new(Net::from_bytes(include_bytes!("../data/people.bin")).expect("the file in the repo is whole")));
    Some(Source { net: Arc::clone(net), count: PEOPLE })
}

/// One of them.
#[derive(Debug)]
pub struct Person {
    net: Arc<Net>,
    /// What the style adds to each side's first layer.
    seat: [Vec<f32>; 2],
    /// Below the chance of any move with any hand.
    least: f64,
}

/// The spot of the player to act.
pub fn sight(s: &State) -> Sight {
    let mut x = [0.0; NUMBERS];
    numbers(&View::new(s, s.current_player().expect("somebody is to act"), 0), &mut x);
    x
}

/// Writes the moods into a spot.
pub fn feel(sight: &mut Sight, street: usize, moods: &Moods) {
    let from = if street == 0 { BEFORE } else { AFTER };
    sight[from..from + MOODS].copy_from_slice(moods);
}

/// The network's own number for a hand: on this board, or before the flop.
pub(crate) fn sort(hand: [Card; 2], board: &[Card]) -> u8 {
    if board.is_empty() { start(hand) as u8 } else { kind(hand, board) as u8 }
}

/// The hands on a board as the network sorts them.
#[derive(Clone)]
pub struct Sorted {
    /// By hand; [`DEAD`] if it has a card of the board.
    sort: Vec<u8>,
    /// Those that there are.
    there: Vec<u8>,
}

const DEAD: u8 = 255;

impl Sorted {
    pub(crate) fn new(board: &[Card]) -> Sorted {
        let dead = mask(board);
        let sort: Vec<u8> = Starts::get().hands.iter().map(|h| if dead & mask(h) == 0 { sort(*h, board) } else { DEAD }).collect();
        let mut seen = [false; KINDS];
        sort.iter().filter(|x| **x != DEAD).for_each(|&x| seen[x as usize] = true);
        Sorted { there: (0..KINDS as u8).filter(|&x| seen[x as usize]).collect(), sort }
    }
}

/// By the council's number of a starting hand, the network's.
fn starts() -> &'static [u8; STARTS] {
    static ALL: OnceLock<[u8; STARTS]> = OnceLock::new();
    ALL.get_or_init(|| {
        const { assert!(SORTS == STARTS) };
        std::array::from_fn(|k| sort(Starts::get().stands[k], &[]))
    })
}

impl Person {
    /// The player who is this very one, and no floor under what they do: for measuring against somebody who knows it.
    pub fn exactly(net: Arc<Net>, seat: [Vec<f32>; 2]) -> Person {
        Person { net, seat, least: 0.0 }
    }

    /// People of a network, as they come: how likely somebody is at a table is how often they are drawn.
    pub fn drawn(source: &Source, seed: u64) -> Vec<Person> {
        let one = |i: usize| {
            let (_, style) = source.net.somebody(&mut Rng::new(mix(seed, 777_005 + i as u64)));
            Person { seat: source.net.seat(&style), net: Arc::clone(&source.net), least: LEAST }
        };
        (0..source.count).map(one).collect()
    }

    fn stance(&self, street: usize, sight: &Sight) -> (usize, Stance) {
        let side = (street > 0) as usize;
        let n = MOODS + if side == 0 { BEFORE } else { AFTER };
        (side, self.net.stance(side, &self.net.part(side, &sight[..n]), &self.seat[side]))
    }

    /// The chance of `o` with a hand of each of these sorts.
    fn of_sorts(&self, o: &Seen, sorts: &[u8]) -> Vec<f64> {
        let (_, stance) = self.stance(o.street, &o.sight);
        let which = match o.did {
            Did::Fold | Did::Check => 0,
            Did::Call => 1,
            Did::Raise => 2,
        };
        let mut chances = self.net.does_with(&stance, o.street, sorts, !o.facts.free(), o.facts.can_raise, which);
        chances.iter_mut().for_each(|x| *x = x.max(self.least));
        chances
    }

    /// The chance that this person does `o`, a move before the flop, by starting hand.
    pub fn before(&self, o: &Seen) -> [f64; STARTS] {
        self.of_sorts(o, starts()).try_into().expect("one for each")
    }

    /// The chance of `o` with one hand.
    pub fn chance(&self, o: &Seen, sort: u8) -> f64 {
        self.of_sorts(o, &[sort])[0]
    }

    /// Multiplies each hand's weight by the chance that this person does `o` with it, after the flop. Hands with a card of the board
    /// keep theirs.
    pub fn weigh(&self, o: &Seen, on: &Sorted, weights: &mut [f64]) {
        let mut chances = [1.0; 256];
        on.there.iter().zip(self.of_sorts(o, &on.there)).for_each(|(&x, chance)| chances[x as usize] = chance);
        weights.iter_mut().zip(&on.sort).for_each(|(w, &x)| *w *= chances[x as usize]);
    }

    /// The spot of the player to act, by somebody who feels so: the side of the network, and what it makes of it.
    fn at(&self, s: &State, moods: &Moods) -> (usize, Stance) {
        let mut x = sight(s);
        let street = s.street().index();
        feel(&mut x, street, moods);
        self.stance(street, &x)
    }

    /// The raise that this person makes with a hand of a sort, once it raises.
    fn raise_at(&self, s: &State, (side, stance): &(usize, Stance), sort: u8, dice: &mut Dice) -> Action {
        let view = View::new(s, s.current_player().expect("somebody is to act"), 0);
        let size = dice.unit();
        let traits = self.net.traits(s.street().index(), sort as usize);
        raise(&self.net, &view, &self.net.sizes_of(*side, stance, traits), size, dice.below(INSIDE))
    }

    /// The same for somebody whose chances are corrected ([`crate::fitted`]).
    pub(crate) fn raise(&self, s: &State, sort: u8, moods: &Moods, dice: &mut Dice) -> Action {
        self.raise_at(s, &self.at(s, moods), sort, dice)
    }

    /// The chances of folding, checking, calling and raising with a hand of a sort.
    pub(crate) fn chances(&self, s: &State, f: &Facts, sort: u8, moods: &Moods) -> [f64; 4] {
        let (_, stance) = self.at(s, moods);
        let traits = self.net.traits(s.street().index(), sort as usize);
        let [stop, call, up] = self.net.does(&stance, traits, !f.free(), f.can_raise);
        if f.free() { [0.0, stop + call, 0.0, up] } else { [stop, 0.0, call, up] }
    }

    /// What this person does with a hand of a sort.
    pub(crate) fn act(&self, s: &State, f: &Facts, sort: u8, moods: &Moods, dice: &mut Dice) -> Action {
        let at = self.at(s, moods);
        let traits = self.net.traits(s.street().index(), sort as usize);
        let [_, call, up] = self.net.does(&at.1, traits, !f.free(), f.can_raise);
        let u = dice.unit();
        if u < up {
            self.raise_at(s, &at, sort, dice)
        } else if u < up + call {
            crate::spot::check_or_call(f)
        } else {
            crate::spot::check_or_fold(f)
        }
    }
}
