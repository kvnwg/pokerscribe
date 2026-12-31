//! A file with gaps: hands and spots for which it has no stored answer, so that its player does something
//! else there. Our own files have none. The outside bot's has: it plays a rule there ([`outside::plcp::rule`]).
//!
//! Its own move and the copies in the hedge are right as they are, because the bot and a copy of it really play the
//! rule. But the gate asks "would our file have done that?", and in a gap the answer means nothing. A strong
//! player who doesn't follow the rule to the letter would look unlike us, and an attacker can choose such spots. So:
//!
//! 1. **A gap never speaks against anybody.** For the gate and the notes, a move there counts as if our file would
//!    surely have made it, whatever it was. The chance of "a copy of our file did all this" is then the most it can
//!    be, however the gap were filled, and so the gate stays as sure as it says for every such filling.
//! 2. **The council is quiet.** The file's own move is made if our hand has no stored answer, or if at a move of
//!    somebody still in, more than [`QUIET`] of what that player could hold had none. The second lasts for the hand.
//!
//! 3. **The account books nothing** for a shown hand that met a gap at one of the player's moves ([`crate::account`]).
//!
//! Leaving such hands out of the notes altogether was tried and is worse: what they say for "like our file" is then
//! lost too, and at a table of equally good players the gate opened now and then.
//!
//! `quiet=X` sets another share, and `quiet=1` leaves only the first. `quiet=off` takes the rule at its word, for a test of what
//! all this is for. `docs/research/runs/outside_bot/COUNCIL_ON_B.md` has the figures.

use std::sync::Arc;

use arena::View;
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, State};
use outside::plcp::reader::{drawn_as_the_bot, Reader};
/// How the name of the outside bot's file starts, where a council's name has its file.
pub use outside::plcp::reader::PREFIX as PLCP;

use crate::File;

/// The share of a player's hands without a stored answer above which the council is quiet.
pub const QUIET: f64 = 0.05;

/// For which of `hands` the file has no stored answer at `s`.
pub(crate) fn unstored(file: &dyn File, s: &State, hands: &[[Card; 2]]) -> Vec<bool> {
    let mut unstored = vec![false; hands.len()];
    if file.has_gaps() {
        file.unstored(&PublicState::new(s), hands, &mut unstored);
    }
    unstored
}

impl File for Reader {
    fn draw(&self, view: &View<'_>, probs: &ActionProbs) -> Action {
        drawn_as_the_bot(view, &mut probs.as_slice().to_vec())
    }

    fn has_gaps(&self) -> bool {
        true
    }

    fn unstored(&self, public: &PublicState<'_>, hands: &[[Card; 2]], out: &mut [bool]) {
        Reader::unstored(self, public, hands, out)
    }

    /// It can't even read a hand in which somebody has another stack than the others, so it is asked at its own table alone.
    fn is_lost(&self, public: &PublicState<'_>) -> bool {
        !Reader::made_for(public)
    }
}

/// A file that doesn't tell of its gaps (`quiet=off`).
pub(crate) struct Untold(pub(crate) Arc<dyn File>);

impl Strategy for Untold {
    fn action_probs(&self, public: &PublicState<'_>, hand: [Card; 2], out: &mut ActionProbs) {
        self.0.action_probs(public, hand, out)
    }

    fn action_prob_for_range(&self, public: &PublicState<'_>, action: Action, hands: &[[Card; 2]], out: &mut [f64]) {
        self.0.action_prob_for_range(public, action, hands, out)
    }
}

impl File for Untold {
    fn chances(&self, public: &PublicState<'_>, hand: [Card; 2], out: &mut ActionProbs) {
        self.0.chances(public, hand, out)
    }

    fn draw(&self, view: &View<'_>, probs: &ActionProbs) -> Action {
        self.0.draw(view, probs)
    }

    fn is_lost(&self, public: &PublicState<'_>) -> bool {
        self.0.is_lost(public)
    }
}
