//! LBR6 seated in the arena, and strategies seated next to it.
//!
//! [`Lbr6Setup::agent`] is an arena [`Agent`]: one LBR6 player per seat and thread. It sees
//! only what its seat's [`View`] shows (its own cards and everything public) and, as LBR is
//! defined, the opponents' strategies. Before each decision it reads the moves made since its
//! last one and updates the ranges of the players who made them.
//!
//! The opponents are given by place, clockwise from LBR6: `opponents[0]` sits on LBR6's left.
//! The arena rotates the whole lineup, so that order holds in every replay of a deal. One
//! strategy stands for every place.

use std::sync::atomic::{AtomicI64, AtomicU64, Ordering};
use std::sync::Arc;
use std::time::Instant;

use arena::{Agent, Player, View};
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, Deal, State, MAX_PLAYERS};
use serde::Serialize;

use crate::config::{Lbr6Config, StreetPolicy};
use crate::player::{Lbr6, Shared};

/// Counters shared by every LBR6 player of a match.
#[derive(Debug, Default)]
pub struct Stats {
    /// Decisions by street.
    pub decisions: [AtomicU64; 4],
    /// Local decisions by street.
    pub local: [AtomicU64; 4],
    /// Local decisions by opponents still in (index 1 to 5).
    pub by_opponents: [AtomicU64; MAX_PLAYERS],
    /// Local decisions that folded, checked or called, and bet or raised.
    pub folds: AtomicU64,
    pub passive: AtomicU64,
    pub raises: AtomicU64,
    /// Questions asked of the strategies for the options.
    pub questions: AtomicU64,
    /// Opponent actions no hand of the range explained (the range was kept).
    pub unexplained: AtomicU64,
    /// Nanoseconds spent in local decisions, all and by opponents still in.
    pub nanos: AtomicU64,
    pub nanos_by_opponents: [AtomicU64; MAX_PLAYERS],
    /// The values LBR6 gave the actions it took at its local decisions (fold 0), summed,
    /// in thousandths of a chip: what it expected to win from them.
    pub chosen_value_milli: AtomicI64,
}

/// [`Stats`] as numbers.
#[derive(Clone, Debug, Default, PartialEq, Serialize)]
pub struct StatsSummary {
    pub decisions: [u64; 4],
    pub local: [u64; 4],
    pub by_opponents: [u64; MAX_PLAYERS],
    pub folds: u64,
    pub passive: u64,
    pub raises: u64,
    pub questions: u64,
    pub unexplained: u64,
    pub local_seconds: f64,
    /// Mean milliseconds of a local decision by opponents still in (0 where none).
    pub local_ms_by_opponents: [f64; MAX_PLAYERS],
    /// The sum of the values of the actions LBR6 took at its local decisions, in chips.
    pub chosen_value: f64,
}

impl Stats {
    pub fn summary(&self) -> StatsSummary {
        let get = |a: &AtomicU64| a.load(Ordering::Relaxed);
        StatsSummary {
            decisions: std::array::from_fn(|i| get(&self.decisions[i])),
            local: std::array::from_fn(|i| get(&self.local[i])),
            by_opponents: std::array::from_fn(|i| get(&self.by_opponents[i])),
            folds: get(&self.folds),
            passive: get(&self.passive),
            raises: get(&self.raises),
            questions: get(&self.questions),
            unexplained: get(&self.unexplained),
            local_seconds: get(&self.nanos) as f64 * 1e-9,
            local_ms_by_opponents: std::array::from_fn(|i| {
                let k = get(&self.by_opponents[i]);
                if k == 0 {
                    0.0
                } else {
                    get(&self.nanos_by_opponents[i]) as f64 * 1e-6 / k as f64
                }
            }),
            chosen_value: self.chosen_value_milli.load(Ordering::Relaxed) as f64 * 1e-3,
        }
    }
}

/// Everything an LBR6 player needs: its settings, the opponents' strategies by place, the
/// strategy it plays on the streets set to `Play`, and the match's counters.
#[derive(Clone)]
pub struct Lbr6Setup {
    pub config: Arc<Lbr6Config>,
    pub opponents: Vec<Shared>,
    pub play: Option<Shared>,
    pub stats: Arc<Stats>,
}

impl Lbr6Setup {
    /// LBR6 with `config` against `opponents` (by place clockwise from LBR6; one entry
    /// stands for every place). `play` is required when a street is set to `Play`.
    pub fn new(config: Lbr6Config, opponents: Vec<Shared>, play: Option<Shared>) -> Lbr6Setup {
        assert!(!opponents.is_empty(), "at least one opponent strategy");
        assert!(
            !config.plays() || play.is_some(),
            "a street is set to Play: give LBR6 a strategy to play there"
        );
        Lbr6Setup {
            config: Arc::new(config),
            opponents,
            play,
            stats: Arc::new(Stats::default()),
        }
    }

    /// The strategy of each seat for LBR6 at `me` at a table of `n` (`None` at `me`).
    pub fn strategies(&self, me: usize, n: usize) -> Vec<Option<Shared>> {
        (0..n)
            .map(|s| {
                if s == me {
                    None
                } else {
                    let place = (s + n - me - 1) % n;
                    let k = if self.opponents.len() == 1 { 0 } else { place };
                    Some(Arc::clone(self.opponents.get(k).unwrap_or_else(|| {
                        panic!("no opponent strategy for place {place}")
                    })))
                }
            })
            .collect()
    }

    /// The arena agent.
    pub fn agent(&self, name: &str) -> Agent {
        let setup = self.clone();
        Agent::new(name, move || {
            Box::new(Lbr6Player {
                setup: setup.clone(),
                core: None,
                seen: 0,
            })
        })
    }
}

/// One seat of LBR6 in the arena.
pub struct Lbr6Player {
    setup: Lbr6Setup,
    core: Option<Lbr6>,
    /// Moves of the history already read.
    seen: usize,
}

impl Lbr6Player {
    fn start(&mut self, view: &View<'_>) {
        let me = view.seat();
        let core = Lbr6::new(
            Arc::clone(&self.setup.config),
            self.setup.strategies(me, view.num_players()),
            me,
            view.hole(),
            view.seed(),
        )
        .with_rake(view.rake());
        self.core = Some(core);
        self.seen = 0;
    }
}

impl Player for Lbr6Player {
    fn begin_hand(&mut self, view: &View<'_>) {
        self.start(view);
    }

    fn end_hand(&mut self, _view: &View<'_>) {
        if let Some(core) = &self.core {
            self.setup
                .stats
                .unexplained
                .fetch_add(core.unexplained(), Ordering::Relaxed);
        }
        self.core = None;
    }

    fn act(&mut self, view: &View<'_>) -> Action {
        if self.core.is_none() {
            self.start(view);
        }
        let state = visible_state(view);
        let me = view.seat();
        let core = self.core.as_mut().expect("started");
        // Read the moves since the last decision, each at the state before it.
        let mut replay = State::new(&view.config(), *state.deal()).expect("a valid deal");
        for (i, m) in view.history().iter().enumerate() {
            if i >= self.seen && m.seat as usize != me {
                core.observe(&replay, m.action);
            }
            replay.apply(m.action).expect("the history was legal");
        }
        self.seen = view.history().len();

        let stats = &self.setup.stats;
        let street = view.street().index();
        stats.decisions[street].fetch_add(1, Ordering::Relaxed);
        match &self.setup.config.streets[street] {
            StreetPolicy::Play => {
                let play = self.setup.play.as_ref().expect("a strategy to play");
                let mut probs = ActionProbs::new();
                play.action_probs(&PublicState::new(&state), view.hole(), &mut probs);
                let weights: Vec<f64> = probs.as_slice().iter().map(|&(_, p)| p.max(0.0)).collect();
                if weights.iter().sum::<f64>() <= 0.0 {
                    return view.check_or_call();
                }
                probs.as_slice()[view.pick(&weights)].0
            }
            StreetPolicy::CheckCall => view.check_or_call(),
            StreetPolicy::Local { .. } => {
                let t = Instant::now();
                core.reseed(arena::mix(view.seed(), view.history().len() as u64));
                let e = core.evaluate(&state);
                stats.local[street].fetch_add(1, Ordering::Relaxed);
                stats.by_opponents[e.opponents_in.min(MAX_PLAYERS - 1)]
                    .fetch_add(1, Ordering::Relaxed);
                stats.questions.fetch_add(e.questions, Ordering::Relaxed);
                match e.action {
                    Action::Fold => &stats.folds,
                    Action::Check | Action::Call => &stats.passive,
                    Action::RaiseTo(_) => &stats.raises,
                }
                .fetch_add(1, Ordering::Relaxed);
                let chosen = e
                    .options
                    .iter()
                    .find(|o| o.0 == e.action)
                    .map_or(0.0, |o| o.1);
                stats
                    .chosen_value_milli
                    .fetch_add((chosen * 1000.0).round() as i64, Ordering::Relaxed);
                let nanos = t.elapsed().as_nanos() as u64;
                stats.nanos.fetch_add(nanos, Ordering::Relaxed);
                stats.nanos_by_opponents[e.opponents_in.min(MAX_PLAYERS - 1)]
                    .fetch_add(nanos, Ordering::Relaxed);
                e.action
            }
        }
    }
}

/// A strategy seated in the arena: at each decision it asks the strategy for its action
/// probabilities at what the seat sees and draws one with [`View::pick`] (so a match repeats
/// exactly), and reports them for AIVAT. As `blueprint::seat` (without AIVAT's answers at
/// other situations, which a search agent couldn't give cheaply).
pub fn strategy_agent(name: &str, strategy: Shared) -> Agent {
    Agent::new(name, move || {
        Box::new(Seated {
            strategy: Arc::clone(&strategy),
            probs: ActionProbs::new(),
        })
    })
}

struct Seated {
    strategy: Shared,
    probs: ActionProbs,
}

impl Player for Seated {
    fn act(&mut self, view: &View<'_>) -> Action {
        let state = visible_state(view);
        self.probs.clear();
        self.strategy
            .action_probs(&PublicState::new(&state), view.hole(), &mut self.probs);
        let weights: Vec<f64> = self
            .probs
            .as_slice()
            .iter()
            .map(|&(_, p)| p.max(0.0))
            .collect();
        if weights.iter().sum::<f64>() <= 0.0 {
            // An empty distribution breaks the Strategy contract: an action that is never
            // legal, so the arena counts it and replaces it.
            return Action::RaiseTo(0);
        }
        self.probs.as_slice()[view.pick(&weights)].0
    }

    fn probabilities(&self) -> Option<&[(Action, f64)]> {
        Some(self.probs.as_slice())
    }
}

/// What `view` shows, as an nlhe [`State`]: the same table, betting and board cards face up,
/// this seat's own cards, and at a showdown the cards turned up. Every other card is made up
/// (the lowest cards not in sight), so nothing hidden can be read from it. As
/// `blueprint::seat::visible_state`.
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

/// Any strategy, as the shared form LBR6 takes.
pub fn shared<S: Strategy + Send + Sync + 'static>(strategy: S) -> Shared {
    Arc::new(strategy)
}
