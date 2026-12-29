//! What is known of the players when the kinds of model speak about them, and a learned judge of what the kinds say.

use crate::surprise::Surprise;

/// What the notes know of one player still in beside us.
#[derive(Clone, Debug, Default, PartialEq)]
pub struct Player {
    /// Hands of the session before this one.
    pub hands: u32,
    /// How surely the player is unlike us, this hand included: the logarithm of the odds.
    pub sure: f64,
    /// What is left in the account, in big blinds.
    pub paid: f64,
    /// By kind: how many bits better than our own file it foretold the player, before this hand.
    pub told: Vec<f64>,
    /// By kind: how surprised it was, before this hand.
    pub surprises: Vec<Surprise>,
}
