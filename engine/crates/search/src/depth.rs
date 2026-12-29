//! A strategy for each depth of the stacks: the one that was trained nearest to this hand's answers
//! (`docs/research/runs/stack_sizes/README.md`). For measurements; nothing plays it by itself.
//!
//! By name (`search::agents`): `depth:50+100+200@NAME|NAME|NAME`, a list of big blinds and as many agents that say their chances, in the same
//! order, for example `depth:50+100@blueprint:a.bps?tables=t|blueprint:b.bps?tables=t`. The agents may be searchers (`over:...@blueprint:...`).
//!
//! **The rule.** What counts is how much the player to act can lose or win here: its own stack at the start of the hand, or the deepest one among the others
//! who are still in, whichever is smaller ([`effective`]). The nearest depth of the list answers, by ratio: between 50 and 100 the border is 71. When
//! somebody folds, the depth can change in the middle of a hand; every agent reads the whole hand in its own way.

use std::sync::atomic::{AtomicU64, Ordering::Relaxed};
use std::sync::Arc;

use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, Chips};

pub const PREFIX: &str = "depth:";

pub struct Depths {
    /// Big blinds, from the shallowest on, and who answers there.
    files: Vec<(u32, Arc<dyn Strategy + Send + Sync>)>,
    asked: Vec<AtomicU64>,
}

/// The chips that the player to act plays for: its stack at the start of the hand, or the deepest one of the others still in if that is less.
pub fn effective(public: &PublicState<'_>) -> Chips {
    let Some(us) = public.current_player() else { return 0 };
    let stacks = public.starting_stacks();
    let others = (0..stacks.len()).filter(|&s| s != us && !public.is_folded(s)).map(|s| stacks[s]);
    others.max().unwrap_or(0).min(stacks[us])
}

/// `50+100@A|B` without its prefix: the depths and the names.
pub fn split(rest: &str) -> Result<Vec<(u32, &str)>, String> {
    let bad = || "depth:50+100+200@NAME|NAME|NAME, as many names as depths, the shallowest first".to_string();
    let (depths, names) = rest.split_once('@').ok_or_else(bad)?;
    let depths = depths.split('+').map(|d| d.parse::<u32>().ok().filter(|&d| d > 0).ok_or_else(bad)).collect::<Result<Vec<_>, _>>()?;
    let names: Vec<&str> = names.split('|').collect();
    if names.len() != depths.len() || depths.windows(2).any(|d| d[0] >= d[1]) {
        return Err(bad());
    }
    Ok(depths.into_iter().zip(names).collect())
}

impl Depths {
    pub fn new(files: Vec<(u32, Arc<dyn Strategy + Send + Sync>)>) -> Depths {
        let asked = files.iter().map(|_| AtomicU64::new(0)).collect();
        Depths { files, asked }
    }

    /// Whose place in the list answers for the player to act.
    pub fn which(&self, public: &PublicState<'_>) -> usize {
        let blinds = effective(public) as f64 / public.big_blind() as f64;
        let off = |i: &usize| (blinds.max(1e-9) / self.files[*i].0 as f64).ln().abs();
        (0..self.files.len()).min_by(|a, b| off(a).total_cmp(&off(b))).expect("at least one")
    }

    /// Hands' answers so far, by the place in the list.
    pub fn counts(&self) -> Vec<u64> {
        self.asked.iter().map(|x| x.load(Relaxed)).collect()
    }
}

impl Strategy for Depths {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        let i = self.which(public);
        self.asked[i].fetch_add(1, Relaxed);
        self.files[i].1.action_probs(public, hole, out)
    }

    fn action_prob_for_range(&self, public: &PublicState<'_>, action: Action, hands: &[[Card; 2]], out: &mut [f64]) {
        self.files[self.which(public)].1.action_prob_for_range(public, action, hands, out)
    }
}

#[cfg(test)]
mod tests {
    use lbr::chumps::{CallOrRaise, UniformRandom};
    use nlhe::{Config, State};

    use super::*;

    fn at(stacks: [Chips; 6], moves: &[Action]) -> State {
        let mut state = State::from_seed(&Config::new(&stacks, 50, 100, 0, 0).unwrap(), 1);
        moves.iter().for_each(|&a| state.apply(a).unwrap());
        state
    }

    fn three() -> Depths {
        Depths::new(vec![(50, Arc::new(CallOrRaise)), (100, Arc::new(UniformRandom)), (200, Arc::new(CallOrRaise))])
    }

    /// The deepest of the others who are still in decides, never more than one's own stack, and the border between two depths is by ratio.
    #[test]
    fn the_nearest_depth_answers() {
        let which = |stacks, moves: &[Action]| three().which(&PublicState::new(&at(stacks, moves)));
        assert_eq!([2_000, 7_000, 7_200, 10_000, 14_000, 14_300, 30_000].map(|s| which([s; 6], &[])), [0, 0, 1, 1, 1, 2, 2]);
        // Seat 3 acts first: its own 50 count, whoever else has 200.
        assert_eq!(which([20_000, 20_000, 20_000, 5_000, 20_000, 20_000], &[]), 0);
        // It has 200, and once the only other one with 200 has folded, 50 are left to play for.
        let deep = [5_000, 20_000, 5_000, 20_000, 5_000, 5_000];
        assert_eq!(which(deep, &[]), 2);
        let (fold, call) = (Action::Fold, Action::Call);
        assert_eq!(effective(&PublicState::new(&at(deep, &[Action::RaiseTo(300), fold, fold, call, fold, Action::RaiseTo(900)]))), 5_000);
    }

    #[test]
    fn it_answers_as_the_one_it_asks() {
        let state = at([5_000; 6], &[]);
        let (public, d) = (PublicState::new(&state), three());
        let (mut a, mut b) = (ActionProbs::new(), ActionProbs::new());
        d.action_probs(&public, [0, 1], &mut a);
        CallOrRaise.action_probs(&public, [0, 1], &mut b);
        assert_eq!((a.as_slice(), d.counts()), (b.as_slice(), vec![1, 0, 0]));
        let (mut x, mut y) = ([0.0], [0.0]);
        d.action_prob_for_range(&public, a.as_slice()[0].0, &[[0, 1]], &mut x);
        CallOrRaise.action_prob_for_range(&public, a.as_slice()[0].0, &[[0, 1]], &mut y);
        assert_eq!(x, y);
    }

    #[test]
    fn a_name_has_as_many_agents_as_depths() {
        assert_eq!(split("50+100@a?b=1&c=2|over:x@y").unwrap(), [(50, "a?b=1&c=2"), (100, "over:x@y")]);
        assert!(["50@a|b", "50+100@a", "100+50@a|b", "x@a", "50", "0@a"].iter().all(|x| split(x).is_err()));
    }
}
