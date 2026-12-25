//! What a bot that thinks wins more than its plain file, counted at the forks alone (`docs/research/runs/exam/thinker/README.md`).
//!
//! **The idea.** Let the bot play its hands. Wherever it would play otherwise than the plain file, play both moves out many times,
//! *with the plain file in the bot's seat from there on*, and add up the differences. That sum is, on average, exactly what the bot
//! wins more than the plain file:
//!
//! ```text
//! bot - file = the mean, over hands the bot plays, of the sum over its decisions of
//!              (value of the bot's mix of moves - value of the file's mix), both valued with the file playing on
//! ```
//!
//! Each term is what changes when the bot plays one decision more itself, so the terms add up to the whole and nothing is counted
//! twice. (In the literature: the performance difference lemma.) Nothing is left out either: a later move of the bot's is counted
//! at its own decision. `tests/forks.rs` checks it to the last digit on small games.
//!
//! **What it needs**: that the file, the cards and the others don't remember. The bot may. No play-out asks the bot to think.
//!
//! **Calmer still.** Every term may be averaged over whatever the bot can't influence. [`Hands`] says over what: the cards to
//! come (always), our own hand by the bot's own chances, and the others' hands by theirs.
//!
//! Two seatings, as in the exam: the bot alone among five others, or one of the others alone among five of the bot, whose chips
//! then count.

use std::sync::Arc;
use std::time::Instant;

use arena::{all_in_equity, mix, Agent, Player, View, DEFAULT_MAX_RUNOUTS};
use lbr::{card_mask, combo_cards, combo_index, ActionProbs, PublicState, Strategy, NUM_COMBOS};
use nlhe::{Action, Card, Config, EvalRanker, Rng, State, Street, MAX_PLAYERS};

use crate::open_book::{Open, CALL, CHECK, FOLD, RAISE};
use crate::people::unit;
use crate::tables::{table, Kind, OTHERS};

/// Any strategy that says its chances.
pub type Shared = Arc<dyn Strategy + Send + Sync>;

/// The five others, or the one in the other seating.
pub enum Five {
    /// A new table of weak players for every number.
    Weak(Kind),
    /// Copies of one strategy.
    Strong(Shared),
}

/// A bot that is measured against the plain file.
pub struct Arm {
    pub plays: Shared,
    /// Its chances for a hand it doesn't hold can't be asked (a searcher that thinks about its own hand). Its hand then stays as it was dealt.
    pub one_hand: bool,
}

/// How one decision is averaged. Every way has the same mean.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Hands {
    /// Everybody holds what they were dealt.
    Dealt,
    /// The seat that decides holds any hand it could have here, by the bot's chances.
    Own,
    /// So does everybody still in, by their own chances.
    All,
}

impl Hands {
    pub const WAYS: [Hands; 3] = [Hands::Dealt, Hands::Own, Hands::All];
}

pub struct Job {
    /// The plain file: it plays on in every play-out, and its chips are the bots' yardstick.
    pub plain: Shared,
    pub arms: Vec<Arm>,
    pub five: Five,
    /// One of the others alone among five of the bot.
    pub lone: bool,
    /// Who the weak players are: a tuning seed of the exam's.
    pub players: u64,
    /// Every card and draw.
    pub seed: u64,
    /// Hands for each table number.
    pub hands: u64,
    /// Pairs of play-outs for each fork and way.
    pub pairs: usize,
    /// The bots play as the file before the flop. Checked at every decision with the hand that was dealt.
    pub same_before_flop: bool,
    /// A hand whose pot at the flop is smaller than this many big blinds is looked at with a chance of its pot over this, and then
    /// counts as many times more. 0: every hand.
    pub whole_from: f64,
    /// Only the last of [`Hands::WAYS`], for a third of the time.
    pub last_way: bool,
    /// The kind of a decision, 0 to [`PILES`] - 1: the forks are added up by it too.
    pub pile: Option<Pile>,
}

/// Says of which kind a decision is, from what everybody can see.
pub type Pile = Box<dyn Fn(&PublicState<'_>) -> usize + Send + Sync>;
pub const PILES: usize = 24;

/// The forks of one kind of decision.
#[derive(Clone, Copy, Debug, Default, PartialEq)]
pub struct Heap {
    /// Decisions of this kind, and those where some hand would play otherwise.
    pub decisions: u64,
    pub forks: u64,
    /// How far the two mixes are apart at these forks, added up: 1 for a fork where they never make the same move.
    pub apart: f64,
    /// Their sum by the last way, in chips.
    pub value: f64,
}

/// What one bot's hands of one table number add up to, in chips.
#[derive(Clone, Copy, Debug, Default, PartialEq)]
pub struct Sums {
    /// The bot's chips minus the plain file's on the same cards and dice, all-in equity in place of the run-outs.
    pub chips: f64,
    /// The sum of its forks, by [`Hands::WAYS`].
    pub ways: [f64; 3],
    /// The variance that the play-outs themselves add to each.
    pub noise: [f64; 3],
    /// The third way by street.
    pub streets: [f64; 4],
    /// The third way by [`Job::pile`].
    pub piles: [Heap; PILES],
    /// Decisions looked at, and those where some hand would play otherwise.
    pub decisions: u64,
    pub forks: u64,
    /// Seconds in the bot's own thinking, and in the play-outs.
    pub thinking: f64,
    pub pricing: f64,
}

pub struct Row {
    pub number: u64,
    pub hands: u64,
    pub arms: Vec<Sums>,
}

/// Before two moves are played out, this many deals are drawn, and the play-outs go to those where the moves differ most.
const DRAWN: usize = 1000;

/// The seat whose chips count.
pub const HERO: usize = 0;

/// The others at one table number.
struct Table {
    agents: Vec<Agent>,
    open: Vec<Open>,
}

/// One hand as it goes: every state in which somebody moved, and each seat's chances to have come here with each hand.
struct Seen {
    before: Vec<State>,
    /// How many of the moves each seat's weights know.
    known: [usize; MAX_PLAYERS],
    weights: [Vec<f64>; MAX_PLAYERS],
}

/// The chances of one decision: a row for each hand asked, a column for each move.
struct Moves {
    actions: Vec<Action>,
    /// By hand (a combo index), then move: the bot's chance and the file's.
    rows: Vec<Option<Vec<[f64; 2]>>>,
}

impl Moves {
    /// How far the two mixes of this hand are apart: 0 the same, 1 never the same move.
    fn apart(&self, hand: usize) -> f64 {
        self.rows[hand].as_ref().map_or(0.0, |r| 0.5 * r.iter().map(|x| (x[0] - x[1]).abs()).sum::<f64>())
    }

    /// Two moves of a hand whose mixes differ: one that the bot plays more often, one that the file does, each by how much more.
    fn two(&self, hand: usize, u: f64) -> [Action; 2] {
        let row = self.rows[hand].as_ref().expect("its mixes differ");
        [1.0, -1.0].map(|sign| {
            let more = |x: &[f64; 2]| (sign * (x[0] - x[1])).max(0.0);
            let mut left = u * row.iter().map(more).sum::<f64>();
            let mut last = None;
            for (a, x) in self.actions.iter().zip(row) {
                let m = more(x);
                if m > 0.0 {
                    last = Some(*a);
                    if left < m {
                        break;
                    }
                    left -= m;
                }
            }
            last.expect("its mixes differ")
        })
    }
}

fn did(action: Action) -> usize {
    match action {
        Action::Fold => FOLD,
        Action::Check => CHECK,
        Action::Call => CALL,
        Action::RaiseTo(_) => RAISE,
    }
}

/// A number in [0, 1) for a seat's decision, the same whoever sits there.
fn die(own: u64, seat: usize, moves: usize) -> f64 {
    unit(&mut Rng::new(mix(mix(own, 100 + seat as u64), moves as u64)))
}

impl Job {
    /// Whether a bot sits there.
    fn measured(&self, seat: usize) -> bool {
        (seat == HERO) != self.lone
    }

    /// The number among the others of who sits there.
    fn other(&self, seat: usize) -> usize {
        if self.lone { 0 } else { seat - 1 }
    }

    /// Plays the hands of one table number with every bot.
    pub fn row(&self, number: u64) -> Result<Row, String> {
        let table = match &self.five {
            Five::Weak(kind) => Table { agents: table(*kind, self.players, number)?, open: Open::table(*kind, self.players, number)? },
            Five::Strong(_) => Table { agents: vec![], open: vec![] },
        };
        let mut players: Vec<Box<dyn Player>> = table.agents.iter().map(Agent::player).collect();
        let mut out = Row { number, hands: self.hands, arms: vec![Sums::default(); self.arms.len()] };
        for deal in number * self.hands..(number + 1) * self.hands {
            let config = Config::new(&[10_000; OTHERS + 1], 50, 100, 0, deal as usize % (OTHERS + 1)).expect("a table");
            let own = mix(mix(self.seed, 0x666f_726b), deal);
            let start = State::from_seed(&config, own);
            let (plain, _) = self.play(None, &start, own, &table, &mut players, &mut Sums::default());
            for (arm, sums) in self.arms.iter().zip(&mut out.arms) {
                let mut mine = Sums::default();
                let (bot, weight) = self.play(Some(arm), &start, own, &table, &mut players, &mut mine);
                mine.chips = weight * (bot - plain);
                sums.add(&mine);
            }
        }
        Ok(out)
    }

    /// One hand with a bot in its seats, its forks added to `sums`: the chips that count, and how many times the hand does. Without a
    /// bot the file sits there.
    fn play(&self, arm: Option<&Arm>, start: &State, own: u64, table: &Table, players: &mut [Box<dyn Player>], sums: &mut Sums) -> (f64, f64) {
        let mut state = start.clone();
        let mut seen = Seen { before: vec![], known: [0; MAX_PLAYERS], weights: std::array::from_fn(|_| vec![]) };
        let (mut probs, mut weight, mut flop) = (ActionProbs::new(), 1.0, false);
        while let Some(seat) = state.current_player() {
            if state.is_folded(HERO) {
                break;
            }
            if !flop && state.street() != Street::Preflop && self.whole_from > 0.0 && arm.is_some() {
                flop = true;
                let share = (state.pot() as f64 / (self.whole_from * state.big_blind() as f64)).min(1.0);
                if die(own, 50, 0) >= share {
                    return (0.0, 0.0);
                }
                weight = 1.0 / share;
            }
            let u = die(own, seat, state.history().len());
            let action = if self.measured(seat) {
                let public = PublicState::new(&state);
                let hole = state.hole_cards(seat);
                probs.clear();
                match arm {
                    None => self.plain.action_probs(&public, hole, &mut probs),
                    Some(arm) => {
                        let from = Instant::now();
                        arm.plays.action_probs(&public, hole, &mut probs);
                        sums.thinking += from.elapsed().as_secs_f64();
                        if state.street() == Street::Preflop && self.same_before_flop {
                            let mut file = ActionProbs::new();
                            self.plain.action_probs(&public, hole, &mut file);
                            assert_eq!(file.as_slice(), probs.as_slice(), "it plays as the file before the flop");
                        } else {
                            let from = Instant::now();
                            self.fork(arm, &state, seat, mix(own, 7000 + state.history().len() as u64), weight, table, &mut seen, players, sums);
                            sums.pricing += from.elapsed().as_secs_f64();
                        }
                    }
                }
                probs.sample(u).expect("a play")
            } else {
                self.others_move(&state, seat, u, mix(own, 2 + seat as u64), players, &mut probs)
            };
            if arm.is_some() {
                seen.before.push(state.clone());
            }
            state.apply(action).expect("a legal move");
        }
        (chips(&state, mix(own, 99)), weight)
    }

    fn others_move(&self, state: &State, seat: usize, u: f64, seed: u64, players: &mut [Box<dyn Player>], probs: &mut ActionProbs) -> Action {
        match &self.five {
            Five::Strong(s) => {
                probs.clear();
                s.action_probs(&PublicState::new(state), state.hole_cards(seat), probs);
                probs.sample(u).expect("a play")
            }
            Five::Weak(_) => {
                let view = View::new(state, seat, seed);
                let action = players[self.other(seat)].act(&view);
                if state.legal_actions().allows(action) { action } else { view.check_or_fold() }
            }
        }
    }

    /// The chips that count if this seat makes this move and the file plays on in the bots' seats.
    fn play_on(&self, state: &State, action: Action, seed: u64, players: &mut [Box<dyn Player>], probs: &mut ActionProbs) -> f64 {
        let mut state = state.clone();
        state.apply(action).expect("a legal move");
        while let Some(seat) = state.current_player() {
            if state.is_folded(HERO) {
                break;
            }
            let u = die(seed, seat, state.history().len());
            let action = if self.measured(seat) {
                probs.clear();
                self.plain.action_probs(&PublicState::new(&state), state.hole_cards(seat), probs);
                probs.sample(u).expect("a play")
            } else {
                self.others_move(&state, seat, u, mix(seed, 2 + seat as u64), players, probs)
            };
            state.apply(action).expect("a legal move");
        }
        if state.is_folded(HERO) {
            return -(state.committed()[HERO] as f64);
        }
        state.payouts(&EvalRanker).expect("the hand is over")[HERO] as f64
    }

    /// The bot's chances and the file's at a decision, for these hands.
    fn moves(&self, arm: &Arm, state: &State, hands: &[usize]) -> Moves {
        let public = PublicState::new(state);
        let cards: Vec<[Card; 2]> = hands.iter().map(|&h| combo_cards(h)).collect();
        let mut out = Moves { actions: vec![], rows: vec![None; NUM_COMBOS] };
        let mut probs = ActionProbs::new();
        let place = |all: &mut Vec<Action>, a: Action| {
            all.iter().position(|x| *x == a).unwrap_or_else(|| {
                all.push(a);
                all.len() - 1
            })
        };
        let who: [&Shared; 2] = [&arm.plays, &self.plain];
        // The moves come from a few hands. A hand whose chances don't add up to 1 over them is asked by itself.
        for s in who {
            for &hand in cards.iter().step_by((cards.len() / 8).max(1)) {
                probs.clear();
                s.action_probs(&public, hand, &mut probs);
                probs.as_slice().iter().for_each(|x| {
                    place(&mut out.actions, x.0);
                });
            }
        }
        let known = out.actions.len();
        let mut columns = vec![[vec![], vec![]]; known];
        for (a, both) in out.actions.iter().zip(&mut columns) {
            for (s, column) in who.iter().zip(both) {
                column.resize(cards.len(), 0.0);
                s.action_prob_for_range(&public, *a, &cards, column);
            }
        }
        for (i, (&h, &hand)) in hands.iter().zip(&cards).enumerate() {
            let mut row: Vec<[f64; 2]> = columns.iter().map(|c| [c[0][i], c[1][i]]).collect();
            for (k, s) in who.iter().enumerate() {
                if (row.iter().map(|x| x[k]).sum::<f64>() - 1.0).abs() < 1e-6 {
                    continue;
                }
                probs.clear();
                s.action_probs(&public, hand, &mut probs);
                row.iter_mut().for_each(|x| x[k] = 0.0);
                for &(a, p) in probs.as_slice() {
                    let at = place(&mut out.actions, a);
                    row.resize(row.len().max(at + 1), [0.0; 2]);
                    row[at][k] += p / probs.total();
                }
            }
            if row.iter().any(|x| x[0] != x[1]) {
                out.rows[h] = Some(row);
            }
        }
        out
    }

    /// Brings a seat's weights up to date: its chance to have made all its moves so far with each hand.
    fn catch_up(&self, arm: &Arm, state: &State, seat: usize, table: &Table, seen: &mut Seen) {
        let weights = &mut seen.weights[seat];
        if weights.is_empty() {
            weights.resize(NUM_COMBOS, 1.0);
        }
        for (before, m) in seen.before.iter().zip(state.history()).skip(seen.known[seat]).filter(|x| x.1.seat as usize == seat) {
            let strategy = match &self.five {
                _ if self.measured(seat) => &arm.plays,
                Five::Strong(s) => s,
                Five::Weak(_) => {
                    // The size of a bet says nothing: in none of the three kinds does it depend on the hand.
                    table.open[self.other(seat)].weigh(&View::new(before, seat, 0), did(m.action), weights);
                    continue;
                }
            };
            let live: Vec<usize> = (0..NUM_COMBOS).filter(|&h| weights[h] > 0.0 && card_mask(&combo_cards(h)) & card_mask(before.board()) == 0).collect();
            let hands: Vec<[Card; 2]> = live.iter().map(|&h| combo_cards(h)).collect();
            let mut p = vec![0.0; live.len()];
            strategy.action_prob_for_range(&PublicState::new(before), m.action, &hands, &mut p);
            let old = std::mem::replace(weights, vec![0.0; NUM_COMBOS]);
            live.iter().zip(p).for_each(|(&h, p)| weights[h] = old[h] * p);
        }
        seen.known[seat] = state.history().len();
    }

    /// One decision of a bot's: what its mix of moves is worth more than the file's, by every way of averaging.
    #[allow(clippy::too_many_arguments)]
    fn fork(&self, arm: &Arm, state: &State, seat: usize, seed: u64, weight: f64, table: &Table, seen: &mut Seen, players: &mut [Box<dyn Player>], sums: &mut Sums) {
        sums.decisions += 1;
        let pile = self.pile.as_ref().map(|p| p(&PublicState::new(state)));
        if let Some(p) = pile {
            sums.piles[p].decisions += 1;
        }
        let dealt = combo_index(state.hole_cards(seat)[0], state.hole_cards(seat)[1]);
        let hands: Vec<usize> = match arm.one_hand {
            true => vec![dealt],
            false => {
                self.catch_up(arm, state, seat, table, seen);
                let board = card_mask(state.board());
                (0..NUM_COMBOS).filter(|&h| seen.weights[seat][h] > 0.0 && card_mask(&combo_cards(h)) & board == 0).collect()
            }
        };
        let moves = self.moves(arm, state, &hands);
        if moves.rows.iter().all(Option::is_none) {
            return;
        }
        sums.forks += 1;
        if let Some(p) = pile {
            sums.piles[p].forks += 1;
            // Over the hands it could hold here, by its own chances.
            let own = |h: usize| if arm.one_hand { 1.0 } else { seen.weights[seat][h] };
            let all: f64 = hands.iter().map(|&h| own(h)).sum();
            sums.piles[p].apart += hands.iter().map(|&h| own(h) * moves.apart(h)).sum::<f64>() / all;
        }
        let n = state.num_players();
        // Who may hold something else: nobody but the seats still in.
        let turned = |way: Hands, s: usize| match way {
            _ if state.is_folded(s) || (self.measured(s) && arm.one_hand) => false,
            Hands::Dealt => false,
            Hands::Own => s == seat,
            Hands::All => true,
        };
        let mut before: Option<(Vec<bool>, f64, f64)> = None;
        for (w, way) in Hands::WAYS.into_iter().enumerate().skip(if self.last_way { 2 } else { 0 }) {
            let who: Vec<bool> = (0..n).map(|s| turned(way, s)).collect();
            // The same way as the one before it: the same figure.
            let (value, noise) = match &before {
                Some((same, v, x)) if *same == who => (*v, *x),
                _ => {
                    for s in (0..n).filter(|&s| who[s]) {
                        self.catch_up(arm, state, s, table, seen);
                    }
                    self.priced(state, seat, &who, &moves, seed, seen, players)
                }
            };
            before = Some((who, value, noise));
            sums.ways[w] += weight * value;
            sums.noise[w] += weight * weight * noise;
            if way == Hands::All {
                sums.streets[state.street().index()] += weight * value;
                if let Some(p) = pile {
                    sums.piles[p].value += weight * value;
                }
            }
        }
    }

    /// The mean over deals of the bot's mix minus the file's, in chips, and the variance of that mean. `who` may hold other hands.
    #[allow(clippy::too_many_arguments)]
    fn priced(&self, state: &State, seat: usize, who: &[bool], moves: &Moves, seed: u64, seen: &Seen, players: &mut [Box<dyn Player>]) -> (f64, f64) {
        let n = state.num_players();
        let mut rng = Rng::new(mix(seed, 1));
        let still: u64 = (0..n).filter(|&s| !who[s]).fold(card_mask(state.board()), |m, s| m | card_mask(&state.hole_cards(s)));
        // Running sums of each changing seat's weights over the hands it may hold.
        let sums: Vec<Vec<(f64, usize)>> = (0..n)
            .map(|s| {
                let mut all = 0.0;
                let hands = (0..if who[s] { NUM_COMBOS } else { 0 }).filter(|&h| seen.weights[s][h] > 0.0 && card_mask(&combo_cards(h)) & still == 0);
                hands.map(|h| { all += seen.weights[s][h]; (all, h) }).collect()
            })
            .collect();
        // Deals by their own chances: every seat by its weights, thrown away if two hold the same card.
        let mut deals: Vec<([[Card; 2]; MAX_PLAYERS], usize)> = Vec::with_capacity(DRAWN);
        let mut running = Vec::with_capacity(DRAWN);
        let mut all = 0.0;
        let drawn = if who.iter().any(|&w| w) { DRAWN } else { 1 };
        while deals.len() < drawn {
            let (mut used, mut hole) = (still, state.deal().hole);
            let mut own = combo_index(hole[seat][0], hole[seat][1]);
            let fits = (0..n).filter(|&s| who[s]).all(|s| {
                let x = unit(&mut rng) * sums[s].last().expect("the hand it was dealt").0;
                let h = sums[s][sums[s].partition_point(|y| y.0 <= x).min(sums[s].len() - 1)].1;
                (hole[s], own) = (combo_cards(h), if s == seat { h } else { own });
                let free = used & card_mask(&hole[s]) == 0;
                used |= card_mask(&hole[s]);
                free
            });
            if fits {
                all += moves.apart(own);
                running.push(all);
                deals.push((hole, own));
            }
        }
        if all == 0.0 {
            return (0.0, 0.0);
        }
        let mut probs = ActionProbs::new();
        let (mut sum, mut squares) = (0.0, 0.0);
        let turn = unit(&mut rng);
        for k in 0..self.pairs {
            // Evenly spread over the deals, each as often as its two mixes differ.
            let at = (k as f64 + turn) / self.pairs as f64 * all;
            let (hole, own) = deals[running.partition_point(|&y| y <= at).min(drawn - 1)];
            let [a, b] = moves.two(own, unit(&mut rng));
            let mut deal = *state.deal();
            deal.hole = hole;
            let mut used = hole[..n].iter().fold(card_mask(state.board()), |m, h| m | card_mask(h));
            for slot in &mut deal.board[state.board().len()..] {
                *slot = loop {
                    let c = (unit(&mut rng) * 52.0) as Card;
                    if used >> c & 1 == 0 {
                        break c;
                    }
                };
                used |= 1 << *slot;
            }
            let dealt = state.with_deal(deal).expect("different cards");
            let dice = mix(seed, 1000 + k as u64);
            let d = self.play_on(&dealt, a, dice, players, &mut probs) - self.play_on(&dealt, b, dice, players, &mut probs);
            sum += d;
            squares += d * d;
        }
        let (n, apart) = (self.pairs as f64, all / drawn as f64);
        let mean = sum / n;
        (apart * mean, apart * apart * (squares / n - mean * mean).max(0.0) / (n - 1.0).max(1.0))
    }
}

impl Sums {
    fn add(&mut self, x: &Sums) {
        self.chips += x.chips;
        for w in 0..3 {
            self.ways[w] += x.ways[w];
            self.noise[w] += x.noise[w];
        }
        self.streets.iter_mut().zip(x.streets).for_each(|(a, b)| *a += b);
        for (a, b) in self.piles.iter_mut().zip(x.piles) {
            a.decisions += b.decisions;
            a.forks += b.forks;
            a.apart += b.apart;
            a.value += b.value;
        }
        self.decisions += x.decisions;
        self.forks += x.forks;
        self.thinking += x.thinking;
        self.pricing += x.pricing;
    }
}

/// What the seat that counts wins in a hand that is over for it, all-in equity in place of the run-out.
fn chips(state: &State, seed: u64) -> f64 {
    if state.is_folded(HERO) {
        return -(state.committed()[HERO] as f64);
    }
    match all_in_equity(state, Some((DEFAULT_MAX_RUNOUTS, seed))) {
        Some(all) => all[HERO],
        None => state.payouts(&EvalRanker).expect("the hand is over")[HERO] as f64,
    }
}
