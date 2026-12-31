//! A strategy for each depth of the stacks: the one that was trained nearest to this hand's answers
//! (`docs/research/runs/stack_sizes/README.md`). For measurements; nothing plays it by itself.
//!
//! By name (`search::agents`): `depth:50+100+200@NAME|NAME|NAME`, a list of big blinds and as many agents that say their chances, in the same
//! order, for example `depth:50+100@blueprint:a.bps?tables=t|blueprint:b.bps?tables=t`. The agents may be searchers (`over:...@blueprint:...`).
//!
//! **The rule.** What counts is how much the player to act can lose or win here: its own stack at the start of the hand, or the deepest one among the others
//! who are still in, whichever is smaller ([`effective`]). The nearest depth of the list answers, by ratio: between 50 and 100 the border is 71. When
//! somebody folds, the depth can change in the middle of a hand; every agent reads the whole hand in its own way. Where everybody sat down with the same
//! stack, one of them answers from the first card to the last.
//!
//! **The same rule for a shelf of books** ([`crate::shelf`]), which may also hold books for tables of fewer players. The number of players who were dealt in
//! goes first: the book for as many, or else the one for the least number above it, or else the largest table's. Of those the nearest depth answers.
//! A [`council::File`] may be such a shelf, so that the council asks each hand's own book and keeps one set of notes.

use std::sync::atomic::{AtomicU64, Ordering::Relaxed};
use std::sync::Arc;

use arena::View;
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, Chips};

use crate::agents::visible_state;

pub const PREFIX: &str = "depth:";

/// The table that somebody practised at.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct Table {
    pub players: usize,
    /// Everybody's stack in big blinds.
    pub blinds: u32,
}

pub struct Depths<F: ?Sized = dyn Strategy + Send + Sync> {
    /// Where each practised, and who it is.
    files: Vec<(Table, Arc<F>)>,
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

impl<F: ?Sized> Depths<F> {
    /// By their big blinds alone: all of them practised with as many players.
    pub fn new(files: Vec<(u32, Arc<F>)>) -> Depths<F> {
        Depths::at_tables(files.into_iter().map(|(blinds, file)| (Table { players: 0, blinds }, file)).collect())
    }

    pub fn at_tables(files: Vec<(Table, Arc<F>)>) -> Depths<F> {
        assert!(!files.is_empty(), "at least one");
        let asked = files.iter().map(|_| AtomicU64::new(0)).collect();
        Depths { files, asked }
    }

    /// The same list with something else in each one's place, made of it.
    pub fn each<G>(&self, make: impl Fn(&Arc<F>) -> G) -> Depths<G> {
        self.take(|x| Arc::new(make(x)))
    }

    /// The same, where what comes in each one's place is there already.
    pub fn take<G: ?Sized>(&self, take: impl Fn(&Arc<F>) -> Arc<G>) -> Depths<G> {
        Depths::at_tables(self.files.iter().map(|x| (x.0, take(&x.1))).collect())
    }

    /// The first of the list.
    pub fn first(&self) -> &Arc<F> {
        &self.files[0].1
    }

    /// Whose place in the list answers for the player to act.
    pub fn which(&self, public: &PublicState<'_>) -> usize {
        if self.files.len() == 1 {
            return 0;
        }
        let dealt = public.num_players();
        // As many players, else the least number above, else the greatest there is.
        let away = |players: usize| if players >= dealt { (0, players - dealt) } else { (1, dealt - players) };
        let nearest = self.files.iter().map(|x| away(x.0.players)).min().expect("at least one");
        let blinds = effective(public) as f64 / public.big_blind() as f64;
        let off = |i: &usize| (blinds.max(1e-9) / self.files[*i].0.blinds as f64).ln().abs();
        (0..self.files.len()).filter(|&i| away(self.files[i].0.players) == nearest).min_by(|a, b| off(a).total_cmp(&off(b))).expect("at least one")
    }

    /// Who answers for the player to act.
    pub fn at(&self, public: &PublicState<'_>) -> &F {
        &*self.files[self.which(public)].1
    }

    /// The tables they practised at, in the order of the list.
    pub fn tables(&self) -> Vec<Table> {
        self.files.iter().map(|x| x.0).collect()
    }

    /// Hands' answers so far, by the place in the list.
    pub fn counts(&self) -> Vec<u64> {
        self.asked.iter().map(|x| x.load(Relaxed)).collect()
    }
}

impl<F: Strategy + Send + Sync + ?Sized> Strategy for Depths<F> {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        let i = self.which(public);
        self.asked[i].fetch_add(1, Relaxed);
        self.files[i].1.action_probs(public, hole, out)
    }

    fn action_prob_for_range(&self, public: &PublicState<'_>, action: Action, hands: &[[Card; 2]], out: &mut [f64]) {
        self.at(public).action_prob_for_range(public, action, hands, out)
    }
}

/// So the council ([`council::agent::Council`]) can stand on it. It never knows that there are several: what our file would do at a spot is a question to
/// the book of that spot, whoever is to act there, and the notes are the council's own.
impl council::File for Depths<dyn council::File> {
    fn chances(&self, public: &PublicState<'_>, hand: [Card; 2], out: &mut ActionProbs) {
        self.at(public).chances(public, hand, out)
    }

    fn chances_of_each(&self, public: &PublicState<'_>, hands: &[[Card; 2]], out: &mut ActionProbs, each: &mut dyn FnMut(usize, &ActionProbs)) {
        self.at(public).chances_of_each(public, hands, out, each)
    }

    fn draw(&self, view: &View<'_>, probs: &ActionProbs) -> Action {
        self.at(&PublicState::new(&visible_state(view))).draw(view, probs)
    }

    fn has_gaps(&self) -> bool {
        self.files.iter().any(|x| x.1.has_gaps())
    }

    fn unstored(&self, public: &PublicState<'_>, hands: &[[Card; 2]], out: &mut [bool]) {
        self.at(public).unstored(public, hands, out)
    }

    fn is_lost(&self, public: &PublicState<'_>) -> bool {
        self.at(public).is_lost(public)
    }
}

#[cfg(test)]
mod tests {
    use lbr::chumps::{AlwaysCall, CallOrRaise};
    use nlhe::{Config, State};

    use super::*;

    fn at(stacks: [Chips; 6], moves: &[Action]) -> State {
        let mut state = State::from_seed(&Config::new(&stacks, 50, 100, 0, 0).unwrap(), 1);
        moves.iter().for_each(|&a| state.apply(a).unwrap());
        state
    }

    fn three() -> Depths {
        Depths::new(vec![(50, Arc::new(CallOrRaise)), (100, Arc::new(AlwaysCall)), (200, Arc::new(CallOrRaise))])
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

    /// The number of players goes before the depth: as many, or the next larger table, or the largest there is.
    #[test]
    fn the_book_for_as_many_players_answers() {
        let book = |players, blinds| (Table { players, blinds }, Arc::new(AlwaysCall) as Arc<dyn Strategy + Send + Sync>);
        let shelf = Depths::at_tables(vec![book(6, 50), book(6, 100), book(6, 200), book(2, 100), book(4, 100)]);
        let which = |players: usize, stack| {
            let state = State::from_seed(&Config::new(&vec![stack; players], 50, 100, 0, 0).unwrap(), 1);
            shelf.which(&PublicState::new(&state))
        };
        assert_eq!([6, 5, 4, 3, 2].map(|players| which(players, 10_000)), [1, 1, 4, 4, 3]);
        // Heads-up with 50 blinds the only book for two answers, not the one for six with 50.
        assert_eq!([6, 5, 4, 3, 2].map(|players| which(players, 5_000)), [0, 0, 4, 4, 3]);
        let few = Depths::at_tables(vec![book(2, 100), book(4, 100)]);
        assert_eq!(few.which(&PublicState::new(&at([10_000; 6], &[]))), 1);
        assert_eq!(few.tables(), [Table { players: 2, blinds: 100 }, Table { players: 4, blinds: 100 }]);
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
