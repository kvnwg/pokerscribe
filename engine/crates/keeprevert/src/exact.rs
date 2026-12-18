//! The truth an update is judged by: every player's full-game best-response gain, from the
//! `cfr` crate's exact walks (independent of the certificate's code).

use cfr::{best_response_value, expected_values, Game, Policy};

/// Every player's expected payoff and best-response gain A_p under a profile.
#[derive(Clone, Debug)]
pub struct Gains {
    pub ev: Vec<f64>,
    /// A_p = max over p's strategies of u_p(tau_p, sigma_-p) - u_p(sigma) (Definition 3).
    pub a: Vec<f64>,
}

impl Gains {
    pub fn of<G: Game, P: Policy + ?Sized>(game: &G, policy: &P) -> Gains {
        let ev = expected_values(game, policy);
        let a = (0..game.num_players())
            .map(|p| best_response_value(game, policy, p) - ev[p])
            .collect();
        Gains { ev, a }
    }

    /// NashConv: the sum of the gains.
    pub fn nash_conv(&self) -> f64 {
        self.a.iter().sum()
    }

    /// The best-response gap: the largest gain.
    pub fn gap(&self) -> f64 {
        self.a.iter().copied().fold(f64::NEG_INFINITY, f64::max)
    }
}
