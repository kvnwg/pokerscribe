//! `no-own-limp:SPEC`: the opponent SPEC names, made never to limp itself. This is a play-time
//! switch: alternative (i) of `docs/research/runs/phase8b/s1a/LIMP_ALTERNATIVES.md`, and
//! `limp_tables.py --no-own-limp` at the tables. It was written for the limp remedies
//! (`docs/research/runs/s1b/blueprint2/limp_remedies/`).
//!
//! **What counts as a limp.** A limp spot is calling the big blind before the flop, with nobody
//! having raised, from a seat that has put nothing in this hand. So the small blind's complete
//! and the big blind's check are not limps. These are the Python switch's spots: no board, the
//! bet to call at most the big blind, the seat's bet 0.
//!
//! **What changes.** At a limp spot, the call's probability is removed and the other actions are
//! renormalized. A hand whose whole probability was on the call keeps its call, as the Python
//! switch keeps it. Everywhere else the strategy plays as SPEC does.
//!
//! LBR6 reads the switched strategy, both for what each opponent does and for its beliefs. So a
//! limp the opponent would have made becomes the fold or raise it now makes.

use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, Street};

use crate::player::Shared;

/// The prefix of the opponent names (module notes).
pub const PREFIX: &str = "no-own-limp:";

/// Whether the player to act at `public` would be limping by calling (module notes).
pub fn limp_spot(public: &PublicState<'_>) -> bool {
    if public.street() != Street::Preflop || public.max_bet() > public.big_blind() {
        return false;
    }
    match public.current_player() {
        Some(seat) => public.bets()[seat] == 0 && public.legal_actions().call.is_some(),
        None => false,
    }
}

/// A strategy that never limps itself (module notes).
#[derive(Clone)]
pub struct NoOwnLimp {
    inner: Shared,
}

impl NoOwnLimp {
    pub fn new(inner: Shared) -> NoOwnLimp {
        NoOwnLimp { inner }
    }
}

impl Strategy for NoOwnLimp {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        self.inner.action_probs(public, hole, out);
        if !limp_spot(public) {
            return;
        }
        let call = out.prob(Action::Call);
        let rest = out.total() - call;
        if call <= 0.0 || rest <= 0.0 {
            return;
        }
        let kept: Vec<(Action, f64)> = out
            .as_slice()
            .iter()
            .filter(|(a, _)| *a != Action::Call)
            .map(|&(a, p)| (a, p / rest))
            .collect();
        out.clear();
        for (a, p) in kept {
            out.push(a, p);
        }
    }

    fn action_prob_for_range(
        &self,
        public: &PublicState<'_>,
        action: Action,
        hands: &[[Card; 2]],
        out: &mut [f64],
    ) {
        if !limp_spot(public) {
            return self.inner.action_prob_for_range(public, action, hands, out);
        }
        let n = hands.len();
        let mut call = vec![0.0; n];
        self.inner
            .action_prob_for_range(public, Action::Call, hands, &mut call);
        if action == Action::Call {
            // The call stays only where it had every chance.
            for (slot, &c) in out[..n].iter_mut().zip(&call) {
                *slot = if c >= 1.0 - 1e-12 { c } else { 0.0 };
            }
            return;
        }
        self.inner.action_prob_for_range(public, action, hands, out);
        for (slot, &c) in out[..n].iter_mut().zip(&call) {
            let rest = 1.0 - c;
            if c > 0.0 && rest > 1e-12 {
                *slot /= rest;
            }
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::sync::Arc;

    use nlhe::{Config, Deal, State};

    /// Limps with a third, folds a third, raises a third, wherever it may; checks or calls
    /// elsewhere.
    struct Thirds;

    impl Strategy for Thirds {
        fn action_probs(&self, public: &PublicState<'_>, _hole: [Card; 2], out: &mut ActionProbs) {
            out.clear();
            let legal = public.legal_actions();
            if legal.check {
                out.push(Action::Check, 1.0);
                return;
            }
            let raise = legal.raise.map(|r| Action::RaiseTo(r.min_to));
            match raise {
                Some(r) => {
                    out.push(Action::Fold, 1.0 / 3.0);
                    out.push(Action::Call, 1.0 / 3.0);
                    out.push(r, 1.0 / 3.0);
                }
                None => {
                    out.push(Action::Fold, 0.5);
                    out.push(Action::Call, 0.5);
                }
            }
        }
    }

    /// Always calls (or checks): every hand puts everything on the call.
    struct Caller;

    impl Strategy for Caller {
        fn action_probs(&self, public: &PublicState<'_>, _hole: [Card; 2], out: &mut ActionProbs) {
            out.clear();
            if public.legal_actions().check {
                out.push(Action::Check, 1.0);
            } else {
                out.push(Action::Call, 1.0);
            }
        }
    }

    /// A six-handed hand with button 0 (small blind 1, big blind 2, first to act 3), 100bb.
    fn six() -> State {
        let config = Config::new(&[10_000; 6], 50, 100, 0, 0).expect("a table");
        let hole: Vec<[Card; 2]> = (0..6u8).map(|s| [2 * s, 2 * s + 1]).collect();
        let board: [Card; 5] = [20, 21, 22, 23, 24];
        State::new(&config, Deal::new(&hole, board).expect("a deal")).expect("a state")
    }

    fn hole() -> [Card; 2] {
        [40, 41]
    }

    fn probs(s: &dyn Strategy, state: &State) -> ActionProbs {
        let mut out = ActionProbs::new();
        s.action_probs(&PublicState::new(state), hole(), &mut out);
        out
    }

    #[test]
    fn a_first_in_limp_is_removed_and_the_rest_renormalized() {
        let state = six();
        let public = PublicState::new(&state);
        assert!(limp_spot(&public), "UTG, first in, may limp");
        let switched = NoOwnLimp::new(Arc::new(Thirds));
        let out = probs(&switched, &state);
        assert_eq!(out.prob(Action::Call), 0.0);
        assert!((out.prob(Action::Fold) - 0.5).abs() < 1e-12);
        assert!((out.total() - 1.0).abs() < 1e-12);
        // The range form agrees with the hand form.
        let hands = [hole(), [42, 43]];
        let mut fold = [0.0; 2];
        switched.action_prob_for_range(&public, Action::Fold, &hands, &mut fold);
        assert!(fold.iter().all(|p| (p - 0.5).abs() < 1e-12), "{fold:?}");
        let mut call = [1.0; 2];
        switched.action_prob_for_range(&public, Action::Call, &hands, &mut call);
        assert_eq!(call, [0.0, 0.0]);
    }

    #[test]
    fn a_limp_behind_a_limper_is_removed_too() {
        let mut state = six();
        state.apply(Action::Call).expect("a limp"); // UTG limps
        assert!(limp_spot(&PublicState::new(&state)), "HJ, behind a limper");
        let out = probs(&NoOwnLimp::new(Arc::new(Thirds)), &state);
        assert_eq!(out.prob(Action::Call), 0.0);
    }

    #[test]
    fn the_blinds_and_raised_pots_are_untouched() {
        let mut state = six();
        // UTG, HJ, CO and the button fold: the small blind may complete.
        for _ in 0..4 {
            state.apply(Action::Fold).expect("a fold");
        }
        assert!(
            !limp_spot(&PublicState::new(&state)),
            "the small blind's complete"
        );
        let switched = NoOwnLimp::new(Arc::new(Thirds));
        assert!((probs(&switched, &state).prob(Action::Call) - 1.0 / 3.0).abs() < 1e-12);
        state.apply(Action::Call).expect("a complete"); // the small blind completes
        assert!(
            !limp_spot(&PublicState::new(&state)),
            "the big blind's check"
        );
        // A raise: calling it is no limp.
        let mut raised = six();
        let min = PublicState::new(&raised)
            .legal_actions()
            .raise
            .unwrap()
            .min_to;
        raised.apply(Action::RaiseTo(min)).expect("a raise");
        assert!(!limp_spot(&PublicState::new(&raised)));
        assert!((probs(&switched, &raised).prob(Action::Call) - 1.0 / 3.0).abs() < 1e-12);
    }

    #[test]
    fn a_hand_that_only_calls_keeps_its_call() {
        let state = six();
        let switched = NoOwnLimp::new(Arc::new(Caller));
        assert_eq!(probs(&switched, &state).prob(Action::Call), 1.0);
        let mut call = [0.0];
        switched.action_prob_for_range(
            &PublicState::new(&state),
            Action::Call,
            &[hole()],
            &mut call,
        );
        assert_eq!(call, [1.0]);
    }
}
