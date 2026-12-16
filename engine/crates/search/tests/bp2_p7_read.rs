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
//!
//! Added by part 7: the value data's equivalent (`valuedata::table_values`, modelled on
//! `tests/valuedata.rs`), the six-max agent reading tables with cells through its cells
//! (`Search6::new_with_cells`) and refusing the wrong cells or none, the preflop search and
//! the heads-up agent refusing tables they cannot read, and the agents' `leaf-cells=DIR`
//! path (`search6:` names, `Search6::open_with_cells`): a folder that isn't there is refused
//! everywhere, and on built bucket tables (ignored without `BLUEPRINT_TABLES`) tables with
//! cells read only with their cells, tables without cells refuse cells, and cells over
//! another turn table (`BLUEPRINT_OTHER_TABLES`) are refused.

mod bp2;

use std::path::{Path, PathBuf};
use std::sync::Arc;

use blueprint::TableBlueprint;
use bp2::{blueprint, menus, Category, FiveCells, Kind, Scratch, PLAYERS, STACK_BB};
use lbr::PublicState;
use nlhe::{Action, Config, Deal as Cards, Rake, State};
use search::cards::{blocked, card_mask, combo_cards, mix, NUM_COMBOS};
use search::cells::{check_cells, Cells, CellsInfo, WithCells};
use search::harvest::{Pbs, NO_SEARCHER, SET_TEST, SOURCE_HARVESTED};
use search::leaf::{
    build_reference, check_groups, BuildConfig, Header, LeafGame, LeafGroups, LeafTables,
    Representative, Start, BOTH_LANES, MODICUM_LANES,
};
use search::seat6::Named;
use search::six::{load_leaf_cells, Limit, Multiway, Search6, SixSettings};
use search::solve::{
    check_storage, solve_preflop, solve_street, Inputs, LeafBlueprint, LeafChoice, Settings,
};
use search::table_leaf::TableLeaves;
use search::table_preflop::{TablePreflop, TablePreflopSettings};
use search::valuedata::{table_values, TableValues};
use search::SearchAgent;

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

/// The combos' weights a test state's ranges are cut at (the data job's `solve.prune`).
const PRUNE: f64 = 0.001;

/// A state at the end of the flop on `flop` read as turn start `node` (`p.node`), each
/// player's range 60 combos at uneven weights and one under the prune; the ranges depend on
/// the flop only, so states at two starts differ only in the node.
fn state_at(node: u32, flop: [u8; 3]) -> Pbs {
    let mask = card_mask(&flop);
    let ranges = [0u64, 1].map(|p| {
        let mut r = vec![0f32; NUM_COMBOS];
        let (mut k, mut i) = (0, 0u64);
        while k < 60 {
            let c = (mix(p * 1_000 + i) % NUM_COMBOS as u64) as usize;
            i += 1;
            if blocked(c, mask) || r[c] > 0.0 {
                continue;
            }
            r[c] = 0.05 + (mix(c as u64 + 7 * p) % 1000) as f32 / 1000.0;
            k += 1;
        }
        let c = (0..NUM_COMBOS)
            .find(|&c| !blocked(c, mask) && r[c] == 0.0)
            .unwrap();
        r[c] = 1e-5;
        let max = r.iter().cloned().fold(0.0, f32::max);
        r.iter().map(|x| x / max).collect()
    });
    Pbs {
        index: node,
        origin: 0,
        set: SET_TEST,
        source: SOURCE_HARVESTED,
        searcher: NO_SEARCHER,
        flop,
        stacks: [STACK_BB * 100; 2],
        small_blind: 50,
        big_blind: 100,
        ante: 0,
        button: 0,
        actions: Vec::new(),
        pot: 0.0,
        behind: 0.0,
        node: node as i32,
        iteration: 0,
        iterations: 0,
        key: node as u64,
        ranges,
    }
}

/// A row's lane and values, as bits.
fn value_bits(rows: Vec<TableValues>) -> Vec<(u32, Vec<u32>, Vec<u32>)> {
    rows.into_iter()
        .map(|r| {
            let [a, b] = r.values;
            (
                r.lane,
                a.iter().map(|x| x.to_bits()).collect(),
                b.iter().map(|x| x.to_bits()).collect(),
            )
        })
        .collect()
}

const FLOPS: [[u8; 3]; 3] = [[4, 29, 46], [0, 13, 26], [51, 50, 12]];

/// The value data (`valuedata::table_values`, the tables' values at a harvested state, O1's
/// reference) looks a table blueprint's tables up as the flop solve does: by group for a
/// shared blueprint's tables, by decision point for an unshared one's, with every turn start
/// found. The permuted identity's values are the unshared ones bit for bit; each member of a
/// coarse group reads its group's table (solved at its representative), at every member; and
/// tables with cells read through `WithCells` with the blueprint's own flop buckets as cells
/// give today's values bit for bit.
#[test]
fn the_value_data_reads_group_keyed_tables_as_node_keyed_ones() {
    let dir = Scratch::new("p7-values");
    let (plain, plain_path) = blueprint(Kind::Plain, &dir.0);
    let (perm, perm_path) = blueprint(Kind::Reversed, &dir.0);
    let (coarse, coarse_path) = blueprint(Kind::Coarse, &dir.0);
    let build = |leaves: &TableLeaves<'_, Category>, path: &Path| {
        search::leaf::build(leaves, path, &config(), |_| {}).unwrap()
    };
    let a = build(&TableLeaves::new(&plain, Start::Turn), &plain_path);
    let b = build(&TableLeaves::new(&perm, Start::Turn), &perm_path);
    let c = build(&TableLeaves::new(&coarse, Start::Turn), &coarse_path);
    fn groups(bp: &TableBlueprint<Category>) -> Option<&abstract_game::GroupMap> {
        bp.game().group_map().map(|m| &**m)
    }
    // Each set agrees with its own blueprint on storage, as the data job checks.
    check_storage(&a.header, groups(&plain), None).unwrap();
    check_storage(&b.header, groups(&perm), None).unwrap();
    check_storage(&c.header, groups(&coarse), None).unwrap();
    let starts = TableLeaves::new(&plain, Start::Turn).leaf_nodes(Start::Turn);
    assert!(!starts.is_empty());
    for &node in &starts {
        for flop in FLOPS {
            let p = state_at(node, flop);
            let x = table_values(&plain, &a, &p, PRUNE).expect("a table at every turn start");
            let y = table_values(&perm, &b, &p, PRUNE).expect("a table at every turn start");
            assert_eq!(x.len(), BOTH_LANES);
            assert!(x.iter().any(|r| r.values[0].iter().any(|&v| v != 0.0)));
            assert_eq!(value_bits(x), value_bits(y), "turn start {node}");
        }
    }
    // A coarse group's members read its one table, the one solved at its representative.
    let g = c
        .header
        .groups
        .as_ref()
        .expect("a shared blueprint's tables");
    assert_eq!(g.representative, Representative::MedianSpr);
    assert!(
        c.header.nodes.len() < starts.len(),
        "the coarse groups share tables"
    );
    for &node in &starts {
        let group = coarse.group_of(node);
        let i = c.header.nodes.iter().position(|&k| k == group).unwrap();
        let rep = g.representatives[i];
        for flop in FLOPS {
            let x = table_values(&coarse, &c, &state_at(node, flop), PRUNE).unwrap();
            let y = table_values(&coarse, &c, &state_at(rep, flop), PRUNE).unwrap();
            assert_eq!(
                value_bits(x),
                value_bits(y),
                "turn start {node} of group {group}"
            );
        }
    }
    // Tables with the blueprint's own flop buckets as cells, read through the cells.
    let own = Cells::new(Arc::new(Category), cells_info(9, "category"));
    let celled = build(
        &TableLeaves::new(&plain, Start::Turn).with_cells(own.clone()),
        &plain_path,
    );
    check_storage(&celled.header, None, Some(&own)).unwrap();
    let with = WithCells {
        blueprint: &plain,
        cells: &own,
    };
    for &node in &starts {
        let p = state_at(node, FLOPS[0]);
        let x = table_values(&plain, &a, &p, PRUNE).unwrap();
        let y = table_values(&with, &celled, &p, PRUNE).unwrap();
        assert_eq!(value_bits(x), value_bits(y), "turn start {node}");
    }
}

fn cells_info(buckets: usize, name: &str) -> CellsInfo {
    CellsInfo {
        buckets,
        flop_checksum: name.into(),
        turn_checksum: name.into(),
    }
}

/// The gate agent's settings at small iteration counts, Mark 3 in pots of three or more.
fn six_settings() -> SixSettings {
    SixSettings {
        two: Settings {
            flop_iterations: 30,
            turn_iterations: 20,
            river_iterations: 60,
            flop_parallel: false,
            leaf_choice: LeafChoice::Both,
            ..Settings::default()
        },
        multiway: Multiway::Blueprint,
        limit: Limit::default(),
    }
}

/// The six-max agent reads tables with cells through its cells
/// (`Search6::new_with_cells`): with the blueprint's own flop buckets as cells, its solve of a
/// pot of two's flop is the agent's on today's tables, bit for bit, every leaf finding its
/// table, and it plays the same. Tables with cells are refused without cells or with other
/// cells, tables without cells refuse cells, cells without tables are refused, and a sibling
/// keeps the cells.
#[test]
fn the_six_max_agent_reads_tables_with_cells_through_its_cells() {
    let dir = Scratch::new("p7-six-cells");
    let (bp, path) = blueprint(Kind::Plain, &dir.0);
    let own = Cells::new(Arc::new(Category), cells_info(9, "category"));
    let other = Cells::new(Arc::new(FiveCells), cells_info(5, "five"));
    let build = |leaves: TableLeaves<'_, Category>| {
        Arc::new(search::leaf::build(&leaves, &path, &config(), |_| {}).unwrap())
    };
    let plain = build(TableLeaves::new(&bp, Start::Turn));
    let celled = build(TableLeaves::new(&bp, Start::Turn).with_cells(own.clone()));
    let other_celled = build(TableLeaves::new(&bp, Start::Turn).with_cells(other.clone()));
    let bp = Arc::new(bp);
    let made = |t: Option<&Arc<LeafTables>>, cells: Option<&Cells>| {
        let (bp, t, cells) = (Arc::clone(&bp), t.cloned(), cells.cloned());
        std::panic::catch_unwind(std::panic::AssertUnwindSafe(move || {
            let _ = Search6::new_with_cells(bp, t, cells, six_settings());
        }))
        .is_ok()
    };
    assert!(made(Some(&plain), None));
    assert!(made(Some(&celled), Some(&own)));
    assert!(made(Some(&other_celled), Some(&other)));
    assert!(made(None, None));
    assert!(!made(Some(&celled), None), "tables with cells need them");
    assert!(!made(Some(&celled), Some(&other)), "not other cells");
    assert!(!made(Some(&other_celled), Some(&own)), "not other cells");
    assert!(
        !made(Some(&plain), Some(&own)),
        "tables without cells take none"
    );
    assert!(!made(None, Some(&own)), "cells without tables");
    // Search6::new is the agent without cells: it refuses tables built with them.
    let (b, t) = (Arc::clone(&bp), Arc::clone(&celled));
    assert!(std::panic::catch_unwind(move || {
        let _ = Search6::new(b, Some(t), six_settings());
    })
    .is_err());

    let today = Search6::new(Arc::clone(&bp), Some(Arc::clone(&plain)), six_settings());
    let with = Search6::new_with_cells(
        Arc::clone(&bp),
        Some(Arc::clone(&celled)),
        Some(own.clone()),
        six_settings(),
    );
    assert!(with.sibling().cells.is_some() && today.sibling().cells.is_none());
    // The first to act opens three times, the button and the small blind fold, the big
    // blind calls: a pot of two on the flop, the big blind (seat 0) to act.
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
    let public = PublicState::new(&state);
    let (x, y) = (today.plan(&public).unwrap(), with.plan(&public).unwrap());
    assert!(x.solve.table_leaves > 0);
    assert_eq!(x.solve.equity_leaves, 0, "every leaf found its table");
    assert_eq!(y.solve.equity_leaves, 0, "every leaf found its table");
    let bits = |s: &search::StreetSolve| -> Vec<Vec<u32>> {
        s.strategy
            .iter()
            .map(|n| n.iter().map(|p| p.to_bits()).collect())
            .collect()
    };
    assert_eq!(bits(&x.solve), bits(&y.solve));
    assert_eq!(x.node, y.node);
    let seat = state.current_player().unwrap();
    let hole = state.hole_cards(seat);
    let probs = |agent: &Search6<Category>| {
        let mut out = lbr::ActionProbs::new();
        lbr::Strategy::action_probs(agent, &public, hole, &mut out);
        out.as_slice()
            .iter()
            .map(|&(a, p)| (a, p.to_bits()))
            .collect::<Vec<_>>()
    };
    assert_eq!(probs(&today), probs(&with));
}

/// The preflop search refuses preflop tables that record cells (a preflop table's cells are
/// the starting hands), and tables of another blueprint's storage groups.
#[test]
fn the_preflop_search_refuses_tables_it_cannot_read() {
    let dir = Scratch::new("p7-preflop-refuse");
    let (plain, _) = blueprint(Kind::Plain, &dir.0);
    let (coarse, _) = blueprint(Kind::Coarse, &dir.0);
    let (perm, _) = blueprint(Kind::Reversed, &dir.0);
    let (plain, coarse, perm) = (Arc::new(plain), Arc::new(coarse), Arc::new(perm));
    let pf = |bp: &Arc<TableBlueprint<Category>>, t: LeafTables| {
        TablePreflop::new(Arc::clone(bp), Some(Arc::new(t)), Some(preflop_settings()))
    };
    assert!(pf(&coarse, preflop_tables(&coarse, false)).is_ok());
    let mut t = preflop_tables(&plain, false);
    t.header.cells = Some(cells_info(9, "category"));
    let e = pf(&plain, t).err().unwrap();
    assert!(e.contains("cells"), "{e}");
    // Another sharing's tables: the coarse groups' for the permuted identity, and back.
    let e = pf(&perm, preflop_tables(&coarse, false)).err().unwrap();
    assert!(e.contains("storage groups"), "{e}");
    assert!(pf(&coarse, preflop_tables(&perm, false)).is_err());
}

/// The heads-up agent's blueprint stores by decision point on its own flop buckets: it
/// refuses tables that record storage groups or cells, turn and preflop tables alike.
#[test]
fn the_heads_up_agent_refuses_tables_with_groups_or_cells() {
    use abstract_game::{AbstractGame, GameConfig, Menus};
    use blueprint::{Blueprint, StrategyFile};
    use cfr::{Mccfr, MccfrConfig, Sampling, Solver};
    let game = AbstractGame::new(GameConfig::new(20, Menus::standard()), Category).unwrap();
    let mut solver = Mccfr::new(game, MccfrConfig::new(Sampling::External, 7));
    solver.run(10);
    let file = StrategyFile::from_solver(&solver, None, None, 0.0).file;
    let config = solver.game().config().clone();
    let bp = Arc::new(Blueprint::new(AbstractGame::new(config, Category).unwrap(), file).unwrap());
    let header = |start: Start, groups: bool, cells: bool| Header {
        nodes: Vec::new(),
        buckets: if start == Start::Turn { 9 } else { 169 },
        start,
        lanes: MODICUM_LANES,
        deals: 0,
        seed: 0,
        bias: search::leaf::BIAS,
        prior_deals: search::leaf::PRIOR_DEALS,
        strategy: "in memory".into(),
        strategy_hash: "0".into(),
        cell_deals: [0; 3],
        seconds: 0.0,
        rake: None,
        groups: groups.then(|| LeafGroups {
            fingerprint: 1,
            representative: Representative::MedianSpr,
            representatives: Vec::new(),
        }),
        cells: cells.then(|| cells_info(9, "category")),
    };
    let tables =
        |start, groups, cells| Arc::new(LeafTables::new(header(start, groups, cells), Vec::new()));
    let turn = |groups, cells| {
        let (bp, t) = (Arc::clone(&bp), tables(Start::Turn, groups, cells));
        std::panic::catch_unwind(move || {
            let _ = SearchAgent::new(bp, Some(t), Settings::default());
        })
        .is_ok()
    };
    let preflop = |groups, cells| {
        let (bp, t) = (Arc::clone(&bp), tables(Start::Flop, groups, cells));
        std::panic::catch_unwind(move || {
            let _ = SearchAgent::new(bp, None, Settings::default()).with_preflop_leaf(Some(t));
        })
        .is_ok()
    };
    assert!(turn(false, false) && preflop(false, false));
    assert!(!turn(true, false) && !turn(false, true));
    assert!(!preflop(true, false) && !preflop(false, true));
}

/// The agents' cells path: `leaf-cells=DIR` in a `search6:` name names the cells, which are
/// not in its label (no directories there); a folder that isn't there is refused.
#[test]
fn a_search6_name_s_leaf_cells_are_read_and_a_missing_folder_is_refused() {
    let n = Named::parse("/m/b.bps?leaf=/l/b.leaf&leaf-cells=/c/k200").unwrap();
    assert_eq!(n.leaf_cells, Some(PathBuf::from("/c/k200")));
    assert_eq!(n.label(), "search6:b.bps");
    assert_eq!(Named::parse("/m/b.bps").unwrap().leaf_cells, None);
    let info = blueprint::TablesInfo {
        buckets: [169, 200, 200, 200],
        checksums: ["flop".into(), "turn".into(), "river".into()],
        river_feature: "ochs8".into(),
    };
    let e = load_leaf_cells(Path::new("/nonexistent/cells"), &info)
        .err()
        .unwrap()
        .to_string();
    assert!(e.contains("leaf cells /nonexistent/cells"), "{e}");
}

/// The agents' cells path on built bucket tables, end to end through `search6:` names
/// (`Named::open`, `Search6::open_with_cells`): a small table blueprint on
/// `BLUEPRINT_TABLES`, its turn leaf tables built with those tables' flop buckets as cells
/// and without; tables with cells open only with their cells (the agent then holds them),
/// tables without cells refuse cells, a folder that isn't there is refused, and so are cells
/// whose flop table was built over another turn table (`BLUEPRINT_OTHER_TABLES`), all on the
/// header, before the tables load.
#[test]
#[ignore = "needs built tables: set BLUEPRINT_TABLES (and BLUEPRINT_OTHER_TABLES)"]
fn a_search6_name_s_leaf_cells_must_be_the_tables_own() {
    use blueprint::{Buckets, Load, TableRun, TableSpec, Training};
    let Some(tables) = std::env::var_os("BLUEPRINT_TABLES").map(PathBuf::from) else {
        eprintln!("BLUEPRINT_TABLES is not set: nothing to check");
        return;
    };
    let dir = Scratch::new("p7-names");
    let buckets = Arc::new(Buckets::load(&tables).unwrap());
    let spec = TableSpec {
        players: 3,
        stack_bb: 10,
        menu: "minimal".into(),
        abstraction: tables.clone(),
        training: Training {
            threads: 2,
            ..Training::default()
        },
        ante: 0,
        rake: Default::default(),
        limp: None,
        share: None,
    };
    let mut run = TableRun::open_with(spec, &dir.0.join("run"), buckets).unwrap();
    run.train(20_000, None).unwrap();
    let file = dir.0.join("table.bps");
    run.export().unwrap().file.save(&file).unwrap();
    let bp = TableBlueprint::open(&file, Some(&tables), Load::Read).unwrap();
    let cells = load_leaf_cells(&tables, bp.game().bucketer().info()).unwrap();
    let config = BuildConfig {
        deals: 4_000,
        seed: 3,
        block: 1_000,
        lanes: BOTH_LANES,
        start: Start::Turn,
        rake: Rake::NONE,
    };
    let (celled, plain) = (dir.0.join("celled.leaf"), dir.0.join("plain.leaf"));
    search::leaf::build(
        &TableLeaves::new(&bp, Start::Turn).with_cells(cells),
        &file,
        &config,
        |_| {},
    )
    .unwrap()
    .save(&celled)
    .unwrap();
    search::leaf::build(&TableLeaves::new(&bp, Start::Turn), &file, &config, |_| {})
        .unwrap()
        .save(&plain)
        .unwrap();
    let open = |leaf: &Path, cells: Option<&Path>| {
        let mut name = format!(
            "{}?tables={}&leaf={}",
            file.display(),
            tables.display(),
            leaf.display()
        );
        if let Some(c) = cells {
            name += &format!("&leaf-cells={}", c.display());
        }
        Named::parse(&name).unwrap().open(None, Load::Read)
    };
    let agent = open(&celled, Some(&tables)).unwrap();
    assert!(agent.cells.is_some() && agent.leaf.as_ref().unwrap().header.cells.is_some());
    assert!(open(&plain, None).unwrap().cells.is_none());
    let e = open(&celled, None).err().unwrap();
    assert!(e.contains("built with cells"), "{e}");
    let e = open(&plain, Some(&tables)).err().unwrap();
    assert!(e.contains("give no cells"), "{e}");
    let e = open(&celled, Some(Path::new("/nonexistent/cells")))
        .err()
        .unwrap();
    assert!(e.contains("/nonexistent/cells"), "{e}");
    match std::env::var_os("BLUEPRINT_OTHER_TABLES").map(PathBuf::from) {
        Some(other) => {
            let e = open(&celled, Some(&other)).err().unwrap();
            assert!(e.contains("built over turn table"), "{e}");
        }
        None => eprintln!("BLUEPRINT_OTHER_TABLES is not set: other cells not checked"),
    }
}
