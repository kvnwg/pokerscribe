//! A6 of `docs/research/IDEAS.md`: the paper's all-hands averaging, as an arena scorer.
//!
//! Lisy and Bowling reduce LBR's variance by scoring each hand against every hand the
//! opponent could have held, weighted by how likely its strategy was to play the hand's
//! actions with it, in place of the one it held. At a table that is done one opponent at a
//! time: when LBR6 reaches a showdown (or an all-in run-out), for each opponent `j` still in,
//! LBR6's result is averaged over `j`'s possible hands, with every other card of the deal
//! as it really was (the other players' hands, folded ones included, and the board cards
//! face up). Those hands' weights are exactly the chance of `j`'s hand given everything
//! else: the deal is uniform, `j`'s actions depend only on its own hand and what is public,
//! and nothing else in the hand depends on `j`'s cards. So each average has the expectation
//! of the real result (conditioning), and so does their mean over the opponents in the
//! showdown: **no bias**, with no independence approximation. Hands that end with folds keep
//! their real result.
//!
//! The weights come from the opponent's strategy, so A6 needs the strategy the opponent
//! really plays by (the one LBR6 is given). An all-in run-out is valued as the arena's
//! all-in equity, with the boards shared out among `j`'s hands
//! (`max_runouts / hands`, at least one each), each still an unbiased estimate.

use std::sync::Mutex;

use arena::{all_in_equity_raked, all_in_runout, AllInEquity, HandRecord, Pots, Scorer};
use lbr::{card_mask, combo_cards, PublicState, NUM_COMBOS};
use nlhe::{Card, Config, Deal, EvalRanker, HandRanker, State, MAX_PLAYERS};

use crate::decisions::{self, DecisionRow};
use crate::lines::LineHand;
use crate::player::Shared;

/// One deal's sums for LBR6 (over its replays).
#[derive(Clone, Copy, Debug, Default, PartialEq)]
pub struct DealScore {
    /// Replays played.
    pub hands: u32,
    /// The real chips.
    pub actual: f64,
    /// The arena's main figure: all-in equity (or the real chips without it).
    pub plain: f64,
    /// A6's figure (equal to `plain` when A6 is off).
    pub a6: f64,
    /// Hands A6 averaged over (a showdown with LBR6 in).
    pub averaged: u32,
    /// `plain` and the hands, by the players who saw the flop (index 0: no flop; LBR6
    /// counted, folded or not).
    pub by_players: [f64; MAX_PLAYERS + 1],
    pub hands_by_players: [u32; MAX_PLAYERS + 1],
}

/// The players who saw the flop (0 when the hand ended before it): every seat less those
/// that folded before the flop. A hand all in before the flop saw one.
pub fn players_at_flop(state: &State) -> usize {
    if !state.saw_flop() {
        return 0;
    }
    let folded = state
        .history()
        .iter()
        .filter(|m| m.street == nlhe::Street::Preflop && m.action == nlhe::Action::Fold)
        .count();
    state.num_players() - folded
}

/// The scorer of an LBR6 match: the arena's all-in equity for every seat, A6 in LBR6's seat
/// when it is on (then the arena reports A6 as LBR6's main figure), and every deal's three
/// figures for LBR6 kept for the report.
pub struct Lbr6Scorer {
    plain: Option<AllInEquity>,
    a6: Option<A6>,
    lbr_agent: usize,
    /// The match's first deal (`arena::MatchConfig::first_deal`): `deals[k]` is deal
    /// `first_deal + k`.
    first_deal: u64,
    deals: Mutex<Vec<DealScore>>,
    /// Every deal's hands for the breakdown by line, when asked for ([`Lbr6Scorer::with_lines`]).
    lines: Option<Mutex<Vec<Vec<LineHand>>>>,
    /// Every deal's local decisions of LBR6's, when asked for
    /// ([`Lbr6Scorer::with_decisions`]).
    decisions: Option<Mutex<Vec<Vec<DecisionRow>>>>,
}

/// What A6 needs: the opponents' strategies by place clockwise from LBR6, and the boards an
/// all-in run-out is averaged over.
pub struct A6 {
    pub opponents: Vec<Shared>,
    pub max_runouts: Option<u32>,
}

impl Lbr6Scorer {
    /// `plain`: the arena's all-in equity (`None`: real chips). `lbr_agent`: LBR6's index
    /// among the match's agents. `deals`: the match's deals.
    pub fn new(
        plain: Option<AllInEquity>,
        a6: Option<A6>,
        lbr_agent: usize,
        deals: u64,
    ) -> Lbr6Scorer {
        Lbr6Scorer {
            plain,
            a6,
            lbr_agent,
            first_deal: 0,
            deals: Mutex::new(vec![DealScore::default(); deals as usize]),
            lines: None,
            decisions: None,
        }
    }

    /// Also keeps each of LBR6's local decisions with what it realized
    /// (`crate::decisions`; the LBR6 player must keep them too,
    /// `crate::Lbr6Setup::with_decision_rows`).
    pub fn with_decisions(mut self) -> Lbr6Scorer {
        let deals = self.deals.lock().expect("not poisoned").len();
        self.decisions = Some(Mutex::new(vec![Vec::new(); deals]));
        self
    }

    /// Every local decision, in deal order, each deal's by replay and then by move (empty
    /// unless [`Lbr6Scorer::with_decisions`]).
    pub fn decision_rows(&self) -> Vec<DecisionRow> {
        match &self.decisions {
            Some(rows) => {
                let mut all = rows.lock().expect("not poisoned").clone();
                for d in &mut all {
                    d.sort_by_key(|r| (r.replay, r.decision.index));
                }
                all.into_iter().flatten().collect()
            }
            None => Vec::new(),
        }
    }

    /// Also keeps every hand of LBR6's for the breakdown by line (`crate::lines`).
    pub fn with_lines(mut self) -> Lbr6Scorer {
        let deals = self.deals.lock().expect("not poisoned").len();
        self.lines = Some(Mutex::new(vec![Vec::new(); deals]));
        self
    }

    /// Every deal's hands for the breakdown by line, in deal order, each deal's in replay
    /// order (empty unless [`Lbr6Scorer::with_lines`]).
    pub fn line_hands(&self) -> Vec<Vec<LineHand>> {
        match &self.lines {
            Some(lines) => {
                let mut all = lines.lock().expect("not poisoned").clone();
                for d in &mut all {
                    d.sort_by_key(|h| h.replay);
                }
                all
            }
            None => Vec::new(),
        }
    }

    /// The scorer of a shard that starts at deal `first` (`arena::MatchConfig::first_deal`).
    pub fn with_first_deal(mut self, first: u64) -> Lbr6Scorer {
        self.first_deal = first;
        self
    }

    /// Every deal's figures, in deal order.
    pub fn deals(&self) -> Vec<DealScore> {
        self.deals.lock().expect("not poisoned").clone()
    }
}

impl Scorer for Lbr6Scorer {
    fn name(&self) -> String {
        let plain = self.plain.map_or("actual chips".to_string(), |p| p.name());
        if self.a6.is_some() {
            format!("{plain}; LBR6 by A6 (all-hands averaging)")
        } else {
            plain
        }
    }

    fn score(&self, hand: &HandRecord<'_>, scores: &mut [f64]) {
        let actual_all: Vec<f64> = scores.to_vec();
        if let Some(plain) = &self.plain {
            plain.score(hand, scores);
        }
        let Some(me) = hand.agents.iter().position(|&a| a == self.lbr_agent) else {
            return;
        };
        let plain = scores[me];
        let (a6, averaged) = match &self.a6 {
            Some(a6) => match a6.value(hand, me) {
                Some(v) => (v, true),
                None => (plain, false),
            },
            None => (plain, false),
        };
        scores[me] = a6;
        let mut deals = self.deals.lock().expect("not poisoned");
        let d = &mut deals[(hand.deal - self.first_deal) as usize];
        d.hands += 1;
        d.actual += actual_all[me];
        d.plain += plain;
        d.a6 += a6;
        d.averaged += averaged as u32;
        let k = players_at_flop(hand.state);
        d.by_players[k] += plain;
        d.hands_by_players[k] += 1;
        drop(deals);
        if let Some(lines) = &self.lines {
            let h = LineHand::of(hand.deal, hand.replay, hand.state, me, plain, a6);
            lines.lock().expect("not poisoned")[(hand.deal - self.first_deal) as usize].push(h);
        }
        if let Some(rows) = &self.decisions {
            let made: Vec<DecisionRow> = decisions::take()
                .into_iter()
                .map(|d| {
                    DecisionRow::of(
                        hand.deal,
                        hand.replay,
                        hand.state,
                        me,
                        d,
                        actual_all[me],
                        plain,
                    )
                })
                .collect();
            rows.lock().expect("not poisoned")[(hand.deal - self.first_deal) as usize].extend(made);
        }
    }
}

impl A6 {
    /// LBR6's averaged result in `me` for a finished hand, or `None` when the hand didn't
    /// end in a showdown with LBR6 in (or no opponent's hand could be averaged).
    pub fn value(&self, hand: &HandRecord<'_>, me: usize) -> Option<f64> {
        let state = hand.state;
        let n = state.num_players();
        if state.is_folded(me) || state.active_mask().count_ones() < 2 {
            return None;
        }
        let known = all_in_runout(state).unwrap_or(5);
        let deal = state.deal();
        let config = Config::new(
            state.starting_stacks(),
            state.small_blind(),
            state.big_blind(),
            state.ante(),
            state.button(),
        )
        .expect("the hand's table");
        let mut total = 0.0;
        let mut count = 0;
        for j in 0..n {
            if j == me || state.is_folded(j) {
                continue;
            }
            let place = (j + n - me - 1) % n;
            let strategy = if self.opponents.len() == 1 {
                &self.opponents[0]
            } else {
                &self.opponents[place]
            };
            // Every card but j's that the hand fixes.
            let mut fixed = card_mask(&deal.board[..known]);
            for s in 0..n {
                if s != j {
                    fixed |= card_mask(&deal.hole[s]);
                }
            }
            let mut hands: Vec<[Card; 2]> = Vec::with_capacity(NUM_COMBOS);
            for k in 0..NUM_COMBOS {
                let h = combo_cards(k);
                if card_mask(&h) & fixed == 0 {
                    hands.push(h);
                }
            }
            let mut weights = vec![1.0; hands.len()];
            let mut probs = vec![0.0; hands.len()];
            let mut replay = State::new(&config, *deal).expect("the hand's deal");
            for m in state.history() {
                if m.seat as usize == j {
                    strategy.action_prob_for_range(
                        &PublicState::new(&replay),
                        m.action,
                        &hands,
                        &mut probs,
                    );
                    for (w, p) in weights.iter_mut().zip(&probs) {
                        *w *= p;
                    }
                }
                replay.apply(m.action).expect("the history is legal");
            }
            let sum: f64 = weights.iter().sum();
            if sum <= 0.0 {
                continue;
            }
            let support = weights.iter().filter(|&&w| w > 0.0).count().max(1) as u32;
            let mut value = 0.0;
            if known == 5 {
                let pots = Pots::of_raked(state, &hand.rake);
                let mut ranks = [0u32; MAX_PLAYERS];
                let b = &deal.board;
                for s in 0..n {
                    if s != j && !state.is_folded(s) {
                        let [x, y] = deal.hole[s];
                        ranks[s] = EvalRanker.rank7(&[x, y, b[0], b[1], b[2], b[3], b[4]]);
                    }
                }
                let committed = state.committed()[me] as f64;
                for (h, &w) in hands.iter().zip(&weights) {
                    if w <= 0.0 {
                        continue;
                    }
                    ranks[j] = EvalRanker.rank7(&[h[0], h[1], b[0], b[1], b[2], b[3], b[4]]);
                    value += w * (pots.winnings(&ranks)[me] as f64 - committed);
                }
            } else {
                let boards = self.max_runouts.map(|k| (k / support).max(1));
                for (k, (h, &w)) in hands.iter().zip(&weights).enumerate() {
                    if w <= 0.0 {
                        continue;
                    }
                    let mut hole: Vec<[Card; 2]> = deal.hole[..n].to_vec();
                    hole[j] = *h;
                    let used = fixed | card_mask(h);
                    // The board past the cards face up never matters to the run-out's
                    // equity; fill it with cards nobody holds.
                    let mut board = deal.board;
                    let mut spare = (0..52u8).filter(|&c| used & (1u64 << c) == 0);
                    for slot in board.iter_mut().skip(known) {
                        *slot = spare.next().expect("cards to spare");
                    }
                    let swapped = Deal::new(&hole, board).expect("distinct cards");
                    let mut s = State::new(&config, swapped).expect("a valid deal");
                    for m in state.history() {
                        s.apply(m.action).expect("the history is legal");
                    }
                    let sample =
                        boards.map(|b| (b, arena::mix(hand.seed, (j * NUM_COMBOS + k) as u64)));
                    let eq = all_in_equity_raked(&s, sample, &hand.rake).expect("a run-out");
                    value += w * eq[me];
                }
            }
            total += value / sum;
            count += 1;
        }
        (count > 0).then(|| total / count as f64)
    }
}
