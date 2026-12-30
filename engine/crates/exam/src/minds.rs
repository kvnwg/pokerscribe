//! Bots with a memory for [`crate::forks`]: the council, the council with a searcher under it, and either with the one-blind question ([`search::ask`]).
//!
//! A council remembers from hand to hand, not within one: with its notes as they were when the hand began, it is a strategy that
//! says its chances for every hand it could hold ([`council::seated::AsSeated`]). So its own hand can be averaged like that of a bot without a memory,
//! which takes most of the noise away.

use std::sync::Arc;

use arena::View;
use council::agent::{Adviser, Council};
use council::seated::AsSeated;
use council::strategy::Frozen;
use nlhe::Action;

use crate::forks::{Remembers, Shared};

/// The notes of the council in this chair as they stand, for reading how it plays the hand that begins with every hand it could hold. `None` for
/// one whose dice come from the deal.
fn this_hand(adviser: &Adviser, view: &View<'_>) -> Option<Frozen> {
    let council = adviser.council();
    council.is_fixed().then(|| adviser.frozen(view))
}

/// The council in a chair, with its notes laid open for the hand that begins.
pub struct Noted {
    adviser: Adviser,
    now: Option<Shared>,
}

impl Noted {
    pub fn new(council: Arc<Council>) -> Noted {
        Noted { adviser: Adviser::new(council), now: None }
    }
}

impl Remembers for Noted {
    fn begin_session(&mut self, session: u64) {
        self.adviser.begin_session(session);
    }

    fn begin_hand(&mut self, view: &View<'_>) {
        self.adviser.begin_hand(view);
        let council = self.adviser.council();
        self.now = this_hand(&self.adviser, view).map(|notes| Arc::new(AsSeated::new(Arc::clone(council), Some(notes))) as Shared);
    }

    fn chances(&mut self, view: &View<'_>) -> Vec<(Action, f64)> {
        self.adviser.chances(view)
    }

    fn end_hand(&mut self, view: &View<'_>) {
        self.adviser.end_hand(view);
    }

    fn this_hand(&self) -> Option<Shared> {
        self.now.clone()
    }
}

/// The one bot with both ([`search::both`]) in a chair, its notes laid open too.
pub struct Both {
    seat: search::both::Seated,
    now: Option<Shared>,
    /// In this hand it doesn't think: it plays as the council alone.
    rests: bool,
}

impl Both {
    pub fn new(both: Arc<search::both::Both>) -> Both {
        Both { seat: search::both::Seated::new(both), now: None, rests: false }
    }
}

impl Remembers for Both {
    fn begin_session(&mut self, session: u64) {
        self.seat.begin_session(session)
    }

    fn begin_hand(&mut self, view: &View<'_>) {
        self.seat.begin_hand(view);
        self.rests = false;
        self.now = Some(Arc::new(self.seat.laid_open(view)) as Shared);
    }

    fn chances(&mut self, view: &View<'_>) -> Vec<(Action, f64)> {
        if self.rests { self.seat.without_thinking(view) } else { self.seat.chances(view).0 }
    }

    fn end_hand(&mut self, view: &View<'_>) {
        self.seat.end_hand(view)
    }

    fn this_hand(&self) -> Option<Shared> {
        self.now.clone()
    }

    fn rest(&mut self) {
        self.rests = true;
    }
}

/// A bot with the one-blind question ([`search::ask`]) in a chair, its notes laid open.
pub struct Asking {
    seat: search::ask::Seated,
    now: Option<Shared>,
    /// In this hand the bot underneath doesn't think.
    rests: bool,
}

impl Asking {
    pub fn new(words: search::ask::Words, under: &search::ask::Under) -> Asking {
        Asking { seat: search::ask::Seated::new(words, under), now: None, rests: false }
    }
}

impl Remembers for Asking {
    fn begin_session(&mut self, session: u64) {
        self.seat.begin_session(session)
    }

    fn begin_hand(&mut self, view: &View<'_>) {
        self.seat.begin_hand(view);
        self.rests = false;
        self.now = self.seat.laid_open(view).map(|laid| Arc::new(laid) as Shared);
    }

    fn chances(&mut self, view: &View<'_>) -> Vec<(Action, f64)> {
        if self.rests { self.seat.without_thinking(view) } else { self.seat.chances(view) }
    }

    fn end_hand(&mut self, view: &View<'_>) {
        self.seat.end_hand(view)
    }

    fn this_hand(&self) -> Option<Shared> {
        self.now.clone()
    }

    fn rest(&mut self) {
        self.rests = true;
    }
}
