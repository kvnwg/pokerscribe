//! Part 7 (search using pot-unit leaf values) of
//! `docs/research/runs/s1b/blueprint2/INTERFACES.md`: the contract. Gated until part 7 lands
//! (after part 6); part 7 removes the gate and every test here passes.
//!
//! - Every leaf table lookup goes through `LeafBlueprint::leaf_key` (the flop solve, the
//!   preflop solve's mapped readings, the value data): a flop solve on a permuted identity's
//!   blueprint with its group-keyed tables is the solve on the unshared blueprint with its
//!   node-keyed tables, bit for bit. (Part 7 adds the preflop solve's equivalent, modelled on
//!   `tests/table_preflop.rs`, and the value data's, on `tests/valuedata.rs`.)
//! - A table's values are shares of the pot: each member reads its group's table at its own
//!   pot (the flop solve converts with the leaf's own pot, as today).
//! - Cells: tables with cells are read through `WithCells`, and tables are refused with the
//!   wrong cells or none (`check_cells`); with the blueprint's own flop buckets as cells the
//!   solve is today's, bit for bit.

#![cfg(feature = "bp2-contracts")]

mod bp2;

use std::sync::Arc;

use bp2::{blueprint, menus, Category, Kind, Scratch, PLAYERS, STACK_BB};
use lbr::PublicState;
use nlhe::{Action, Config, Deal as Cards, Rake, State};
use search::cards::{combo_cards, NUM_COMBOS};
use search::cells::{check_cells, Cells, CellsInfo, WithCells};
use search::leaf::{BuildConfig, LeafTables, Start, BOTH_LANES};
use search::solve::{solve_street, Inputs, LeafBlueprint, Settings};
use search::table_leaf::TableLeaves;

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
