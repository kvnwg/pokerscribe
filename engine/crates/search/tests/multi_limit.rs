//! The multiway solver's limit (Phase 8b, S3f; plan 2.3): a run within a bound is a plain
//! run to the bit when nothing stops it; the work counts the solver's states and the
//! rollouts'; the work cap stops at the first batch that reaches it, the same on any number of
//! threads; the clock guard stops in time and costs nothing otherwise; a run stopped under
//! its minimum is not to be played.

use std::sync::{Arc, RwLock, RwLockReadGuard, RwLockWriteGuard};
use std::time::{Duration, Instant};

use abstract_game::{preflop_class, Bucketer, Menus, Size, Street, TableGame, TableMenus};
use blueprint::{StrategyFile, TableBlueprint};
use cfr::{Mccfr, MccfrConfig, Rng, Sampling, Solver};
use lbr::{card_mask, combo_cards, NUM_COMBOS};
use nlhe::{parse_card, Action, Card, Config, State, MAX_PLAYERS};
use search::multi::game::round_start;
use search::multi::{
    DepthRule, ExactHands, MultiBound, MultiRun, MultiSettings, MultiSolve, MultiSpot, MultiStop,
    Rollout, StrategyRollout,
};

/// The 169 starting hands, then the category of the best hand (9 buckets a street).
#[derive(Clone, Copy, Debug, Default)]
struct Category;

impl Bucketer for Category {
    fn num_buckets(&self, street: Street) -> u64 {
        if street == Street::Preflop {
            169
        } else {
            9
        }
    }
    fn bucket(&self, hole: [Card; 2], board: &[Card]) -> u64 {
        if board.is_empty() {
            return preflop_class(hole) as u64;
        }
        let cards: Vec<eval::Card> = hole
            .iter()
            .chain(board)
            .map(|&c| eval::Card::from_index(c).unwrap())
            .collect();
        eval::eval(&cards).category() as u64
    }
}

/// The tests that read the clock run alone in this file: a batch's pace measured beside the
/// other tests is slower than the same batch once they end, and the guard then rightly starts
/// more batches than the test's arithmetic allows. (Cargo runs the test files one at a time.)
static CLOCK: RwLock<()> = RwLock::new(());

/// Held by a test that measures time.
fn alone() -> RwLockWriteGuard<'static, ()> {
    CLOCK.write().unwrap_or_else(|e| e.into_inner())
}

/// Held by every other test.
fn beside() -> RwLockReadGuard<'static, ()> {
    CLOCK.read().unwrap_or_else(|e| e.into_inner())
}

const PLAYERS: usize = 4;
const STACK: u32 = 2_000;

fn table_game() -> TableGame<Category> {
    use Size::*;
    let menus = TableMenus::from_menus(&Menus {
        streets: [
            vec![vec![Times(3.0), AllIn], vec![AllIn]],
            vec![vec![Pot(0.75), AllIn], vec![AllIn]],
            vec![vec![Pot(1.0), AllIn], vec![AllIn]],
            vec![vec![AllIn]],
        ],
        limp: true,
    });
    TableGame::new(PLAYERS, STACK / 100, &menus, Category, 1 << 22).unwrap()
}

/// A table blueprint of four at 20 big blinds, trained briefly on one thread.
fn blueprint() -> Arc<TableBlueprint<Category>> {
    let iterations = if cfg!(debug_assertions) { 300 } else { 3_000 };
    let mut solver = Mccfr::new(table_game(), MccfrConfig::new(Sampling::External, 5));
    solver.run(iterations);
    let file = StrategyFile::from_table_solver(&solver, None, None, 0.0).file;
    Arc::new(TableBlueprint::new(table_game(), file).unwrap())
}

/// Bets of half and the whole pot, raises all in only.
fn search_menus() -> Menus {
    use Size::*;
    let later = vec![vec![Pot(0.5), Pot(1.0)], vec![AllIn], vec![]];
    Menus {
        streets: [vec![vec![Times(2.5)]], later.clone(), later.clone(), later],
        limp: true,
    }
}

fn cards(s: &str) -> Vec<Card> {
    s.split_whitespace()
        .map(|c| parse_card(c).unwrap())
        .collect()
}

/// Four seats of 20 big blinds (button 0): the seat after the big blind folds, the others
/// call and check, then `checks` more checks.
fn three_in(checks: usize) -> State {
    let config = Config::new(&[STACK; PLAYERS], 50, 100, 0, 0).unwrap();
    let mut actions = vec![Action::Fold, Action::Call, Action::Call, Action::Check];
    actions.extend(std::iter::repeat_n(Action::Check, checks));
    round_start(&config, &actions)
}

fn random_range(seed: u64, n: usize, board: &[Card]) -> Vec<f64> {
    let mask = card_mask(board);
    let mut rng = Rng::new(seed);
    let mut w = vec![0.0; NUM_COMBOS];
    let mut placed = 0;
    while placed < n {
        let k = rng.below(NUM_COMBOS);
        let [a, b] = combo_cards(k);
        if mask & ((1 << a) | (1 << b)) != 0 || w[k] > 0.0 {
            continue;
        }
        w[k] = 0.05 + rng.next_f64();
        placed += 1;
    }
    w
}

/// Ranges for every seat in the hand (`None` for the folded one).
fn ranges_for(start: &State, board: &[Card], seed: u64, n: usize) -> Vec<Option<Vec<f64>>> {
    (0..start.num_players())
        .map(|s| (!start.is_folded(s)).then(|| random_range(seed + s as u64, n, board)))
        .collect()
}

fn refs(r: &[Option<Vec<f64>>]) -> Vec<Option<&[f64]>> {
    r.iter().map(|x| x.as_deref()).collect()
}

/// Every information set's average strategy, as bits, in the table's order.
fn fingerprint(s: &MultiSolve<ExactHands>) -> Vec<(u64, Vec<u64>)> {
    let table = s.solver().table();
    table
        .keys()
        .iter()
        .zip(table.sets())
        .map(|(&key, set)| {
            let mut probs = vec![0.0; set.num_actions as usize];
            s.solver().average(key, &mut probs);
            (key, probs.iter().map(|p| p.to_bits()).collect())
        })
        .collect()
}

/// A three-way flop of 20 big blinds with leaves at the turn's card or the second raise, its
/// rollouts through a small table blueprint.
struct Flop {
    start: State,
    board: Vec<Card>,
    ranges: Vec<Option<Vec<f64>>>,
    rollout: Arc<dyn Rollout>,
}

impl Flop {
    fn new() -> Flop {
        let start = three_in(0);
        let board = cards("Kh 8d 5c");
        let ranges = ranges_for(&start, &board, 31, 30);
        Flop {
            start,
            board,
            ranges,
            rollout: Arc::new(StrategyRollout::new(blueprint())),
        }
    }

    fn solve(&self, threads: usize) -> MultiSolve<ExactHands> {
        self.solve_in(threads, BATCH)
    }

    fn solve_in(&self, threads: usize, batch: u64) -> MultiSolve<ExactHands> {
        let spot = MultiSpot {
            start: &self.start,
            board: &self.board,
            ranges: refs(&self.ranges),
            extras: &[],
            depth: DepthRule::for_round(Street::Flop, 3),
            rollout: Some(self.rollout.clone()),
            frozen: &[],
        };
        let settings = MultiSettings {
            batch: batch as usize,
            threads,
            seed: 3,
            ..MultiSettings::default()
        };
        MultiSolve::new(&spot, &search_menus(), ExactHands, &settings).unwrap()
    }
}

const BATCH: u64 = 32;
const ITERATIONS: u64 = if cfg!(debug_assertions) { 128 } else { 1_280 };

#[test]
fn with_nothing_to_stop_it_a_bounded_run_is_a_plain_run_to_the_bit() {
    let _clock = beside();
    let flop = Flop::new();
    for threads in [1, 3] {
        let mut plain = flop.solve(threads);
        plain.run(ITERATIONS);
        let mut bounded = flop.solve(threads);
        let far = Instant::now() + Duration::from_secs(3_600);
        for bound in [
            MultiBound::default(),
            MultiBound {
                work: Some(u64::MAX),
                deadline: Some(far),
                min_iterations: 4_096,
            },
        ] {
            let mut b = flop.solve(threads);
            let run = b.run_bounded(ITERATIONS, &bound);
            assert_eq!(run.stop, MultiStop::Done);
            assert!(run.playable(), "done is playable whatever the minimum");
            assert_eq!(run.iterations, ITERATIONS);
            assert_eq!(run.work, plain.work());
            assert!(fingerprint(&b) == fingerprint(&plain), "{threads} threads");
        }
        // In two runs, the work adds up.
        let half = bounded.run_bounded(ITERATIONS / 2, &MultiBound::default());
        let rest = bounded.run_bounded(ITERATIONS / 2, &MultiBound::default());
        assert_eq!(half.work + rest.work, plain.work());
        assert_eq!(bounded.work(), plain.work());
        assert!(fingerprint(&bounded) == fingerprint(&plain));
    }
}

#[test]
fn the_work_counts_the_solvers_states_and_the_rollouts() {
    let _clock = beside();
    let flop = Flop::new();
    let mut one = flop.solve(1);
    one.run(ITERATIONS);
    let rolled = one.game().rollout_states();
    let nodes = one.solver().nodes_touched();
    assert!(rolled > 0 && nodes > 0);
    assert_eq!(one.work(), nodes + rolled);
    let mut three = flop.solve(3);
    three.run(ITERATIONS);
    assert_eq!(
        three.work(),
        one.work(),
        "the work is the same on any number of threads"
    );

    // StrategyRollout's count: the same payouts and draws as `play`, and a state for every
    // decision it walked and the end.
    let bp = blueprint();
    let rollout = StrategyRollout::new(bp);
    let leaf = three_in(0);
    let mut walked_some = false;
    for seed in 0..20 {
        let deal_rng = &mut Rng::new(100 + seed);
        let mut used = card_mask(&flop.board);
        let mut draw = || loop {
            let c = deal_rng.below(52) as Card;
            if used & (1 << c) == 0 {
                used |= 1 << c;
                return c;
            }
        };
        let hole: Vec<[Card; 2]> = (0..leaf.num_players()).map(|_| [draw(), draw()]).collect();
        let mut board = [0 as Card; 5];
        board[..3].copy_from_slice(&flop.board);
        board[3] = draw();
        board[4] = draw();
        let state = leaf
            .with_deal(nlhe::Deal::new(&hole, board).unwrap())
            .unwrap();
        let choices = [seed as u8 % 4; MAX_PLAYERS];
        let (mut a, mut b) = (Rng::new(seed), Rng::new(seed));
        let paid = rollout.play(state.clone(), &choices, &mut a);
        let (counted, states) = rollout.play_counted(state.clone(), &choices, &mut b);
        assert_eq!(paid, counted);
        assert_eq!(a.next_u64(), b.next_u64(), "the same draws");
        let mut s = state;
        let mut decisions = 0;
        let mut c = Rng::new(seed);
        while s.current_player().is_some() {
            let mut probs = lbr::ActionProbs::new();
            let seat = s.current_player().unwrap();
            lbr::Strategy::action_probs(
                rollout.strategy(),
                &lbr::PublicState::new(&s),
                s.hole_cards(seat),
                &mut probs,
            );
            let mut w = Vec::new();
            search::multi::rollout::biased_probs(&probs, choices[seat], &mut w);
            let i = c.sample(&w);
            s.apply(probs.as_slice()[i].0).unwrap();
            decisions += 1;
        }
        assert_eq!(states, decisions + 1, "seed {seed}");
        walked_some |= decisions > 0;
    }
    assert!(walked_some);

    // A rollout that doesn't count its states counts one a rollout.
    struct Even;
    impl Rollout for Even {
        fn play(&self, _: State, _: &[u8; MAX_PLAYERS], _: &mut Rng) -> [i64; MAX_PLAYERS] {
            [0; MAX_PLAYERS]
        }
    }
    let (_, states) = Even.play_counted(three_in(0), &[0; MAX_PLAYERS], &mut Rng::new(1));
    assert_eq!(states, 1);
}

#[test]
fn a_work_cap_stops_at_the_first_batch_that_reaches_it_the_same_on_any_threads() {
    let _clock = beside();
    let flop = Flop::new();
    let mut full = flop.solve(1);
    full.run(ITERATIONS);
    let cap = full.work() / 2;
    let bound = MultiBound {
        work: Some(cap),
        ..MultiBound::default()
    };
    let mut capped = flop.solve(1);
    let run = capped.run_bounded(ITERATIONS, &bound);
    assert_eq!(run.stop, MultiStop::Work);
    assert!(run.iterations < ITERATIONS && run.iterations.is_multiple_of(BATCH));
    assert!(run.work >= cap, "{} against {cap}", run.work);
    // The batch before it was under the cap.
    let mut before = flop.solve(1);
    before.run(run.iterations - BATCH);
    assert!(before.work() < cap);
    // A plain run of the iterations it reached is the same to the bit.
    let mut plain = flop.solve(1);
    plain.run(run.iterations);
    assert_eq!(plain.work(), run.work);
    assert!(fingerprint(&plain) == fingerprint(&capped));
    // The same stop on other numbers of threads.
    for threads in [2, 3] {
        let mut other = flop.solve(threads);
        let r = other.run_bounded(ITERATIONS, &bound);
        assert_eq!(
            (r.iterations, r.work, r.stop),
            (run.iterations, run.work, run.stop)
        );
        assert!(
            fingerprint(&other) == fingerprint(&capped),
            "{threads} threads"
        );
    }
}

#[test]
fn a_run_stopped_under_its_minimum_is_not_to_be_played() {
    let _clock = beside();
    let flop = Flop::new();
    let stopped = |work: u64, min_iterations: u64| -> MultiRun {
        flop.solve(1).run_bounded(
            ITERATIONS,
            &MultiBound {
                work: Some(work),
                deadline: None,
                min_iterations,
            },
        )
    };
    // A cap of one state: one batch, then the stop.
    let one = stopped(1, 4_096);
    assert_eq!((one.stop, one.iterations), (MultiStop::Work, BATCH));
    assert!(!one.playable());
    assert!(stopped(1, BATCH).playable(), "the minimum reached");
    // A cap of nothing: no batch at all.
    let none = stopped(0, 1);
    assert_eq!(
        (none.stop, none.iterations, none.work),
        (MultiStop::Work, 0, 0)
    );
    assert!(!none.playable());
    // A run that does its iterations is played even under the minimum: its budget is the
    // caller's.
    let done = flop.solve(1).run_bounded(
        BATCH,
        &MultiBound {
            min_iterations: 4_096,
            ..MultiBound::default()
        },
    );
    assert_eq!(done.stop, MultiStop::Done);
    assert!(done.playable());
}

#[test]
fn the_clock_guard_stops_in_time() {
    let _clock = alone();
    let flop = Flop::new();
    // No time left: no batch starts.
    let mut late = flop.solve(1);
    let run = late.run_bounded(
        ITERATIONS,
        &MultiBound {
            deadline: Some(Instant::now()),
            min_iterations: 4_096,
            ..MultiBound::default()
        },
    );
    assert_eq!(
        (run.stop, run.iterations, run.work),
        (MultiStop::Clock, 0, 0)
    );
    assert!(!run.playable());
    // A budget far beyond a tenth of a second (minutes here): the guard ends it, in time.
    let mut busy = flop.solve(2);
    let started = Instant::now();
    let deadline = started + Duration::from_millis(100);
    let run = busy.run_bounded(
        4_000_000,
        &MultiBound {
            deadline: Some(deadline),
            ..MultiBound::default()
        },
    );
    assert_eq!(run.stop, MultiStop::Clock);
    assert!(run.iterations > 0 && run.iterations.is_multiple_of(BATCH));
    // Three mean batches had to fit before the deadline at the last start, so the run ends
    // near it (a loose margin for a busy machine).
    assert!(Instant::now() < deadline + Duration::from_secs(2));
}

#[test]
fn the_clock_guard_keeps_room_for_three_batches() {
    let _clock = alone();
    let flop = Flop::new();
    let batch = if cfg!(debug_assertions) { 256 } else { 4_096 };
    let mut s = flop.solve_in(2, batch);
    // The pace: the quickest of three batches.
    let quickest = (0..3)
        .map(|_| {
            let t = Instant::now();
            s.run(batch);
            t.elapsed()
        })
        .min()
        .unwrap();
    // Two and a half batches' time left: the first batch starts (nothing measured yet), then
    // three more at its pace don't fit, so it is the only one. (With room for one more
    // instead of three, a second would start.)
    let before = s.iterations();
    let run = s.run_bounded(
        100 * batch,
        &MultiBound {
            deadline: Some(Instant::now() + quickest * 5 / 2),
            ..MultiBound::default()
        },
    );
    assert_eq!(run.stop, MultiStop::Clock);
    assert_eq!(
        run.iterations,
        before + batch,
        "one batch, quickest {quickest:?}"
    );
}
