//! Tricks that anybody can play against our file without knowing it: the player plays as the file, but for one habit ("bet one big blind whenever you would
//! check"). Seated among five copies of the file, his forks ([`crate::forks`]) say what the habit wins.
//!
//! Rules, joined by `+`:
//!
//! - `bet=SIZE`: after the flop, where nobody has bet, he bets SIZE wherever the file would check. `donk=SIZE`: only into the player who bet or raised last
//!   on the street before, who acts after him.
//! - `big=SIZE`: after the flop, wherever the file would make the first bet, he makes it SIZE.
//! - `raise=SIZE`: after the flop, he raises by SIZE wherever the file would fold, once a street.
//! - `open=N`: the first raise before the flop is to N big blinds. `three=X`: a later raise before the flop is to X times the bet.
//! - `limp`: he calls where the file would raise first. `limp=X`: and raises everybody who then raises to X times his bet.
//!
//! - `on=WHEN~WHAT`: a habit written by machine, which takes the place of whatever the file would do there ([`crate::habits`]).
//!
//! The first rule that says something decides.
//!
//! SIZE: `1bb` (one big blind, only where nobody has bet), `min` (the least there is), or a share of the pot after a call.

use std::path::Path;
use std::sync::Arc;

use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, Chips, State, Street};
use search::quality::rest::Moves;
use search::real::{config, rebuild};

use crate::forks::Shared;
use crate::habits::{Habit, Strength, CLASSES};
use crate::holes::{AtOnce, Size};

#[derive(Clone, Copy, Debug, PartialEq)]
pub enum Rule {
    Bet(Size),
    Donk(Size),
    Big(Size),
    Raise(Size),
    Open(f64),
    Three(f64),
    Limp(Option<f64>),
    On(Habit),
}

pub struct Trick {
    pub file: Shared,
    pub rules: Vec<Rule>,
    /// For the habits that look at the hand.
    pub strength: Option<Arc<Strength>>,
}

/// A size by its name: `1bb`, `min`, `2.5`, `1/3`.
pub fn size(x: &str) -> Result<Size, String> {
    let one = |x: &str| x.parse::<f64>().map_err(|_| format!("{x}: not a size"));
    match x.strip_suffix("bb") {
        Some(n) => one(n).map(Size::Blinds),
        None if x == "min" => Ok(Size::Least),
        None => x.split_once('/').map_or_else(|| one(x), |(a, b)| Ok(one(a)? / one(b)?)).map(Size::Pot),
    }
}

pub fn rules(text: &str) -> Result<Vec<Rule>, String> {
    let number = |x: &str| x.parse::<f64>().map_err(|_| format!("{x}: not a number"));
    text.split('+')
        .map(|rule| match rule.split_once('=') {
            Some(("bet", x)) => size(x).map(Rule::Bet),
            Some(("donk", x)) => size(x).map(Rule::Donk),
            Some(("big", x)) => size(x).map(Rule::Big),
            Some(("raise", x)) => size(x).map(Rule::Raise),
            Some(("open", x)) => number(x).map(Rule::Open),
            Some(("three", x)) => number(x).map(Rule::Three),
            Some(("limp", x)) => number(x).map(|x| Rule::Limp(Some(x))),
            Some(("on", x)) => Habit::parse(x).map(Rule::On),
            None if rule == "limp" => Ok(Rule::Limp(None)),
            _ => Err(format!("{rule}: bet=, donk=, big=, raise=, open=, three=, on=, limp or limp=")),
        })
        .collect()
}

/// A raise to so much, as near to it as the rules allow.
fn to(state: &State, chips: f64) -> Option<Action> {
    let legal = state.legal_actions().raise?;
    Some(Action::RaiseTo((chips.round() as Chips).clamp(legal.min_to, legal.max_to)))
}

/// What he does here instead of the file's move, with a hand of this class ([`Strength::class`]).
fn instead(rules: &[Rule], state: &State, action: Action, class: usize) -> Action {
    let (street, seat) = (state.street(), state.current_player().expect("he acts"));
    let raises = |s: Street| state.history().iter().filter(move |m| m.street == s && matches!(m.action, Action::RaiseTo(_)));
    let (bet, his) = (raises(street).last(), raises(street).any(|m| m.seat as usize == seat));
    let first = matches!(action, Action::RaiseTo(_)) && bet.is_none();
    for rule in rules {
        let new = match *rule {
            Rule::Bet(size) if street != Street::Preflop && action == Action::Check && bet.is_none() => size.at(state),
            Rule::Donk(size) if street != Street::Preflop && action == Action::Check && bet.is_none() => {
                let before = [Street::Preflop, Street::Flop, Street::Turn, Street::River][street as usize - 1];
                // He is in the hand, has chips and hasn't acted on this street yet.
                let after = |s: usize| s != seat && !state.is_folded(s) && !state.is_all_in(s) && !state.history().iter().any(|m| m.street == street && m.seat as usize == s);
                raises(before).last().filter(|m| after(m.seat as usize)).and_then(|_| size.at(state))
            }
            Rule::Big(size) if street != Street::Preflop && first => size.at(state),
            Rule::Raise(size) if street != Street::Preflop && action == Action::Fold && !his => size.at(state),
            Rule::Open(n) if street == Street::Preflop && first => to(state, n * state.big_blind() as f64),
            Rule::Three(x) if street == Street::Preflop && matches!(action, Action::RaiseTo(_)) && bet.is_some() => to(state, x * state.max_bet() as f64),
            Rule::Limp(_) if street == Street::Preflop && first => Some(if state.max_bet() == state.bets()[seat] { Action::Check } else { Action::Call }),
            Rule::Limp(Some(x)) if street == Street::Preflop && bet.is_some() && !his => {
                let limped = state.history().iter().take_while(|m| !matches!(m.action, Action::RaiseTo(_))).any(|m| m.seat as usize == seat && m.action == Action::Call);
                limped.then(|| to(state, x * state.max_bet() as f64)).flatten()
            }
            Rule::On(habit) => habit.move_here(&PublicState::new(state)).filter(|x| x.1.is_none_or(|c| c == class)).map(|x| x.0),
            _ => None,
        };
        if let Some(new) = new {
            return new;
        }
    }
    action
}

impl Trick {
    /// `RULES:NAME`, with `open` to read NAME. A habit that looks at the hand does so by the card groups of NAME (its `tables=`).
    pub fn named(text: &str, open: impl Fn(&str) -> Result<Shared, String>) -> Result<Trick, String> {
        let (all, name) = text.split_once(':').ok_or("trick:RULES:NAME")?;
        let rules = rules(all)?;
        let strength = if looks(&rules) {
            let dir = name.split_once("tables=").map(|x| x.1.split(['&', '|', ',']).next().unwrap_or("")).ok_or(format!("{name}: no tables=, and a habit looks at the hand"))?;
            Some(Strength::of(Path::new(dir))?)
        } else {
            None
        };
        Ok(Trick { file: open(name)?, rules, strength })
    }

    fn state(public: &PublicState<'_>) -> State {
        rebuild(&config(public), public.history(), public.board())
    }

    /// Nothing but habits, and none of them has anything to say here: the file plays, whatever he holds.
    fn silent(&self, public: &PublicState<'_>) -> bool {
        self.rules.iter().all(|r| matches!(r, Rule::On(habit) if habit.move_here(public).is_none()))
    }

    fn class(&self, public: &PublicState<'_>, hole: [Card; 2]) -> usize {
        self.strength.as_ref().expect("card groups for a habit that looks at the hand").class(public.street(), hole, public.board())
    }
}

/// Whether a rule asks what he holds.
fn looks(rules: &[Rule]) -> bool {
    rules.iter().any(|r| matches!(r, Rule::On(habit) if habit.looks_at_the_hand()))
}

impl Moves for Trick {
    fn moves(&self, public: &PublicState<'_>, hands: &[[Card; 2]], weights: &[f64]) -> Vec<(Action, Vec<f64>)> {
        let file = AtOnce(&*self.file).moves(public, hands, weights);
        if self.silent(public) {
            return file;
        }
        let state = Trick::state(public);
        let classes: Option<Vec<usize>> = looks(&self.rules).then(|| hands.iter().zip(weights).map(|(&h, &w)| if w > 0.0 { self.class(public, h) } else { 0 }).collect());
        let mut out: Vec<(Action, Vec<f64>)> = Vec::new();
        for (action, p) in file {
            for class in 0..if classes.is_some() { CLASSES } else { 1 } {
                let action = instead(&self.rules, &state, action, class);
                let of = |h: usize| classes.as_ref().is_none_or(|c| c[h] == class);
                let at = out.iter().position(|m| m.0 == action).unwrap_or_else(|| {
                    out.push((action, vec![0.0; hands.len()]));
                    out.len() - 1
                });
                out[at].1.iter_mut().zip(&p).enumerate().filter(|(h, _)| of(*h)).for_each(|(_, (a, b))| *a += b);
            }
        }
        out.retain(|m| m.1.iter().any(|&p| p > 0.0));
        out
    }
}

impl Strategy for Trick {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        if self.silent(public) {
            return self.file.action_probs(public, hole, out);
        }
        let mut file = ActionProbs::new();
        self.file.action_probs(public, hole, &mut file);
        let state = Trick::state(public);
        let class = if looks(&self.rules) { self.class(public, hole) } else { 0 };
        for &(action, p) in file.as_slice() {
            out.push(instead(&self.rules, &state, action, class), p);
        }
    }

    fn action_prob_for_range(&self, public: &PublicState<'_>, action: Action, hands: &[[Card; 2]], out: &mut [f64]) {
        if self.silent(public) {
            return self.file.action_prob_for_range(public, action, hands, out);
        }
        out.fill(0.0);
        if let Some((_, p)) = self.moves(public, hands, &vec![1.0; hands.len()]).into_iter().find(|m| m.0 == action) {
            out.copy_from_slice(&p);
        }
    }
}
