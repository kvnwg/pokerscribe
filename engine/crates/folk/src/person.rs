//! Somebody who sits at the table: an invented person with a style of their own.

use std::sync::Arc;

use arena::{Player, View};
use nlhe::{Action, Chips, Rng, Street};

use crate::held::{kind, start};
use crate::net::{Net, INSIDE};
use crate::num::{pick, unit};
use crate::past::Past;
use crate::spot::{after, before, raise_of, size_kind, AFTER, BEFORE, MOODS};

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
        let moods = self.past.moods();
        let mut x = [0.0f32; AFTER + MOODS];
        let n = if side == 0 {
            before(view, (&mut x[..BEFORE]).try_into().expect("the right length"));
            BEFORE
        } else {
            after(view, (&mut x[..AFTER]).try_into().expect("the right length"));
            AFTER
        };
        x[n..n + MOODS].copy_from_slice(&moods);
        let what = if street == 0 { start(view.hole()) } else { kind(view.hole(), view.board()) };
        (side, self.net.deep(side, &x[..n + MOODS], &self.seat[side]), self.net.traits(street, what))
    }

    /// The chances of folding (or checking), calling and raising here.
    pub fn chances(&self, view: &View<'_>) -> [f64; 3] {
        let (side, deep, traits) = self.look(view);
        let legal = view.legal();
        self.net.moves(side, &deep, traits, legal.call.is_some(), legal.raise.is_some())
    }

    /// Where the raise goes: a size people use, or all in if hardly anything would be left.
    fn raise(&self, view: &View<'_>, side: usize, deep: &[f32], traits: &[f32], rng: &mut Rng) -> Action {
        let size = pick(&self.net.sizes(side, deep, traits), rng);
        let x = self.net.used(size_kind(view), size, rng.below(INSIDE as u64) as usize);
        let to = raise_of(view, x).round() as Chips;
        let me = view.seat();
        let all = view.stacks()[me] + view.bets()[me];
        let pot = view.pot() as f64 + to.min(all) as f64 - view.bets()[me] as f64;
        if all.saturating_sub(to) as f64 <= 0.25 * pot {
            return view.raise_to(all);
        }
        view.raise_to(to)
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
            self.raise(view, side, &deep, traits, &mut rng)
        } else if x < raise + call {
            view.check_or_call()
        } else {
            view.check_or_fold()
        }
    }

    fn end_hand(&mut self, view: &View<'_>) {
        let mine = |m: &&nlhe::Move| m.seat as usize == view.seat() && m.street == Street::Preflop;
        let entered = view.history().iter().filter(mine).any(|m| matches!(m.action, Action::Call | Action::RaiseTo(_)));
        let net = view.net().unwrap_or(0) as f64 / view.big_blind().max(1) as f64;
        self.past.add(net as f32, entered);
    }
}
