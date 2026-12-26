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
use search::quality::rest::{odd_before, Asked, Hands, Moves, Rest, Worked};
use search::real::{config, rebuild, rebuild_seen};
use search::table::{RoundRoot, TableRanges};

use crate::people::unit;
use crate::tables::{table, Kind, OTHERS};

/// Any strategy of ours or somebody else's.
pub type Shared = Arc<dyn Strategy + Send + Sync>;

/// The most sizes a weak player's bets at one point are put together to.
pub const SIZES: usize = 3;

/// A weak player asked many times with every hand, as it can't say its chances.
///
/// How big it bets doesn't depend on its hand in any of the three kinds, only on the spot and on chance. So the hand is told by
/// what kind of move it makes, and the sizes are counted over all hands together.
pub struct Weak {
    agent: Agent,
    /// How often it is asked with each hand.
    draws: u64,
    /// Its own set of draws.
    seed: u64,
}

/// What a weak player did at one point: with each hand, how often it folded or checked, called, and raised, and the
/// sizes it raised to with their shares, in order of size.
struct Seen {
    out: Action,
    kinds: [Vec<f64>; 3],
    sizes: Vec<(Chips, f64)>,
}

impl Weak {
    pub fn new(agent: Agent, draws: u64, seed: u64) -> Weak {
        Weak { agent, draws, seed }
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
        };
        let one = 1.0 / self.draws as f64;
        for (h, &hand) in hands.iter().enumerate().filter(|x| weights[x.0] > 0.0) {
            known[seat] = Some(hand);
            let state = rebuild_seen(&table, public.history(), public.board(), &known);
            let own = mix(mix(self.seed, hand[0] as u64), hand[1] as u64);
            for k in 0..self.draws {
                let view = View::new(&state, seat, mix(own, k));
                let action = player.act(&view);
                match if legal.allows(action) { action } else { view.check_or_fold() } {
                    Action::Fold | Action::Check => seen.kinds[0][h] += one,
                    Action::Call => seen.kinds[1][h] += one,
                    Action::RaiseTo(to) => {
                        seen.kinds[2][h] += one;
                        match seen.sizes.binary_search_by_key(&to, |s| s.0) {
                            Ok(i) => seen.sizes[i].1 += one * weights[h],
                            Err(i) => seen.sizes.insert(i, (to, one * weights[h])),
                        }
                    }
                }
            }
        }
        seen
    }

    /// The chance of each hand to make a move of this kind here. The size says nothing.
    pub fn chances(&self, public: &PublicState<'_>, action: Action, hands: &[[Card; 2]], weights: &[f64]) -> Vec<f64> {
        let [out, call, raise] = self.ask(public, hands, weights).kinds;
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

impl Moves for Weak {
    fn moves(&self, public: &PublicState<'_>, hands: &[[Card; 2]], weights: &[f64]) -> Vec<(Action, Vec<f64>)> {
        let Seen { out, kinds: [fold, call, raise], sizes } = self.ask(public, hands, weights);
        let mut moves = vec![(out, fold), (Action::Call, call)];
        for (to, share) in grouped(&sizes) {
            moves.push((Action::RaiseTo(to), raise.iter().map(|p| p * share).collect()));
        }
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
/// seat is still in and somebody has a move there.
fn played(file: &Shared, others: &[Agent], seed: u64, deal: u64) -> Option<State> {
    let players = others.len() + 1;
    let table = Config::new(&vec![100 * 100; players], 50, 100, 0, deal as usize % players).expect("a table");
    let own = mix(mix(seed, 0x6465_616c), deal);
    let mut state = State::from_seed(&table, own);
    let mut draws = Rng::new(mix(own, 1));
    let mut bots: Vec<Box<dyn Player>> = others.iter().map(|a| a.player()).collect();
    while let Some(seat) = state.current_player() {
        if state.is_folded(HERO) {
            return None;
        }
        if state.street() == Street::River {
            return Some(state);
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
    None
}

pub struct Job {
    /// Today's search, on the plain file.
    pub over: Arc<Over<dyn Strategy + Send + Sync>>,
    /// Other searchers on the same file, played on the same rivers. Their values come after the three [`WAYS`], and the difference of
    /// each to today's search after the three [`PAIRS`].
    pub others: Vec<Over<dyn Strategy + Send + Sync>>,
    /// And others that are given the other player's real chances of every hand, as the third way is. They come last.
    pub told: Vec<Over<dyn Strategy + Send + Sync>>,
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
}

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
}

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
        for deal in number * self.hands..(number + 1) * self.hands {
            let Some(start) = played(file, &agents, self.seed, deal) else { continue };
            let two = RoundRoot::at(&PublicState::new(&start), Street::River).and_then(|r| r.heads_up());
            let Some(two) = two else { continue };
            let other = two[(two[0] == HERO) as usize];
            match self.river(file, &start, other, &agents[other - 1], deal) {
                Some(river) => row.rivers.push(river),
                None => row.failed += 1,
            }
        }
        Ok(row)
    }

    fn river(&self, file: &Shared, start: &State, other: usize, agent: &Agent, deal: u64) -> Option<River> {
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
        let told = self.told.iter().map(|o| o.beside(Some(Arc::clone(&given))));
        let others: Vec<_> = self.others.iter().map(|o| o.beside(None)).chain(told).collect();
        let mut ways: Vec<&dyn Moves> = vec![&plain, &guess, &truth];
        ways.extend(others.iter().map(|o| o as &dyn Moves));
        let pairs: Vec<(usize, usize)> = PAIRS.into_iter().chain((WAYS.len()..ways.len()).map(|w| (w, 1))).collect();
        let rest = Rest { hands: &hands, me: HERO, ways: &ways, them, pairs: &pairs, rare: self.rare };
        let worked = rest.work(start, &mine, &theirs)?;
        Some(River {
            deal,
            pot: start.pot(),
            before: odd_before(start, HERO, &plain, &hands),
            worked,
            solves: guess.counts().solves + truth.counts().solves + others.iter().map(|o| o.counts().solves).sum::<u64>(),
            silent: a + b,
        })
    }
}
