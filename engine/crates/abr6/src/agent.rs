//! A trained ABR6 policy as an arena agent: at each decision it rebuilds what its seat sees
//! (`lbr6::visible_state`: the hidden cards made up, so none can be read), encodes it exactly
//! as the training environment does, and plays one of its grid's columns, drawn with the
//! policy's probabilities by [`View::pick`] (so a match repeats exactly) or, greedy, the most
//! likely one.

use std::sync::Arc;

use arena::{Agent, Player, View};
use lbr::PublicState;
use nlhe::Action;

use crate::features::{encode, TENSOR_LEN};
use crate::grid::Grid;
use crate::mlp::Mlp;
use crate::target::SharedTarget;

/// How the agent picks among its columns.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Pick {
    /// Draws with the policy's probabilities.
    Sample,
    /// The most likely column (the lowest on a tie).
    Greedy,
}

/// The agent. `target` answers the `menu` grid (its own menu at each decision); a size grid
/// never asks it.
pub fn agent(name: &str, policy: Arc<Mlp>, grid: Grid, target: SharedTarget, pick: Pick) -> Agent {
    Agent::new(name, move || {
        Box::new(Seat {
            policy: Arc::clone(&policy),
            grid: grid.clone(),
            target: Arc::clone(&target),
            pick,
            x: vec![0.0; TENSOR_LEN],
            opts: Vec::new(),
            probs: Vec::new(),
        })
    })
}

struct Seat {
    policy: Arc<Mlp>,
    grid: Grid,
    target: SharedTarget,
    pick: Pick,
    x: Vec<f32>,
    opts: Vec<Option<Action>>,
    probs: Vec<(Action, f64)>,
}

/// The column the policy plays at a decision: its probabilities over the columns, masked to
/// the legal ones.
pub fn column_probs(policy: &Mlp, x: &[f32], opts: &[Option<Action>]) -> Vec<f64> {
    let legal: Vec<bool> = opts.iter().map(Option::is_some).collect();
    policy.probs(x, &legal)
}

impl Player for Seat {
    fn act(&mut self, view: &View<'_>) -> Action {
        let state = lbr6::visible_state(view);
        let me = view.seat();
        self.grid.options(&state, &*self.target, &mut self.opts);
        encode(&PublicState::new(&state), me, view.hole(), &mut self.x);
        let p = column_probs(&self.policy, &self.x, &self.opts);
        let k = match self.pick {
            Pick::Sample => view.pick(&p),
            Pick::Greedy => {
                let mut best = 0;
                for (i, &v) in p.iter().enumerate() {
                    if v > p[best] {
                        best = i;
                    }
                }
                best
            }
        };
        self.probs.clear();
        if self.pick == Pick::Sample {
            for (o, &w) in self.opts.iter().zip(&p) {
                if let (Some(a), true) = (o, w > 0.0) {
                    self.probs.push((*a, w));
                }
            }
        }
        self.opts[k].expect("the policy gives masked columns no weight")
    }

    fn probabilities(&self) -> Option<&[(Action, f64)]> {
        (self.pick == Pick::Sample).then_some(self.probs.as_slice())
    }
}
