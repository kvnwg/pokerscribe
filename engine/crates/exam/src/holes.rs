//! How much a perfect opponent wins from a bot at real spots (`docs/research/runs/exam/thinker/holes/README.md`).
//!
//! Hands are played with the plain file in every seat but one, and in that one the bot or the file, by a coin. Where a pot of two comes to
//! the street that is looked at, nothing more is dealt. The bot is asked at every place of the rest of the hand what it does with every
//! hand it can hold there. Then the best answer is worked out exactly: at each of his places the opponent takes, with every hand, the
//! move that wins the most from precisely that play. Beside it stand what the file would win in his place, and the same three
//! figures against the plain file.
//!
//! - **He** has the hands the file has there: up to the spot he played as the file does. From there on he knows everything about the bot
//!   but its cards. So what he wins is a lower bound of what somebody who plays the whole hand perfectly wins.
//! - **The bot** has the hands its own play brings there, and the plain file those of the file's. A spot comes up as often as the two bring it
//!   there ([`Seen::share`]), so the figures are per hand played and may be compared.
//! - **His sizes**: the file's menu, and on the street looked at also sizes that are on nobody's menu ([`Size`]), in his first bet or raise. What he wins with
//!   the menu and one of those sizes alone can stand beside it ([`Look::each`]).
//! - The cards of the players who folded are left out, as search leaves them out.
//!
//! The walk is checked against `subgame::exploit` in `tests/holes.rs`.

use std::sync::Arc;

use abstract_game::Offers;
use arena::mix;
use lbr::{card_mask, combo_cards, ActionProbs, PublicState, Strategy, NUM_COMBOS};
use nlhe::{Action, Card, Chips, Config, Rng, State, Street};
use search::cards::blocked;
use search::quality::rest::{oddness, Hands, Moves};
use search::real::{config, rebuild};
use search::table::RoundRoot;

use crate::forks::Shared;
use crate::people::unit;

/// What stands beside each other: he plays perfectly with every size, perfectly with the file's own sizes, and as the file. With [`Look::each`] then
/// perfectly with the file's own sizes and one of the odd ones, for each of them. Then the tricks that anybody can play ([`GIVES`]): he plays as the file,
/// but bets that size wherever he would check, for each size; then the same instead of every fold, instead of every call, and instead of every other bet or
/// raise. One bet or raise a street.
pub const HOW: [&str; 3] = ["perfect", "perfect, the file's sizes", "the file"];

/// What a trick gives up for its size: checks, folds, calls, and other bets and raises.
pub const GIVES: [fn(Action) -> bool; 4] =
    [|a| a == Action::Check, |a| a == Action::Fold, |a| a == Action::Call, |a| matches!(a, Action::RaiseTo(_))];

/// What each of his hands wins from here on, summed over the bot's hands that get here, in lanes ([`LAST`], [`BEFORE`]).
type Worth = Vec<Vec<f64>>;

/// Lanes. He may choose in several ways ([`Lanes::ways`]): with every size, with the file's sizes, and with each odd size alone beside the file's. On the river
/// a way has one lane, then comes the file's.
///
/// On the turn he may be shown only some of the rivers ([`Look::rivers`]). Then he makes up his mind on one half of them and is paid on the other, both
/// ways round. So he never profits from having seen what comes, and what he wins is at most what he wins with every river, on average. So a way has four
/// lanes there: the choices made on the first half, what follows from them on the second, and the other way round.
///
/// The tricks come after the file's lane. Nobody chooses in them.
#[derive(Clone, Copy)]
struct Lanes {
    ways: usize,
    tricks: usize,
    river: bool,
}

impl Lanes {
    /// The lane of the file's own play, the first in which he doesn't choose.
    fn file(self) -> usize {
        if self.river { self.ways } else { 4 * self.ways }
    }

    fn all(self) -> usize {
        self.file() + 1 + self.tricks
    }

    /// The lanes in which he chooses: the way, the lane, and the lane that follows it.
    fn choices(self) -> impl Iterator<Item = (usize, usize, Option<usize>)> {
        let half = move |i: usize| if self.river { (i, i, None) } else { (i / 2, 2 * i, Some(2 * i + 1)) };
        (0..if self.river { self.ways } else { 2 * self.ways }).map(half)
    }
}

/// A size on nobody's menu.
#[derive(Clone, Copy, Debug, PartialEq)]
pub enum Size {
    /// A share of the pot after a call.
    Pot(f64),
    /// So many big blinds, where nobody has bet yet.
    Blinds(f64),
    /// The least raise there is, after a bet.
    Least,
}

/// The seat of the bot. The button moves around it.
pub const BOT: usize = 0;

/// The odd sizes of the instrument's own test. (A third of the pot is where a file without small bets sees them.)
pub const ODD: [Size; 4] = [Size::Pot(1.0 / 3.0), Size::Pot(0.6), Size::Pot(1.25), Size::Pot(2.0)];

impl Size {
    /// The move, if he can make it.
    pub fn at(self, state: &State) -> Option<Action> {
        let legal = state.legal_actions().raise?;
        let (seat, bet) = (state.current_player().expect("he acts"), state.max_bet());
        let to = match self {
            Size::Pot(share) => bet + (share * (state.pot() + bet - state.bets()[seat]) as f64).round() as Chips,
            Size::Blinds(n) if bet == 0 => (n * state.big_blind() as f64).round() as Chips,
            Size::Least if bet > 0 => legal.min_to,
            _ => return None,
        };
        Some(Action::RaiseTo(to.clamp(legal.min_to, legal.max_to)))
    }
}

/// Cards still to come for two hands and a turn board.
const RIVERS: f64 = 44.0;

pub struct Look<'a> {
    /// The seat of the bot in these states.
    pub bot_seat: usize,
    pub bot: &'a dyn Moves,
    pub file: &'a dyn Moves,
    pub menu: &'a dyn Offers,
    /// His sizes besides the menu, in his first bet or raise of the street where the walk starts.
    pub odd: &'a [Size],
    /// Each of these sizes also by itself, beside the menu's, and as a trick.
    pub each: bool,
    /// From a turn on: the rivers that are played, in two halves. `None`: all of them.
    pub rivers: Option<[Vec<Card>; 2]>,
    /// Places that the bot gets to more rarely than this, in shares of its hands at the start, are played on by the file.
    pub rare: f64,
}

struct Walk<'a> {
    look: &'a Look<'a>,
    /// The street of the start: odd sizes are offered there alone.
    first: Street,
    lanes: Lanes,
    list: &'a [[Card; 2]],
    /// On the river, the same hands by strength.
    river: Option<&'a Hands>,
    /// The bot's hands at the start of the walk, all together.
    all: f64,
}

/// The hands a board leaves.
pub fn left(board: &[Card]) -> Vec<[Card; 2]> {
    let mask = card_mask(board);
    (0..NUM_COMBOS).filter(|&c| !blocked(c, mask)).map(combo_cards).collect()
}

/// For each hand, how much of `reach` it can meet.
pub fn meets(list: &[[Card; 2]], reach: &[f64]) -> Vec<f64> {
    let (mut total, mut card) = (0.0, [0.0; 52]);
    for (&[a, b], &x) in list.iter().zip(reach) {
        total += x;
        card[a as usize] += x;
        card[b as usize] += x;
    }
    list.iter().zip(reach).map(|(&[a, b], &x)| total - card[a as usize] - card[b as usize] + x).collect()
}

fn dot(a: &[f64], b: &[f64]) -> f64 {
    a.iter().zip(b).map(|(x, y)| x * y).sum()
}

impl Look<'_> {
    /// Works out the rest of the hand from `start`, the start of a turn or a river with two players. `reach`: the bot's chance of being here with
    /// each hand of [`left`]. For each of his hands what he wins, less what he has put into the pot before, in chips, summed over `reach`. In the order of [`HOW`].
    pub fn work(&self, start: &State, reach: &[f64]) -> Vec<Vec<f64>> {
        let street = start.street();
        let board = &start.board()[..street.board_len()];
        let (list, river) = (left(board), (street == Street::River).then(|| Hands::on(board)));
        let list = river.as_ref().map_or(&list, |h| &h.list);
        let alone = if self.each { self.odd.len() } else { 0 };
        let lanes = Lanes { ways: 2 + alone, tricks: GIVES.len() * alone, river: river.is_some() };
        let walk = Walk { look: self, first: street, lanes, list, river: river.as_ref(), all: reach.iter().sum() };
        let mut worth = walk.go(start, reach.to_vec(), false);
        let tricks = worth.split_off(lanes.file() + 1);
        let file = worth.pop().expect("its lane");
        let paid = |way: usize| match lanes.river {
            true => worth[way].clone(),
            false => worth[4 * way + 1].iter().zip(&worth[4 * way + 3]).map(|(x, y)| 0.5 * (x + y)).collect(),
        };
        let mut out: Vec<Vec<f64>> = (0..lanes.ways).map(paid).collect();
        out.insert(2, file);
        out.extend(tricks);
        out
    }

    /// His moves at `state`: those of the menu and the file's own first, how many they are, and then the odd sizes. Each with the numbers of the odd sizes that it is.
    fn his(&self, state: &State, first: Street, played: &[(Action, Vec<f64>)]) -> (Vec<(Action, Vec<usize>)>, usize) {
        let mut menu = Vec::new();
        self.menu.offer(state, &mut menu);
        for (a, _) in played {
            if !menu.contains(a) {
                menu.push(*a);
            }
        }
        let known = menu.len();
        let mut moves: Vec<(Action, Vec<usize>)> = menu.into_iter().map(|a| (a, vec![])).collect();
        let seat = state.current_player().expect("he acts");
        let raised = state.history().iter().any(|m| m.street == first && m.seat as usize == seat && matches!(m.action, Action::RaiseTo(_)));
        if state.street() == first && !raised {
            for (i, size) in self.odd.iter().enumerate() {
                let Some(to) = size.at(state) else { continue };
                match moves.iter().position(|m| m.0 == to) {
                    Some(at) => moves[at].1.push(i),
                    None => moves.push((to, vec![i])),
                }
            }
        }
        (moves, known)
    }
}

impl Walk<'_> {
    fn street(&self) -> Street {
        if self.river.is_some() { Street::River } else { Street::Turn }
    }

    fn nothing(&self) -> Worth {
        self.alike(vec![0.0; self.list.len()])
    }

    /// The same in every lane.
    fn alike(&self, v: Vec<f64>) -> Worth {
        vec![v; self.lanes.all()]
    }

    /// `file`: the bot's places are the file's from here on, as they come up too rarely.
    fn go(&self, state: &State, reach: Vec<f64>, file: bool) -> Worth {
        let Some(seat) = state.current_player() else { return self.end(state, &reach) };
        if state.street() != self.street() {
            return self.deal(state, &reach, Some(file));
        }
        let public = PublicState::new(state);
        let after = |action: Action, reach: Vec<f64>, file: bool| {
            let mut next = state.clone();
            next.apply(action).expect("a legal move");
            self.go(&next, reach, file)
        };
        let mut out = self.nothing();
        if seat == self.look.bot_seat {
            let file = file || reach.iter().sum::<f64>() < self.look.rare * self.all;
            for (action, p) in if file { self.look.file } else { self.look.bot }.moves(&public, self.list, &reach) {
                let next: Vec<f64> = reach.iter().zip(&p).map(|(x, p)| x * p).collect();
                if next.iter().any(|&x| x > 0.0) {
                    for (o, v) in out.iter_mut().zip(after(action, next, file)) {
                        o.iter_mut().zip(v).for_each(|(o, v)| *o += v);
                    }
                }
            }
            return out;
        }
        let played = self.look.file.moves(&public, self.list, &vec![1.0; self.list.len()]);
        let (moves, known) = self.look.his(state, self.first, &played);
        for (_, lane, _) in self.lanes.choices() {
            out[lane].fill(f64::NEG_INFINITY);
        }
        let sizes = self.look.odd.len();
        // What a trick gives up, and whether it can here.
        let given: Vec<Vec<f64>> = GIVES
            .iter()
            .map(|gives| {
                let mut all = vec![0.0; self.list.len()];
                played.iter().filter(|x| gives(x.0)).for_each(|x| all.iter_mut().zip(&x.1).for_each(|(a, p)| *a += p));
                all
            })
            .collect();
        let swaps: Vec<Option<&Vec<f64>>> = (0..self.lanes.tricks).map(|t| moves.iter().any(|m| m.1.contains(&(t % sizes))).then(|| &given[t / sizes])).collect();
        for (i, (action, odd)) in moves.iter().enumerate() {
            let action = *action;
            let worth = after(action, reach.clone(), file);
            for (way, lane, follows) in self.lanes.choices() {
                if i >= known && way > 0 && !odd.iter().any(|x| x + 2 == way) {
                    continue;
                }
                for h in 0..self.list.len() {
                    if worth[lane][h] > out[lane][h] {
                        out[lane][h] = worth[lane][h];
                        if let Some(f) = follows {
                            out[f][h] = worth[f][h];
                        }
                    }
                }
            }
            let mut plays = |lane: usize, p: &[f64]| out[lane].iter_mut().zip(p.iter().zip(&worth[lane])).for_each(|(o, (p, v))| *o += p * v);
            let own = played.iter().find(|x| x.0 == action).map(|x| &x.1);
            if let Some(p) = own {
                plays(self.lanes.file(), p);
            }
            for (t, swap) in swaps.iter().enumerate() {
                let lane = self.lanes.file() + 1 + t;
                if let (Some(p), false) = (own, swap.is_some() && GIVES[t / sizes](action)) {
                    plays(lane, p);
                }
                if let (Some(p), true) = (swap, odd.contains(&(t % sizes))) {
                    plays(lane, p);
                }
            }
        }
        out
    }

    /// The hand is over: somebody folded, or the cards decide.
    fn end(&self, state: &State, reach: &[f64]) -> Worth {
        let bot = self.look.bot_seat;
        let him = (0..state.num_players()).find(|&s| s != bot && !state.is_folded(s));
        let alone = |win: f64| self.alike(meets(self.list, reach).iter().map(|m| win * m).collect());
        // Whoever folded last on these streets is he, if nobody but the bot is left.
        let paid = |s: usize| state.committed()[s] as f64;
        let Some(him) = him else {
            let last = state.history().last().expect("somebody folded").seat as usize;
            return alone(-paid(last));
        };
        let pot = state.pot() as f64;
        if state.is_folded(bot) {
            return alone(pot - paid(him));
        }
        let Some(hands) = self.river else { return self.deal(state, reach, None) };
        let (wins, ties) = hands.against(reach);
        let met = meets(self.list, reach);
        self.alike((0..met.len()).map(|h| pot * (wins[h] + 0.5 * ties[h]) - paid(him) * met[h]).collect())
    }

    /// The rivers after a turn: played on (`Some`, whether by the file), or shown at once, and then all of them.
    fn deal(&self, state: &State, reach: &[f64], on: Option<bool>) -> Worth {
        let turn = &state.board()[..Street::Turn.board_len()];
        let table = config(&PublicState::new(state));
        let mut out = self.nothing();
        let every: Vec<Card> = (0..52).filter(|c| !turn.contains(c)).collect();
        // A card, and what it counts in each half: all the rivers of a half stand for all there are.
        let cards: Vec<(Card, [f64; 2])> = match (&self.look.rivers, on) {
            (Some(halves), Some(_)) => {
                let counts = |i: usize| every.len() as f64 / halves[i].len() as f64;
                let one = |i: usize| halves[i].iter().map(move |&c| (c, if i == 0 { [counts(0), 0.0] } else { [0.0, counts(1)] }));
                one(0).chain(one(1)).collect()
            }
            _ => every.iter().map(|&c| (c, [1.0, 1.0])).collect(),
        };
        for (card, counts) in cards {
            let board = [turn, &[card]].concat();
            let hands = Hands::on(&board);
            // Where each hand of this river stands in the turn's list, which has the same order.
            let at: Vec<usize> = (0..self.list.len()).filter(|&i| !self.list[i].contains(&card)).collect();
            debug_assert!(at.iter().zip(&hands.list).all(|(&i, h)| self.list[i] == *h));
            let here: Vec<f64> = at.iter().map(|&i| reach[i]).collect();
            let last = Lanes { river: true, ..self.lanes };
            let walk = Walk { lanes: last, list: &hands.list, river: Some(&hands), ..*self };
            let next = rebuild(&table, state.history(), &board);
            let worth = match on {
                Some(file) => walk.go(&next, here, file),
                None => walk.end(&next, &here),
            };
            let mut add = |lane: usize, from: usize, counts: f64| {
                at.iter().zip(&worth[from]).for_each(|(&i, v)| out[lane][i] += counts * v / RIVERS);
            };
            // Two choices of a kind, made on the first half and on the second, each paid on the other.
            for (n, (way, lane, follows)) in self.lanes.choices().enumerate() {
                add(lane, way, counts[n % 2]);
                add(follows.expect("a turn's lanes"), way, counts[1 - n % 2]);
            }
            for t in 0..=self.lanes.tricks {
                add(self.lanes.file() + t, last.file() + t, 0.5 * (counts[0] + counts[1]));
            }
        }
        out
    }
}

/// A strategy's moves with every hand, asked move by move for all hands at once: the same as [`search::quality::rest::Asked`], and much faster for a file.
pub struct AtOnce<'a, S: ?Sized>(pub &'a S);

impl<S: Strategy + ?Sized> Moves for AtOnce<'_, S> {
    fn moves(&self, public: &PublicState<'_>, hands: &[[Card; 2]], weights: &[f64]) -> Vec<(Action, Vec<f64>)> {
        let (mut out, mut told): (Vec<(Action, Vec<f64>)>, _) = (Vec::new(), vec![0.0; hands.len()]);
        let mut probs = ActionProbs::new();
        for h in 0..hands.len() {
            if weights[h] <= 0.0 || told[h] > 1.0 - 1e-9 {
                continue;
            }
            // This hand makes a move that none before it made.
            probs.clear();
            self.0.action_probs(public, hands[h], &mut probs);
            for &(action, p) in probs.as_slice() {
                if p > 0.0 && out.iter().all(|m| m.0 != action) {
                    let mut all = vec![0.0; hands.len()];
                    self.0.action_prob_for_range(public, action, hands, &mut all);
                    told.iter_mut().zip(&all).for_each(|(t, p)| *t += p);
                    out.push((action, all));
                }
            }
            assert!((told[h] - 1.0).abs() < 1e-6, "its chances for one hand and for all hands don't agree");
        }
        out
    }
}

/// Every hand's chance to make all the moves of `seat` up to `start`.
pub fn reach(start: &State, seat: usize, list: &[[Card; 2]], strategy: &Shared) -> Vec<f64> {
    let mut state = rebuild(&config(&PublicState::new(start)), &[], start.board());
    let mut out = vec![1.0; list.len()];
    for m in start.history() {
        if m.seat as usize == seat {
            let mut p = vec![0.0; list.len()];
            strategy.action_prob_for_range(&PublicState::new(&state), m.action, list, &mut p);
            out.iter_mut().zip(p).for_each(|(x, p)| *x *= p);
        }
        state.apply(m.action).expect("it was played");
    }
    out
}

pub struct Job {
    pub file: Shared,
    /// A bot for one hand, with nothing remembered of others.
    pub bot: Box<dyn Fn() -> Bot + Send + Sync>,
    pub menu: Arc<dyn Offers + Send + Sync>,
    pub street: Street,
    pub odd: Vec<Size>,
    /// [`Look::each`].
    pub each: bool,
    /// From a turn on: how many rivers are in each half of those that are played ([`Look::rivers`]); 0 for all rivers.
    pub rivers: usize,
    pub rare: f64,
    pub seed: u64,
}

/// The bot in its two roles, which are one: whoever says his chances hand by hand, and for all hands at once.
pub struct Bot {
    pub strategy: Shared,
    pub moves: Arc<dyn Moves + Send + Sync>,
}

impl Bot {
    /// Anybody who is asked hand by hand.
    pub fn plain(strategy: Shared) -> Bot {
        struct Plain(Shared);
        impl Moves for Plain {
            fn moves(&self, public: &PublicState<'_>, hands: &[[Card; 2]], weights: &[f64]) -> Vec<(Action, Vec<f64>)> {
                AtOnce(&*self.0).moves(public, hands, weights)
            }
        }
        Bot { moves: Arc::new(Plain(Arc::clone(&strategy))), strategy }
    }
}

/// One spot. Everything is in chips per hand played, once divided by the number of deals.
#[derive(Clone, Debug, PartialEq)]
pub struct Seen {
    pub deal: u64,
    /// The bot played the seat up to here, not the file.
    pub by_bot: bool,
    pub pot: Chips,
    /// He acts second (0), first after a hand in which the bot bet or raised last (1), or first otherwise (2).
    pub place: u8,
    /// How often the file comes here, and the bot, by how often this program comes here.
    pub share: [f64; 2],
    /// What he wins from the file, and from the bot, each times its share: [`HOW`].
    pub wins: [Vec<f64>; 2],
}

impl Job {
    /// Deal number `deal`: the state where a pot of two starts the street, with a move left for chips.
    fn played(&self, bot: &Shared, by_bot: bool, deal: u64) -> Option<State> {
        let table = Config::new(&[100 * 100; 6], 50, 100, 0, deal as usize % 6).expect("a table");
        let own = mix(mix(self.seed, 0x686f_6c65), deal);
        let mut state = State::from_seed(&table, own);
        let mut draws = Rng::new(mix(own, 1));
        while let Some(seat) = state.current_player() {
            if state.is_folded(BOT) {
                return None;
            }
            if state.street() == self.street {
                let two = RoundRoot::at(&PublicState::new(&state), self.street).and_then(|r| r.heads_up())?;
                return two.contains(&BOT).then_some(state);
            }
            let who = if seat == BOT && by_bot { bot } else { &self.file };
            let mut probs = ActionProbs::new();
            who.action_probs(&PublicState::new(&state), state.hole_cards(seat), &mut probs);
            state.apply(probs.sample(unit(&mut draws)).expect("a play")).expect("a legal move");
        }
        None
    }

    /// Plays one deal: its spot, who played the seat, and how often file and bot come there by how often this program does.
    fn spot(&self, bot: &Bot, deal: u64) -> Option<Spot> {
        let by_bot = mix(mix(self.seed, 0x636f_696e), deal) & 1 == 1;
        let start = self.played(&bot.strategy, by_bot, deal)?;
        let him = (0..start.num_players()).find(|&s| s != BOT && !start.is_folded(s)).expect("a pot of two");
        let list = left(&start.board()[..self.street.board_len()]);
        let his = reach(&start, him, &list, &self.file);
        let mine = [&self.file, &bot.strategy].map(|s| reach(&start, BOT, &list, s));
        let met = meets(&list, &his);
        let often = [0, 1].map(|i| dot(&mine[i], &met));
        let all = 0.5 * (often[0] + often[1]);
        Some(Spot { start, by_bot, his, mine, all, share: often.map(|x| x / all) })
    }

    /// Whether the bot played the seat up to a deal's spot, and [`Seen::share`], without working the spot out.
    pub fn deal_shares(&self, deal: u64) -> Option<(bool, [f64; 2])> {
        self.spot(&(self.bot)(), deal).map(|s| (s.by_bot, s.share))
    }

    /// The rivers of a deal's turn that are played, drawn from all that are left.
    fn rivers(&self, start: &State, deal: u64) -> Option<[Vec<Card>; 2]> {
        if self.street != Street::Turn || self.rivers == 0 {
            return None;
        }
        let mut left: Vec<Card> = (0..52).filter(|c| !start.board().contains(c)).collect();
        let mut draws = Rng::new(mix(mix(self.seed, 0x7269_7665), deal));
        for i in 0..2 * self.rivers {
            let j = i + (unit(&mut draws) * (left.len() - i) as f64) as usize;
            left.swap(i, j);
        }
        Some([left[..self.rivers].to_vec(), left[self.rivers..2 * self.rivers].to_vec()])
    }

    /// Plays one deal and works out its spot, if it has one.
    pub fn deal(&self, deal: u64) -> Option<Seen> {
        let bot = (self.bot)();
        let Spot { start, by_bot, his, mine, all, share } = self.spot(&bot, deal)?;
        let file = AtOnce(&*self.file);
        let ways: [&dyn Moves; 2] = [&file, &*bot.moves];
        let wins = [0, 1].map(|i| {
            let rivers = self.rivers(&start, deal);
            let look = Look { bot_seat: BOT, bot: ways[i], file: &file, menu: &*self.menu, odd: &self.odd, each: self.each, rivers, rare: self.rare };
            if share[i] <= 0.0 {
                return vec![0.0; 3 + if self.each { (1 + GIVES.len()) * self.odd.len() } else { 0 }];
            }
            look.work(&start, &mine[i]).iter().map(|v| dot(v, &his) / all).collect()
        });
        let last = start.history().iter().rfind(|m| matches!(m.action, Action::RaiseTo(_))).map(|m| m.seat as usize);
        let place = if start.current_player() == Some(BOT) { 0 } else if last == Some(BOT) { 1 } else { 2 };
        Some(Seen { deal, by_bot, pot: start.pot(), place, share, wins })
    }
}

/// One deal's spot: his chance of every hand, the file's and the bot's, and all pairs that can meet, weighted.
struct Spot {
    start: State,
    by_bot: bool,
    his: Vec<f64>,
    mine: [Vec<f64>; 2],
    all: f64,
    share: [f64; 2],
}

/// The file with a hole made on purpose: after the flop in pots of two, facing a bet or raise of a size that isn't on the menu, it folds this share of the
/// hands it would call with. Nobody who bets the menu's sizes alone can see it.
pub struct Shy {
    pub file: Shared,
    pub menu: Arc<dyn Offers + Send + Sync>,
    pub share: f64,
}

impl Shy {
    fn odd(&self, public: &PublicState<'_>) -> bool {
        let Some(at) = public.history().iter().rposition(|m| matches!(m.action, Action::RaiseTo(_))) else { return false };
        let last = &public.history()[at];
        if last.street != public.street() || RoundRoot::at(public, public.street()).and_then(|r| r.heads_up()).is_none() {
            return false;
        }
        let before = rebuild(&config(public), &public.history()[..at], public.board());
        let mut menu = Vec::new();
        self.menu.offer(&before, &mut menu);
        oddness(&PublicState::new(&before), last.action, menu.into_iter()) > 0
    }

    fn folds_more(&self, public: &PublicState<'_>) -> bool {
        public.street() != Street::Preflop && public.legal_actions().fold && self.odd(public)
    }
}

impl Strategy for Shy {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        self.file.action_probs(public, hole, out);
        if !self.folds_more(public) {
            return;
        }
        let calls = out.prob(Action::Call);
        let rest: Vec<(Action, f64)> = out.as_slice().iter().copied().filter(|x| !matches!(x.0, Action::Call | Action::Fold)).collect();
        let folds = out.prob(Action::Fold) + self.share * calls;
        out.clear();
        out.push(Action::Fold, folds);
        out.push(Action::Call, calls * (1.0 - self.share));
        rest.into_iter().for_each(|(a, p)| out.push(a, p));
    }

    fn action_prob_for_range(&self, public: &PublicState<'_>, action: Action, hands: &[[Card; 2]], out: &mut [f64]) {
        self.file.action_prob_for_range(public, action, hands, out);
        if !matches!(action, Action::Call | Action::Fold) || !self.folds_more(public) {
            return;
        }
        if action == Action::Call {
            return out.iter_mut().for_each(|p| *p *= 1.0 - self.share);
        }
        let mut calls = vec![0.0; hands.len()];
        self.file.action_prob_for_range(public, Action::Call, hands, &mut calls);
        out.iter_mut().zip(calls).for_each(|(p, c)| *p += self.share * c);
    }
}

/// The file without its rare moves after the flop in pots of two alone: every move under this share is dropped, the others share its part, and the likeliest stays
/// if none is left. `holes cut` makes the same bot as a file. This one is asked at the table, so a file that doesn't fit into memory can sit with the hole too.
pub struct Cut2 {
    pub file: Shared,
    pub under: f64,
}

impl Cut2 {
    fn cuts(public: &PublicState<'_>) -> bool {
        public.street() != Street::Preflop && RoundRoot::at(public, public.street()).and_then(|r| r.heads_up()).is_some()
    }

    fn cut(&self, chances: &mut [f64]) {
        let (total, most) = chances.iter().fold((0.0, 0.0f64), |(t, m), &p| (t + p, m.max(p)));
        let least = most.min(self.under * total);
        chances.iter_mut().filter(|p| **p < least).for_each(|p| *p = 0.0);
        let left: f64 = chances.iter().sum();
        if left > 0.0 {
            chances.iter_mut().for_each(|p| *p /= left);
        }
    }
}

impl Moves for Cut2 {
    fn moves(&self, public: &PublicState<'_>, hands: &[[Card; 2]], weights: &[f64]) -> Vec<(Action, Vec<f64>)> {
        let mut out = AtOnce(&*self.file).moves(public, hands, weights);
        if Cut2::cuts(public) {
            for h in 0..hands.len() {
                let mut chances: Vec<f64> = out.iter().map(|m| m.1[h]).collect();
                self.cut(&mut chances);
                out.iter_mut().zip(chances).for_each(|(m, p)| m.1[h] = p);
            }
        }
        out
    }
}

impl Strategy for Cut2 {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        let mut file = ActionProbs::new();
        self.file.action_probs(public, hole, &mut file);
        let mut told: Vec<(Action, f64)> = Vec::new();
        for &(action, _) in file.as_slice() {
            if told.iter().all(|x| x.0 != action) {
                told.push((action, file.prob(action)));
            }
        }
        if Cut2::cuts(public) {
            let mut chances: Vec<f64> = told.iter().map(|x| x.1).collect();
            self.cut(&mut chances);
            told.iter_mut().zip(chances).for_each(|(x, p)| x.1 = p);
        }
        told.into_iter().filter(|x| x.1 > 0.0).for_each(|(a, p)| out.push(a, p));
    }

    fn action_prob_for_range(&self, public: &PublicState<'_>, action: Action, hands: &[[Card; 2]], out: &mut [f64]) {
        out.fill(0.0);
        if let Some((_, p)) = self.moves(public, hands, &vec![1.0; hands.len()]).into_iter().find(|m| m.0 == action) {
            out.copy_from_slice(&p);
        }
    }
}
