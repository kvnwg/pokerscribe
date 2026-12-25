//! What everybody at the table can see when a player acts, and what the player then did.

use std::sync::Arc;

use nlhe::{Action, State, Street, MAX_PLAYERS};

use crate::doubles::{self, Situation};
use crate::learned;
use crate::people::{self, Moods, Sight};

/// The council plays at a table of six.
pub const SEATS: usize = MAX_PLAYERS;

/// The four kinds of action, whatever the size.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Did {
    Fold = 0,
    Check = 1,
    Call = 2,
    Raise = 3,
}

impl Did {
    pub fn of(action: Action) -> Did {
        match action {
            Action::Fold => Did::Fold,
            Action::Check => Did::Check,
            Action::Call => Did::Call,
            Action::RaiseTo(_) => Did::Raise,
        }
    }
}

/// The numbers of a decision.
#[derive(Clone, Copy, Debug)]
pub struct Facts {
    pub preflop: bool,
    /// The highest bet of the street.
    pub bet: f64,
    pub to_call: f64,
    pub pot: f64,
    /// The most this player's bet can be: the stack and what is already in this street.
    pub most: f64,
    pub can_raise: bool,
    pub bb: f64,
}

impl Facts {
    /// The facts for the player to act.
    pub fn of(s: &State) -> Facts {
        let p = s.current_player().expect("somebody is to act");
        Facts {
            preflop: s.street() == Street::Preflop,
            bet: s.max_bet() as f64,
            to_call: (s.max_bet() - s.bets()[p]).min(s.stacks()[p]) as f64,
            pot: s.pot() as f64,
            most: (s.stacks()[p] + s.bets()[p]) as f64,
            can_raise: s.legal_actions().raise.is_some(),
            bb: s.big_blind() as f64,
        }
    }

    pub fn free(&self) -> bool {
        self.to_call <= 0.0
    }

    /// The part of the pot after a call that the call would be.
    pub fn price(&self) -> f64 {
        self.to_call / (self.pot + self.to_call)
    }

    /// Before the flop, nobody has raised yet.
    pub fn unraised(&self) -> bool {
        self.bet <= self.bb
    }

    /// Chances laid out by [`Did`]: raising with `raise`, else staying in with `stay`, else out.
    /// What the table doesn't allow goes to the next quieter action.
    pub fn chances(&self, raise: f64, stay: f64) -> [f64; 4] {
        let along = if self.free() { Did::Check } else { Did::Call } as usize;
        let out = if self.free() { Did::Check } else { Did::Fold } as usize;
        let up = if self.can_raise { Did::Raise as usize } else { along };
        let mut o = [0.0; 4];
        o[up] += raise;
        o[along] += (1.0 - raise) * stay;
        o[out] += (1.0 - raise) * (1.0 - stay);
        o
    }
}

/// Draws one of four chances with `x` in [0, 1): the last one that isn't 0 if they fall short.
pub fn drawn(chances: &[f64; 4], mut x: f64, usual: usize) -> usize {
    let mut picked = usual;
    for (i, &c) in chances.iter().enumerate().filter(|(_, c)| **c > 0.0) {
        picked = i;
        if x < c {
            break;
        }
        x -= c;
    }
    picked
}

/// A raise to `to`, or the nearest one the rules allow; checks or calls if no raise is allowed.
pub fn raise_to(s: &State, to: f64) -> Action {
    let legal = s.legal_actions();
    match legal.raise {
        Some(r) => Action::RaiseTo((to.round() as u32).clamp(r.min_to, r.max_to)),
        None if legal.check => Action::Check,
        None => Action::Call,
    }
}

pub fn check_or_call(facts: &Facts) -> Action {
    if facts.free() {
        Action::Check
    } else {
        Action::Call
    }
}

pub fn check_or_fold(facts: &Facts) -> Action {
    if facts.free() {
        Action::Check
    } else {
        Action::Fold
    }
}

/// Limpers so far, or callers in all when somebody raised.
pub fn calls(s: &State) -> f64 {
    s.history().iter().filter(|m| m.action == Action::Call).count() as f64
}

/// A decision somebody made in front of everyone.
#[derive(Clone, Debug)]
pub struct Seen {
    /// 0 before the flop.
    pub street: usize,
    pub facts: Facts,
    pub did: Did,
    /// The spot as the learned players sort it ([`learned::cell`]).
    pub cell: usize,
    /// The spot as the doubles see it.
    pub situation: Situation,
    /// The hand before the move, for a player who looks for itself ([`crate::wrong`]).
    pub at: Arc<State>,
    /// The spot as single people see it, with the player's own moods if anybody knows them ([`crate::people`]).
    pub sight: Sight,
}

impl Seen {
    /// The player to act in `s` is about to do `action`.
    pub fn new(s: &State, action: Action) -> Seen {
        Seen {
            street: s.street().index(),
            facts: Facts::of(s),
            did: Did::of(action),
            cell: learned::cell(s),
            situation: doubles::situation(s),
            at: Arc::new(s.clone()),
            sight: people::sight(s),
        }
    }

    /// The same by somebody who feels so.
    pub fn feeling(mut self, moods: &Moods) -> Seen {
        people::feel(&mut self.sight, self.street, moods);
        self
    }
}
