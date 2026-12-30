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

use std::collections::BTreeMap;
use std::sync::atomic::{AtomicI64, AtomicU64, Ordering};
use std::sync::{Arc, Mutex};
use std::time::Instant;

use arena::{Agent, Player, View};
use lbr::range::Range;
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, Deal, State, Street, MAX_PLAYERS};
use serde::Serialize;

use crate::config::{Bet, Lbr6Config, StreetPolicy};
use crate::decisions;
use crate::player::{raise_targets, Evaluation, Lbr6, Shared};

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
    /// Local decisions by street and the bet LBR6 took ([`size_label`]).
    pub by_size: Mutex<BTreeMap<String, SizeGain>>,
}

/// LBR6's local decisions that took one street's bet (or fold, or check or call).
#[derive(Clone, Debug, Default, PartialEq, Serialize)]
pub struct SizeGain {
    pub count: u64,
    /// The sum of the values of the action taken, in chips.
    pub value: f64,
    /// The sum of what it was worth over the best of fcpa's options (fold, check or call,
    /// pot, all in) at the same decision, in chips: what the bet adds to LBR6's local
    /// estimate beyond the paper's menu.
    pub over_fcpa: f64,
}

/// A local decision's label: its street, `fold` or `check-call`, or the kind of raise (`open`
/// or `raise` before the flop, as nobody or somebody has raised; `bet` or `raise` after it)
/// and the first of the street's bets that gives the action taken (`pot 0.5`, `min`, `to
/// 3.5bb`, `all-in`): `preflop open to 2bb`, `preflop raise pot 1.1`, `flop bet min`.
pub fn size_label(state: &State, bets: &[Bet], action: Action) -> String {
    let street = format!("{:?}", state.street()).to_lowercase();
    let what = match action {
        Action::Fold => "fold".to_string(),
        Action::Check | Action::Call => "check-call".to_string(),
        Action::RaiseTo(to) => {
            let me = state.current_player().expect("someone acts");
            let range = state.legal_actions().raise.expect("a raise was taken");
            let kind = if state.street() == Street::Preflop {
                let raised = state
                    .history()
                    .iter()
                    .any(|m| matches!(m.action, Action::RaiseTo(_)));
                if raised {
                    "raise"
                } else {
                    "open"
                }
            } else if state.max_bet() > 0 {
                "raise"
            } else {
                "bet"
            };
            let mut targets = Vec::new();
            let bet = bets
                .iter()
                .find(|bet| {
                    raise_targets(std::slice::from_ref(*bet), state, me, range, &mut targets);
                    targets.first() == Some(&to)
                })
                .map_or_else(|| format!("to {to} chips"), bet_name);
            format!("{kind} {bet}")
        }
    };
    format!("{street} {what}")
}

fn bet_name(bet: &Bet) -> String {
    match *bet {
        Bet::Pot(f) => format!("pot {f}"),
        Bet::MinRaise => "min".into(),
        Bet::OpenBb(x) => format!("to {x}bb"),
        Bet::BetPot(f) => format!("bet {f}"),
        Bet::AllIn => "all-in".into(),
    }
}

/// What the action taken at a local decision was worth over the best of fcpa's options.
fn over_fcpa(state: &State, e: &Evaluation) -> (f64, f64) {
    let value_of = |a: Action| e.options.iter().find(|o| o.0 == a).map(|o| o.1);
    let chosen = value_of(e.action).unwrap_or(0.0);
    let me = state.current_player().expect("someone acts");
    let mut fcpa: Vec<Action> = e.options.first().map(|o| o.0).into_iter().collect();
    if let Some(range) = state.legal_actions().raise {
        let mut targets = Vec::new();
        raise_targets(&[Bet::Pot(1.0), Bet::AllIn], state, me, range, &mut targets);
        fcpa.extend(targets.into_iter().map(Action::RaiseTo));
    }
    let mut best = if state.legal_actions().fold {
        0.0
    } else {
        f64::NEG_INFINITY
    };
    for a in fcpa {
        if let Some(v) = value_of(a) {
            best = best.max(v);
        }
    }
    (chosen, chosen - best)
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
    /// Local decisions by street and bet taken, with what each added over fcpa's options.
    pub by_size: BTreeMap<String, SizeGain>,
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
            by_size: self.by_size.lock().expect("not poisoned").clone(),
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
    /// Keep each local decision for `--decision-rows` (`crate::decisions`; off by default).
    pub decision_rows: bool,
    /// Of the opponent at this place it has only so many hands in mind, drawn anew for every hand
    /// it plays ([`Lbr6Setup::with_sample`]). `None`: every hand, as LBR is defined.
    pub sample: Option<(usize, usize)>,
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
            decision_rows: false,
            sample: None,
        }
    }

    /// The same setup keeping each local decision for `--decision-rows`
    /// (`crate::decisions`). It changes no decision and no figure.
    pub fn with_decision_rows(mut self) -> Lbr6Setup {
        self.decision_rows = true;
        self
    }

    /// The same setup with only `hands` of the hands of the opponent at `place` in mind, for one that
    /// takes long to answer. It asks that one so many times less often, and strikes a little worse.
    /// After each of its moves the hands that have become unlikely, [`FORGOTTEN`] of the range
    /// together, are forgotten too. With 1326 it is LBR as it is defined.
    pub fn with_sample(mut self, place: usize, hands: usize) -> Lbr6Setup {
        assert!((1..=lbr::range::NUM_COMBOS).contains(&hands), "1 to 1326 hands");
        self.sample = Some((place, hands));
        self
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

/// How much of the range of a player of whom it has only some hands in mind is forgotten after
/// each of its moves: the lightest hands ([`Lbr6::forgetting`]).
pub const FORGOTTEN: f64 = 0.02;

/// So many different hands without a card of `mine`, each as likely as any other.
fn drawn(hands: usize, mine: [Card; 2], seed: u64) -> Range {
    let mut free: Vec<[Card; 2]> = (0..lbr::range::NUM_COMBOS)
        .map(lbr::range::combo_cards)
        .filter(|h| !h.iter().any(|c| mine.contains(c)))
        .collect();
    let hands = hands.min(free.len());
    for k in 0..hands {
        let other = k + (arena::mix(seed, k as u64) % (free.len() - k) as u64) as usize;
        free.swap(k, other);
    }
    Range::from_hands(&free[..hands])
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
        let (me, n) = (view.seat(), view.num_players());
        let mut ranges = vec![Range::uniform(); n];
        let sample = self.setup.sample.filter(|x| x.1 < lbr::range::NUM_COMBOS);
        let sampled = sample.map(|(place, hands)| {
            assert!(place + 1 < n, "nobody sits at that place");
            ((me + 1 + place) % n, hands)
        });
        if let Some((seat, hands)) = sampled {
            ranges[seat] = drawn(hands, view.hole(), arena::mix(view.seed(), 0x5A11));
        }
        let core = Lbr6::with_ranges(
            Arc::clone(&self.setup.config),
            self.setup.strategies(me, n),
            me,
            view.hole(),
            ranges,
            view.seed(),
        )
        .with_rake(view.rake());
        let core = match sampled {
            Some((seat, _)) => core.forgetting(seat, FORGOTTEN),
            None => core,
        };
        self.core = Some(core);
        self.seen = 0;
    }
}

impl Player for Lbr6Player {
    fn begin_hand(&mut self, view: &View<'_>) {
        self.start(view);
        if self.setup.decision_rows {
            decisions::clear();
        }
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
            StreetPolicy::Local { bets } => {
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
                if self.setup.decision_rows && !e.options.is_empty() {
                    let legal = state.legal_actions();
                    let best = e
                        .options
                        .iter()
                        .map(|o| o.1)
                        .fold(if legal.fold { 0.0 } else { f64::NEG_INFINITY }, f64::max);
                    decisions::push(decisions::Pending {
                        index: view.history().len(),
                        street: view.street(),
                        opponents_in: e.opponents_in,
                        action: e.action,
                        chosen,
                        passive: e.options[0].1,
                        best,
                        committed: state.committed()[view.seat()],
                    });
                }
                if !e.options.is_empty() {
                    let (value, over) = over_fcpa(&state, &e);
                    let label = size_label(&state, bets, e.action);
                    let mut by_size = stats.by_size.lock().expect("not poisoned");
                    let g = by_size.entry(label).or_default();
                    g.count += 1;
                    g.value += value;
                    g.over_fcpa += over;
                }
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
