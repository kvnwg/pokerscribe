//! A match between a file and searchers on it, made cheap by forks (`docs/research/runs/search_road/README.md`).
//!
//! **The arms** are the file and searchers that play the file until a street starts with two players in the pot, the seat one of
//! them. So nothing differs before that point, and a hand that never gets there counts zero for every arm.
//!
//! **The fork.** Hands are played with the file in the seat. At the first such start the hand is not played on once but many
//! times: the two players' cards are dealt anew by the chance that each would have come here with them, the cards to come are dealt
//! anew, and every arm plays the same cards with the same draws. A searcher's solve depends only on what everybody can see, so
//! one solve of the flop serves all of them.
//!
//! **Why it says what a match says.** Given everything the table has seen and the folded players' cards, the two hands are
//! distributed by the product of the two players' chances to make the moves they made. A file can say these chances for every hand.
//! So a deal at the fork is one more deal of the very same hand, and the mean over the deals has the mean of the match. A
//! weak player can't say its chances, so it is asked many times ([`Weak`]), and there it holds nearly.

use std::sync::Arc;

use arena::{all_in_equity, mix, Agent, EvalRanker, Player, View};
use lbr::{ActionProbs, PublicState, Strategy, NUM_COMBOS};
use nlhe::{Action, Card, Chips, Config, Deal, Rng, State, Street};
use search::cards::combo_cards;

use crate::people::unit;
use crate::tables::{table, OTHERS};
use crate::truth::{reach, said, Five, Shared, Weak, HERO};

/// How often a fork is played.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct Times {
    /// Turn cards at a fork on the flop.
    pub turns: usize,
    /// River cards for each turn card. A fork on the turn takes `turns` x `rivers` of them.
    pub rivers: usize,
    /// Pairs of hands on each board. A fork on the river takes all `turns` x `rivers` x `pairs`.
    pub pairs: usize,
}

pub struct Job {
    /// The file that plays until the fork.
    pub file: Shared,
    /// The arms; the first is what the others are compared with.
    pub arms: Vec<Shared>,
    pub five: Five,
    /// Who the weak players are: a seed of the exam's own ranges.
    pub players: u64,
    /// Every card and draw.
    pub seed: u64,
    /// Hands for each table number.
    pub hands: u64,
    /// How often a weak player is asked with each hand.
    pub draws: u64,
    pub times: Times,
}

/// One fork. Chips.
pub struct Fork {
    pub deal: u64,
    pub street: Street,
    pub pot: Chips,
    /// Times that every arm played on.
    pub plays: usize,
    /// What the seat won on average, by arm.
    pub won: Vec<f64>,
    /// By arm: the variance over the plays of its difference to the first arm.
    pub spread: Vec<f64>,
}

/// What came up at one table number.
pub struct Row {
    pub number: u64,
    pub hands: u64,
    pub forks: Vec<Fork>,
    /// Forks whose cards couldn't be dealt anew: played on with their own cards, once.
    pub alone: u64,
}

/// Deal `deal` of `seed` with `file` in the seat: the state where the first street after the flop came starts with two players, the
/// seat one of them, and somebody to act.
pub fn played(file: &Shared, others: &[Agent], seed: u64, deal: u64) -> Option<State> {
    let players = others.len() + 1;
    let table = Config::new(&vec![100 * 100; players], 50, 100, 0, deal as usize % players).expect("a table");
    let own = mix(mix(seed, 0x6465_616c), deal);
    let mut state = State::from_seed(&table, own);
    let mut draws = Rng::new(mix(own, 1));
    let mut bots: Vec<Box<dyn Player>> = others.iter().map(|a| a.player()).collect();
    let mut street = Street::Preflop;
    while let Some(seat) = state.current_player() {
        if state.is_folded(HERO) {
            return None;
        }
        if state.street() != street {
            street = state.street();
            if two_in(&state).is_some() {
                return Some(state);
            }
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

/// The other player, when the seat and one more are in.
fn two_in(state: &State) -> Option<usize> {
    let mut others = (0..state.num_players()).filter(|&s| s != HERO && !state.is_folded(s));
    let other = others.next()?;
    (others.next().is_none() && !state.is_folded(HERO)).then_some(other)
}

/// The two players' hands by their chances.
struct Pairs {
    hands: Vec<[Card; 2]>,
    /// The sums of the chances up to each hand: the seat's, then the other's.
    sums: [Vec<f64>; 2],
}

/// Tries before a deal is given up.
const TRIES: usize = 20_000;

impl Pairs {
    fn new(hands: Vec<[Card; 2]>, chances: [Vec<f64>; 2]) -> Pairs {
        let run = |list: Vec<f64>| {
            let mut sum = 0.0;
            list.into_iter().map(|x| { sum += x; sum }).collect()
        };
        Pairs { hands, sums: chances.map(run) }
    }

    fn one(&self, who: usize, rng: &mut Rng) -> [Card; 2] {
        let sums = &self.sums[who];
        let at = unit(rng) * sums.last().expect("hands");
        self.hands[sums.partition_point(|&s| s <= at).min(self.hands.len() - 1)]
    }

    /// Both hands, sharing no card with each other or with `not`.
    fn draw(&self, not: u64, rng: &mut Rng) -> Option<[[Card; 2]; 2]> {
        let mask = |h: [Card; 2]| 1u64 << h[0] | 1u64 << h[1];
        (0..TRIES).find_map(|_| {
            let (a, b) = (self.one(0, rng), self.one(1, rng));
            (mask(a) & mask(b) == 0 && (mask(a) | mask(b)) & not == 0).then_some([a, b])
        })
    }
}

/// A card that isn't in `not`.
fn card(not: u64, rng: &mut Rng) -> Card {
    loop {
        let c = (unit(rng) * 52.0) as Card;
        if c < 52 && not >> c & 1 == 0 {
            return c;
        }
    }
}

impl Job {
    /// Plays the hands of one table number and forks them.
    pub fn row(&self, number: u64) -> Result<Row, String> {
        let agents = match &self.five {
            Five::Weak(kind) => table(*kind, self.players, number)?,
            Five::Strong(s) => vec![search::play::strategy_agent("strong", Arc::clone(s)); OTHERS],
        };
        let mut row = Row { number, hands: self.hands, forks: Vec::new(), alone: 0 };
        for deal in number * self.hands..(number + 1) * self.hands {
            let Some(start) = played(&self.file, &agents, self.seed, deal) else { continue };
            let deals = self.deals(&start, &agents, deal);
            row.alone += deals.is_none() as u64;
            let deals = deals.unwrap_or_else(|| vec![*start.deal()]);
            row.forks.push(self.fork(&start, &agents, deal, &deals));
        }
        Ok(row)
    }

    /// The cards of every play of the fork at `start`; `None` when the players' chances leave none.
    pub fn deals(&self, start: &State, agents: &[Agent], deal: u64) -> Option<Vec<Deal>> {
        let other = two_in(start).expect("two are in");
        let up = start.board().len();
        let own = start.deal();
        let bit = |c: Card| 1u64 << c;
        // Cards nobody can be dealt: the board so far and the folded players'.
        let gone = (0..start.num_players())
            .filter(|&s| start.is_folded(s))
            .flat_map(|s| own.hole[s])
            .chain(own.board[..up].iter().copied())
            .fold(0u64, |m, c| m | bit(c));
        let hands: Vec<[Card; 2]> = (0..NUM_COMBOS).map(combo_cards).filter(|h| h.iter().all(|&c| gone >> c & 1 == 0)).collect();
        let (mine, _) = said(start, HERO, &hands, &self.file);
        let (theirs, _) = match &self.five {
            Five::Strong(s) => said(start, other, &hands, s),
            Five::Weak(_) => {
                let weak = Weak::new(agents[other - 1].clone(), self.draws, mix(mix(self.seed, 0x6173_6b65), deal));
                reach(start, other, &hands, &|before, action, now| weak.chances(before, action, &hands, now))
            }
        };
        let pairs = Pairs::new(hands, [mine, theirs]);
        let mut rng = Rng::new(mix(mix(self.seed, 0x666f_726b), deal));
        let Times { turns, rivers, pairs: each } = self.times;
        let (turns, rivers, each) = match up {
            3 => (turns, rivers, each),
            4 => (1, turns * rivers, each),
            _ => (1, 1, turns * rivers * each),
        };
        let mut out = Vec::with_capacity(turns * rivers * each);
        for _ in 0..turns {
            let mut board = own.board;
            let mut not = gone;
            // A card to come is drawn with a pair of hands of its own, which is then forgotten: that gives every card its
            // chance, and the pairs after it are drawn given the card.
            if up < 4 {
                let [a, b] = pairs.draw(not, &mut rng)?;
                board[3] = card([a, b].iter().flatten().fold(not, |m, &c| m | bit(c)), &mut rng);
                not |= bit(board[3]);
            }
            for _ in 0..rivers {
                let (mut board, mut not) = (board, not);
                if up < 5 {
                    let [a, b] = pairs.draw(not, &mut rng)?;
                    board[4] = card([a, b].iter().flatten().fold(not, |m, &c| m | bit(c)), &mut rng);
                    not |= bit(board[4]);
                }
                for _ in 0..each {
                    let [a, b] = pairs.draw(not, &mut rng)?;
                    let mut deal = Deal { board, ..*own };
                    (deal.hole[HERO], deal.hole[other]) = (a, b);
                    out.push(deal);
                }
            }
        }
        Some(out)
    }

    fn fork(&self, start: &State, agents: &[Agent], deal: u64, deals: &[Deal]) -> Fork {
        let k = self.arms.len();
        let (mut won, mut square) = (vec![0.0; k], vec![0.0; k]);
        for (i, cards) in deals.iter().enumerate() {
            let state = start.with_deal(*cards).expect("cards that go together");
            let seed = mix(mix(mix(self.seed, 0x706c_6179), deal), i as u64);
            let first = self.play(&state, &self.arms[0], agents, seed);
            won[0] += first;
            for a in 1..k {
                let x = self.play(&state, &self.arms[a], agents, seed);
                won[a] += x;
                square[a] += (x - first).powi(2);
            }
        }
        let n = deals.len() as f64;
        won.iter_mut().for_each(|x| *x /= n);
        let spread = (0..k).map(|a| (square[a] / n - (won[a] - won[0]).powi(2)).max(0.0) * n / (n - 1.0).max(1.0)).collect();
        Fork { deal, street: start.street(), pot: start.pot(), plays: deals.len(), won, spread }
    }

    /// The plain way, to check the forks by: every hand of table number `number` played whole by every arm. What the seat won, by
    /// hand and arm, in chips.
    pub fn whole(&self, number: u64) -> Result<Vec<Vec<f64>>, String> {
        let agents = match &self.five {
            Five::Weak(kind) => table(*kind, self.players, number)?,
            Five::Strong(s) => vec![search::play::strategy_agent("strong", Arc::clone(s)); OTHERS],
        };
        let players = OTHERS + 1;
        let hand = |deal: u64| {
            let table = Config::new(&vec![100 * 100; players], 50, 100, 0, deal as usize % players).expect("a table");
            let own = mix(mix(self.seed, 0x7768_6f6c), deal);
            let state = State::from_seed(&table, own);
            self.arms.iter().map(|arm| self.play(&state, arm, &agents, own)).collect()
        };
        Ok((number * self.hands..(number + 1) * self.hands).map(hand).collect())
    }

    /// What the seat wins from `start` on with `arm` in it, in chips, an all-in at its mean over the cards to come. The draws hang on the
    /// street and the player alone, so two arms that make the same moves meet the same answers.
    fn play(&self, start: &State, arm: &Shared, agents: &[Agent], seed: u64) -> f64 {
        let mut state = start.clone();
        let mut bots: Vec<Option<Box<dyn Player>>> = (0..agents.len()).map(|_| None).collect();
        let mut made = [[0u64; 6]; 2];
        while let Some(seat) = state.current_player() {
            let street = state.street().board_len();
            let turn = &mut made[(seat == HERO) as usize][street];
            let own = mix(seed, (seat as u64) << 16 | (street as u64) << 8 | *turn);
            *turn += 1;
            let strategy = match (&self.five, seat == HERO) {
                (_, true) => Some(arm),
                (Five::Strong(s), _) => Some(s),
                (Five::Weak(_), _) => None,
            };
            let action = match strategy {
                Some(s) => {
                    let mut probs = ActionProbs::new();
                    s.action_probs(&PublicState::new(&state), state.hole_cards(seat), &mut probs);
                    probs.sample(unit(&mut Rng::new(own))).expect("a play")
                }
                None => {
                    let view = View::new(&state, seat, mix(seed, 2 + seat as u64));
                    let action = bots[seat - 1].get_or_insert_with(|| agents[seat - 1].player()).act(&view);
                    if state.clone().apply(action).is_ok() { action } else { view.check_or_fold() }
                }
            };
            state.apply(action).expect("a legal move");
        }
        match all_in_equity(&state, None) {
            Some(won) => won[HERO],
            None => state.payouts(&EvalRanker).expect("the hand is over")[HERO] as f64,
        }
    }
}

/// Plays as somebody else, but gives up in every pot of two after the flop came: it checks, and folds to any bet. No player, only a
/// large and cheap difference to check the forks by.
pub struct Passive(pub Shared);

impl Strategy for Passive {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        let two = public.street() != Street::Preflop
            && search::table::RoundRoot::at(public, public.street()).and_then(|r| r.heads_up()).is_some();
        if !two {
            return self.0.action_probs(public, hole, out);
        }
        out.clear();
        out.push(if public.legal_actions().check { Action::Check } else { Action::Fold }, 1.0);
    }
}
