//! Phase 8b, S4a: Mark 4's agent `search6` with two-player search only (the plan's variant
//! V1). Before the flop and in pots of three or more it plays Mark 3 exactly; in a pot of two
//! it plays a solve that is S2's solve of the table's pot, bit for bit, with the ranges the
//! plan says (Mark 3's reading of every action, the searcher's own by its solves); an
//! off-menu bet is added and the round solved again with the searcher's decision frozen; and
//! seated in the arena it plays only legal actions and repeats a match exactly on any number
//! of threads.

use std::sync::Arc;
use std::time::Duration;

use abstract_game::{preflop_class, Bucketer, Card, Menus, Size, Street, TableGame, TableMenus};
use arena::{run_match, MatchConfig};
use blueprint::{Load, ReadRules, StrategyFile, TableBlueprint};
use cfr::{Mccfr, MccfrConfig, Rng, Sampling, Solver};
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Config, Deal as Cards, Rake, State};
use search::cards::{combo_index, NUM_COMBOS};
use search::leaf::{
    build_reference, BuildConfig, Header, LeafGame, LeafTables, LeafValues, Start, BOTH_LANES,
    MODICUM_LANES,
};
use search::play::strategy_agent;
use search::six::{table_key, Limit, LimitCounts, Multiway, Search6, SixSettings};
use search::solve::{solve_street_with, Extras, Inputs, LeafChoice, Settings, StreetSolve};
use search::street::{find_action, pot_seats, Kind};
use search::table::{ranges_at, ActionModel, Subgame, TableRanges};
use search::table_leaf::TableLeaves;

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

fn table_game() -> TableGame<Category> {
    TableGame::new(PLAYERS, STACK_BB, &menus(), Category, 1 << 22).unwrap()
}

/// Mark 3 here: a table blueprint of four at 20 big blinds, trained briefly on one thread.
fn trained() -> TableBlueprint<Category> {
    let iterations = if cfg!(debug_assertions) { 300 } else { 3_000 };
    let mut solver = Mccfr::new(table_game(), MccfrConfig::new(Sampling::External, 5));
    solver.run(iterations);
    let file = StrategyFile::from_table_solver(&solver, None, None, 0.0).file;
    TableBlueprint::new(table_game(), file).unwrap()
}

fn blueprint() -> Arc<TableBlueprint<Category>> {
    Arc::new(trained())
}

/// Leaf tables of `bp`'s two-player turn starts, built in memory (both players choosing).
fn tables(bp: &TableBlueprint<Category>) -> Arc<LeafTables> {
    tables_with(bp, BOTH_LANES)
}

/// [`tables`] with `lanes` lanes.
fn tables_with(bp: &TableBlueprint<Category>, lanes: usize) -> Arc<LeafTables> {
    let leaves = TableLeaves::new(bp, Start::Turn);
    let nodes = leaves.leaf_nodes(Start::Turn);
    let config = BuildConfig {
        deals: if cfg!(debug_assertions) { 300 } else { 2_000 },
        seed: 5,
        block: 1_000,
        lanes,
        start: Start::Turn,
        rake: Rake::NONE,
    };
    let q = build_reference(&leaves, &nodes, &config);
    let header = Header {
        nodes: nodes.clone(),
        buckets: leaves.leaf_cells(Start::Turn),
        start: Start::Turn,
        lanes,
        deals: config.deals,
        seed: config.seed,
        bias: search::leaf::BIAS,
        prior_deals: search::leaf::PRIOR_DEALS,
        strategy: "in memory".into(),
        strategy_hash: "0".into(),
        cell_deals: [0; 3],
        seconds: 0.0,
        rake: None,
        groups: None,
        cells: None,
    };
    Arc::new(LeafTables::new(header, q))
}

/// The gate agent's settings at small iteration counts.
fn settings() -> SixSettings {
    SixSettings {
        two: Settings {
            flop_iterations: 60,
            turn_iterations: 40,
            river_iterations: 200,
            flop_parallel: false,
            leaf_choice: LeafChoice::Both,
            ..Settings::default()
        },
        multiway: Multiway::Blueprint,
        limit: Limit::default(),
    }
}

/// Four at the table, 20 big blinds each, the button in seat 2 (the small blind 3, the big
/// blind 0; seat 1 acts first before the flop), dealt from `seed`.
fn hand(seed: u64) -> State {
    let config = Config::new(&[STACK; PLAYERS], 50, 100, 0, 2).unwrap();
    State::new(&config, Cards::from_seed(seed, PLAYERS, 2)).unwrap()
}

/// The actions of decision `node` of a solve's tree.
fn actions_at(solve: &StreetSolve, node: usize) -> Vec<Action> {
    match &solve.tree.nodes[node].kind {
        Kind::Decision { actions, .. } => actions.clone(),
        _ => panic!("not a decision"),
    }
}

fn probs_of<S: Strategy + ?Sized>(s: &S, state: &State, hole: [Card; 2]) -> Vec<(Action, f64)> {
    let mut out = ActionProbs::new();
    s.action_probs(&PublicState::new(state), hole, &mut out);
    out.as_slice().to_vec()
}

/// The solve S2 runs on the table's pot of two at the start of `state`'s round, with the
/// round's ranges for the two seats.
fn direct_solve(
    bp: &TableBlueprint<Category>,
    tables: &LeafTables,
    settings: &Settings,
    start: &State,
    ranges: &TableRanges,
) -> StreetSolve {
    let seats = pot_seats(start);
    let inputs = Inputs {
        start,
        board: start.board(),
        weights: [ranges.seat(seats[0]), ranges.seat(seats[1])],
        extras: Vec::new(),
        frozen: Vec::new(),
        searcher: 0,
    };
    solve_street_with(
        bp,
        Some(tables),
        &Extras::default(),
        bp.game().menus(),
        settings,
        &inputs,
        None,
    )
    .unwrap()
}

#[test]
fn mark_3_plays_before_the_flop_and_in_pots_of_three_or_more() {
    let bp = blueprint();
    let agent = Search6::new(Arc::clone(&bp), Some(tables(&bp)), settings());
    let mut rng = Rng::new(3);
    let (mut by_mark_3, mut multiway, mut searched) = (0, 0, 0);
    for seed in 0..60 {
        let mut s = hand(seed);
        while let Some(seat) = s.current_player() {
            let public = PublicState::new(&s);
            let hole = s.hole_cards(seat);
            let mine = probs_of(&agent, &s, hole);
            match agent.searched(&public) {
                None => {
                    assert_eq!(mine, probs_of(&*bp, &s, hole), "Mark 3 plays here");
                    assert!(agent.plan(&public).is_none());
                    by_mark_3 += 1;
                    if public.street() != Street::Preflop {
                        multiway += 1;
                    }
                }
                Some(sub) => {
                    assert_eq!(sub, Subgame::TwoPlayer);
                    assert!(agent.plan(&public).is_some());
                    searched += 1;
                }
            }
            let total: f64 = mine.iter().map(|x| x.1).sum();
            assert!((total - 1.0).abs() < 1e-9);
            let legal = s.legal_actions();
            for &(a, _) in &mine {
                assert!(legal.allows(a), "{a:?} at {:?}", s.history());
            }
            // Every other hand everyone calls before the flop, so that pots of four see it.
            let w: Vec<f64> = mine.iter().map(|x| x.1).collect();
            let action = if public.street() == Street::Preflop && seed % 2 == 0 {
                if legal.allows(Action::Call) {
                    Action::Call
                } else {
                    Action::Check
                }
            } else {
                mine[rng.sample(&w)].0
            };
            s.apply(action).unwrap();
        }
    }
    println!("{by_mark_3} decisions by Mark 3 ({multiway} after the flop), {searched} searched");
    assert!(by_mark_3 > 100 && multiway > 20 && searched > 20);
}

#[test]
fn a_pot_of_two_is_solved_as_s2_solves_it_with_the_plans_ranges() {
    let bp = blueprint();
    let leaf = tables(&bp);
    let settings = settings();
    let agent = Search6::new(Arc::clone(&bp), Some(Arc::clone(&leaf)), settings.clone());
    // Seat 1 opens, the button and the small blind fold, the big blind calls: a pot of two,
    // the small blind's 50 chips dead, the big blind (seat 0) out of position.
    let mut s = hand(17);
    for a in [
        Action::RaiseTo(300),
        Action::Fold,
        Action::Fold,
        Action::Call,
    ] {
        s.apply(a).unwrap();
    }
    assert_eq!(pot_seats(&s), [0, 1]);
    let flop = s.clone();
    let public = PublicState::new(&flop);
    let by_mark_3 = |_: Street, _: usize| -> &dyn ActionModel { &*bp };
    let flop_ranges = ranges_at(&public, Street::Flop, by_mark_3).ranges;
    assert_eq!(*agent.round_ranges(&public, Street::Flop, 0), flop_ranges);
    let want = direct_solve(&bp, &leaf, &settings.two, &flop, &flop_ranges);
    let plan = agent.plan(&public).unwrap();
    assert_eq!(plan.node, 0);
    assert_eq!(plan.player, 0);
    assert_eq!(
        plan.solve.strategy, want.strategy,
        "the flop solve, bit for bit"
    );
    assert_eq!(plan.solve.combos, want.combos);

    // The big blind checks, seat 1 bets the menu's bet, the big blind calls: the turn.
    assert!(actions_at(&want, 0).contains(&Action::Check));
    s.apply(Action::Check).unwrap();
    let after_check = want.tree.walk(&[Action::Check]).unwrap();
    let bet = actions_at(&want, after_check)
        .into_iter()
        .find(|a| matches!(a, Action::RaiseTo(_)))
        .unwrap();
    let before_bet = s.clone();
    s.apply(bet).unwrap();
    s.apply(Action::Call).unwrap();
    assert_eq!(s.street(), Street::Turn);

    // The turn's ranges: the big blind's by its flop solve's strategy at its two actions, seat
    // 1's by Mark 3's reading of its bet.
    let turn = PublicState::new(&s);
    let mut expect = flop_ranges.clone();
    let own = |node: usize, action: Action, w: &mut [f64]| {
        let Kind::Decision { actions, .. } = &want.tree.nodes[node].kind else {
            panic!("a decision")
        };
        let i = find_action(&want.tree.nodes[node].state, actions, action).unwrap();
        for (c, x) in w.iter_mut().enumerate() {
            if *x > 0.0 {
                *x *= match want.position(0, c) {
                    Some(pos) => want.row(node, pos)[i] as f64,
                    None => 0.0,
                };
            }
        }
    };
    own(0, Action::Check, expect.seat_mut(0));
    expect.update(&PublicState::new(&before_bet), bet, &*bp);
    let call_node = want.tree.walk(&[Action::Check, bet]).unwrap();
    own(call_node, Action::Call, expect.seat_mut(0));
    expect.remove_cards(&s.board()[..4]);
    let got = agent.round_ranges(&turn, Street::Turn, 0);
    assert_eq!(*got, expect, "the turn's ranges");
    // The big blind's own hand stayed in its range.
    assert!(got.weight(0, s.hole_cards(0)) > 0.0);

    // And the turn is S2's solve of the pot with those ranges.
    let want_turn = direct_solve(&bp, &leaf, &settings.two, &s, &expect);
    let plan = agent.plan(&turn).unwrap();
    assert_eq!(
        plan.solve.strategy, want_turn.strategy,
        "the turn solve, bit for bit"
    );
    // The agent plays the solve's row for its hand.
    let hole = s.hole_cards(0);
    let pos = want_turn
        .position(0, combo_index(hole[0], hole[1]))
        .unwrap();
    let row = want_turn.row(0, pos);
    let mine = probs_of(&agent, &s, hole);
    let actions = actions_at(&want_turn, 0);
    let total: f32 = row.iter().sum();
    for (a, p) in actions.iter().zip(row) {
        let got = mine.iter().find(|x| x.0 == *a).map_or(0.0, |x| x.1);
        assert!(
            (got - (*p / total) as f64).abs() < 1e-6,
            "{a:?}: {got} against {p}"
        );
    }
}

/// The leaf options a `search6:` name sets (`seat6`): who picks at the flop's leaves and how
/// the tables hold their values reach a pot of two's solve as they reach S2's, bit for bit, and
/// each changes it. With the opponent alone choosing, 16-lane tables give the solve 7-lane
/// tables give.
#[test]
fn the_leaf_choice_and_values_reach_the_solve_and_16_lanes_serve_the_opponents_choice() {
    let bp = blueprint();
    let sixteen = tables(&bp);
    // The pot of two of the test above, at the flop.
    let mut s = hand(17);
    for a in [
        Action::RaiseTo(300),
        Action::Fold,
        Action::Fold,
        Action::Call,
    ] {
        s.apply(a).unwrap();
    }
    assert_eq!(pot_seats(&s), [0, 1]);
    let public = PublicState::new(&s);
    let by_mark_3 = |_: Street, _: usize| -> &dyn ActionModel { &*bp };
    let ranges = ranges_at(&public, Street::Flop, by_mark_3).ranges;
    let flop_solve = |choice: LeafChoice, values: LeafValues, tables: &LeafTables| {
        let mut set = settings();
        set.two.leaf_choice = choice;
        set.two.leaf_values = values;
        let held = Arc::new(tables.to_precision(values));
        assert_eq!(held.precision(), values);
        let agent = Search6::new(Arc::clone(&bp), Some(Arc::clone(&held)), set.clone());
        let plan = agent.plan(&public).unwrap();
        let want = direct_solve(&bp, &held, &set.two, &s, &ranges);
        assert_eq!(
            plan.solve.strategy, want.strategy,
            "{choice:?}, {values:?}: S2's solve, bit for bit"
        );
        want.strategy
    };
    let gate = flop_solve(LeafChoice::Both, LeafValues::F32, &sixteen);
    let c = flop_solve(LeafChoice::Both, LeafValues::F16, &sixteen);
    let b = flop_solve(LeafChoice::Opponent, LeafValues::F32, &sixteen);
    let bc = flop_solve(LeafChoice::Opponent, LeafValues::F16, &sixteen);
    assert_ne!(c, gate, "f16 values change the solve");
    assert_ne!(b, gate, "the opponent alone choosing changes the solve");
    assert_ne!(bc, b);
    // 7-lane tables, built on the same deals: the opponent's choice is the same solve.
    let seven = tables_with(&bp, MODICUM_LANES);
    assert_eq!(seven.header.lanes, MODICUM_LANES);
    assert_eq!(
        flop_solve(LeafChoice::Opponent, LeafValues::F32, &seven),
        b,
        "16 lanes hold the 7"
    );
    assert_eq!(
        flop_solve(LeafChoice::Opponent, LeafValues::F16, &seven),
        bc
    );
}

#[test]
fn r0s_read_rules_reach_mark_3s_play_every_range_and_the_solve() {
    // R0 (ROADMAP 4.1): Mark 3 with `never-all-in`. The searcher reads every action through
    // its blueprint, so the rule set on the blueprint reaches Mark 3's play before the flop,
    // the ranges every round starts from, and so the solves.
    let plain = blueprint();
    let rules = ReadRules {
        never_all_in: true,
        ..ReadRules::default()
    };
    let r0 = Arc::new(trained().with_read_rules(rules));
    let leaf = tables(&r0);
    let settings = settings();
    let agent = Search6::new(Arc::clone(&r0), Some(Arc::clone(&leaf)), settings.clone());
    // Seat 1 opens between the menu's open (3 big blinds) and all in (20), to the first size
    // the default reading takes as the all-in (the mapping's draw is a hash of the public
    // state), which the rule reads as the open.
    let mut s = (4..20)
        .map(|bb| {
            let mut s = hand(17);
            s.apply(Action::RaiseTo(bb * 100)).unwrap();
            s
        })
        .find(|s| {
            let public = PublicState::new(s);
            plain.reading(&public).1 != r0.reading(&public).1
        })
        .expect("an open the rule reads otherwise");
    let mut differs = 0;
    for a in [Action::Fold, Action::Fold, Action::Call] {
        let seat = s.current_player().unwrap();
        // The seat's own hand, a pair of deuces and a pair of aces.
        for hole in [s.hole_cards(seat), [0, 1], [48, 49]] {
            let mine = probs_of(&agent, &s, hole);
            assert_eq!(mine, probs_of(&*r0, &s, hole), "R0 plays before the flop");
            differs += (mine != probs_of(&*plain, &s, hole)) as usize;
        }
        s.apply(a).unwrap();
    }
    assert!(differs > 0, "the rule changes the play after the open");
    assert_eq!(pot_seats(&s), [0, 1]);
    let flop = s.clone();
    let public = PublicState::new(&flop);
    let by_r0 = |_: Street, _: usize| -> &dyn ActionModel { &*r0 };
    let by_plain = |_: Street, _: usize| -> &dyn ActionModel { &*plain };
    let want = ranges_at(&public, Street::Flop, by_r0).ranges;
    assert_eq!(*agent.round_ranges(&public, Street::Flop, 0), want);
    assert_ne!(
        want.seat(1),
        ranges_at(&public, Street::Flop, by_plain).ranges.seat(1),
        "the opener's range is read through the rule"
    );
    let direct = direct_solve(&r0, &leaf, &settings.two, &flop, &want);
    let plan = agent.plan(&public).unwrap();
    assert_eq!(
        plan.solve.strategy, direct.strategy,
        "the flop solve, bit for bit"
    );
}

#[test]
fn an_off_menu_bet_is_added_and_the_round_solved_again() {
    let bp = blueprint();
    let agent = Search6::new(Arc::clone(&bp), Some(tables(&bp)), settings());
    let mut s = hand(29);
    for a in [
        Action::RaiseTo(300),
        Action::Fold,
        Action::Fold,
        Action::Call,
    ] {
        s.apply(a).unwrap();
    }
    let first = agent.plan(&PublicState::new(&s)).unwrap();
    // The big blind checks; seat 1 bets a third of the pot, which the menu (three quarters,
    // all in) doesn't have.
    s.apply(Action::Check).unwrap();
    let third = s.max_bet() + s.pot() / 3;
    assert_eq!(
        first
            .solve
            .tree
            .walk(&[Action::Check, Action::RaiseTo(third)]),
        Err(1)
    );
    s.apply(Action::RaiseTo(third)).unwrap();
    let again = agent.plan(&PublicState::new(&s)).unwrap();
    assert_eq!(again.solve.extras.len(), 1);
    assert_eq!(again.solve.extras[0].path, vec![Action::Check]);
    assert_eq!(again.solve.extras[0].action, Action::RaiseTo(third));
    assert_eq!(
        again
            .solve
            .tree
            .walk(&[Action::Check, Action::RaiseTo(third)]),
        Ok(again.node)
    );
    // The big blind's check is frozen to the strategy it played it with.
    for c in 0..NUM_COMBOS {
        let (a, b) = (first.solve.position(0, c), again.solve.position(0, c));
        assert_eq!(a, b);
        if let Some(pos) = a {
            assert_eq!(
                first.solve.row(0, pos),
                again.solve.row(0, pos),
                "combo {c}"
            );
        }
    }
}

#[test]
fn seated_in_the_arena_it_plays_legal_actions_and_repeats_a_match_exactly() {
    let bp = blueprint();
    let leaf = tables(&bp);
    let make = || {
        let agent = Arc::new(Search6::new(
            Arc::clone(&bp),
            Some(Arc::clone(&leaf)),
            settings(),
        ));
        vec![
            strategy_agent("search6", agent),
            strategy_agent("mark3", Arc::clone(&bp)),
        ]
    };
    let mut config = MatchConfig::new(
        &[0, 1, 1, 1],
        if cfg!(debug_assertions) { 3 } else { 12 },
        7,
    );
    config.stack = STACK;
    config.threads = 1;
    let a = run_match(&config, &make()).unwrap();
    config.threads = 3;
    let b = run_match(&config, &make()).unwrap();
    for (x, y) in a.results.iter().zip(&b.results) {
        assert_eq!(x.illegal_actions, 0);
        assert_eq!(x.hands, y.hands);
        assert_eq!(
            x.bb_per_100.to_bits(),
            y.bb_per_100.to_bits(),
            "{}",
            x.agent
        );
    }
    println!(
        "search6 against three Mark 3: {:.1} bb/100 over {} hands",
        a.results[0].bb_per_100, a.results[0].hands
    );
}

/// `leaf-of=FILE`: another run of the same tree may lend its leaf tables, another tree may not.
#[test]
fn leaf_tables_come_only_from_a_file_of_the_same_tree() {
    let dir = std::env::temp_dir().join(format!("search-leaf-of-{}", std::process::id()));
    std::fs::create_dir_all(&dir).unwrap();
    let saved = |name: &str, stack: u32, seed: u64| {
        let game = TableGame::new(PLAYERS, stack, &menus(), Category, 1 << 22).unwrap();
        let mut solver = Mccfr::new(game, MccfrConfig::new(Sampling::External, seed));
        solver.run(20);
        let path = dir.join(name);
        StrategyFile::from_table_solver(&solver, None, None, 0.0).file.save(&path).unwrap();
        path
    };
    let (new, old, deeper) = (saved("new.bps", 20, 1), saved("old.bps", 20, 2), saved("deeper.bps", 25, 1));
    let open = |of: &std::path::Path| {
        Search6::open_with_leaf_of(&new, None, None, Some(of), None, ReadRules::default(), SixSettings::gate(), Load::Read)
            .err()
            .unwrap()
            .to_string()
    };
    // The same tree gets past the check, and then its own leaf tables are looked for.
    let e = open(&old);
    assert!(e.contains("old.bps.leaf") && e.contains("no leaf tables"), "{e}");
    let e = open(&deeper);
    assert!(e.contains("deeper.bps") && e.contains("another tree"), "{e}");
    std::fs::remove_dir_all(&dir).unwrap();
}

#[test]
fn loading_needs_the_leaf_tables_and_no_preflop_search() {
    let missing = std::path::Path::new("/nonexistent/mark3.strategy");
    let e = Search6::open(
        missing,
        None,
        None,
        ReadRules::default(),
        SixSettings::gate(),
        Load::Read,
    )
    .err()
    .unwrap();
    assert_eq!(e.kind(), std::io::ErrorKind::NotFound);
    assert!(e.to_string().contains("no leaf tables"), "{e}");
    let mut s = SixSettings::gate();
    s.two.preflop = Some(Default::default());
    let e = Search6::open(missing, None, None, ReadRules::default(), s, Load::Read)
        .err()
        .unwrap();
    assert_eq!(e.kind(), std::io::ErrorKind::InvalidInput);
    // The gate's settings are Phase 7's gate agent's.
    let g = SixSettings::gate();
    assert_eq!(g.two.leaf_choice, LeafChoice::Both);
    assert_eq!(
        (
            g.two.flop_iterations,
            g.two.turn_iterations,
            g.two.river_iterations
        ),
        (400, 300, 1000)
    );
    assert_eq!(g.two.prune, 1e-3);
    assert_eq!(g.multiway, Multiway::Blueprint);
    assert_eq!(g.limit, Limit::default());
    assert_eq!(
        (g.limit.work, g.limit.clock, g.limit.min_iterations),
        ([None; 3], None, 32)
    );
}

#[test]
fn the_cache_key_names_every_seats_stack() {
    let a = Config::new(&[2_000, 2_000, 2_000, 2_000], 50, 100, 0, 2).unwrap();
    let b = Config::new(&[2_000, 2_000, 2_000, 1_900], 50, 100, 0, 2).unwrap();
    let sa = State::new(&a, Cards::from_seed(1, PLAYERS, 2)).unwrap();
    let sb = State::new(&b, Cards::from_seed(1, PLAYERS, 2)).unwrap();
    let ka = table_key(&PublicState::new(&sa), 0, Street::Preflop);
    let kb = table_key(&PublicState::new(&sb), 0, Street::Preflop);
    assert_ne!(ka, kb);
}

// S4c: Kevin's 10 s limit on the solves of pots of two (the plan's 2.3).

/// Seat 1 opens, the button and the small blind fold, the big blind calls: the flop of a pot
/// of two, the big blind (seat 0) to act.
fn flop_of_two(seed: u64) -> State {
    let mut s = hand(seed);
    for a in [
        Action::RaiseTo(300),
        Action::Fold,
        Action::Fold,
        Action::Call,
    ] {
        s.apply(a).unwrap();
    }
    s
}

/// The test's settings with the flop run to its cap (no exploitability target), so that a
/// work cap is what stops it.
fn flop_to_cap(limit: Limit) -> SixSettings {
    let mut s = settings();
    s.two.flop_target = 0.0;
    s.limit = limit;
    s
}

#[test]
fn a_work_cap_cuts_a_solve_to_the_iterations_it_pays_for() {
    let bp = blueprint();
    let leaf = tables(&bp);
    let flop = flop_of_two(17);
    let public = PublicState::new(&flop);
    let hole = flop.hole_cards(0);
    let free = Search6::new(
        Arc::clone(&bp),
        Some(Arc::clone(&leaf)),
        flop_to_cap(Limit::default()),
    );
    let full = free.plan(&public).unwrap().solve;
    assert_eq!(full.iterations, 60);
    assert!(!full.work_capped && !full.clock_stopped);
    let unit = full.work / 60;
    assert_eq!(full.work, 60 * unit);
    assert_eq!(
        unit,
        (full.solver_nodes * (full.combos[0].len() + full.combos[1].len())) as u64
    );

    // A cap that pays for 40 iterations and a bit: the solve is the one with 40.
    let capped = Limit {
        work: [Some(40 * unit + unit / 2), None, None],
        ..Limit::default()
    };
    let agent = Search6::new(
        Arc::clone(&bp),
        Some(Arc::clone(&leaf)),
        flop_to_cap(capped),
    );
    let mine = probs_of(&agent, &flop, hole);
    let plan = agent.plan(&public).unwrap();
    assert_eq!(plan.solve.iterations, 40);
    assert!(plan.solve.work_capped);
    assert_eq!(plan.solve.work, 40 * unit);
    let mut forty = flop_to_cap(Limit::default());
    forty.two.flop_iterations = 40;
    let want = Search6::new(Arc::clone(&bp), Some(Arc::clone(&leaf)), forty);
    assert_eq!(
        plan.solve.strategy,
        want.plan(&public).unwrap().solve.strategy
    );
    assert_eq!(mine, probs_of(&want, &flop, hole));
    assert_eq!(
        agent.take_counts(),
        LimitCounts {
            decisions: 1,
            searched: 1,
            work_capped: 1,
            heaviest_work: 40 * unit,
            solves: 1,
            ..LimitCounts::default()
        }
    );
    // The cap depends on nothing but the solve: a second agent plays the same.
    let again = Search6::new(
        Arc::clone(&bp),
        Some(Arc::clone(&leaf)),
        flop_to_cap(capped),
    );
    assert_eq!(probs_of(&again, &flop, hole), mine);

    // A cap the street's own cap is under changes nothing.
    let loose = Limit {
        work: [Some(1_000 * unit), Some(1), Some(1)],
        ..Limit::default()
    };
    let agent = Search6::new(Arc::clone(&bp), Some(Arc::clone(&leaf)), flop_to_cap(loose));
    let plan = agent.plan(&public).unwrap();
    assert_eq!(plan.solve.strategy, full.strategy);
    assert!(!plan.solve.work_capped);
}

#[test]
fn under_the_minimum_mark_3_plays_the_round_and_the_range_follows_it() {
    let bp = blueprint();
    let leaf = tables(&bp);
    let mut s = flop_of_two(17);
    let free = Search6::new(
        Arc::clone(&bp),
        Some(Arc::clone(&leaf)),
        flop_to_cap(Limit::default()),
    );
    let unit = free.plan(&PublicState::new(&s)).unwrap().solve.work / 60;
    // 31 iterations' work on the flop: one short of the minimum.
    let short = Limit {
        work: [Some(31 * unit + unit - 1), None, None],
        ..Limit::default()
    };
    let agent = Search6::new(Arc::clone(&bp), Some(Arc::clone(&leaf)), flop_to_cap(short));
    let hole = s.hole_cards(0);
    assert_eq!(
        probs_of(&agent, &s, hole),
        probs_of(&*bp, &s, hole),
        "Mark 3 plays"
    );
    assert!(agent.plan(&PublicState::new(&s)).is_none());
    // The big blind checks, seat 1 bets the pot, the big blind decides again: still Mark 3,
    // with no solve run.
    s.apply(Action::Check).unwrap();
    let bet = s.max_bet() + s.pot();
    s.apply(Action::RaiseTo(bet)).unwrap();
    assert_eq!(probs_of(&agent, &s, hole), probs_of(&*bp, &s, hole));
    assert_eq!(
        agent.take_counts(),
        LimitCounts {
            decisions: 2,
            fallback: 2,
            // The first decision's solve, stopped under its minimum; the second reads that.
            solves: 1,
            ..LimitCounts::default()
        }
    );
    // The big blind calls: on the turn its flop actions are read by Mark 3, as every other
    // action is, and its hand is still in its range.
    s.apply(Action::Call).unwrap();
    assert_eq!(s.street(), Street::Turn);
    let turn = PublicState::new(&s);
    let by_mark_3 = |_: Street, _: usize| -> &dyn ActionModel { &*bp };
    let want = ranges_at(&turn, Street::Turn, by_mark_3).ranges;
    let got = agent.round_ranges(&turn, Street::Turn, 0);
    assert_eq!(*got, want);
    assert!(got.weight(0, hole) > 0.0);
    // The turn has no cap: it is searched.
    assert!(agent.plan(&turn).is_some());
}

#[test]
fn the_clock_guard_falls_back_when_no_time_is_left_and_is_free_otherwise() {
    let bp = blueprint();
    let leaf = tables(&bp);
    let flop = flop_of_two(29);
    let hole = flop.hole_cards(0);
    let none_left = Limit {
        clock: Some(Duration::ZERO),
        ..Limit::default()
    };
    let agent = Search6::new(
        Arc::clone(&bp),
        Some(Arc::clone(&leaf)),
        flop_to_cap(none_left),
    );
    assert_eq!(probs_of(&agent, &flop, hole), probs_of(&*bp, &flop, hole));
    assert_eq!(agent.take_counts().fallback, 1);
    let free = Search6::new(
        Arc::clone(&bp),
        Some(Arc::clone(&leaf)),
        flop_to_cap(Limit::default()),
    );
    let hour = Limit {
        clock: Some(Duration::from_secs(3_600)),
        ..Limit::default()
    };
    let agent = Search6::new(Arc::clone(&bp), Some(Arc::clone(&leaf)), flop_to_cap(hour));
    assert_eq!(probs_of(&agent, &flop, hole), probs_of(&free, &flop, hole));
    let counts = agent.take_counts();
    assert_eq!(
        (counts.searched, counts.clock_stopped, counts.fallback),
        (1, 0, 0)
    );
}

#[test]
fn with_no_limit_every_searched_decision_is_counted_and_none_is_cut() {
    let bp = blueprint();
    let agent = Search6::new(Arc::clone(&bp), Some(tables(&bp)), settings());
    let mut rng = Rng::new(9);
    let mut decisions = 0;
    for seed in 0..12 {
        let mut s = flop_of_two(seed);
        while let Some(seat) = s.current_player() {
            let mine = probs_of(&agent, &s, s.hole_cards(seat));
            decisions += 1;
            let w: Vec<f64> = mine.iter().map(|x| x.1).collect();
            s.apply(mine[rng.sample(&w)].0).unwrap();
        }
    }
    let c = agent.take_counts();
    assert_eq!(c.decisions, decisions);
    assert!(c.searched > 10, "{c:?}");
    assert_eq!(
        (c.work_capped, c.clock_stopped, c.fallback, c.unsolved),
        (0, 0, 0, 0)
    );
    assert!(c.heaviest_work > 0);
    assert_eq!(agent.take_counts(), LimitCounts::default(), "taken");
}

/// A solve is counted where it runs, whatever asked for it: a range query that runs the
/// round's solve (as LBR6 asks before the searcher acts) counts the solve and no decision,
/// and the decision after it reuses that solve.
#[test]
fn a_solve_a_range_query_runs_is_counted_once() {
    let bp = blueprint();
    let agent = Search6::new(Arc::clone(&bp), Some(tables(&bp)), settings());
    let s = flop_of_two(5);
    let public = PublicState::new(&s);
    let hands = [s.hole_cards(0), s.hole_cards(1)];
    let mut p = [0.0; 2];
    agent.action_prob_for_range(&public, Action::Check, &hands, &mut p);
    let c = agent.take_counts();
    assert_eq!((c.decisions, c.solves), (0, 1), "{c:?}");
    probs_of(&agent, &s, s.hole_cards(0));
    assert!(agent.plan(&public).is_some());
    let c = agent.take_counts();
    assert_eq!((c.decisions, c.searched, c.solves), (1, 1, 0), "{c:?}");
}

/// `agent`'s range answers at `state` are its play, hand by hand: over every seventh combo
/// off the board, for each action any of them plays and for a fold when there is a bet to
/// call (the question LBR6 asks), the answer is each hand's own probability of the action,
/// to 1e-12 (Mark 3's range path rounds apart from its play, by about 1e-16). With
/// `range_first`, a range query runs before any play, and so runs any solve the decision
/// needs; otherwise the play runs it. The largest gap.
fn reads_as_it_plays<S: Strategy + ?Sized>(agent: &S, state: &State, range_first: bool) -> f64 {
    let public = PublicState::new(state);
    let hands: Vec<[Card; 2]> = (0..NUM_COMBOS)
        .step_by(7)
        .map(search::cards::combo_cards)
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

/// A legal action of any size: a fold, a check or call, or a raise (the minimum, all in, or
/// anything between), as LBR6's bets off the searcher's menu are.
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

/// What LBR6 reads of the searcher is what it plays, hand by hand. A6 (lbr6's `a6.rs`)
/// weights an opponent's possible hands by its range answers for the actions it took, so it
/// scores a searcher without bias only if those answers are its play; LBR6's own values rest
/// on the same answers. At every decision of hands played out, before the flop (Mark 3), in
/// pots of two (searched, after bets on and off its menu) and in pots of three or more
/// (Mark 3), the range answer is each hand's own probability of the action, exactly, whether
/// a range query or a play ran the round's solve.
#[test]
fn what_lbr6_reads_of_it_is_what_it_plays_hand_by_hand() {
    let bp = blueprint();
    let agent = Search6::new(Arc::clone(&bp), Some(tables(&bp)), settings());
    let mut rng = Rng::new(11);
    let (mut decisions, mut searched, mut multiway) = (0, 0, 0);
    let mut gap = 0.0f64;
    for seed in 0..24 {
        let mut s = hand(seed);
        while let Some(seat) = s.current_player() {
            let public = PublicState::new(&s);
            gap = gap.max(reads_as_it_plays(&agent, &s, decisions % 2 == 0));
            match agent.searched(&public) {
                Some(_) => searched += 1,
                None if public.street() != Street::Preflop => multiway += 1,
                None => {}
            }
            decisions += 1;
            let legal = s.legal_actions();
            // Every third hand everyone calls before the flop (pots of four see it); after
            // the flop every other decision is a bet of any size, as LBR6's are.
            let action = if public.street() == Street::Preflop && seed % 3 == 0 {
                if legal.allows(Action::Call) {
                    Action::Call
                } else {
                    Action::Check
                }
            } else if public.street() != Street::Preflop && decisions % 2 == 0 {
                random_action(&s, &mut rng)
            } else {
                let mine = probs_of(&agent, &s, s.hole_cards(seat));
                let w: Vec<f64> = mine.iter().map(|x| x.1).collect();
                mine[rng.sample(&w)].0
            };
            s.apply(action).unwrap();
        }
    }
    println!(
        "{decisions} decisions: {searched} searched, {multiway} by Mark 3 after the flop; \
         the largest gap {gap:e}"
    );
    assert!(decisions > 60 && searched > 10 && multiway > 5);
}

#[test]
fn a_work_cap_cuts_a_turn_solve_too() {
    let bp = blueprint();
    let leaf = tables(&bp);
    // The flop checks through: the big blind's turn, run to its cap of 40.
    let mut s = flop_of_two(17);
    s.apply(Action::Check).unwrap();
    s.apply(Action::Check).unwrap();
    assert_eq!(s.street(), Street::Turn);
    let public = PublicState::new(&s);
    let hole = s.hole_cards(0);
    let to_cap = |limit: Limit, turn_iterations: u32| {
        let mut settings = flop_to_cap(limit);
        settings.two.turn_target = 0.0;
        settings.two.turn_iterations = turn_iterations;
        Search6::new(Arc::clone(&bp), Some(Arc::clone(&leaf)), settings)
    };
    let full = to_cap(Limit::default(), 40).plan(&public).unwrap().solve;
    assert_eq!(full.iterations, 40);
    let unit = full.work / 40;
    assert_eq!(
        unit,
        (full.solver_nodes * (full.combos[0].len() + full.combos[1].len())) as u64
    );
    let capped = Limit {
        work: [None, Some(35 * unit + 1), None],
        ..Limit::default()
    };
    let agent = to_cap(capped, 40);
    let plan = agent.plan(&public).unwrap();
    assert_eq!((plan.solve.iterations, plan.solve.work_capped), (35, true));
    let want = to_cap(Limit::default(), 35);
    assert_eq!(
        plan.solve.strategy,
        want.plan(&public).unwrap().solve.strategy
    );
    assert_eq!(probs_of(&agent, &s, hole), probs_of(&want, &s, hole));
    // Under the minimum, Mark 3 plays the turn.
    let short = Limit {
        work: [None, Some(31 * unit), None],
        ..Limit::default()
    };
    let agent = to_cap(short, 40);
    assert_eq!(probs_of(&agent, &s, hole), probs_of(&*bp, &s, hole));
    assert_eq!(agent.take_counts().fallback, 1);
}
