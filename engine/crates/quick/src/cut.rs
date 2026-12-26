//! `cut:SHARE:NAME`: any strategy without its rare moves. A move under SHARE is dropped unless it is the hand's likeliest
//! one, and the others share its chance. The sealed bot plays so by itself (`brain::clean`, a fifth). For measurements.
use std::sync::Arc;

use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::Card;

/// How a name starts that asks for it.
pub const PREFIX: &str = "cut:";

pub struct Cut {
    share: f64,
    of: Arc<dyn Strategy + Send + Sync>,
}

impl Cut {
    pub fn new(share: f64, of: Arc<dyn Strategy + Send + Sync>) -> Cut {
        Cut { share, of }
    }
    /// `SHARE:NAME`, the name without its [`PREFIX`], as the share and the name.
    pub fn split(rest: &str) -> Result<(f64, &str), String> {
        let wrong = || format!("{PREFIX}{rest}: {PREFIX}SHARE:NAME, a share under 1");
        let (share, name) = rest.split_once(':').ok_or_else(wrong)?;
        Ok((share.parse().ok().filter(|x| (0.0..1.0).contains(x)).ok_or_else(wrong)?, name))
    }
}

impl Strategy for Cut {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        let mut all = ActionProbs::new();
        self.of.action_probs(public, hole, &mut all);
        // A move of just the share stays, as in the bot, whose chances go in steps of 2%: rounding must not decide.
        let floor = self.share * all.total() * (1.0 - 1e-6);
        let top = all.as_slice().iter().fold(0.0f64, |t, x| t.max(x.1));
        let stays = |x: &&(nlhe::Action, f64)| x.1 >= floor || x.1 >= top;
        let left: f64 = all.as_slice().iter().filter(stays).map(|x| x.1).sum();
        all.as_slice().iter().filter(stays).for_each(|x| out.push(x.0, x.1 / left));
    }
}
