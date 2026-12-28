// A second small strategy by formula, beside `toy.rs`: the stand-in for a second file.

use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card};

use crate::toy::Toy;

/// The second file: the toy, but where the toy folds, it calls now and then. Not so often that it plays like the callers here.
pub struct Loose;

const CALLS: f64 = 0.3;

impl Strategy for Loose {
    fn action_probs(&self, public: &PublicState<'_>, hand: [Card; 2], out: &mut ActionProbs) {
        let mut toys = ActionProbs::new();
        Toy.chances(public, hand, &mut toys);
        let folds = toys.prob(Action::Fold);
        for &(action, chance) in toys.as_slice() {
            out.push(action, match action {
                Action::Fold => folds * (1.0 - CALLS),
                Action::Call => chance + folds * CALLS,
                _ => chance,
            });
        }
    }
}
