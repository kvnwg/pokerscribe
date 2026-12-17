//! S1b Route L (`docs/research/runs/s1b/blueprint2/PLAN.md`, section 11, "the merged graph
//! through search"): search on a base with merged limps ([`Limp::Merged`]), whose table tree is
//! a graph where limp lines meet at the flop. On a small merged table blueprint:
//! - the leaf build finds each two-seat turn and flop start once (a table file keys one table a
//!   start; before, a start was found again by every line that met there, and the build
//!   refused the plan), and every line that meets at a start has the start's seats and pot;
//! - the leaf walk from a start is the real game's, whichever line reached it;
//! - the build in parts is the reference bit for bit, at turn and flop starts;
//! - the search agent's ranges through a merged limp line are the blueprint's reading of each
//!   action, its solve there is S2's bit for bit, two lines that meet at a turn start give
//!   their own ranges and a plan each, and seated in the arena it plays legal actions only and
//!   repeats a match exactly on any number of threads.

use std::collections::BTreeMap;
use std::sync::Arc;

use abstract_game::{
    preflop_class, table_root, Bucketer, Card, EvalRanker, Limp, Menus, Size, Street, TableGame,
    TableMenus, TableNext,
};
use arena::{run_match, MatchConfig};
use blueprint::{StrategyFile, TableBlueprint};
use cfr::{Mccfr, MccfrConfig, Rng, Sampling, Solver};
use lbr::PublicState;
use nlhe::{Action, Config, Deal as Cards, Rake, State};
use search::leaf::{
    biased, build_part, build_reference, lane_choices, BuildConfig, Deal, Header, LeafGame,
    LeafTables, Start, BOTH_LANES, MAX_LANES,
};
use search::play::strategy_agent;
use search::six::{Limit, Multiway, Search6, SixSettings};
use search::solve::{solve_street_with, Extras, Inputs, LeafChoice, Settings, StreetSolve};
use search::street::pot_seats;
use search::table::{ranges_at, ActionModel, TableRanges};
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

const PLAYERS: usize = 4;
const STACK_BB: u32 = 20;
const STACK: u32 = STACK_BB * 100;

/// Anyone may limp, and limp lines share their postflop trees (a graph).
fn menus() -> TableMenus {
    use Size::*;
    let mut m = TableMenus::from_menus(&Menus {
        streets: [
            vec![vec![Times(3.0), AllIn], vec![AllIn]],
            vec![vec![Pot(0.75), AllIn], vec![AllIn]],
            vec![vec![Pot(1.0), AllIn], vec![AllIn]],
            vec![vec![AllIn]],
        ],
        limp: true,
    });
    m.limp = Limp::Merged;
    m
}

fn table_game() -> TableGame<Category> {
    TableGame::new(PLAYERS, STACK_BB, &menus(), Category, 1 << 22).unwrap()
}

/// A merged table blueprint of four at 20 big blinds, trained briefly on one thread.
fn blueprint() -> Arc<TableBlueprint<Category>> {
    let iterations = if cfg!(debug_assertions) { 300 } else { 3_000 };
    let mut solver = Mccfr::new(table_game(), MccfrConfig::new(Sampling::External, 5));
    solver.run(iterations);
    let file = StrategyFile::from_table_solver(&solver, None, None, 0.0).file;
    Arc::new(TableBlueprint::new(table_game(), file).unwrap())
}

/// Every line of the real betting to a start of `street` with two seats in, by its decision
/// point: a start the graph's limp lines meet at has several.
fn two_seat_starts(
    bp: &TableBlueprint<Category>,
    street: Street,
) -> BTreeMap<u32, Vec<Vec<Action>>> {
    fn go(
        bp: &TableBlueprint<Category>,
        street: Street,
        id: u32,
        state: &State,
        line: &mut Vec<Action>,
        out: &mut BTreeMap<u32, Vec<Vec<Action>>>,
    ) {
        let tree = bp.game().tree();
        if state.street() == street {
            let n = state.num_players();
            if (0..n).filter(|&s| !state.is_folded(s)).count() == 2 {
                out.entry(id).or_default().push(line.clone());
            }
            return;
        }
        let actions: Vec<Action> = tree.actions(id).collect();
        for (i, a) in actions.into_iter().enumerate() {
            let mut s = state.clone();
            s.apply(a).unwrap();
            match tree.next(id, i) {
                TableNext::Node(c) => {
                    line.push(a);
                    go(bp, street, c, &s, line, out);
                    line.pop();
                }
                TableNext::End(_) => assert!(s.is_terminal()),
            }
        }
    }
    let mut out = BTreeMap::new();
    let root = table_root(PLAYERS, STACK_BB).unwrap();
    go(bp, street, 0, &root, &mut Vec::new(), &mut out);
    out
}

/// Whether the line has a limp the small-blind rule doesn't allow (a merged line): a call
/// before the flop, before any raise, by a seat other than the small blind (seat 1 with the
/// button in seat 0).
fn merged_line(line: &[Action]) -> bool {
    let s = replay(&[], &(0..13).collect::<Vec<Card>>());
    let mut s = s;
    for &a in line {
        if s.street() != Street::Preflop {
            break;
        }
        let seat = s.current_player().unwrap();
        if a == Action::Call && s.max_bet() == 100 && seat != s.small_blind_seat() {
            return true;
        }
        if matches!(a, Action::RaiseTo(_)) {
            return false;
        }
        s.apply(a).unwrap();
    }
    false
}

/// The real hand of the line, with `cards` dealt (two a seat, then the board), the button in
/// seat 0.
fn replay(line: &[Action], cards: &[Card]) -> State {
    let config = Config::new(&[STACK; PLAYERS], 50, 100, 0, 0).unwrap();
    let hole: Vec<[Card; 2]> = (0..PLAYERS)
        .map(|s| [cards[2 * s], cards[2 * s + 1]])
        .collect();
    let board: [Card; 5] = cards[2 * PLAYERS..2 * PLAYERS + 5].try_into().unwrap();
    let mut s = State::new(&config, Cards::new(&hole, board).unwrap()).unwrap();
    for &a in line {
        s.apply(a).unwrap();
    }
    s
}

fn shuffled(rng: &mut Rng) -> Vec<Card> {
    let mut deck: Vec<Card> = (0..52).collect();
    for i in 0..2 * PLAYERS + 5 {
        let j = i + rng.below(52 - i);
        deck.swap(i, j);
    }
    deck.truncate(2 * PLAYERS + 5);
    deck
}

/// The out-of-position seat's net chips over the hand in every lane, from `state` at node
/// `id`, by the real game (each seat's stored strategy for its real bucket, biased as the lane
/// says, `nlhe`'s payouts at the end), as `tests/table_leaf.rs` computes it.
fn expected(
    bp: &TableBlueprint<Category>,
    id: u32,
    state: &State,
    seats: [usize; 2],
) -> [f64; MAX_LANES] {
    let tree = bp.game().tree();
    let seat = state.current_player().unwrap();
    assert_eq!(tree.node(id).player as usize, seat);
    let board = &state.deal().board[..state.street().board_len()];
    let probs = bp.strategy(id, Category.bucket(state.hole_cards(seat), board));
    let actions: Vec<Action> = tree.actions(id).collect();
    let kinds: Vec<usize> = actions
        .iter()
        .map(|a| match a {
            Action::Fold => 0,
            Action::Check | Action::Call => 1,
            Action::RaiseTo(_) => 2,
        })
        .collect();
    let mut children = Vec::new();
    for (i, &a) in actions.iter().enumerate() {
        let mut s = state.clone();
        s.apply(a).unwrap();
        children.push(match tree.next(id, i) {
            TableNext::Node(c) => expected(bp, c, &s, seats),
            TableNext::End(_) => {
                assert!(s.is_terminal());
                [s.payouts(&EvalRanker).unwrap()[seats[0]] as f64; MAX_LANES]
            }
        });
    }
    let slot = usize::from(seat == seats[0]);
    let mut out = [0.0; MAX_LANES];
    let mut w = vec![0.0; probs.len()];
    for (lane, o) in out.iter_mut().enumerate() {
        match lane_choices(BOTH_LANES, lane)[slot] {
            0 => w.copy_from_slice(&probs),
            c => biased(&probs, &kinds, c - 1, &mut w),
        }
        *o = (0..probs.len()).map(|a| w[a] * children[a][lane]).sum();
    }
    out
}

/// The deal the leaf walk sees for these real cards: the player in position in the small
/// blind's slot.
fn leaf_deal(state: &State, seats: [usize; 2]) -> Deal {
    let [oop, ip] = seats;
    let board = &state.deal().board;
    let (h_ip, h_oop) = (state.hole_cards(ip), state.hole_cards(oop));
    let mut buckets = [[0u64; 2]; 3];
    for (s, len) in [3usize, 4, 5].into_iter().enumerate() {
        buckets[s] = [
            Category.bucket(h_ip, &board[..len]),
            Category.bucket(h_oop, &board[..len]),
        ];
    }
    let rank = |h: [Card; 2]| {
        let cards: Vec<eval::Card> = h
            .iter()
            .chain(board)
            .map(|&c| eval::Card::from_index(c).unwrap())
            .collect();
        eval::eval(&cards)
    };
    let result = match rank(h_ip).cmp(&rank(h_oop)) {
        std::cmp::Ordering::Greater => 0,
        std::cmp::Ordering::Equal => 1,
        std::cmp::Ordering::Less => 2,
    };
    Deal {
        buckets,
        classes: [preflop_class(h_ip), preflop_class(h_oop)],
        result,
    }
}

#[test]
fn each_start_is_found_once_and_its_walk_is_the_real_games_from_every_line_that_meets_there() {
    let bp = blueprint();
    let tree_len = bp.game().tree().len();
    for (start, street) in [(Start::Turn, Street::Turn), (Start::Flop, Street::Flop)] {
        let leaves = TableLeaves::new(&bp, start);
        let found = two_seat_starts(&bp, street);
        let lines: usize = found.values().map(Vec::len).sum();
        // The graph: starts that several lines meet at, some of them merged limp lines.
        let met: Vec<_> = found.iter().filter(|(_, l)| l.len() > 1).collect();
        assert!(
            !met.is_empty() && lines > found.len(),
            "{street:?}: no start is met twice"
        );
        assert!(
            met.iter().any(|(_, l)| l.iter().any(|x| merged_line(x))),
            "{street:?}: no merged limp line meets another"
        );
        // Each start once, in node order, and its subtree copied once.
        let nodes = leaves.leaf_nodes(start);
        assert_eq!(
            nodes,
            found.keys().copied().collect::<Vec<_>>(),
            "{street:?}"
        );
        assert!(leaves.subtree_nodes() <= tree_len);
        leaves.leaf_plan(start).check().unwrap();
        // Every line that meets at a start has its seats and pot.
        let mut rng = Rng::new(3);
        for (k, (&id, ls)) in found.iter().enumerate() {
            let leaf = leaves.leaves()[k];
            assert_eq!(leaf.node, id);
            for line in ls {
                let state = replay(line, &shuffled(&mut rng));
                let seats = pot_seats(&state);
                assert_eq!(leaf.seats, seats, "{street:?} start {id}");
                assert_eq!(
                    leaves.committed_and_pot(id),
                    (state.committed()[seats[0]] as f64, state.pot() as f64),
                    "{street:?} start {id}"
                );
            }
        }
        // The walk from a start the lines meet at is the real game's from each line. A flop
        // start's subtree is the whole rest of the hand: only a few of those.
        let mut checked = 0;
        let most = if street == Street::Turn { 12 } else { 2 };
        for (&id, ls) in met.iter().take(most) {
            for line in ls.iter().take(3) {
                for _ in 0..2 {
                    let state = replay(line, &shuffled(&mut rng));
                    let seats = pot_seats(&state);
                    let want = expected(&bp, id, &state, seats);
                    let (mut got, mut paid) = ([0.0; MAX_LANES], [0.0; MAX_LANES]);
                    leaves.walk::<false>(
                        &(),
                        id,
                        &leaf_deal(&state, seats),
                        BOTH_LANES,
                        &mut got,
                        &mut paid,
                    );
                    for lane in 0..BOTH_LANES {
                        assert!(
                            (got[lane] - want[lane]).abs() < 1e-9,
                            "{street:?} start {id}, lane {lane}: {} walked, {} expected",
                            got[lane],
                            want[lane]
                        );
                    }
                    checked += 1;
                }
            }
        }
        assert!(checked >= 8, "{street:?}: {checked}");
    }
}

#[test]
fn the_build_in_parts_is_the_reference_bit_for_bit_at_turn_and_flop_starts() {
    let bp = blueprint();
    for start in [Start::Turn, Start::Flop] {
        let leaves = TableLeaves::new(&bp, start);
        let nodes = leaves.leaf_nodes(start);
        let config = BuildConfig {
            deals: if cfg!(debug_assertions) { 300 } else { 3_000 },
            seed: 11,
            block: 1_000,
            lanes: BOTH_LANES,
            start,
            rake: Rake::NONE,
        };
        let reference = build_reference(&leaves, &nodes, &config);
        let half = nodes.len() / 2;
        let mut parts = Vec::new();
        for range in [0..half, half..nodes.len()] {
            let part = build_part(&leaves, &nodes[range], &config, &|| false, |_| {}).unwrap();
            parts.extend(part.q);
        }
        assert_eq!(parts.len(), reference.len());
        assert!(parts
            .iter()
            .zip(&reference)
            .all(|(a, b)| a.to_bits() == b.to_bits()));
        assert!(reference.iter().all(|v| v.is_finite()));
        // The build as the leaf job runs it (its plan checked: one table a start) gives the
        // reference's tables, and its file reads back the same.
        let tables = in_memory(&leaves, start, &config, reference);
        let tmp =
            std::env::temp_dir().join(format!("merged-graph-{}-{:?}", std::process::id(), start));
        std::fs::write(
            tmp.with_extension("bps"),
            b"a stand-in for the strategy file",
        )
        .unwrap();
        let built =
            search::leaf::build(&leaves, &tmp.with_extension("bps"), &config, |_| {}).unwrap();
        built.save(&tmp.with_extension("leaf")).unwrap();
        let back = LeafTables::load(&tmp.with_extension("leaf")).unwrap();
        for ext in ["bps", "leaf"] {
            std::fs::remove_file(tmp.with_extension(ext)).unwrap();
        }
        assert_eq!(built.header.nodes, nodes);
        assert_eq!(back.header.nodes, nodes);
        for &n in &nodes {
            for lane in 0..BOTH_LANES {
                let want = tables.table(n, lane);
                assert!(want.is_some());
                assert_eq!(built.table(n, lane), want, "start {n}");
                assert_eq!(back.table(n, lane), want, "start {n}");
            }
        }
    }
}

fn in_memory(
    leaves: &TableLeaves<'_, Category>,
    start: Start,
    config: &BuildConfig,
    q: Vec<f32>,
) -> LeafTables {
    let header = Header {
        nodes: leaves.leaf_nodes(start),
        buckets: leaves.leaf_cells(start),
        start,
        lanes: config.lanes,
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
    LeafTables::new(header, q)
}

/// The search agent's leaf tables: the merged blueprint's two-seat turn starts.
fn tables(bp: &TableBlueprint<Category>) -> Arc<LeafTables> {
    let leaves = TableLeaves::new(bp, Start::Turn);
    let nodes = leaves.leaf_nodes(Start::Turn);
    let config = BuildConfig {
        deals: if cfg!(debug_assertions) { 300 } else { 2_000 },
        seed: 5,
        block: 1_000,
        lanes: BOTH_LANES,
        start: Start::Turn,
        rake: Rake::NONE,
    };
    let q = build_reference(&leaves, &nodes, &config);
    Arc::new(in_memory(&leaves, Start::Turn, &config, q))
}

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

/// S2's solve of the table's pot of two at the start of `start`'s round.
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
fn the_search_agent_reads_merged_limp_lines_as_the_blueprint_and_plays_legal_hands() {
    let bp = blueprint();
    let leaf = tables(&bp);
    let settings = settings();
    let agent = Search6::new(Arc::clone(&bp), Some(Arc::clone(&leaf)), settings.clone());
    let by_blueprint = |_: Street, _: usize| -> &dyn ActionModel { &*bp };

    // A merged limp line to a pot of two at the flop: the first to act (seat 3) limps, the
    // button and the small blind fold, the big blind checks.
    let line = [Action::Call, Action::Fold, Action::Fold, Action::Check];
    assert!(merged_line(&line));
    let flop = replay(&line, &shuffled(&mut Rng::new(17)));
    assert_eq!(flop.street(), Street::Flop);
    let public = PublicState::new(&flop);
    let me = flop.current_player().unwrap();
    let ranges = ranges_at(&public, Street::Flop, by_blueprint).ranges;
    assert_eq!(*agent.round_ranges(&public, Street::Flop, me), ranges);
    let want = direct_solve(&bp, &leaf, &settings.two, &flop, &ranges);
    let plan = agent.plan(&public).unwrap();
    assert_eq!(
        plan.solve.strategy, want.strategy,
        "the flop solve, bit for bit"
    );

    // Two merged limp lines that meet at a two-seat turn start after a flop of three or more
    // (a round the blueprint plays, Multiway::Blueprint): each line's ranges are the
    // blueprint's reading of its actions, and the agent plans there. (After a flop of two, the
    // searcher's own flop actions are read by its own solve instead, by design.)
    let multiway_flop = |line: &[Action]| {
        let s = replay(line, &(0..13).collect::<Vec<Card>>());
        let folded = s
            .history()
            .iter()
            .filter(|m| m.street == Street::Preflop && m.action == Action::Fold)
            .count();
        PLAYERS - folded >= 3
    };
    let found = two_seat_starts(&bp, Street::Turn);
    let (id, ls) = found
        .iter()
        .map(|(id, l)| {
            let l: Vec<_> = l
                .iter()
                .filter(|x| merged_line(x) && multiway_flop(x))
                .collect();
            (id, l)
        })
        .find(|(_, l)| l.len() > 1)
        .expect("a turn start two merged limp lines meet at after a multiway flop");
    let mut rng = Rng::new(29);
    let cards = shuffled(&mut rng);
    assert_ne!(ls[0], ls[1]);
    for line in ls.iter().take(2) {
        let s = replay(line, &cards);
        let public = PublicState::new(&s);
        assert_eq!(bp.decision_point(&public), Some(*id));
        let me = s.current_player().unwrap();
        let ranges = ranges_at(&public, Street::Turn, by_blueprint).ranges;
        assert_eq!(*agent.round_ranges(&public, Street::Turn, me), ranges);
        assert!(ranges.weight(me, s.hole_cards(me)) > 0.0);
        agent.plan(&public).unwrap();
    }

    // Seated in the arena: legal actions only, and a match repeats exactly on any number of
    // threads.
    let make = || {
        let agent = Arc::new(Search6::new(
            Arc::clone(&bp),
            Some(Arc::clone(&leaf)),
            settings.clone(),
        ));
        vec![
            strategy_agent("search6", agent),
            strategy_agent("blueprint", Arc::clone(&bp)),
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
}
