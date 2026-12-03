//! Any arena agent as a strategy LBR6 can read, through the agent interface alone.
//!
//! LBR6 needs an opponent's answer for every hand of its range. An arena [`Player`] gives it
//! the way the arena already provides for range tracking ([`View::imagine`]): the public
//! situation is rebuilt with the hand in question in the player's seat (every other card
//! made up, the board as it is face up), and the player is asked
//!
//! 1. [`Player::chances_at`], the chances it would play with there, when it can say (the
//!    arena's `mixed` bots can); otherwise
//! 2. [`Player::act`] on that view with seed 0, taken as a pure strategy: exact for a player
//!    whose action depends only on the view (the arena's `tag` bots, B0), one draw of its
//!    choices for one that randomizes without saying how.
//!
//! An answer that is not legal is replaced as the arena replaces it (check, or fold when a
//! check is not allowed). The agent is seated in LBR6's matches through this same strategy
//! (`strategy_agent`), so the opponent LBR6 reads is the one it plays.
//!
//! The cost is one call of the agent per hand of the range per question: cheap for the
//! arena's bots, up to 1,326 times B0's 22 to 70 ms for each of B0's ranges (README.md,
//! "Any agent").

use std::sync::atomic::{AtomicU64, Ordering};
use std::sync::Mutex;

use arena::{Agent, Player, View};
use lbr::{card_mask, ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, Config, Deal, State, MAX_PLAYERS};

/// An arena agent read as a strategy (module docs).
pub struct AgentStrategy {
    agent: Agent,
    /// Players made for the questions, reused (questions come from many threads).
    pool: Mutex<Vec<Box<dyn Player>>>,
    /// Questions answered by `chances_at`, and by `act` as a pure strategy.
    pub by_chances: AtomicU64,
    pub by_act: AtomicU64,
}

impl AgentStrategy {
    pub fn new(agent: Agent) -> AgentStrategy {
        AgentStrategy {
            agent,
            pool: Mutex::new(Vec::new()),
            by_chances: AtomicU64::new(0),
            by_act: AtomicU64::new(0),
        }
    }

    pub fn name(&self) -> &str {
        self.agent.name()
    }

    fn answer(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        out.clear();
        let seat = public.current_player().expect("someone is to act");
        let state = imagined(public, seat, hole);
        let view = View::new(&state, seat, 0);
        let mut player = self
            .pool
            .lock()
            .expect("not poisoned")
            .pop()
            .unwrap_or_else(|| self.agent.player());
        let mut chances = Vec::new();
        if player.chances_at(&view, &mut chances) && chances.iter().any(|c| c.1 > 0.0) {
            self.by_chances.fetch_add(1, Ordering::Relaxed);
            for (action, weight) in chances {
                if weight > 0.0 {
                    out.push(legal_or_replaced(&state, action), weight);
                }
            }
            let total = out.total();
            let merged: Vec<(Action, f64)> = out.as_slice().to_vec();
            out.clear();
            for (i, &(a, _)) in merged.iter().enumerate() {
                if merged[..i].iter().any(|m| m.0 == a) {
                    continue;
                }
                let p: f64 = merged.iter().filter(|m| m.0 == a).map(|m| m.1).sum();
                out.push(a, p / total);
            }
        } else {
            self.by_act.fetch_add(1, Ordering::Relaxed);
            let action = player.act(&view);
            out.push(legal_or_replaced(&state, action), 1.0);
        }
        self.pool.lock().expect("not poisoned").push(player);
    }
}

impl Strategy for AgentStrategy {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        self.answer(public, hole, out);
    }
}

/// The action, or the arena's replacement when it is not legal: check, or fold.
fn legal_or_replaced(state: &State, action: Action) -> Action {
    if state.clone().apply(action).is_ok() {
        action
    } else if state.legal_actions().check {
        Action::Check
    } else {
        Action::Fold
    }
}

/// The public situation of `public` with `hole` in `seat`: the board cards face up as they
/// are, every other card the lowest ones not in sight.
pub fn imagined(public: &PublicState<'_>, seat: usize, hole: [Card; 2]) -> State {
    let n = public.num_players();
    let board = public.board();
    let used = card_mask(&hole) | card_mask(board);
    let mut spare = (0..52 as Card).filter(move |&c| used & (1u64 << c) == 0);
    let mut holes = [[0 as Card; 2]; MAX_PLAYERS];
    for (s, pair) in holes.iter_mut().enumerate().take(n) {
        *pair = if s == seat {
            hole
        } else {
            [spare.next().unwrap(), spare.next().unwrap()]
        };
    }
    let mut full = [0 as Card; 5];
    for (k, slot) in full.iter_mut().enumerate() {
        *slot = match board.get(k) {
            Some(&c) => c,
            None => spare.next().unwrap(),
        };
    }
    let config = Config::new(
        public.starting_stacks(),
        public.small_blind(),
        public.big_blind(),
        public.ante(),
        public.button(),
    )
    .expect("the public state's table");
    let mut state = State::new(
        &config,
        Deal::new(&holes[..n], full).expect("distinct cards"),
    )
    .expect("a valid deal");
    for m in public.history() {
        state.apply(m.action).expect("the public history is legal");
    }
    state
}
