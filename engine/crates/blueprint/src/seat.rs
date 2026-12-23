//! A strategy seated in the arena, for the matches the `blueprint` binary plays between
//! strategy files (`blueprint table-match`: Phase 8's calibration and gate, on a rented
//! machine that has the binary and no Python).
//!
//! It plays as the bindings' `answering_strategy_agent` (engine/crates/search/src/agents.rs),
//! which seats `blueprint:<file>` from Python: at each decision the strategy is asked for its
//! action probabilities at what the seat sees ([`visible_state`]), the action is drawn from
//! them with [`View::pick`] (so a seed repeats a match exactly), the probabilities are
//! reported for AIVAT ([`Player::probabilities`]), and so are its answers at any other
//! situation ([`Player::chances_at`]), by which AIVAT values the other seats' actions. The
//! search crate (`search::agents`, and `search::play` heads-up) keeps its own copies, unchanged.

use std::sync::Arc;

use arena::{Agent, Player, View};
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, Deal, State, MAX_PLAYERS};

/// `strategy` seated in the arena as `name`, answering AIVAT at any situation. Only for a
/// strategy that is cheap to ask and depends on nothing but the situation and its own cards,
/// as a blueprint does. Every seat and thread shares the one `strategy`.
pub fn answering_agent<S>(name: &str, strategy: Arc<S>) -> Agent
where
    S: Strategy + Send + Sync + 'static,
{
    Agent::new(name, move || {
        Box::new(Seated {
            strategy: Arc::clone(&strategy),
            probs: ActionProbs::new(),
            weights: Vec::new(),
        })
    })
}

struct Seated<S> {
    strategy: Arc<S>,
    probs: ActionProbs,
    weights: Vec<f64>,
}

impl<S: Strategy + Send + Sync> Player for Seated<S> {
    fn act(&mut self, view: &View<'_>) -> Action {
        let state = visible_state(view);
        self.probs.clear();
        self.strategy
            .action_probs(&PublicState::new(&state), view.hole(), &mut self.probs);
        self.weights.clear();
        self.weights
            .extend(self.probs.as_slice().iter().map(|&(_, p)| p.max(0.0)));
        if self.weights.iter().sum::<f64>() <= 0.0 {
            // An empty distribution breaks the Strategy contract: hand back an action that
            // is never legal, so the arena counts it (as an illegal action) and replaces it.
            return Action::RaiseTo(0);
        }
        self.probs.as_slice()[view.pick(&self.weights)].0
    }

    /// The probabilities the action was drawn from, for AIVAT.
    fn probabilities(&self) -> Option<&[(Action, f64)]> {
        Some(self.probs.as_slice())
    }

    /// What the strategy plays at any view: AIVAT values an action by these answers.
    fn chances_at(&self, view: &View<'_>, out: &mut Vec<(Action, f64)>) -> bool {
        let state = visible_state(view);
        let mut probs = ActionProbs::new();
        self.strategy
            .action_probs(&PublicState::new(&state), view.hole(), &mut probs);
        out.extend_from_slice(probs.as_slice());
        true
    }
}

/// What `view` shows, as an nlhe [`State`]: the same table, the same betting and the same
/// board cards face up, this seat's own cards, and at a showdown the cards turned up
/// ([`View::shown`]). Every other card (the other seats' hole cards, the board still to
/// come) is made up: the lowest cards not in sight. A [`PublicState`] of it is all a
/// [`Strategy`] sees.
pub fn visible_state(view: &View<'_>) -> State {
    let n = view.num_players();
    let shown: Vec<Option<[Card; 2]>> = (0..n).map(|seat| view.shown(seat)).collect();
    let mut used = 0u64;
    for &c in shown.iter().flatten().flatten().chain(view.board()) {
        used |= 1 << c;
    }
    let mut spare = (0..52 as Card).filter(move |&c| used & (1 << c) == 0);
    let mut hole = [[0 as Card; 2]; MAX_PLAYERS];
    for (pair, seen) in hole.iter_mut().zip(&shown) {
        *pair = match seen {
            Some(cards) => *cards,
            None => [spare.next().unwrap(), spare.next().unwrap()],
        };
    }
    let mut board = [0 as Card; 5];
    for (k, slot) in board.iter_mut().enumerate() {
        *slot = match view.board().get(k) {
            Some(&c) => c,
            None => spare.next().unwrap(),
        };
    }
    let deal = Deal::new(&hole[..n], board).expect("distinct cards");
    let mut state = State::new(&view.config(), deal).expect("a valid deal");
    for m in view.history() {
        state.apply(m.action).expect("the history was legal");
    }
    state
}
