//! Somebody who knows of our one-blind question ([`search::ask`]) and wants to be paid for it: he folds to the first few on purpose, so that we take him for a player with
//! a book, and raises every one after that (`docs/research/runs/council/alone/one_blind/README.md`).

use std::sync::Arc;

use arena::{Player, View};
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, Chips, Move, State, Street};

use crate::forks::Shared;
use crate::tables::OTHERS;

/// What he does with a question once he has folded to enough of them.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum After {
    /// A raise by the pot.
    Pot,
    /// The least raise there is.
    Least,
    /// What he always does.
    Himself,
}

/// Anybody with this plan. Everything else he does as always, with the same dice.
pub struct Bait {
    pub who: Box<dyn Player>,
    pub folds: u32,
    /// He folds only hands that beat no more than this share of all hands on the board, so that it costs him little. 1: any hand.
    pub under: f64,
    pub after: After,
    /// How often he has folded this evening.
    pub done: u32,
}

impl Bait {
    /// `FOLDS[<SHARE]:pot|least|himself:NAME`, with the name still to be opened: how many folds, of which hands, and what then.
    pub fn named(text: &str) -> Result<(u32, f64, After, &str), String> {
        let bad = || format!("bait:N:{text}: bait:N:FOLDS[<SHARE]:pot|least|himself:NAME");
        let [folds, after, name] = text.splitn(3, ':').collect::<Vec<_>>()[..] else { return Err(bad()) };
        let (folds, under) = folds.split_once('<').unwrap_or((folds, "1"));
        let after = match after {
            "pot" => After::Pot,
            "least" => After::Least,
            "himself" => After::Himself,
            _ => return Err(bad()),
        };
        Ok((folds.parse().map_err(|_| bad())?, under.parse().map_err(|_| bad())?, after, name))
    }
}

/// The share of all hands that `own` beats on the board as it lies, a tie for half.
fn beats(own: [Card; 2], board: &[Card]) -> f64 {
    let value = |hand: [Card; 2]| hand.iter().chain(board).fold(eval::Hand::new(), |h, &c| h.add(eval::Card::from_index(c).expect("a card"))).eval().value();
    let mine = value(own);
    let free: Vec<Card> = (0..52).filter(|c| !own.contains(c) && !board.contains(c)).collect();
    let (mut won, mut all) = (0.0, 0.0);
    for (i, &a) in free.iter().enumerate() {
        for &b in &free[..i] {
            let his = value([a, b]);
            won += if mine > his { 1.0 } else if mine == his { 0.5 } else { 0.0 };
            all += 1.0;
        }
    }
    won / all
}

/// Whether somebody has just bet one blind, first on the turn or the river, into a pot of at least seven. His last chips are no question.
pub fn is_asked(view: &View<'_>) -> bool {
    a_question(view.street(), view.history(), view.max_bet(), view.to_call(), view.pot(), view.big_blind(), |s| view.is_all_in(s))
}

fn a_question(street: Street, history: &[Move], max_bet: Chips, to_call: Chips, pot: Chips, blind: Chips, all_in: impl Fn(usize) -> bool) -> bool {
    if !matches!(street, Street::Turn | Street::River) || max_bet != blind || to_call != blind || pot < 8 * blind {
        return false;
    }
    let mut bets = history.iter().filter(|m| m.street == street && matches!(m.action, Action::RaiseTo(_)));
    bets.next().is_some_and(|m| !all_in(m.seat as usize)) && bets.next().is_none()
}

/// The same for whoever is to move, and what he has to call.
fn asks(public: &PublicState<'_>) -> Option<Chips> {
    let to_call = public.max_bet() - public.bets()[public.current_player()?];
    a_question(public.street(), public.history(), public.max_bet(), to_call, public.pot(), public.big_blind(), |s| public.is_all_in(s)).then_some(to_call)
}

/// [`Bait`] as a strategy, who says his chances for every hand: as he plays while he still folds, or from then on.
struct Phase {
    who: Shared,
    folds: bool,
    under: f64,
    after: After,
}

impl Strategy for Phase {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        let Some(to_call) = asks(public) else { return self.who.action_probs(public, hole, out) };
        if self.folds && (self.under >= 1.0 || beats(hole, public.board()) <= self.under) {
            return out.push(Action::Fold, 1.0);
        }
        // As [`View::raise_pot`] and [`View::raise_to`] have it.
        let least = match self.after {
            After::Pot => public.max_bet() + public.pot() + to_call,
            After::Least | After::Himself => 0,
        };
        match public.legal_actions().raise {
            Some(raise) if !self.folds && self.after != After::Himself => out.push(Action::RaiseTo(least.clamp(raise.min_to, raise.max_to)), 1.0),
            _ => self.who.action_probs(public, hole, out),
        }
    }

    fn action_prob_for_range(&self, public: &PublicState<'_>, action: Action, hands: &[[Card; 2]], out: &mut [f64]) {
        if asks(public).is_none() {
            return self.who.action_prob_for_range(public, action, hands, out);
        }
        let mut probs = ActionProbs::new();
        for (hand, slot) in hands.iter().zip(out) {
            probs.clear();
            self.action_probs(public, *hand, &mut probs);
            *slot = probs.prob(action);
        }
    }
}

/// Five copies of a strategy, some of whom are [`Bait`]s (`exam::forks::Five::Baits`).
pub struct Baits {
    who: Shared,
    many: usize,
    folds: u32,
    first: Shared,
    then: Shared,
}

impl Baits {
    pub fn new(who: Shared, many: usize, folds: u32, under: f64, after: After) -> Baits {
        let phase = |folds| Arc::new(Phase { who: Arc::clone(&who), folds, under, after }) as Shared;
        Baits { many, folds, first: phase(true), then: phase(false), who }
    }

    /// Who sits in this chair of the five at this table number, once he has folded so often there. They move on by a chair from one number to the next.
    pub fn at(&self, chair: usize, number: u64, folded: u32) -> &Shared {
        match () {
            _ if (chair as u64 + number) % OTHERS as u64 >= self.many as u64 => &self.who,
            _ if folded < self.folds => &self.first,
            _ => &self.then,
        }
    }
}

/// Which seats have folded to a question in a hand that went from `start` to `end`.
pub fn folded(start: &State, end: &State) -> Vec<usize> {
    let mut state = start.clone();
    let mut out = vec![];
    for m in &end.history()[start.history().len()..] {
        if m.action == Action::Fold && asks(&PublicState::new(&state)).is_some() {
            out.push(m.seat as usize);
        }
        state.apply(m.action).expect("it was played");
    }
    out
}

impl Player for Bait {
    fn begin_session(&mut self, session: u64) {
        self.done = 0;
        self.who.begin_session(session)
    }
    fn begin_hand(&mut self, view: &View<'_>) {
        self.who.begin_hand(view)
    }
    fn act(&mut self, view: &View<'_>) -> Action {
        // He is asked either way, so his dice stay the same.
        let himself = self.who.act(view);
        if !is_asked(view) {
            return himself;
        }
        if self.done < self.folds {
            if self.under < 1.0 && beats(view.hole(), view.board()) > self.under {
                return himself;
            }
            self.done += 1;
            return Action::Fold;
        }
        match self.after {
            After::Himself => himself,
            _ if view.legal().raise.is_none() => himself,
            After::Pot => view.raise_pot(1.0),
            After::Least => view.raise_to(0),
        }
    }
    fn end_hand(&mut self, view: &View<'_>) {
        self.who.end_hand(view)
    }
}
