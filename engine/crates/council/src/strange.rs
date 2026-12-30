//! What a guess at a strong stranger says at a table that its file wasn't made for (`stranger=`, [`crate::agent::Council::with_strangers`]).
//!
//! The council may stand on a shelf with a book for each depth of the stacks (`search::shelf`), but a stranger's file is one book, for 100 big blinds, say. With
//! 50 it soon doesn't know where it is ([`File::is_lost`]), and then a file checks or calls with every hand. That isn't a guess at anybody. A caller would be
//! explained by it, whoever he is, so a weak player could hide behind it. A fold or a raise would be nearly impossible for it, so the strong player it was
//! meant for would lose what it knows of him, for the rest of the evening.
//!
//! **So a guess that is lost is no guess: there our own file answers in its place,** the book of that very hand. The guess is then a player too, "that file
//! where it knows its way, and ours where it doesn't", and the notes weigh it as they weigh any other. What it can't answer speaks neither for him nor against
//! him, beside our own file.
//!
//! At the table that the file was made for nothing is touched: the third answer was measured there
//! (`docs/research/runs/council/strong_stranger/README.md`). `docs/research/runs/stack_sizes/README.md`, "The third answer and a shelf", has what this does.

use std::sync::Arc;

use arena::View;
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card};

use crate::File;

/// A stranger's file, and ours wherever it is lost.
pub(crate) struct Guess {
    pub(crate) file: Arc<dyn File>,
    pub(crate) ours: Arc<dyn File>,
}

impl Guess {
    fn at(&self, public: &PublicState<'_>) -> &dyn File {
        if self.file.is_lost(public) { &*self.ours } else { &*self.file }
    }
}

impl Strategy for Guess {
    fn action_probs(&self, public: &PublicState<'_>, hand: [Card; 2], out: &mut ActionProbs) {
        self.at(public).action_probs(public, hand, out)
    }

    fn action_prob_for_range(&self, public: &PublicState<'_>, action: Action, hands: &[[Card; 2]], out: &mut [f64]) {
        self.at(public).action_prob_for_range(public, action, hands, out)
    }
}

impl File for Guess {
    fn chances(&self, public: &PublicState<'_>, hand: [Card; 2], out: &mut ActionProbs) {
        self.at(public).chances(public, hand, out)
    }

    fn draw(&self, view: &View<'_>, probs: &ActionProbs) -> Action {
        self.file.draw(view, probs)
    }

    fn has_gaps(&self) -> bool {
        self.file.has_gaps() || self.ours.has_gaps()
    }

    fn unstored(&self, public: &PublicState<'_>, hands: &[[Card; 2]], out: &mut [bool]) {
        self.at(public).unstored(public, hands, out)
    }
}
