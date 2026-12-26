//! A patch: answers to foreign raises before the flop, learned once beside a finished file (`patched:FILE|PATCH`;
//! `docs/research/runs/preflop_search/README.md`, part 4).
//!
//! **What it is for.** A file knows one or two sizes for each raise. Somebody raises by another, and the file answers as if it had been
//! the nearest one it knows. The search before the flop ([`crate::table_preflop`]) works out a better answer at the table, but only
//! in a pot of two. A patch holds the answers beforehand, for any number of players, and is read in a moment.
//!
//! **What is learned.** Two kinds of players sit at the table, six in all. *Ours* play the file, bet its sizes, and are frozen until
//! somebody has raised by a size that isn't on the file's menu. *Foreign* ones bet the sizes of another menu. From the first foreign raise on,
//! ours learn, and the foreign ones learn everywhere: so they raise with hands that suit their size (or, by [`Ranges::Ours`], with the
//! hands our file would raise with). After the flop the frozen file plays every seat, reading the line as it always does. Half of the
//! hands have one of ours among five foreign ones, half have one foreign one among five of ours.
//!
//! **How.** Counterfactual regret minimization with sampled deals: for one seat every move is tried, for the others one is drawn. A
//! flop is played out once with the file, on the same cards and dice for every move. Later rounds count for more, in proportion.
//!
//! **What it can't know.** Nothing after the flop changes. The file there has never been in a pot of these sizes, and its hands there
//! are the hands it would bring itself.

use std::collections::HashMap;
use std::io::{Error, ErrorKind, Read, Write};
use std::path::Path;
use std::sync::atomic::{AtomicU64, Ordering::Relaxed};
use std::sync::{Arc, Mutex, RwLock};
use std::time::{Duration, Instant};

use abstract_game::{Offers, TableMenus};
use abstract_game::preflop_class;
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, Config, EvalRanker, State, Street};

use crate::preflop::{class_tables, CLASSES};
use crate::real::{config, rebuild};

/// Names of a file with a patch: `patched:FILE|PATCH`.
pub const PREFIX: &str = "patched:";
const MAGIC: &[u8; 8] = b"PSPATCH1";
/// Everybody's chips, and the big blind: a patch knows this table only.
const STACK: u32 = 10_000;
const BIG: u32 = 100;
pub const SEATS: usize = 6;

/// A line before the flop: 0 a fold, 1 a check or call, otherwise what a raise was to.
pub type Line = Vec<u16>;
/// Marks a foreign player's own answers while a patch is made.
const FOREIGN: u16 = u16::MAX;

fn word(action: Action) -> u16 {
    match action {
        Action::Fold => 0,
        Action::Check | Action::Call => 1,
        Action::RaiseTo(to) => to as u16,
    }
}

fn raises(menus: &TableMenus, state: &State) -> Vec<u32> {
    let mut offered = Vec::new();
    menus.offer(state, &mut offered);
    offered.iter().filter_map(|a| if let Action::RaiseTo(to) = a { Some(*to) } else { None }).collect()
}

fn on(menus: &TableMenus, state: &State, action: Action) -> bool {
    !matches!(action, Action::RaiseTo(to) if !raises(menus, state).contains(&to))
}

/// The answers to one line: for each starting hand a chance for each move.
#[derive(Clone, Debug, PartialEq)]
pub struct Answers {
    pub actions: Vec<Action>,
    /// By class, then move. All 0 for a hand that the patch doesn't answer.
    pub chances: Vec<f32>,
}

impl Answers {
    fn row(&self, hand: [Card; 2]) -> Option<&[f32]> {
        let n = self.actions.len();
        let row = &self.chances[preflop_class(hand) as usize * n..][..n];
        row.iter().any(|&p| p > 0.0).then_some(row)
    }
}

/// Learned answers to foreign raises.
pub struct Patch {
    /// The menu whose sizes are ours, and the one with the foreign sizes, as [`blueprint::table_menus`] reads them.
    pub ours: String,
    pub foreign: String,
    menus: [TableMenus; 2],
    pub lines: HashMap<Line, Answers>,
}

impl Patch {
    pub fn new(ours: &str, foreign: &str, lines: HashMap<Line, Answers>) -> Result<Patch, String> {
        Ok(Patch { menus: [blueprint::table_menus(ours)?, blueprint::table_menus(foreign)?], ours: ours.into(), foreign: foreign.into(), lines })
    }

    pub fn save(&self, path: &Path) -> std::io::Result<()> {
        let mut out = std::io::BufWriter::new(std::fs::File::create(path)?);
        out.write_all(MAGIC)?;
        for text in [&self.ours, &self.foreign] {
            out.write_all(&(text.len() as u32).to_le_bytes())?;
            out.write_all(text.as_bytes())?;
        }
        let mut lines: Vec<_> = self.lines.iter().collect();
        lines.sort_by_key(|x| x.0);
        out.write_all(&(lines.len() as u32).to_le_bytes())?;
        for (line, answers) in lines {
            for words in [line, &answers.actions.iter().map(|&a| word(a)).collect()] {
                out.write_all(&[words.len() as u8])?;
                words.iter().try_for_each(|w| out.write_all(&w.to_le_bytes()))?;
            }
            answers.chances.iter().try_for_each(|c| out.write_all(&c.to_le_bytes()))?;
        }
        out.flush()
    }

    pub fn load(path: &Path) -> std::io::Result<Patch> {
        let bad = |what: &str| Error::new(ErrorKind::InvalidData, format!("{}: {what}", path.display()));
        let all = std::fs::read(path)?;
        let mut from = &all[..];
        let mut take = |n: usize| -> std::io::Result<Vec<u8>> {
            let mut b = vec![0; n];
            from.read_exact(&mut b)?;
            Ok(b)
        };
        if take(8)? != MAGIC {
            return Err(bad("not a patch"));
        }
        let four = |b: Vec<u8>| u32::from_le_bytes(b.try_into().expect("four bytes"));
        let mut texts = [String::new(), String::new()];
        for text in &mut texts {
            let n = four(take(4)?) as usize;
            *text = String::from_utf8(take(n)?).map_err(|_| bad("a menu that is no text"))?;
        }
        let mut lines = HashMap::new();
        for _ in 0..four(take(4)?) {
            let mut words = [vec![], vec![]];
            for w in &mut words {
                let n = take(1)?[0] as usize;
                *w = take(2 * n)?.chunks_exact(2).map(|b| u16::from_le_bytes([b[0], b[1]])).collect();
            }
            let [line, moves] = words;
            let actions: Vec<Action> = moves.iter().map(|&w| match w { 0 => Action::Fold, 1 => Action::Call, to => Action::RaiseTo(to as u32) }).collect();
            let chances = take(4 * CLASSES * actions.len())?.chunks_exact(4).map(|b| f32::from_le_bytes(b.try_into().expect("four bytes"))).collect();
            lines.insert(line, Answers { actions, chances });
        }
        let [ours, foreign] = texts;
        Patch::new(&ours, &foreign, lines).map_err(|e| bad(&e))
    }

    /// The line as the patch reads it, and its state: every raise taken for the nearest size on either menu, ours before the other when
    /// they are as near. `None` where nobody has raised by a foreign size, after the flop, or at another table than the patch's.
    fn read(&self, public: &PublicState<'_>) -> Option<(Line, State)> {
        let usual = public.starting_stacks().iter().all(|&s| s == STACK) && public.num_players() == SEATS;
        if public.street() != Street::Preflop || !usual || public.big_blind() != BIG || public.small_blind() * 2 != BIG || public.ante() != 0 {
            return None;
        }
        let mut state = rebuild(&config(public), &[], &[]);
        let (mut line, mut met) = (Line::new(), false);
        for m in public.history() {
            let action = match m.action {
                Action::RaiseTo(to) => {
                    let [ours, others] = [0, 1].map(|i| raises(&self.menus[i], &state));
                    let away = |x: u32| (f64::from(x) / f64::from(to)).ln().abs();
                    let nearest = ours.iter().chain(&others).copied().min_by(|&x, &y| away(x).total_cmp(&away(y)))?;
                    met |= !ours.contains(&nearest);
                    Action::RaiseTo(nearest)
                }
                Action::Fold => Action::Fold,
                _ if state.legal_actions().check => Action::Check,
                _ => Action::Call,
            };
            line.push(word(action));
            state.apply(action).ok()?;
        }
        (met && state.current_player() == public.current_player()).then_some((line, state))
    }

    /// The answers to what has happened, with moves that are legal in the real state. `None`: the file answers.
    fn answers(&self, public: &PublicState<'_>) -> Option<(Vec<Action>, &Answers)> {
        let (line, known) = self.read(public)?;
        let found = self.lines.get(&line)?;
        let real = rebuild(&config(public), public.history(), &[]);
        let sizes = [raises(&self.menus[0], &known), raises(&self.menus[0], &real)];
        let legal = real.legal_actions();
        let actions = found.actions.iter().map(|&a| match a {
            Action::RaiseTo(to) => {
                // The same place on our menu, but at the real state.
                let at = sizes[0].iter().position(|&x| x == to).unwrap_or(0);
                match sizes[1].get(at).or(sizes[1].last()) {
                    Some(&x) => Action::RaiseTo(x),
                    None if legal.check => Action::Check,
                    None => Action::Call,
                }
            }
            Action::Fold if !legal.fold => Action::Check,
            Action::Fold => Action::Fold,
            _ if legal.check => Action::Check,
            _ => Action::Call,
        });
        Some((actions.collect(), found))
    }
}

/// A file with a patch.
pub struct Patched {
    pub file: Arc<dyn Strategy + Send + Sync>,
    pub patch: Patch,
}

impl Strategy for Patched {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        let found = self.patch.answers(public);
        let Some((actions, row)) = found.as_ref().and_then(|(actions, answers)| Some((actions, answers.row(hole)?))) else {
            return self.file.action_probs(public, hole, out);
        };
        let mut moves: Vec<(Action, f64)> = Vec::new();
        for (a, p) in actions.iter().zip(row) {
            match moves.iter_mut().find(|m| m.0 == *a) {
                Some(m) => m.1 += f64::from(*p),
                None => moves.push((*a, f64::from(*p))),
            }
        }
        let all: f64 = moves.iter().map(|m| m.1).sum();
        moves.into_iter().filter(|m| m.1 > 0.0).for_each(|(a, p)| out.push(a, p / all));
    }

    fn action_prob_for_range(&self, public: &PublicState<'_>, action: Action, hands: &[[Card; 2]], out: &mut [f64]) {
        let Some((actions, answers)) = self.patch.answers(public) else {
            return self.file.action_prob_for_range(public, action, hands, out);
        };
        if hands.iter().any(|&h| answers.row(h).is_none()) {
            self.file.action_prob_for_range(public, action, hands, out);
        }
        for (&hand, slot) in hands.iter().zip(out) {
            if let Some(row) = answers.row(hand) {
                let all: f64 = row.iter().map(|&p| f64::from(p)).sum();
                *slot = actions.iter().zip(row).filter(|x| *x.0 == action).map(|x| f64::from(*x.1)).sum::<f64>() / all;
            }
        }
    }
}

/// With which hands a foreign player makes the first foreign raise.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Ranges {
    /// It learns that too.
    Learned,
    /// Those our file raises with.
    Ours,
}

/// How a patch is made.
pub struct Maker {
    pub file: Arc<dyn Strategy + Send + Sync>,
    pub ours: String,
    pub foreign: String,
    pub ranges: Ranges,
    pub seed: u64,
    menus: [TableMenus; 2],
    /// What is learned, in 256 parts.
    learned: Vec<Mutex<HashMap<Line, Arc<Mutex<Spot>>>>>,
    /// The file's own chances, asked once for each line.
    frozen: RwLock<HashMap<Line, Arc<Answers>>>,
    pub tried: AtomicU64,
    pub played: AtomicU64,
}

struct Spot {
    actions: Vec<Action>,
    regrets: Vec<f32>,
    sums: Vec<f32>,
    /// How often each hand's moves were tried.
    visits: Vec<u32>,
}

/// One deal and one seat for which every move is tried.
struct Round {
    who: usize,
    foreign: [bool; SEATS],
    classes: [usize; SEATS],
    dice: u64,
    weight: f32,
}

/// A number in [0, 1) for a seat's move, the same whatever was tried before.
fn die(dice: u64, seat: usize, moves: usize) -> f64 {
    (arena::mix(arena::mix(dice, 100 + seat as u64), moves as u64) >> 11) as f64 / (1u64 << 53) as f64
}

fn drawn(chances: &[f32], u: f64) -> usize {
    let mut left = u as f32 * chances.iter().sum::<f32>();
    for (i, &p) in chances.iter().enumerate() {
        if p > 0.0 && left < p {
            return i;
        }
        left -= p;
    }
    chances.iter().rposition(|&p| p > 0.0).expect("some move has a chance")
}

/// Regret matching: each move in proportion to how much it is regretted, all alike when none is.
fn matched(regrets: &[f32]) -> Vec<f32> {
    let all: f32 = regrets.iter().map(|r| r.max(0.0)).sum();
    regrets.iter().map(|r| if all > 0.0 { r.max(0.0) / all } else { 1.0 / regrets.len() as f32 }).collect()
}

impl Maker {
    pub fn new(file: Arc<dyn Strategy + Send + Sync>, ours: &str, foreign: &str, ranges: Ranges, seed: u64) -> Result<Maker, String> {
        Ok(Maker {
            file,
            menus: [blueprint::table_menus(ours)?, blueprint::table_menus(foreign)?],
            ours: ours.into(),
            foreign: foreign.into(),
            ranges,
            seed,
            learned: (0..256).map(|_| Mutex::default()).collect(),
            frozen: RwLock::default(),
            tried: AtomicU64::new(0),
            played: AtomicU64::new(0),
        })
    }

    /// Rounds from `first` on, until `rounds` are done or the time is over; how many are done. One thread makes the same patch again.
    pub fn run(&self, first: u64, rounds: u64, time: Duration, threads: usize) -> u64 {
        let (next, from) = (AtomicU64::new(first), Instant::now());
        std::thread::scope(|s| {
            for _ in 0..threads {
                s.spawn(|| loop {
                    let round = next.fetch_add(1, Relaxed);
                    if round >= first + rounds || from.elapsed() > time {
                        next.fetch_sub(1, Relaxed);
                        break;
                    }
                    self.round(round);
                });
            }
        });
        next.load(Relaxed)
    }

    fn round(&self, round: u64) {
        let dice = arena::mix(arena::mix(self.seed, 0x7061_7463), round);
        let config = Config::new(&[STACK; SEATS], BIG / 2, BIG, 0, 0).expect("a table");
        let state = State::from_seed(&config, dice);
        let coin = |k: usize| die(dice, 50, k);
        let odd = (coin(0) * SEATS as f64) as usize;
        let lone_foreign = coin(1) < 0.5;
        // More often one of ours: their answers are what the patch keeps.
        let other = (odd + 1 + (coin(2) * (SEATS - 1) as f64) as usize) % SEATS;
        let who = if (coin(3) < 1.0 / 3.0) == lone_foreign { odd } else { other };
        let r = Round {
            who,
            foreign: std::array::from_fn(|s| (s == odd) == lone_foreign),
            classes: std::array::from_fn(|s| preflop_class(state.hole_cards(s)) as usize),
            dice,
            weight: ((round + 1) as f64 / 1e6) as f32,
        };
        self.walk(&r, &state, &mut Line::new(), false, false);
    }

    /// What the seat wins from here, in chips. Not worked out (0) unless `asked`: nothing was tried yet on the way.
    fn walk(&self, r: &Round, state: &State, line: &mut Line, met: bool, asked: bool) -> f64 {
        if state.is_folded(r.who) {
            return -f64::from(state.committed()[r.who]);
        }
        let seat = match state.current_player() {
            Some(seat) if state.street() == Street::Preflop => seat,
            _ => return if asked { self.end(r, state) } else { 0.0 },
        };
        let foreign = r.foreign[seat];
        let u = die(r.dice, seat, line.len());
        if !(met || (foreign && self.ranges == Ranges::Learned)) {
            let file = self.frozen(state, line);
            let n = file.actions.len();
            let mut action = file.actions[drawn(&file.chances[r.classes[seat] * n..][..n], u)];
            if let (true, Action::RaiseTo(to)) = (foreign, action) {
                let sizes = [0, 1].map(|i| raises(&self.menus[i], state));
                let at = sizes[0].iter().position(|&x| x == to).unwrap_or(0);
                action = if to == STACK { action } else { Action::RaiseTo(*sizes[1].get(at).or(sizes[1].last()).expect("a raise on its menu")) };
            }
            return self.step(r, state, line, met, asked, action);
        }
        if foreign {
            line.push(FOREIGN);
        }
        let spot = self.spot(state, line, foreign);
        if foreign {
            line.pop();
        }
        let class = r.classes[seat];
        let (actions, chances, at) = {
            let spot = spot.lock().unwrap();
            let at = class * spot.actions.len();
            (spot.actions.clone(), matched(&spot.regrets[at..][..spot.actions.len()]), at)
        };
        if seat != r.who {
            let mut spot = spot.lock().unwrap();
            chances.iter().enumerate().for_each(|(i, p)| spot.sums[at + i] += r.weight * p);
            drop(spot);
            return self.step(r, state, line, met, asked, actions[drawn(&chances, u)]);
        }
        self.tried.fetch_add(1, Relaxed);
        let values: Vec<f64> = actions.iter().map(|&a| self.step(r, state, line, met, true, a)).collect();
        let mean: f64 = values.iter().zip(&chances).map(|(v, &p)| v * f64::from(p)).sum();
        let mut spot = spot.lock().unwrap();
        spot.visits[class] += 1;
        for (i, v) in values.iter().enumerate() {
            spot.regrets[at + i] += r.weight * ((v - mean) / f64::from(BIG)) as f32;
        }
        mean
    }

    fn step(&self, r: &Round, state: &State, line: &mut Line, met: bool, asked: bool, action: Action) -> f64 {
        let met = met || !on(&self.menus[0], state, action);
        let mut next = state.clone();
        next.apply(action).expect("a legal move");
        line.push(word(action));
        let value = self.walk(r, &next, line, met, asked);
        line.pop();
        value
    }

    fn spot(&self, state: &State, line: &Line, foreign: bool) -> Arc<Mutex<Spot>> {
        let part = line.iter().fold(7u64, |h, &w| arena::mix(h, u64::from(w)));
        let mut part = self.learned[part as usize % 256].lock().unwrap();
        if let Some(spot) = part.get(line) {
            return Arc::clone(spot);
        }
        let mut actions = Vec::new();
        self.menus[usize::from(foreign)].offer(state, &mut actions);
        let n = CLASSES * actions.len();
        let spot = Arc::new(Mutex::new(Spot { actions, regrets: vec![0.0; n], sums: vec![0.0; n], visits: vec![0; CLASSES] }));
        part.insert(line.clone(), Arc::clone(&spot));
        spot
    }

    fn frozen(&self, state: &State, line: &Line) -> Arc<Answers> {
        if let Some(a) = self.frozen.read().unwrap().get(line) {
            return Arc::clone(a);
        }
        let public = PublicState::new(state);
        let mut actions = Vec::new();
        self.menus[0].offer(state, &mut actions);
        let mut chances = vec![0.0; CLASSES * actions.len()];
        let mut done = [false; CLASSES];
        let mut probs = ActionProbs::new();
        for hand in (0..lbr::NUM_COMBOS).map(lbr::combo_cards) {
            let class = preflop_class(hand) as usize;
            if std::mem::replace(&mut done[class], true) {
                continue;
            }
            probs.clear();
            self.file.action_probs(&public, hand, &mut probs);
            for &(a, p) in probs.as_slice() {
                let at = actions.iter().position(|&x| x == a).expect("a move on our menu");
                chances[class * actions.len() + at] += p as f32;
            }
        }
        let answers = Arc::new(Answers { actions, chances });
        self.frozen.write().unwrap().insert(line.clone(), Arc::clone(&answers));
        answers
    }

    /// The end of the preflop, or of the hand: all in by the chances of the two starting hands, otherwise played out once by the file.
    fn end(&self, r: &Round, state: &State) -> f64 {
        let who = r.who;
        let still: Vec<usize> = (0..SEATS).filter(|&s| !state.is_folded(s)).collect();
        if let (true, &[a, b]) = (state.is_terminal(), &still[..]) {
            let paid = state.committed();
            if paid[a] == paid[b] {
                let other = if who == a { b } else { a };
                let share = class_tables().equity[r.classes[who] * CLASSES + r.classes[other]];
                return share * f64::from(state.pot()) - f64::from(paid[who]);
            }
        }
        self.played.fetch_add(1, Relaxed);
        let mut state = state.clone();
        let mut probs = ActionProbs::new();
        while let Some(seat) = state.current_player() {
            if state.is_folded(who) {
                return -f64::from(state.committed()[who]);
            }
            probs.clear();
            self.file.action_probs(&PublicState::new(&state), state.hole_cards(seat), &mut probs);
            let action = probs.sample(die(r.dice, seat, state.history().len())).expect("a play");
            state.apply(action).expect("a legal move");
        }
        if state.is_folded(who) {
            return -f64::from(state.committed()[who]);
        }
        state.payouts(&EvalRanker).expect("the hand is over")[who] as f64
    }

    /// Lines with something learned, ours and the foreign players'.
    pub fn lines(&self) -> [usize; 2] {
        let mut n = [0, 0];
        for part in &self.learned {
            part.lock().unwrap().keys().for_each(|l| n[usize::from(l.last() == Some(&FOREIGN))] += 1);
        }
        n
    }

    /// What ours have learned so far: the average over all rounds. A hand whose moves were tried fewer than `least` times at a line is left
    /// out, and the file answers. `foreign`: the foreign players' own answers instead.
    pub fn patch(&self, least: u32, foreign: bool) -> Patch {
        let mut lines = HashMap::new();
        for part in &self.learned {
            for (line, spot) in part.lock().unwrap().iter().filter(|x| (x.0.last() == Some(&FOREIGN)) == foreign) {
                let spot = spot.lock().unwrap();
                let n = spot.actions.len();
                let mut chances = vec![0.0; CLASSES * n];
                for (class, row) in chances.chunks_exact_mut(n).enumerate().filter(|x| spot.visits[x.0] >= least) {
                    let sums = &spot.sums[class * n..][..n];
                    let all: f32 = sums.iter().sum();
                    match all > 0.0 {
                        true => row.iter_mut().zip(sums).for_each(|(p, s)| *p = s / all),
                        false => row.copy_from_slice(&matched(&spot.regrets[class * n..][..n])),
                    }
                }
                if chances.iter().any(|&p| p > 0.0) {
                    lines.insert(line[..line.len() - usize::from(foreign)].to_vec(), Answers { actions: spot.actions.clone(), chances });
                }
            }
        }
        Patch::new(&self.ours, &self.foreign, lines).expect("menus that were read before")
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    const OURS: &str = "six-mwi";
    const FOREIGN: &str = "spec:pre_hu=2x+1l,a/4.3x,a/3x,a/a pre_mw=2x+1l,a/4.3x,a/3x,a/a open_sb=2x+1l,a flop_mw=0.5,a/1,a/- turn_mw=0.66,a/1,a/- river_mw=0.66,a/1,a/- limp=merged";

    /// Before the flop it raises by the first size of our menu one time in four, otherwise it checks or folds. After it, it never bets.
    struct Plain(TableMenus);

    impl Strategy for Plain {
        fn action_probs(&self, public: &PublicState<'_>, _: [Card; 2], out: &mut ActionProbs) {
            let state = rebuild(&config(public), public.history(), public.board());
            let quiet = if state.legal_actions().check { Action::Check } else { Action::Call };
            match raises(&self.0, &state).first() {
                Some(&to) if public.street() == Street::Preflop => {
                    out.push(if quiet == Action::Check { quiet } else { Action::Fold }, 0.75);
                    out.push(Action::RaiseTo(to), 0.25)
                }
                _ => out.push(quiet, 1.0),
            }
        }
    }

    fn plain() -> Arc<Plain> {
        Arc::new(Plain(blueprint::table_menus(OURS).unwrap()))
    }

    fn after(button: usize, stack: u32, actions: &[Action]) -> State {
        let config = Config::new(&[stack; SEATS], 50, 100, 0, button).unwrap();
        crate::real::rebuild_actions(&config, actions, &[])
    }

    /// The button has opened, the small blind has folded: the big blind always raises, whatever it holds.
    fn small() -> Patched {
        let actions = vec![Action::Fold, Action::Call, Action::RaiseTo(600), Action::RaiseTo(STACK)];
        let mut chances = [0.0, 0.0, 1.0, 0.0].repeat(CLASSES);
        // Aces are not in the patch.
        chances[..4].fill(0.0);
        let lines = HashMap::from([(vec![0, 0, 0, 200, 0], Answers { actions, chances })]);
        Patched { file: plain(), patch: Patch::new(OURS, FOREIGN, lines).unwrap() }
    }

    fn says(p: &Patched, state: &State) -> Vec<(Action, f64)> {
        says_with(p, state, [0, 7])
    }

    fn says_with(p: &Patched, state: &State, hand: [Card; 2]) -> Vec<(Action, f64)> {
        let mut out = ActionProbs::new();
        p.action_probs(&PublicState::new(state), hand, &mut out);
        for &(a, x) in out.as_slice() {
            let mut one = [0.0];
            p.action_prob_for_range(&PublicState::new(state), a, &[hand], &mut one);
            assert_eq!(one[0], x, "both ways of asking agree");
        }
        out.as_slice().to_vec()
    }

    #[test]
    fn it_answers_foreign_raises_and_nothing_else() {
        let p = small();
        let line = |to| [Action::Fold, Action::Fold, Action::Fold, Action::RaiseTo(to), Action::Fold];
        for button in 0..SEATS {
            assert_eq!(says(&p, &after(button, STACK, &line(200))), [(Action::RaiseTo(600), 1.0)]);
            // A size between two is the nearest one, and our raise is one of the real state.
            assert_eq!(says(&p, &after(button, STACK, &line(210))), [(Action::RaiseTo(630), 1.0)]);
            // Our own size, one that is nearer to it, a line the patch doesn't have, other stacks: the file.
            for (state, to) in [(after(button, STACK, &line(250)), 750), (after(button, STACK, &line(230)), 690), (after(button, 2 * STACK, &line(200)), 600)] {
                assert_eq!(says(&p, &state), [(Action::Fold, 0.75), (Action::RaiseTo(to), 0.25)]);
            }
            let other = after(button, STACK, &[Action::Fold, Action::Fold, Action::RaiseTo(200), Action::Fold, Action::Fold]);
            assert_eq!(says(&p, &other).len(), 2);
            assert_eq!(says_with(&p, &after(button, STACK, &line(200)), [48, 49]), [(Action::Fold, 0.75), (Action::RaiseTo(600), 0.25)]);
        }
        let mut flop = line(200).to_vec();
        flop.push(Action::Call);
        assert_eq!(says(&p, &after(0, STACK, &flop)), [(Action::Check, 1.0)]);
    }

    #[test]
    fn a_saved_patch_is_the_same_patch() {
        let path = std::env::temp_dir().join(format!("patch-{}", std::process::id()));
        let p = small().patch;
        p.save(&path).unwrap();
        let q = Patch::load(&path).unwrap();
        assert_eq!((&p.ours, &p.foreign, &p.lines), (&q.ours, &q.foreign, &q.lines));
        std::fs::write(&path, b"something else").unwrap();
        assert!(Patch::load(&path).is_err());
        std::fs::remove_file(&path).unwrap();
    }

    #[test]
    fn one_thread_makes_the_same_patch_again() {
        let made = |ranges| {
            let m = Maker::new(plain(), OURS, FOREIGN, ranges, 7).unwrap();
            assert_eq!(m.run(0, 20_000, Duration::from_secs(600), 1), 20_000);
            m.patch(1, false).lines
        };
        for ranges in [Ranges::Learned, Ranges::Ours] {
            assert!(made(ranges).len() > 100);
            assert!(made(ranges) == made(ranges), "{ranges:?}");
        }
        assert!(made(Ranges::Learned) != made(Ranges::Ours));
    }

    #[test]
    fn what_is_learned_is_sound() {
        let m = Maker::new(plain(), OURS, FOREIGN, Ranges::Ours, 7).unwrap();
        m.run(0, 1_500_000, Duration::from_secs(600), 4);
        let (patch, menus) = (m.patch(20, false), blueprint::table_menus(OURS).unwrap());
        for (line, answers) in &patch.lines {
            assert!(line.iter().any(|&w| w > 1), "somebody has raised");
            let state = after(0, STACK, &line.iter().fold(vec![], |mut all, &w| {
                let quiet = after(0, STACK, &all).legal_actions().check;
                all.push(match w { 0 => Action::Fold, 1 if quiet => Action::Check, 1 => Action::Call, to => Action::RaiseTo(to.into()) });
                all
            }));
            let mut offered = vec![];
            menus.offer(&state, &mut offered);
            assert_eq!(answers.actions, offered, "our own moves at {line:?}");
            assert!(answers.chances.chunks(offered.len()).map(|c| c.iter().sum::<f32>()).all(|c| c == 0.0 || (c - 1.0).abs() < 1e-3));
        }
        // Nobody bets after the flop here, so big pairs want the money in, and the worst hands only to be out of it.
        let folds = |hands: [[Card; 2]; 3]| {
            let lines = || patch.lines.values().filter(|a| a.actions[0] == Action::Fold);
            let rows: Vec<f32> = hands.iter().flat_map(|&h| lines().filter_map(move |a| a.row(h)).map(|row| row[0])).collect();
            assert!(rows.len() > 10, "{} rows", rows.len());
            rows.iter().sum::<f32>() / rows.len() as f32
        };
        let (big, worst) = (folds([[48, 49], [44, 45], [40, 41]]), folds([[20, 1], [24, 1], [4, 1]]));
        assert!(big < 0.15 && worst > 0.6, "big pairs fold {big}, the worst hands {worst}");
    }
}
