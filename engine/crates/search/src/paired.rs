//! A paired match for the preflop search: two agents that play alike except after an
//! opponent's off-menu raise before the flop (the search agent with and without
//! [`crate::solve::Settings::preflop`]) each play the same deals against the same opponent,
//! with the same draws, so the difference between them comes only from the deals where they
//! play differently. Played against each other, or against the blueprint (which raises only
//! on its menu), the two would play the same: the difference would be 0 on every deal.
//!
//! The opponent is [`Rescaled`]: the blueprint with its preflop raises made larger, an
//! opponent that raises off the menu before the flop and that we own (rule 4).

use std::sync::Arc;

use abstract_game::Bucketer;
use blueprint::play::Blueprint;
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, Config, Deal, State, Street};
use rayon::prelude::*;
use serde_json::{json, Value};

use crate::cards::mix;
use crate::real::{config, rebuild};

/// The blueprint with every preflop raise that isn't all in made `scale` times as large
/// as a share of the pot (the chips it adds beyond the call times `scale`), within what is
/// legal, all in at most. After the flop it is the blueprint. Its hand ranges are the
/// blueprint's, so its larger raises are off the blueprint's menu but not off its plan.
pub struct Rescaled<B> {
    pub bp: Arc<Blueprint<B>>,
    pub scale: f64,
}

impl<B: Bucketer> Rescaled<B> {
    /// The raise `action` at `state` made larger; any other action as it is.
    pub fn rescale(&self, state: &State, action: Action) -> Action {
        let Action::RaiseTo(to) = action else {
            return action;
        };
        let Some(range) = state.legal_actions().raise else {
            return action;
        };
        if state.street() != Street::Preflop || to >= range.max_to {
            return action;
        }
        let max_bet = state.max_bet() as f64;
        let target = max_bet + self.scale * (to as f64 - max_bet);
        Action::RaiseTo(
            target
                .round()
                .clamp(range.min_to as f64, range.max_to as f64) as u32,
        )
    }
}

impl<B: Bucketer + Sync + Send> Strategy for Rescaled<B> {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        if public.street() != Street::Preflop {
            return self.bp.action_probs(public, hole, out);
        }
        let mut p = ActionProbs::new();
        self.bp.action_probs(public, hole, &mut p);
        let state = rebuild(&config(public), public.history(), public.board());
        let mut merged: Vec<(Action, f64)> = Vec::with_capacity(p.as_slice().len());
        for &(a, x) in p.as_slice() {
            let b = self.rescale(&state, a);
            match merged.iter_mut().find(|(c, _)| *c == b) {
                Some(slot) => slot.1 += x,
                None => merged.push((b, x)),
            }
        }
        for (a, x) in merged {
            out.push(a, x);
        }
    }

    fn action_prob_for_range(
        &self,
        public: &PublicState<'_>,
        action: Action,
        hands: &[[Card; 2]],
        out: &mut [f64],
    ) {
        let mut p = ActionProbs::new();
        for (hand, slot) in hands.iter().zip(out.iter_mut()) {
            p.clear();
            self.action_probs(public, *hand, &mut p);
            *slot = p.prob(action);
        }
    }
}

/// What one agent won in one hand, in big blinds: the real chips, or for a hand all in
/// before the river its expected result over the boards to come (sampled before the flop,
/// from the hand's seed, as the arena's all-in equity scoring does).
fn score(state: &State, seat: usize, seed: u64) -> f64 {
    let bb = state.big_blind() as f64;
    let chips = match arena::all_in_equity(state, Some((arena::DEFAULT_MAX_RUNOUTS, seed))) {
        Some(expected) => expected[seat],
        None => state.payouts(&lbr::EvalRanker).expect("the hand is over")[seat] as f64,
    };
    chips / bb
}

/// One hand: `agent` in seat `me`, `opponent` in the other, the button in seat `button`,
/// every draw from `seed` and the decision's number in the hand (so two agents that play
/// alike see the same draws). The agent's result in big blinds.
fn hand(
    agent: &dyn Strategy,
    opponent: &dyn Strategy,
    table: (u32, u32, u32),
    cards: &[Card; 9],
    button: usize,
    me: usize,
    seed: u64,
) -> f64 {
    let (stack, small, big) = table;
    let config = Config::new(&[stack, stack], small, big, 0, button).expect("a valid table");
    let deal = Deal::new(
        &[[cards[0], cards[1]], [cards[2], cards[3]]],
        [cards[4], cards[5], cards[6], cards[7], cards[8]],
    )
    .expect("nine different cards");
    let mut state = State::new(&config, deal).expect("a valid deal");
    let mut probs = ActionProbs::new();
    let mut step = 0u64;
    while !state.is_terminal() {
        let seat = state.current_player().expect("someone acts");
        let public = PublicState::new(&state);
        probs.clear();
        let who: &dyn Strategy = if seat == me { agent } else { opponent };
        who.action_probs(&public, state.hole_cards(seat), &mut probs);
        step += 1;
        let u = (mix(seed ^ (step << 8)) >> 11) as f64 / (1u64 << 53) as f64;
        let a = probs.sample(u).expect("some action");
        state.apply(a).expect("a legal action");
    }
    score(&state, me, mix(seed ^ 0xA11))
}

/// The deal `d` of a match from `seed`: nine cards.
fn deal_cards(seed: u64, d: u64) -> [Card; 9] {
    let mut cards: Vec<Card> = (0..52).collect();
    let mut x = mix(seed ^ mix(d));
    for i in 0..9 {
        x = mix(x.wrapping_add(i as u64 + 1));
        let j = i + (x % (52 - i as u64)) as usize;
        cards.swap(i, j);
    }
    cards[..9].try_into().unwrap()
}

/// Each deal's results: `a`'s and `b`'s, each the sum over the deal's two hands (the agent
/// on the button, then in the big blind; the cards stay with the seats), in big blinds.
pub fn paired_deals(
    a: &(dyn Strategy + Sync),
    b: &(dyn Strategy + Sync),
    opponent: &(dyn Strategy + Sync),
    table: (u32, u32, u32),
    deals: u64,
    seed: u64,
) -> Vec<[f64; 2]> {
    (0..deals)
        .into_par_iter()
        .map(|d| {
            let cards = deal_cards(seed, d);
            let mut out = [0.0; 2];
            for (k, agent) in [a, b].into_iter().enumerate() {
                for button in 0..2 {
                    let s = mix(seed ^ mix(d ^ 0x5EED) ^ (button as u64) << 56);
                    out[k] += hand(agent, opponent, table, &cards, button, 0, s);
                }
            }
            out
        })
        .collect()
}

/// The summary of [`paired_deals`]: each agent's win rate and the difference `a - b`, in
/// bb/100 a hand, with standard errors from one sample a deal (the difference's from the
/// deal-by-deal differences), and how many deals the two played differently.
pub fn summary(deals: &[[f64; 2]]) -> Value {
    let n = deals.len() as f64;
    let stats = |f: &dyn Fn(&[f64; 2]) -> f64| {
        let xs: Vec<f64> = deals.iter().map(f).collect();
        let mean = xs.iter().sum::<f64>() / n;
        let var = if n > 1.0 {
            xs.iter().map(|x| (x - mean).powi(2)).sum::<f64>() / (n - 1.0)
        } else {
            f64::NAN
        };
        // A deal is two hands: bb/100 a hand.
        (mean * 50.0, var.sqrt() * 50.0, var.sqrt() * 50.0 / n.sqrt())
    };
    let (a, a_sd, a_se) = stats(&|d| d[0]);
    let (b, b_sd, b_se) = stats(&|d| d[1]);
    let (diff, sd, se) = stats(&|d| d[0] - d[1]);
    let differ = deals.iter().filter(|d| d[0] != d[1]).count();
    json!({"deals": deals.len(), "hands_each": 2 * deals.len(),
           "a_bb_per_100": a, "a_sd_per_deal": a_sd, "a_se": a_se,
           "b_bb_per_100": b, "b_sd_per_deal": b_sd, "b_se": b_se,
           "a_minus_b": diff, "sd_per_deal": sd, "se": se,
           "z": if se > 0.0 { diff / se } else { 0.0 },
           "deals_played_differently": differ})
}
