//! Rollouts: the rest of a hand played out from a subgame's leaf (Phase 8b, 1.4).
//!
//! At a leaf each seat still able to act picks one of [`CONTINUATIONS`]: the strategy as it
//! is, or biased toward folding, checking or calling, or betting and raising (that kind's
//! probabilities times [`crate::leaf::BIAS`], renormalized), as Phase 7's leaves bias the
//! blueprint (Modicum's four continuations, Pluribus's at its leaves). A rollout then draws
//! the rest of the hand once, cards and every seat's actions, to the end.

use std::sync::Arc;

use cfr::Rng;
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{EvalRanker, State, MAX_PLAYERS};

use crate::leaf::{kind, BIAS};

/// The continuations a seat chooses among at a leaf: 0 the strategy as it is, 1 biased toward
/// folding, 2 toward checking or calling, 3 toward betting or raising.
pub const CONTINUATIONS: usize = 4;

/// How the rest of a hand is played from a leaf.
pub trait Rollout: Send + Sync {
    /// Plays `state` (a leaf's real line, dealt the rollout's cards: every seat's hand and the
    /// whole board) to the end of the hand, seat `s` playing continuation `choices[s]`, with
    /// draws from `rng`. Returns what each seat won or lost over the whole hand (`nlhe`'s
    /// payouts).
    fn play(&self, state: State, choices: &[u8; MAX_PLAYERS], rng: &mut Rng) -> [i64; MAX_PLAYERS];

    /// [`Rollout::play`], and the states it walked: its work, which a solve's work cap
    /// counts (plan 2.3). One a rollout unless the rollout counts them.
    fn play_counted(
        &self,
        state: State,
        choices: &[u8; MAX_PLAYERS],
        rng: &mut Rng,
    ) -> ([i64; MAX_PLAYERS], u64) {
        (self.play(state, choices, rng), 1)
    }
}

/// A rollout through an `lbr::Strategy` (Mark 3 at the table): each action drawn from the
/// strategy's probabilities for the seat's hand, biased by the seat's continuation. The
/// strategy reads the real line, so Mark 3 maps it to its own tree as it does when it plays.
pub struct StrategyRollout<S: ?Sized> {
    strategy: Arc<S>,
}

impl<S: ?Sized> StrategyRollout<S> {
    pub fn new(strategy: Arc<S>) -> StrategyRollout<S> {
        StrategyRollout { strategy }
    }

    pub fn strategy(&self) -> &S {
        &self.strategy
    }
}

/// The probability of each action at `state` for the seat to act, `probs` biased by
/// continuation `choice`, into `out` (summing to 1).
pub fn biased_probs(probs: &ActionProbs, choice: u8, out: &mut Vec<f64>) {
    out.clear();
    let mut total = 0.0;
    for &(a, p) in probs.as_slice() {
        let w = if choice > 0 && kind(a) + 1 == choice as usize {
            p * BIAS
        } else {
            p
        };
        out.push(w);
        total += w;
    }
    if total > 0.0 {
        out.iter_mut().for_each(|w| *w /= total);
    }
}

impl<S: Strategy + Send + ?Sized> Rollout for StrategyRollout<S> {
    fn play(&self, state: State, choices: &[u8; MAX_PLAYERS], rng: &mut Rng) -> [i64; MAX_PLAYERS] {
        self.play_counted(state, choices, rng).0
    }

    /// The states walked: every decision the strategy is asked about, and the end.
    fn play_counted(
        &self,
        mut state: State,
        choices: &[u8; MAX_PLAYERS],
        rng: &mut Rng,
    ) -> ([i64; MAX_PLAYERS], u64) {
        let mut probs = ActionProbs::new();
        let mut weights = Vec::new();
        let mut states = 1;
        while let Some(seat) = state.current_player() {
            states += 1;
            probs.clear();
            self.strategy.action_probs(
                &PublicState::new(&state),
                state.hole_cards(seat),
                &mut probs,
            );
            biased_probs(&probs, choices[seat], &mut weights);
            let i = rng.sample(&weights);
            let action = probs.as_slice()[i].0;
            state.apply(action).expect("a strategy's actions are legal");
        }
        let paid = state.payouts(&EvalRanker).expect("the hand is over");
        (paid, states)
    }
}
