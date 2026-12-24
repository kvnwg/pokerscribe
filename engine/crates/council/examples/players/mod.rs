//! Players who act weak, for the lab programs.

use arena::{Player, View};
use nlhe::Action;

/// The first player of the exam's table: another one every session.
pub struct Weak {
    pub kind: exam::Kind,
    pub tables: u64,
    pub now: Option<Box<dyn Player>>,
}

/// Plays our own file, but limps in every so many hands: the first chance it gets.
pub struct Limps {
    pub file: Box<dyn Player>,
    pub every: Option<u32>,
    pub since: u32,
    /// Hands after which it stops limping.
    pub until: u32,
    pub hands: u32,
}

impl Player for Limps {
    fn begin_session(&mut self, session: u64) {
        (self.since, self.hands) = (0, 0);
        self.file.begin_session(session);
    }
    fn begin_hand(&mut self, view: &View<'_>) {
        self.since += 1;
        self.hands += 1;
        self.file.begin_hand(view)
    }
    fn act(&mut self, view: &View<'_>) -> Action {
        // the file is asked in any case, so that its dice stay in step
        let home = self.file.act(view);
        let s = blueprint::seat::visible_state(view);
        let limp = s.street() == nlhe::Street::Preflop && s.max_bet() == s.big_blind() && view.seat() != s.big_blind_seat();
        if limp && self.hands <= self.until && self.every.is_some_and(|n| self.since >= n) {
            self.since = 0;
            return Action::Call;
        }
        home
    }
}

impl Player for Weak {
    fn begin_session(&mut self, session: u64) {
        let table = exam::table(self.kind, self.tables, session).expect("a tuning seed");
        let mut now = table[0].player();
        now.begin_session(session);
        self.now = Some(now);
    }
    fn begin_hand(&mut self, view: &View<'_>) {
        self.now.as_mut().expect("a session").begin_hand(view)
    }
    fn act(&mut self, view: &View<'_>) -> Action {
        self.now.as_mut().expect("a session").act(view)
    }
}
