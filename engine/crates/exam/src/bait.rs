//! Somebody who knows of our one-blind question ([`search::ask`]) and wants to be paid for it: he folds to the first few on purpose, so that we take him for a player with
//! a book, and raises every one after that (`docs/research/runs/council/alone/one_blind/README.md`).

use arena::{Player, View};
use nlhe::{Action, Card, Street};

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

/// The share of all hands that `view`'s own beats on the board as it lies, a tie for half.
fn beats(view: &View<'_>) -> f64 {
    let value = |hand: [Card; 2]| hand.iter().chain(view.board()).fold(eval::Hand::new(), |h, &c| h.add(eval::Card::from_index(c).expect("a card"))).eval().value();
    let (own, mine) = (view.hole(), value(view.hole()));
    let free: Vec<Card> = (0..52).filter(|c| !own.contains(c) && !view.board().contains(c)).collect();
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

/// Whether somebody has just bet one blind, first on the turn or the river, into a pot of at least seven.
pub fn is_asked(view: &View<'_>) -> bool {
    let blind = view.big_blind();
    let raises = view.history().iter().filter(|m| m.street == view.street() && matches!(m.action, Action::RaiseTo(_))).count();
    matches!(view.street(), Street::Turn | Street::River) && raises == 1 && view.max_bet() == blind && view.to_call() == blind && view.pot() >= 8 * blind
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
            if self.under < 1.0 && beats(view) > self.under {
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
