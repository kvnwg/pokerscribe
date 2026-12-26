//! Somebody who sits at the table: an invented person with a style of their own.

use std::sync::Arc;

use arena::{Player, View};
use folknet::{numbers, raise as raise_to, NUMBERS};
use nlhe::{Action, Rng};

use crate::held::{kind, start};
use crate::net::{Net, INSIDE, SIZES};
use crate::num::unit;
use crate::past::{entered, Past};
use crate::spot::MOODS;

/// An invented person. A clone is the same person in the same mood: it goes on exactly like the
/// original with the same cards and dice.
#[derive(Clone, Debug)]
pub struct Person {
    net: Arc<Net>,
    solid: bool,
    /// What the style adds to each side's first layer.
    seat: [Vec<f32>; 2],
    past: Past,
}

impl Person {
    /// Somebody new, drawn from the people of `net`.
    pub fn drawn(net: Arc<Net>, rng: &mut Rng) -> Person {
        let (solid, style) = net.somebody(rng);
        let seat = net.seat(&style);
        Person { net, solid, seat, past: Past::default() }
    }

    /// Whether they are one of the solid ones.
    pub fn solid(&self) -> bool {
        self.solid
    }

    /// The deep layer and the traits of the hand at a spot.
    fn look(&self, view: &View<'_>) -> (usize, Vec<f32>, &[f32]) {
        let street = view.street().index();
        let side = (street > 0) as usize;
        let mut x = [0.0f32; NUMBERS];
        let n = numbers(view, &mut x);
        x[n..n + MOODS].copy_from_slice(&self.past.moods());
        let what = if street == 0 { start(view.hole()) } else { kind(view.hole(), view.board()) };
        (side, self.net.deep(side, &x[..n + MOODS], &self.seat[side]), self.net.traits(street, what))
    }

    /// The chances of folding (or checking), calling and raising here.
    pub fn chances(&self, view: &View<'_>) -> [f64; 3] {
        let (side, deep, traits) = self.look(view);
        let legal = view.legal();
        self.net.moves(side, &deep, traits, legal.call.is_some(), legal.raise.is_some())
    }

    /// Every move they could make here with its chance, bets by size: what [`Person::act`] draws from. A move may stand there more than once.
    pub fn says(&self, view: &View<'_>) -> Vec<(Action, f64)> {
        let (side, deep, traits) = self.look(view);
        let legal = view.legal();
        let [out, call, raise] = self.net.moves(side, &deep, traits, legal.call.is_some(), legal.raise.is_some());
        let mut all = vec![(view.check_or_fold(), out), (view.check_or_call(), call)];
        if raise > 0.0 {
            for (size, p) in self.net.sizes(side, &deep, traits).into_iter().enumerate() {
                let sure: [f64; SIZES] = std::array::from_fn(|i| (i == size) as u8 as f64);
                all.extend((0..INSIDE).map(|inside| (raise_to(&self.net, view, &sure, 0.5, inside), raise * p / INSIDE as f64)));
            }
        }
        all
    }

    /// The network, what the style adds to each side of it, and what they have been through at the table: all there is to know about how
    /// they play. For whoever measures against somebody who knows it.
    pub fn open(&self) -> (&Arc<Net>, &[Vec<f32>; 2], &Past) {
        (&self.net, &self.seat, &self.past)
    }
}

impl Player for Person {
    fn begin_session(&mut self, _session: u64) {
        self.past = Past::default();
    }

    fn act(&mut self, view: &View<'_>) -> Action {
        let mut rng = view.rng();
        let (side, deep, traits) = self.look(view);
        let legal = view.legal();
        let [_, call, raise] = self.net.moves(side, &deep, traits, legal.call.is_some(), legal.raise.is_some());
        let x = unit(&mut rng);
        if x < raise {
            let size = unit(&mut rng);
            raise_to(&self.net, view, &self.net.sizes(side, &deep, traits), size, rng.below(INSIDE as u64) as usize)
        } else if x < raise + call {
            view.check_or_call()
        } else {
            view.check_or_fold()
        }
    }

    fn end_hand(&mut self, view: &View<'_>) {
        let entered = entered(view.history(), view.seat());
        let net = view.net().unwrap_or(0) as f64 / view.big_blind().max(1) as f64;
        self.past.add(net as f32, entered);
    }
}
