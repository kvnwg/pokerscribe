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
//! SIZE: `1bb` (one big blind, only where nobody has bet), `min` (the least there is), or a share of the pot after a call.

use std::sync::Arc;

use abstract_game::{pot_fraction, Offers};
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, Chips, State, Street};
use search::quality::rest::Moves;
use search::real::{config, rebuild};

use crate::forks::Shared;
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
}

pub struct Trick {
    pub file: Shared,
    pub rules: Vec<Rule>,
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
            None if rule == "limp" => Ok(Rule::Limp(None)),
            _ => Err(format!("{rule}: bet=, donk=, big=, raise=, open=, three=, limp or limp=")),
        })
        .collect()
}

/// A raise to so much, as near to it as the rules allow.
fn to(state: &State, chips: f64) -> Option<Action> {
    let legal = state.legal_actions().raise?;
    Some(Action::RaiseTo((chips.round() as Chips).clamp(legal.min_to, legal.max_to)))
}

/// What he does here instead of the file's move.
fn instead(rules: &[Rule], state: &State, action: Action) -> Action {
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
            _ => None,
        };
        if let Some(new) = new {
            return new;
        }
    }
    action
}

impl Trick {
    /// `RULES:NAME`, with `open` to read NAME.
    pub fn named(text: &str, open: impl Fn(&str) -> Result<Shared, String>) -> Result<Trick, String> {
        let (all, name) = text.split_once(':').ok_or("trick:RULES:NAME")?;
        Ok(Trick { file: open(name)?, rules: rules(all)? })
    }

    fn state(public: &PublicState<'_>) -> State {
        rebuild(&config(public), public.history(), public.board())
    }
}

impl Moves for Trick {
    fn moves(&self, public: &PublicState<'_>, hands: &[[Card; 2]], weights: &[f64]) -> Vec<(Action, Vec<f64>)> {
        let state = Trick::state(public);
        let mut out: Vec<(Action, Vec<f64>)> = Vec::new();
        for (action, p) in AtOnce(&*self.file).moves(public, hands, weights) {
            let action = instead(&self.rules, &state, action);
            match out.iter_mut().find(|m| m.0 == action) {
                Some(m) => m.1.iter_mut().zip(p).for_each(|(a, b)| *a += b),
                None => out.push((action, p)),
            }
        }
        out
    }
}

impl Strategy for Trick {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        let mut file = ActionProbs::new();
        self.file.action_probs(public, hole, &mut file);
        let state = Trick::state(public);
        for &(action, p) in file.as_slice() {
            out.push(instead(&self.rules, &state, action), p);
        }
    }

    fn action_prob_for_range(&self, public: &PublicState<'_>, action: Action, hands: &[[Card; 2]], out: &mut [f64]) {
        out.fill(0.0);
        if let Some((_, p)) = self.moves(public, hands, &vec![1.0; hands.len()]).into_iter().find(|m| m.0 == action) {
            out.copy_from_slice(&p);
        }
    }
}

/// The file, folding less to a bet or raise that is smaller than the smallest it knows there, after the flop. It reads such a bet as its smallest one, s of the
/// pot, and folds as often as against that. The folds are cut to what the bet x deserves, x / (1 + x) against s / (1 + s), and what is cut is called. The
/// second rule of `docs/research/runs/adapting/README.md` (`small:` there), written again here from its description, so the hole finder can look at it.
///
/// For a raise that proportion isn't the bluff's break-even, as whoever raises also has to put in the call. With `even` x and s are what the raiser puts in, as
/// shares of the pot before he does, so the folds are cut to the bluff's break-even there too. A first bet is the same either way.
pub struct Fair {
    pub file: Shared,
    pub even: bool,
    pub menu: Arc<dyn Offers + Send + Sync>,
}

impl Fair {
    /// The share of the folds that stays.
    fn stays(&self, public: &PublicState<'_>) -> f64 {
        let history = public.history();
        let Some(at) = history.iter().rposition(|m| matches!(m.action, Action::RaiseTo(_))) else { return 1.0 };
        let (last, street) = (history[at], public.street());
        let Action::RaiseTo(to) = last.action else { unreachable!("a raise") };
        if street == Street::Preflop || last.street != street || public.is_all_in(last.seat as usize) {
            return 1.0;
        }
        let before = rebuild(&config(public), &history[..at], public.board());
        let mut menu = Vec::new();
        self.menu.offer(&before, &mut menu);
        let paid = before.bets()[last.seat as usize];
        let size = |to: Chips| if self.even { (to - paid) as f64 / before.pot() as f64 } else { pot_fraction(&before, to) };
        let least = menu.iter().filter_map(|a| if let Action::RaiseTo(y) = a { Some(size(*y)) } else { None }).fold(f64::INFINITY, f64::min);
        let bet = size(to);
        if least.is_finite() && bet < least { bet * (1.0 + least) / (least * (1.0 + bet)) } else { 1.0 }
    }
}

impl Strategy for Fair {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        self.file.action_probs(public, hole, out);
        let (folds, stays) = (out.prob(Action::Fold), self.stays(public));
        if folds > 0.0 && stays < 1.0 {
            let (calls, rest) = (out.prob(Action::Call), out.as_slice().iter().copied().filter(|x| !matches!(x.0, Action::Call | Action::Fold)).collect::<Vec<_>>());
            out.clear();
            out.push(Action::Fold, folds * stays);
            out.push(Action::Call, calls + folds * (1.0 - stays));
            rest.into_iter().for_each(|(a, p)| out.push(a, p));
        }
    }

    fn action_prob_for_range(&self, public: &PublicState<'_>, action: Action, hands: &[[Card; 2]], out: &mut [f64]) {
        self.file.action_prob_for_range(public, action, hands, out);
        if !matches!(action, Action::Fold | Action::Call) || !public.legal_actions().fold {
            return;
        }
        let stays = self.stays(public);
        if action == Action::Fold {
            out.iter_mut().for_each(|p| *p *= stays);
        } else if stays < 1.0 {
            let mut folds = vec![0.0; hands.len()];
            self.file.action_prob_for_range(public, Action::Fold, hands, &mut folds);
            out.iter_mut().zip(folds).for_each(|(p, f)| *p += f * (1.0 - stays));
        }
    }
}
