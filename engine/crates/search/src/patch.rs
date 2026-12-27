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
//! **How.** Counterfactual regret minimization with sampled deals: for one seat every move is tried, with all 169 starting hands at once,
//! for the others one move is drawn. A flop with two players is worth what tables made beforehand say ([`Tables`], hand against hand, the file
//! playing on). A flop with more players, or one without a table, is worth what such flops were worth so far ([`Seen`]): the file plays
//! each of them out once. Later rounds count for more, in proportion.
//!
//! The first version dealt one hand to the seat and played every flop out once. One such sample is off by some 40 big blinds, and a
//! quarter of an hour of them gave noise.
//!
//! **What it can't know.** Nothing after the flop changes. The file there has never been in a pot of these sizes, and its hands there
//! are the hands it would bring itself.

use std::collections::HashMap;
use std::io::{Error, ErrorKind, Read, Write};
use std::path::Path;
use std::sync::atomic::{AtomicU64, Ordering::Relaxed};
use std::sync::{Arc, Mutex, RwLock};
use std::time::{Duration, Instant};

use abstract_game::{preflop_class, Bucketer, Offers, TableMenus, TableNext};
use blueprint::TableBlueprint;
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, Config, EvalRanker, State, Street};

use crate::cards::eval_card;
use crate::over::nearest;
use crate::preflop::{class_tables, CLASSES};
use crate::real::{config, rebuild};
use crate::shares::{depth, At, Behind, Shares};
use crate::street::pot_seats;
use crate::table::ActionModel;
use crate::table_preflop::off_menu_by;

/// Names of a file with a patch: `patched:FILE|PATCH`, and what makes the patch answer less often after a `?`, joined by `&`: `only=two-far`
/// ([`Patch::cut`]), `from=X` ([`Patch::from`]).
pub const PREFIX: &str = "patched:";
const MAGIC: &[u8; 8] = b"PSPATCH1";
/// Everybody's chips, and the big blind: a patch knows this table only.
const STACK: u32 = 10_000;
const BIG: u32 = 100;
pub const SEATS: usize = 6;

/// A line before the flop: 0 a fold, 1 a check or call, otherwise what a raise was to.
pub type Line = Vec<u16>;
/// Marks a foreign player's own answers while a patch is made. Before it, where its menu has several sizes, `FOREIGN - 1 - k`: the hand's one is
/// the `k`-th ([`Maker::hands_size`]).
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

/// A raise in times the largest size of our menu there, all in left out.
fn times_ours(menu: &[Action], action: Action) -> Option<f64> {
    let Action::RaiseTo(to) = action else { return None };
    let ours = menu.iter().filter_map(|a| if let Action::RaiseTo(to) = a { Some(*to).filter(|&x| x < STACK) } else { None }).max()?;
    Some(f64::from(to) / f64::from(ours))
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
    /// Adds the chances of other answers to the same line, which may have other moves.
    fn add(&mut self, actions: &[Action], chances: &[f32]) {
        let mut all = self.actions.clone();
        all.extend(actions.iter().filter(|a| !self.actions.contains(a)));
        let at = |of: &[Action], row: &[f32], a: Action| of.iter().position(|&x| x == a).map_or(0.0, |i| row[i]);
        let rows = self.chances.chunks_exact(self.actions.len()).zip(chances.chunks_exact(actions.len()));
        self.chances = rows.flat_map(|(x, y)| all.iter().map(|&a| at(&self.actions, x, a) + at(actions, y, a)).collect::<Vec<f32>>()).collect();
        self.actions = all;
    }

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
    /// Only pots of two after a far raise ([`Patch::cut`]).
    cut: bool,
    /// Only after a raise that is so many times ours ([`Patch::from`]).
    from: Option<f64>,
}

impl Patch {
    pub fn new(ours: &str, foreign: &str, lines: HashMap<Line, Answers>) -> Result<Patch, String> {
        Ok(Patch { menus: [blueprint::table_menus(ours)?, blueprint::table_menus(foreign)?], ours: ours.into(), foreign: foreign.into(), lines, cut: false, from: None })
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

    /// Opens what a name says: `PATCH`, `PATCH?only=two-far`, `PATCH?from=1.6`, or both with `&`.
    pub fn open(name: &str) -> Result<Patch, String> {
        let (path, words) = name.split_once('?').unwrap_or((name, ""));
        let mut patch = Patch::load(Path::new(path)).map_err(|e| format!("{path}: {e}"))?;
        for word in words.split('&').filter(|x| !x.is_empty()) {
            patch = match word.split_once('=') {
                Some(("only", "two-far")) => patch.cut(),
                Some(("from", x)) => patch.from(x.parse().ok().filter(|x| *x > 1.0 && *x < 100.0).ok_or(format!("{word}: a number over 1"))?),
                _ => return Err(format!("?{word}: a patch knows ?only=two-far and ?from=X")),
            }
        }
        Ok(patch)
    }

    /// Whether a file with these menus bets the sizes before the flop that the patch was made for. On another file its answers would be read at the wrong
    /// places, and nothing would show it.
    pub fn fits(&self, file: &TableMenus) -> Result<(), String> {
        let before = |m: &TableMenus| (m.heads_up[0].clone(), m.multiway[0].clone(), m.opens.clone());
        if before(&self.menus[0]) == before(file) {
            return Ok(());
        }
        Err(format!("the patch was made for another file: its own sizes before the flop are those of {}", self.ours))
    }

    /// The patch for big raises only: it answers once another seat has raised to at least `times` the largest size of ours there, all in left out.
    pub fn from(mut self, times: f64) -> Patch {
        self.from = Some(times);
        self
    }

    /// Whether another seat has made a move of which `says` says yes: it gets the state before it, our menu there and the move.
    fn another_did(&self, public: &PublicState<'_>, says: impl Fn(&State, &[Action], Action) -> bool) -> bool {
        let (mut state, mut menu) = (rebuild(&config(public), &[], &[]), Vec::new());
        public.history().iter().any(|m| {
            menu.clear();
            self.menus[0].offer(&state, &mut menu);
            let yes = Some(m.seat as usize) != public.current_player() && says(&state, &menu, m.action);
            state.apply(m.action).expect("it was played");
            yes
        })
    }

    /// The biggest raise of another seat before the flop, in times the largest size of ours there (all in left out), and whether somebody had raised before it. `None`: nobody else has
    /// raised, or only where we have no such size. With [`Patch::from`] the patch answers once this is `times` or more.
    pub fn times(&self, public: &PublicState<'_>) -> Option<(f64, bool)> {
        let (mut state, mut menu) = (rebuild(&config(public), &[], &[]), Vec::new());
        let mut most: Option<(f64, bool)> = None;
        for m in public.history().iter().take_while(|m| m.street == Street::Preflop) {
            menu.clear();
            self.menus[0].offer(&state, &mut menu);
            if let Some(times) = times_ours(&menu, m.action).filter(|_| Some(m.seat as usize) != public.current_player()) {
                if most.is_none_or(|x| times > x.0) {
                    most = Some((times, state.max_bet() > BIG));
                }
            }
            state.apply(m.action).expect("it was played");
        }
        most
    }

    /// The patch cut down: it answers only where two are still in, and another seat's size is more than a big blind from every one of ours,
    /// which is where the search before the flop would start ([`crate::table_preflop`]). The file answers elsewhere.
    pub fn cut(mut self) -> Patch {
        self.cut = true;
        self
    }

    /// Whether the patch answers here at all, by the real sizes.
    fn is_asked(&self, public: &PublicState<'_>) -> bool {
        let two = || (0..public.num_players()).filter(|&p| !public.is_folded(p)).count() == 2;
        let far = |state: &State, menu: &[Action], action| off_menu_by(state, menu, action, f64::from(BIG));
        let big = |menu: &[Action], action, times: f64| times_ours(menu, action).is_some_and(|x| x >= times - 1e-9);
        (!self.cut || two() && self.another_did(public, far)) && self.from.is_none_or(|times| self.another_did(public, |_, menu, action| big(menu, action, times)))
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
        if !self.is_asked(public) {
            return None;
        }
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
pub struct Patched<S: ?Sized = dyn Strategy + Send + Sync> {
    pub file: Arc<S>,
    pub patch: Patch,
}

impl<S: ?Sized> Patched<S> {
    /// The patch's own answer for this hand. `false`: it has none, and the file answers.
    fn patch_says(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) -> bool {
        let found = self.patch.answers(public);
        let Some((actions, row)) = found.as_ref().and_then(|(actions, answers)| Some((actions, answers.row(hole)?))) else {
            return false;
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
        true
    }
}

impl<S: Strategy + Send + Sync + ?Sized> Strategy for Patched<S> {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        if !self.patch_says(public, hole, out) {
            self.file.action_probs(public, hole, out);
        }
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

/// So the council ([`council::agent::Council`]) can stand on it: `council:FILE?patch=PATCH&...`.
impl council::File for Patched<dyn council::File> {
    fn chances(&self, public: &PublicState<'_>, hand: [Card; 2], out: &mut ActionProbs) {
        if !self.patch_says(public, hand, out) {
            self.file.chances(public, hand, out);
        }
    }

    fn draw(&self, view: &arena::View<'_>, probs: &ActionProbs) -> Action {
        self.file.draw(view, probs)
    }

    fn under(&self, public: &PublicState<'_>) -> Option<&dyn council::File> {
        self.patch.answers(public).map(|_| &*self.file)
    }

    fn has_gaps(&self) -> bool {
        self.file.has_gaps()
    }

    fn unstored(&self, public: &PublicState<'_>, hands: &[[Card; 2]], out: &mut [bool]) {
        self.file.unstored(public, hands, out);
        if let Some((_, answers)) = self.patch.answers(public) {
            hands.iter().zip(out).filter(|x| answers.row(*x.0).is_some()).for_each(|x| *x.1 = false);
        }
    }
}

/// How a searcher on a patched file reads the moves of a hand ([`crate::over::Over::read_by`]): where the patch answers, by its answers
/// ([`nearest`] for a size that it doesn't raise to), elsewhere as the file alone is read.
pub struct Reader {
    pub patched: Arc<Patched>,
    pub file: Arc<dyn ActionModel + Send + Sync>,
}

impl ActionModel for Reader {
    fn probs(&self, before: &PublicState<'_>, action: Action, hands: &[[Card; 2]], out: &mut [f64]) {
        match self.patched.patch.answers(before) {
            Some(_) => nearest(&*self.patched, before, action, hands, out),
            None => self.file.probs(before, action, hands, out),
        }
    }
}

/// The trainer's own foreign players (`patch_make --foreign-out`): what they learned before the flop, the file elsewhere.
pub struct Foreign {
    pub file: Arc<dyn Strategy + Send + Sync>,
    pub patch: Patch,
}

impl Foreign {
    /// Opens `foreign:FILE|PATCH`, a name for the programs of `docs/research/runs/preflop_search` only. `None` for any other name.
    pub fn open(name: &str) -> Option<Result<Foreign, String>> {
        let rest = name.strip_prefix("foreign:")?;
        let open = || {
            let (file, patch) = rest.rsplit_once('|').ok_or("foreign:FILE|PATCH")?;
            let patch = Patch::load(Path::new(patch)).map_err(|e| format!("{patch}: {e}"))?;
            Ok(Foreign { file: crate::agents::strategy(file)?.strategy, patch })
        };
        Some(open().map_err(|e: String| format!("{name}: {e}")))
    }
}

impl Strategy for Foreign {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        let line: Line = public.history().iter().map(|m| word(m.action)).collect();
        if let (Street::Preflop, Some(a)) = (public.street(), self.patch.lines.get(&line)) {
            if let Some(row) = a.row(hole) {
                let all: f32 = row.iter().sum();
                for (&x, &p) in a.actions.iter().zip(row).filter(|x| *x.1 > 0.0) {
                    let x = if x == Action::Call && public.legal_actions().check { Action::Check } else { x };
                    out.push(x, f64::from(p / all));
                }
                return;
            }
        }
        self.file.action_probs(public, hole, out)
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
    /// The share of hands with one foreign player among five of ours; the rest have one of ours among five foreign ones.
    pub lone: f64,
    menus: [TableMenus; 2],
    /// What a flop with two players is worth, where that is known beforehand.
    starts: Option<Arc<dyn Starts>>,
    /// What is learned, in 256 parts.
    learned: Vec<Mutex<HashMap<Line, Arc<Mutex<Spot>>>>>,
    /// The file's own chances, asked once for each line.
    frozen: RwLock<HashMap<Line, Arc<Answers>>>,
    /// The ends by line and seat.
    ends: RwLock<HashMap<(Line, usize), Arc<End>>>,
    /// What flops were worth, by the file's flop with a rough depth (steps of a tenth) and the seat, and what the classes are worth in each kind of flop.
    seen: Mutex<HashMap<(At, usize), Arc<Mutex<Seen>>>>,
    kinds: Vec<Mutex<Offs>>,
    pub tried: AtomicU64,
    pub played: AtomicU64,
    /// The weights of the rounds in which one of ours learned, and in which a foreign player did.
    learned_for: Mutex<[f64; 2]>,
}

/// Which of its own flops the file takes a real one for.
#[derive(Clone, Debug, PartialEq)]
pub struct Flop {
    /// Its decision points, each with its chance.
    pub readings: Vec<(u32, f64)>,
    /// The chips behind, in hundredths of the pot, as in [`At`].
    pub depth: u32,
}

/// The cards of one deal after the flop, for the seat that learns: a hand of every class beside the others' hands and the board.
pub struct Dealt {
    who: usize,
    /// How many hands of the class are left once the board is there, as a share of those before it. 0: none.
    pub left: Row,
    /// By street and class.
    buckets: [[u64; CLASSES]; 3],
    strength: Row16,
    others: [[u64; 3]; SEATS],
    other_strength: [u16; SEATS],
}

type Row16 = [u16; CLASSES];

/// What flops are worth.
pub trait Starts: Send + Sync {
    /// `[mine][theirs]`, by class: `seat`'s share of a pot of two when the file plays on for both. `None`: not known.
    fn shares(&self, state: &State, seat: usize) -> Option<Arc<Vec<f32>>>;

    /// `None`: nobody knows.
    fn flop(&self, _state: &State) -> Option<Flop> {
        None
    }

    /// The board, and a hand of every class for `who` beside these hands of the others.
    fn deal(&self, _cards: &[[Card; 2]], _who: usize, _dice: u64) -> Option<Dealt> {
        None
    }

    /// What each class of the seat takes home from there, in pots, when the file plays on for everybody: its own moves by their chances,
    /// the others' drawn.
    fn play(&self, _flop: &Flop, _dealt: &Dealt, _dice: u64) -> Option<Row> {
        None
    }
}

/// [`Starts`] from tables made beforehand ([`crate::shares`]), a flop start read as the search before the flop reads it; and the file itself
/// for all others.
pub struct Tables<B> {
    pub bp: TableBlueprint<B>,
    pub tables: Vec<Shares>,
    /// The starts that no table has, and how often one was asked for.
    pub missing: Mutex<HashMap<At, u64>>,
    known: Mutex<HashMap<Vec<(u32, u64)>, Arc<Vec<f32>>>>,
    /// The file's flops: the pot, and what each seat has put in.
    flops: HashMap<u32, (f32, [f32; SEATS])>,
    /// The start that stands for others ([`Tables::alike`]).
    same: HashMap<u32, u32>,
    hands: Vec<Vec<[Card; 2]>>,
}

fn behind(state: &State) -> u32 {
    let most = (0..state.num_players()).filter(|&s| !state.is_folded(s)).map(|s| state.stacks()[s]).max().unwrap_or(0);
    depth(f64::from(most), f64::from(state.pot()))
}

impl<B: Bucketer + Send + Sync> Tables<B> {
    pub fn new(bp: TableBlueprint<B>, tables: Vec<Shares>) -> Tables<B> {
        let mut hands = vec![vec![]; CLASSES];
        (0..lbr::NUM_COMBOS).map(lbr::combo_cards).for_each(|c| hands[preflop_class(c) as usize].push(c));
        let (tree, mut flops) = (bp.game().tree(), HashMap::new());
        let mut left = vec![(0, abstract_game::table_root(bp.game().players(), bp.game().stack_bb()).expect("the file's table"))];
        let mut seen = std::collections::HashSet::new();
        while let Some((id, state)) = left.pop() {
            if !seen.insert(id) {
                continue;
            }
            if tree.node(id).street == Street::Flop {
                flops.insert(id, (state.pot() as f32, std::array::from_fn(|s| state.committed().get(s).map_or(0.0, |&x| x as f32))));
                continue;
            }
            for (i, action) in tree.actions(id).enumerate() {
                if let TableNext::Node(next) = tree.next(id, i) {
                    let mut s = state.clone();
                    s.apply(action).expect("the tree holds legal lines");
                    left.push((next, s));
                }
            }
        }
        Tables { bp, tables, missing: Mutex::default(), known: Mutex::default(), flops, same: HashMap::new(), hands }
    }

    /// A file with shared answers plays all flops of a group by the same ones: starts whose chips behind are also the same share of the pot, to a fiftieth, are
    /// then worth the same share of it, and one of them stands for all. Without this each is a start of its own, and there are several times as many to learn.
    /// Nothing changes for a file that isn't shared.
    pub fn alike(mut self) -> Tables<B> {
        let Some(map) = self.bp.game().group_map().filter(|m| !m.is_identity()) else { return self };
        let mut nodes: Vec<u32> = self.flops.keys().copied().collect();
        nodes.sort_unstable();
        let mut first = HashMap::new();
        let same = nodes.into_iter().map(|n| (n, *first.entry((map.group_of(n), (50.0 * self.own(n).max(0.01).ln()).round() as i32)).or_insert(n)));
        self.same = same.collect();
        self
    }

    /// The file's flops, and how many of them stand for all.
    pub fn starts(&self) -> [usize; 2] {
        let stand = self.same.iter().filter(|x| x.0 == x.1).count();
        [self.flops.len(), if self.same.is_empty() { self.flops.len() } else { stand }]
    }

    /// The chips behind at a flop of the file, in pots. Whoever is still in has put in the most.
    fn own(&self, id: u32) -> f32 {
        let (pot, paid) = &self.flops[&id];
        ((BIG * self.bp.game().stack_bb()) as f32 - paid.iter().fold(0f32, |a, &b| a.max(b))) / pot
    }

    /// The file's flops that this one is read as, each with its chance.
    fn readings(&self, state: &State) -> Vec<(u32, f64)> {
        let mut out: Vec<(u32, f64)> = Vec::new();
        for (n, p) in self.bp.decision_points_mapped(&PublicState::new(state)) {
            let n = self.same.get(&n).copied().unwrap_or(n);
            match out.iter_mut().find(|x| x.0 == n) {
                Some(x) => x.1 += p,
                None => out.push((n, p)),
            }
        }
        out
    }

    fn go(&self, id: u32, come: &Row, t: &Walk<'_>, moves: usize, out: &mut Row) {
        let tree = self.bp.game().tree();
        let node = tree.node(id);
        let (k, street) = (node.num_actions(), node.street as usize - Street::Flop as usize);
        let mut probs = [0f64; 16];
        if node.player as usize != t.dealt.who {
            self.bp.strategy_into(id, t.dealt.others[node.player as usize][street], &mut probs[..k]);
            let chances: [f32; 16] = probs.map(|p| p as f32);
            return self.on(tree.next(id, drawn(&chances[..k], die(t.dice, node.player as usize, moves))), come, t, moves + 1, out);
        }
        let mut next = [[0f32; CLASSES]; 16];
        let mut any = [false; 16];
        for c in (0..CLASSES).filter(|&c| come[c] > 0.0) {
            self.bp.strategy_into(id, t.dealt.buckets[street][c], &mut probs[..k]);
            for i in (0..k).filter(|&i| probs[i] > 0.0) {
                next[i][c] = come[c] * probs[i] as f32;
                any[i] = true;
            }
        }
        for i in (0..k).filter(|&i| any[i]) {
            self.on(tree.next(id, i), &next[i], t, moves + 1, out);
        }
    }

    fn on(&self, next: TableNext, come: &Row, t: &Walk<'_>, moves: usize, out: &mut Row) {
        let e = match next {
            TableNext::Node(id) => return self.go(id, come, t, moves, out),
            TableNext::End(e) => &self.bp.game().tree().endings()[e as usize],
        };
        let bets: [f32; SEATS] = std::array::from_fn(|s| t.behind.bet((e.committed[s] as f32 - t.paid[s]) / t.pot));
        let (who, all) = (t.dealt.who, 1.0 + bets.iter().sum::<f32>());
        let lost = -bets[who];
        if e.contenders >> who & 1 == 0 {
            return out.iter_mut().zip(come).for_each(|(o, c)| *o += c * lost);
        }
        let others = (0..SEATS).filter(|&s| s != who && e.contenders >> s & 1 == 1).map(|s| t.dealt.other_strength[s]);
        let best = others.clone().max().unwrap_or(0);
        let split = lost + all / (1 + others.filter(|&s| s == best).count()) as f32;
        for ((o, c), mine) in out.iter_mut().zip(come).zip(&t.dealt.strength) {
            *o += c * match mine.cmp(&best) {
                std::cmp::Ordering::Less => lost,
                std::cmp::Ordering::Equal => split,
                std::cmp::Ordering::Greater => lost + all,
            };
        }
    }
}

/// A way through the file's play after a flop.
struct Walk<'a> {
    dealt: &'a Dealt,
    dice: u64,
    pot: f32,
    paid: [f32; SEATS],
    behind: Behind,
}

impl<B: Bucketer + Send + Sync> Starts for Tables<B> {
    fn shares(&self, state: &State, seat: usize) -> Option<Arc<Vec<f32>>> {
        let (readings, depth) = (self.readings(state), behind(state));
        let find = |node: u32| self.tables.iter().find_map(|t| t.at((node, depth)));
        let absent: Vec<u32> = readings.iter().map(|r| r.0).filter(|&n| find(n).is_none()).collect();
        if readings.is_empty() || !absent.is_empty() {
            let mut missing = self.missing.lock().unwrap();
            absent.into_iter().for_each(|n| *missing.entry((n, depth)).or_default() += 1);
            return None;
        }
        let first = pot_seats(state)[0] == seat;
        let mut key: Vec<(u32, u64)> = readings.iter().map(|r| (r.0, r.1.to_bits())).collect();
        key.push((u32::from(first), u64::from(depth)));
        if let Some(m) = self.known.lock().unwrap().get(&key) {
            return Some(Arc::clone(m));
        }
        let all: f64 = readings.iter().map(|r| r.1).sum();
        let mut out = vec![0f32; CLASSES * CLASSES];
        for &(node, p) in &readings {
            let table = find(node).expect("seen above");
            for (i, x) in out.iter_mut().enumerate() {
                let (mine, theirs) = (i / CLASSES, i % CLASSES);
                // The tables hold the share of the seat that acts first.
                let share = if first { table[mine * CLASSES + theirs] } else { 1.0 - table[theirs * CLASSES + mine] };
                *x += (p / all) as f32 * share;
            }
        }
        let out = Arc::new(out);
        self.known.lock().unwrap().insert(key, Arc::clone(&out));
        Some(out)
    }

    fn flop(&self, state: &State) -> Option<Flop> {
        let readings = self.readings(state);
        // The file's seats are counted from the button.
        (state.button() == 0 && !readings.is_empty() && readings.iter().all(|r| self.flops.contains_key(&r.0))).then(|| Flop { readings, depth: behind(state) })
    }

    fn deal(&self, cards: &[[Card; 2]], who: usize, dice: u64) -> Option<Dealt> {
        let mut rng = nlhe::Rng::new(dice);
        let mut draw = |n: usize| (rng.next_u64() % n as u64) as usize;
        let mut out = [false; 52];
        (0..cards.len()).filter(|&s| s != who).flat_map(|s| cards[s]).for_each(|c| out[c as usize] = true);
        let mut deck: Vec<Card> = (0..52).filter(|&c| !out[c as usize]).collect();
        for i in 0..5 {
            let j = i + draw(deck.len() - i);
            deck.swap(i, j);
        }
        let board = &deck[..5];
        let full = eval::Hand::from_cards(&[0, 1, 2, 3, 4].map(|i| eval_card(board[i])));
        let strength = |h: [Card; 2]| full.add(eval_card(h[0])).add(eval_card(h[1])).eval7().value();
        let bucketer = self.bp.game().bucketer();
        let bucket = |h: [Card; 2]| [3, 4, 5].map(|n| bucketer.bucket(h, &board[..n]));
        let mut d = Dealt { who, left: [0.0; CLASSES], buckets: [[0; CLASSES]; 3], strength: [0; CLASSES], others: [[0; 3]; SEATS], other_strength: [0; SEATS] };
        for s in (0..cards.len()).filter(|&s| s != who) {
            (d.others[s], d.other_strength[s]) = (bucket(cards[s]), strength(cards[s]));
        }
        for (class, all) in self.hands.iter().enumerate() {
            let before = |h: &&[Card; 2]| !out[h[0] as usize] && !out[h[1] as usize];
            let had = all.iter().filter(before).count();
            let left: Vec<[Card; 2]> = all.iter().filter(before).filter(|h| !board.contains(&h[0]) && !board.contains(&h[1])).copied().collect();
            if left.is_empty() {
                continue;
            }
            let hand = left[draw(left.len())];
            d.left[class] = left.len() as f32 / had as f32;
            d.strength[class] = strength(hand);
            for (street, b) in bucket(hand).into_iter().enumerate() {
                d.buckets[street][class] = b;
            }
        }
        Some(d)
    }

    fn play(&self, flop: &Flop, dealt: &Dealt, dice: u64) -> Option<Row> {
        let chances: Vec<f32> = flop.readings.iter().map(|r| r.1 as f32).collect();
        let id = flop.readings[drawn(&chances, die(dice, 60, 0))].0;
        let (pot, paid) = self.flops[&id];
        let t = Walk { dealt, dice, pot, paid, behind: Behind { own: self.own(id), real: flop.depth as f32 / 100.0 } };
        let come = dealt.left.map(|l| if l > 0.0 { 1.0 } else { 0.0 });
        let mut out = [0f32; CLASSES];
        self.go(id, &come, &t, 0, &mut out);
        Some(out)
    }
}

/// Where the preflop ends for a seat that is still in.
enum End {
    /// Its share against each hand of the one other player.
    Share(Arc<Vec<f32>>),
    /// Learned on the way from hands that the file plays out, together with every line that the file takes for the same flop. And which
    /// of the [`Maker::kinds`] it is, and that flop.
    Seen(Arc<Mutex<Seen>>, usize, Option<Flop>),
}

/// What a flop turned out to be worth to a seat, as a share of the pot: a straight line over a hand's chance ([`chance`]), and each
/// hand's distance from it.
struct Seen {
    /// Weights, x, y, xx, xy: x a hand's chance, y the share of the pot it took home.
    fit: [f64; 5],
    /// By class: how far it is from the line, over what its kind says.
    off: Offs,
    /// How often it was played with every hand.
    plays: u32,
}

/// By class: weights and weighted distances.
struct Offs(Vec<[f64; 2]>);

/// So many hands played out count as much as what was thought before: that a hand is worth its chance, that a class is worth the same at
/// every flop of a kind as the line says, and the same here as in its kind. One hand played out is off by two or three pots.
const FIT: f64 = 100.0;
const KIND: f64 = 300.0;
const OWN: f64 = 1000.0;
/// A hand of every class against the same cards, the seat's own moves not drawn: so many hands of one class, for each class.
const EVERY: f64 = 4.0;
/// A flop played so often with every hand is played one time in [`THIN`] from then on, and that time counts as many.
const ENOUGH: u32 = 2_000;
const THIN: f64 = 4.0;

impl Offs {
    fn new() -> Offs {
        Offs(vec![[0.0; 2]; CLASSES])
    }

    fn at(&self, class: usize, prior: f64) -> f64 {
        self.0[class][1] / (self.0[class][0] + prior)
    }

    fn add(&mut self, class: usize, off: f64, weight: f64) {
        self.0[class][0] += weight;
        self.0[class][1] += weight * off;
    }
}

impl Seen {
    /// `weight`: that of the first hand.
    fn new(weight: f64) -> Seen {
        let at = |x: f64| [1.0, x, x, x * x, x * x].map(|v| v * FIT / 2.0 * weight);
        let (a, b) = (at(0.15), at(0.6));
        Seen { fit: std::array::from_fn(|i| a[i] + b[i]), off: Offs::new(), plays: 0 }
    }

    fn line(&self) -> (f64, f64) {
        let [n, x, y, xx, xy] = self.fit;
        let slope = (n * xy - x * y) / (n * xx - x * x);
        ((y - slope * x) / n, slope)
    }

    fn add(&mut self, kind: &mut Offs, class: usize, x: f64, y: f64, weight: f64) {
        [1.0, x, y, x * x, x * y].iter().zip(&mut self.fit).for_each(|(v, f)| *f += weight * v);
        let (level, slope) = self.line();
        let off = y - level - slope * x;
        self.off.add(class, off - kind.at(class, KIND * weight), weight);
        kind.add(class, off, weight);
    }

    /// The same for a hand of every class at once, `left` of each.
    fn add_all(&mut self, kind: &mut Offs, chances: &[f64], shares: &Row, left: &Row, weight: f64) {
        self.plays += 1;
        let weight = EVERY * weight;
        let mut sums = [0.0; 5];
        for (class, (&x, &y)) in chances.iter().zip(shares).enumerate() {
            let (w, y) = (f64::from(left[class]) * class_tables().combos[class], f64::from(y));
            [1.0, x, y, x * x, x * y].iter().zip(&mut sums).for_each(|(v, s)| *s += w * v);
        }
        let all = sums[0];
        self.fit.iter_mut().zip(sums).for_each(|(f, s)| *f += weight * s / all);
        let (level, slope) = self.line();
        for (class, (&x, &y)) in chances.iter().zip(shares).enumerate() {
            let (off, w) = (f64::from(y) - level - slope * x, weight * f64::from(left[class]));
            self.off.add(class, off - kind.at(class, KIND / EVERY * weight), w);
            kind.add(class, off, w);
        }
    }

    /// Each class's share, `weight` being that of a hand seen now.
    fn shares(&self, kind: &Offs, chances: &[f64], weight: f64) -> Vec<f32> {
        let (level, slope) = self.line();
        let one = |(c, x): (usize, &f64)| level + slope * x + kind.at(c, KIND * weight) + self.off.at(c, OWN * weight);
        chances.iter().enumerate().map(|x| one(x) as f32).collect()
    }
}

/// The kind of a flop for a seat: how many players, who acts first, in the middle or last, and how big the pot is.
const KINDS: usize = 27;

fn kind_of(state: &State, seat: usize) -> usize {
    let still: Vec<usize> = (1..=SEATS).map(|k| (state.button() + k) % SEATS).filter(|&s| !state.is_folded(s)).collect();
    let place = match still.iter().position(|&s| s == seat) {
        Some(0) => 0,
        Some(p) if p + 1 == still.len() => 2,
        _ => 1,
    };
    let pot = state.pot() / BIG;
    9 * (still.len().clamp(2, 4) - 2) + 3 * place + usize::from(pot >= 12) + usize::from(pot >= 36)
}

/// A rough chance of each class to win against these hands, all in: each player's chances against each other multiplied, then shared out.
fn chance(others: &[usize]) -> Vec<f64> {
    let equity = &class_tables().equity;
    let beats = |a: usize, b: usize| equity[a * CLASSES + b];
    let among: Vec<f64> = (0..others.len()).map(|i| (0..others.len()).filter(|&j| j != i).map(|j| beats(others[i], others[j])).product()).collect();
    (0..CLASSES)
        .map(|c| {
            let mine: f64 = others.iter().map(|&o| beats(c, o)).product();
            let theirs: f64 = others.iter().zip(&among).map(|(&o, a)| beats(o, c) * a).sum();
            mine / (mine + theirs)
        })
        .collect()
}

struct Spot {
    actions: Vec<Action>,
    regrets: Vec<f32>,
    sums: Vec<f32>,
    /// How often the moves were tried here.
    visits: u32,
}

/// A figure for each class.
type Row = [f32; CLASSES];

/// One deal and one seat for which every move is tried, with every starting hand at once.
struct Round {
    who: usize,
    foreign: [bool; SEATS],
    classes: [usize; SEATS],
    /// How many ways the seat can hold each class beside the others' cards, as a share of all its ways.
    ways: Row,
    dice: u64,
    weight: f32,
    /// Its cards after the flop, once they are asked for.
    dealt: std::cell::OnceCell<Option<Dealt>>,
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

/// The way there counts at least this much in the average, so that a hand that never comes there still has an answer.
const HARDLY: f32 = 1e-4;

impl Maker {
    pub fn new(file: Arc<dyn Strategy + Send + Sync>, ours: &str, foreign: &str, ranges: Ranges, seed: u64) -> Result<Maker, String> {
        Ok(Maker {
            file,
            menus: [blueprint::table_menus(ours)?, blueprint::table_menus(foreign)?],
            ours: ours.into(),
            foreign: foreign.into(),
            ranges,
            seed,
            lone: 0.5,
            starts: None,
            learned: (0..256).map(|_| Mutex::default()).collect(),
            frozen: RwLock::default(),
            ends: RwLock::default(),
            seen: Mutex::default(),
            kinds: (0..KINDS).map(|_| Mutex::new(Offs::new())).collect(),
            tried: AtomicU64::new(0),
            played: AtomicU64::new(0),
            learned_for: Mutex::default(),
        })
    }

    pub fn with_starts(mut self, starts: Arc<dyn Starts>) -> Maker {
        self.starts = Some(starts);
        self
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
        let lone_foreign = coin(1) < self.lone;
        // More often one of ours: their answers are what the patch keeps.
        let other = (odd + 1 + (coin(2) * (SEATS - 1) as f64) as usize) % SEATS;
        let who = if (coin(3) < 1.0 / 3.0) == lone_foreign { odd } else { other };
        let mut out = [false; 52];
        (0..SEATS).filter(|&s| s != who).flat_map(|s| state.hole_cards(s)).for_each(|c| out[c as usize] = true);
        let (mut ways, all) = ([0f32; CLASSES], &class_tables().combos);
        for a in 0..52u8 {
            for b in (0..a).filter(|&b| !out[a as usize] && !out[b as usize]) {
                ways[preflop_class([a, b]) as usize] += 1.0;
            }
        }
        ways.iter_mut().zip(all).for_each(|(w, &n)| *w /= n as f32);
        let r = Round {
            who,
            foreign: std::array::from_fn(|s| (s == odd) == lone_foreign),
            classes: std::array::from_fn(|s| preflop_class(state.hole_cards(s)) as usize),
            ways,
            dice,
            weight: ((round + 1) as f64 / 1e6) as f32,
            dealt: std::cell::OnceCell::new(),
        };
        self.learned_for.lock().unwrap()[usize::from(r.foreign[who])] += f64::from(r.weight);
        self.walk(&r, &state, &mut Line::new(), false, None);
    }

    /// How much one of ours, and a foreign player, could at most have won more in a hand by always making the best move of hindsight at each
    /// spot, against what the others played while this was learned: in big blinds a hundred hands. It falls as the answers settle.
    pub fn regret(&self) -> [f64; 2] {
        let (mut all, combos) = ([0.0; 2], &class_tables().combos);
        for part in &self.learned {
            for (line, spot) in part.lock().unwrap().iter() {
                let spot = spot.lock().unwrap();
                let best = |row: &[f32]| f64::from(row.iter().fold(0f32, |m, &r| m.max(r)));
                let sum: f64 = spot.regrets.chunks_exact(spot.actions.len()).zip(combos).map(|(row, n)| n / lbr::NUM_COMBOS as f64 * best(row)).sum();
                all[usize::from(line.last() == Some(&FOREIGN))] += sum;
            }
        }
        let weights = *self.learned_for.lock().unwrap();
        [0, 1].map(|i| 100.0 * all[i] / weights[i].max(f64::MIN_POSITIVE))
    }

    /// What the seat wins from here with each starting hand, in big blinds. `way`: how it plays its way here with each, by what it has
    /// learned; `None` while nothing was tried yet, and then the answer means nothing.
    fn walk(&self, r: &Round, state: &State, line: &mut Line, met: bool, way: Option<&Row>) -> Row {
        if state.is_folded(r.who) {
            return [-(state.committed()[r.who] as f32) / BIG as f32; CLASSES];
        }
        let seat = match state.current_player() {
            Some(seat) if state.street() == Street::Preflop => seat,
            _ => return if way.is_some() { self.end(r, state, line) } else { [0.0; CLASSES] },
        };
        let foreign = r.foreign[seat];
        let u = die(r.dice, seat, line.len());
        if !(met || (foreign && self.ranges == Ranges::Learned)) {
            let file = self.frozen(state, line);
            let n = file.actions.len();
            let mut action = if seat == r.who {
                // Nothing to learn here, and nothing after a fold: any other move, as often as the file makes it with all hands.
                let often = |i: usize| if file.actions[i] == Action::Fold { 0.0 } else { file.chances.iter().skip(i).step_by(n).sum::<f32>() };
                let often: Vec<f32> = (0..n).map(often).collect();
                if often.iter().all(|&p| p == 0.0) {
                    return [0.0; CLASSES];
                }
                file.actions[drawn(&often, u)]
            } else {
                file.actions[drawn(&file.chances[r.classes[seat] * n..][..n], u)]
            };
            if let (true, Action::RaiseTo(to)) = (foreign, action) {
                let sizes = [0, 1].map(|i| raises(&self.menus[i], state));
                let at = sizes[0].iter().position(|&x| x == to).unwrap_or(0);
                action = if to == STACK { action } else { Action::RaiseTo(*sizes[1].get(at).or(sizes[1].last()).expect("a raise on its menu")) };
            }
            return self.step(r, state, line, met, way, action);
        }
        let moves = line.len();
        let size = if foreign { self.hands_size(r, state) } else { None };
        line.extend(size.map(|k| FOREIGN - 1 - k as u16));
        line.extend(foreign.then_some(FOREIGN));
        let spot = self.spot(state, line, foreign, size);
        line.truncate(moves);
        if seat != r.who {
            let action = {
                let spot = spot.lock().unwrap();
                let n = spot.actions.len();
                spot.actions[drawn(&matched(&spot.regrets[r.classes[seat] * n..][..n]), u)]
            };
            return self.step(r, state, line, met, way, action);
        }
        self.tried.fetch_add(1, Relaxed);
        let (actions, chances) = {
            let spot = spot.lock().unwrap();
            let n = spot.actions.len();
            let mut chances = vec![[0f32; CLASSES]; n];
            for (class, regrets) in spot.regrets.chunks_exact(n).enumerate() {
                let all: f32 = regrets.iter().map(|r| r.max(0.0)).sum();
                for (row, g) in chances.iter_mut().zip(regrets) {
                    row[class] = if all > 0.0 { g.max(0.0) / all } else { 1.0 / n as f32 };
                }
            }
            (spot.actions.clone(), chances)
        };
        let ones = [1f32; CLASSES];
        let before = way.unwrap_or(&ones);
        let mut mean = [0f32; CLASSES];
        let values: Vec<Row> = actions
            .iter()
            .zip(&chances)
            .map(|(&a, chance)| {
                let on: Row = std::array::from_fn(|c| before[c] * chance[c]);
                let v = self.step(r, state, line, met, Some(&on), a);
                (0..CLASSES).for_each(|c| mean[c] += chance[c] * v[c]);
                v
            })
            .collect();
        let mut spot = spot.lock().unwrap();
        spot.visits += 1;
        let (n, spot) = (actions.len(), &mut *spot);
        for (class, (regrets, sums)) in spot.regrets.chunks_exact_mut(n).zip(spot.sums.chunks_exact_mut(n)).enumerate() {
            let (g, s) = (r.weight * r.ways[class], r.weight * (before[class] + HARDLY));
            for i in 0..n {
                regrets[i] += g * (values[i][class] - mean[class]);
                sums[i] += s * chances[i][class];
            }
        }
        mean
    }

    fn step(&self, r: &Round, state: &State, line: &mut Line, met: bool, way: Option<&Row>, action: Action) -> Row {
        let met = met || !on(&self.menus[0], state, action);
        let mut next = state.clone();
        next.apply(action).expect("a legal move");
        line.push(word(action));
        let value = self.walk(r, &next, line, met, way);
        line.pop();
        value
    }

    /// Where the foreign menu has several sizes besides all in, the hand has one of them for each raise, drawn for all foreign players alike, and
    /// they know it. If they could choose, they would settle on the best one, and the answers to the others would hardly be practised.
    fn hands_size(&self, r: &Round, state: &State) -> Option<usize> {
        let sizes = raises(&self.menus[1], state).iter().filter(|&&to| to < STACK).count();
        let before = state.history().iter().filter(|m| matches!(m.action, Action::RaiseTo(_))).count();
        (sizes > 1).then(|| (die(r.dice, 60 + before.min(9), 0) * sizes as f64) as usize)
    }

    fn spot(&self, state: &State, line: &Line, foreign: bool, size: Option<usize>) -> Arc<Mutex<Spot>> {
        let part = line.iter().fold(7u64, |h, &w| arena::mix(h, u64::from(w)));
        let mut part = self.learned[part as usize % 256].lock().unwrap();
        if let Some(spot) = part.get(line) {
            return Arc::clone(spot);
        }
        let mut actions = Vec::new();
        self.menus[usize::from(foreign)].offer(state, &mut actions);
        if let Some(k) = size {
            let one = raises(&self.menus[1], state).into_iter().filter(|&to| to < STACK).nth(k).expect("one of its sizes");
            actions.retain(|a| !matches!(a, Action::RaiseTo(to) if *to < STACK && *to != one));
        }
        let n = CLASSES * actions.len();
        let spot = Arc::new(Mutex::new(Spot { actions, regrets: vec![0.0; n], sums: vec![0.0; n], visits: 0 }));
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

    /// The end of the preflop, or of the hand. Two players: by the chances of the starting hands when they are all in, by the tables at a
    /// flop. Otherwise what such flops were worth so far, and the hand that was dealt is played out by the file to learn more.
    fn end(&self, r: &Round, state: &State, line: &Line) -> Row {
        let who = r.who;
        let (pot, paid) = (state.pot() as f32 / BIG as f32, state.committed()[who] as f32 / BIG as f32);
        let others: Vec<usize> = (0..SEATS).filter(|&s| s != who && !state.is_folded(s)).collect();
        if others.is_empty() {
            return [pot - paid; CLASSES];
        }
        if let (true, &[other]) = (state.is_terminal(), &others[..]) {
            let equity = &class_tables().equity;
            return std::array::from_fn(|c| equity[c * CLASSES + r.classes[other]] as f32 * pot - paid);
        }
        let key = (line.clone(), who);
        let found = self.ends.read().unwrap().get(&key).cloned();
        let end = found.unwrap_or_else(|| {
            let known = if others.len() == 1 { self.starts.as_ref().and_then(|s| s.shares(state, who)) } else { None };
            let end = known.map(End::Share).unwrap_or_else(|| {
                let new = || Arc::new(Mutex::new(Seen::new(f64::from(r.weight))));
                let flop = self.starts.as_ref().and_then(|s| s.flop(state));
                let seen = flop.as_ref().map_or_else(new, |f| {
                    let most = f.readings.iter().max_by(|a, b| a.1.total_cmp(&b.1)).expect("a reading").0;
                    let rough = (10.0 * f64::from(f.depth.max(1)).ln()).round() as u32;
                    Arc::clone(self.seen.lock().unwrap().entry(((most, rough), who)).or_insert_with(new))
                });
                End::Seen(seen, kind_of(state, who), flop)
            });
            Arc::clone(self.ends.write().unwrap().entry(key).or_insert(Arc::new(end)))
        });
        match &*end {
            End::Share(s) => std::array::from_fn(|c| s[c * CLASSES + r.classes[others[0]]] * pot - paid),
            End::Seen(seen, kind, flop) => {
                if let (1, Some(s)) = (others.len(), &self.starts) {
                    s.shares(state, who); // Only to count what is missing.
                }
                let hands: Vec<usize> = others.iter().map(|&s| r.classes[s]).collect();
                let chances = chance(&hands);
                let weight = f64::from(r.weight);
                let kind = &self.kinds[*kind];
                let (shares, plays) = {
                    let seen = seen.lock().unwrap();
                    (seen.shares(&kind.lock().unwrap(), &chances, weight), seen.plays)
                };
                let thin = if plays < ENOUGH { 1.0 } else { THIN };
                if thin > 1.0 && die(r.dice, 70, line.len()) * thin >= 1.0 {
                    return std::array::from_fn(|c| shares[c] * pot - paid);
                }
                let every = self.starts.as_ref().zip(flop.as_ref()).and_then(|(s, f)| {
                    let dealt = r.dealt.get_or_init(|| s.deal(&std::array::from_fn::<_, SEATS, _>(|i| state.hole_cards(i)), who, arena::mix(r.dice, 200))).as_ref()?;
                    Some((s.play(f, dealt, arena::mix(r.dice, 201))?, dealt))
                });
                if let Some((row, dealt)) = every {
                    self.played.fetch_add(1, Relaxed);
                    seen.lock().unwrap().add_all(&mut kind.lock().unwrap(), &chances, &row, &dealt.left, thin * weight);
                } else {
                    let share = f64::from((self.play_out(r, state) / BIG as f32 + paid) / pot);
                    seen.lock().unwrap().add(&mut kind.lock().unwrap(), r.classes[who], chances[r.classes[who]], share, weight);
                }
                std::array::from_fn(|c| shares[c] * pot - paid)
            }
        }
    }

    /// The hand that was dealt, played on by the file: what the seat wins, in chips.
    fn play_out(&self, r: &Round, state: &State) -> f32 {
        self.played.fetch_add(1, Relaxed);
        let mut state = state.clone();
        let mut probs = ActionProbs::new();
        while let Some(seat) = state.current_player() {
            if state.is_folded(r.who) {
                break;
            }
            probs.clear();
            self.file.action_probs(&PublicState::new(&state), state.hole_cards(seat), &mut probs);
            let action = probs.sample(die(r.dice, seat, state.history().len())).expect("a play");
            state.apply(action).expect("a legal move");
        }
        if state.is_folded(r.who) {
            return -(state.committed()[r.who] as f32);
        }
        state.payouts(&EvalRanker).expect("the hand is over")[r.who] as f32
    }

    /// Lines with something learned, ours and the foreign players'.
    pub fn lines(&self) -> [usize; 2] {
        let mut n = [0, 0];
        for part in &self.learned {
            part.lock().unwrap().keys().for_each(|l| n[usize::from(l.last() == Some(&FOREIGN))] += 1);
        }
        n
    }

    /// Ends with a table, ends that are learned by playing out, and how many flops of the file these are.
    pub fn ends(&self) -> [usize; 3] {
        let ends = self.ends.read().unwrap();
        let tables = ends.values().filter(|e| matches!(***e, End::Share(_))).count();
        [tables, ends.len() - tables, self.seen.lock().unwrap().len()]
    }

    /// What ours have learned so far: the average over all rounds. A line where the moves were tried fewer than `least` times is left
    /// out, and the file answers. `foreign`: the foreign players' own answers instead, all of a hand's possible sizes alike.
    pub fn patch(&self, least: u32, foreign: bool) -> Patch {
        let mut lines: HashMap<Line, Answers> = HashMap::new();
        let mut times: HashMap<Line, f32> = HashMap::new();
        // In one order, so that the same learning is the same patch to the bit.
        let mut spots: Vec<(Line, Arc<Mutex<Spot>>)> = Vec::new();
        for part in &self.learned {
            spots.extend(part.lock().unwrap().iter().filter(|x| (x.0.last() == Some(&FOREIGN)) == foreign).map(|(l, s)| (l.clone(), s.clone())));
        }
        spots.sort_unstable_by(|a, b| a.0.cmp(&b.0));
        for (line, spot) in &spots {
            let spot = spot.lock().unwrap();
            if spot.visits < least.max(1) {
                continue;
            }
            let n = spot.actions.len();
            let mut chances = spot.sums.clone();
            for row in chances.chunks_exact_mut(n) {
                let all: f32 = row.iter().sum();
                row.iter_mut().for_each(|p| *p /= all);
            }
            let line: Line = line.iter().copied().filter(|&w| u32::from(w) <= STACK).collect();
            *times.entry(line.clone()).or_default() += 1.0;
            match lines.entry(line) {
                std::collections::hash_map::Entry::Vacant(e) => drop(e.insert(Answers { actions: spot.actions.clone(), chances })),
                std::collections::hash_map::Entry::Occupied(mut e) => e.get_mut().add(&spot.actions, &chances),
            }
        }
        for (line, answers) in &mut lines {
            answers.chances.iter_mut().for_each(|p| *p /= times[line]);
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

    /// `from=X` asks the patch just where the biggest raise of another seat is X times ours or more, and `times` says how big it is and whether it was a re-raise.
    #[test]
    fn from_a_size_on_goes_by_the_size_that_is_told() {
        let game = Config::new(&[STACK; SEATS], BIG / 2, BIG, 0, 0).unwrap();
        let patch = || Patch::new(OURS, FOREIGN, HashMap::new()).unwrap();
        let ours = |moves: &[Action]| raises(&patch().menus[0], &crate::real::rebuild_actions(&game, moves, &[])).into_iter().filter(|&x| x < STACK).max().unwrap();
        let (open, mut seen) = (ours(&[]), [0; 2]);
        let quiet = |n| vec![Action::Fold; n];
        let reply = ours(&[Action::RaiseTo(open)]);
        let mut lines: Vec<(Vec<Action>, Option<f64>, bool)> = vec![(quiet(2), None, false)];
        for to in [open, 400, 450, 500, 600, 750, 800] {
            lines.push((vec![Action::RaiseTo(to), Action::Fold], Some(f64::from(to) / f64::from(open)), false));
        }
        // An open of ours, re-raised by the next seat, and back at the opener. An open of another seat of ours, and a re-raise after it: the bigger one counts.
        for to in [reply, reply * 2, reply * 5 / 2] {
            let mut line = vec![Action::RaiseTo(open), Action::RaiseTo(to)];
            line.extend(quiet(4));
            lines.push((line, Some(f64::from(to) / f64::from(reply)), true));
            lines.push((vec![Action::RaiseTo(open), Action::RaiseTo(to)], Some(f64::from(to) / f64::from(reply)), to > reply));
        }
        for (line, times, again) in lines {
            let state = crate::real::rebuild_actions(&game, &line, &[]);
            let public = PublicState::new(&state);
            let told = patch().times(&public);
            assert_eq!(told.map(|x| x.0), times, "{line:?}");
            assert!(told.is_none_or(|x| x.1 == again), "{line:?}: {told:?}");
            for from in [1.0, 1.3, 1.6, 2.0, 2.4, 3.0] {
                let asked = patch().from(from).is_asked(&public);
                assert_eq!(asked, told.is_some_and(|x| x.0 >= from - 1e-9), "{line:?}, from {from}: {told:?}");
                seen[usize::from(asked)] += 1;
            }
        }
        assert!(seen.iter().all(|&x| x > 15), "{seen:?}");
    }

    fn after(button: usize, stack: u32, actions: &[Action]) -> State {
        let config = Config::new(&[stack; SEATS], 50, 100, 0, button).unwrap();
        crate::real::rebuild_actions(&config, actions, &[])
    }

    fn with(patch: Patch) -> Patched {
        Patched { file: plain(), patch }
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
    fn the_cut_patch_answers_only_in_pots_of_two_after_a_far_raise() {
        let actions = vec![Action::Fold, Action::Call, Action::RaiseTo(STACK)];
        let always = || Answers { actions: actions.clone(), chances: [0.0, 1.0, 0.0].repeat(CLASSES) };
        let patch = |lines: &[Line]| Patch::new(OURS, FOREIGN, lines.iter().map(|x| (x.clone(), always())).collect()).unwrap();
        // The button opens to 2: near. The big blind raises our open to 4.3 times it: far, and two are in. The button does that to the open of the
        // seat before it: three others are still in for the small blind, two for the opener once a blind has called, and one once both have folded.
        let near = vec![0, 0, 0, 200, 0];
        let two = vec![0, 0, 0, 250, 0, 1075];
        let many = vec![0, 0, 250, 1075];
        let three = vec![0, 0, 250, 1075, 0, 1];
        let folded = vec![0, 0, 250, 1075, 0, 0];
        // The button raises again by a size of ours: the big blind's own far size doesn't count.
        let sizes = raises(&blueprint::table_menus(OURS).unwrap(), &after(3, STACK, &[Action::Fold, Action::Fold, Action::Fold, Action::RaiseTo(250), Action::Fold, Action::RaiseTo(1075)]));
        let own = vec![0, 0, 0, 250, 0, 1075, sizes[0] as u16];
        let lines = [near.clone(), two.clone(), many.clone(), three.clone(), folded.clone(), own.clone()];
        let (full, cut) = (with(patch(&lines)), with(patch(&lines).cut()));
        for (line, answered) in [(near, false), (two, true), (many, false), (three, false), (folded, true), (own, false)] {
            let moves: Vec<Action> = line.iter().map(|&w| match w { 0 => Action::Fold, 1 => Action::Call, to => Action::RaiseTo(to as u32) }).collect();
            let state = after(3, STACK, &moves);
            assert_eq!(says(&full, &state), [(Action::Call, 1.0)], "{line:?}");
            assert_eq!(says(&cut, &state).len(), if answered { 1 } else { 2 }, "{line:?}");
        }
        // The real size counts, not the one it is read as: 950 is read as 1075 and is two blinds from our 750.
        let real = |to| after(3, STACK, &[Action::Fold, Action::Fold, Action::Fold, Action::RaiseTo(250), Action::Fold, Action::RaiseTo(to)]);
        assert_eq!(says(&cut, &real(950)), [(Action::Call, 1.0)]);
        // A size of ours stays the file's.
        assert_eq!(says(&cut, &real(750)).len(), 2);
        let path = std::env::temp_dir().join(format!("cut-{}.patch", std::process::id()));
        full.patch.save(&path).unwrap();
        let name = path.display().to_string();
        assert!(!Patch::open(&name).unwrap().cut && Patch::open(&format!("{name}?only=two-far")).unwrap().cut);
        assert!(Patch::open(&format!("{name}?only=far")).is_err());
        std::fs::remove_file(&path).unwrap();
    }

    #[test]
    fn from_a_size_on_means_the_real_raise_beside_ours() {
        let actions = vec![Action::Fold, Action::Call];
        let always = || Answers { actions: actions.clone(), chances: [0.0, 1.0].repeat(CLASSES) };
        let big = "spec:pre_hu=4x+1l,6x+1l,a/6x,a/a pre_mw=4x+1l,6x+1l,a/6x,a/a open_sb=4x+1l,6x+1l,a";
        let lines: Vec<Line> = vec![vec![400], vec![600], vec![0, 0, 0, 250, 0, 1500], vec![600, 1800]];
        let patch = Patch::new(OURS, big, lines.iter().map(|x| (x.clone(), always())).collect()).unwrap();
        let p = with(patch.from(1.6));
        let after = |moves: &[Action]| after(3, STACK, moves);
        let answers = |moves: &[Action]| p.patch.answers(&PublicState::new(&after(moves))).is_some();
        let to = Action::RaiseTo;
        // Ours is to 2.5. A raise to 3.9 is read as one to 4, but it is less than 1.6 times ours.
        assert!(answers(&[to(400)]) && answers(&[to(600)]) && answers(&[to(1000)]) && !answers(&[to(390)]) && !answers(&[to(250)]));
        // A re-raise: ours is to 3 times 250, so from 1200 on. All in is a size of ours, and so is what is nearer to it.
        let re = |x| [Action::Fold, Action::Fold, Action::Fold, to(250), Action::Fold, to(x)];
        assert!(answers(&re(1500)) && answers(&re(1200)) && !answers(&re(1190)) && !answers(&re(8000)) && !answers(&re(STACK)));
        // The one who made the big raise doesn't ask the patch about it: here the first seat has raised to 6, and somebody to 3 times that.
        let own = [&[to(600), to(1800)][..], &[Action::Fold; 4]].concat();
        assert_eq!(after(&own).current_player(), after(&[]).current_player());
        assert!(!answers(&own));
        let path = std::env::temp_dir().join(format!("from-{}.patch", std::process::id()));
        p.patch.save(&path).unwrap();
        let open = |words: &str| Patch::open(&format!("{}{words}", path.display()));
        let both = open("?only=two-far&from=1.6").unwrap();
        assert!(both.cut && both.from == Some(1.6) && open("").unwrap().from.is_none());
        assert!(open("?from=0.5").is_err() && open("?from=").is_err() && open("?of=2").is_err());
        std::fs::remove_file(&path).unwrap();
    }

    #[test]
    fn a_menu_of_several_sizes_has_all_of_them_practised() {
        let big = "spec:pre_hu=4x+1l,6x+1l,9x+1l,a/6x,9x,a/a pre_mw=4x+1l,6x+1l,9x+1l,a/6x,9x,a/a open_sb=4x+1l,6x+1l,9x+1l,a";
        let mut m = Maker::new(plain(), OURS, big, Ranges::Learned, 7).unwrap();
        m.lone = 0.75;
        m.run(0, 6_000, Duration::from_secs(600), 1);
        let (ours, foreign) = (m.patch(1, false), m.patch(1, true));
        for size in [400, 600, 900] {
            assert!(ours.lines.contains_key(&vec![size]), "an open to {size}");
        }
        // The first seat, foreign, opens by each of the three sizes with some hand, and the chances of a hand add up to 1.
        let first = &foreign.lines[&vec![]];
        assert_eq!(first.actions.iter().filter(|a| matches!(a, Action::RaiseTo(to) if *to < STACK)).count(), 3);
        for a in foreign.lines.values().chain(ours.lines.values()) {
            assert_eq!(a.chances.len(), a.actions.len() * CLASSES);
            assert!(a.chances.chunks_exact(a.actions.len()).all(|row| (row.iter().sum::<f32>() - 1.0).abs() < 1e-3));
        }
        // Ours never answers by a foreign size.
        assert!(ours.lines[&vec![600]].actions.contains(&Action::RaiseTo(1800)));
        assert!(!ours.lines[&vec![600]].actions.contains(&Action::RaiseTo(3600)));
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
        // The second menu has several sizes: there one line is learned once for each of them, and the answers are put together at the end.
        let several = "spec:pre_hu=4x+1l,6x+1l,9x+1l,a/6x,9x,a/a pre_mw=4x+1l,6x+1l,9x+1l,a/6x,9x,a/a open_sb=4x+1l,6x+1l,9x+1l,a";
        let made = |foreign, ranges| {
            let m = Maker::new(plain(), OURS, foreign, ranges, 7).unwrap();
            assert_eq!(m.run(0, 20_000, Duration::from_secs(600), 1), 20_000);
            [m.patch(1, false).lines, m.patch(1, true).lines]
        };
        for (foreign, ranges) in [(FOREIGN, Ranges::Learned), (FOREIGN, Ranges::Ours), (several, Ranges::Learned)] {
            let first = made(foreign, ranges);
            assert!(first[0].len() > 100);
            assert!(first == made(foreign, ranges), "{foreign} {ranges:?}");
        }
        assert!(made(FOREIGN, Ranges::Learned) != made(FOREIGN, Ranges::Ours));
    }

    #[test]
    fn what_is_learned_is_sound() {
        let m = Maker::new(plain(), OURS, FOREIGN, Ranges::Ours, 7).unwrap();
        m.run(0, 100_000, Duration::from_secs(600), 4);
        let (patch, menus) = (m.patch(200, false), blueprint::table_menus(OURS).unwrap());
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
            assert!(answers.chances.chunks(offered.len()).map(|c| c.iter().sum::<f32>()).all(|c| (c - 1.0).abs() < 1e-3));
        }
        // Nobody bets after the flop here, so big pairs want the money in, and the worst hands only to be out of it.
        let folds = |hands: [[Card; 2]; 3]| {
            let lines = || patch.lines.values().filter(|a| a.actions[0] == Action::Fold);
            let rows: Vec<f32> = hands.iter().flat_map(|&h| lines().filter_map(move |a| a.row(h)).map(|row| row[0])).collect();
            assert!(rows.len() > 10, "{} rows", rows.len());
            rows.iter().sum::<f32>() / rows.len() as f32
        };
        let (big, worst) = (folds([[48, 49], [44, 45], [40, 41]]), folds([[20, 1], [24, 1], [4, 1]]));
        assert!(big < 0.05 && worst > 0.6, "big pairs fold {big}, the worst hands {worst}");
    }

    #[test]
    fn what_a_flop_is_worth_is_learned() {
        // Shares that lie on a line, but for one class.
        let (mut seen, mut kind, hands) = (Seen::new(1.0), Offs::new(), [100, 120]);
        let chances = chance(&hands);
        let truth = |c: usize| 0.1 + 0.8 * chances[c] + if c == 7 { 0.2 } else { 0.0 };
        assert!(chances.iter().all(|&x| x > 0.0 && x < 1.0) && chances[0] > 0.6, "aces are ahead of two hands");
        assert!(seen.shares(&kind, &chances, 1.0).iter().zip(&chances).all(|(s, x)| (f64::from(*s) - x).abs() < 1e-6), "at first a hand is worth its chance");
        for i in 0..200_000usize {
            let class = (i * 37) % CLASSES;
            seen.add(&mut kind, class, chances[class], truth(class) + if i % 2 == 0 { 0.5 } else { -0.5 }, 1.0);
        }
        for (c, s) in seen.shares(&kind, &chances, 1.0).into_iter().enumerate() {
            assert!((f64::from(s) - truth(c)).abs() < 0.03, "class {c}: {s} for {}", truth(c));
        }
    }

    /// Every flop with two players is worth the chance of the hand.
    struct Even;

    impl Starts for Even {
        fn shares(&self, _: &State, _: usize) -> Option<Arc<Vec<f32>>> {
            Some(Arc::new(class_tables().equity.iter().map(|&x| x as f32).collect()))
        }
    }

    #[test]
    fn a_table_is_used_where_there_is_one() {
        let m = Maker::new(plain(), OURS, FOREIGN, Ranges::Ours, 7).unwrap().with_starts(Arc::new(Even));
        m.run(0, 20_000, Duration::from_secs(600), 1);
        let [tables, seen, _] = m.ends();
        assert!(tables > 50 && seen > 50, "{tables} and {seen}");
        assert!(m.ends.read().unwrap().iter().all(|((line, _), end)| {
            let still = SEATS - line.iter().filter(|&&w| w == 0).count();
            matches!(**end, End::Share(_)) == (still == 2)
        }));
    }
}
