//! A second strategy file, for hands against players who are surely not like us (off by default). `docs/research/runs/council/two_files/PLAN.md`.
//!
//! A file that has practised with weak players wins more from them and loses more to somebody clever. So the council plays from its own, strong file
//! and takes the second one for a whole hand only if, at our first decision of the hand, two things hold for **everybody still in**: the gate says
//! "surely unlike us", and the account covers the second file's price ([`Second::pays`]).
//!
//! - The second file's moves are then the ones the council starts from ([`crate::agent::Council::home_of`]). Whether it changes them is decided as always,
//!   at the council's own price.
//! - **Who is "maybe one of us": whoever either file explains.** One of us may have played its hands from the strong file, from the second, or from both. A player
//!   is unlike us only if it is surely unlike each of three guesses: always the strong file, always the second, and either with one half in each hand
//!   (`Notes::like_us`). That holds for both gates and for the count of councils in a price. By the strong file alone, copies who play the second would
//!   soon look strange to each other, open to each other, and charge everybody else as if each sat alone.
//! - The strong file stays what the play-outs take for a copy, what hands are read by, what is booked, and the hedge.
//! - One account a player. A hand costs the council's price where the council was open, or else the second file's. A hand that starts open and
//!   covered is charged, whether something was done with it or not, as for the council itself: otherwise an attacker chooses which hands are.
//! - Nobody who has folded comes back, so everybody met later in the hand was asked at the first decision.

use std::cell::Cell;
use std::sync::Arc;

use nlhe::{Config, State};

use crate::spot::SEATS;
use crate::File;

/// The second file and its price.
pub struct Second {
    pub file: Arc<dyn File>,
    /// Big blinds a hand, counted as `pays=` is ([`crate::agent::Options::pays`]).
    pub pays: f64,
    /// How sure it must be that a player is unlike us, [`crate::notes::GATE`] as for the council or more.
    pub gate: f64,
}

/// The hand at the first decision of whoever is to act at `s`.
pub(crate) fn first_decision(s: &State) -> State {
    let us = s.current_player().expect("our turn");
    let config = Config::new(s.starting_stacks(), s.small_blind(), s.big_blind(), s.ante(), s.button());
    let mut at = State::new(&config.expect("a hand that was played"), *s.deal()).expect("the same cards");
    for m in s.history().iter().take_while(|m| m.seat as usize != us) {
        at.apply(m.action).expect("a legal move");
    }
    at
}

/// How a council with notes played a hand, for the programs that measure.
#[derive(Clone, Copy, Debug, Default, PartialEq)]
pub struct Played {
    /// The second file played it.
    pub second: bool,
    /// The council was open at one of our decisions: it could have changed a move.
    pub open: bool,
    /// The same, with somebody still in who hadn't paid or wasn't surely unlike us ([`crate::agent::Trial::guests`]).
    pub beside: bool,
    /// By seat: how sure the notes were before the hand that its player isn't one of us, as the logarithm of the odds ([`crate::agent::Council::sureness`]).
    pub sure: [f32; SEATS],
    /// How many accounts were charged the council's price, and how many the second file's.
    pub charged: [u8; 2],
    /// What the accounts of the others booked, all together, in big blinds.
    pub booked: f64,
    /// Only with a clean purse ([`crate::agent::Trial::clean`]), by seat.
    pub purses: [Purses; SEATS],
}

/// What a hand did to a player's two purses, for the programs that measure.
#[derive(Clone, Copy, Debug, Default, PartialEq)]
pub struct Purses {
    /// By door, first the one of the council that is told that it sits alone, whose clean purse pays, then the other: whether it was open against the player when the hand
    /// started, and whether it was at one of our decisions (the first one: and the other wasn't).
    pub started: [bool; 2],
    pub found: [bool; 2],
    /// What the player gave with all moves, and with those after our fold.
    pub gave: [f64; 2],
}

thread_local! {
    static LAST: Cell<[Option<Played>; SEATS]> = const { Cell::new([None; SEATS]) };
}

/// `me` is the council's number in the session ([`arena::View::player_id`]).
pub(crate) fn tell(me: u32, played: Played) {
    let mut last = LAST.get();
    if let Some(slot) = last.get_mut(me as usize) {
        *slot = Some(played);
        LAST.set(last);
    }
}

/// How the player `me` played the hand that ended last on this thread, if it is a council with notes; once. A session is played on one thread.
pub fn take(me: u32) -> Option<Played> {
    let mut last = LAST.get();
    let played = last.get_mut(me as usize).and_then(Option::take);
    LAST.set(last);
    played
}
