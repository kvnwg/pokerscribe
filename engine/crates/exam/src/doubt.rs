//! How much doubt search should have of its guess of the others' hands, in chips (`docs/research/runs/real_strong/DOUBT.md`).
//!
//! Several searchers on one file, which differ only in their blind share on the turn and the river, meet the same hands at a table of strong
//! players who say their chances. Before the turn they play alike, so only two things can make one win more than another, and both are worked
//! out over all hands of both players, not played:
//!
//! - **a turn of two** ([`Turned`]): the searchers' turn play, with the plain file playing every river. The others' chances to get anywhere don't depend on
//!   how we play, so all searchers are weighed on the same lines, the same river cards and the same numbers;
//! - **a river of two** ([`Rest`]): the searchers' river play, less the file's, with the hands that each has there by its own play.
//!
//! What a searcher wins more than the file is the sum over its decisions of what its move is worth more than the file's with the file playing on
//! ([`crate::forks`]), so the turn's part and the river's add up to the whole, and the flop's is the same for all and is left out.
//! No luck is left but which turns and rivers come up, and which river cards stand for all. From a searched turn several rivers are drawn ([`Job::draws`]), each with
//! new hands for both by their chances, as the turn's solves then serve them all.

use std::collections::HashMap;
use std::sync::{Arc, Mutex};

use arena::{mix, Player, View};
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, Chips, Config, Rng, State, Street};
use search::cards::{blocked, card_mask, combo_cards, combo_index, NUM_COMBOS};
use search::over::{Guess, Over};
use search::quality::rest::{Hands, Moves, Rest};
use search::real::{config, rebuild};
use search::table::RoundRoot;

use crate::holes::{reach, AtOnce};
use crate::people::unit;
use crate::reads::bits;
use crate::tables::OTHERS;
use crate::truth::HERO;

pub type Shared = Arc<dyn Strategy + Send + Sync>;
pub type Searcher = Over<dyn Strategy + Send + Sync>;

/// The rivers that both players' hands leave.
const RIVERS: f64 = 44.0;

/// The blind shares of one searcher on the turn and on the river.
pub type Shares = [f64; 2];

pub struct Job {
    /// Today's searcher. It plays the streets before the turn for all.
    pub over: Arc<Searcher>,
    /// The searchers' shares. The first is what the others are held against.
    pub shares: Vec<Shares>,
    /// The five others, all of them this.
    pub five: Shared,
    pub seed: u64,
    /// Hands for each table number.
    pub hands: u64,
    /// How many river cards stand for all when a turn is worked out (at least 3; 48 is all).
    pub rivers: usize,
    /// How often a turn that is searched is played on, each time with other hands and another river.
    pub draws: usize,
    /// Lines that come up more rarely than this are played on by the file: it saves their solves.
    pub rare: f64,
}

/// A turn or a river that was worked out.
#[derive(Clone, Debug, PartialEq)]
pub struct Part {
    pub deal: u64,
    pub pot: Chips,
    /// How much this one counts: one part in [`Job::draws`] for a river drawn from a searched turn, otherwise 1.
    pub share: f64,
    /// For each searcher, what it wins on this street more than the plain file, in chips.
    pub gains: Vec<f64>,
    /// How far its guess of the other player's hands is from the real chances, at the street's start ([`bits`]).
    pub bits: Vec<f64>,
    /// The share of play in lines too rare for a solve.
    pub rare: f64,
    pub solves: u64,
}

pub struct Row {
    pub number: u64,
    pub hands: u64,
    pub turns: Vec<Part>,
    pub rivers: Vec<Part>,
}

fn dot(a: &[f64], b: &[f64]) -> f64 {
    a.iter().zip(b).map(|(x, y)| x * y).sum()
}

fn times(a: &[f64], b: &[f64]) -> Vec<f64> {
    a.iter().zip(b).map(|(x, y)| x * y).collect()
}

fn add(to: &mut [f64], what: &[f64], share: f64) {
    to.iter_mut().zip(what).for_each(|(t, w)| *t += share * w);
}

/// All two cards that these leave, in the order of [`Hands::list`].
pub fn left(board: &[Card]) -> Vec<[Card; 2]> {
    let mask = card_mask(board);
    (0..NUM_COMBOS).filter(|&c| !blocked(c, mask)).map(combo_cards).collect()
}

/// For each hand of `list`, how much of `reach` it can meet.
fn meets(list: &[[Card; 2]], reach: &[f64]) -> Vec<f64> {
    let (mut total, mut card) = (0.0, [0.0; 52]);
    for (&[a, b], &x) in list.iter().zip(reach) {
        total += x;
        card[a as usize] += x;
        card[b as usize] += x;
    }
    list.iter().zip(reach).map(|(&[a, b], &x)| total - card[a as usize] - card[b as usize] + x).collect()
}

/// A turn of two, worked out over every hand of both, with the plain file playing the rivers.
pub struct Turned<'a> {
    pub list: &'a [[Card; 2]],
    pub me: usize,
    /// The ways to play the turn. The first is the file.
    pub ways: &'a [&'a dyn Moves],
    pub them: &'a dyn Moves,
    /// The river cards that stand for all, at least 3 different ones.
    pub cards: &'a [Card],
    pub rare: f64,
}

struct Walk<'a> {
    turn: &'a Turned<'a>,
    all: f64,
    rare: f64,
}

impl Turned<'_> {
    /// For each way, what each hand of the seat wins from here on, less what it had put in, against the hands `theirs`, and the share of play too
    /// rare for a solve. `mine`: the seat's chances to be here.
    pub fn work(&self, start: &State, mine: &[f64], theirs: &[f64]) -> Option<(Vec<Vec<f64>>, f64)> {
        assert!(self.cards.len() >= 3, "three river cards at least, as a hand may hold two of them");
        let all = dot(mine, &meets(self.list, theirs));
        if all <= 0.0 {
            return None;
        }
        let mut walk = Walk { turn: self, all, rare: 0.0 };
        let worth = walk.go(start, theirs.to_vec(), mine.to_vec(), false);
        Some((worth, walk.rare))
    }
}

impl Walk<'_> {
    fn alike(&self, v: Vec<f64>) -> Vec<Vec<f64>> {
        vec![v; self.turn.ways.len()]
    }

    /// `most`: an upper bound of the seat's chance to be here over all mixtures of the ways. `file`: every way is the file here.
    fn go(&mut self, state: &State, theirs: Vec<f64>, most: Vec<f64>, file: bool) -> Vec<Vec<f64>> {
        let (list, n) = (self.turn.list, self.turn.list.len());
        let Some(seat) = state.current_player() else {
            let v = self.end(state, &theirs);
            return self.alike(v);
        };
        if state.street() == Street::River {
            let v = self.deal(state, &theirs, &most, self.turn.cards, true);
            return self.alike(v);
        }
        let public = PublicState::new(state);
        let after = |a: Action| {
            let mut next = state.clone();
            next.apply(a).expect("a legal move");
            next
        };
        let mut sum = vec![vec![0.0; n]; self.turn.ways.len()];
        if seat != self.turn.me {
            for (action, p) in self.turn.them.moves(&public, list, &theirs) {
                let theirs = times(&theirs, &p);
                if theirs.iter().any(|&x| x > 0.0) {
                    let worth = self.go(&after(action), theirs, most.clone(), file);
                    sum.iter_mut().zip(&worth).for_each(|(s, w)| add(s, w, 1.0));
                }
            }
            return sum;
        }
        let share = dot(&most, &meets(list, &theirs)) / self.all;
        let now = file || share < self.turn.rare;
        if now && !file {
            self.rare += share;
        }
        let plays: Vec<Vec<(Action, Vec<f64>)>> = match now {
            true => vec![self.turn.ways[0].moves(&public, list, &most)],
            false => self.turn.ways.iter().map(|w| w.moves(&public, list, &most)).collect(),
        };
        let mut actions: Vec<Action> = Vec::new();
        for a in plays.iter().flatten().map(|m| m.0) {
            if !actions.contains(&a) {
                actions.push(a);
            }
        }
        let nothing = vec![0.0; n];
        for action in actions {
            let chances: Vec<&Vec<f64>> = (0..sum.len())
                .map(|w| plays[if now { 0 } else { w }].iter().find(|m| m.0 == action).map_or(&nothing, |m| &m.1))
                .collect();
            let next: Vec<f64> = (0..n).map(|h| most[h] * chances.iter().map(|c| c[h]).fold(0.0, f64::max)).collect();
            if next.iter().all(|&x| x <= 0.0) {
                continue;
            }
            let worth = self.go(&after(action), theirs.clone(), next, now);
            for (s, (c, v)) in sum.iter_mut().zip(chances.iter().zip(&worth)) {
                s.iter_mut().zip(c.iter().zip(v)).for_each(|(s, (c, v))| *s += c * v);
            }
        }
        sum
    }

    /// What each of the seat's hands wins when the hand is over on the turn, or when all is in and the river only has to come.
    fn end(&self, state: &State, theirs: &[f64]) -> Vec<f64> {
        let me = self.turn.me;
        let (pot, paid) = (state.pot() as f64, state.committed()[me] as f64);
        let alone = |win: f64| meets(self.turn.list, theirs).iter().map(|m| win * m).collect();
        if state.is_folded(me) {
            return alone(-paid);
        }
        if (0..state.num_players()).all(|s| s == me || state.is_folded(s)) {
            return alone(pot - paid);
        }
        let turn = &state.board()[..Street::Turn.board_len()];
        let every: Vec<Card> = (0..52).filter(|c| !turn.contains(c)).collect();
        let all = vec![1.0; theirs.len()];
        self.deal(state, theirs, &all, &every, false)
    }

    /// The river cards after a turn: played on by the file (`on`), or shown at once. For each hand the cards that it doesn't hold stand for the 44
    /// that neither player does.
    fn deal(&self, state: &State, theirs: &[f64], most: &[f64], cards: &[Card], on: bool) -> Vec<f64> {
        let list = self.turn.list;
        let turn = &state.board()[..Street::Turn.board_len()];
        let table = config(&PublicState::new(state));
        let (mut out, mut open) = (vec![0.0; list.len()], vec![0.0; list.len()]);
        for &card in cards {
            let board = [turn, &[card]].concat();
            let hands = Hands::on(&board);
            // Where each hand of this river stands in the turn's list, which has the same order.
            let at: Vec<usize> = (0..list.len()).filter(|&i| !list[i].contains(&card)).collect();
            debug_assert!(at.iter().zip(&hands.list).all(|(&i, h)| list[i] == *h));
            let here = |x: &[f64]| at.iter().map(|&i| x[i]).collect::<Vec<f64>>();
            let next = rebuild(&table, state.history(), &board);
            let worth = match on {
                true => self.river(&hands, &next, here(theirs), here(most)),
                false => self.shown(&hands, &next, &here(theirs)),
            };
            for (&i, v) in at.iter().zip(worth) {
                out[i] += v;
                open[i] += 1.0;
            }
        }
        // 46 cards are left to a hand, and each of the other player's is there with 44 of them.
        out.iter().zip(open).map(|(v, n)| v / n * (RIVERS + 2.0) / RIVERS).collect()
    }

    /// The river with the file in the seat.
    fn river(&self, hands: &Hands, state: &State, theirs: Vec<f64>, most: Vec<f64>) -> Vec<f64> {
        let Some(seat) = state.current_player() else { return self.shown(hands, state, &theirs) };
        let public = PublicState::new(state);
        let mut sum = vec![0.0; hands.list.len()];
        let ours = seat == self.turn.me;
        let (who, weights) = if ours { (self.turn.ways[0], &most) } else { (self.turn.them, &theirs) };
        for (action, p) in who.moves(&public, &hands.list, weights) {
            let on = times(weights, &p);
            if on.iter().all(|&x| x <= 0.0) {
                continue;
            }
            let mut next = state.clone();
            next.apply(action).expect("a legal move");
            if ours {
                let worth = self.river(hands, &next, theirs.clone(), on);
                sum.iter_mut().zip(p.iter().zip(worth)).for_each(|(s, (p, v))| *s += p * v);
            } else {
                add(&mut sum, &self.river(hands, &next, on, most.clone()), 1.0);
            }
        }
        sum
    }

    fn shown(&self, hands: &Hands, state: &State, theirs: &[f64]) -> Vec<f64> {
        let me = self.turn.me;
        let (pot, paid) = (state.pot() as f64, state.committed()[me] as f64);
        let met = hands.meets(theirs);
        if state.is_folded(me) {
            return met.iter().map(|m| -paid * m).collect();
        }
        if (0..state.num_players()).all(|s| s == me || state.is_folded(s)) {
            return met.iter().map(|m| (pot - paid) * m).collect();
        }
        let (wins, ties) = hands.against(theirs);
        (0..met.len()).map(|h| pot * (wins[h] + 0.5 * ties[h]) - paid * met[h]).collect()
    }
}

/// A strong player who strays: now and then, at a decision, it plays as if it held two other cards, any two that the board leaves. So its moves say less
/// about its hand than its file's do, as real people's.
pub struct Strays {
    pub of: Shared,
    /// How often.
    pub share: f64,
    /// What it plays on average over all hands, at the decisions asked for last.
    seen: Mutex<HashMap<String, Arc<Vec<(Action, f64)>>>>,
}

/// The decisions that [`Strays`] keeps.
const KEPT: usize = 4096;

impl Strays {
    pub fn new(of: Shared, share: f64) -> Strays {
        assert!((0.0..=1.0).contains(&share), "a share");
        Strays { of, share, seen: Mutex::default() }
    }

    fn average(&self, public: &PublicState<'_>) -> Arc<Vec<(Action, f64)>> {
        let mut key = format!("{}/{:?}/{:?}", public.button(), public.starting_stacks(), public.board());
        public.history().iter().for_each(|m| key.push_str(&format!("{:?}", m.action)));
        if let Some(x) = self.seen.lock().unwrap().get(&key) {
            return Arc::clone(x);
        }
        let list = left(public.board());
        let all = vec![1.0; list.len()];
        let mean = |p: &[f64]| p.iter().sum::<f64>() / list.len() as f64;
        let out = Arc::new(AtOnce(&*self.of).moves(public, &list, &all).iter().map(|(a, p)| (*a, mean(p))).collect::<Vec<_>>());
        let mut seen = self.seen.lock().unwrap();
        if seen.len() >= KEPT {
            seen.clear();
        }
        seen.insert(key, Arc::clone(&out));
        out
    }
}

/// The strong player a table's name asks for: `same` for this file, or any strategy's name, which `open` opens, and `strays:SHARE:` before
/// either for [`Strays`].
pub fn strong(name: &str, same: &Shared, open: &dyn Fn(&str) -> Result<Shared, String>) -> Result<Shared, String> {
    if let Some(rest) = name.strip_prefix("strays:") {
        let (share, who) = rest.split_once(':').ok_or("strays:SHARE:NAME")?;
        let share = share.parse::<f64>().ok().filter(|x| *x > 0.0 && *x < 1.0).ok_or(format!("{name}: a share over 0 and under 1"))?;
        return Ok(Arc::new(Strays::new(strong(who, same, open)?, share)));
    }
    if name == "same" { Ok(Arc::clone(same)) } else { open(name) }
}

impl Strategy for Strays {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        let mut own = ActionProbs::new();
        self.of.action_probs(public, hole, &mut own);
        for &(action, p) in self.average(public).iter() {
            out.push(action, (1.0 - self.share) * own.prob(action) + self.share * p);
        }
    }

    fn action_prob_for_range(&self, public: &PublicState<'_>, action: Action, hands: &[[Card; 2]], out: &mut [f64]) {
        let any = self.average(public).iter().find(|x| x.0 == action).map_or(0.0, |x| x.1);
        self.of.action_prob_for_range(public, action, hands, out);
        out.iter_mut().for_each(|p| *p = (1.0 - self.share) * *p + self.share * any);
    }
}

/// A play of `strategy` with this hand.
fn plays(strategy: &dyn Strategy, state: &State, hand: [Card; 2], draws: &mut Rng) -> Action {
    let mut probs = ActionProbs::new();
    strategy.action_probs(&PublicState::new(state), hand, &mut probs);
    probs.sample(unit(draws)).expect("a play")
}

/// One of these by its weight.
fn drawn(weights: &[f64], draws: &mut Rng) -> usize {
    let mut left = unit(draws) * weights.iter().sum::<f64>();
    let at = weights.iter().position(|w| {
        left -= w;
        left < 0.0 && *w > 0.0
    });
    at.or_else(|| weights.iter().rposition(|&w| w > 0.0)).expect("something to draw")
}

/// Both hands at a turn, each pair as often as the two come here with it.
fn two(list: &[[Card; 2]], mine: &[f64], theirs: &[f64], draws: &mut Rng) -> [[Card; 2]; 2] {
    let his = list[drawn(&times(theirs, &meets(list, mine)), draws)];
    let free: Vec<f64> = list.iter().zip(mine).map(|(h, &m)| if h.iter().any(|c| his.contains(c)) { 0.0 } else { m }).collect();
    [list[drawn(&free, draws)], his]
}

/// The searchers on one hand.
struct Ways {
    arms: Vec<Arc<Searcher>>,
    /// Those of them that play the turn each in another way.
    groups: Vec<usize>,
    /// For each searcher, the one of `groups` that plays the turn as it does.
    turned: Vec<usize>,
}

impl Job {
    /// The first searcher that plays the turn as each does: the same share there.
    fn turns(&self) -> Vec<usize> {
        self.shares.iter().map(|s| self.shares.iter().position(|x| x[0] == s[0]).expect("itself")).collect()
    }

    /// The hands of one table number.
    pub fn row(&self, number: u64) -> Result<Row, String> {
        let mut row = Row { number, hands: self.hands, turns: Vec::new(), rivers: Vec::new() };
        for deal in number * self.hands..(number + 1) * self.hands {
            let (turn, rivers) = self.deal(deal)?;
            row.turns.extend(turn);
            row.rivers.extend(rivers);
        }
        Ok(row)
    }

    fn deal(&self, deal: u64) -> Result<(Option<Part>, Vec<Part>), String> {
        let (file, players) = (self.over.base(), OTHERS + 1);
        let table = Config::new(&vec![100 * 100; players], 50, 100, 0, deal as usize % players).expect("a table");
        // The hands of `truth::whole`, so that a search of the river alone meets the same rivers there and here.
        let own = mix(mix(self.seed, 0x6465_616c), deal);
        let mut state = State::from_seed(&table, own);
        let mut draws = Rng::new(mix(own, 1));
        let five = search::play::strategy_agent("strong", Arc::clone(&self.five));
        let mut bots: Vec<Box<dyn Player>> = (0..OTHERS).map(|_| five.player()).collect();
        // One searcher plays the flop for all; whoever plays the turn alike shares that too.
        let first = Arc::new(self.over.beside(None));
        let turned = self.turns();
        let mut arms: Vec<Arc<Searcher>> = Vec::new();
        for (k, &[turn, river]) in self.shares.iter().enumerate() {
            let guess = Guess { blind_late: [first.searches_turn().then_some(turn), Some(river)], ..first.guess() };
            let (upto, from) = if turned[k] < k { (Street::Turn, Arc::clone(&arms[turned[k]])) } else { (Street::Flop, Arc::clone(&first)) };
            arms.push(Arc::new(self.over.beside(None).guessing(guess)?.after(upto, from)));
        }
        let mut groups = turned.clone();
        groups.sort_unstable();
        groups.dedup();
        let ways = Ways { arms, groups, turned };
        while let Some(seat) = state.current_player() {
            if state.is_folded(HERO) || state.street() == Street::River {
                break;
            }
            // Only the start of a turn: a player who folds on it may leave two, but the turn isn't searched then.
            let starts = state.street() == Street::Turn && state.history().last().is_some_and(|m| m.street == Street::Flop);
            if starts && self.over.searches_turn() && Self::other(&state).is_some() {
                return Ok(self.from_turn(&state, deal, &ways, &mut Rng::new(mix(own, 10))));
            }
            let action = if seat == HERO {
                plays(if state.street() == Street::Flop { &*first } else { &**file }, &state, state.hole_cards(HERO), &mut draws)
            } else {
                let view = View::new(&state, seat, mix(own, 2 + seat as u64));
                let action = bots[seat - 1].act(&view);
                if state.clone().apply(action).is_ok() { action } else { view.check_or_fold() }
            };
            state.apply(action).expect("a legal move");
        }
        let there = state.current_player().is_some() && !state.is_folded(HERO) && state.street() == Street::River;
        Ok((None, there.then(|| self.river(&state, deal, &ways, 1.0)).flatten().into_iter().collect()))
    }

    /// A turn that is searched: worked out itself, and then played on [`Job::draws`] times to a river.
    fn from_turn(&self, start: &State, deal: u64, ways: &Ways, draws: &mut Rng) -> (Option<Part>, Vec<Part>) {
        let other = Self::other(start).expect("a turn of two");
        let list = left(start.board());
        let mine = reach(start, HERO, &list, &(Arc::clone(&ways.arms[0]) as Shared));
        let theirs = reach(start, other, &list, &self.five);
        let turn = self.turn(start, deal, ways, (&list, &mine, &theirs), other, draws);
        if turn.is_none() {
            return (None, Vec::new());
        }
        let table = config(&PublicState::new(start));
        let mut rivers = Vec::new();
        // Each way to play the turn takes its turn, so that a river comes up as often as in the mean of them.
        let offset = (unit(draws) * ways.groups.len() as f64) as usize;
        for k in 0..self.draws {
            let ours = &ways.arms[ways.groups[(offset + k) % ways.groups.len()]];
            let hands = two(&list, &mine, &theirs, draws);
            let mut state = start.clone();
            while let Some(seat) = state.current_player().filter(|_| state.street() == Street::Turn) {
                let action = if seat == HERO { plays(&**ours, &state, hands[0], draws) } else { plays(&*self.five, &state, hands[1], draws) };
                state.apply(action).expect("a legal move");
            }
            if state.current_player().is_none() {
                continue;
            }
            let free: Vec<Card> = (0..52).filter(|c| !start.board().contains(c) && !hands.iter().flatten().any(|h| h == c)).collect();
            let card = free[(unit(draws) * free.len() as f64) as usize];
            let river = rebuild(&table, state.history(), &[start.board(), &[card]].concat());
            rivers.extend(self.river(&river, deal, ways, 1.0 / self.draws as f64));
        }
        (turn, rivers)
    }

    /// The other player, if two are left and one can still bet.
    fn other(start: &State) -> Option<usize> {
        let two = RoundRoot::at(&PublicState::new(start), start.street())?.heads_up()?;
        Some(two[(two[0] == HERO) as usize])
    }

    /// The seat's hands and the other's as shares of all 1,326, for [`bits`].
    fn off(&self, arms: &[Arc<Searcher>], start: &State, other: usize, list: &[[Card; 2]], theirs: &[f64]) -> Vec<f64> {
        let public = PublicState::new(start);
        let mut real = vec![0.0; NUM_COMBOS];
        list.iter().zip(theirs).for_each(|(h, &x)| real[combo_index(h[0], h[1])] = x);
        arms.iter().map(|arm| bits(&real, arm.guess_at(&public, start.street(), HERO).seat(other))).collect()
    }

    fn turn(&self, start: &State, deal: u64, all: &Ways, (list, mine, theirs): (&[[Card; 2]], &[f64], &[f64]), other: usize, draws: &mut Rng) -> Option<Part> {
        let Ways { arms, groups, turned } = all;
        let file = self.over.base();
        let mut every: Vec<Card> = (0..52).filter(|c| !start.board().contains(c)).collect();
        let many = self.rivers.min(every.len());
        for i in 0..many {
            let j = i + (unit(draws) * (every.len() - i) as f64) as usize;
            every.swap(i, j);
        }
        let (plain, them) = (AtOnce(&**file), AtOnce(&*self.five));
        let before: u64 = arms.iter().map(|a| a.counts().solves).sum();
        let mut ways: Vec<&dyn Moves> = vec![&plain];
        ways.extend(groups.iter().map(|&g| &*arms[g] as &dyn Moves));
        let work = Turned { list, me: HERO, ways: &ways, them: &them, cards: &every[..many], rare: self.rare };
        let (worth, rare) = work.work(start, mine, theirs)?;
        let all = dot(mine, &meets(list, theirs));
        let gain = |way: usize| (0..list.len()).map(|h| mine[h] * (worth[way][h] - worth[0][h])).sum::<f64>() / all;
        let gains: Vec<f64> = (1..ways.len()).map(gain).collect();
        let of = |k: &usize| groups.iter().position(|g| g == k).expect("a way to play the turn");
        let off = self.off(arms, start, other, list, theirs);
        Some(Part {
            deal,
            pot: start.pot(),
            share: 1.0,
            gains: turned.iter().map(|k| gains[of(k)]).collect(),
            bits: off,
            rare,
            solves: arms.iter().map(|a| a.counts().solves).sum::<u64>() - before,
        })
    }

    fn river(&self, start: &State, deal: u64, all: &Ways, share: f64) -> Option<Part> {
        let Ways { arms, groups, turned } = all;
        let other = Self::other(start)?;
        let hands = Hands::on(start.board());
        let theirs = reach(start, other, &hands.list, &self.five);
        let (plain, them) = (AtOnce(&**self.over.base()), AtOnce(&*self.five));
        let before: u64 = arms.iter().map(|a| a.counts().solves).sum();
        let met = hands.meets(&theirs);
        // Each way to play the turn gets here with its own hands, and with its own chance.
        let mine: Vec<Vec<f64>> = groups.iter().map(|&g| reach(start, HERO, &hands.list, &(Arc::clone(&arms[g]) as Shared))).collect();
        let chance: Vec<f64> = mine.iter().map(|m| dot(m, &met)).collect();
        let usual = chance.iter().sum::<f64>() / chance.len() as f64;
        let (mut gains, mut rare) = (vec![0.0; arms.len()], 0.0);
        for ((g, mine), chance) in groups.iter().zip(&mine).zip(&chance) {
            let here: Vec<usize> = (0..arms.len()).filter(|&k| turned[k] == *g).collect();
            let mut ways: Vec<&dyn Moves> = vec![&plain];
            ways.extend(here.iter().map(|&k| &*arms[k] as &dyn Moves));
            let rest = Rest { hands: &hands, me: HERO, ways: &ways, them: &them, pairs: &[], rare: self.rare };
            // `None`: this way never gets here.
            let Some(worked) = rest.work(start, mine, &theirs) else { continue };
            for (&k, v) in here.iter().zip(&worked.values[1..]) {
                gains[k] = (v - worked.values[0]) * chance / usual;
            }
            rare += worked.rare / groups.len() as f64;
        }
        let off = self.off(arms, start, other, &hands.list, &theirs);
        Some(Part { deal, pot: start.pot(), share, gains, bits: off, rare, solves: arms.iter().map(|a| a.counts().solves).sum::<u64>() - before })
    }
}
