//! The council. Our strategy file plays. At each of our decisions four very different kinds of
//! model of a weaker player are asked what every move would win, by playing the hand out. Another
//! move than the file's is made only if every kind says that it gains, each after taking off one
//! standard error, and after weighing what it would cost against copies of our own file.
//!
//! - [`models`] holds the four kinds: [`invented`] players, types [`learned`] from recorded hands,
//!   [`doubles`] of single people, hand-written [`amateur`]s. A fifth, off unless asked for: players with a [`wrong`] goal.
//! - [`reading`] turns the moves everybody saw into what each model says about the hidden cards.
//! - [`playout`] deals hidden cards and plays the hand out; [`rule`] compares the moves.
//! - [`notes`] remembers how each player of a session has played (a switch).
//! - [`account`] counts what each player has given away in hands with shown cards (a switch, off).
//! - [`population`]: the same models as weak players at the trainer's practice table.
//! - [`ledger`] writes down what every kind says of every candidate, for measurements, and [`surprise`] how well each kind foretold the player (a switch, off).
//! - [`crowd`]: a crowd learned on earlier evenings as one kind more, only in a trial.
//! - [`second`] is a second file for hands against players who are surely unlike us (a switch, off).
//! - [`flat`]: a third answer for the notes, "strong, but not one of us", so far only measured.
//! - [`gaps`]: what it does where the file under it has no stored answer (the outside bot's; ours always has one).
//! - [`agent`] seats it at a table, by the name `council:FILE`; [`strategy`] lets an attacker read it, [`seated`] exactly as it plays in its chair.
//!
//! README.md says what was measured, and `docs/research/runs/council/` holds the plan.

pub mod account;
pub mod agent;
pub mod amateur;
pub mod cards;
pub mod crowd;
pub mod deals;
pub mod diary;
pub mod dice;
pub mod doubles;
pub mod fitted;
pub mod fixed;
pub mod flat;
pub mod gaps;
pub mod invented;
pub mod learned;
pub mod ledger;
pub mod models;
pub mod notes;
pub mod people;
pub mod again;
pub mod planning;
pub mod playout;
pub mod population;
pub mod practice;
pub mod reading;
pub mod rule;
pub mod seated;
pub mod second;
pub mod shy;
pub mod spot;
mod strange;
pub mod strategy;
pub mod surprise;
pub mod unlike;
pub mod wrong;

use lbr::{ActionProbs, PublicState, Strategy};
use arena::View;
use nlhe::{Action, Card};

/// Whether a number is one of those that `docs/research/seeds.json` gives to the council's measuring programs, for cards: `council-play`,
/// `council-tricks`, `council-reading`, `council-room-safety`, `council-people`, `council-kinds`, `council-next-version`, `council-2`, `council-after-next`, `council-say`,
/// `council-planner`, `council-two-files`, `council-3`, `cheaper-safety`, `council-own-plan`, `one-bot`. They refuse every other one.
pub fn is_ours(seed: u64) -> bool {
    matches!(seed, 1_317_111..=1_317_200 | 1_317_781..=1_317_800 | 1_317_881..=1_317_980 | 1_317_986..=1_318_045 | 1_318_106..=1_318_165 | 1_318_256..=1_318_275
        | 1_318_461..=1_318_640 | 1_318_651..=1_318_700 | 1_318_741..=1_318_770 | 1_318_841..=1_318_880 | 1_319_481..=1_319_520 | 1_319_681..=1_319_710)
}

/// A strategy the council can stand on. `chances` is asked millions of times, so a strategy that
/// counts its questions skips the count there.
pub trait File: Strategy + Send + Sync {
    fn chances(&self, public: &PublicState<'_>, hand: [Card; 2], out: &mut ActionProbs) {
        self.action_probs(public, hand, out)
    }

    /// [`File::chances`] for each of `hands` at one spot: `each` gets the hand's number and its chances. A file that has to look for the spot does it once.
    fn chances_of_each(&self, public: &PublicState<'_>, hands: &[[Card; 2]], out: &mut ActionProbs, each: &mut dyn FnMut(usize, &ActionProbs)) {
        for (i, &hand) in hands.iter().enumerate() {
            out.clear();
            self.chances(public, hand, out);
            each(i, out);
        }
    }

    /// The move that the file's own player draws from its chances at `view`. A council that makes the file's move then plays the same hand as the
    /// file alone in the same seat, until it first makes another.
    fn draw(&self, view: &View<'_>, probs: &ActionProbs) -> Action {
        let weights: Vec<f64> = probs.as_slice().iter().map(|x| x.1.max(0.0)).collect();
        probs.as_slice()[view.pick(&weights)].0
    }

    /// Whether there are hands and spots without a stored answer, so that [`File::unstored`] is worth asking.
    fn has_gaps(&self) -> bool {
        false
    }

    /// Writes for each of `hands` whether nothing is stored for it here, so that the answer comes from
    /// somewhere else than the strategy ([`gaps`]).
    fn unstored(&self, _public: &PublicState<'_>, _hands: &[[Card; 2]], out: &mut [bool]) {
        out.fill(false);
    }

    /// Whether this is another table than the file was made for and it doesn't know where it is there, so that its answers mean nothing (`strange.rs`). Never
    /// at its own table.
    fn is_lost(&self, _public: &PublicState<'_>) -> bool {
        false
    }
}

impl<B: abstract_game::Bucketer + Send + Sync> File for blueprint::TableBlueprint<B> {
    fn chances(&self, public: &PublicState<'_>, hand: [Card; 2], out: &mut ActionProbs) {
        self.action_probs_uncounted(public, hand, out)
    }

    fn chances_of_each(&self, public: &PublicState<'_>, hands: &[[Card; 2]], out: &mut ActionProbs, each: &mut dyn FnMut(usize, &ActionProbs)) {
        self.probs_of_each(public, hands, out, each)
    }

    fn is_lost(&self, public: &PublicState<'_>) -> bool {
        let at_home = self.trained_for(public) && public.num_players() == self.game().players();
        !at_home && self.decision_point(public).is_none()
    }
}
