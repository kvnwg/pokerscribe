//! What somebody who knows how we play a flop or a turn wins from it (`docs/research/runs/lean_on_several/EQUALS.md`): real hands up to that round, and there [`search::quality::open`].
//!
//! Our file plays our seat up to the round and somebody else's file the others, as in [`crate::truth`]. Every round of two players that we get to is a spot, and each is as often there as it came.

use std::sync::Arc;

use arena::{mix, Agent, Player, View};
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Card, Config, Rng, State, Street};
use search::cards::{blocked, card_mask, combo_cards, NUM_COMBOS};
use search::over::Over;
use search::quality::open::{open, Open};
use search::quality::rest::Moves;
use search::real::{config, rebuild};
use search::table::RoundRoot;

use crate::people::unit;
use crate::tables::OTHERS;
use crate::truth::{Shared, HERO};

/// Deal `deal` of `seed` with `file` in our seat and `other` in the rest, up to the start of `street`, if we and one other player are in there and have a move.
pub fn start(file: &Shared, other: &Agent, seed: u64, deal: u64, street: Street) -> Option<State> {
    let players = OTHERS + 1;
    let table = Config::new(&vec![100 * 100; players], 50, 100, 0, deal as usize % players).expect("a table");
    let own = mix(mix(seed, 0x6465_616c), deal);
    let (mut state, mut draws) = (State::from_seed(&table, own), Rng::new(mix(own, 1)));
    let mut bots: Vec<Box<dyn Player>> = (0..OTHERS).map(|_| other.player()).collect();
    while let Some(seat) = state.current_player() {
        if state.is_folded(HERO) {
            return None;
        }
        if state.street() == street {
            return RoundRoot::at(&PublicState::new(&state), street)?.heads_up().is_some().then_some(state);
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

/// How likely `seat` holds each of the 1,326 hands at `start`, if it has played as `strategy` does.
pub fn holds(start: &State, seat: usize, strategy: &Shared) -> Vec<f64> {
    let (public, mask) = (PublicState::new(start), card_mask(start.board()));
    let combos: Vec<usize> = (0..NUM_COMBOS).filter(|&c| !blocked(c, mask)).collect();
    let list: Vec<[Card; 2]> = combos.iter().map(|&c| combo_cards(c)).collect();
    let mut state = rebuild(&config(&public), &[], start.board());
    let mut now = vec![1.0; list.len()];
    for m in start.history() {
        if m.seat as usize == seat {
            let mut p = vec![0.0; list.len()];
            strategy.action_prob_for_range(&PublicState::new(&state), m.action, &list, &mut p);
            let next: Vec<f64> = now.iter().zip(p).map(|(x, p)| x * p).collect();
            if next.iter().any(|&x| x > 0.0) {
                now = next;
            }
        }
        state.apply(m.action).expect("it was played");
    }
    let mut out = vec![0.0; NUM_COMBOS];
    combos.iter().zip(now).for_each(|(&c, x)| out[c] = x);
    out
}

/// A spot that was worked out.
pub struct Spot {
    pub deal: u64,
    pub pot: u32,
    /// Whether we act first there.
    pub first: bool,
    /// Chips a deal of the spot; the ways as [`Job::ways`].
    pub open: Open,
}

pub struct Job {
    pub street: Street,
    /// Whose bets, tables and iterations the game of the round has: today's thinking.
    pub over: Arc<Over<dyn Strategy + Send + Sync>>,
    /// The ways of playing the round.
    pub ways: Vec<Over<dyn Strategy + Send + Sync>>,
    /// The other five.
    pub other: Shared,
    pub seed: u64,
    /// Hands a table number, and of how many spots one is worked out.
    pub hands: u64,
    pub one_in: u64,
    /// Where a way gets to more rarely than this, it plays as the solve.
    pub rare: f64,
}

impl Job {
    /// The spots of one table number, and how many could not be worked out.
    pub fn row(&self, number: u64) -> (Vec<Spot>, u32) {
        let (file, agent) = (self.over.base(), search::play::strategy_agent("strong", Arc::clone(&self.other)));
        let (mut out, mut failed) = (Vec::new(), 0);
        for deal in number * self.hands..(number + 1) * self.hands {
            if !mix(mix(self.seed, 0x6f6e_655f_696e), deal).is_multiple_of(self.one_in) {
                continue;
            }
            let Some(state) = start(file, &agent, self.seed, deal, self.street) else { continue };
            let two = RoundRoot::at(&PublicState::new(&state), self.street).and_then(|r| r.heads_up()).expect("it was looked at");
            let him = two[(two[0] == HERO) as usize];
            let (mine, his) = (holds(&state, HERO, file), holds(&state, him, &self.other));
            // Each spot with searchers that have solved nothing yet.
            let fresh: Vec<_> = self.ways.iter().map(|w| w.beside(None)).collect();
            let ways: Vec<&dyn Moves> = fresh.iter().map(|w| w as &dyn Moves).collect();
            match open(&self.over.beside(None), &state, HERO, &mine, &his, &ways, self.rare) {
                Ok(open) => out.push(Spot { deal, pot: state.pot(), first: two[0] == HERO, open }),
                Err(_) => failed += 1,
            }
        }
        (out, failed)
    }
}
