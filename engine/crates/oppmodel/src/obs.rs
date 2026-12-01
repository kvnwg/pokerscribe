//! What the model learns from: one finished hand as one observer saw it, for one opponent.
//!
//! This is the interface between the model and whatever plays the hands (the arena with our
//! blueprint as σ*, later the search agent X). Nothing in it is specific to a strategy file:
//! for each of the opponent's decisions it carries the class, the actions on offer, the one
//! taken, and σ* for every bucket of the street; for the hand, every two-card hand the
//! opponent could hold with its bucket on each street, and the one shown at a showdown.
//! [`crate::observe`] builds it from an `nlhe` hand and a blueprint.

use crate::class::Situation;

/// An action on offer, as the features of the tilt see it.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum ActionKind {
    Fold,
    /// Check or call.
    Passive,
    /// A bet or raise: its place among the `count` sizes on offer (0 the smallest; all-in
    /// is the largest when it is on offer).
    Raise { index: u8, count: u8 },
}

impl ActionKind {
    pub fn is_raise(self) -> bool {
        matches!(self, ActionKind::Raise { .. })
    }

    /// The category the count model and the change detector read: 0 fold, 1 check or call,
    /// 2 bet or raise.
    pub fn category(self) -> usize {
        match self {
            ActionKind::Fold => 0,
            ActionKind::Passive => 1,
            ActionKind::Raise { .. } => 2,
        }
    }

    /// The size's place among the sizes on offer, from -0.5 (the smallest) to 0.5 (the
    /// largest); 0 for a single size and for anything but a raise.
    pub fn size_position(self) -> f64 {
        match self {
            ActionKind::Raise { index, count } if count > 1 => index as f64 / (count - 1) as f64 - 0.5,
            _ => 0.0,
        }
    }

    pub fn code(self) -> u8 {
        match self {
            ActionKind::Fold => 0,
            ActionKind::Passive => 1,
            ActionKind::Raise { index, .. } => 2 + index.min(13),
        }
    }
}

/// One of the opponent's decisions.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct DecisionObs {
    pub situation: Situation,
    /// Buckets of the street (rows of `sigma`), in strength order, weakest first.
    pub buckets: u16,
    /// Actions on offer.
    pub actions: u8,
    /// The action taken, an index into the actions.
    pub taken: u8,
    /// Where this decision's actions start in [`HandObs::actions`].
    pub actions_at: u32,
    /// Where its σ* table (`buckets x actions`, row by bucket) starts in [`HandObs::sigma`].
    pub sigma_at: u32,
}

/// A hand the opponent could hold.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Combo {
    pub cards: [u8; 2],
    /// The prior weight (1 for every hand not ruled out by the cards the observer saw).
    pub weight: f32,
    /// The bucket on each street (preflop, flop, turn, river), in strength order; only the
    /// streets of the opponent's decisions are read.
    pub bucket: [u16; 4],
}

/// What the opponent saw of us in this hand, for the image features.
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq)]
pub struct ImageObs {
    /// We bet or raised at some point.
    pub we_aggressive: bool,
    /// We bet or raised and our cards were shown at the showdown: `Some(true)` for a strong
    /// hand (above the middle of our buckets on the last street), `Some(false)` for a weak one.
    pub we_shown_after_bet: Option<bool>,
}

/// One finished hand, for one opponent.
#[derive(Clone, Debug, Default)]
pub struct HandObs {
    pub decisions: Vec<DecisionObs>,
    pub actions: Vec<ActionKind>,
    /// σ*(action | bucket) for every decision, concatenated.
    pub sigma: Vec<f32>,
    /// Every hand the opponent could hold, as the observer saw the cards.
    pub combos: Vec<Combo>,
    /// The index in `combos` of the hand shown at a showdown (forced). Hands shown at will
    /// count as hidden.
    pub shown: Option<u32>,
    pub image: ImageObs,
    /// The board at the end of the hand (for the showdown list).
    pub board: Vec<u8>,
}

impl HandObs {
    pub fn clear(&mut self) {
        self.decisions.clear();
        self.actions.clear();
        self.sigma.clear();
        self.combos.clear();
        self.shown = None;
        self.image = ImageObs::default();
        self.board.clear();
    }

    pub fn actions_of(&self, d: &DecisionObs) -> &[ActionKind] {
        &self.actions[d.actions_at as usize..d.actions_at as usize + d.actions as usize]
    }

    pub fn sigma_of(&self, d: &DecisionObs) -> &[f32] {
        let n = d.buckets as usize * d.actions as usize;
        &self.sigma[d.sigma_at as usize..d.sigma_at as usize + n]
    }

    /// Adds a decision: its actions and its σ* table (`buckets x actions`).
    pub fn push_decision(
        &mut self,
        situation: Situation,
        actions: &[ActionKind],
        taken: usize,
        sigma: &[f32],
    ) {
        assert!(taken < actions.len(), "the action taken is one on offer");
        assert!(!actions.is_empty() && actions.len() <= 64);
        assert_eq!(sigma.len() % actions.len(), 0, "a row per bucket");
        let buckets = sigma.len() / actions.len();
        self.decisions.push(DecisionObs {
            situation,
            buckets: buckets as u16,
            actions: actions.len() as u8,
            taken: taken as u8,
            actions_at: self.actions.len() as u32,
            sigma_at: self.sigma.len() as u32,
        });
        self.actions.extend_from_slice(actions);
        self.sigma.extend_from_slice(sigma);
    }

    /// The change detector's four signals for this hand (each `None` when the hand gives
    /// no evidence on it). They are chained so that, given the rates, they are independent
    /// (the detector multiplies them): before the flop, plays the hand (calls or raises,
    /// counting the big blind's raises only); raises, given it plays; at its first decision
    /// after the flop, bets or raises; and folds, given it faced a bet there and did not
    /// raise. (Taken as they come, a pre-flop raise would also count as playing, and a fold
    /// would also count as not betting later, so one streak would count twice.)
    pub fn signals(&self) -> [Option<bool>; 4] {
        let mut out = [None; 4];
        let mut first_postflop = true;
        for d in &self.decisions {
            let a = self.actions_of(d)[d.taken as usize];
            let s = &d.situation;
            if s.street == 0 {
                if out[0].is_some() {
                    continue; // the first pre-flop decision only
                }
                let plays = a.is_raise() || (a == ActionKind::Passive && s.facing.facing_bet());
                let can_play = s.facing.facing_bet() || self.actions_of(d).iter().any(|k| k.is_raise());
                if can_play {
                    out[0] = Some(plays);
                    if plays {
                        out[1] = Some(a.is_raise());
                    }
                }
            } else if first_postflop {
                first_postflop = false;
                out[2] = Some(a.is_raise());
                if s.facing.facing_bet() && !a.is_raise() {
                    out[3] = Some(a == ActionKind::Fold);
                }
            }
        }
        out
    }
}
