//! The quick bot: the bot that an AI assistant made blind in two hours (`docs/research/runs/week_bot`), as a library. What it
//! is good for is asked in `docs/research/runs/quick_bot/README.md`. The sealed bot itself stays where it is, unchanged.
//!
//! - [`cards`], [`game`], [`river`]: its evaluator, table, situations and river solver, as they were.
//! - [`groups`]: its card groups, any number of them.
//! - [`train`]: its training, with switches ([`train::Recipe`]).
//! - [`brain`]: its play, for every hand at once.
//! - [`cut`]: its rule "no rare moves", for any other strategy.
//! - this file: the play as a [`lbr::Strategy`], by the name `quick:FILE?groups=GROUPS[&river=off][&clean=0.1]`.

pub mod brain;
pub mod cards;
pub mod cut;
pub mod game;
pub mod groups;
pub mod river;
pub mod train;
#[cfg(test)]
mod tests;

use std::cell::RefCell;
use std::rc::Rc;
use std::sync::atomic::{AtomicU64, Ordering};

use lbr::{combo_index, ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card};

use brain::{Brain, Every, Seen, Ways, BEST};
use game::{Act, BB, N, SB, STACK};

/// How a name starts that asks for this bot.
pub const PREFIX: &str = "quick:";

/// Situations a thread keeps. An attacker asks about the same one once a move and once a bet he weighs.
const KEPT: usize = 64;

/// A situation: the bot's number, the button, the moves, the board.
type Key = (u64, Vec<i32>);
type Slot = Option<(Key, Rc<Every>)>;
thread_local! {
    static LAST: RefCell<Vec<Slot>> = RefCell::default();
}

/// The bot as a strategy.
pub struct Quick {
    pub brain: Brain,
    pub ways: Ways,
    id: u64,
}

impl Quick {
    pub fn new(brain: Brain, ways: Ways) -> Quick {
        static MADE: AtomicU64 = AtomicU64::new(1);
        Quick { brain, ways, id: MADE.fetch_add(1, Ordering::Relaxed) }
    }

    /// `FILE?groups=GROUPS[&river=on|off][&clean=SHARE]`, the name without its [`PREFIX`].
    pub fn named(rest: &str) -> Result<Quick, String> {
        let form = || format!("{PREFIX}{rest}: {PREFIX}FILE?groups=GROUPS[&river=on|off][&clean=SHARE]");
        let (file, options) = rest.split_once('?').ok_or_else(form)?;
        let (mut groups, mut ways) = (None, BEST);
        for part in options.split('&') {
            match part.split_once('=') {
                Some(("groups", x)) => groups = Some(x),
                Some(("river", "on")) => ways.river = true,
                Some(("river", "off")) => ways.river = false,
                Some(("clean", x)) => ways.clean = x.parse().ok().filter(|x| (0.0..1.0).contains(x)).ok_or_else(form)?,
                _ => return Err(form()),
            }
        }
        Ok(Quick::new(Brain::load(groups.ok_or_else(form)?, file)?, ways))
    }

    /// What it does here with every hand.
    pub fn every(&self, public: &PublicState<'_>) -> Rc<Every> {
        let mut key = vec![public.button() as i32, public.street().index() as i32];
        key.extend(public.board().iter().map(|&c| c as i32));
        key.extend(public.history().iter().map(|m| match m.action {
            Action::Fold => -1,
            Action::Check | Action::Call => -2,
            Action::RaiseTo(x) => x as i32,
        }));
        let hash = key.iter().fold(self.id, |h, &x| (h ^ x as u64).wrapping_mul(0x9E37_79B9_7F4A_7C15).rotate_left(29));
        let at = (hash >> 20) as usize % KEPT;
        let key = (self.id, key);
        let kept = LAST.with_borrow_mut(|l| {
            l.resize_with(KEPT, || None);
            l[at].as_ref().filter(|x| x.0 == key).map(|x| Rc::clone(&x.1))
        });
        kept.unwrap_or_else(|| {
            let made = Rc::new(self.ask(public));
            LAST.with_borrow_mut(|l| l[at] = Some((key, Rc::clone(&made))));
            made
        })
    }

    fn ask(&self, public: &PublicState<'_>) -> Every {
        let stacks = public.starting_stacks();
        assert!(
            stacks.len() == N && stacks.iter().all(|&s| s as i32 == STACK) && (public.small_blind() as i32, public.big_blind() as i32, public.ante()) == (SB, BB, 0),
            "the quick bot is for six stacks of 100 big blinds, blinds of 50 and 100 and no ante"
        );
        let played: Vec<Act> = public.history().iter().map(|m| match m.action {
            Action::Fold => Act::Fold,
            Action::Check | Action::Call => Act::Call,
            Action::RaiseTo(x) => Act::To(x as i32),
        }).collect();
        self.brain.every(&Seen { stacks: [STACK; N], board: public.board(), played: &played }, self.ways)
    }
}

fn real(a: Act, public: &PublicState<'_>) -> Action {
    match a {
        Act::Fold => Action::Fold,
        Act::Call if public.legal_actions().check => Action::Check,
        Act::Call => Action::Call,
        Act::To(x) => Action::RaiseTo(x as u32),
    }
}

impl Strategy for Quick {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        let every = self.every(public);
        for (a, &p) in every.moves.iter().zip(&every.chances[combo_index(hole[0], hole[1])]) {
            if p > 0.0 {
                out.push(real(*a, public), p as f64);
            }
        }
    }

    fn action_prob_for_range(&self, public: &PublicState<'_>, action: Action, hands: &[[Card; 2]], out: &mut [f64]) {
        let every = self.every(public);
        match every.moves.iter().position(|a| real(*a, public) == action) {
            Some(k) => hands.iter().zip(out).for_each(|(h, slot)| *slot = every.chances[combo_index(h[0], h[1])][k] as f64),
            None => out.fill(0.0),
        }
    }
}
