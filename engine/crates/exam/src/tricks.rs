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
//! - `chart`: against one raise that the file knows, with nobody else in, he raises again wherever the file would fold, to an amount that our file misreads: the least one that it
//!   takes for its largest re-raise that isn't all in, or from six pairs of chairs the least there is ([`Chart`]). Whoever raises him then gets his hand.
//! - `fifth`: where he re-raised before the flop and is raised again, by less than all in, he makes the least raise there is, whatever he holds; the file knows only all-in as a fifth raise.
//!   After it he puts in no other chip. With `chart` beside it only after a raise of the chart's. (Both: `docs/research/runs/review_2026_12_31/readers/attack.md`, 1 and 3.)
//!
//! The first rule that says something decides.
//!
//! SIZE: `1bb` (one big blind, only where nobody has bet), `min` (the least there is), or a share of the pot after a call.

use std::collections::HashMap;
use std::path::Path;
use std::sync::{Arc, Mutex};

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
    Chart,
    Fifth,
}

pub struct Trick {
    pub file: Shared,
    pub rules: Vec<Rule>,
    /// For the habits that look at the hand.
    pub strength: Option<Arc<Strength>>,
    /// For the rule `chart`.
    pub chart: Option<Chart>,
}

/// Seats counted from the button, the opener and the one who raises him, where the chart takes the least re-raise there is, and where it has nothing. **These are the choice of the reader
/// who found it,** by play-outs on training cards of his own (`attack/confirm.py`); every other pair takes the misread amount. The amounts themselves are always worked out.
const LEAST: [(usize, usize); 6] = [(3, 4), (3, 2), (5, 0), (0, 1), (0, 2), (1, 2)];
const NOTHING: [(usize, usize); 1] = [(5, 1)];
/// He never re-raises to so many big blinds, and takes no reading of so many or more for the chart's.
const UNDER: (Chips, Chips) = (17, 20);
/// A fifth raise is one only while the least there is stays under so many hundredths of what he sat down with.
const SMALL: Chips = 45;

/// What the last raise is taken for, a raise to so much. `None` where the file can't follow the hand.
type Reads = Box<dyn Fn(&PublicState<'_>) -> Option<Chips> + Send + Sync>;

/// To what amount he re-raises an opener. Our file reads a raise between two of its own as one of them, by a draw from public things alone, so anybody can look up how each amount is
/// read. The chart is worked out here from the file's own reading, never written down: for each opener's raise the least amount that is read as the largest re-raise under [`UNDER`].
pub struct Chart {
    reads: Reads,
    /// By the opener's seat and his, counted from the button, and the opener's raise.
    amounts: Mutex<HashMap<(usize, usize, Chips), Option<Chips>>>,
}

impl Chart {
    pub fn new(reads: Reads) -> Chart {
        Chart { reads, amounts: Mutex::default() }
    }

    /// The chart of a strategy file by its name, `blueprint:FILE...` or one with a patch.
    pub fn of(name: &str) -> Result<Chart, String> {
        let opened = search::agents::strategy(name)?;
        let table = opened.table.or(opened.patched.map(|p| p.1)).ok_or(format!("{name}: no strategy file for a full table, and the chart reads one"))?;
        Ok(Chart::new(Box::new(move |public| {
            let (_, line) = table.reading(public);
            line.iter().rev().find_map(|m| if let Action::RaiseTo(to) = m.1 { Some(to) } else { None }).filter(|_| line.len() == public.history().len())
        })))
    }

    /// The amount for whoever acts at `state`, where one player has raised, by a raise that the file knows, and everybody else has folded.
    pub fn amount(&self, state: &State) -> Option<Chips> {
        let [open] = preflop_raises(state)[..] else { return None };
        let me = state.current_player()?;
        if state.street() != Street::Preflop || state.history().iter().any(|m| m.action == Action::Call) {
            return None;
        }
        let from_button = |seat: usize| (seat + state.num_players() - state.button()) % state.num_players();
        let key = (from_button(open.0), from_button(me), open.1);
        if let Some(&had) = self.amounts.lock().expect("no other thread died").get(&key) {
            return had;
        }
        let new = self.work_out(state, key);
        self.amounts.lock().expect("no other thread died").insert(key, new);
        new
    }

    fn work_out(&self, state: &State, (opener, me, open): (usize, usize, Chips)) -> Option<Chips> {
        let legal = state.legal_actions().raise?;
        if NOTHING.contains(&(opener, me)) || (self.reads)(&PublicState::new(state)) != Some(open) {
            return None;
        }
        if LEAST.contains(&(opener, me)) {
            return Some(legal.min_to);
        }
        let blind = state.big_blind();
        let mut best: Option<(Chips, Chips)> = None;
        for to in legal.min_to..(UNDER.0 * blind).min(legal.max_to) {
            let mut after = state.clone();
            after.apply(Action::RaiseTo(to)).expect("a legal raise");
            let read = (self.reads)(&PublicState::new(&after)).filter(|&x| x < UNDER.1 * blind);
            // The first amount that is read as more than any before it.
            if let Some(read) = read.filter(|&x| best.is_none_or(|b| x > b.0)) {
                best = Some((read, to));
            }
        }
        best.map(|b| b.1)
    }

    /// Whether the second raise of the hand, `to` so much before the flop, is the chart's.
    fn made(&self, state: &State, to: Chips) -> bool {
        let second = state.history().iter().enumerate().filter(|m| matches!(m.1.action, Action::RaiseTo(_))).nth(1).expect("two raises").0;
        self.amount(&rebuild(&config(&PublicState::new(state)), &state.history()[..second], &[])) == Some(to)
    }
}

/// `chart` and `fifth` once his re-raise is raised again.
fn raised_again(rules: &[Rule], chart: Option<&Chart>, state: &State) -> Option<Action> {
    let (me, all) = (state.current_player()?, preflop_raises(state));
    if all.len() < 3 || all[1].0 != me || rules.contains(&Rule::Chart) && !chart.is_some_and(|c| c.made(state, all[1].1)) {
        return None;
    }
    let (legal, stack, fifth) = (state.legal_actions(), state.starting_stacks()[me], rules.contains(&Rule::Fifth));
    if fifth && all.get(3).is_some_and(|m| m.0 == me && m.1 < stack) {
        return Some(if legal.check { Action::Check } else { Action::Fold });
    }
    if state.street() != Street::Preflop || all.len() > 3 {
        return None;
    }
    let least = legal.raise.map(|r| r.min_to).filter(|&to| fifth && to < stack / 100 * SMALL);
    least.map(Action::RaiseTo).or(rules.contains(&Rule::Chart).then_some(Action::Fold))
}

/// The raises before the flop: who, and to what.
fn preflop_raises(state: &State) -> Vec<(usize, Chips)> {
    let raise = |m: &nlhe::Move| if let Action::RaiseTo(to) = m.action { Some((m.seat as usize, to)) } else { None };
    state.history().iter().filter(|m| m.street == Street::Preflop).filter_map(raise).collect()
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
            None if rule == "chart" => Ok(Rule::Chart),
            None if rule == "fifth" => Ok(Rule::Fifth),
            _ => Err(format!("{rule}: bet=, donk=, big=, raise=, open=, three=, on=, limp, limp=, chart or fifth")),
        })
        .collect()
}

/// A raise to so much, as near to it as the rules allow.
fn to(state: &State, chips: f64) -> Option<Action> {
    let legal = state.legal_actions().raise?;
    Some(Action::RaiseTo((chips.round() as Chips).clamp(legal.min_to, legal.max_to)))
}

/// What he does here instead of the file's move, with a hand of this class ([`Strength::class`]).
fn instead(rules: &[Rule], chart: Option<&Chart>, state: &State, action: Action, class: usize) -> Action {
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
            Rule::Chart if street == Street::Preflop && action == Action::Fold && raises(street).count() == 1 => chart.and_then(|c| c.amount(state)).map(Action::RaiseTo),
            Rule::Chart | Rule::Fifth => raised_again(rules, chart, state),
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
        let chart = if rules.contains(&Rule::Chart) { Some(Chart::of(name)?) } else { None };
        Ok(Trick { file: open(name)?, rules, strength, chart })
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
                let action = instead(&self.rules, self.chart.as_ref(), &state, action, class);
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
            out.push(instead(&self.rules, self.chart.as_ref(), &state, action, class), p);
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
