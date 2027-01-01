//! Makes a book ([`blueprint::book`]): our whole play before the flop, learned anew beside a finished file (`docs/research/runs/book/README.md`).
//!
//! **What it is for.** Our file learned to play against itself alone. Asking several files what each move is worth wins more before the flop
//! (`docs/research/runs/strong_map/README.md`, "And before the flop?"), but it picks one pure move at a time, and somebody who knows that could turn it against us.
//! A book *leans*: it learns against a table where each of the others is, with chance `p` for the whole hand, one of several files, and else a free player
//! who learns to beat us and knows where we sit. (In the literature: a restricted Nash response.)
//!
//! **How.** Counterfactual regret minimization with sampled deals, as in [`crate::patch`]: one seat learns in a round, with all 169 starting hands at once, and every move of its is tried; for the others one
//! move is drawn. Nobody bets a size that isn't on the file's menu, so a round walks along the file's own tree and every ending pays what it pays at the table. After the flop our seat
//! and the free players play our file, and a seat that is one of the files plays that file, on one board: nothing is estimated beforehand, so nothing is biased either, only noisy.
//! A file with other sizes than ours is asked at the real state, and its bet is taken for our nearest one.
//!
//! **With the same walk**: what each move is worth when all the others are one of the files ([`Room::leads`], what asking would say with no end of play-outs), somebody who learns to
//! beat a finished play ([`Room::attack`]), and what a play wins at a table ([`Room::value`]).

use std::borrow::Cow;
use std::cell::{Cell, OnceCell};
use std::collections::{HashMap, HashSet};
use std::io::{self, ErrorKind, Read, Write};
use std::ops::Range;
use std::sync::atomic::{AtomicU32, AtomicU64, AtomicU8, Ordering::Relaxed};
use std::sync::{Arc, Mutex, OnceLock, RwLock};
use std::time::{Duration, Instant};

use abstract_game::{preflop_class, BoardRows, Bucketer, TableNext};
use arena::mix;
use blueprint::{Book, Buckets, TableBlueprint};
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, Config, Deal, Rng, State, Street};

use crate::cards::eval_card;
use crate::preflop::{class_tables, CLASSES};

pub const SEATS: usize = 6;
const BIG: f32 = 100.0;
/// The chance that five cards out of the 42 that the others don't hold leave two given ones of them out.
const LEFT: f32 = (37.0 * 36.0) / (42.0 * 41.0);
/// What the file's play counts for in the average before anything is learned, in rounds: a hand that never comes there keeps the file's answer.
const START: f32 = 10.0;
/// From which visit on a place gets lists of its own, unless another number is asked for: most places are seen a few times and never again, and a list takes some 5 kB.
pub const OFTEN: u32 = 10;
/// After so many visits of a place the sums of its average are halved: an `f32` can't count much further than 16 million.
const HALVE: u32 = 1 << 21;
/// After so many the sums of leads move on to an `f64`.
const MOVE_ON: u32 = 1 << 16;
/// Rounds that are told together.
pub const BLOCK: u64 = 1000;

type Shared = Arc<dyn Strategy + Send + Sync>;
type File<B> = Arc<TableBlueprint<B>>;
/// A figure for each starting hand.
pub type Row = [f32; CLASSES];

/// Where a move before the flop leads: another of our places, a flop (the file's decision point), or an ending of the file's.
#[derive(Clone, Copy, Debug, PartialEq)]
pub enum Go {
    Place(u32),
    Flop(u32),
    End(u32),
}

/// A decision point of the file before the flop.
pub struct Place {
    pub node: u32,
    pub seat: usize,
    /// Seats from the button, as in the file.
    pub actions: Vec<Action>,
    pub next: Vec<Go>,
    pub line: Vec<Action>,
    /// What everybody has put in, and who has folded (a bit for each).
    paid: [u32; SEATS],
    gone: u8,
    pub raises: usize,
}

/// A play before the flop that doesn't change: by place, then starting hand, then move.
pub struct Fixed {
    rows: Vec<OnceLock<Box<[f32]>>>,
    /// How often a place was asked for that isn't among the rows yet (empty for a play that is known beforehand).
    asked: Vec<AtomicU8>,
    from: From,
}

/// The chances of a decision point's moves for a starting hand: how a file with our tree is read before the flop.
type Reads = Box<dyn Fn(u32, usize, &mut [f64]) + Send + Sync>;

enum From {
    /// A file with our tree, by decision point and starting hand.
    Same(Reads),
    /// Any other file of six.
    Other(Shared),
    /// Known beforehand; places that are missing are played as another play has them.
    Else(Arc<Fixed>),
}

/// One of the files that the others may be: its play before the flop, and who plays after it.
pub struct Mate<B> {
    pub name: String,
    pub before: Arc<Fixed>,
    after: After<B>,
}

/// Who plays after the flop: a file with our tree, or any other.
pub enum After<B> {
    Same(Arc<TableBlueprint<B>>),
    Other(Arc<dyn Strategy + Send + Sync>),
}

/// What one player learns.
pub struct Learned {
    spots: Vec<OnceLock<Box<Spot>>>,
    /// How often the moves of each place were tried.
    visits: Vec<AtomicU32>,
    /// From which visit on a place is learned; until then the file plays there.
    often: u32,
    /// It begins as our file, each move regretted by its chance times so many big blinds: where little is tried, the file's play stays.
    trust: f32,
    /// A round counts in the average by its number to this power: 0 all alike, 1 the later ones more.
    late: f32,
}

/// Written by several threads at once without waiting for each other: now and then one's figure is lost under another's, which is a little noise. One thread learns the same again.
struct Spot {
    regrets: Vec<Number>,
    sums: Vec<Number>,
}

/// An `f32` that several threads may read and write.
struct Number(AtomicU32);

impl Number {
    fn get(&self) -> f32 {
        f32::from_bits(self.0.load(Relaxed))
    }

    fn add(&self, x: f32) {
        self.0.store((self.get() + x).to_bits(), Relaxed);
    }
}

/// What each move was worth more than the file's own mix, among others who are all one file.
pub struct Leads {
    /// Which file ([`Room::print`]).
    mate: u64,
    /// The rounds that were played: seed, first, and the one after the last.
    played: Mutex<Vec<(u64, u64, u64)>>,
    spots: Vec<OnceLock<Box<Mutex<Lead>>>>,
    visits: Vec<AtomicU32>,
    often: u32,
}

struct Lead {
    /// By starting hand, then move: the sum of leads, and of their squares; and those of earlier visits once there are many.
    now: Vec<[f32; 2]>,
    before: Vec<[f64; 2]>,
    ways: Vec<f64>,
    visits: u32,
}

/// The cards that plays are compared on: so many rounds of a seed from the first on. `tell` hears what each play won in every [`BLOCK`] of rounds, in big blinds, as soon as it is full.
#[derive(Clone, Copy)]
pub struct Cards<'a> {
    pub seed: u64,
    pub first: u64,
    pub rounds: u64,
    pub tell: Option<Tell<'a>>,
}

pub type Tell<'a> = &'a (dyn Fn(u64, &[f64]) + Sync);

/// What several plays have won.
struct Tally<'a> {
    cards: Cards<'a>,
    /// By play: its sum, how much more than the first, and the squares of both.
    all: Mutex<Vec<[f64; 4]>>,
    /// The blocks that aren't full yet: how many rounds are in, and each play's sum.
    blocks: Mutex<HashMap<u64, (u64, Vec<f64>)>>,
}

/// Who sits in a chair in one round.
#[derive(Clone, Copy)]
pub enum Who<'a> {
    Learns(&'a Learned),
    Plays(&'a Fixed),
}

/// A table for one round: who sits where, and which file each plays after the flop (0 ours, otherwise a mate's number and one).
#[derive(Clone, Copy)]
pub struct Seats<'a> {
    pub who: usize,
    pub chairs: [Who<'a>; SEATS],
    pub after: [usize; SEATS],
}

/// The cards of a round.
struct Round {
    who: usize,
    hole: [[Card; 2]; SEATS],
    classes: [usize; SEATS],
    /// How many ways the seat can hold each class beside the others' cards, as a share of all its ways.
    ways: Row,
    dice: u64,
    dealt: OnceCell<Dealt>,
}

/// The cards after the flop.
struct Dealt {
    board: [Card; 5],
    /// A hand of each class that the board leaves, and how many it leaves, as a share of those before it over the chance of that.
    hands: [[Card; 2]; CLASSES],
    left: Row,
    strength: [u16; CLASSES],
    others: [u16; SEATS],
    /// Ours by street and class, looked up when they are asked for.
    buckets: [OnceCell<[u64; CLASSES]>; 3],
    /// The others' by file (0 ours), street and seat.
    theirs: Vec<[[Cell<u64>; SEATS]; 3]>,
}

const UNKNOWN: u64 = u64::MAX;

enum Goal<'a> {
    /// How many million rounds have been learned in.
    Learn(f32),
    Value,
    Leads(&'a Leads),
}

/// Our file's tree before the flop, and the files that the others may be.
pub struct Room<B = Arc<Buckets>> {
    pub ours: Arc<TableBlueprint<B>>,
    pub places: Vec<Place>,
    /// A line to each flop of the file's.
    flops: HashMap<u32, Vec<Action>>,
    /// Our file's bucket of each starting hand.
    buckets: [u64; CLASSES],
    hands: Vec<Vec<[Card; 2]>>,
    pub file: Arc<Fixed>,
    pub mates: Vec<Mate<B>>,
    config: Config,
    /// Our file's buckets of every hand on every board ([`Room::with_rows`]).
    boards: Option<BoardRows>,
    /// Flops played out.
    pub played: AtomicU64,
}

fn die(dice: u64, seat: usize, moves: usize) -> f64 {
    (mix(mix(dice, 100 + seat as u64), moves as u64) >> 11) as f64 / (1u64 << 53) as f64
}

fn drawn(chances: impl Iterator<Item = f32> + Clone, u: f64) -> usize {
    let mut left = u as f32 * chances.clone().sum::<f32>();
    let mut last = 0;
    for (i, p) in chances.enumerate() {
        if p > 0.0 {
            if left < p {
                return i;
            }
            last = i;
        }
        left -= p;
    }
    last
}

/// Each move in proportion to how much it is regretted, all alike when none is.
fn matched(regrets: &[Number], out: &mut [f32]) {
    out.iter_mut().zip(regrets).for_each(|(o, r)| *o = r.get().max(0.0));
    let all: f32 = out.iter().sum();
    out.iter_mut().for_each(|o| *o = if all > 0.0 { *o / all } else { 1.0 / regrets.len() as f32 });
}

/// The move on a list that is nearest to this one: an all-in stays one where it can.
fn nearest(actions: &[Action], action: Action, stack: u32) -> usize {
    if let Some(i) = actions.iter().position(|&a| a == action) {
        return i;
    }
    let raises = || actions.iter().enumerate().filter_map(|(i, a)| if let Action::RaiseTo(to) = a { Some((i, *to)) } else { None });
    let quiet = || actions.iter().position(|a| matches!(a, Action::Check | Action::Call)).unwrap_or(0);
    match action {
        Action::RaiseTo(to) => {
            let away = |x: u32| (f64::from(x) / f64::from(to)).ln().abs();
            let small = raises().filter(|r| r.1 < stack || to >= stack).min_by(|a, b| away(a.1).total_cmp(&away(b.1)));
            small.or(raises().next()).map_or_else(quiet, |r| r.0)
        }
        _ => quiet(),
    }
}

/// One of our files at the real table, and what it was seen to do before the flop.
struct Arm<B> {
    file: File<B>,
    /// By line: how often it was asked for, and from the third time on the answer.
    known: RwLock<HashMap<Vec<Action>, (u8, Option<Answer>)>>,
}

/// The moves, and by starting hand, then move, their chances.
type Answer = Arc<(Vec<Action>, Vec<f32>)>;

impl<'a> Cards<'a> {
    pub fn new(seed: u64, rounds: u64) -> Cards<'a> {
        Cards { seed, first: 0, rounds, tell: None }
    }
}

impl<'a> Tally<'a> {
    fn new(arms: usize, cards: Cards<'a>) -> Tally<'a> {
        Tally { cards, all: Mutex::new(vec![[0.0; 4]; arms]), blocks: Mutex::default() }
    }

    /// Adds a round: what each arm won.
    fn add(&self, round: u64, won: &[f64]) {
        for (sums, &x) in self.all.lock().unwrap().iter_mut().zip(won) {
            let d = x - won[0];
            [x, x * x, d, d * d].iter().zip(sums).for_each(|(v, s)| *s += v);
        }
        let Some(tell) = self.cards.tell else { return };
        let (block, last) = (round / BLOCK, self.cards.first + self.cards.rounds);
        let full = ((block + 1) * BLOCK).min(last) - (block * BLOCK).max(self.cards.first);
        let mut blocks = self.blocks.lock().unwrap();
        let its = blocks.entry(block).or_insert_with(|| (0, vec![0.0; won.len()]));
        its.0 += 1;
        its.1.iter_mut().zip(won).for_each(|(s, x)| *s += x);
        if its.0 == full {
            let its = blocks.remove(&block).expect("just there");
            tell(block, &its.1);
        }
    }

    /// The mean of each arm, and of how much more than the first, with their errors.
    fn said(self) -> Vec<[(f64, f64); 2]> {
        let n = self.cards.rounds as f64;
        let say = |sum: f64, square: f64| (sum / n, ((square / n - (sum / n).powi(2)).max(0.0) / n).sqrt());
        self.all.into_inner().unwrap().iter().map(|s| [say(s[0], s[1]), say(s[2], s[3])]).collect()
    }
}

impl Learned {
    pub fn new(places: usize, trust: f32) -> Learned {
        Learned { spots: (0..places).map(|_| OnceLock::new()).collect(), visits: (0..places).map(|_| AtomicU32::new(0)).collect(), often: OFTEN, trust, late: 0.0 }
    }

    /// Later rounds count more in the average, by their number to this power.
    pub fn late(mut self, late: f32) -> Learned {
        self.late = late;
        self
    }

    /// A place is learned from this visit on, no longer from the 10th ([`OFTEN`]).
    pub fn from_visit(mut self, often: u32) -> Learned {
        self.often = often;
        self
    }

    /// A place where something is learned already; anywhere else the file plays.
    fn at(&self, place: u32) -> Option<&Spot> {
        self.spots[place as usize].get().map(|s| &**s)
    }

    /// The place's moves were tried: its lists, once that has happened often.
    fn tried<B: Bucketer + Send + Sync + 'static>(&self, room: &Room<B>, place: u32) -> Option<&Spot> {
        let visits = self.visits[place as usize].fetch_add(1, Relaxed) + 1;
        if visits < self.often {
            return None;
        }
        let spot = self.spots[place as usize].get_or_init(|| {
            let file = room.chances(&room.file, place);
            let times = |x: f32| file.iter().map(|p| Number(AtomicU32::new((p * x).to_bits()))).collect();
            Box::new(Spot { regrets: times(self.trust), sums: times(START) })
        });
        if visits % HALVE == 0 {
            spot.sums.iter().for_each(|s| s.add(-0.5 * s.get()));
        }
        Some(spot)
    }

    /// The places where something was tried, where at least `least` times, and those with lists of their own.
    pub fn places(&self, least: u32) -> [usize; 3] {
        let visits = |least: u32| self.visits.iter().filter(|v| v.load(Relaxed) >= least).count();
        [visits(1), visits(least), self.spots.iter().filter(|s| s.get().is_some()).count()]
    }

    /// What was learned: the average over all rounds. Where the moves were tried fewer than `least` times, and for a hand that has hardly ever come there, the other play stands.
    pub fn average(&self, least: u32, other: &Arc<Fixed>) -> Fixed {
        let rows = self.spots.iter().zip(&self.visits).map(|(spot, visits)| {
            let cell = OnceLock::new();
            if let Some(spot) = spot.get().filter(|_| visits.load(Relaxed) >= least) {
                let mut row: Vec<f32> = spot.sums.iter().map(Number::get).collect();
                let k = row.len() / CLASSES;
                row.chunks_exact_mut(k).for_each(|r| {
                    let all: f32 = r.iter().sum();
                    r.iter_mut().for_each(|p| *p /= all);
                });
                let _ = cell.set(row.into_boxed_slice());
            }
            cell
        });
        Fixed { rows: rows.collect(), asked: vec![], from: From::Else(Arc::clone(other)) }
    }

    /// How much the player could at most have won more in a hand by always making the best move of hindsight, in big blinds a hundred hands; `rounds`: how many it learned in.
    pub fn regret(&self, rounds: f64) -> f64 {
        let combos = &class_tables().combos;
        let all: f64 = self.spots.iter().filter_map(|s| s.get()).map(|spot| {
            let k = spot.regrets.len() / CLASSES;
            let best = |row: &[Number]| f64::from(row.iter().fold(0f32, |m, r| m.max(r.get())));
            spot.regrets.chunks_exact(k).zip(combos).map(|(row, n)| n / 1326.0 * best(row)).sum::<f64>()
        }).sum();
        100.0 * all / rounds.max(1.0)
    }
}

impl Leads {
    /// `mate`: the print of the file that the others are ([`Room::print`]).
    pub fn new(places: usize, mate: u64) -> Leads {
        Leads { mate, played: Mutex::default(), spots: (0..places).map(|_| OnceLock::new()).collect(), visits: (0..places).map(|_| AtomicU32::new(0)).collect(), often: OFTEN }
    }

    /// The sums begin with this visit of a place, no longer with the 10th ([`OFTEN`]).
    pub fn from_visit(mut self, often: u32) -> Leads {
        self.often = often;
        self
    }

    pub fn mate(&self) -> u64 {
        self.mate
    }

    /// The places that have sums.
    pub fn places(&self) -> usize {
        self.spots.iter().filter(|s| s.get().is_some()).count()
    }

    /// A round at a place: how much more each move won with each hand than the mix.
    fn add(&self, place: u32, ways: &Row, values: &[Row], mean: &Row) {
        if self.visits[place as usize].fetch_add(1, Relaxed) + 1 < self.often {
            return;
        }
        let k = values.len();
        let mut spot = self.spots[place as usize].get_or_init(|| Box::new(Mutex::new(Lead::new(k)))).lock().unwrap();
        spot.visits += 1;
        for c in 0..CLASSES {
            spot.ways[c] += f64::from(ways[c]);
            for (sums, v) in spot.now[c * k..].iter_mut().zip(values) {
                let x = v[c] - mean[c];
                *sums = [sums[0] + ways[c] * x, sums[1] + ways[c] * x * x];
            }
        }
        if spot.visits % MOVE_ON == 0 {
            spot.move_on();
        }
    }

    /// The mean lead of each move with a hand, and the square of its error. `None`: tried fewer than `least` times.
    pub fn of(&self, place: u32, class: usize, least: u32) -> Option<Vec<(f64, f64)>> {
        let spot = self.spots[place as usize].get()?.lock().unwrap();
        let k = spot.now.len() / CLASSES;
        let n = spot.ways[class];
        (spot.visits >= least && n > 0.0).then(|| {
            (class * k..(class + 1) * k).map(|i| {
                let [sum, square] = spot.sums(i);
                let mean = sum / n;
                (mean, (square / n - mean * mean).max(0.0) / n)
            }).collect()
        })
    }

    /// Adds a share of the same mate's leads that was worked out elsewhere, on other cards.
    pub fn join(&mut self, other: Leads) -> Result<(), String> {
        if self.mate != other.mate || self.spots.len() != other.spots.len() {
            return Err("the leads among another file, or in another tree".into());
        }
        let (mine, its) = (self.played.get_mut().unwrap(), other.played.into_inner().unwrap());
        if let Some((a, _)) = its.iter().flat_map(|a| mine.iter().map(move |b| (a, b))).find(|(a, b)| a.0 == b.0 && a.1 < b.2 && b.1 < a.2) {
            return Err(format!("two shares hold the same cards: seed {}, from round {}", a.0, a.1));
        }
        mine.extend(its);
        for (mine, its) in self.spots.iter_mut().zip(other.spots) {
            let Some(its) = its.into_inner() else { continue };
            let Some(mine) = mine.get_mut() else {
                let _ = mine.set(its);
                continue;
            };
            let (mine, mut its) = (mine.get_mut().unwrap(), its.into_inner().unwrap());
            [&mut *mine, &mut its].into_iter().for_each(Lead::move_on);
            mine.before.iter_mut().zip(&its.before).for_each(|(a, b)| *a = [a[0] + b[0], a[1] + b[1]]);
            mine.ways.iter_mut().zip(&its.ways).for_each(|(a, b)| *a += b);
            mine.visits += its.visits;
        }
        Ok(())
    }

    /// The mate, the rounds, and the sums of each place that was tried at least `least` times: 169 hands' ways, then by hand and move the leads and their squares. Some 5 kB a place.
    pub fn write(&self, out: &mut impl Write, least: u32) -> io::Result<()> {
        let played = self.played.lock().unwrap();
        let places = || self.spots.iter().enumerate().filter_map(|(i, s)| Some((i, s.get()?.lock().unwrap()))).filter(|(_, s)| s.visits >= least);
        out.write_all(&self.mate.to_le_bytes())?;
        for n in [self.spots.len(), played.len(), places().count()] {
            out.write_all(&(n as u32).to_le_bytes())?;
        }
        for x in played.iter().flat_map(|p| [p.0, p.1, p.2]) {
            out.write_all(&x.to_le_bytes())?;
        }
        for (place, spot) in places() {
            let k = spot.now.len() / CLASSES;
            for n in [place as u32, spot.visits, k as u32] {
                out.write_all(&n.to_le_bytes())?;
            }
            for x in spot.ways.iter().copied().chain((0..spot.now.len()).flat_map(|i| spot.sums(i))) {
                out.write_all(&(x as f32).to_le_bytes())?;
            }
        }
        Ok(())
    }

    /// Those written by [`Leads::write`] in a tree with so many places; `None` at the end of the file.
    pub fn read(from: &mut impl Read, places: usize) -> io::Result<Option<Leads>> {
        let mut mate = [0; 8];
        match from.read_exact(&mut mate) {
            Err(e) if e.kind() == ErrorKind::UnexpectedEof => return Ok(None),
            x => x?,
        }
        let (its, played, count) = (four(from)? as usize, four(from)?, four(from)?);
        let wrong = || io::Error::new(ErrorKind::InvalidData, "the leads in another tree, or none at all");
        if its != places {
            return Err(wrong());
        }
        let mut all = Leads::new(places, u64::from_le_bytes(mate));
        for _ in 0..played {
            let mut x = [0u64; 3];
            for x in &mut x {
                *x = u64::from(four(from)?) | u64::from(four(from)?) << 32;
            }
            all.played.get_mut().unwrap().push((x[0], x[1], x[2]));
        }
        for _ in 0..count {
            let (place, visits, k) = (four(from)? as usize, four(from)?, four(from)? as usize);
            if place >= places || k > 16 {
                return Err(wrong());
            }
            let mut number = || Ok::<f32, io::Error>(f32::from_bits(four(from)?));
            let mut spot = Lead { visits, ..Lead::new(k) };
            for w in &mut spot.ways {
                *w = f64::from(number()?);
            }
            for s in &mut spot.now {
                *s = [number()?, number()?];
            }
            all.spots[place].set(Box::new(Mutex::new(spot))).map_err(|_| wrong())?;
        }
        Ok(Some(all))
    }
}

fn four(from: &mut impl Read) -> io::Result<u32> {
    let mut x = [0; 4];
    from.read_exact(&mut x)?;
    Ok(u32::from_le_bytes(x))
}

impl Lead {
    fn new(k: usize) -> Lead {
        Lead { now: vec![[0.0; 2]; CLASSES * k], before: vec![], ways: vec![0.0; CLASSES], visits: 0 }
    }

    fn sums(&self, i: usize) -> [f64; 2] {
        let (now, before) = (self.now[i], self.before.get(i).copied().unwrap_or_default());
        [f64::from(now[0]) + before[0], f64::from(now[1]) + before[1]]
    }

    fn move_on(&mut self) {
        self.before = (0..self.now.len()).map(|i| self.sums(i)).collect();
        self.now.fill([0.0; 2]);
    }
}

impl Fixed {
    /// A play that is another one but where `rows` says something: by place, every starting hand's chances.
    pub fn with(other: &Arc<Fixed>, rows: HashMap<u32, Vec<f32>>) -> Fixed {
        let cells: Vec<OnceLock<Box<[f32]>>> = (0..other.rows.len()).map(|_| OnceLock::new()).collect();
        for (place, row) in rows {
            let _ = cells[place as usize].set(row.into_boxed_slice());
        }
        Fixed { rows: cells, asked: vec![], from: From::Else(Arc::clone(other)) }
    }

    /// Whether a place that isn't among the rows is asked for so often that it should be.
    fn often(&self, place: u32) -> bool {
        u32::from(self.asked[place as usize].fetch_add(1, Relaxed)) + 1 >= OFTEN
    }

    /// The places where it says something itself.
    pub fn own(&self) -> impl Iterator<Item = (u32, &[f32])> {
        self.rows.iter().enumerate().filter_map(|(i, r)| r.get().map(|r| (i as u32, &r[..])))
    }
}

impl Room {
    /// The mates by their names ([`crate::agents::strategy`]).
    pub fn named(ours: Arc<TableBlueprint<Arc<Buckets>>>, mates: &[String]) -> Result<Room, String> {
        let its = mates.iter().map(|name| {
            let its = crate::agents::strategy(name)?;
            let same = its.table.filter(|t| t.game().menus() == ours.game().menus() && t.game().tree().len() == ours.game().tree().len());
            Ok((name.clone(), same.map_or(After::Other(its.strategy), After::Same)))
        });
        let mates = its.collect::<Result<_, String>>()?;
        Room::new(ours, mates)
    }
}

/// How one of our files is read before the flop, by a hand of each class.
fn reads<B: Bucketer + Send + Sync + 'static>(file: &File<B>, hands: &[Vec<[Card; 2]>]) -> From {
    let (file, buckets) = (Arc::clone(file), hands.iter().map(|h| file.game().bucketer().bucket(h[0], &[])).collect::<Vec<_>>());
    From::Same(Box::new(move |node, class, out| file.strategy_into(node, buckets[class], out)))
}

impl<B: Bucketer + Send + Sync + 'static> Room<B> {
    /// `mates`: what each of the others may be. A file with our tree is read along it.
    pub fn new(ours: Arc<TableBlueprint<B>>, mates: Vec<(String, After<B>)>) -> Result<Room<B>, String> {
        let tree = ours.game().tree();
        let root = abstract_game::table_root(ours.game().players(), ours.game().stack_bb()).map_err(|e| format!("{e:?}"))?;
        if ours.game().players() != SEATS {
            return Err("a file for six players".into());
        }
        let (mut places, mut flops, mut left) = (Vec::new(), HashMap::new(), vec![(0u32, root.clone(), None::<(usize, usize)>)]);
        while let Some((node, state, from)) = left.pop() {
            let here = places.len() as u32;
            if let Some((place, i)) = from {
                let before: &mut Place = &mut places[place];
                before.next[i] = Go::Place(here);
            }
            let actions: Vec<Action> = tree.actions(node).collect();
            let line: Vec<Action> = state.history().iter().map(|m| m.action).collect();
            let mut next = Vec::new();
            for (i, &action) in actions.iter().enumerate() {
                let mut s = state.clone();
                s.apply(action).map_err(|e| format!("{e:?}"))?;
                next.push(match tree.next(node, i) {
                    TableNext::End(e) => Go::End(e),
                    TableNext::Node(n) if tree.node(n).street == Street::Preflop => {
                        left.push((n, s, Some((here as usize, i))));
                        Go::Place(u32::MAX)
                    }
                    TableNext::Node(n) => {
                        flops.entry(n).or_insert_with(|| s.history().iter().map(|m| m.action).collect());
                        Go::Flop(n)
                    }
                });
            }
            places.push(Place {
                node,
                seat: tree.node(node).player as usize,
                actions,
                next,
                raises: line.iter().filter(|a| matches!(a, Action::RaiseTo(_))).count(),
                line,
                paid: std::array::from_fn(|s| state.committed()[s]),
                gone: (0..SEATS).filter(|&s| state.is_folded(s)).fold(0, |m, s| m | 1 << s),
            });
        }
        let mut hands = vec![vec![]; CLASSES];
        (0..lbr::NUM_COMBOS).map(lbr::combo_cards).for_each(|c| hands[preflop_class(c) as usize].push(c));
        let buckets = std::array::from_fn(|c| ours.game().bucketer().bucket(hands[c][0], &[]));
        if buckets.iter().collect::<HashSet<_>>().len() != CLASSES {
            return Err("a file that knows every starting hand by itself".into());
        }
        let n = places.len();
        let fixed = |from| Arc::new(Fixed { rows: (0..n).map(|_| OnceLock::new()).collect(), asked: (0..n).map(|_| AtomicU8::new(0)).collect(), from });
        let mates = mates.into_iter().map(|(name, after)| Mate {
            name,
            before: fixed(match &after {
                After::Same(t) => reads(t, &hands),
                After::Other(s) => From::Other(s.clone()),
            }),
            after,
        }).collect();
        let stack = root.starting_stacks()[0];
        let config = Config::new(&[stack; SEATS], root.small_blind(), root.big_blind(), 0, 0).map_err(|e| format!("{e:?}"))?;
        Ok(Room { file: fixed(reads(&ours, &hands)), places, flops, buckets, hands, mates, config, boards: None, played: AtomicU64::new(0), ours })
    }

    /// Works out our file's buckets of every hand on every board beforehand: some 400 MB, and all hands on one board are then looked up in a moment.
    pub fn with_rows(mut self, threads: usize) -> Room<B> {
        self.boards = Some(BoardRows::build(self.ours.game().bucketer(), threads));
        self
    }

    /// Our buckets on a street of every starting hand that the board leaves, looked up together when the first is asked for.
    fn own<'a>(&self, d: &'a Dealt, street: usize) -> &'a [u64; CLASSES] {
        d.buckets[street].get_or_init(|| {
            let (board, mut out) = (&d.board[..3 + street], [UNKNOWN; CLASSES]);
            let there = || (0..CLASSES).filter(|&c| d.left[c] > 0.0);
            match &self.boards {
                Some(rows) => {
                    let mut at = [0usize; CLASSES];
                    there().enumerate().for_each(|(i, c)| at[i] = c);
                    rows.buckets(there().map(|c| d.hands[c]), board, |i, b| out[at[i]] = b);
                }
                None => there().for_each(|c| out[c] = self.ours.game().bucketer().bucket(d.hands[c], board)),
            }
            out
        })
    }

    /// Which of them have our own tree.
    pub fn alike(&self) -> Vec<bool> {
        self.mates.iter().map(|m| matches!(m.after, After::Same(_))).collect()
    }

    /// The chances of a play at a place, by starting hand, then move.
    pub fn chances<'a>(&'a self, play: &'a Fixed, place: u32) -> Cow<'a, [f32]> {
        if let Some(row) = play.rows[place as usize].get() {
            return Cow::Borrowed(row);
        }
        if let From::Else(other) = &play.from {
            return self.chances(other, place);
        }
        let new = || {
            let mut out = vec![0f32; CLASSES * self.places[place as usize].actions.len()];
            self.ask(play, place, 0..CLASSES, &mut out);
            out
        };
        if play.often(place) { Cow::Borrowed(play.rows[place as usize].get_or_init(|| new().into())) } else { Cow::Owned(new()) }
    }

    /// The same for one starting hand.
    fn one(&self, play: &Fixed, place: u32, class: usize, out: &mut [f32]) {
        let k = out.len();
        if let (None, From::Else(other)) = (play.rows[place as usize].get(), &play.from) {
            return self.one(other, place, class, out);
        }
        if play.rows[place as usize].get().is_some() || play.often(place) {
            return out.copy_from_slice(&self.chances(play, place)[class * k..][..k]);
        }
        self.ask(play, place, class..class + 1, out);
    }

    /// What a file does at a place with each of these starting hands.
    fn ask(&self, play: &Fixed, place: u32, classes: Range<usize>, out: &mut [f32]) {
        let at = &self.places[place as usize];
        let k = at.actions.len();
        match &play.from {
            From::Same(read) => {
                let mut probs = [0f64; 16];
                for (c, row) in classes.zip(out.chunks_exact_mut(k)) {
                    read(at.node, c, &mut probs[..k]);
                    row.iter_mut().zip(probs).for_each(|(o, p)| *o = p as f32);
                }
            }
            From::Other(s) => {
                let state = self.state(&at.line, None);
                let (public, mut probs) = (PublicState::new(&state), ActionProbs::new());
                let stack = self.config.stacks()[0];
                out.fill(0.0);
                for (c, row) in classes.zip(out.chunks_exact_mut(k)) {
                    probs.clear();
                    s.action_probs(&public, self.hands[c][0], &mut probs);
                    probs.as_slice().iter().for_each(|&(a, p)| row[nearest(&at.actions, a, stack)] += p as f32);
                }
            }
            From::Else(_) => unreachable!("answered by the other"),
        }
    }

    /// A number for a mate's play before the flop, made of what it does at the first places: the same file has the same everywhere.
    pub fn print(&self, mate: usize) -> u64 {
        let its = |p: u32| self.chances(&self.mates[mate].before, p).into_owned();
        (0..self.places.len().min(8) as u32).flat_map(its).fold(0, |all, x| mix(all, u64::from(x.to_bits())))
    }

    fn state(&self, line: &[Action], cards: Option<(&[[Card; 2]; SEATS], [Card; 5])>) -> State {
        let mut state = match cards {
            Some((hole, board)) => State::new(&self.config, Deal::new(hole, board).expect("no card twice")).expect("a table"),
            None => State::from_seed(&self.config, 1),
        };
        line.iter().for_each(|&a| state.apply(a).expect("a line of the tree"));
        state
    }

    fn round(&self, dice: u64, who: usize) -> Round {
        let state = State::from_seed(&self.config, dice);
        let hole: [[Card; 2]; SEATS] = std::array::from_fn(|s| state.hole_cards(s));
        let mut out = [false; 52];
        (0..SEATS).filter(|&s| s != who).flat_map(|s| hole[s]).for_each(|c| out[c as usize] = true);
        let mut ways = [0f32; CLASSES];
        for a in 0..52u8 {
            for b in (0..a).filter(|&b| !out[a as usize] && !out[b as usize]) {
                ways[preflop_class([a, b]) as usize] += 1.0;
            }
        }
        ways.iter_mut().zip(&class_tables().combos).for_each(|(w, &n)| *w /= n as f32);
        Round { who, hole, classes: hole.map(|h| preflop_class(h) as usize), ways, dice, dealt: OnceCell::new() }
    }

    /// Our rounds `first..`, until `rounds` are done or the time is over, on so many threads; how far it came.
    fn run(&self, first: u64, rounds: u64, time: Duration, threads: usize, one: impl Fn(u64) + Sync) -> u64 {
        let (next, from) = (AtomicU64::new(first), Instant::now());
        std::thread::scope(|s| {
            for _ in 0..threads {
                s.spawn(|| loop {
                    let round = next.fetch_add(1, Relaxed);
                    if round >= first + rounds || from.elapsed() > time {
                        next.fetch_sub(1, Relaxed);
                        break;
                    }
                    one(round);
                });
            }
        });
        next.load(Relaxed)
    }

    /// Our play leans: `hero` learns in a chair that is drawn, each of the others is one of the mates with chance `p` for the hand, and else a free player who learns too (`free` by our seat). Returns how far
    /// it came.
    #[allow(clippy::too_many_arguments)]
    pub fn lean(&self, hero: &Learned, free: &[Learned], p: f64, seed: u64, first: u64, rounds: u64, time: Duration, threads: usize) -> u64 {
        assert_eq!(free.len(), SEATS);
        self.run(first, rounds, time, threads, |round| {
            let dice = mix(mix(seed, 0x626f_6f6b), round);
            let coin = |k: usize| die(dice, 50, k);
            let us = (coin(0) * SEATS as f64) as usize;
            let mate: [Option<usize>; SEATS] = std::array::from_fn(|s| (s != us && coin(10 + s) < p).then(|| (coin(20 + s) * self.mates.len() as f64) as usize));
            let frees: Vec<usize> = (0..SEATS).filter(|&s| s != us && mate[s].is_none()).collect();
            let who = if frees.is_empty() || coin(1) < 0.5 { us } else { frees[(coin(2) * frees.len() as f64) as usize] };
            let chairs = std::array::from_fn(|s| match mate[s] {
                _ if s == us => Who::Learns(hero),
                Some(m) => Who::Plays(&self.mates[m].before),
                None => Who::Learns(&free[us]),
            });
            let seats = Seats { who, chairs, after: std::array::from_fn(|s| mate[s].map_or(0, |m| m + 1)) };
            let r = self.round(dice, who);
            self.walk(&r, &seats, &Goal::Learn((round + 1) as f32 / 1e6), 0, &[1.0; CLASSES]);
        })
    }

    /// Somebody learns to beat a finished play. `alone`: one of ours sits among four of the mates, drawn anew, and he knows which chair it is (`him` by our seat); otherwise all five are ours
    /// (`him[0]` alone is used).
    #[allow(clippy::too_many_arguments)]
    pub fn attack(&self, him: &[Learned], play: &Fixed, alone: bool, seed: u64, first: u64, rounds: u64, time: Duration, threads: usize) -> u64 {
        self.run(first, rounds, time, threads, |round| {
            let dice = mix(mix(seed, 0x6174_746b), round);
            let (who, us, mate) = self.against(dice, alone);
            let chairs = std::array::from_fn(|s| match mate[s] {
                _ if s == who => Who::Learns(&him[if alone { us } else { 0 }]),
                Some(m) => Who::Plays(&self.mates[m].before),
                None => Who::Plays(play),
            });
            let seats = Seats { who, chairs, after: std::array::from_fn(|s| mate[s].map_or(0, |m| m + 1)) };
            let r = self.round(dice, who);
            self.walk(&r, &seats, &Goal::Learn((round + 1) as f32 / 1e6), 0, &[1.0; CLASSES]);
        })
    }

    /// His chair, ours, and who of the others is which mate.
    fn against(&self, dice: u64, alone: bool) -> (usize, usize, [Option<usize>; SEATS]) {
        let coin = |k: usize| die(dice, 50, k);
        let who = (coin(0) * SEATS as f64) as usize;
        let us = (who + 1 + (coin(1) * (SEATS - 1) as f64) as usize) % SEATS;
        (who, us, std::array::from_fn(|s| (alone && s != who && s != us).then(|| (coin(20 + s) * self.mates.len() as f64) as usize)))
    }

    /// What each move of our file's is worth more than its mix when all others are this mate.
    #[allow(clippy::too_many_arguments)]
    pub fn leads(&self, leads: &Leads, mate: usize, seed: u64, first: u64, rounds: u64, time: Duration, threads: usize) -> u64 {
        let done = self.run(first, rounds, time, threads, |round| {
            let dice = mix(mix(seed, 0x6c65_6164 ^ leads.mate), round);
            let us = (die(dice, 50, 0) * SEATS as f64) as usize;
            let chairs = std::array::from_fn(|s| Who::Plays(if s == us { &*self.file } else { &*self.mates[mate].before }));
            let seats = Seats { who: us, chairs, after: std::array::from_fn(|s| if s == us { 0 } else { mate + 1 }) };
            let r = self.round(dice, us);
            self.walk(&r, &seats, &Goal::Leads(leads), 0, &[1.0; CLASSES]);
        });
        leads.played.lock().unwrap().push((seed, first, done));
        done
    }

    /// What several plays win at the same cards, in big blinds a hand, and each less the first, with their errors. `table`: who sits at each arm's table in a round, given its dice. The chair that counts has to be the same for all.
    pub fn value<'a>(&'a self, arms: usize, table: impl Fn(u64, usize) -> Seats<'a> + Sync, cards: Cards<'_>, threads: usize) -> Vec<[(f64, f64); 2]> {
        let all = Tally::new(arms, cards);
        self.run(cards.first, cards.rounds, Duration::from_secs(1 << 30), threads, |round| {
            let dice = mix(mix(cards.seed, 0x7661_6c75), round);
            let who = table(dice, 0).who;
            let r = self.round(dice, who);
            let won: Vec<f64> = (0..arms).map(|a| {
                let seats = table(dice, a);
                assert_eq!(seats.who, who);
                self.mean(&r, &self.walk(&r, &seats, &Goal::Value, 0, &[1.0; CLASSES]))
            }).collect();
            all.add(round, &won);
        });
        all.said()
    }

    /// What several files of ours win, each alone at the real table among five of one stranger who bets his own sizes, at the same cards: big blinds a hand, and each less the first, with their errors.
    /// The arms are our file with different books: every hand of ours is played at once, each move before the flop by its chance and each after it drawn.
    pub fn table(&self, arms: &[Arc<TableBlueprint<B>>], five: &Shared, cards: Cards<'_>, threads: usize) -> Vec<[(f64, f64); 2]> {
        let arms: Vec<Arm<B>> = arms.iter().map(|t| Arm { file: t.clone(), known: RwLock::default() }).collect();
        let all = Tally::new(arms.len(), cards);
        self.run(cards.first, cards.rounds, Duration::from_secs(1 << 30), threads, |round| {
            let dice = mix(mix(cards.seed, 0x7265_616c), round);
            let r = self.round(dice, (die(dice, 50, 0) * SEATS as f64) as usize);
            let d = self.dealt(&r);
            let state = self.state(&[], Some((&self.strange(&r, d), d.board)));
            let won: Vec<f64> = arms.iter().map(|arm| {
                let mut out = [0f32; CLASSES];
                self.real(&r, d, arm, five, &state, &[1.0; CLASSES], &mut out);
                self.mean(&r, &out)
            }).collect();
            all.add(round, &won);
        });
        all.said()
    }

    /// The mean over the seat's hands.
    fn mean(&self, r: &Round, won: &Row) -> f64 {
        let each = || r.ways.iter().zip(&class_tables().combos).map(|(w, c)| f64::from(*w) * c);
        won.iter().zip(each()).map(|(v, n)| f64::from(*v) * n).sum::<f64>() / each().sum::<f64>()
    }

    /// The hands at the table, with any two cards that nobody else has in the seat's own place.
    fn strange(&self, r: &Round, d: &Dealt) -> [[Card; 2]; SEATS] {
        let mut free = (0..52u8).filter(|c| !d.board.contains(c) && !(0..SEATS).any(|s| s != r.who && r.hole[s].contains(c)));
        let mut hole = r.hole;
        hole[r.who] = [free.next().expect("a card"), free.next().expect("a card")];
        hole
    }

    /// From a real state to the end. `come`: how much each hand of the seat counts here.
    #[allow(clippy::too_many_arguments)]
    fn real(&self, r: &Round, d: &Dealt, arm: &Arm<B>, five: &Shared, state: &State, come: &Row, out: &mut Row) {
        let (who, moves) = (r.who, state.history().len());
        let paid = state.committed()[who] as f32 / BIG;
        if state.is_folded(who) {
            return out.iter_mut().zip(come).for_each(|(o, c)| *o -= c * paid);
        }
        let Some(seat) = state.current_player() else {
            let others: Vec<usize> = (0..SEATS).filter(|&s| s != who && !state.is_folded(s)).collect();
            let pot = state.committed().iter().sum::<u32>() as f32 / BIG;
            let best = others.iter().map(|&s| d.others[s]).max().unwrap_or(0);
            let split = pot / (1 + others.iter().filter(|&&s| d.others[s] == best).count()) as f32;
            for c in (0..CLASSES).filter(|&c| come[c] > 0.0) {
                out[c] += come[c] * (if others.is_empty() || d.strength[c] > best { pot } else if d.strength[c] == best { split } else { 0.0 } - paid);
            }
            return;
        };
        let before = state.street() == Street::Preflop;
        let mut go = |action: Action, come: &Row| {
            let mut next = state.clone();
            next.apply(action).expect("a legal move");
            // The cards on the table leave out some of the seat's hands as soon as they count.
            let shown = before && (next.street() != Street::Preflop || next.current_player().is_none() && (0..SEATS).filter(|&s| !next.is_folded(s)).count() > 1);
            let left: Row = if shown && !next.is_folded(who) { std::array::from_fn(|c| come[c] * d.left[c]) } else { *come };
            self.real(r, d, arm, five, &next, &left, out);
        };
        let public = PublicState::new(state);
        if seat != who {
            let mut probs = ActionProbs::new();
            five.action_probs(&public, r.hole[seat], &mut probs);
            let action = probs.sample(die(r.dice, 10 + seat, moves)).expect("a play");
            return go(action, come);
        }
        if before {
            let (actions, rows) = &*self.known(arm, state);
            let k = actions.len();
            for (i, &action) in actions.iter().enumerate() {
                let next: Row = std::array::from_fn(|c| come[c] * rows[c * k + i]);
                if next.iter().any(|&x| x > 0.0) {
                    go(action, &next);
                }
            }
            return;
        }
        let alive: Vec<usize> = (0..CLASSES).filter(|&c| come[c] > 0.0).collect();
        let hands: Vec<[Card; 2]> = alive.iter().map(|&c| d.hands[c]).collect();
        let u = die(r.dice, 10 + seat, moves);
        let mut moves: Vec<(Action, Row)> = Vec::new();
        let mut take = |action: Action, c: usize| {
            let at = moves.iter().position(|m| m.0 == action).unwrap_or_else(|| {
                moves.push((action, [0.0; CLASSES]));
                moves.len() - 1
            });
            moves[at].1[c] = come[c];
        };
        match arm.file.menu_at(&public) {
            Some(actions) => {
                let chances: Vec<Vec<f64>> = actions.iter().map(|&a| {
                    let mut row = vec![0.0; hands.len()];
                    arm.file.action_prob_for_range(&public, a, &hands, &mut row);
                    row
                }).collect();
                alive.iter().enumerate().for_each(|(h, &c)| take(actions[drawn(chances.iter().map(|row| row[h] as f32), u)], c));
            }
            None => alive.iter().zip(&hands).for_each(|(&c, &hand)| {
                let mut probs = ActionProbs::new();
                arm.file.action_probs(&public, hand, &mut probs);
                take(probs.sample(u).expect("a play"), c);
            }),
        }
        moves.iter().for_each(|(action, come)| go(*action, come));
    }

    /// What an arm does before the flop with every starting hand: its moves, and by hand, then move, their chances.
    fn known(&self, arm: &Arm<B>, state: &State) -> Answer {
        let line: Vec<Action> = state.history().iter().map(|m| m.action).collect();
        if let Some((_, Some(x))) = arm.known.read().unwrap().get(&line) {
            return Arc::clone(x);
        }
        let (public, mut each, mut actions) = (PublicState::new(state), Vec::new(), Vec::new());
        for hands in &self.hands {
            let mut probs = ActionProbs::new();
            arm.file.action_probs(&public, hands[0], &mut probs);
            probs.as_slice().iter().filter(|x| !actions.contains(&x.0)).map(|x| x.0).collect::<Vec<_>>().into_iter().for_each(|a| if !actions.contains(&a) { actions.push(a) });
            each.push(probs);
        }
        let rows = each.iter().flat_map(|p| actions.iter().map(|&a| p.prob(a) as f32).collect::<Vec<_>>()).collect();
        let new = Arc::new((actions, rows));
        let mut known = arm.known.write().unwrap();
        let its = known.entry(line).or_default();
        its.0 = its.0.saturating_add(1);
        if its.0 >= 3 {
            its.1 = Some(Arc::clone(&new));
        }
        new
    }

    /// An attacker's table for [`Room::value`]: as [`Room::attack`] seats them, with him playing what he has learned.
    pub fn attacked<'a>(&'a self, dice: u64, him: &'a [Fixed], play: &'a Fixed, alone: bool) -> Seats<'a> {
        let (who, us, mate) = self.against(dice, alone);
        let chairs = std::array::from_fn(|s| match mate[s] {
            _ if s == who => Who::Plays(&him[if alone { us } else { 0 }]),
            Some(m) => Who::Plays(&*self.mates[m].before),
            None => Who::Plays(play),
        });
        Seats { who, chairs, after: std::array::from_fn(|s| mate[s].map_or(0, |m| m + 1)) }
    }

    /// The same table, but the chair that counts is ours: what he costs us.
    pub fn facing<'a>(&'a self, dice: u64, him: &'a [Fixed], play: &'a Fixed, alone: bool) -> Seats<'a> {
        Seats { who: self.against(dice, alone).1, ..self.attacked(dice, him, play, alone) }
    }

    /// A play of ours alone among five of the mates, drawn anew each (`only`: all of them this one).
    pub fn among<'a>(&'a self, dice: u64, play: &'a Fixed, only: Option<usize>) -> Seats<'a> {
        let coin = |k: usize| die(dice, 50, k);
        let us = (coin(0) * SEATS as f64) as usize;
        let mate: [usize; SEATS] = std::array::from_fn(|s| only.unwrap_or((coin(20 + s) * self.mates.len() as f64) as usize));
        let chairs = std::array::from_fn(|s| Who::Plays(if s == us { play } else { &*self.mates[mate[s]].before }));
        Seats { who: us, chairs, after: std::array::from_fn(|s| if s == us { 0 } else { mate[s] + 1 }) }
    }

    /// What the seat wins from a place on with each starting hand, in big blinds. `way`: how it plays its way here with each.
    fn walk(&self, r: &Round, seats: &Seats<'_>, goal: &Goal<'_>, place: u32, way: &Row) -> Row {
        let at = &self.places[place as usize];
        let k = at.actions.len();
        if at.seat != r.who {
            let (c, u) = (r.classes[at.seat], die(r.dice, at.seat, at.line.len()));
            let mut now = [0f32; 16];
            let i = match seats.chairs[at.seat] {
                Who::Learns(l) if l.at(place).is_some() => {
                    matched(&l.at(place).expect("just there").regrets[c * k..][..k], &mut now[..k]);
                    drawn(now[..k].iter().copied(), u)
                }
                who => {
                    self.one(if let Who::Plays(f) = who { f } else { &self.file }, place, c, &mut now[..k]);
                    drawn(now[..k].iter().copied(), u)
                }
            };
            return self.on(r, seats, goal, at.next[i], way);
        }
        // By move, then starting hand.
        let mut chances = [[0f32; CLASSES]; 16];
        match seats.chairs[at.seat] {
            Who::Learns(l) if l.at(place).is_some() => {
                let mut now = [0f32; 16];
                for (c, regrets) in l.at(place).expect("just there").regrets.chunks_exact(k).enumerate() {
                    matched(regrets, &mut now[..k]);
                    (0..k).for_each(|i| chances[i][c] = now[i]);
                }
            }
            who => {
                let play = if let Who::Plays(f) = who { f } else { &*self.file };
                self.chances(play, place).chunks_exact(k).enumerate().for_each(|(c, row)| (0..k).for_each(|i| chances[i][c] = row[i]))
            }
        }
        let (mut values, mut mean) = ([[0f32; CLASSES]; 16], [0f32; CLASSES]);
        for i in 0..k {
            let on: Row = std::array::from_fn(|c| way[c] * chances[i][c]);
            if matches!(goal, Goal::Value) && on.iter().all(|&x| x <= 0.0) {
                continue;
            }
            values[i] = self.on(r, seats, goal, at.next[i], &on);
            (0..CLASSES).for_each(|c| mean[c] += chances[i][c] * values[i][c]);
        }
        match (goal, seats.chairs[at.seat]) {
            (Goal::Learn(millions), Who::Learns(l)) => {
                let Some(spot) = l.tried(self, place) else { return mean };
                let weight = millions.powf(l.late);
                for (c, (regrets, sums)) in spot.regrets.chunks_exact(k).zip(spot.sums.chunks_exact(k)).enumerate() {
                    let (g, s) = (r.ways[c], weight * way[c]);
                    for i in 0..k {
                        regrets[i].add(g * (values[i][c] - mean[c]));
                        sums[i].add(s * chances[i][c]);
                    }
                }
            }
            (Goal::Leads(leads), _) => leads.add(place, &r.ways, &values[..k], &mean),
            _ => {}
        }
        mean
    }

    fn on(&self, r: &Round, seats: &Seats<'_>, goal: &Goal<'_>, go: Go, way: &Row) -> Row {
        let need = |c: usize| !matches!(goal, Goal::Value) || way[c] > 0.0;
        match go {
            Go::Place(p) => {
                let at = &self.places[p as usize];
                if at.gone >> r.who & 1 == 1 {
                    return [-(at.paid[r.who] as f32) / BIG; CLASSES];
                }
                self.walk(r, seats, goal, p, way)
            }
            Go::End(e) => {
                let end = &self.ours.game().tree().endings()[e as usize];
                let (paid, pot) = (end.committed[r.who] as f32, (end.committed.iter().sum::<u32>() - end.rake) as f32);
                if end.contenders >> r.who & 1 == 0 {
                    return [-paid / BIG; CLASSES];
                }
                let others = end.contenders & !(1 << r.who);
                match others.count_ones() {
                    0 => [(pot - paid) / BIG; CLASSES],
                    1 => {
                        let other = others.trailing_zeros() as usize;
                        let equity = &class_tables().equity;
                        std::array::from_fn(|c| (equity[c * CLASSES + r.classes[other]] as f32 * pot - paid) / BIG)
                    }
                    _ => {
                        let d = self.dealt(r);
                        let mut out = [0f32; CLASSES];
                        let come: Row = std::array::from_fn(|c| if need(c) && d.left[c] > 0.0 { 1.0 } else { 0.0 });
                        self.ending(r, d, e, &come, &mut out);
                        out.iter_mut().zip(&d.left).for_each(|(o, l)| *o *= l);
                        out
                    }
                }
            }
            Go::Flop(node) => {
                let d = self.dealt(r);
                self.played.fetch_add(1, Relaxed);
                let line = &self.flops[&node];
                let other = |s: usize| seats.after[s] > 0 && matches!(self.mates[seats.after[s] - 1].after, After::Other(_));
                let state = (0..SEATS).any(|s| s != r.who && other(s)).then(|| {
                    self.state(line, Some((&self.strange(r, d), d.board)))
                });
                let come: Row = std::array::from_fn(|c| if need(c) && d.left[c] > 0.0 { 1.0 } else { 0.0 });
                let mut out = [0f32; CLASSES];
                self.after(r, seats, d, node, state, &come, 0, &mut out);
                out.iter_mut().zip(&d.left).for_each(|(o, l)| *o *= l);
                out
            }
        }
    }

    /// The play after the flop: every move drawn, the seat's own for each of its hands. `come`: 1 for the hands that come here.
    #[allow(clippy::too_many_arguments)]
    fn after(&self, r: &Round, seats: &Seats<'_>, d: &Dealt, id: u32, state: Option<State>, come: &Row, moves: usize, out: &mut Row) {
        let tree = self.ours.game().tree();
        let node = tree.node(id);
        let (k, street, seat) = (node.num_actions(), node.street as usize - Street::Flop as usize, node.player as usize);
        let mut probs = [0f64; 16];
        let mut go = |i: usize, come: &Row, state: Option<State>| match tree.next(id, i) {
            TableNext::Node(next) => {
                let state = state.map(|mut s| {
                    s.apply(tree.actions(id).nth(i).expect("a move of the tree")).expect("a line of the tree");
                    s
                });
                self.after(r, seats, d, next, state, come, moves + 1, out)
            }
            TableNext::End(e) => self.ending(r, d, e, come, out),
        };
        if seat != r.who {
            let file = seats.after[seat];
            let bucket = |t: &TableBlueprint<B>| {
                let cell = &d.theirs[file][street][seat];
                if cell.get() == UNKNOWN {
                    cell.set(t.game().bucketer().bucket(r.hole[seat], &d.board[..3 + street]));
                }
                cell.get()
            };
            match file.checked_sub(1).map(|m| &self.mates[m].after) {
                None => self.ours.strategy_into(id, bucket(&self.ours), &mut probs[..k]),
                Some(After::Same(t)) => t.strategy_into(id, bucket(t), &mut probs[..k]),
                Some(After::Other(s)) => {
                    let state = state.as_ref().expect("kept for him");
                    let (mut actions, mut said) = ([Action::Fold; 16], ActionProbs::new());
                    tree.actions(id).enumerate().for_each(|(i, a)| actions[i] = a);
                    s.action_probs(&PublicState::new(state), r.hole[seat], &mut said);
                    let all = state.bets()[seat] + state.stacks()[seat];
                    said.as_slice().iter().for_each(|&(a, p)| probs[nearest(&actions[..k], a, all)] += p);
                }
            }
            let i = drawn(probs[..k].iter().map(|&p| p as f32), die(r.dice, 10 + seat, moves));
            return go(i, come, state);
        }
        let (mut next, mut any, u) = ([[0f32; CLASSES]; 16], [false; 16], die(r.dice, 10 + seat, moves));
        // One move for each hand, all by the same number: following every move with its chance costs many times as much, and the noise is in the cards. So hands that our file
        // takes for the same make the same move.
        let (own, mut chosen) = (self.own(d, street), [(UNKNOWN, 0usize); 256]);
        for c in (0..CLASSES).filter(|&c| come[c] > 0.0) {
            let seen = &mut chosen[own[c] as usize % 256];
            if seen.0 != own[c] {
                self.ours.strategy_into(id, own[c], &mut probs[..k]);
                *seen = (own[c], drawn(probs[..k].iter().map(|&p| p as f32), u));
            }
            next[seen.1][c] = come[c];
            any[seen.1] = true;
        }
        for i in (0..k).filter(|&i| any[i]) {
            go(i, &next[i], state.clone());
        }
    }

    fn ending(&self, r: &Round, d: &Dealt, e: u32, come: &Row, out: &mut Row) {
        let end = &self.ours.game().tree().endings()[e as usize];
        let (paid, pot) = (end.committed[r.who] as f32 / BIG, (end.committed.iter().sum::<u32>() - end.rake) as f32 / BIG);
        if end.contenders >> r.who & 1 == 0 {
            return out.iter_mut().zip(come).for_each(|(o, c)| *o -= c * paid);
        }
        // Everybody began with the same chips, so there is one pot.
        let others = (0..SEATS).filter(|&s| s != r.who && end.contenders >> s & 1 == 1).map(|s| d.others[s]);
        let best = others.clone().max().unwrap_or(0);
        let split = pot / (1 + others.filter(|&s| s == best).count()) as f32;
        for ((o, c), mine) in out.iter_mut().zip(come).zip(&d.strength) {
            *o += c * match mine.cmp(&best) {
                std::cmp::Ordering::Less => -paid,
                std::cmp::Ordering::Equal => split - paid,
                std::cmp::Ordering::Greater => pot - paid,
            };
        }
    }

    fn dealt<'a>(&self, r: &'a Round) -> &'a Dealt {
        r.dealt.get_or_init(|| {
            let mut rng = Rng::new(mix(r.dice, 200));
            let mut draw = |n: usize| (rng.next_u64() % n as u64) as usize;
            let mut out = [false; 52];
            (0..SEATS).filter(|&s| s != r.who).flat_map(|s| r.hole[s]).for_each(|c| out[c as usize] = true);
            let mut deck: Vec<Card> = (0..52).filter(|&c| !out[c as usize]).collect();
            for i in 0..5 {
                let j = i + draw(deck.len() - i);
                deck.swap(i, j);
            }
            let board: [Card; 5] = std::array::from_fn(|i| deck[i]);
            let full = eval::Hand::from_cards(&board.map(eval_card));
            let strength = |h: [Card; 2]| full.add(eval_card(h[0])).add(eval_card(h[1])).eval7().value();
            let mut d = Dealt {
                board,
                hands: [[0; 2]; CLASSES],
                left: [0.0; CLASSES],
                strength: [0; CLASSES],
                others: std::array::from_fn(|s| if s == r.who { 0 } else { strength(r.hole[s]) }),
                buckets: Default::default(),
                theirs: (0..=self.mates.len()).map(|_| std::array::from_fn(|_| std::array::from_fn(|_| Cell::new(UNKNOWN)))).collect(),
            };
            board.iter().for_each(|&c| out[c as usize] = true);
            for (class, all) in self.hands.iter().enumerate() {
                let mut left = [[0; 2]; 12];
                let mut n = 0;
                for &h in all.iter().filter(|h| !out[h[0] as usize] && !out[h[1] as usize]) {
                    left[n] = h;
                    n += 1;
                }
                if n > 0 {
                    let hand = left[draw(n)];
                    // Of those that the others leave.
                    let had = r.ways[class] * all.len() as f32;
                    (d.hands[class], d.left[class], d.strength[class]) = (hand, n as f32 / had / LEFT, strength(hand));
                }
            }
            d
        })
    }

    /// A book of a play: the places where it says something itself.
    pub fn book(&self, play: &Fixed) -> Book {
        let rows = play.own().map(|(place, row)| {
            let at = &self.places[place as usize];
            let k = at.actions.len();
            let mut out = vec![0f64; CLASSES * k];
            for (c, row) in row.chunks_exact(k).enumerate() {
                out[self.buckets[c] as usize * k..][..k].iter_mut().zip(row).for_each(|(o, &p)| *o = f64::from(p));
            }
            (at.node, out)
        });
        Book::new(self.ours.game().tree(), rows)
    }

    /// The play of a book beside our file.
    pub fn read(&self, book: &Book) -> Fixed {
        let rows = self.places.iter().enumerate().filter_map(|(i, at)| {
            let (stored, k) = (book.rows(at.node)?, at.actions.len());
            let mut out = Vec::with_capacity(CLASSES * k);
            for c in 0..CLASSES {
                let row = &stored[self.buckets[c] as usize * k..][..k];
                let all: f32 = row.iter().map(|&q| f32::from(q)).sum();
                out.extend(row.iter().map(|&q| f32::from(q) / all));
            }
            Some((i as u32, out))
        });
        Fixed::with(&self.file, rows.collect())
    }

    /// The moves that asking picks: with each hand the move, never an all-in, whose lead over the file's mix is the largest on average over all mates, if that is more than `errors` of its own
    /// errors and at least `lead` big blinds. `raised`: only where somebody has raised. A place where a mate's leads were tried fewer than `least` times is the file's.
    pub fn asking(&self, leads: &[Leads], errors: f64, lead: f64, raised: bool, least: u32) -> Fixed {
        let stack = self.config.stacks()[0];
        let rows = self.places.iter().enumerate().filter(|(_, at)| !raised || at.raises > 0).filter_map(|(p, at)| {
            let k = at.actions.len();
            let mut out = self.chances(&self.file, p as u32).into_owned();
            let mut any = false;
            for c in 0..CLASSES {
                let Some(each) = leads.iter().map(|l| l.of(p as u32, c, least)).collect::<Option<Vec<_>>>() else { continue };
                let n = each.len() as f64;
                let mean = |i: usize| (each.iter().map(|m| m[i].0).sum::<f64>() / n, each.iter().map(|m| m[i].1).sum::<f64>().sqrt() / n);
                let best = (0..k).filter(|&i| at.actions[i] != Action::RaiseTo(stack)).map(|i| (i, mean(i))).max_by(|a, b| a.1 .0.total_cmp(&b.1 .0));
                if let Some((i, _)) = best.filter(|b| b.1 .0 > errors * b.1 .1 && b.1 .0 >= lead) {
                    any = true;
                    (0..k).for_each(|j| out[c * k + j] = if i == j { 1.0 } else { 0.0 });
                }
            }
            any.then_some((p as u32, out))
        });
        Fixed::with(&self.file, rows.collect())
    }
}
