//! The multiway fix (`docs/research/runs/s1b/multiway_fix/DESIGN.md`): the searcher's real
//! hand in a traversal of its own each iteration (`mfocus=on`, [`MultiSix::focus`]) and the
//! other hands of the root's round known by their bucket (`mkeys=bucket`, [`RootKeys`]).
//!
//! - Without the two switches everything is as before, bit for bit: a multiway solve, and the
//!   agent's play in a match with pots of two and of three or more, `multi=average` and
//!   `multi=off` (hashes made by the code before the fix).
//! - With the focus, the row the searcher plays at a multiway decision is trained: its regret
//!   and average updates there are counted, many times the unfocused solve's; counting
//!   changes nothing solved.
//! - With bucket keys, every hand of the root's round but the focused one shares its bucket's
//!   row; the focused hand keeps its exact row.
//! - Seated in a match with the fix: legal actions only, the same match whatever a solve's
//!   threads, the rows it plays trained (the counts' classes).
//! - What a range question reads of it is what it plays, hand by hand (A6's condition).
//! - Its name's options (`mfocus`, `mkeys`), their label and refusals.

use std::sync::Arc;

use abstract_game::{preflop_class, Bucketer, Card, Menus, Size, Street, TableGame, TableMenus};
use arena::{run_match, MatchConfig};
use blueprint::{StrategyFile, TableBlueprint};
use cfr::{InfoKey, Mccfr, MccfrConfig, Rng, Sampling, Solver};
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Config, Deal as Cards, State};
use search::cards::{combo_cards, NUM_COMBOS};
use search::multi::{
    choose, DepthRule, LaterHands, MultiFix, MultiGame, MultiSettings, MultiSolve, MultiSpot,
    RootKeys, Rollout, StrategyRollout,
};
use search::seat6::{Named, PREFIX};
use search::play::strategy_agent;
use search::six::{
    Limit, LimitCounts, Mark3Hands, Mark3Rollouts, MultiSix, Multiway, Search6, SixSettings,
};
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
    flop_solve_with(bp, settings, None)
}

/// [`flop_solve`] with the fix's switches `fix` (`None`: [`MultiSolve::solve`] itself).
fn flop_solve_with(
    bp: &Arc<TableBlueprint<Category>>,
    settings: &MultiSettings,
    fix: Option<&MultiFix>,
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
    let later = Mark3Hands(Arc::clone(bp));
    match fix {
        None => MultiSolve::solve(&spot, &choice.rung.menus, later, settings),
        Some(f) => MultiSolve::solve_with(&spot, &choice.rung.menus, later, settings, f),
    }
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
    (bits, old_counts(&counts))
}

/// The counts the code before the fix had, as its `Debug` printed them (the fix added
/// `row_updates`).
fn old_counts(c: &LimitCounts) -> String {
    format!(
        "LimitCounts {{ decisions: {}, searched: {}, multiway: {}, work_capped: {}, \
         clock_stopped: {}, fallback: {}, unsolved: {}, pruned: {}, unmet: {}, past_leaf: {}, \
         heaviest_work: {}, solves: {} }}",
        c.decisions,
        c.searched,
        c.multiway,
        c.work_capped,
        c.clock_stopped,
        c.fallback,
        c.unsolved,
        c.pruned,
        c.unmet,
        c.past_leaf,
        c.heaviest_work,
        c.solves
    )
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

fn solve_settings() -> MultiSettings {
    MultiSettings {
        iterations: ITERATIONS,
        seed: 5,
        ..MultiSettings::default()
    }
}

/// The focused seat of the flop of three (it acts first) and a hand of its range there: the
/// one with the largest weight.
fn focus_of(solve: &MultiSolve<Mark3Hands<Category>>) -> (usize, usize) {
    let r = solve.game().ranges().iter().find(|r| r.seat == 3).unwrap();
    let i = (0..r.combos.len())
        .max_by(|&a, &b| r.weights[a].total_cmp(&r.weights[b]))
        .unwrap();
    (3, r.combos[i] as usize)
}

/// The root round's decisions of `seat` in `solve`'s tree.
fn decisions_of(solve: &MultiSolve<Mark3Hands<Category>>, seat: usize) -> Vec<u32> {
    let tree = solve.tree();
    let street = tree.state(0).street();
    (0..tree.len() as u32)
        .filter(|&n| {
            let x = tree.node(n);
            x.kind == search::multi::Kind::Decision && x.seat as usize == seat && x.street == street
        })
        .collect()
}

/// Counting the updates changes nothing solved: a counted solve is the golden one.
#[test]
fn counting_the_updates_changes_nothing_solved() {
    let bp = blueprint();
    let fix = MultiFix {
        count: true,
        ..MultiFix::default()
    };
    let solve = flop_solve_with(&bp, &solve_settings(), Some(&fix));
    assert_eq!(solve_hash(&solve), GOLDEN_SOLVE);
    assert!(solve.updates(0, focus_of(&solve).1).is_some(), "counted");
    let plain = flop_solve(&bp, &solve_settings());
    assert_eq!(plain.updates(0, focus_of(&plain).1), None, "not counted");
}

/// With the focus, the focused hand's row at its first decision learns in every iteration
/// (regrets and average), against about one iteration in a thousand without it, and its rows
/// at every decision of the round learn many times more; the focus is the same on any
/// number of threads.
#[test]
fn the_row_the_searcher_plays_learns_with_the_focus() {
    let bp = blueprint();
    let count = MultiFix {
        count: true,
        ..MultiFix::default()
    };
    let plain = flop_solve_with(&bp, &solve_settings(), Some(&count));
    let (seat, h) = focus_of(&plain);
    let fix = MultiFix {
        focus: Some((seat, h)),
        ..count
    };
    let focused = flop_solve_with(&bp, &solve_settings(), Some(&fix));
    assert_eq!(focused.focus(), Some((seat, h)));
    assert_eq!(plain.focus(), None);
    let [r0, a0] = plain.updates(0, h).unwrap_or([0, 0]);
    let [r1, a1] = focused.updates(0, h).unwrap();
    println!("first decision: plain {r0}/{a0}, focused {r1}/{a1}");
    assert!(r1 >= ITERATIONS && a1 >= ITERATIONS, "{r1} {a1}");
    assert!(r0 * 8 < ITERATIONS, "{r0}");
    let total = |s: &MultiSolve<Mark3Hands<Category>>| -> u64 {
        decisions_of(s, seat)
            .iter()
            .map(|&n| s.updates(n, h).map_or(0, |u| u[0]))
            .sum()
    };
    let (t0, t1) = (total(&plain), total(&focused));
    println!("every decision of seat {seat}: plain {t0}, focused {t1}");
    assert!(t1 > ITERATIONS + 10 * t0, "{t0} {t1}");
    // The focused solve is the same on three threads.
    let three = flop_solve_with(
        &bp,
        &MultiSettings {
            threads: 3,
            ..solve_settings()
        },
        Some(&fix),
    );
    assert_eq!(solve_hash(&three), solve_hash(&focused));
    assert_ne!(solve_hash(&focused), GOLDEN_SOLVE, "the focus changes the solve");
}

/// With bucket keys, every hand of the root's round but the focused one is known by its
/// Mark 3 bucket on the board: hands of a bucket share a row (and so their strategy), at the
/// focused seat's decisions and at the others'; the focused hand keeps its exact row.
#[test]
fn with_bucket_keys_the_other_hands_share_their_buckets_row() {
    let bp = blueprint();
    let plain = flop_solve(&bp, &solve_settings());
    let (seat, h) = focus_of(&plain);
    let fix = MultiFix {
        focus: Some((seat, h)),
        keys: RootKeys::Bucket,
        count: true,
    };
    let solve = flop_solve_with(&bp, &solve_settings(), Some(&fix));
    let game = solve.game();
    assert_eq!(game.root_keys(), RootKeys::Bucket);
    let board = game.board().to_vec();
    let later = Mark3Hands(Arc::clone(&bp));
    let exact = |n: u32, c: usize| MultiGame::<Mark3Hands<Category>>::key(n, 0, c as u32);
    for s in [seat, 0, 1] {
        let r = game.ranges().iter().find(|r| r.seat == s).unwrap();
        for &n in &decisions_of(&solve, s)[..2] {
            let m = solve.tree().num_actions(n);
            let mut by_bucket: std::collections::HashMap<u32, (u64, Vec<f64>)> = Default::default();
            for &c in &r.combos {
                let c = c as usize;
                let key = game.decision_key(n, c);
                if s == seat && c == h {
                    assert_eq!(key, exact(n, c), "the focused hand's exact row");
                    continue;
                }
                assert_ne!(key, exact(n, c), "seat {s} combo {c} by its bucket");
                let b = later.hand_id(combo_cards(c), &board);
                let mut row = vec![0.0; m];
                solve.average(n, c, &mut row);
                match by_bucket.get(&b) {
                    Some((k, first)) => {
                        assert_eq!(*k, key, "one row a bucket");
                        assert_eq!(*first, row, "one strategy a bucket");
                    }
                    None => {
                        by_bucket.insert(b, (key, row));
                    }
                }
            }
            let keys: std::collections::HashSet<u64> = by_bucket.values().map(|x| x.0).collect();
            assert_eq!(keys.len(), by_bucket.len(), "a row for each bucket");
            assert!(by_bucket.len() <= 9, "Category's nine buckets");
        }
    }
    // The focused hand's row still learns every iteration.
    let [r, a] = solve.updates(0, h).unwrap();
    assert!(r >= ITERATIONS && a >= ITERATIONS, "{r} {a}");
}

fn fixed(focus: bool, keys: RootKeys) -> MultiSix {
    MultiSix {
        focus,
        keys,
        ..multi()
    }
}

/// Seated in the match with the fix (S_fix, `mfocus=on&mkeys=bucket`, and `mfocus=on`
/// alone): every action legal (`match_hash`), the same match with a solve's threads at 1 and
/// at 3, and the rows the multiway solves were asked to play trained: fewer unmet, and at
/// least half in the counts' top classes (10 updates or more), where every one of the plain
/// search's is in the lowest. (A deeper row on a line the opponents' sampled play seldom
/// takes still learns less: DESIGN 4.)
#[test]
fn the_fixed_agent_plays_legally_repeats_and_plays_trained_rows() {
    let bp = blueprint();
    let rows = |m: MultiSix| {
        let agent = Arc::new(Search6::new(
            Arc::clone(&bp),
            None,
            settings(Multiway::Search(m)),
        ));
        let agents = vec![
            strategy_agent("search6", Arc::clone(&agent)),
            strategy_agent("mark3", Arc::clone(&bp)),
            arena::bots::builtin("call").unwrap(),
        ];
        let mut config = MatchConfig::new(&[0, 1, 1, 2], DEALS, 7);
        config.stack = STACK;
        config.threads = 1;
        let report = run_match(&config, &agents).unwrap();
        for r in &report.results {
            assert_eq!(r.illegal_actions, 0);
        }
        agent.take_counts()
    };
    let plain = rows(multi());
    println!("plain: {:?}", plain.row_updates);
    for (focus, keys) in [(true, RootKeys::Bucket), (true, RootKeys::Exact)] {
        let one = fixed(focus, keys);
        let (bits, counts) = match_hash(&bp, Multiway::Search(one));
        let (bits3, counts3) = match_hash(
            &bp,
            Multiway::Search(MultiSix {
                threads: 3,
                ..one
            }),
        );
        assert_eq!((&bits, &counts), (&bits3, &counts3), "{keys:?}");
        let c = rows(one);
        println!("{keys:?}: {counts} {:?}", c.row_updates);
        let asked: u64 = c.row_updates.iter().sum();
        assert_eq!(asked, c.multiway + c.unmet);
        assert!(asked > 0);
        assert!(c.unmet < plain.unmet, "{keys:?}: {} {}", c.unmet, plain.unmet);
        let top = c.row_updates[3] + c.row_updates[4];
        assert!(2 * top >= asked, "{keys:?}: {:?}", c.row_updates);
    }
    let asked: u64 = plain.row_updates.iter().sum();
    assert_eq!(asked, plain.multiway + plain.unmet);
    assert_eq!(asked, plain.row_updates[0], "{:?}", plain.row_updates);
}

fn probs_of<S: Strategy + ?Sized>(s: &S, state: &State, hole: [Card; 2]) -> Vec<(Action, f64)> {
    let mut out = ActionProbs::new();
    s.action_probs(&PublicState::new(state), hole, &mut out);
    out.as_slice().to_vec()
}

/// At `state`, the range answer for every action some hand plays (and a fold or check, asked
/// before the plays when `range_first`) is each hand's own probability, exactly; returns the
/// largest gap. As `tests/six_multi.rs` asks it, on fewer hands (each needs its own solves).
fn reads_as_it_plays<S: Strategy + ?Sized>(agent: &S, state: &State, range_first: bool) -> f64 {
    let public = PublicState::new(state);
    let hands: Vec<[Card; 2]> = (0..NUM_COMBOS)
        .step_by(if cfg!(debug_assertions) { 211 } else { 67 })
        .map(combo_cards)
        .filter(|h| state.board().iter().all(|b| !h.contains(b)))
        .collect();
    let range = |action: Action| {
        let mut out = vec![f64::NAN; hands.len()];
        agent.action_prob_for_range(&public, action, &hands, &mut out);
        out
    };
    let legal = state.legal_actions();
    let first = range_first.then(|| {
        let a = if legal.fold {
            Action::Fold
        } else {
            Action::Check
        };
        (a, range(a))
    });
    let plays: Vec<Vec<(Action, f64)>> = hands.iter().map(|&h| probs_of(agent, state, h)).collect();
    let mut asked = Vec::new();
    if legal.fold {
        asked.push(Action::Fold);
    }
    for &(a, _) in plays.iter().flatten() {
        if !asked.contains(&a) {
            asked.push(a);
        }
    }
    let check = |a: Action, got: &[f64]| {
        let mut gap = 0.0f64;
        for ((hand, play), &read) in hands.iter().zip(&plays).zip(got) {
            let p = play.iter().find(|x| x.0 == a).map_or(0.0, |x| x.1);
            assert!(
                (read - p).abs() <= 1e-12,
                "{a:?} with {hand:?} after {:?}: read {read}, played {p}",
                state.history()
            );
            gap = gap.max((read - p).abs());
        }
        gap
    };
    let mut gap = 0.0f64;
    for &a in &asked {
        gap = gap.max(check(a, &range(a)));
    }
    if let Some((a, got)) = first {
        gap = gap.max(check(a, &got));
    }
    gap
}

/// A legal action of any size.
fn random_action(state: &State, rng: &mut Rng) -> Action {
    let legal = state.legal_actions();
    loop {
        match rng.below(4) {
            0 if legal.fold => return Action::Fold,
            1 if legal.check => return Action::Check,
            1 if legal.call.is_some() => return Action::Call,
            2 | 3 => {
                if let Some(r) = legal.raise {
                    let to = match rng.below(3) {
                        0 => r.min_to,
                        1 => r.max_to,
                        _ => r.min_to + rng.below((r.max_to - r.min_to + 1) as usize) as u32,
                    };
                    return Action::RaiseTo(to);
                }
            }
            _ => {}
        }
    }
}

/// What a range question (LBR6's, A6's condition) reads of S_fix is what it plays, hand by
/// hand: in multiway rounds (each hand's own focused solve), in the rounds after them (the
/// ranges and solves that read a focused round, by hand) and in pots of two, after actions
/// on and off its menu, whether a range question or a play ran the solves.
#[test]
fn what_a_range_question_reads_of_s_fix_is_what_it_plays() {
    let bp = blueprint();
    let agent = Search6::new(
        Arc::clone(&bp),
        None,
        settings(Multiway::Search(fixed(true, RootKeys::Bucket))),
    );
    let mut rng = Rng::new(13);
    let (mut decisions, mut multiway, mut after) = (0, 0, 0);
    for seed in 0..6 {
        let mut s = flop_of_three(20 + seed);
        let mut seen_multi = false;
        while let Some(seat) = s.current_player() {
            let public = PublicState::new(&s);
            reads_as_it_plays(&agent, &s, decisions % 2 == 0);
            let m = agent.searched(&public).is_some_and(|g| {
                matches!(g, search::table::Subgame::Multiway(_))
            });
            multiway += m as usize;
            seen_multi |= m;
            after += (seen_multi && s.street() != Street::Flop) as usize;
            decisions += 1;
            // Its own play, a check or call (so that later rounds come), or any legal action.
            let legal = s.legal_actions();
            let action = match decisions % 3 {
                0 => random_action(&s, &mut rng),
                1 if legal.check => Action::Check,
                1 if legal.call.is_some() => Action::Call,
                _ => {
                    let mine = probs_of(&agent, &s, s.hole_cards(seat));
                    let w: Vec<f64> = mine.iter().map(|x| x.1).collect();
                    mine[rng.sample(&w)].0
                }
            };
            s.apply(action).unwrap();
        }
    }
    let c = agent.take_counts();
    println!("{decisions} decisions, {multiway} in multiway rounds, {after} after one: {c:?}");
    assert!(decisions > 8 && multiway > 4 && after > 0 && c.multiway > 4, "{c:?}");
}

/// The name's options: `mfocus=on|off` and `mkeys=exact|bucket` set what they name (only
/// with the multiway search on), appear in the label when not the defaults and read back the
/// same; bad values, and the focus with L3's X (`adapt=on`), are refused.
#[test]
fn the_names_options_set_the_fix() {
    let n = Named::parse("/m/v.bps?multi=average&mkeys=bucket&mfocus=on").unwrap();
    let Multiway::Search(m) = n.settings.multiway else {
        panic!("the multiway search");
    };
    assert!(m.focus);
    assert_eq!(m.keys, RootKeys::Bucket);
    let label = n.label();
    assert_eq!(label, "search6:v.bps?multi=average&mfocus=on&mkeys=bucket");
    let again = Named::parse(label.strip_prefix(PREFIX).unwrap()).unwrap();
    assert_eq!(again.settings.multiway, n.settings.multiway);
    // The defaults: named or not, the plan's and out of the label.
    for name in ["v.bps?multi=final", "v.bps?multi=final&mfocus=off&mkeys=exact"] {
        let n = Named::parse(name).unwrap();
        let Multiway::Search(m) = n.settings.multiway else {
            panic!("the multiway search");
        };
        assert_eq!((m.focus, m.keys), (false, RootKeys::Exact));
        assert_eq!(n.label(), "search6:v.bps?multi=final");
    }
    let refused = |name: &str| Named::parse(name).expect_err(name);
    assert!(refused("v.bps?mfocus=on").contains("needs multi="));
    assert!(refused("v.bps?mkeys=bucket").contains("needs multi="));
    assert!(refused("v.bps?multi=average&mfocus=yes").contains("on or off"));
    assert!(refused("v.bps?multi=average&mkeys=combo").contains("exact or bucket"));
    assert!(refused("v.bps?multi=average&mfocus=on&adapt=on").contains("adapt=on"));
    // The bucket keys alone are allowed with X (only the focus needs the hand).
    assert!(Named::parse("v.bps?multi=average&mkeys=bucket&adapt=on").is_ok());
}
