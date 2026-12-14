//! Part 7 (search using pot-unit leaf values) of
//! `docs/research/runs/s1b/blueprint2/INTERFACES.md`: the contract. Gated until part 7 lands
//! (after part 6); part 7 removes the gate and every test here passes.
//!
//! - Every leaf table lookup goes through `LeafBlueprint::leaf_key` (the flop solve, the
//!   preflop solve's mapped readings, the value data): a flop solve and a preflop solve on a
//!   permuted identity's blueprint with its group-keyed tables are the solves on the
//!   unshared blueprint with its node-keyed tables, bit for bit, with no leaf valued by
//!   equity for want of a table. (Part 7 adds the value data's equivalent, modelled on
//!   `tests/valuedata.rs`.)
//! - Tables and blueprint agree on storage both ways (`leaf::check_groups`, review finding 5
//!   of #242): node-keyed tables are refused for a blueprint with shared storage and
//!   group-keyed tables for one without, directly and where the agents take their tables
//!   (`Search6::new`, `TablePreflop::new`).
//! - A table's values are shares of the pot: each member reads its group's table at its own
//!   pot (the flop solve converts with the leaf's own pot, as today).
//! - Cells: tables with cells are read through `WithCells`, and tables are refused with the
//!   wrong cells or none (`check_cells`); with the blueprint's own flop buckets as cells the
//!   solve is today's, bit for bit.

#![cfg(feature = "bp2-contracts")]

mod bp2;

use std::sync::Arc;

use blueprint::TableBlueprint;
use bp2::{blueprint, menus, Category, Kind, Scratch, PLAYERS, STACK_BB};
use lbr::PublicState;
use nlhe::{Action, Config, Deal as Cards, Rake, State};
use search::cards::{combo_cards, NUM_COMBOS};
use search::cells::{check_cells, Cells, CellsInfo, WithCells};
use search::leaf::{
    build_reference, check_groups, BuildConfig, Header, LeafGame, LeafTables, Start, BOTH_LANES,
    MODICUM_LANES,
};
use search::six::{Search6, SixSettings};
use search::solve::{solve_preflop, solve_street, Inputs, LeafBlueprint, Settings};
use search::table_leaf::TableLeaves;
use search::table_preflop::{TablePreflop, TablePreflopSettings};

fn config() -> BuildConfig {
    BuildConfig {
        deals: 1_000,
        seed: 5,
        block: 1_000,
        lanes: BOTH_LANES,
        start: Start::Turn,
        rake: Rake::NONE,
    }
}

/// A flop solve at the table of `tests/table_leaf.rs` (the first to act opens three times,
/// the big blind calls), its strategy's bits.
fn flop_solve<L: LeafBlueprint>(bp: &L, tables: &LeafTables) -> Vec<Vec<u32>> {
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
    assert!(bp.leaf_node(&PublicState::new(&state)).is_some());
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
    let solved = solve_street(bp, Some(tables), &menus(), &settings, &inputs, None).unwrap();
    assert!(solved.table_leaves > 0);
    assert_eq!(solved.equity_leaves, 0, "every leaf found its table");
    solved
        .strategy
        .iter()
        .map(|node| node.iter().map(|p| p.to_bits()).collect())
        .collect()
}

#[test]
fn a_flop_solve_reads_group_keyed_tables_as_node_keyed_ones() {
    let dir = Scratch::new("p7-perm");
    let (plain, plain_path) = blueprint(Kind::Plain, &dir.0);
    let (perm, perm_path) = blueprint(Kind::Reversed, &dir.0);
    let a = search::leaf::build(
        &TableLeaves::new(&plain, Start::Turn),
        &plain_path,
        &config(),
        |_| {},
    )
    .unwrap();
    let b = search::leaf::build(
        &TableLeaves::new(&perm, Start::Turn),
        &perm_path,
        &config(),
        |_| {},
    )
    .unwrap();
    assert!(b.header.groups.is_some());
    assert_eq!(flop_solve(&plain, &a), flop_solve(&perm, &b));
}

#[test]
fn tables_with_cells_are_read_through_the_cells() {
    let dir = Scratch::new("p7-cells");
    let (bp, path) = blueprint(Kind::Plain, &dir.0);
    let plain = search::leaf::build(
        &TableLeaves::new(&bp, Start::Turn),
        &path,
        &config(),
        |_| {},
    )
    .unwrap();
    let info = CellsInfo {
        buckets: 9,
        flop_checksum: "category".into(),
        turn_checksum: "category".into(),
    };
    let cells = Cells::new(Arc::new(Category), info);
    let celled = search::leaf::build(
        &TableLeaves::new(&bp, Start::Turn).with_cells(cells.clone()),
        &path,
        &config(),
        |_| {},
    )
    .unwrap();
    assert!(check_cells(&celled.header, Some(&cells)).is_ok());
    assert!(check_cells(&celled.header, None).is_err());
    assert!(check_cells(&plain.header, Some(&cells)).is_err());
    let with = WithCells {
        blueprint: &bp,
        cells: &cells,
    };
    assert_eq!(flop_solve(&bp, &plain), flop_solve(&with, &celled));
}

/// Preflop leaf tables (flop starts) for `bp` as its plan makes them: node-keyed for an
/// unshared blueprint, group-keyed for a shared one; or, with `by_node`, keyed by decision
/// point whatever the blueprint stores by (today's build, which a shared blueprint refuses).
fn preflop_tables(bp: &TableBlueprint<Category>, by_node: bool) -> LeafTables {
    let leaves = TableLeaves::new(bp, Start::Flop);
    let config = BuildConfig {
        deals: 1_000,
        seed: 9,
        block: 1_000,
        lanes: MODICUM_LANES,
        start: Start::Flop,
        rake: Rake::NONE,
    };
    let (keys, solve_at, groups) = if by_node {
        let nodes = leaves.leaf_nodes(Start::Flop);
        (nodes.clone(), nodes, None)
    } else {
        let plan = leaves.leaf_plan(Start::Flop);
        (plan.keys, plan.solve_at, plan.groups)
    };
    let q = build_reference(&leaves, &solve_at, &config);
    let header = Header {
        nodes: keys,
        buckets: leaves.leaf_cells(Start::Flop),
        start: Start::Flop,
        lanes: MODICUM_LANES,
        deals: config.deals,
        seed: config.seed,
        bias: search::leaf::BIAS,
        prior_deals: search::leaf::PRIOR_DEALS,
        strategy: "in memory".into(),
        strategy_hash: "0".into(),
        cell_deals: [0; 3],
        seconds: 0.0,
        rake: None,
        groups,
        cells: None,
    };
    LeafTables::new(header, q)
}

fn preflop_settings() -> TablePreflopSettings {
    TablePreflopSettings {
        iterations: 100,
        ..TablePreflopSettings::default()
    }
}

/// A preflop solve from a pot of two (the first to act opens three times, the button and the
/// small blind fold), its strategy's bits.
fn preflop_solve<L: LeafBlueprint>(bp: &L, tables: &LeafTables) -> Vec<Vec<u32>> {
    let stacks = vec![STACK_BB * 100; PLAYERS];
    let table = Config::new(&stacks, 50, 100, 0, 2).unwrap();
    let mut state = State::new(&table, Cards::from_seed(17, PLAYERS, 2)).unwrap();
    for a in [Action::RaiseTo(300), Action::Fold, Action::Fold] {
        state.apply(a).unwrap();
    }
    let ones = vec![1.0; NUM_COMBOS];
    let inputs = Inputs {
        start: &state,
        board: &[],
        weights: [&ones, &ones],
        extras: Vec::new(),
        frozen: Vec::new(),
        searcher: 0,
    };
    let settings = preflop_settings().solve_settings();
    let solved = solve_preflop(bp, Some(tables), &menus(), &settings, &inputs).unwrap();
    assert!(solved.table_leaves > 0);
    assert_eq!(solved.equity_leaves, 0, "every leaf found its table");
    solved
        .strategy
        .iter()
        .map(|node| node.iter().map(|p| p.to_bits()).collect())
        .collect()
}

#[test]
fn a_preflop_solve_reads_group_keyed_tables_as_node_keyed_ones() {
    let dir = Scratch::new("p7-preflop");
    let (plain, _) = blueprint(Kind::Plain, &dir.0);
    let (perm, _) = blueprint(Kind::Reversed, &dir.0);
    let a = preflop_tables(&plain, false);
    let b = preflop_tables(&perm, false);
    assert!(a.header.groups.is_none());
    assert!(b.header.groups.is_some());
    assert_eq!(preflop_solve(&plain, &a), preflop_solve(&perm, &b));
}

#[test]
fn tables_and_blueprint_must_agree_on_storage() {
    let dir = Scratch::new("p7-refuse");
    let (plain, plain_path) = blueprint(Kind::Plain, &dir.0);
    let (perm, perm_path) = blueprint(Kind::Reversed, &dir.0);
    let map = perm.game().group_map().unwrap().clone();
    // Turn tables: node-keyed (the unshared blueprint's) and group-keyed (the shared one's).
    let by_node = search::leaf::build(
        &TableLeaves::new(&plain, Start::Turn),
        &plain_path,
        &config(),
        |_| {},
    )
    .unwrap();
    let by_group = search::leaf::build(
        &TableLeaves::new(&perm, Start::Turn),
        &perm_path,
        &config(),
        |_| {},
    )
    .unwrap();
    assert!(check_groups(&by_node.header, None).is_ok());
    assert!(check_groups(&by_group.header, Some(&map)).is_ok());
    assert!(check_groups(&by_node.header, Some(&map)).is_err());
    assert!(check_groups(&by_group.header, None).is_err());
    // Where the agents take them.
    let (plain, perm) = (Arc::new(plain), Arc::new(perm));
    let (by_node, by_group) = (Arc::new(by_node), Arc::new(by_group));
    let six = |bp: &Arc<TableBlueprint<Category>>, t: &Arc<LeafTables>| {
        let (bp, t) = (Arc::clone(bp), Arc::clone(t));
        std::panic::catch_unwind(move || {
            let _ = Search6::new(bp, Some(t), SixSettings::gate());
        })
        .is_ok()
    };
    assert!(six(&plain, &by_node));
    assert!(six(&perm, &by_group));
    assert!(
        !six(&perm, &by_node),
        "a shared blueprint refuses node-keyed tables"
    );
    assert!(
        !six(&plain, &by_group),
        "an unshared blueprint refuses group-keyed tables"
    );
    let pf = |bp: &Arc<TableBlueprint<Category>>, t: LeafTables| {
        TablePreflop::new(Arc::clone(bp), Some(Arc::new(t)), Some(preflop_settings())).is_ok()
    };
    assert!(pf(&plain, preflop_tables(&plain, false)));
    assert!(pf(&perm, preflop_tables(&perm, false)));
    assert!(!pf(&perm, preflop_tables(&perm, true)));
    assert!(!pf(&plain, preflop_tables(&perm, false)));
}
