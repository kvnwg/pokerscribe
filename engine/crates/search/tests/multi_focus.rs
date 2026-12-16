//! The multiway fix (`docs/research/runs/s1b/multiway_fix/DESIGN.md`): the searcher's real
//! hand in a traversal of its own each iteration (`mfocus=on`, [`MultiSix::focus`]) and the
//! other hands of the root's round known by their bucket (`mkeys=bucket`, [`RootKeys`]).
//!
//! - Without the two switches everything is as before, bit for bit: a multiway solve, and the
//!   agent's play in a match with pots of two and of three or more, `multi=average` and
//!   `multi=off` (hashes made by the code before the fix).
//! - With the focus, the row the searcher plays at a multiway decision is trained: its regret
//!   and average updates there are counted, many times the unfocused solve's.

use std::sync::Arc;

use abstract_game::{preflop_class, Bucketer, Card, Menus, Size, Street, TableGame, TableMenus};
use arena::{run_match, MatchConfig};
use blueprint::{StrategyFile, TableBlueprint};
use cfr::{InfoKey, Mccfr, MccfrConfig, Sampling, Solver};
use lbr::PublicState;
use nlhe::{Action, Config, Deal as Cards, State};
use search::multi::{
    choose, DepthRule, MultiSettings, MultiSolve, MultiSpot, Rollout, StrategyRollout,
};
use search::play::strategy_agent;
use search::six::{Limit, Mark3Hands, Mark3Rollouts, MultiSix, Multiway, Search6, SixSettings};
use search::solve::{LeafChoice, Settings};
use search::table::{ranges_at, ActionModel, TableRanges};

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

fn menus() -> TableMenus {
    use Size::*;
    TableMenus::from_menus(&Menus {
        streets: [
            vec![vec![Times(3.0), AllIn], vec![AllIn]],
            vec![vec![Pot(0.75), AllIn], vec![AllIn]],
            vec![vec![Pot(1.0), AllIn], vec![AllIn]],
            vec![vec![AllIn]],
        ],
        limp: true,
    })
}

const PLAYERS: usize = 4;
const STACK_BB: u32 = 20;
const STACK: u32 = STACK_BB * 100;

/// Mark 3 here: a table blueprint of four at 20 big blinds, 1,000 iterations on one thread
/// (the same in debug and release builds, so the hashes below hold in both).
fn blueprint() -> Arc<TableBlueprint<Category>> {
    let game = || TableGame::new(PLAYERS, STACK_BB, &menus(), Category, 1 << 22).unwrap();
    let mut solver = Mccfr::new(game(), MccfrConfig::new(Sampling::External, 5));
    solver.run(1_000);
    let file = StrategyFile::from_table_solver(&solver, None, None, 0.0).file;
    Arc::new(TableBlueprint::new(game(), file).unwrap())
}

/// Iterations a multiway solve in these tests.
const ITERATIONS: u64 = 256;

/// Deals of the matches.
const DEALS: u64 = 24;

fn multi() -> MultiSix {
    MultiSix {
        iterations: [ITERATIONS; 3],
        ..MultiSix::plan()
    }
}

fn settings(multiway: Multiway) -> SixSettings {
    SixSettings {
        two: Settings {
            flop_iterations: 60,
            turn_iterations: 40,
            river_iterations: 200,
            flop_parallel: false,
            leaf_choice: LeafChoice::Both,
            ..Settings::default()
        },
        multiway,
        limit: Limit::default(),
    }
}

/// Four at the table, 20 big blinds each, the button in seat 2, dealt from `seed`.
fn hand(seed: u64) -> State {
    let config = Config::new(&[STACK; PLAYERS], 50, 100, 0, 2).unwrap();
    State::new(&config, Cards::from_seed(seed, PLAYERS, 2)).unwrap()
}

/// A flop of three: seat 1 limps, the button folds, the small blind completes and the big
/// blind checks. Seat 3 (the small blind) acts first on the flop, then 0, then 1.
fn flop_of_three(seed: u64) -> State {
    let mut s = hand(seed);
    for a in [Action::Call, Action::Fold, Action::Call, Action::Check] {
        s.apply(a).unwrap();
    }
    assert_eq!(s.street(), Street::Flop);
    s
}

fn mark_3<'a>(bp: &'a TableBlueprint<Category>) -> impl Fn(Street, usize) -> &'a dyn ActionModel {
    move |_: Street, _: usize| -> &'a dyn ActionModel { bp }
}

fn rollout(bp: &Arc<TableBlueprint<Category>>) -> Arc<dyn Rollout> {
    Arc::new(StrategyRollout::new(Arc::new(Mark3Rollouts(Arc::clone(
        bp,
    )))))
}

fn refs(r: &TableRanges) -> Vec<Option<&[f64]>> {
    (0..r.players()).map(|s| Some(r.seat(s))).collect()
}

/// FNV-1a over 64-bit words.
struct Hash(u64);

impl Hash {
    fn new() -> Hash {
        Hash(0xcbf2_9ce4_8422_2325)
    }
    fn eat(&mut self, x: u64) {
        for b in x.to_le_bytes() {
            self.0 = (self.0 ^ b as u64).wrapping_mul(0x0100_0000_01b3);
        }
    }
}

/// A solve's table: every information set's key, its average and current strategies' bits,
/// in the table's order, then the solve's work.
fn solve_hash<L: search::multi::LaterHands>(solve: &MultiSolve<L>) -> u64 {
    let solver = solve.solver();
    let table = solver.table();
    let mut h = Hash::new();
    for (&key, set) in table.keys().iter().zip(table.sets()) {
        let n = set.num_actions as usize;
        let (mut avg, mut cur) = (vec![0.0; n], vec![0.0; n]);
        solver.average(key as InfoKey, &mut avg);
        solver.current(key as InfoKey, &mut cur);
        h.eat(key);
        for (a, c) in avg.iter().zip(&cur) {
            h.eat(a.to_bits());
            h.eat(c.to_bits());
        }
    }
    h.eat(solve.work());
    h.0
}

/// The flop of three's solve as the agent would run it for seat 3 (seed 11): Mark 3's
/// ranges, the widest rung that fits, `ITERATIONS` iterations.
fn flop_solve(
    bp: &Arc<TableBlueprint<Category>>,
    settings: &MultiSettings,
) -> MultiSolve<Mark3Hands<Category>> {
    let s = flop_of_three(11);
    let public = PublicState::new(&s);
    let ranges = ranges_at(&public, Street::Flop, mark_3(bp)).ranges;
    let depth = DepthRule::for_round(Street::Flop, 3);
    let choice = choose(&s, &[], depth);
    let spot = MultiSpot {
        start: &s,
        board: s.board(),
        ranges: refs(&ranges),
        extras: &[],
        depth,
        rollout: Some(rollout(bp)),
        frozen: &[],
    };
    MultiSolve::solve(
        &spot,
        &choice.rung.menus,
        Mark3Hands(Arc::clone(bp)),
        settings,
    )
    .unwrap()
}

/// A match of four (the searcher, two Mark 3s and a calling station, so that pots of two and
/// of three or more both come), `DEALS` deals of 4 rotations: each agent's bb/100's bits and the searcher's
/// counts.
fn match_hash(bp: &Arc<TableBlueprint<Category>>, multiway: Multiway) -> (Vec<u64>, String) {
    let agent = Arc::new(Search6::new(Arc::clone(bp), None, settings(multiway)));
    let agents = vec![
        strategy_agent("search6", Arc::clone(&agent)),
        strategy_agent("mark3", Arc::clone(bp)),
        arena::bots::builtin("call").unwrap(),
    ];
    let mut config = MatchConfig::new(&[0, 1, 1, 2], DEALS, 7);
    config.stack = STACK;
    config.threads = 1;
    let report = run_match(&config, &agents).unwrap();
    let bits = report
        .results
        .iter()
        .map(|r| {
            assert_eq!(r.illegal_actions, 0);
            r.bb_per_100.to_bits()
        })
        .collect();
    let counts = agent.take_counts();
    println!("{counts:?}");
    assert!(
        counts.searched > counts.multiway,
        "pots of two searched: {counts:?}"
    );
    if matches!(multiway, Multiway::Search(_)) {
        assert!(
            counts.multiway > 0,
            "multiway decisions searched: {counts:?}"
        );
    }
    (bits, format!("{counts:?}"))
}

/// Without `mfocus` and `mkeys` a multiway solve is the one the code before the fix made, to
/// the bit (its table and work hashed), on one thread and on three.
#[test]
fn a_solve_without_the_switches_is_the_one_before_them() {
    let bp = blueprint();
    for threads in [1, 3] {
        let settings = MultiSettings {
            iterations: ITERATIONS,
            threads,
            seed: 5,
            ..MultiSettings::default()
        };
        let solve = flop_solve(&bp, &settings);
        assert_eq!(solve.iterations(), ITERATIONS);
        let h = solve_hash(&solve);
        println!("solve hash {h:#x} on {threads} threads");
        assert_eq!(h, GOLDEN_SOLVE, "{threads} threads");
    }
}

/// Without `mfocus` and `mkeys` the agent plays the match the code before the fix played, to
/// the bit, with the multiway search (`multi=average`) and without it (`multi=off`: pots of
/// two searched, Mark 3 in the others); the counts are the same.
#[test]
fn the_agent_without_the_switches_plays_the_match_it_played_before() {
    let bp = blueprint();
    let (bits, counts) = match_hash(&bp, Multiway::Search(multi()));
    println!("average: {bits:x?} {counts}");
    assert_eq!(bits, GOLDEN_AVERAGE.to_vec());
    assert_eq!(counts, GOLDEN_AVERAGE_COUNTS);
    let (bits, counts) = match_hash(&bp, Multiway::Blueprint);
    println!("off: {bits:x?} {counts}");
    assert_eq!(bits, GOLDEN_OFF.to_vec());
    assert_eq!(counts, GOLDEN_OFF_COUNTS);
}

// Made by the code before the fix (main at 272a60e), release build.
const GOLDEN_SOLVE: u64 = 0x881f_9614_f576_402d;
const GOLDEN_AVERAGE: [u64; 3] = [
    0x404c_6964_15e9_7493,
    0xc032_a8c7_9a78_f48a,
    0xc033_8138_f6e1_000f,
];
const GOLDEN_AVERAGE_COUNTS: &str = "LimitCounts { decisions: 121, searched: 6, multiway: 2, work_capped: 0, clock_stopped: 0, fallback: 0, unsolved: 0, pruned: 0, unmet: 8, past_leaf: 1, heaviest_work: 106076460, solves: 12 }";
const GOLDEN_OFF: [u64; 3] = [
    0x4045_83d8_a370_bd6b,
    0xc027_df44_47ad_3a41,
    0xc033_286c_ff34_4094,
];
const GOLDEN_OFF_COUNTS: &str = "LimitCounts { decisions: 120, searched: 4, multiway: 0, work_capped: 0, clock_stopped: 0, fallback: 0, unsolved: 0, pruned: 0, unmet: 0, past_leaf: 0, heaviest_work: 106076460, solves: 4 }";
