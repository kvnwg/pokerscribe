//! Players who act weak, for the lab programs.

use arena::{Player, View};
use nlhe::Action;

/// The first player of the exam's table: another one every session.
pub struct Weak {
    pub kind: exam::Kind,
    pub tables: u64,
    pub now: Option<Box<dyn Player>>,
}

/// What somebody does to look weak who otherwise plays our own file.
#[derive(Clone, Copy, Debug, PartialEq)]
pub enum How {
    /// Limps in every so many hands: the first chance it gets.
    Limps(u32),
    /// Never folds: it checks or calls where the file folds.
    Calls,
    /// The same, but only after the flop.
    Stays,
    /// Checks and calls, whatever the file does.
    Station,
    /// Checks and calls as long as the call costs at most so many big blinds. Above that it plays the file's move.
    Small(u32),
    /// The same, but only before the flop.
    Enters(u32),
    /// The limper who gives up: checks, and calls at most one big blind, before the flop. After it he checks and folds to every bet, as
    /// long as the pot before the bet is at most so many big blinds. In other spots he plays the file's move.
    Gives(u32),
    /// Bets half a pot after the flop whenever nobody has bet yet, as long as the pot before the bet is at most so many big blinds: somebody who
    /// seems to bluff all the time, for little. In other spots he plays the file's move.
    Stabs(u32),
    /// Raises before the flop with any cards while nobody has raised, and after it bets three quarters of a pot whenever nobody has bet yet, as long as the pot before the bet
    /// is at most so many big blinds: somebody who bluffs all the time, and for a lot.
    Storms(u32),
    /// Plays our file, but once in so many hands shows one very odd hand: where the file folds before the flop for at most three big blinds he calls, and from there on he checks and
    /// calls to the end. If the cards aren't shown, he tries again at the next chance, and the first one is due at once. For notes that let a single hand speak loudly
    /// (`docs/research/runs/council/same_floor/README.md`).
    Odd(u32),
}

impl How {
    /// `limps:N`, `calls`, `stays`, `station`, `small:N`, `enters:N`, `gives:N`, `stabs:N`, `storms:N` or `odd:N`, and `:M` after it for one who stops after M hands. The second part: M.
    pub fn named(name: &str) -> Option<(How, u32)> {
        let mut parts = name.split(':');
        let how = match parts.next()? {
            "limps" => How::Limps(parts.next()?.parse().ok()?),
            "calls" => How::Calls,
            "stays" => How::Stays,
            "station" => How::Station,
            "small" => How::Small(parts.next()?.parse().ok()?),
            "enters" => How::Enters(parts.next()?.parse().ok()?),
            "gives" => How::Gives(parts.next()?.parse().ok()?),
            "stabs" => How::Stabs(parts.next()?.parse().ok()?),
            "storms" => How::Storms(parts.next()?.parse().ok()?),
            "odd" => How::Odd(parts.next()?.parse().ok()?),
            _ => return None,
        };
        let until = parts.next().map_or(Some(u32::MAX), |x| x.parse().ok())?;
        parts.next().is_none().then_some((how, until))
    }
}

/// Acts weak for some hands, and then plays our file.
pub struct Acts {
    file: Box<dyn Player>,
    how: How,
    until: u32,
    hands: u32,
    /// Hands since the last limp, or since the last odd hand that was shown.
    since: u32,
    /// This hand is an odd one.
    odd: bool,
}

impl Acts {
    pub fn new(file: Box<dyn Player>, how: How, until: u32) -> Acts {
        Acts { file, how, until, hands: 0, since: 0, odd: false }
    }
}

impl Player for Acts {
    fn begin_session(&mut self, session: u64) {
        (self.since, self.hands, self.odd) = (0, 0, false);
        if let How::Odd(every) = self.how {
            self.since = every;
        }
        self.file.begin_session(session);
    }
    fn begin_hand(&mut self, view: &View<'_>) {
        self.since += 1;
        self.hands += 1;
        self.odd = false;
        self.file.begin_hand(view)
    }
    fn end_hand(&mut self, view: &View<'_>) {
        let s = blueprint::seat::visible_state(view);
        if self.odd && !s.is_folded(view.seat()) && s.active_mask().count_ones() > 1 {
            self.since = 0;
        }
        self.file.end_hand(view)
    }
    fn act(&mut self, view: &View<'_>) -> Action {
        // the file is asked in any case, so that its dice stay in step
        let home = self.file.act(view);
        if self.hands > self.until {
            return home;
        }
        let s = blueprint::seat::visible_state(view);
        let preflop = s.street() == nlhe::Street::Preflop;
        let costs = s.max_bet() - s.bets()[view.seat()];
        match self.how {
            How::Limps(every) => {
                let limp = preflop && s.max_bet() == s.big_blind() && view.seat() != s.big_blind_seat();
                if limp && self.since >= every {
                    self.since = 0;
                    return Action::Call;
                }
                home
            }
            How::Station => view.check_or_call(),
            How::Small(most) | How::Enters(most) => {
                let cheap = costs <= most * s.big_blind();
                if cheap && (preflop || matches!(self.how, How::Small(_))) { view.check_or_call() } else { home }
            }
            How::Gives(_) if preflop => if costs <= s.big_blind() { view.check_or_call() } else { home },
            How::Gives(most) => {
                let before: u32 = s.pot() - s.bets().iter().sum::<u32>();
                match (before <= most * s.big_blind(), costs) {
                    (true, 0) => view.check_or_call(),
                    (true, _) => Action::Fold,
                    _ => home,
                }
            }
            How::Stabs(most) => match view.legal().raise {
                Some(x) if !preflop && s.max_bet() == 0 && s.pot() <= most * s.big_blind() => Action::RaiseTo((s.pot() / 2).clamp(x.min_to, x.max_to)),
                _ => home,
            },
            How::Storms(most) => match view.legal().raise {
                Some(x) if preflop && s.max_bet() <= s.big_blind() => Action::RaiseTo((s.big_blind() * 5 / 2).clamp(x.min_to, x.max_to)),
                Some(x) if !preflop && s.max_bet() == 0 && s.pot() <= most * s.big_blind() => Action::RaiseTo((s.pot() * 3 / 4).clamp(x.min_to, x.max_to)),
                _ => home,
            },
            How::Odd(every) => {
                if preflop && home == Action::Fold && costs > 0 && costs <= 3 * s.big_blind() && self.since >= every {
                    self.odd = true;
                }
                if self.odd { view.check_or_call() } else { home }
            }
            How::Stays if preflop => home,
            How::Calls | How::Stays if home == Action::Fold => view.check_or_call(),
            How::Calls | How::Stays => home,
        }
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
