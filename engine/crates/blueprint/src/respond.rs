//! BR6, the six-max exploiter of the Phase 8 gate (`docs/research/runs/phase8/README.md`,
//! "Exploiters"): a best response to a table strategy, within the abstract game.
//!
//! One seat is trained by MCCFR while every other seat plays a fixed strategy file: those
//! seats are chance nodes of a one-player game ([`ResponseGame`]), each action drawn with the
//! file's probability for that seat's bucket. Against a fixed opponent, regret matching's
//! average strategy tends to a best response, so how much the trained seat wins is a lower
//! bound on how far the file can be beaten in the abstract game.
//!
//! The seat to train is drawn at the start of every hand (or fixed, [`ResponseGame::seat`]),
//! so one run trains a response for every seat, each in its own information sets. Those are
//! the table game's own (a decision point has one seat to act), so the response is an
//! ordinary strategy file of the same game: it plays wherever the file plays.
//! [`response_value`] measures it in the abstract game, by playing it against the file.

use std::sync::Arc;

use abstract_game::{Bucketer, TableGame, TableState};
use cfr::{Action, Game, InfoKey, Node, Rng};
use rayon::prelude::*;
use serde::Serialize;

use crate::file::{FileGame, GameInfo, Layout, StrategyFile};

/// No seat drawn yet.
const UNDRAWN: u8 = u8::MAX;

/// Whether a response to a shared strategy file trains its seat with exact keys (decision
/// point, not storage group) and reads the fixed seats by [`Layout::node_start`]. Part 4 of
/// `docs/research/runs/s1b/blueprint2/INTERFACES.md` sets it; until then BR6 refuses a shared
/// file rather than train a responder that forgets as the file does (review finding 8).
const EXACT_RESPONDER: bool = false;

fn refuse_shared(layout: &Layout) -> Result<(), String> {
    if layout.is_shared() && !EXACT_RESPONDER {
        return Err(
            "a response to a strategy file with shared storage is not trained yet \
                    (INTERFACES.md part 4)"
                .into(),
        );
    }
    Ok(())
}

/// The table game with every seat but one playing a fixed strategy: a one-player game.
pub struct ResponseGame<B> {
    game: Arc<TableGame<B>>,
    layout: Arc<Layout>,
    /// The fixed strategy: the probabilities of a strategy file for `game`.
    probs: Arc<[u16]>,
    seat: Option<usize>,
}

/// A position of a [`ResponseGame`]: the table position and the seat being trained.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct ResponseState {
    pub table: TableState,
    /// The trained seat, once drawn.
    pub seat: u8,
}

impl<B: Bucketer> ResponseGame<B> {
    /// A response to `file`, a strategy for `game` (checked). Every seat is trained, each
    /// in a share of the hands, unless [`ResponseGame::seat`] fixes one.
    pub fn new(game: Arc<TableGame<B>>, file: &StrategyFile) -> Result<ResponseGame<B>, String> {
        let layout = file.check_game(&*game)?;
        refuse_shared(&layout)?;
        Ok(ResponseGame {
            game,
            layout: Arc::new(layout),
            probs: file.probs.clone().into(),
            seat: None,
        })
    }

    /// Trains `seat` only.
    pub fn seat(mut self, seat: usize) -> ResponseGame<B> {
        assert!(seat < self.game.players(), "no seat {seat} at this table");
        self.seat = Some(seat);
        self
    }

    pub fn table(&self) -> &TableGame<B> {
        &self.game
    }

    /// The file's stored numbers at the decision point `table` is at, for the seat to act.
    fn stored(&self, table: &TableState) -> &[u16] {
        let (node, bucket) = self.place(self.game.info_key(table));
        let start = self.layout.block_start(node, bucket);
        &self.probs[start..start + self.layout.block_actions(node)]
    }

    fn place(&self, key: InfoKey) -> (u32, u64) {
        let nodes = self.layout.len() as u64;
        ((key % nodes) as u32, key / nodes)
    }
}

/// Draws an index with the stored numbers as weights; uniform when they are all 0 (an
/// information set training never reached, played uniformly).
fn draw(stored: &[u16], rng: &mut Rng) -> usize {
    let sum: u32 = stored.iter().map(|&q| q as u32).sum();
    if sum == 0 {
        return rng.below(stored.len());
    }
    let mut x = rng.below(sum as usize) as u32;
    for (i, &q) in stored.iter().enumerate() {
        if x < q as u32 {
            return i;
        }
        x -= q as u32;
    }
    unreachable!("x is below the sum")
}

impl<B: Bucketer> Game for ResponseGame<B> {
    type State = ResponseState;

    fn num_players(&self) -> usize {
        1
    }

    fn root(&self) -> ResponseState {
        ResponseState {
            table: self.game.root(),
            seat: self.seat.map_or(UNDRAWN, |s| s as u8),
        }
    }

    fn node(&self, state: &ResponseState) -> Node {
        if state.seat == UNDRAWN {
            return Node::Chance;
        }
        match self.game.node(&state.table) {
            Node::Player(p) if p == state.seat as usize => Node::Player(0),
            Node::Player(_) => Node::Chance,
            other => other,
        }
    }

    fn chance_outcomes(&self, state: &ResponseState, out: &mut Vec<(Action, f64)>) {
        if state.seat == UNDRAWN {
            let n = self.game.players();
            out.extend((0..n).map(|k| (k as Action, 1.0 / n as f64)));
            return;
        }
        match self.game.node(&state.table) {
            Node::Player(_) => {
                let stored = self.stored(&state.table);
                let sum: u32 = stored.iter().map(|&q| q as u32).sum();
                let n = stored.len();
                for (i, &q) in stored.iter().enumerate() {
                    let p = if sum == 0 {
                        1.0 / n as f64
                    } else {
                        q as f64 / sum as f64
                    };
                    if p > 0.0 {
                        out.push((i as Action, p));
                    }
                }
            }
            _ => self.game.chance_outcomes(&state.table, out),
        }
    }

    fn sample_chance(
        &self,
        state: &ResponseState,
        rng: &mut Rng,
        scratch: &mut Vec<(Action, f64)>,
    ) -> Action {
        if state.seat == UNDRAWN {
            return rng.below(self.game.players()) as Action;
        }
        match self.game.node(&state.table) {
            Node::Player(_) => draw(self.stored(&state.table), rng) as Action,
            _ => self.game.sample_chance(&state.table, rng, scratch),
        }
    }

    fn legal_actions(&self, state: &ResponseState, out: &mut Vec<Action>) {
        self.game.legal_actions(&state.table, out)
    }

    fn apply(&self, state: &mut ResponseState, action: Action) {
        if state.seat == UNDRAWN {
            assert!((action as usize) < self.game.players(), "no such seat");
            state.seat = action as u8;
        } else {
            self.game.apply(&mut state.table, action)
        }
    }

    fn info_key(&self, state: &ResponseState) -> InfoKey {
        self.game.info_key(&state.table)
    }

    fn utility(&self, state: &ResponseState, _player: usize) -> f64 {
        self.game.utility(&state.table, state.seat as usize)
    }

    fn prune_exempt(&self, state: &ResponseState) -> bool {
        self.game.prune_exempt(&state.table)
    }
}

impl<B: Bucketer> FileGame for ResponseGame<B> {
    /// The table game's: a response is a strategy file of the game it responds in.
    fn game_info(&self) -> GameInfo {
        self.game.game_info()
    }
    fn layout(&self) -> Layout {
        (*self.layout).clone()
    }
}

/// What a response wins against the strategy it answers, in the abstract game.
#[derive(Clone, Debug, PartialEq, Serialize)]
pub struct ResponseValue {
    pub hands: u64,
    /// The response's average result a hand, in big blinds per 100 hands, over the seats
    /// (each hand's seat drawn as in training).
    pub bb_per_100: f64,
    pub std_err: f64,
    /// By seat (button 0): bb/100 and its standard error, and the hands played there.
    pub by_seat: Vec<(f64, f64, u64)>,
}

/// Plays `hands` hands of the table game, `response` in one seat (drawn for each hand, or
/// `seat`) and `file` in the others, with the actions drawn from both strategies and the
/// cards dealt by chance, all from `seed`; on every core, the same result on any number.
pub fn response_value<B: Bucketer + Sync + Send>(
    game: &TableGame<B>,
    response: &StrategyFile,
    file: &StrategyFile,
    seat: Option<usize>,
    hands: u64,
    seed: u64,
) -> Result<ResponseValue, String> {
    let layout = file.check_game(game)?;
    refuse_shared(&layout)?;
    response.check_game(game)?;
    let n = game.players();
    let nodes = layout.len() as u64;
    const CHUNK: u64 = 4096;
    let chunks = hands.div_ceil(CHUNK);
    // Per seat: hands, sum, sum of squares.
    let parts: Vec<Vec<(u64, f64, f64)>> = (0..chunks)
        .into_par_iter()
        .map(|c| {
            let mut rng = Rng::new(seed ^ c.wrapping_mul(0x9E37_79B9_7F4A_7C15));
            let mut scratch = Vec::new();
            let mut sums = vec![(0u64, 0.0, 0.0); n];
            for _ in c * CHUNK..((c + 1) * CHUNK).min(hands) {
                let k = seat.unwrap_or_else(|| rng.below(n));
                let mut s = game.root();
                loop {
                    match game.node(&s) {
                        Node::Terminal => break,
                        Node::Chance => {
                            let a = game.sample_chance(&s, &mut rng, &mut scratch);
                            game.apply(&mut s, a);
                        }
                        Node::Player(p) => {
                            let key = game.info_key(&s);
                            let (node, bucket) = ((key % nodes) as u32, key / nodes);
                            let start = layout.block_start(node, bucket);
                            let len = layout.block_actions(node);
                            let probs = if p == k { &response.probs } else { &file.probs };
                            let a = draw(&probs[start..start + len], &mut rng);
                            game.apply(&mut s, a as Action);
                        }
                    }
                }
                let u = game.utility(&s, k);
                let e = &mut sums[k];
                e.0 += 1;
                e.1 += u;
                e.2 += u * u;
            }
            sums
        })
        .collect();
    let mut by = vec![(0u64, 0.0, 0.0); n];
    for part in parts {
        for (b, p) in by.iter_mut().zip(part) {
            b.0 += p.0;
            b.1 += p.1;
            b.2 += p.2;
        }
    }
    let stats = |count: u64, sum: f64, squares: f64| {
        if count < 2 {
            return (0.0, f64::NAN);
        }
        let m = sum / count as f64;
        let var = (squares - count as f64 * m * m) / (count as f64 - 1.0);
        (100.0 * m, 100.0 * (var.max(0.0) / count as f64).sqrt())
    };
    let total = by
        .iter()
        .fold((0u64, 0.0, 0.0), |t, b| (t.0 + b.0, t.1 + b.1, t.2 + b.2));
    let (bb_per_100, std_err) = stats(total.0, total.1, total.2);
    Ok(ResponseValue {
        hands,
        bb_per_100,
        std_err,
        by_seat: by
            .iter()
            .map(|&(c, s, q)| {
                let (m, se) = stats(c, s, q);
                (m, se, c)
            })
            .collect(),
    })
}
