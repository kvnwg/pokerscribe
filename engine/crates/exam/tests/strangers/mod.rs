//! Players for the tests of [`exam::truth`] and [`exam::reads`].

use std::sync::Arc;

use exam::truth::Shared;
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, Street};
use search::over::{Named, Over};
use search::six::Limit;

/// Bets and calls by how high its two cards are. `turned`: it likes low cards instead.
#[derive(Clone, Copy)]
pub struct Cards {
    pub turned: bool,
}

impl Cards {
    pub fn likes(self, hole: [Card; 2]) -> f64 {
        let high = (hole[0] / 4 + hole[1] / 4) as f64 / 24.0;
        if self.turned { 1.0 - high } else { high }
    }
}

impl Strategy for Cards {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        let (legal, likes) = (public.legal_actions(), self.likes(hole));
        let mut left = 1.0;
        let bets = public.history().iter().filter(|m| m.street == public.street() && matches!(m.action, Action::RaiseTo(_))).count();
        if let (Some(raise), true) = (legal.raise, bets < 2) {
            let to = public.max_bet() + public.pot().max(200) / 2;
            let p = 0.6 * likes * likes;
            out.push(Action::RaiseTo(to.max(raise.min_to).min(raise.max_to)), p);
            left -= p;
        }
        if legal.check {
            return out.push(Action::Check, left);
        }
        let call = left * likes.powi(if public.street() == Street::Preflop { 4 } else { 1 });
        out.push(Action::Call, call);
        out.push(Action::Fold, left - call);
    }
}

/// The bets that a solve offers.
pub fn menus() -> Arc<abstract_game::TableMenus> {
    Arc::new(abstract_game::TableMenus::by_name("six-lean").unwrap())
}

/// Today's search on [`Cards`], with this blind share.
#[allow(dead_code)]
pub fn over(blind: &str) -> Arc<Over<dyn Strategy + Send + Sync>> {
    let named = Named::parse(&format!("streets=river&iters=100/200{blind}@x")).unwrap();
    let base: Shared = Arc::new(Cards { turned: false });
    Arc::new(Over::new(base, menus(), named.settings, Limit::default(), false).unwrap())
}
