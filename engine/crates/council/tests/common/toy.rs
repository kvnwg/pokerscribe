// A small strategy by formula, the stand-in for our file in the stored spots. The audit's program was
// run on this same source (docs/research/runs/council/prototype/spots.py), so don't change it.

use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, Street};

pub struct Toy;

impl Toy {
    pub fn chances(&self, public: &PublicState<'_>, hand: [Card; 2], out: &mut ActionProbs) {
        let legal = public.legal_actions();
        let p = public.current_player().unwrap();
        let bb = public.big_blind() as f64;
        let (bet, pot) = (public.max_bet() as f64, public.pot() as f64);
        let owed = (public.max_bet() - public.bets()[p]).min(public.stacks()[p]) as f64;
        let price = owed / (pot + owed);
        let before = public.street() == Street::Preflop;
        // 1: the best hand there is.
        let x = if before { 1.0 - arena::simbots::preflop_percentile(hand) } else { place(hand, public.board()) };
        let rise = |x: f64, from: f64, to: f64| ((x - from) / (to - from)).clamp(0.0, 1.0);
        let (raise, stay) = match (before, owed > 0.0) {
            (true, _) if bet <= bb => (0.9 * rise(x, 0.72, 0.86), rise(x, 0.55, 0.75)),
            (true, _) => (0.5 * rise(x, 0.93, 0.99), rise(x, 0.70 + 0.5 * price, 0.90 + 0.2 * price)),
            (false, false) => (0.75 * rise(x, 0.45, 0.85) + 0.2 * rise(0.25 - x, 0.0, 0.2), 1.0),
            (false, true) => (0.35 * rise(x, 0.80, 0.97), rise(x, 0.10 + price, 0.45 + price)),
        };
        let raise = if legal.raise.is_some() { raise } else { 0.0 };
        let rest = 1.0 - raise;
        if legal.check {
            out.push(Action::Check, rest);
        } else {
            out.push(Action::Fold, rest * (1.0 - stay));
            out.push(Action::Call, rest * stay);
        }
        if let Some(r) = legal.raise {
            let sizes = if before { [bet * 2.5, bet * 4.0] } else { [bet + 0.5 * (pot + owed), bet + 1.1 * (pot + owed)] };
            let to = sizes.map(|to| (to.round() as u32).clamp(r.min_to, r.max_to));
            out.push(Action::RaiseTo(to[0]), raise * 0.7);
            if to[1] != to[0] {
                out.push(Action::RaiseTo(to[1]), raise * 0.3);
            }
        }
    }
}

/// The hand's strength on the board, spread out: the evaluator's order puts one pair near its middle.
fn place(hand: [Card; 2], board: &[Card]) -> f64 {
    let cards = hand.iter().chain(board);
    let value = cards.fold(eval::Hand::new(), |h, &c| h.add(eval::Card::from_index(c).unwrap())).eval().value();
    ((value as f64 - 1.0) / 7461.0).powi(2) * 1.6
}

impl Strategy for Toy {
    fn action_probs(&self, public: &PublicState<'_>, hand: [Card; 2], out: &mut ActionProbs) {
        self.chances(public, hand, out)
    }
}
