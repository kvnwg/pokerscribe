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
//! then count. In the second an attacker may sit alone ([`Five::Attacker`], LBR6): against the bot he knows the bot, against the
//! file the file. He plays otherwise against the bot, so his own forks count too, and the play-outs go on with the attacker who
//! knows the file. The sum is what he wins more from the bot than from its file.

use std::sync::Arc;
use std::time::Instant;

use arena::{all_in_equity, mix, Agent, Player, View, DEFAULT_MAX_RUNOUTS};
use lbr::{card_mask, combo_cards, combo_index, ActionProbs, PublicState, Strategy, NUM_COMBOS};
use lbr6::{Lbr6, Lbr6Config, StreetPolicy};
use nlhe::{Action, Card, Chips, Config, EvalRanker, Rng, State, Street, MAX_PLAYERS};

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
    /// LBR6, who knows who he plays against. Only alone among five of the bot.
    Attacker(Arc<Lbr6Config>),
}

/// A player with a memory of its table, who says its chances for the hand it holds. A hand is played to its end for it, also when
/// it is out, and `chances` is asked at each of its decisions once.
pub trait Remembers: Send {
    fn begin_session(&mut self, session: u64);
    fn begin_hand(&mut self, view: &View<'_>);
    fn chances(&mut self, view: &View<'_>) -> Vec<(Action, f64)>;
    fn end_hand(&mut self, view: &View<'_>);
    /// Its chances with each of these hands in place of the one it holds, by what it remembers now. For the hand it holds it must be what `chances`
    /// says, and asking must change nothing. `None`: it can't say. Then its hand stays as it was dealt, with more noise.
    fn every(&mut self, _view: &View<'_>, _hands: &[[Card; 2]]) -> Option<Vec<Vec<(Action, f64)>>> {
        None
    }
}

impl Remembers for council::agent::Adviser {
    fn begin_session(&mut self, session: u64) {
        Self::begin_session(self, session)
    }
    fn begin_hand(&mut self, view: &View<'_>) {
        Self::begin_hand(self, view)
    }
    fn chances(&mut self, view: &View<'_>) -> Vec<(Action, f64)> {
        Self::chances(self, view)
    }
    fn end_hand(&mut self, view: &View<'_>) {
        Self::end_hand(self, view)
    }
    fn every(&mut self, view: &View<'_>, hands: &[[Card; 2]]) -> Option<Vec<Vec<(Action, f64)>>> {
        self.chances_of(view, hands)
    }
}

impl Remembers for search::both::Seated {
    fn begin_session(&mut self, session: u64) {
        Self::begin_session(self, session)
    }
    fn begin_hand(&mut self, view: &View<'_>) {
        Self::begin_hand(self, view)
    }
    fn chances(&mut self, view: &View<'_>) -> Vec<(Action, f64)> {
        Self::chances(self, view).0
    }
    fn end_hand(&mut self, view: &View<'_>) {
        Self::end_hand(self, view)
    }
    fn every(&mut self, view: &View<'_>, hands: &[[Card; 2]]) -> Option<Vec<Vec<(Action, f64)>>> {
        Some(self.chances_of(view, hands))
    }
}

/// Any player: by the chances it reports for its move ([`Player::probabilities`]), or else by the move itself, which gives the same
/// mean with more noise.
pub struct Acts(pub Box<dyn Player>);

impl Remembers for Acts {
    fn begin_session(&mut self, session: u64) {
        self.0.begin_session(session)
    }
    fn begin_hand(&mut self, view: &View<'_>) {
        self.0.begin_hand(view)
    }
    fn chances(&mut self, view: &View<'_>) -> Vec<(Action, f64)> {
        let action = self.0.act(view);
        self.0.probabilities().map_or_else(|| vec![(action, 1.0)], |p| p.to_vec())
    }
    fn end_hand(&mut self, view: &View<'_>) {
        self.0.end_hand(view)
    }
}

/// How a bot plays.
pub enum Plays {
    /// It says its chances for every hand it could hold.
    Every(Shared),
    /// For the hand it holds alone (a searcher that thinks about its own hand). That hand then stays as it was dealt.
    One(Shared),
    /// The same, and it remembers. A table number is a session for it.
    Remembers(Arc<dyn Fn() -> Box<dyn Remembers> + Send + Sync>),
}

/// A bot that is measured against the plain file.
pub struct Arm {
    pub plays: Plays,
    /// It plays as the file before the flop. Checked at every decision with the hand that was dealt.
    pub same_before_flop: bool,
}

impl Arm {
    /// Its strategy, if other hands can be asked about.
    fn every(&self) -> Option<&Shared> {
        match &self.plays {
            Plays::Every(s) => Some(s),
            _ => None,
        }
    }
}

/// The bots with a memory, by seat.
type Minds = Vec<Option<Box<dyn Remembers>>>;

/// Who sits where: nobody changes the seat, the button moves.
const IDS: [u32; MAX_PLAYERS] = [0, 1, 2, 3, 4, 5];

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
    /// The ways of averaging that are worked out. The others read 0.
    pub ways: Vec<Hands>,
    /// A hand whose pot at the flop is smaller than this many big blinds is looked at with a chance of its pot over this, and then
    /// counts as many times more. 0: every hand. Not for a bot that remembers: it must see every hand to its end.
    pub whole_from: f64,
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
    /// Decisions looked at, and those where some hand would play otherwise.
    pub decisions: u64,
    pub forks: u64,
    /// Decisions where the bot, asked about all its hands at once, says something else for the hand it holds than when it plays it.
    /// Then the sum isn't about the bot that plays. It must stay 0.
    pub odd: u64,
    /// The pot at the first decision looked at, of one hand. 0 in a sum of hands.
    pub pot: f64,
    /// The pot at the flop, of one hand, if there was a decision after it. 0 in a sum of hands.
    pub flop: f64,
    /// Seconds in the bot's own thinking, and in the play-outs.
    pub thinking: f64,
    pub pricing: f64,
}

pub struct Row {
    pub number: u64,
    pub hands: u64,
    pub arms: Vec<Sums>,
    /// By bot, each hand with a decision looked at: the pot at its first one in chips, the seconds of thinking, the sum of its forks
    /// by the last of the [`Job::ways`], the chips, and the pot at the flop (0 without a decision after it).
    pub each: Vec<Vec<[f64; 5]>>,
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

/// The attacker in his seat: as he plays against the bot, and as he would against the file.
#[derive(Clone)]
struct Attack {
    bot: Lbr6,
    file: Lbr6,
}

impl Attack {
    fn sees(&mut self, state: &State, action: Action) {
        self.bot.observe(state, action);
        self.file.observe(state, action);
    }
}

/// A decision of a bot, or of the attacker.
struct Here<'a> {
    arm: &'a Arm,
    state: &'a State,
    seat: usize,
    /// For everything drawn here.
    seed: u64,
    /// How many times the hand counts.
    weight: f64,
    table: &'a Table,
    attack: Option<&'a Attack>,
}

/// One hand as it goes: every state in which somebody moved, and each seat's chances to have come here with each hand.
struct Seen {
    before: Vec<State>,
    /// How many of the moves each seat's weights know.
    known: [usize; MAX_PLAYERS],
    weights: [Vec<f64>; MAX_PLAYERS],
    /// By seat of a bot that remembers: whether its hand stays as it was dealt, because it can't say its chances for others, or because it came
    /// here with a hand that isn't asked about any more ([`SELDOM`]).
    still: [bool; MAX_PLAYERS],
}

/// A bot that remembers is asked about the hands it comes to a decision with at least this often, against its likeliest one. Whether the hand
/// it was dealt is among them hangs on that hand alone: if it is, the average is over them, and if not, over that hand. So the mean stays exact.
const SELDOM: f64 = 0.001;

/// A bot's chances with every hand it is asked about, at the decision it is at.
type Rows = (Vec<usize>, Vec<Vec<(Action, f64)>>);

/// The chances of one decision: a row for each hand asked, a column for each move.
struct Moves {
    actions: Vec<Action>,
    /// By hand (a combo index), then move: the bot's chance and the file's. `None` where they are the same.
    rows: Vec<Option<Vec<[f64; 2]>>>,
}

impl Moves {
    /// The place of a move, a new one if it isn't there yet.
    fn column(&mut self, action: Action) -> usize {
        self.actions.iter().position(|x| *x == action).unwrap_or_else(|| {
            self.actions.push(action);
            self.actions.len() - 1
        })
    }

    /// Adds one player's chances (0 the bot, 1 the file) to a hand's row.
    fn put(&mut self, row: &mut Vec<[f64; 2]>, who: usize, probs: &ActionProbs) {
        for &(action, p) in probs.as_slice() {
            let at = self.column(action);
            row.resize(row.len().max(at + 1), [0.0; 2]);
            row[at][who] += p / probs.total();
        }
    }

    /// Keeps a hand's row if the two mixes differ by more than a rounding.
    fn keep(&mut self, hand: usize, row: Vec<[f64; 2]>) {
        self.rows[hand] = Some(row);
        if self.apart(hand) < 1e-9 {
            self.rows[hand] = None;
        }
    }

    /// Whether the bot's chances for this hand are the same in both.
    fn agree(&self, other: &Moves, hand: usize) -> bool {
        let chance = |of: &Moves, row: &[[f64; 2]], m: Action| of.actions.iter().position(|x| *x == m).and_then(|k| row.get(k)).map_or(0.0, |x| x[0]);
        match (&self.rows[hand], &other.rows[hand]) {
            (Some(a), Some(b)) => self.actions.iter().chain(&other.actions).all(|&m| (chance(self, a, m) - chance(other, b, m)).abs() < 1e-6),
            (a, b) => a.is_none() && b.is_none(),
        }
    }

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
            Five::Attacker(_) if !self.lone => return Err("an attacker sits alone among five of the bot".into()),
            _ => Table { agents: vec![], open: vec![] },
        };
        let mut players: Vec<Box<dyn Player>> = table.agents.iter().map(Agent::player).collect();
        if self.whole_from > 0.0 && self.arms.iter().any(|a| matches!(a.plays, Plays::Remembers(_))) {
            return Err("a bot that remembers must see every hand".into());
        }
        let mut minds: Vec<Minds> = self
            .arms
            .iter()
            .map(|arm| {
                let seat = |s| match &arm.plays {
                    Plays::Remembers(new) if self.measured(s) => {
                        let mut mind = new();
                        mind.begin_session(number);
                        Some(mind)
                    }
                    _ => None,
                };
                (0..OTHERS + 1).map(seat).collect()
            })
            .collect();
        let mut out = Row { number, hands: self.hands, arms: vec![Sums::default(); self.arms.len()], each: vec![vec![]; self.arms.len()] };
        for deal in number * self.hands..(number + 1) * self.hands {
            let config = Config::new(&[10_000; OTHERS + 1], 50, 100, 0, deal as usize % (OTHERS + 1)).expect("a table");
            let own = mix(mix(self.seed, 0x666f_726b), deal);
            let start = State::from_seed(&config, own);
            let (plain, _) = self.play(None, &start, own, &table, &mut players, &mut vec![], &mut Sums::default());
            for (((arm, minds), sums), each) in self.arms.iter().zip(&mut minds).zip(&mut out.arms).zip(&mut out.each) {
                let mut mine = Sums::default();
                let (bot, weight) = self.play(Some(arm), &start, own, &table, &mut players, minds, &mut mine);
                mine.chips = weight * (bot - plain);
                if mine.decisions > 0 {
                    let last = Hands::WAYS.iter().rposition(|w| self.ways.contains(w)).map_or(0.0, |w| mine.ways[w]);
                    each.push([mine.pot, mine.thinking, last, mine.chips, mine.flop]);
                }
                sums.add(&mine);
            }
        }
        Ok(out)
    }

    /// One hand with a bot in its seats, its forks added to `sums`: the chips that count, and how many times the hand does. Without a
    /// bot the file sits there.
    #[allow(clippy::too_many_arguments)]
    fn play(&self, arm: Option<&Arm>, start: &State, own: u64, table: &Table, players: &mut [Box<dyn Player>], minds: &mut Minds, sums: &mut Sums) -> (f64, f64) {
        let mut state = start.clone();
        fn sees(state: &State, seat: usize, own: u64) -> View<'_> {
            View::new(state, seat, mix(own, 40 + seat as u64)).with_ids(&IDS)
        }
        let remembers = minds.iter().any(Option::is_some);
        for (seat, mind) in minds.iter_mut().enumerate() {
            mind.iter_mut().for_each(|m| m.begin_hand(&sees(&state, seat, own)));
        }
        let mut seen = Seen { before: vec![], known: [0; MAX_PLAYERS], weights: std::array::from_fn(|_| vec![]), still: [false; MAX_PLAYERS] };
        let (mut probs, mut weight, mut flop) = (ActionProbs::new(), 1.0, false);
        let mut attack = match &self.five {
            Five::Attacker(config) => {
                let knows = |who: &Shared| {
                    let seats = (0..state.num_players()).map(|s| (s != HERO).then(|| Arc::clone(who))).collect();
                    Lbr6::new(Arc::clone(config), seats, HERO, state.hole_cards(HERO), mix(own, 98))
                };
                let bot = arm.map_or(&self.plain, |a| a.every().expect("an attacker asks about every hand"));
                Some(Attack { bot: knows(bot), file: knows(&self.plain) })
            }
            _ => None,
        };
        while let Some(seat) = state.current_player() {
            if state.is_folded(HERO) && !remembers {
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
            let here = |arm, attack| Here { arm, state: &state, seat, seed: mix(own, 7000 + state.history().len() as u64), weight, table, attack };
            let action = if self.measured(seat) {
                let public = PublicState::new(&state);
                let hole = state.hole_cards(seat);
                probs.clear();
                let mut rows: Option<Rows> = None;
                match arm {
                    None => self.plain.action_probs(&public, hole, &mut probs),
                    Some(arm) => {
                        let from = Instant::now();
                        match &arm.plays {
                            Plays::Every(s) | Plays::One(s) => s.action_probs(&public, hole, &mut probs),
                            Plays::Remembers(_) => {
                                let mind = minds[seat].as_mut().expect("a mind for every bot that remembers");
                                let view = sees(&state, seat, own);
                                mind.chances(&view).into_iter().for_each(|x| probs.push(x.0, x.1));
                                if !state.is_folded(HERO) && self.ways.iter().any(|w| *w != Hands::Dealt) {
                                    rows = self.rows(&mut **mind, &view, &state, seat, &mut seen);
                                }
                            }
                        }
                        sums.thinking += from.elapsed().as_secs_f64();
                        if state.street() == Street::Preflop && arm.same_before_flop {
                            let mut file = ActionProbs::new();
                            self.plain.action_probs(&public, hole, &mut file);
                            assert_eq!(file.as_slice(), probs.as_slice(), "it plays as the file before the flop");
                        } else if !state.is_folded(HERO) {
                            let from = Instant::now();
                            self.fork(&here(arm, attack.as_ref()), &probs, rows.as_ref(), &mut seen, players, sums);
                            sums.pricing += from.elapsed().as_secs_f64();
                        }
                    }
                }
                let action = probs.sample(u).expect("a play");
                if let Some((hands, rows)) = rows {
                    // What it did tells what it may hold from here on.
                    let old = std::mem::replace(&mut seen.weights[seat], vec![0.0; NUM_COMBOS]);
                    for (h, row) in hands.into_iter().zip(rows) {
                        let (did, all) = row.iter().fold((0.0, 0.0), |(did, all), x| (did + if x.0 == action { x.1 } else { 0.0 }, all + x.1));
                        seen.weights[seat][h] = old[h] * did / all;
                    }
                }
                action
            } else if let (Some(attack), Some(arm)) = (&mut attack, arm) {
                let from = Instant::now();
                let mut move_of = |who: &mut Lbr6| self.attackers_move(who, &state, u, &mut probs);
                let (a, b) = (move_of(&mut attack.bot), move_of(&mut attack.file));
                sums.thinking += from.elapsed().as_secs_f64();
                if a != b {
                    let from = Instant::now();
                    sums.decisions += 1;
                    let mut moves = Moves { actions: vec![a, b], rows: vec![None; NUM_COMBOS] };
                    let hole = state.hole_cards(seat);
                    moves.rows[combo_index(hole[0], hole[1])] = Some(vec![[1.0, 0.0], [0.0, 1.0]]);
                    self.averages(&here(arm, Some(attack)), &moves, &mut seen, players, sums);
                    sums.pricing += from.elapsed().as_secs_f64();
                }
                a
            } else {
                self.others_move(&state, seat, u, mix(own, 2 + seat as u64), players, attack.as_mut().map(|a| &mut a.file), &mut probs)
            };
            if let Some(attack) = &mut attack {
                let from = Instant::now();
                match arm {
                    Some(_) => attack.sees(&state, action),
                    None => attack.file.observe(&state, action),
                }
                sums.thinking += from.elapsed().as_secs_f64();
            }
            if arm.is_some() {
                seen.before.push(state.clone());
            }
            state.apply(action).expect("a legal move");
        }
        for (seat, mind) in minds.iter_mut().enumerate() {
            if let Some(mind) = mind {
                let net = state.payouts(&EvalRanker).expect("the hand is over")[seat];
                mind.end_hand(&View::finished(&state, seat, mix(own, 40 + seat as u64), net).with_ids(&IDS));
            }
        }
        (chips(&state, mix(own, 99)), weight)
    }

    /// The attacker's move. On a street that isn't his own he plays by the file.
    fn attackers_move(&self, who: &mut Lbr6, state: &State, u: f64, probs: &mut ActionProbs) -> Action {
        if who.config().streets[state.street().index()] != StreetPolicy::Play {
            return who.act(state);
        }
        probs.clear();
        self.plain.action_probs(&PublicState::new(state), state.hole_cards(HERO), probs);
        probs.sample(u).expect("a play")
    }

    #[allow(clippy::too_many_arguments)]
    fn others_move(&self, state: &State, seat: usize, u: f64, seed: u64, players: &mut [Box<dyn Player>], attacker: Option<&mut Lbr6>, probs: &mut ActionProbs) -> Action {
        match &self.five {
            Five::Attacker(_) => self.attackers_move(attacker.expect("he sits there"), state, u, probs),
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
    fn play_on(&self, state: &State, action: Action, seed: u64, players: &mut [Box<dyn Player>], attack: Option<&Attack>, probs: &mut ActionProbs) -> f64 {
        let mut attacker = attack.map(|a| a.file.clone());
        let mut state = state.clone();
        let step = |state: &mut State, attacker: &mut Option<Lbr6>, action: Action| {
            if let Some(attacker) = attacker {
                attacker.observe(state, action);
            }
            state.apply(action).expect("a legal move");
        };
        step(&mut state, &mut attacker, action);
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
                self.others_move(&state, seat, u, mix(seed, 2 + seat as u64), players, attacker.as_mut(), probs)
            };
            step(&mut state, &mut attacker, action);
        }
        if state.is_folded(HERO) {
            return -(state.committed()[HERO] as f64);
        }
        state.payouts(&EvalRanker).expect("the hand is over")[HERO] as f64
    }

    /// The bot's chances and the file's at a decision, for these hands.
    fn moves(&self, bot: &Shared, state: &State, hands: &[usize]) -> Moves {
        let public = PublicState::new(state);
        let cards: Vec<[Card; 2]> = hands.iter().map(|&h| combo_cards(h)).collect();
        let mut out = Moves { actions: vec![], rows: vec![None; NUM_COMBOS] };
        let mut probs = ActionProbs::new();
        let who = [bot, &self.plain];
        // The moves come from a few hands. A hand whose chances don't add up to 1 over them is asked by itself.
        for s in who {
            for &hand in cards.iter().step_by((cards.len() / 8).max(1)) {
                probs.clear();
                s.action_probs(&public, hand, &mut probs);
                probs.as_slice().iter().for_each(|x| {
                    out.column(x.0);
                });
            }
        }
        let mut columns = vec![[vec![], vec![]]; out.actions.len()];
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
                out.put(&mut row, k, &probs);
            }
            out.keep(h, row);
        }
        out
    }

    /// Asks a bot that remembers about every hand it may hold here, and forgets those it hardly ever comes here with ([`SELDOM`]).
    fn rows(&self, mind: &mut dyn Remembers, view: &View<'_>, state: &State, seat: usize, seen: &mut Seen) -> Option<Rows> {
        if seen.still[seat] {
            return None;
        }
        let weights = &mut seen.weights[seat];
        if weights.is_empty() {
            weights.resize(NUM_COMBOS, 1.0);
        }
        let board = card_mask(state.board());
        (0..NUM_COMBOS).filter(|&h| card_mask(&combo_cards(h)) & board != 0).for_each(|h| weights[h] = 0.0);
        let least = SELDOM * weights.iter().copied().fold(0.0, f64::max);
        weights.iter_mut().filter(|w| **w < least).for_each(|w| *w = 0.0);
        let hole = state.hole_cards(seat);
        let hands: Vec<usize> = (0..NUM_COMBOS).filter(|&h| weights[h] > 0.0).collect();
        let rows = if weights[combo_index(hole[0], hole[1])] > 0.0 {
            mind.every(view, &hands.iter().map(|&h| combo_cards(h)).collect::<Vec<_>>())
        } else {
            None
        };
        seen.still[seat] = rows.is_none();
        rows.map(|rows| (hands, rows))
    }

    /// Those chances beside the file's.
    fn moves_of_rows(&self, state: &State, (hands, rows): &Rows) -> Moves {
        let cards: Vec<[Card; 2]> = hands.iter().map(|&h| combo_cards(h)).collect();
        let file = search::both::in_rows(&*self.plain, &PublicState::new(state), &cards);
        let mut out = Moves { actions: vec![], rows: vec![None; NUM_COMBOS] };
        for (&h, both) in hands.iter().zip(rows.iter().zip(&file)) {
            let mut row = vec![];
            for (who, chances) in [both.0, both.1].into_iter().enumerate() {
                let all: f64 = chances.iter().map(|x| x.1).sum();
                for &(action, p) in chances {
                    let at = out.column(action);
                    row.resize(row.len().max(at + 1), [0.0; 2]);
                    row[at][who] += p / all;
                }
            }
            out.keep(h, row);
        }
        out
    }

    /// The same for a bot that has said its chances for the hand it holds.
    fn moves_of_one(&self, said: &ActionProbs, state: &State, hole: [Card; 2]) -> Moves {
        let mut out = Moves { actions: vec![], rows: vec![None; NUM_COMBOS] };
        let mut file = ActionProbs::new();
        self.plain.action_probs(&PublicState::new(state), hole, &mut file);
        let mut row = vec![];
        out.put(&mut row, 0, said);
        out.put(&mut row, 1, &file);
        out.keep(combo_index(hole[0], hole[1]), row);
        out
    }

    /// Brings a seat's weights up to date: its chance to have made all its moves so far with each hand.
    fn catch_up(&self, here: &Here, seat: usize, seen: &mut Seen) {
        let state = here.state;
        let weights = &mut seen.weights[seat];
        if weights.is_empty() {
            weights.resize(NUM_COMBOS, 1.0);
        }
        if self.measured(seat) && here.arm.every().is_none() {
            return; // a bot that remembers: they were brought up to date when it was asked
        }
        for (before, m) in seen.before.iter().zip(state.history()).skip(seen.known[seat]).filter(|x| x.1.seat as usize == seat) {
            let strategy = match &self.five {
                _ if self.measured(seat) => here.arm.every().expect("its hand stays as it was dealt"),
                Five::Strong(s) => s,
                Five::Attacker(_) => unreachable!("he keeps the hand he was dealt"),
                Five::Weak(_) => {
                    // The size of a bet says nothing: in none of the three kinds does it depend on the hand.
                    here.table.open[self.other(seat)].weigh(&View::new(before, seat, 0), did(m.action), weights);
                    continue;
                }
            };
            let board = card_mask(before.board());
            let live: Vec<usize> = (0..NUM_COMBOS).filter(|&h| weights[h] > 0.0 && card_mask(&combo_cards(h)) & board == 0).collect();
            let hands: Vec<[Card; 2]> = live.iter().map(|&h| combo_cards(h)).collect();
            let mut p = vec![0.0; live.len()];
            strategy.action_prob_for_range(&PublicState::new(before), m.action, &hands, &mut p);
            let old = std::mem::replace(weights, vec![0.0; NUM_COMBOS]);
            live.iter().zip(p).for_each(|(&h, p)| weights[h] = old[h] * p);
        }
        seen.known[seat] = state.history().len();
    }

    /// One decision of a bot's: what its mix of moves is worth more than the file's.
    fn fork(&self, here: &Here, said: &ActionProbs, rows: Option<&Rows>, seen: &mut Seen, players: &mut [Box<dyn Player>], sums: &mut Sums) {
        let &Here { arm, state, seat, .. } = here;
        sums.decisions += 1;
        if sums.pot == 0.0 {
            sums.pot = state.pot() as f64;
        }
        if sums.flop == 0.0 && state.street() != Street::Preflop {
            // Without what was bet since: a seat that is in and can bet has a turn on the flop.
            sums.flop = (state.pot() - state.bets().iter().sum::<Chips>()) as f64;
        }
        let hole = state.hole_cards(seat);
        let moves = match (arm.every(), rows) {
            (None, None) => self.moves_of_one(said, state, hole),
            (None, Some(rows)) => {
                let moves = self.moves_of_rows(state, rows);
                sums.odd += !moves.agree(&self.moves_of_one(said, state, hole), combo_index(hole[0], hole[1])) as u64;
                moves
            }
            (Some(bot), _) => {
                self.catch_up(here, seat, seen);
                let board = card_mask(state.board());
                let hands: Vec<usize> = (0..NUM_COMBOS).filter(|&h| seen.weights[seat][h] > 0.0 && card_mask(&combo_cards(h)) & board == 0).collect();
                let moves = self.moves(bot, state, &hands);
                let alone = self.moves_of_one(said, state, hole);
                sums.odd += !moves.agree(&alone, combo_index(hole[0], hole[1])) as u64;
                moves
            }
        };
        if moves.rows.iter().any(Option::is_some) {
            self.averages(here, &moves, seen, players, sums);
        }
    }

    /// One fork, by every way of averaging.
    fn averages(&self, here: &Here, moves: &Moves, seen: &mut Seen, players: &mut [Box<dyn Player>], sums: &mut Sums) {
        let &Here { arm, state, seat, weight, .. } = here;
        sums.forks += 1;
        let n = state.num_players();
        // Who may hold something else: nobody but the seats still in. The attacker's moves are for the hand he has.
        let still = seen.still;
        let turned = |way: Hands, s: usize| match way {
            _ if state.is_folded(s) || (here.attack.is_some() && s == HERO) => false,
            _ if self.measured(s) && matches!(arm.plays, Plays::One(_)) => false,
            _ if self.measured(s) && still[s] => false,
            Hands::Dealt => false,
            Hands::Own => s == seat,
            Hands::All => true,
        };
        let mut before: Option<(Vec<bool>, f64, f64)> = None;
        for (w, way) in Hands::WAYS.into_iter().enumerate().filter(|x| self.ways.contains(&x.1)) {
            let who: Vec<bool> = (0..n).map(|s| turned(way, s)).collect();
            // The same way as the one before it: the same figure.
            let (value, noise) = match &before {
                Some((same, v, x)) if *same == who => (*v, *x),
                _ => {
                    for s in (0..n).filter(|&s| who[s]) {
                        self.catch_up(here, s, seen);
                    }
                    self.priced(here, &who, moves, seen, players)
                }
            };
            before = Some((who, value, noise));
            sums.ways[w] += weight * value;
            sums.noise[w] += weight * weight * noise;
            if way == Hands::All {
                sums.streets[state.street().index()] += weight * value;
            }
        }
    }

    /// The mean over deals of the bot's mix minus the file's, in chips, and the variance of that mean. `who` may hold other hands.
    fn priced(&self, here: &Here, who: &[bool], moves: &Moves, seen: &Seen, players: &mut [Box<dyn Player>]) -> (f64, f64) {
        let &Here { state, seat, seed, attack, .. } = here;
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
            let mut end = |m| self.play_on(&dealt, m, dice, players, attack, &mut probs);
            let d = end(a) - end(b);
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
        self.decisions += x.decisions;
        self.forks += x.forks;
        self.odd += x.odd;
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
