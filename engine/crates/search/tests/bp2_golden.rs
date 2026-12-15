//! Design B's golden fixtures for the search crate (part 10a of
//! `docs/research/runs/s1b/blueprint2/INTERFACES.md`; the blueprint's are in
//! `blueprint/tests/bp2_golden.rs`): a table blueprint's turn leaf tables, built in one piece,
//! and a flop solve valued from them, as `main` gave them at 3ce8f58 before any of design B's
//! code; and the `.leaf` file `leaf::build` writes, byte for byte, as `main` gave it at 2396d01
//! (on one thread and four). Parts 6, 7 and 8 keep them bit for bit for an unshared blueprint
//! without cells.

use abstract_game::{preflop_class, Bucketer, Card, Menus, Size, Street, TableGame, TableMenus};
use blueprint::{StrategyFile, TableBlueprint};
use cfr::{Mccfr, MccfrConfig, Sampling, Solver};
use lbr::PublicState;
use nlhe::{Action, Config, Deal as Cards, Rake, State};
use search::cards::{combo_cards, NUM_COMBOS};
use search::leaf::{build_reference, BuildConfig, Header, LeafGame, LeafTables, Start, BOTH_LANES};
use search::solve::{solve_street, Inputs, Settings};
use search::table_leaf::TableLeaves;

struct Fnv(u64);

impl Fnv {
    fn new() -> Fnv {
        Fnv(0xcbf2_9ce4_8422_2325)
    }
    fn u64(&mut self, x: u64) {
        for b in x.to_le_bytes() {
            self.0 ^= b as u64;
            self.0 = self.0.wrapping_mul(0x0000_0100_0000_01b3);
        }
    }
}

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

fn table_game() -> TableGame<Category> {
    TableGame::new(PLAYERS, STACK_BB, &menus(), Category, 1 << 22).unwrap()
}

/// A table blueprint of four at 20 big blinds, trained briefly on one thread (the same
/// iterations in every profile, so the fixtures are too).
fn blueprint() -> TableBlueprint<Category> {
    let iterations = 1_500;
    let mut solver = Mccfr::new(table_game(), MccfrConfig::new(Sampling::External, 5));
    solver.run(iterations);
    let file = StrategyFile::from_table_solver(&solver, None, None, 0.0).file;
    TableBlueprint::new(table_game(), file).unwrap()
}

const LEAVES: u64 = 8495406663034007387;
const SOLVE: u64 = 10724252650142928809;

#[test]
fn unshared_leaf_tables_and_a_flop_solve_are_as_on_main() {
    let bp = blueprint();
    let leaves = TableLeaves::new(&bp, Start::Turn);
    let nodes = leaves.leaf_nodes(Start::Turn);
    let config = BuildConfig {
        deals: 1_000,
        seed: 11,
        block: 1_000,
        lanes: BOTH_LANES,
        start: Start::Turn,
        rake: Rake::NONE,
    };
    let q = build_reference(&leaves, &nodes, &config);
    let mut h = Fnv::new();
    h.u64(nodes.len() as u64);
    for &n in &nodes {
        h.u64(n as u64);
    }
    h.u64(leaves.leaf_cells(Start::Turn) as u64);
    for v in &q {
        h.u64(v.to_bits() as u64);
    }
    eprintln!("golden leaves: {}", h.0);

    let header = Header {
        nodes: nodes.clone(),
        buckets: leaves.leaf_cells(Start::Turn),
        start: Start::Turn,
        lanes: BOTH_LANES,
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
    let tables = LeafTables::new(header, q);
    let stacks = vec![STACK_BB * 100; PLAYERS];
    let table = Config::new(&stacks, 50, 100, 0, 2).unwrap();
    let mut state = State::new(&table, Cards::from_seed(17, PLAYERS, 2)).unwrap();
    for a in [
        Action::RaiseTo(300),
        Action::Fold,
        Action::Fold,
        Action::Call,
    ] {
        state.apply(a).unwrap();
    }
    assert!(bp.decision_point(&PublicState::new(&state)).is_some());
    let board = state.board().to_vec();
    let weights: Vec<Vec<f64>> = (0..2)
        .map(|_| {
            (0..NUM_COMBOS)
                .map(|c| {
                    let [a, b] = combo_cards(c);
                    if board.contains(&a) || board.contains(&b) {
                        0.0
                    } else {
                        1.0
                    }
                })
                .collect()
        })
        .collect();
    let inputs = Inputs {
        start: &state,
        board: &board,
        weights: [&weights[0], &weights[1]],
        extras: Vec::new(),
        frozen: Vec::new(),
        searcher: 0,
    };
    let settings = Settings {
        flop_iterations: 30,
        flop_parallel: false,
        ..Settings::default()
    };
    let solved = solve_street(&bp, Some(&tables), &menus(), &settings, &inputs, None).unwrap();
    let mut s = Fnv::new();
    s.u64(solved.table_leaves as u64);
    s.u64(solved.equity_leaves as u64);
    for node in &solved.strategy {
        for p in node {
            s.u64(p.to_bits() as u64);
        }
    }
    eprintln!("golden solve: {}", s.0);
    assert_eq!(h.0, LEAVES, "leaf tables");
    assert_eq!(s.0, SOLVE, "flop solve");
}

const WRITTEN: u64 = 17538796875458704404;

/// The `.leaf` file `leaf::build` and `LeafTables::save` write for that blueprint, header and
/// values, byte for byte as on `main` at 2396d01 (review note on #242: the test above builds its header
/// by hand, so it pins neither the written header nor the build path). The two fields that
/// differ from run to run (seconds, the strategy's path) are fixed first.
#[test]
fn a_written_leaf_file_is_as_on_main() {
    let dir = std::env::temp_dir().join(format!("bp2-golden-leaf-{}", std::process::id()));
    std::fs::create_dir_all(&dir).unwrap();
    let mut solver = Mccfr::new(table_game(), MccfrConfig::new(Sampling::External, 5));
    solver.run(1_500);
    let file = StrategyFile::from_table_solver(&solver, None, None, 0.0).file;
    let bp_path = dir.join("bp.bps");
    file.save(&bp_path).unwrap();
    let bp = TableBlueprint::new(table_game(), file).unwrap();
    let config = BuildConfig {
        deals: 1_000,
        seed: 11,
        block: 1_000,
        lanes: BOTH_LANES,
        start: Start::Turn,
        rake: Rake::NONE,
    };
    let mut tables = search::leaf::build(
        &TableLeaves::new(&bp, Start::Turn),
        &bp_path,
        &config,
        |_| {},
    )
    .unwrap();
    tables.header.seconds = 0.0;
    tables.header.strategy = "golden".into();
    let path = dir.join("turn.leaf");
    tables.save(&path).unwrap();
    let bytes = std::fs::read(&path).unwrap();
    std::fs::remove_dir_all(&dir).unwrap();
    let mut h = Fnv::new();
    h.u64(bytes.len() as u64);
    for b in &bytes {
        h.u64(*b as u64);
    }
    eprintln!(
        "golden written leaf file: {} ({} bytes, magic {:?})",
        h.0,
        bytes.len(),
        String::from_utf8_lossy(&bytes[..8])
    );
    assert_eq!(h.0, WRITTEN, "the written leaf file");
}
