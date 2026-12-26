//! `cut:SHARE:SPEC`: the strategy SPEC names without its rare moves, as a play-time switch.
//!
//! It is the exam's known bad file `cut` (`blueprint::PostProcess::Threshold`), made from what a file says at the table instead of from the
//! file itself, so a file that doesn't fit into memory twice can be cut too. It thinks about nothing, wins small sums from those who don't look
//! for its holes, and BR6, which trains against it, finds them. The exam of a bot that thinks seats it beside the bot, as if it were a thinker
//! (`docs/research/runs/exam/thinker/PLAN.md`, `exam::forks`).

use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::Card;

use crate::player::Shared;

/// The prefix of the names.
pub const PREFIX: &str = "cut:";

/// Every move under the share `under` is dropped, the others share its part, and the likeliest stays if none is left.
pub struct Cut {
    pub file: Shared,
    pub under: f64,
}

impl Cut {
    /// The two halves of what follows [`PREFIX`]: the share and the inner name.
    pub fn split(rest: &str) -> Result<(f64, &str), String> {
        let (share, inner) = rest.split_once(':').ok_or("cut:SHARE:SPEC, a share between 0 and 1")?;
        let share: f64 = share.parse().map_err(|_| format!("cut:{share}: not a number"))?;
        if share > 0.0 && share < 1.0 { Ok((share, inner)) } else { Err(format!("a share is between 0 and 1, not {share}")) }
    }
}

impl Strategy for Cut {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        let mut file = ActionProbs::new();
        self.file.action_probs(public, hole, &mut file);
        let most = file.as_slice().iter().map(|x| file.prob(x.0)).fold(0.0, f64::max);
        // A move of just the share stays. Chances come in short numbers, so a whole is 1 to seven digits: rounding must not decide.
        let least = most.min(self.under * file.total() * (1.0 - 1e-6));
        let kept = || file.as_slice().iter().filter(|x| file.prob(x.0) >= least);
        let left: f64 = kept().map(|x| x.1).sum();
        kept().for_each(|&(action, p)| out.push(action, p / left));
    }
}
