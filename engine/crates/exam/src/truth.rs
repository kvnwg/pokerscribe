//! What a wrong guess of the others' hands costs search on the river (`docs/research/runs/search_next/river/TRUTH.md`).
//!
//! Hands are played at a table with the plain file in the seat. Every river of two players that the seat reaches is then worked
//! out over all hands ([`search::quality::rest`]) in three ways: the plain file, today's search, and the same search given the
//! other player's real chances of every hand. A file can say those chances. A weak player can't, so it is asked many
//! times ([`Weak`]).

use std::sync::Arc;

use arena::{mix, Agent, Player, View};
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, Chips, Config, Rng, State, Street};
use search::over::Over;
use search::quality::rest::{odd_before, Asked, Attack, Hands, Size, Moves, Rest, Worked};
use search::real::{config, rebuild, rebuild_seen};
use search::table::{RoundRoot, TableRanges};

use crate::people::unit;
use crate::reads::{self, By, Reader, Reads, Searcher};
use crate::tables::{table, Kind, OTHERS};

/// Any strategy of ours or somebody else's.
pub type Shared = Arc<dyn Strategy + Send + Sync>;

/// The most sizes a weak player's bets at one point are put together to.
pub const SIZES: usize = 3;

/// A weak player asked many times with every hand, as it can't say its chances.
///
/// How big it bets doesn't depend on its hand in any of the three kinds, only on the spot and on chance. So the hand is told by
/// what kind of move it makes, and the sizes are counted over all hands together. Others need [`Weak::moody`].
pub struct Weak {
    agent: Agent,
    /// How often it is asked with each hand.
    draws: u64,
    /// Its own set of draws.
    seed: u64,
    how: How,
}

/// The moves of a player who can say its chances, for the hand that the view shows it.
pub type Says = Arc<dyn Fn(&View<'_>) -> Vec<(Action, f64)> + Send + Sync>;

enum How {
    /// The size of a bet doesn't hang on the hand.
    Plain,
    /// Every question goes to a new copy, and the sizes are counted by hand too.
    Moody,
    /// It says its chances itself, sizes and all.
    Says(Says),
}

/// What a weak player did at one point: with each hand, how often it folded or checked, called, and raised, and the
/// sizes it raised to with their shares, in order of size.
struct Seen {
    out: Action,
    kinds: [Vec<f64>; 3],
    sizes: Vec<(Chips, f64)>,
    /// How often it raised to each size with each hand; no rows for one whose sizes don't hang on the hand.
    by_hand: Vec<Vec<(Chips, f64)>>,
}

impl Seen {
    /// With each hand, how often it raised to a size of the group that has `part` of each of the [`Seen::sizes`].
    fn raised(&self, part: &[f64]) -> Vec<f64> {
        let of = |to: Chips| part[self.sizes.binary_search_by_key(&to, |s| s.0).expect("it was seen")];
        self.by_hand.iter().map(|row| row.iter().map(|&(to, p)| p * of(to)).sum()).collect()
    }
}

impl Weak {
    pub fn new(agent: Agent, draws: u64, seed: u64) -> Weak {
        Weak { agent, draws, seed, how: How::Plain }
    }

    /// Somebody who keeps things in mind while a hand lasts, or whose bets are bigger with some hands than with others. `agent` has to make its
    /// players in the mood they are in when the hand begins. The sizes are put together to the same at most [`SIZES`], and each hand has its own shares of them.
    pub fn moody(agent: Agent, draws: u64, seed: u64) -> Weak {
        Weak { agent, draws, seed, how: How::Moody }
    }

    /// Somebody whose chances are known, so that nothing has to be drawn. The sizes are put together as [`Weak::moody`]'s.
    pub fn says(agent: Agent, says: Says) -> Weak {
        Weak { agent, draws: 1, seed: 0, how: How::Says(says) }
    }

    fn by_hand(&self) -> bool {
        !matches!(self.how, How::Plain)
    }

    fn ask(&self, public: &PublicState<'_>, hands: &[[Card; 2]], weights: &[f64]) -> Seen {
        let seat = public.current_player().expect("somebody to act");
        let (table, legal) = (config(public), public.legal_actions());
        let mut player = self.agent.player();
        let mut known: Vec<Option<[Card; 2]>> = vec![None; public.num_players()];
        let mut seen = Seen {
            out: if legal.check { Action::Check } else { Action::Fold },
            kinds: std::array::from_fn(|_| vec![0.0; hands.len()]),
            sizes: Vec::new(),
            by_hand: vec![Vec::new(); if self.by_hand() { hands.len() } else { 0 }],
        };
        let one = 1.0 / self.draws as f64;
        for (h, &hand) in hands.iter().enumerate().filter(|x| weights[x.0] > 0.0) {
            known[seat] = Some(hand);
            let state = rebuild_seen(&table, public.history(), public.board(), &known);
            let mut count = |view: &View<'_>, action: Action, one: f64| match if legal.allows(action) { action } else { view.check_or_fold() } {
                Action::Fold | Action::Check => seen.kinds[0][h] += one,
                Action::Call => seen.kinds[1][h] += one,
                Action::RaiseTo(to) => {
                    seen.kinds[2][h] += one;
                    match seen.sizes.binary_search_by_key(&to, |s| s.0) {
                        Ok(i) => seen.sizes[i].1 += one * weights[h],
                        Err(i) => seen.sizes.insert(i, (to, one * weights[h])),
                    }
                    if let Some(row) = seen.by_hand.get_mut(h) {
                        match row.iter_mut().find(|s| s.0 == to) {
                            Some(s) => s.1 += one,
                            None => row.push((to, one)),
                        }
                    }
                }
            };
            if let How::Says(says) = &self.how {
                let view = View::new(&state, seat, 0);
                says(&view).into_iter().filter(|x| x.1 > 0.0).for_each(|(action, p)| count(&view, action, p));
                continue;
            }
            let own = mix(mix(self.seed, hand[0] as u64), hand[1] as u64);
            for k in 0..self.draws {
                let view = View::new(&state, seat, mix(own, k));
                if matches!(self.how, How::Moody) {
                    player = self.agent.player();
                }
                let action = player.act(&view);
                count(&view, action, one);
            }
        }
        seen
    }

    /// The chance of each hand to make a move of this kind here. The size says nothing, unless the player's sizes hang on it: then a raise counts with
    /// the hand's own chance of one like it (up to a factor that is the same for all hands).
    pub fn chances(&self, public: &PublicState<'_>, action: Action, hands: &[[Card; 2]], weights: &[f64]) -> Vec<f64> {
        let seen = self.ask(public, hands, weights);
        if let (true, Action::RaiseTo(to)) = (self.by_hand(), action) {
            return seen.raised(&like(&seen.sizes, to));
        }
        let [out, call, raise] = seen.kinds;
        match action {
            Action::Fold | Action::Check => out,
            Action::Call => call,
            Action::RaiseTo(_) => raise,
        }
    }
}

/// At most [`SIZES`] sizes for these, each the middle one of its part, with the part's share.
pub fn grouped(sizes: &[(Chips, f64)]) -> Vec<(Chips, f64)> {
    let all: f64 = sizes.iter().map(|s| s.1).sum();
    if sizes.len() <= SIZES {
        return sizes.iter().map(|&(to, w)| (to, w / all)).collect();
    }
    // The size that the share `at` of all bets stays below.
    let place = |at: f64| {
        let mut left = at * all;
        let i = sizes.iter().position(|s| {
            left -= s.1;
            left <= 0.0
        });
        sizes[i.unwrap_or(sizes.len() - 1)].0
    };
    let mut out: Vec<(Chips, f64)> = Vec::new();
    for k in 0..SIZES {
        let to = place((k as f64 + 0.5) / SIZES as f64);
        match out.iter_mut().find(|s| s.0 == to) {
            Some(s) => s.1 += 1.0 / SIZES as f64,
            None => out.push((to, 1.0 / SIZES as f64)),
        }
    }
    out
}

/// The sizes that [`grouped`] gives for these, in the same order, and which part of each size's bets went into each.
fn parted(sizes: &[(Chips, f64)]) -> Vec<(Chips, Vec<f64>)> {
    let groups = grouped(sizes);
    if sizes.len() <= SIZES {
        return groups.iter().enumerate().map(|(k, g)| (g.0, (0..sizes.len()).map(|i| (i == k) as u8 as f64).collect())).collect();
    }
    let all: f64 = sizes.iter().map(|s| s.1).sum();
    // The groups lie one after the other, and so do the sizes: a size is parted where a border falls into it.
    let mut from = 0.0;
    groups
        .iter()
        .enumerate()
        .map(|(k, &(to, share))| {
            let until = if k + 1 == groups.len() { 2.0 } else { from + share };
            let mut at = 0.0;
            let parts = sizes.iter().map(|&(_, w)| {
                let (a, b) = (at, at + w / all);
                at = b;
                if b > a { ((b.min(until) - a.max(from)) / (b - a)).clamp(0.0, 1.0) } else { 0.0 }
            });
            let parts = parts.collect();
            from = until;
            (to, parts)
        })
        .collect()
}

/// The part of each size's bets that is like a raise to `to`: those in its group of [`grouped`], or in the group of the size nearest to it. Where that size
/// is in two groups, each by its share.
fn like(sizes: &[(Chips, f64)], to: Chips) -> Vec<f64> {
    let Some(at) = (0..sizes.len()).min_by_key(|&i| sizes[i].0.abs_diff(to)) else { return Vec::new() };
    let mut out = vec![0.0; sizes.len()];
    for (_, parts) in parted(sizes) {
        let share: f64 = parts.iter().zip(sizes).map(|(p, s)| p * s.1).sum();
        if share > 0.0 {
            out.iter_mut().zip(&parts).for_each(|(o, p)| *o += p * parts[at] / share);
        }
    }
    let most = out.iter().copied().fold(0.0, f64::max);
    out.iter().map(|x| if most > 0.0 { x / most } else { 0.0 }).collect()
}

impl Moves for Weak {
    fn moves(&self, public: &PublicState<'_>, hands: &[[Card; 2]], weights: &[f64]) -> Vec<(Action, Vec<f64>)> {
        let seen = self.ask(public, hands, weights);
        let raises: Vec<(Chips, Vec<f64>)> = match self.by_hand() {
            true => parted(&seen.sizes).into_iter().map(|(to, part)| (to, seen.raised(&part))).collect(),
            false => grouped(&seen.sizes).into_iter().map(|(to, share)| (to, seen.kinds[2].iter().map(|p| p * share).collect())).collect(),
        };
        let Seen { out, kinds: [fold, call, _], .. } = seen;
        let mut moves = vec![(out, fold), (Action::Call, call)];
        moves.extend(raises.into_iter().map(|(to, p)| (Action::RaiseTo(to), p)));
        moves.retain(|m| m.1.iter().any(|&p| p > 0.0));
        moves
    }
}

/// The five others.
pub enum Five {
    /// A new table of weak players for every number.
    Weak(Kind),
    /// Five copies of one file.
    Strong(Shared),
}

/// The seat whose rivers are looked at. The button moves around it.
pub const HERO: usize = 0;

/// Deal `deal` of `seed` with `file` in the seat and `others` in the others: the state at the river's start, if the
/// seat is still in and somebody has a move there, and the hand's end. `short`: the hand isn't played on after the river's start, or once the seat is out.
pub fn whole(file: &Shared, others: &[Agent], seed: u64, deal: u64, short: bool) -> (Option<State>, State) {
    let players = others.len() + 1;
    let table = Config::new(&vec![100 * 100; players], 50, 100, 0, deal as usize % players).expect("a table");
    let own = mix(mix(seed, 0x6465_616c), deal);
    let mut state = State::from_seed(&table, own);
    let mut draws = Rng::new(mix(own, 1));
    let mut bots: Vec<Box<dyn Player>> = others.iter().map(|a| a.player()).collect();
    let mut river = None;
    while let Some(seat) = state.current_player() {
        if river.is_none() && !state.is_folded(HERO) && state.street() == Street::River {
            river = Some(state.clone());
        }
        if short && (river.is_some() || state.is_folded(HERO)) {
            break;
        }
        let action = if seat == HERO {
            let mut probs = ActionProbs::new();
            file.action_probs(&PublicState::new(&state), state.hole_cards(seat), &mut probs);
            probs.sample(unit(&mut draws)).expect("a play")
        } else {
            let view = View::new(&state, seat, mix(own, 2 + seat as u64));
            let action = bots[seat - 1].act(&view);
            if state.clone().apply(action).is_ok() { action } else { view.check_or_fold() }
        };
        state.apply(action).expect("a legal move");
    }
    (river, state)
}

pub struct Job {
    /// Today's search, on the plain file.
    pub over: Arc<Over<dyn Strategy + Send + Sync>>,
    /// Other searchers on the same file, played on the same rivers. Their values come after the three [`WAYS`], and the difference of
    /// each to today's search after the three [`PAIRS`].
    pub others: Vec<Over<dyn Strategy + Send + Sync>>,
    /// And others that are given the other player's real chances of every hand, as the third way is. They come after those.
    pub told: Vec<Over<dyn Strategy + Send + Sync>>,
    /// Today's search with other guesses of the others' hands ([`crate::reads`]). Their values come last.
    pub reads: Vec<Reads>,
    /// Files that those may read moves with, each as the searcher on it would.
    pub library: Vec<Searcher>,
    /// A searcher of the flop and the turn on the seat's file, for those that read moves by a solve.
    pub solver: Option<Searcher>,
    pub five: Five,
    /// Who the weak players are: a seed of the exam's own ranges.
    pub players: u64,
    /// Every card and draw.
    pub seed: u64,
    /// Hands for each table number.
    pub hands: u64,
    /// How often a weak player is asked with each hand.
    pub draws: u64,
    /// [`Rest::rare`].
    pub rare: f64,
    /// Work out too what an attacker who knows the seat's play wins from each way ([`River::attack`]).
    pub attack: bool,
    /// Work out too with which bets an attacker wins it ([`River::sizes`]).
    pub sizes: bool,
}

/// The bets an attacker tries beside the file's, the pot and all in, where [`Job::sizes`] are looked for: shares of the pot.
pub const TRIES: [f64; 3] = [0.2, 0.33, 2.0];

/// The ways, in the order of [`Worked::values`].
pub const WAYS: [&str; 3] = ["file", "guess", "truth"];
/// The differences, in the order of [`Worked::parts`]: truth minus guess, truth minus file, guess minus file.
pub const PAIRS: [(usize, usize); 3] = [(2, 1), (2, 0), (1, 0)];

/// One river. Everything is in chips.
pub struct River {
    pub deal: u64,
    pub pot: Chips,
    /// The oddest bet of the others before the river.
    pub before: usize,
    pub worked: Worked,
    pub solves: u64,
    /// Moves that no hand would make by the draws, and so say nothing.
    pub silent: u32,
    /// With [`Job::reads`]: what the other player did before the river ([`crate::reads::NAMES`]).
    pub moves: Vec<[usize; 2]>,
    /// How far today's guess and that of each of [`Job::reads`] are from the player's real chances ([`crate::reads::bits`]).
    pub bits: Vec<f64>,
    /// How well the seat's file and each of the library's foretold this player in the table number's hands before ([`crate::reads::foretold`], summed up).
    pub sums: Vec<f64>,
    /// Streets of it that were read by a solve.
    pub streets: u32,
    /// With [`Job::attack`], for each way: what the other player wins from here on, less what he had put in, if he knows how the seat plays and
    /// answers best with every hand ([`Attack`]). Three figures: with the hands he really comes with, with any hand alike, and with
    /// the hands that the seat's file hardly expects of him ([`UNEXPECTED`]).
    pub attack: Vec<[f64; 3]>,
    /// With [`Job::sizes`]: what an attacker who also tries [`TRIES`] wins with the hands he really comes with, and with any hand alike. By way, and
    /// by what is let to him: all bets, the known ones, or one kind of size.
    pub sizes: Vec<(String, [f64; 2])>,
}

/// A hand counts as unexpected if by the seat's file it is this many times rarer than the usual hand, or more.
pub const UNEXPECTED: f64 = 10.0;

/// What came up at one table number.
pub struct Row {
    pub number: u64,
    pub hands: u64,
    pub rivers: Vec<River>,
    /// Rivers that couldn't be worked out.
    pub failed: u64,
}

/// Every hand's chance to make all the moves of `seat` up to `start`, by `chance`. A move that no hand would make is left out and counted.
pub fn reach(
    start: &State,
    seat: usize,
    hands: &Hands,
    chance: &dyn Fn(&PublicState<'_>, Action, &[f64]) -> Vec<f64>,
) -> (Vec<f64>, u32) {
    let public = PublicState::new(start);
    let mut state = rebuild(&config(&public), &[], start.board());
    let (mut out, mut silent) = (vec![1.0; hands.list.len()], 0);
    for m in start.history() {
        if m.seat as usize == seat {
            let p = chance(&PublicState::new(&state), m.action, &out);
            let next: Vec<f64> = out.iter().zip(p).map(|(x, p)| x * p).collect();
            match next.iter().any(|&x| x > 0.0) {
                true => out = next,
                false => silent += 1,
            }
        }
        state.apply(m.action).expect("it was played");
    }
    (out, silent)
}

/// [`reach`] of a strategy, which says its chances.
pub fn said(start: &State, seat: usize, hands: &Hands, strategy: &Shared) -> (Vec<f64>, u32) {
    reach(start, seat, hands, &|before, action, _| {
        let mut out = vec![0.0; hands.list.len()];
        strategy.action_prob_for_range(before, action, &hands.list, &mut out);
        out
    })
}

impl Job {
    /// Plays the hands of one table number and works out its rivers.
    pub fn row(&self, number: u64) -> Result<Row, String> {
        let file = self.over.base();
        let agents = match &self.five {
            Five::Weak(kind) => table(*kind, self.players, number)?,
            Five::Strong(s) => vec![search::play::strategy_agent("strong", Arc::clone(s)); OTHERS],
        };
        let mut row = Row { number, hands: self.hands, rivers: Vec::new(), failed: 0 };
        let learns = self.reads.iter().any(|r| r.learn.is_some());
        let readers: Vec<_> = std::iter::once(&*self.over).chain(&self.library).map(|o| |b: &PublicState<'_>, a: Action, h: &[[Card; 2]], out: &mut [f64]| o.read(b, a, h, out)).collect();
        let readers: Vec<&Reader<'_>> = readers.iter().map(|r| r as &Reader<'_>).collect();
        let mut sums = vec![vec![0.0; readers.len()]; agents.len() + 1];
        for deal in number * self.hands..(number + 1) * self.hands {
            let (start, end) = whole(file, &agents, self.seed, deal, !learns);
            if let Some(start) = start {
                let two = RoundRoot::at(&PublicState::new(&start), Street::River).and_then(|r| r.heads_up());
                if let Some(two) = two {
                    let other = two[(two[0] == HERO) as usize];
                    match self.river(file, &start, other, &agents[other - 1], deal, &sums[other]) {
                        Some(river) => row.rivers.push(river),
                        None => row.failed += 1,
                    }
                }
            }
            if learns {
                for (seat, sums) in sums.iter_mut().enumerate().filter(|s| s.0 != HERO) {
                    for (_, logs) in reads::foretold(&end, seat, file, &readers) {
                        sums.iter_mut().zip(logs).for_each(|(s, x)| *s += x);
                    }
                }
            }
        }
        Ok(row)
    }

    fn river(&self, file: &Shared, start: &State, other: usize, agent: &Agent, deal: u64, sums: &[f64]) -> Option<River> {
        let hands = Hands::on(start.board());
        let (mine, _) = said(start, HERO, &hands, file);
        // The hands that search is told and those it is scored on come from two sets of draws.
        let asked = |set: u64| Weak::new(agent.clone(), self.draws, mix(mix(self.seed, 0x7472_7574 + set), deal));
        let (first, real) = (asked(0), asked(1));
        let ((theirs_told, a), (theirs, b)) = match &self.five {
            Five::Strong(s) => {
                let x = said(start, other, &hands, s);
                (x.clone(), x)
            }
            Five::Weak(_) => {
                let of = |w: &Weak| reach(start, other, &hands, &|before, action, now| w.chances(before, action, &hands.list, now));
                (of(&first), of(&real))
            }
        };
        let mut given = TableRanges::uniform(start.num_players());
        for (seat, weights) in [(HERO, &mine), (other, &theirs_told)] {
            let all = given.seat_mut(seat);
            all.fill(0.0);
            hands.combos.iter().zip(weights).for_each(|(&c, &w)| all[c] = w);
        }
        let given = Arc::new(given);
        let (guess, truth) = (self.over.beside(None), self.over.beside(Some(Arc::clone(&given))));
        let plain = Asked(&**file);
        let strong;
        let them: &dyn Moves = match &self.five {
            Five::Strong(s) => {
                strong = Asked(&**s);
                &strong
            }
            Five::Weak(_) => &real,
        };
        let knowing = self.told.iter().map(|o| o.beside(Some(Arc::clone(&given))));
        let others: Vec<_> = self.others.iter().map(|o| o.beside(None)).chain(knowing).collect();
        let mut read = Vec::new();
        let (mut moves, mut bits, mut streets) = (Vec::new(), Vec::new(), 0);
        if !self.reads.is_empty() {
            let own = |before: &PublicState<'_>, action: Action, hands: &[[Card; 2]], out: &mut [f64]| match &self.five {
                Five::Strong(s) => s.action_prob_for_range(before, action, hands, out),
                Five::Weak(_) => out.copy_from_slice(&first.chances(before, action, hands, &vec![1.0; hands.len()])),
            };
            let mut theirs = reads::Moves::of(start, other, &self.over, &own, &self.library);
            if let Some(solver) = self.solver.as_ref().filter(|_| self.reads.iter().any(|r| r.needs(By::Solve))) {
                streets = theirs.solve(&solver.beside(None), HERO);
            }
            let mut ranges = |r: &Reads| {
                let out = theirs.ranges(&self.over, (HERO, given.seat(HERO)), r, &reads::weights(sums, r.learn.unwrap_or(0.0)));
                bits.push(reads::bits(given.seat(other), out.seat(other)));
                out
            };
            let today = ranges(&Reads::today());
            if self.over.settings().blind > 0.0 {
                let theirs = guess.guess_at(&PublicState::new(start), Street::River, HERO);
                let same = |s: usize| theirs.seat(s).iter().zip(today.seat(s)).all(|(x, y)| (x - y).abs() <= 1e-9 * x.abs().max(1e-12));
                assert!(same(HERO) && same(other), "deal {deal}: the moves read by our file aren't today's guess");
            }
            read = self.reads.iter().map(|r| self.over.beside(Some(Arc::new(ranges(r))))).collect();
            moves = theirs.list.iter().map(|m| m.names).collect();
        }
        let mut ways: Vec<&dyn Moves> = vec![&plain, &guess, &truth];
        ways.extend(others.iter().chain(&read).map(|o| o as &dyn Moves));
        let pairs: Vec<(usize, usize)> = PAIRS.into_iter().chain((WAYS.len()..ways.len()).map(|w| (w, 1))).collect();
        let rest = Rest { hands: &hands, me: HERO, ways: &ways, them, pairs: &pairs, rare: self.rare };
        let worked = rest.work(start, &mine, &theirs)?;
        let sizes = if self.sizes { self.sizes(start, &hands, (&mine, &theirs), &ways) } else { Vec::new() };
        let mut attack = Vec::new();
        if self.attack {
            let (n, meets) = (hands.list.len(), hands.meets(&mine));
            let file = reach(start, other, &hands, &|before, action, _| {
                let mut out = vec![0.0; n];
                self.over.read(before, action, &hands.list, &mut out);
                out
            });
            let usual = file.0.iter().sum::<f64>() / n as f64;
            let strange: Vec<f64> = file.0.iter().map(|&w| (w * UNEXPECTED < usual) as u8 as f64).collect();
            for way in &ways {
                let won = Attack { hands: &hands, me: HERO, way: *way, file: &plain, rare: self.rare, extra: &[], only: None }.work(start, &mine);
                let with = |w: &[f64]| {
                    let sum = |x: &[f64]| w.iter().zip(x).map(|(w, x)| w * x).sum::<f64>();
                    // No hand of the kind: nothing to win.
                    sum(&won) / sum(&meets).max(1e-300)
                };
                attack.push([with(&theirs), with(&vec![1.0; n]), with(&strange)]);
            }
        }
        Some(River {
            deal,
            pot: start.pot(),
            before: odd_before(start, HERO, &plain, &hands),
            worked,
            solves: guess.counts().solves + truth.counts().solves + others.iter().chain(&read).map(|o| o.counts().solves).sum::<u64>(),
            silent: a + b,
            moves,
            bits,
            sums: sums.to_vec(),
            streets,
            attack,
            sizes,
        })
    }

    /// [`River::sizes`]. The ways are the file, today's search, the one that knows the real hands (left out here), and then the others.
    fn sizes(&self, start: &State, hands: &Hands, (mine, theirs): (&[f64], &[f64]), ways: &[&dyn Moves]) -> Vec<(String, [f64; 2])> {
        let file = ways[0];
        let meets = hands.meets(mine);
        let any = vec![1.0; hands.list.len()];
        let won = |way: &dyn Moves, only: Option<Size>, extra: &[f64]| {
            let won = Attack { hands, me: HERO, way, file, rare: self.rare, extra, only }.work(start, mine);
            [theirs, &any].map(|w| {
                let sum = |x: &[f64]| w.iter().zip(x).map(|(w, x)| w * x).sum::<f64>();
                sum(&won) / sum(&meets)
            })
        };
        let mut out = Vec::new();
        let named = [("file".to_string(), file), ("guess".to_string(), ways[1])].into_iter();
        let others = (0..self.others.len()).map(|k| (format!("other{k}"), ways[WAYS.len() + k]));
        for (name, way) in named.chain(others) {
            out.push((format!("{name} all"), won(way, None, &TRIES)));
            out.push((format!("{name} known sizes"), won(way, None, &[])));
            for only in [Size::Tiny, Size::Usual, Size::Over] {
                out.push((format!("{name} {only:?}").to_lowercase(), won(way, Some(only), &TRIES)));
            }
        }
        out
    }
}
