//! Players who were told one trick: after the flop, bet the least there is instead of checking (`docs/research/runs/adapting/README.md`, "Ordinary
//! people who are told"). Somebody who does nothing else differently takes 31 bb/100 from our file by it.

use arena::{Player, View};
use nlhe::{Action, Street};

/// Anybody with the trick. Everything else they do as always, with the same dice.
pub struct Tiny(pub Box<dyn Player>);

impl Player for Tiny {
    fn begin_session(&mut self, session: u64) {
        self.0.begin_session(session)
    }
    fn begin_hand(&mut self, view: &View<'_>) {
        self.0.begin_hand(view)
    }
    fn act(&mut self, view: &View<'_>) -> Action {
        match self.0.act(view) {
            Action::Check if view.street() != Street::Preflop => view.raise_to(view.big_blind()),
            action => action,
        }
    }
    fn end_hand(&mut self, view: &View<'_>) {
        self.0.end_hand(view)
    }
}
