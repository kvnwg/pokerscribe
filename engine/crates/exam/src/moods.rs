//! People with moods in their chairs for a session: they go through the hands, and at any time there is an agent that plays as they were when the hand
//! began. So they can be asked "and with these cards?" as often as one likes, and nothing in them changes.

use std::sync::Arc;

use arena::{Agent, Player, View};
use nlhe::Action;

use crate::truth::{Says, Weak};

/// Somebody with moods in a chair for a session.
pub trait Sits: Send {
    fn begin_session(&mut self, session: u64);
    fn begin_hand(&mut self, view: &View<'_>);
    fn end_hand(&mut self, view: &View<'_>);
    /// The player as it was when the hand began.
    fn now(&self) -> Agent;
    /// The chances of that player, if it can say them.
    fn says(&self) -> Option<Says>;
    /// What it would do here if it had thought through the hand from its beginning.
    fn through(&mut self, view: &View<'_>) -> Action;
    /// The player as it was when the hand began, for asking it with every hand: `draws` times with each if it can't say its chances.
    fn asked(&self, draws: u64, seed: u64) -> Weak {
        match self.says() {
            Some(says) => Weak::says(self.now(), says),
            None => Weak::moody(self.now(), draws, seed),
        }
    }
}

/// Any player that can be copied.
pub struct Keeps<P> {
    keeps: P,
    through: P,
    says: fn(&P) -> Option<Says>,
}

impl<P: Player + Clone + Sync + 'static> Keeps<P> {
    pub fn new(player: P, says: fn(&P) -> Option<Says>) -> Keeps<P> {
        Keeps { through: player.clone(), keeps: player, says }
    }
}

impl<P: Player + Clone + Sync + 'static> Sits for Keeps<P> {
    fn begin_session(&mut self, session: u64) {
        self.keeps.begin_session(session);
    }

    fn begin_hand(&mut self, view: &View<'_>) {
        self.keeps.begin_hand(view);
        self.through = self.keeps.clone();
    }

    fn end_hand(&mut self, view: &View<'_>) {
        self.keeps.end_hand(view);
    }

    fn now(&self) -> Agent {
        Agent::of("now", self.keeps.clone())
    }

    fn says(&self) -> Option<Says> {
        (self.says)(&self.keeps)
    }

    fn through(&mut self, view: &View<'_>) -> Action {
        self.through.act(view)
    }
}

/// The five for every table number.
pub type Moody = Arc<dyn Fn(u64) -> Result<Vec<Box<dyn Sits>>, String> + Send + Sync>;
