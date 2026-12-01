//! The model's constants. The plan sets them "in development on tuning bots only" and fixes
//! them in `phase10.json` before any judged run; these defaults are F2's, chosen before any
//! held-out result was seen (see the crate README, "Constants").

use serde::{Deserialize, Serialize};

use crate::class::LEVELS;

#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct ModelConfig {
    /// τ: the prior standard deviation of each level's six numbers around its parent's,
    /// L0 (the player, around the population) to L5.
    pub tau: [f64; LEVELS],
    /// The prior standard deviation of the image coefficients (tight: learned only from an
    /// opponent who reacts to what they saw of us).
    pub tau_image: f64,
    /// Recency: evidence loses half its weight in this many of the player's hands (the
    /// information beyond the prior decays by `2^(-1/half_life)` a hand, so every number's
    /// variance grows back toward its prior's; `n_eff` decays by the same factor).
    pub half_life: f64,
    /// `n0` in the confidence `w = n_eff / (n_eff + n0)`.
    pub n0: f64,
    /// The floor mixed into the solid strategy before tilting it: `(1 - floor) σ* + floor /
    /// actions`, so an action σ* never takes keeps a small chance and the likelihood stays
    /// finite.
    pub floor: f64,
    /// Newton steps of the update.
    pub newton_steps: usize,
    /// The change detector's prior expected run between changes, in hands (hazard
    /// `1 / hazard_hands`).
    pub hazard_hands: f64,
    /// Run lengths the detector keeps (longer runs are merged into the last).
    pub max_run: usize,
    /// A change is declared when the probability that the current run is shorter than this
    /// many hands passes `change_threshold`, its start more than half this many hands after
    /// the last declared change's.
    pub change_window: usize,
    pub change_threshold: f64,
    /// On a change, every number keeps this share of its information and of its distance
    /// from its prior (the population's numbers at L0).
    pub relax: f64,
    /// Hands with a player that the image features look back over.
    pub image_hands: usize,
    /// Showdowns kept for the notes.
    pub showdowns_kept: usize,
    /// A player counts in the population once they have this many decisions (`n_eff` at L0).
    pub population_min: f64,
    /// Pseudo-players at 0 that the population mean is shrunk with.
    pub population_prior: f64,
}

impl Default for ModelConfig {
    fn default() -> ModelConfig {
        ModelConfig {
            tau: [1.0, 0.6, 0.6, 0.45, 0.35, 0.3],
            tau_image: 0.15,
            half_life: 1_000.0,
            n0: 20.0,
            floor: 0.02,
            newton_steps: 3,
            hazard_hands: 1_000.0,
            max_run: 500,
            change_window: 15,
            change_threshold: 0.5,
            relax: 0.3,
            image_hands: 100,
            showdowns_kept: 1_000,
            population_min: 30.0,
            population_prior: 2.0,
        }
    }
}

impl ModelConfig {
    pub fn from_json(text: &str) -> Result<ModelConfig, String> {
        serde_json::from_str(text).map_err(|e| e.to_string())
    }

    pub fn to_json(&self) -> String {
        serde_json::to_string(self).expect("the config serializes")
    }

    /// The per-hand forgetting factor.
    pub fn rho(&self) -> f64 {
        if self.half_life.is_finite() && self.half_life > 0.0 {
            0.5f64.powf(1.0 / self.half_life)
        } else {
            1.0
        }
    }
}

/// When a note is written (plan, section 1.3).
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct NoteConfig {
    /// "Confident": the posterior probability of the direction and the effective sample.
    pub confident_p: f64,
    pub confident_n: f64,
    /// "Some evidence".
    pub some_p: f64,
    pub some_n: f64,
    /// The smallest deviation worth a note, as the size of the number (a tilt of 0.25 moves
    /// the odds of the actions it touches by about 28%).
    pub min_effect: f64,
}

impl Default for NoteConfig {
    fn default() -> NoteConfig {
        NoteConfig {
            confident_p: 0.95,
            confident_n: 30.0,
            some_p: 0.80,
            some_n: 10.0,
            min_effect: 0.25,
        }
    }
}
