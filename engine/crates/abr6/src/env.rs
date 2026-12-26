//! The table ABR6 trains at: a batch of No-Limit Hold'em hands played in lockstep, the learner
//! in one seat and the frozen target in every other.
//!
//! Each [`TableEnv::reset`] starts one hand in every game. Game `e`'s learner sits at seat
//! `(e + resets) % players` (the button is seat 0), so over the batches it plays every seat
//! equally. Cards come from the environment's own generator (`cfr::Rng`, seeded; its state is
//! saved with a checkpoint), which also draws the target's actions, one uniform number a
//! decision: the same seed gives the same hands and the same answers, bit for bit. Only the
//! learner's decisions leave the environment ([`TableEnv::observe`], [`TableEnv::step`]); the
//! target's are played inside it. A hand's reward is the learner's real chips won or lost.

use lbr::{ActionProbs, PublicState};
use nlhe::{Action, Card, Chips, Config, Deal, EvalRanker, State, MAX_PLAYERS};

use crate::features::{encode, TENSOR_LEN};
use crate::grid::Grid;
use crate::target::SharedTarget;

/// The small and big blinds, in chips (the project's 50/100).
pub const SMALL_BLIND: Chips = 50;
pub const BIG_BLIND: Chips = 100;

struct Game {
    state: State,
    me: usize,
    done: bool,
}

/// A hand that ended: the game's index and the learner's payoff in chips.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Ended {
    pub game: usize,
    pub payoff: f64,
}

/// The batch of tables.
pub struct TableEnv {
    target: SharedTarget,
    grid: Grid,
    config: Config,
    players: usize,
    rng: cfr::Rng,
    resets: u64,
    games: Vec<Game>,
    /// Games waiting for the learner, in index order, with the actions of their columns.
    waiting: Vec<(usize, Vec<Option<Action>>)>,
    probs: ActionProbs,
    illegal_target: u64,
}

impl TableEnv {
    /// `episodes` tables of `players` (2 to 6), every stack `stack_bb` big blinds, against
    /// `target`, the learner choosing among `grid`'s columns.
    pub fn new(
        target: SharedTarget,
        grid: Grid,
        players: usize,
        stack_bb: u32,
        episodes: usize,
        seed: u64,
    ) -> Result<TableEnv, String> {
        if !(2..=MAX_PLAYERS).contains(&players) {
            return Err(format!("{players} players: 2 to {MAX_PLAYERS}"));
        }
        if episodes == 0 {
            return Err("episodes: at least 1".into());
        }
        let stack = Chips::from(stack_bb) * BIG_BLIND;
        let config = Config::new(&vec![stack; players], SMALL_BLIND, BIG_BLIND, 0, 0)
            .map_err(|e| e.to_string())?;
        // A placeholder hand until the first reset.
        let hole: Vec<[Card; 2]> = (0..players)
            .map(|s| [2 * s as Card, 2 * s as Card + 1])
            .collect();
        let deal = Deal::new(&hole, [51, 50, 49, 48, 47]).map_err(|e| format!("{e:?}"))?;
        let blank = State::new(&config, deal).map_err(|e| format!("{e:?}"))?;
        let games = (0..episodes)
            .map(|_| Game {
                state: blank.clone(),
                me: 0,
                done: true,
            })
            .collect();
        Ok(TableEnv {
            target,
            grid,
            config,
            players,
            rng: cfr::Rng::new(seed),
            resets: 0,
            games,
            waiting: Vec::new(),
            probs: ActionProbs::new(),
            illegal_target: 0,
        })
    }

    pub fn players(&self) -> usize {
        self.players
    }

    pub fn episodes(&self) -> usize {
        self.games.len()
    }

    pub fn grid(&self) -> &Grid {
        &self.grid
    }

    pub fn starting_stack(&self) -> Chips {
        self.config.stacks()[0]
    }

    /// The target's actions that were not legal (each replaced by check, or fold facing a
    /// bet); 0 for a sound strategy.
    pub fn illegal_target(&self) -> u64 {
        self.illegal_target
    }

    /// Games waiting for the learner.
    pub fn num_waiting(&self) -> usize {
        self.waiting.len()
    }

    /// The generator's state and the resets so far, to save with a checkpoint.
    pub fn rng_state(&self) -> ([u64; 4], u64) {
        (self.rng.state(), self.resets)
    }

    pub fn set_rng_state(&mut self, state: [u64; 4], resets: u64) -> Result<(), String> {
        if state == [0; 4] {
            return Err("an all-zero state is not one".into());
        }
        self.rng = cfr::Rng::from_state(state);
        self.resets = resets;
        Ok(())
    }

    fn deal(&mut self) -> Deal {
        let n = self.players;
        let mut deck: [Card; 52] = std::array::from_fn(|c| c as Card);
        let need = 2 * n + 5;
        for k in 0..need {
            let j = k + self.rng.below(52 - k);
            deck.swap(k, j);
        }
        let hole: Vec<[Card; 2]> = (0..n).map(|s| [deck[2 * s], deck[2 * s + 1]]).collect();
        let board = [
            deck[2 * n],
            deck[2 * n + 1],
            deck[2 * n + 2],
            deck[2 * n + 3],
            deck[2 * n + 4],
        ];
        Deal::new(&hole, board).expect("distinct cards")
    }

    /// Starts a new hand in every game and plays the target until each is the learner's turn
    /// or over. Returns the hands that ended without a decision of the learner's.
    pub fn reset(&mut self) -> Vec<Ended> {
        let n = self.players;
        for e in 0..self.games.len() {
            let deal = self.deal();
            let state = State::new(&self.config, deal).expect("a valid deal");
            let me = ((e as u64 + self.resets) % n as u64) as usize;
            self.games[e] = Game {
                state,
                me,
                done: false,
            };
        }
        self.resets += 1;
        let mut ended = Vec::new();
        for e in 0..self.games.len() {
            self.settle(e, &mut ended);
        }
        self.collect_waiting();
        ended
    }

    /// Plays the target in game `e` until the learner is to act or the hand is over.
    fn settle(&mut self, e: usize, ended: &mut Vec<Ended>) {
        loop {
            let g = &mut self.games[e];
            if g.done {
                return;
            }
            if g.state.is_terminal() {
                g.done = true;
                let pay = g.state.payouts(&EvalRanker).expect("the hand is over")[g.me];
                ended.push(Ended {
                    game: e,
                    payoff: pay as f64,
                });
                return;
            }
            let seat = g.state.current_player().expect("someone is to act");
            if seat == g.me {
                return;
            }
            let hole = g.state.hole_cards(seat);
            self.probs.clear();
            self.target
                .action_probs(&PublicState::new(&g.state), hole, &mut self.probs);
            let u = self.rng.next_f64();
            let legal = g.state.legal_actions();
            let fallback = if legal.check {
                Action::Check
            } else {
                Action::Fold
            };
            let mut action = self.probs.sample(u).unwrap_or(fallback);
            if !legal.allows(action) {
                self.illegal_target += 1;
                action = fallback;
            }
            g.state.apply(action).expect("a legal action");
        }
    }

    fn collect_waiting(&mut self) {
        self.waiting.clear();
        for e in 0..self.games.len() {
            let g = &self.games[e];
            if !g.done {
                let mut opts = Vec::new();
                self.grid.options(&g.state, &*self.target, &mut opts);
                self.waiting.push((e, opts));
            }
        }
    }

    /// The waiting games, in index order: their indices, their features (`TENSOR_LEN` a game)
    /// and their legal columns (`columns` a game).
    pub fn observe(&self, games: &mut Vec<u32>, tensors: &mut Vec<f32>, masks: &mut Vec<u8>) {
        let width = self.grid.columns();
        games.clear();
        tensors.clear();
        masks.clear();
        tensors.resize(self.waiting.len() * TENSOR_LEN, 0.0);
        masks.reserve(self.waiting.len() * width);
        for (k, (e, opts)) in self.waiting.iter().enumerate() {
            let g = &self.games[*e];
            games.push(*e as u32);
            encode(
                &PublicState::new(&g.state),
                g.me,
                g.state.hole_cards(g.me),
                &mut tensors[k * TENSOR_LEN..(k + 1) * TENSOR_LEN],
            );
            masks.extend(opts.iter().map(|o| u8::from(o.is_some())));
        }
    }

    /// The real action of each column at each waiting game, in order.
    pub fn options(&self) -> impl Iterator<Item = (usize, &[Option<Action>])> {
        self.waiting.iter().map(|(e, o)| (*e, o.as_slice()))
    }

    /// The hand of each waiting game, in order, every card in it: for tests and measurements, never for the learner.
    pub fn waiting_states(&self) -> impl Iterator<Item = &State> {
        self.waiting.iter().map(|(e, _)| &self.games[*e].state)
    }

    /// One column for each waiting game, in order. Plays them, then the target until each
    /// game is the learner's turn again or over. Returns the hands that ended.
    pub fn step(&mut self, actions: &[u32]) -> Result<Vec<Ended>, String> {
        if actions.len() != self.waiting.len() {
            return Err(format!(
                "{} actions for {} waiting games",
                actions.len(),
                self.waiting.len()
            ));
        }
        let mut chosen = Vec::with_capacity(self.waiting.len());
        for ((e, opts), &a) in self.waiting.iter().zip(actions) {
            match opts.get(a as usize).copied().flatten() {
                Some(action) => chosen.push((*e, action)),
                None => return Err(format!("game {e}: column {a} is not legal")),
            }
        }
        self.waiting.clear();
        let mut ended = Vec::new();
        for (e, action) in chosen {
            self.games[e]
                .state
                .apply(action)
                .map_err(|err| format!("game {e}: {err:?}"))?;
            self.settle(e, &mut ended);
        }
        self.collect_waiting();
        Ok(ended)
    }
}
