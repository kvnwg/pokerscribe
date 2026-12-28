//! Other guesses of the others' hands, on the rivers of [`crate::truth`] (`docs/research/runs/strong_guess/README.md`).
//!
//! Before the river the other player made some moves. Today every one of them is read by the seat's own file: how often it would make this
//! move with each hand. [`Reads`] names other ways: the player's real chances for some of the moves only, which says where the guess is wrong, or
//! other files, or a solve of the street. What the river search then wins is worked out as for today's guess.

use abstraction::Abstraction;
use lbr::{card_mask, combo_cards, PublicState, Strategy, NUM_COMBOS};
use nlhe::{Action, Card, State, Street};
use search::floor;
use search::over::{raises, Over};
use search::quality::rest::oddness;
use search::real::{config, rebuild};
use search::table::{ActionModel, TableRanges};

use crate::truth::Shared;

/// The seat's searcher, or another file that reads moves as a searcher on it would.
pub type Searcher = Over<dyn Strategy + Send + Sync>;

/// What a move of the other player is called: its street, and what it was. A raise is odd if it is more than 10% off every size the
/// seat's file makes there.
pub const NAMES: [&str; 7] = ["pre", "flop", "turn", "check", "call", "raise", "odd"];

/// Who reads a move.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum By {
    /// The seat's own file, as today.
    Ours,
    /// The player's own chances.
    Truth,
    /// A solve of the street ([`Over::read_by_solve`]). Before the flop, and with more than two players, nobody.
    Solve,
    /// Another file, by its place in the library.
    Library(usize),
}

/// One way to read the others' moves, `KEY=VALUE` joined by `&`:
///
/// - `truth=NAME+NAME`: the moves with these [`NAMES`] by the player's real chances and the rest by our file; `ours=NAME+NAME` the other way round. `all` for all;
/// - `by=ours+solve+1+2`: every move by the mean of our file, a solve and the library's first two files. Who can't read a move is left out of its mean, and what
///   nobody reads our file reads;
/// - `learn=RATE`: the library's files and ours count by how well they foretold this player's moves in the hands before, the logarithm times RATE;
/// - `power=A`: the chances to the power A;
/// - `doubt=L`: every move is read with doubt: this share of the time the player makes it with any hand alike. `doubt=PRE/FLOP/TURN` by street, and each of those
///   may be CHECK+CALL+RAISE;
/// - `blind=SHARE`: another blind share than the searcher's own, 0 for none;
/// - `any=alike`: the blind share isn't any hand but any hand of like strength ([`alike`]): it makes the player neither weaker nor stronger.
#[derive(Clone, Debug, PartialEq)]
pub struct Reads {
    /// The moves with these places in [`NAMES`] by the first, the rest by the second.
    pub part: Option<(By, Vec<usize>, By)>,
    pub by: Vec<By>,
    pub learn: Option<f64>,
    pub power: f64,
    /// By street, and there for a check, a call and a raise.
    pub doubt: [[f64; 3]; 3],
    pub blind: Option<f64>,
    pub alike: bool,
}

impl Reads {
    /// Every move by our file: today's guess.
    pub fn today() -> Reads {
        Reads { part: None, by: vec![By::Ours], learn: None, power: 1.0, doubt: [[0.0; 3]; 3], blind: None, alike: false }
    }

    /// `files`: how many files the library has.
    pub fn parse(text: &str, files: usize) -> Result<Reads, String> {
        let mut out = Reads::today();
        let mut who = 0;
        for option in text.split('&') {
            let (key, value) = option.split_once('=').ok_or(format!("{option}: KEY=VALUE"))?;
            let number = |low: f64, high: f64| {
                let x: Option<f64> = value.parse().ok().filter(|x| (low..high).contains(x));
                x.ok_or(format!("{option}: a number from {low} to under {high}"))
            };
            match key {
                "truth" | "ours" => {
                    let place = |n: &str| NAMES.iter().position(|&x| x == n).ok_or(format!("{n}: one of {}, or all", NAMES.join(", ")));
                    let names = if value == "all" { (0..NAMES.len()).collect() } else { value.split('+').map(place).collect::<Result<_, _>>()? };
                    let (named, rest) = if key == "truth" { (By::Truth, By::Ours) } else { (By::Ours, By::Truth) };
                    out.part = Some((named, names, rest));
                    who += 1;
                }
                "by" => {
                    let one = |n: &str| match (n, n.parse::<usize>()) {
                        ("ours", _) => Ok(By::Ours),
                        ("truth", _) => Ok(By::Truth),
                        ("solve", _) => Ok(By::Solve),
                        (_, Ok(k)) if (1..=files).contains(&k) => Ok(By::Library(k - 1)),
                        _ => Err(format!("{n}: ours, truth, solve, or one of the library's {files} files")),
                    };
                    out.by = value.split('+').map(one).collect::<Result<_, _>>()?;
                    who += 1;
                }
                "learn" => out.learn = Some(number(0.0, 100.0)?),
                "power" => out.power = number(0.0, 10.0)?,
                "doubt" => out.doubt = doubts(value).ok_or(format!("{option}: a share under 1, or PRE/FLOP/TURN, each one share or CHECK+CALL+RAISE"))?,
                "blind" => out.blind = Some(number(0.0, 1.0)?),
                "any" if value == "alike" => out.alike = true,
                _ => return Err(format!("{option}: truth=, ours=, by=, learn=, power=, doubt=, blind= or any=alike")),
            }
        }
        if who != 1 {
            return Err(format!("{text}: one of truth=, ours= and by="));
        }
        Ok(out)
    }

    pub fn needs(&self, by: By) -> bool {
        self.by.contains(&by)
    }
}

/// One value, or three with `between` them.
fn three<T: Copy>(text: &str, between: char, one: impl Fn(&str) -> Option<T>) -> Option<[T; 3]> {
    let all: Vec<T> = text.split(between).map(one).collect::<Option<_>>()?;
    match all[..] {
        [x] => Some([x; 3]),
        [x, y, z] => Some([x, y, z]),
        _ => None,
    }
}

fn doubts(text: &str) -> Option<[[f64; 3]; 3]> {
    three(text, '/', |street| three(street, '+', |x| x.parse().ok().filter(|x| (0.0..1.0).contains(x))))
}

/// Reads a move by one of our files, or by any strategy: with each hand, how often it would make it.
pub type Reader<'a> = dyn Fn(&PublicState<'_>, Action, &[[Card; 2]], &mut [f64]) + Sync + 'a;

/// A chance of each of the 1,326 hands to make one move.
struct Said<'a>(&'a [f64]);

impl ActionModel for Said<'_> {
    fn probs(&self, _: &PublicState<'_>, _: Action, hands: &[[Card; 2]], out: &mut [f64]) {
        for (hand, slot) in hands.iter().zip(out) {
            *slot = self.0[lbr::combo_index(hand[0], hand[1])];
        }
    }
}

/// The names of the move `action` at `before`, by what `file` knows.
pub fn names(file: &Shared, before: &PublicState<'_>, action: Action) -> [usize; 2] {
    let kind = match action {
        Action::Fold | Action::Check => 3,
        Action::Call => 4,
        Action::RaiseTo(_) => {
            let mask = card_mask(before.board());
            let hands: Vec<[Card; 2]> = (0..NUM_COMBOS).map(combo_cards).filter(|h| card_mask(h) & mask == 0).collect();
            5 + usize::from(oddness(before, action, raises(&**file, before, &hands).into_iter()) > 0)
        }
    };
    [before.street().index().min(2), kind]
}

/// One move of the other player and everybody's reading of it, over the 1,326 hands. Hands that hold a card on the board at that time are at 0.
pub struct Move {
    pub names: [usize; 2],
    /// The cards on the board.
    pub board: usize,
    pub ours: Vec<f64>,
    pub truth: Vec<f64>,
    pub library: Vec<Vec<f64>>,
    pub solve: Option<Vec<f64>>,
}

/// The moves of one player before the river that starts at `start`.
pub struct Moves<'a> {
    pub start: &'a State,
    pub seat: usize,
    pub list: Vec<Move>,
}

impl<'a> Moves<'a> {
    /// `truth`: the player's own chances.
    pub fn of(start: &'a State, seat: usize, over: &Searcher, truth: &Reader<'_>, library: &[Searcher]) -> Moves<'a> {
        let public = PublicState::new(start);
        let mut state = rebuild(&config(&public), &[], start.board());
        let mut list = Vec::new();
        for m in start.history() {
            if m.seat as usize == seat {
                let before = PublicState::new(&state);
                let mask = card_mask(before.board());
                let combos: Vec<usize> = (0..NUM_COMBOS).filter(|&c| card_mask(&combo_cards(c)) & mask == 0).collect();
                let hands: Vec<[Card; 2]> = combos.iter().map(|&c| combo_cards(c)).collect();
                let all = |read: &Reader<'_>| {
                    let (mut some, mut all) = (vec![0.0; hands.len()], vec![0.0; NUM_COMBOS]);
                    read(&before, m.action, &hands, &mut some);
                    combos.iter().zip(some).for_each(|(&c, p)| all[c] = p);
                    all
                };
                list.push(Move {
                    names: names(over.base(), &before, m.action),
                    board: before.board().len(),
                    ours: all(&|b, a, h, out| over.read(b, a, h, out)),
                    truth: all(truth),
                    library: library.iter().map(|o| all(&|b, a, h, out| o.read(b, a, h, out))).collect(),
                    solve: None,
                });
            }
            state.apply(m.action).expect("it was played");
        }
        Moves { start, seat, list }
    }

    /// Has the flop and the turn read by `solver`, a searcher of those streets on the seat's file. Each street starts from the hands that the moves before it
    /// left: before the flop by our file, and the flop's by its solve. `mine`: the seat and its hands at the river.
    pub fn solve(&mut self, solver: &Searcher, me: usize) -> u32 {
        let public = PublicState::new(self.start);
        let mut solved = 0;
        for street in [Street::Flop, Street::Turn] {
            let mut ranges = TableRanges::uniform(self.start.num_players());
            let mut state = rebuild(&config(&public), &[], self.start.board());
            let mut moves = self.list.iter();
            for m in self.start.history().iter().take_while(|m| m.street < street) {
                let before = PublicState::new(&state);
                let theirs = (m.seat as usize == self.seat).then(|| moves.next().expect("as many moves"));
                match theirs.map(|t| t.solve.as_ref().unwrap_or(&t.ours)) {
                    Some(p) => ranges.update(&before, m.action, &Said(p)),
                    None if m.seat as usize == me => ranges.update(&before, m.action, &File(solver)),
                    None => search::table::Update::Kept,
                };
                state.apply(m.action).expect("it was played");
            }
            let board = &self.start.board()[..if street == Street::Flop { 3 } else { 4 }];
            ranges.remove_cards(board);
            floor(&mut ranges, board, me, self.seat, solver.settings().blind, solver.settings().prune);
            let Some(read) = solver.read_by_solve(&public, street, &ranges, me) else { continue };
            solved += 1;
            let theirs = self.start.history().iter().filter(|m| m.street == street).zip(read).filter(|(m, _)| m.seat as usize == self.seat);
            let first = self.start.history().iter().filter(|m| m.street < street && m.seat as usize == self.seat).count();
            let theirs: Vec<Vec<f64>> = theirs.map(|(_, p)| p).collect();
            self.list[first..].iter_mut().zip(theirs).for_each(|(m, p)| m.solve = Some(p));
        }
        solved
    }

    /// The ranges a river search starts from when the moves are read as `reads` says: `mine` in the seat's place, small weights cut, and
    /// the blind share in the other's, as `over` does it. `weights`: how much our file and each of the library's count, for `learn=`.
    pub fn ranges(&self, over: &Searcher, mine: (usize, &[f64]), reads: &Reads, weights: &[f64]) -> TableRanges {
        let start = self.start;
        let public = PublicState::new(start);
        let mut state = rebuild(&config(&public), &[], start.board());
        let mut out = TableRanges::uniform(start.num_players());
        let mut moves = self.list.iter();
        for m in start.history() {
            out.remove_cards(state.board());
            if m.seat as usize == self.seat {
                let read = moves.next().expect("as many moves").read(reads, weights, out.seat(self.seat));
                out.update(&PublicState::new(&state), m.action, &Said(&read));
            }
            state.apply(m.action).expect("it was played");
        }
        out.remove_cards(start.board());
        out.seat_mut(mine.0).copy_from_slice(mine.1);
        let (blind, prune) = (reads.blind.unwrap_or(over.settings().blind), over.settings().prune);
        if reads.alike && blind > 0.0 {
            floor(&mut out, start.board(), mine.0, self.seat, 0.0, prune);
            let any = alike(out.seat(self.seat), start.board());
            floor::apply(out.seat_mut(self.seat), &any, card_mask(start.board()), blind);
        } else {
            floor(&mut out, start.board(), mine.0, self.seat, blind, prune);
        }
        out
    }
}

/// How many parts of like strength [`alike`] sees.
const PARTS: usize = 20;

/// Every hand on the river's `board`, each counting as much as the hands of like strength do on average in `weights`: the hands are put in order by what they
/// beat and cut into [`PARTS`] parts of the same number, and each part keeps its share.
pub fn alike(weights: &[f64], board: &[Card]) -> Vec<f64> {
    let mask = card_mask(board);
    let rank = |c: usize| {
        let hand = combo_cards(c).into_iter().chain(board.iter().copied()).fold(eval::Hand::new(), |h, x| h.add(eval::Card::from_index(x).expect("a card")));
        hand.eval()
    };
    let mut order: Vec<(eval::HandRank, usize)> = (0..NUM_COMBOS).filter(|&c| card_mask(&combo_cards(c)) & mask == 0).map(|c| (rank(c), c)).collect();
    order.sort_unstable();
    let mut out = vec![0.0; NUM_COMBOS];
    let n = order.len();
    for part in 0..PARTS {
        let part = &order[part * n / PARTS..(part + 1) * n / PARTS];
        let mean = part.iter().map(|x| weights[x.1]).sum::<f64>() / part.len() as f64;
        part.iter().for_each(|x| out[x.1] = mean);
    }
    out
}

/// The chances `p` of one move, each hand's the mean over the hands that `groups`, a card table, puts together with it on `board`. A file plays all hands of
/// one of its own groups alike, and a stranger has other groups: over other groups the file's own edges get blurred. Before the flop every hand is its own group.
pub fn regroup(p: &[f64], board: &[Card], groups: &Abstraction) -> Vec<f64> {
    if board.is_empty() {
        return p.to_vec();
    }
    let mask = card_mask(board);
    let live: Vec<(usize, usize)> = (0..NUM_COMBOS).filter(|&c| card_mask(&combo_cards(c)) & mask == 0).map(|c| (c, groups.bucket(&combo_cards(c), board) as usize)).collect();
    let mut sums = vec![(0.0, 0u32); live.iter().map(|x| x.1).max().unwrap_or(0) + 1];
    for &(c, g) in &live {
        sums[g].0 += p[c];
        sums[g].1 += 1;
    }
    let mut out = vec![0.0; NUM_COMBOS];
    live.iter().for_each(|&(c, g)| out[c] = sums[g].0 / sums[g].1 as f64);
    out
}

/// Moves read as the searcher on a file does.
struct File<'a>(&'a Searcher);

impl ActionModel for File<'_> {
    fn probs(&self, before: &PublicState<'_>, action: Action, hands: &[[Card; 2]], out: &mut [f64]) {
        self.0.read(before, action, hands, out)
    }
}

/// Cuts the small weights of both, and mixes the blind share into the other's.
fn floor(ranges: &mut TableRanges, board: &[Card], me: usize, other: usize, blind: f64, prune: f64) {
    let board = card_mask(board);
    for seat in [me, other] {
        floor::prune(ranges.seat_mut(seat), board, prune);
    }
    if blind > 0.0 {
        floor::apply(ranges.seat_mut(other), &floor::uniform(), board, blind);
    }
}

impl Move {
    /// `weights`: our file's and each of the library's. `now`: the weights of the player's hands before the move.
    fn read(&self, reads: &Reads, weights: &[f64], now: &[f64]) -> Vec<f64> {
        let of = |by: By| match by {
            By::Ours => Some(&self.ours),
            By::Truth => Some(&self.truth),
            By::Solve => self.solve.as_ref(),
            By::Library(k) => Some(&self.library[k]),
        };
        if let Some((named, names, rest)) = &reads.part {
            let by = if self.names.iter().any(|n| names.contains(n)) { *named } else { *rest };
            return of(by).expect("both read every move").clone();
        }
        let weight = |by: By| match (reads.learn, by) {
            (None, _) | (_, By::Truth | By::Solve) => 1.0,
            (_, By::Ours) => weights[0],
            (_, By::Library(k)) => weights[k + 1],
        };
        let read: Vec<(f64, &Vec<f64>)> = reads.by.iter().filter_map(|&by| of(by).map(|p| (weight(by), p))).collect();
        let all: f64 = read.iter().map(|r| r.0).sum();
        let mut out = match read[..] {
            [] => self.ours.clone(),
            [(_, one)] => one.clone(),
            _ => (0..NUM_COMBOS).map(|c| read.iter().map(|(w, p)| w * p[c]).sum::<f64>() / all).collect(),
        };
        if reads.power != 1.0 {
            out.iter_mut().filter(|p| **p > 0.0).for_each(|p| *p = p.powf(reads.power));
        }
        let doubt = reads.doubt[self.names[0]][(self.names[1] - 3).min(2)];
        if doubt > 0.0 {
            let mass: f64 = now.iter().sum();
            let mean = out.iter().zip(now).map(|(p, w)| p * w).sum::<f64>() / mass;
            out.iter_mut().for_each(|p| *p = (1.0 - doubt) * *p + doubt * mean);
        }
        out
    }
}

/// How well each of `files` foretold the moves of `seat` in this hand, whose cards nobody has seen: for every move its names by `seats`, the file in the seat,
/// and, by each file, the chance (natural logarithm, at least [`LEAST`]) that the player makes it with any of the hands it may still have by that file.
pub fn foretold(end: &State, seat: usize, seats: &Shared, files: &[&Reader<'_>]) -> Vec<([usize; 2], Vec<f64>)> {
    let public = PublicState::new(end);
    let mut state = rebuild(&config(&public), &[], end.board());
    let mask = card_mask(end.board());
    let hands: Vec<[Card; 2]> = (0..NUM_COMBOS).map(combo_cards).filter(|h| card_mask(h) & mask == 0).collect();
    let mut left = vec![vec![1.0; hands.len()]; files.len()];
    let mut out = Vec::new();
    for m in end.history() {
        if m.seat as usize == seat {
            let before = PublicState::new(&state);
            let mut logs = Vec::with_capacity(files.len());
            for (file, left) in files.iter().zip(&mut left) {
                let mut p = vec![0.0; hands.len()];
                file(&before, m.action, &hands, &mut p);
                let next: Vec<f64> = left.iter().zip(p).map(|(w, p)| w * p).collect();
                let (all, now): (f64, f64) = (left.iter().sum(), next.iter().sum());
                logs.push((now / all).ln().max(LEAST));
                if now > 0.0 {
                    *left = next.iter().map(|x| x / now).collect();
                }
            }
            out.push((names(seats, &before, m.action), logs));
        }
        state.apply(m.action).expect("it was played");
    }
    out
}

/// A move that a file never makes counts as one in a thousand.
pub const LEAST: f64 = -6.907755278982137;

/// How much each file counts after it foretold a player's moves this well (the sums of [`foretold`]): e to the power of `rate` times the sum, adding up to 1.
pub fn weights(sums: &[f64], rate: f64) -> Vec<f64> {
    let best = sums.iter().copied().fold(f64::NEG_INFINITY, f64::max);
    let w: Vec<f64> = sums.iter().map(|s| (rate * (s - best)).exp()).collect();
    let all: f64 = w.iter().sum();
    w.into_iter().map(|x| x / all).collect()
}

/// How far the chances `guess` are from the true ones, in bits: what somebody who believes `guess` is surprised by more, on average, than
/// somebody who knows `truth`. A hand that `guess` rules out counts as one in a million.
pub fn bits(truth: &[f64], guess: &[f64]) -> f64 {
    let (t, g): (f64, f64) = (truth.iter().sum(), guess.iter().sum());
    let one = |(&x, &y): (&f64, &f64)| if x > 0.0 { x / t * ((x / t) / (y / g).max(1e-6 * x / t)).log2() } else { 0.0 };
    truth.iter().zip(guess).map(one).sum()
}
