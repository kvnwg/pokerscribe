// A file with gaps: the toy file, which has no stored answer in some places and plays a rule there, as the
// outside bot does.

use super::toy::Toy;
use council::File;
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, Street};

#[derive(Clone, Copy, Debug, PartialEq)]
pub enum Hole {
    /// After the flop in pots that nobody raised before it: every hand.
    Unraised,
    /// Everywhere, but only seven and deuce.
    SevenDeuce,
}

impl Hole {
    pub fn is_at(self, public: &PublicState<'_>, hand: [Card; 2]) -> bool {
        let raised = || {
            let mut before = public.history().iter().filter(|m| m.street == Street::Preflop);
            before.any(|m| matches!(m.action, Action::RaiseTo(_)))
        };
        match self {
            Hole::Unraised => public.street() != Street::Preflop && !raised(),
            Hole::SevenDeuce => [[5, 0], [0, 5]].contains(&hand.map(|c| c / 4)),
        }
    }
}

pub struct Holed(pub Hole);

impl Strategy for Holed {
    fn action_probs(&self, public: &PublicState<'_>, hand: [Card; 2], out: &mut ActionProbs) {
        if !self.0.is_at(public, hand) {
            return Toy.chances(public, hand, out);
        }
        let legal = public.legal_actions();
        let us = public.current_player().expect("our turn");
        let owed = (public.max_bet() - public.bets()[us]).min(public.stacks()[us]);
        let all = |cards: &[Card]| {
            let hand = cards.iter().fold(eval::Hand::new(), |h, &c| h.add(eval::Card::from_index(c).expect("a card")));
            hand.eval().value() as f64
        };
        // How good the evaluator's order says the hand is, from 0 to 1.
        let x = match public.board() {
            [] => 0.0,
            board => all(&[&hand, board].concat()) / 7462.0,
        };
        let price = owed as f64 / (public.pot() + owed) as f64;
        let bet = legal.raise.filter(|_| x > 0.55);
        let bet = bet.map(|r| Action::RaiseTo((public.max_bet() + public.pot() + owed).clamp(r.min_to, r.max_to)));
        let action = match bet {
            Some(bet) => bet,
            None if legal.check => Action::Check,
            None if x > price => Action::Call,
            None => Action::Fold,
        };
        out.push(action, 1.0);
    }
}

impl File for Holed {
    fn has_gaps(&self) -> bool {
        true
    }

    fn unstored(&self, public: &PublicState<'_>, hands: &[[Card; 2]], out: &mut [bool]) {
        hands.iter().zip(out).for_each(|(&hand, slot)| *slot = self.0.is_at(public, hand));
    }
}
