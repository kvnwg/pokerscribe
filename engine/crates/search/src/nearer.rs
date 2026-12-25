//! Two of our files at one table: the one whose menu is nearer to this hand's real bets answers
//! (`docs/research/runs/next_tree/PLAN.md`). For measurements; nothing plays it by itself.
//!
//! By name (`search::agents`): `nearer:FIRST|SECOND`, two table strategy files as `blueprint:` opens them, for example
//! `nearer:blueprint:a.bps?tables=t|blueprint:b.bps?tables=t`.
//!
//! **The rule.** At each decision every bet and raise of the hand so far counts, everybody's and our own: how far it is from the
//! nearest one the file's menu offers at the real situation before it, as the logarithm of what the two add to a call, divided. A
//! file whose tree can't follow the hand any more loses to one that can. The file with the smaller sum answers, the first one if
//! they are level. So the file can change in the middle of a hand, and both read the whole hand in their own way.

use std::sync::atomic::{AtomicU64, Ordering::Relaxed};
use std::sync::Arc;

use abstract_game::Offers;
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, Chips, State};

use crate::agents::Table;
use crate::real::{config, rebuild};

pub const PREFIX: &str = "nearer:";

/// A bet this many times too large or too small, or more, is as wrong as it gets. So is one where the menu has none.
const WORST: f64 = 8.0;

/// One of the two.
pub struct File {
    pub strategy: Arc<dyn Strategy + Send + Sync>,
    pub menus: Arc<dyn Offers + Send + Sync>,
    /// The file itself, to ask whether its tree can follow a hand.
    pub table: Option<Table>,
}

pub struct Nearer {
    files: [File; 2],
    asked: [AtomicU64; 2],
}

/// How far a bet to `to` in `state` is from the nearest one of `menus`, as a logarithm: 0 for one it has.
fn off(state: &State, menus: &dyn Offers, to: Chips, known: &mut Vec<Action>) -> f64 {
    known.clear();
    menus.offer(state, known);
    let more = |to: Chips| to.saturating_sub(state.max_bet()).max(1) as f64;
    let each = known.iter().filter_map(|a| match a {
        Action::RaiseTo(x) => Some((more(to) / more(*x)).ln().abs()),
        _ => None,
    });
    each.fold(WORST.ln(), f64::min)
}

impl Nearer {
    pub fn new(files: [File; 2]) -> Nearer {
        Nearer { files, asked: Default::default() }
    }

    /// How far this hand's bets are from each file's.
    pub fn errors(&self, public: &PublicState<'_>) -> [f64; 2] {
        let mut out = [0.0; 2];
        let raise = |a: Action| matches!(a, Action::RaiseTo(_));
        let Some(last) = public.history().iter().rposition(|m| raise(m.action)) else { return out };
        let mut state = rebuild(&config(public), &[], public.board());
        let mut known = Vec::new();
        for (i, m) in public.history()[..=last].iter().enumerate() {
            if let Action::RaiseTo(to) = m.action {
                for (sum, file) in out.iter_mut().zip(&self.files) {
                    *sum += off(&state, &*file.menus, to, &mut known);
                }
            }
            if i < last {
                state.apply(m.action).expect("it was played");
            }
        }
        out
    }

    /// Which file answers for the player to act: 0 the first, 1 the second.
    pub fn which(&self, public: &PublicState<'_>) -> usize {
        let [a, b] = self.errors(public);
        // Level but for rounding: the first. Without a bet there is nothing to ask.
        let near = usize::from(b < a - 1e-9);
        let follows = |i: usize| self.files[i].table.as_ref().is_none_or(|t| t.decision_point(public).is_some());
        if !follows(near) && follows(1 - near) {
            1 - near
        } else {
            near
        }
    }

    /// Hands' answers so far, and how many of them the second file gave.
    pub fn counts(&self) -> [u64; 2] {
        [0, 1].map(|i| self.asked[i].load(Relaxed))
    }
}

impl Strategy for Nearer {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        let i = self.which(public);
        self.asked[0].fetch_add(1, Relaxed);
        self.asked[1].fetch_add(i as u64, Relaxed);
        self.files[i].strategy.action_probs(public, hole, out)
    }

    fn action_prob_for_range(&self, public: &PublicState<'_>, action: Action, hands: &[[Card; 2]], out: &mut [f64]) {
        self.files[self.which(public)].strategy.action_prob_for_range(public, action, hands, out)
    }
}

#[cfg(test)]
mod tests {
    use abstract_game::{parse_table_menus, TableMenus};
    use lbr::chumps::{CallOrRaise, UniformRandom};
    use nlhe::Config;

    use super::*;
    use Action::{Call, Check, Fold, RaiseTo};

    fn after(moves: &[Action]) -> State {
        let config = Config::new(&[10_000; 6], 50, 100, 0, 0).unwrap();
        let mut state = State::from_seed(&config, 1);
        moves.iter().for_each(|&a| state.apply(a).unwrap());
        state
    }

    /// Today's menu, and one that opens to 4 and bets half the pot and the pot on a flop of two.
    fn two() -> Nearer {
        let second = parse_table_menus("pre_hu=4x+1.5l,a/3x,a/2.25x,a/a pre_mw=4x+1.5l,a/3x,a/2.25x,a/a flop_hu=0.5,1,a/a limp=merged").unwrap();
        let file = |strategy: Arc<dyn Strategy + Send + Sync>, menus: TableMenus| File { strategy, menus: Arc::new(menus), table: None };
        Nearer::new([
            file(Arc::new(CallOrRaise), TableMenus::by_name("six-mwi").unwrap()),
            file(Arc::new(UniformRandom::Kinds), second),
        ])
    }

    #[test]
    fn the_file_that_knows_the_hands_bets_answers() {
        let n = two();
        let who = |line: &[Action]| n.which(&PublicState::new(&after(line)));
        // Nothing bet yet, a limp, and all in, which both know: the first.
        for line in [&[][..], &[Call], &[RaiseTo(10_000)]] {
            assert_eq!(who(line), 0, "{line:?}");
        }
        for (to, second) in [(200, 0), (250, 0), (300, 0), (350, 1), (400, 1), (600, 1)] {
            assert_eq!(who(&[RaiseTo(to)]), second, "{to}");
        }
        // An open to 2.5: the second is off by ln 2 = 0.69. The pot on the flop counts only ln(1/0.75) = 0.29 against the first, so
        // the first stays. An open to 3.5: 0.51 against 0.18, the second; then a third of the pot, 0.51 against 0.18 + ln(0.5/0.33)
        // = 0.60: the first again. The pot there: 0.80 against 0.18.
        for (open, bet, second) in [(250, None, 0), (250, Some(550), 0), (350, None, 1), (350, Some(248), 0), (350, Some(750), 1)] {
            let mut line = vec![RaiseTo(open), Fold, Fold, Fold, Fold, Call];
            line.extend(bet.into_iter().flat_map(|to| [Check, RaiseTo(to)]));
            assert_eq!(who(&line), second, "{open}, then {bet:?}");
        }
    }

    #[test]
    fn errors_add_up_over_the_hand_and_our_own_bets_count() {
        let n = two();
        let errors = |line: &[Action]| n.errors(&PublicState::new(&after(line)));
        let close = |a: f64, b: f64| assert!((a - b).abs() < 1e-9, "{a} {b}");
        // An open to 3.5 adds 2.5 to a call: 1.5 and 3 are the menus'.
        let [a, b] = errors(&[RaiseTo(350)]);
        close(a, (2.5f64 / 1.5).ln());
        close(b, (3.0f64 / 2.5).ln());
        // Both know a re-raise to three times it.
        let [c, d] = errors(&[RaiseTo(350), RaiseTo(1050)]);
        close(a, c);
        close(b, d);
        // Four raises: both have only all in left, 9,000 more than the last where 600 were added.
        let [c, _] = errors(&[RaiseTo(250), RaiseTo(750), RaiseTo(1688), RaiseTo(2700)]);
        close(c, WORST.ln());
    }

    #[test]
    fn it_answers_as_the_file_it_picks() {
        let n = two();
        for (line, i) in [(vec![RaiseTo(250)], 0), (vec![RaiseTo(400)], 1)] {
            let state = after(&line);
            let (public, mut mine, mut its) = (PublicState::new(&state), ActionProbs::new(), ActionProbs::new());
            n.action_probs(&public, [0, 5], &mut mine);
            n.files[i].strategy.action_probs(&public, [0, 5], &mut its);
            assert_eq!(mine.as_slice(), its.as_slice());
            for &(a, p) in its.as_slice() {
                let mut out = [0.0; 1];
                n.action_prob_for_range(&public, a, &[[0, 5]], &mut out);
                assert!((out[0] - p).abs() < 1e-12);
            }
        }
        assert_eq!(n.counts(), [2, 1]);
    }
}
