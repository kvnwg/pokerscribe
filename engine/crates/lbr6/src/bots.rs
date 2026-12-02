//! A strategy that folds too often to big bets, to check that LBR6 finds the leak and wins
//! what theory says.

use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card};

/// Never bets or raises. Before the flop it calls the blinds and any raise (it limps).
/// After the flop it checks when it can; facing a bet (or raise) of at least `threshold`
/// times the pot at the start of the street, it folds with probability `fold` whatever its
/// cards, and otherwise calls. Smaller bets it always calls.
///
/// With `fold` 1 and LBR6 checking or calling before the flop, every player limps, and on
/// the flop LBR6 bets the pot and everyone folds: LBR6 wins the 6 big blinds of the pot,
/// 5 of them from the others, in every hand (`tests/arena.rs`).
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Overfold {
    pub threshold: f64,
    pub fold: f64,
}

impl Overfold {
    /// The chance of folding at `public` (whatever the cards).
    pub fn fold_probability(&self, public: &PublicState<'_>) -> f64 {
        let legal = public.legal_actions();
        if !legal.fold || public.street() == nlhe::Street::Preflop {
            return 0.0;
        }
        // The largest bet of the street against the pot at the start of the street.
        let street_bets: u64 = public.bets().iter().map(|&b| b as u64).sum();
        let before = public.pot() as f64 - street_bets as f64;
        if public.max_bet() as f64 >= self.threshold * before {
            self.fold
        } else {
            0.0
        }
    }
}

impl Strategy for Overfold {
    fn action_probs(&self, public: &PublicState<'_>, _hole: [Card; 2], out: &mut ActionProbs) {
        out.clear();
        let legal = public.legal_actions();
        if legal.check {
            out.push(Action::Check, 1.0);
            return;
        }
        let fold = self.fold_probability(public);
        if fold > 0.0 {
            out.push(Action::Fold, fold);
        }
        if fold < 1.0 {
            out.push(Action::Call, 1.0 - fold);
        }
    }

    fn action_prob_for_range(
        &self,
        public: &PublicState<'_>,
        action: Action,
        hands: &[[Card; 2]],
        out: &mut [f64],
    ) {
        let legal = public.legal_actions();
        let p = if legal.check {
            (action == Action::Check) as u8 as f64
        } else {
            let fold = self.fold_probability(public);
            match action {
                Action::Fold => fold,
                Action::Call => 1.0 - fold,
                _ => 0.0,
            }
        };
        out[..hands.len()].fill(p);
    }
}
