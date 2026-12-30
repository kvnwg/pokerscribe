//! One chair with two players: the first plays, the second hears all that happens there and never acts. So somebody who takes us for another file can work out what
//! councils on that file would have written down in our chairs (`docs/research/runs/council/bold/real_cheat/README.md`).

use arena::{Agent, Player, View};
use nlhe::Action;

struct Ear {
    plays: Box<dyn Player>,
    hears: Box<dyn Player>,
}

impl Player for Ear {
    fn begin_session(&mut self, session: u64) {
        self.hears.begin_session(session);
        self.plays.begin_session(session)
    }
    fn begin_hand(&mut self, view: &View<'_>) {
        self.hears.begin_hand(view);
        self.plays.begin_hand(view)
    }
    fn act(&mut self, view: &View<'_>) -> Action {
        self.plays.act(view)
    }
    fn end_hand(&mut self, view: &View<'_>) {
        // The one who plays comes last: what a council says of its hand (`council::second`) is then its own.
        self.hears.end_hand(view);
        self.plays.end_hand(view)
    }
}

pub fn with_ear(plays: Agent, hears: Agent) -> Agent {
    Agent::new("council", move || Box::new(Ear { plays: plays.player(), hears: hears.player() }) as Box<dyn Player>)
}
