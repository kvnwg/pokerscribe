//! Strategy files of table games (Phase 8): the file holds a table game's average strategy
//! as it holds the heads-up one's, its header says how many seats, the wrong game is
//! refused, and heads-up files are written exactly as before.

mod common;

use abstract_game::{Menus, Size, TableGame, TableMenus};
use blueprint::{decode, GameInfo, Layout, StrategyFile, TableSpec, Training};
use cfr::{Mccfr, MccfrConfig, Policy, Sampling, Solver};
use common::{trained, Category};

/// A small table menu: one raise size a street, then all in.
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

fn table(players: usize, stack_bb: u32) -> TableGame<Category> {
    TableGame::new(players, stack_bb, &menus(), Category, 1 << 22).unwrap()
}

fn table_trained(players: usize, iterations: u64) -> Mccfr<TableGame<Category>> {
    let mut solver = Mccfr::new(table(players, 8), MccfrConfig::new(Sampling::External, 5));
    solver.run(iterations);
    solver
}

#[test]
fn a_table_file_holds_the_average_strategy() {
    let iterations = if cfg!(debug_assertions) { 500 } else { 5_000 };
    let solver = table_trained(3, iterations);
    let spec = TableSpec {
        players: 3,
        stack_bb: 8,
        menu: "test".into(),
        abstraction: "/nowhere".into(),
        training: Training::default(),
    };
    let export = StrategyFile::from_table_solver(&solver, Some(spec.clone()), None, 2.0);
    let file = &export.file;
    let g = solver.game();
    let layout = Layout::of_table(g);
    assert_eq!(file.header.game.players, 3);
    assert_eq!(file.header.game.stack, 800);
    assert_eq!(file.header.game.decision_points, g.tree().len() as u64);
    assert!(
        file.header.game.menu.contains("two players"),
        "{}",
        file.header.game.menu
    );
    assert_eq!(file.header.table.as_ref(), Some(&spec));
    assert!(file.header.spec.is_none());
    assert_eq!(file.header.info_sets, layout.info_sets());
    assert_eq!(file.header.info_sets as u128, g.info_sets());
    assert_eq!(file.header.iterations, iterations);
    assert!(file.header.visited > 0 && file.header.visited <= file.header.info_sets);

    // Every information set the solver met holds its average strategy, or its current
    // one where training left no strategy sums.
    let average = solver.average_policy();
    let current = solver.current_policy();
    let sums = solver.strategy_sums();
    let nodes = g.tree().len() as u64;
    for (i, set) in average.table().sets().iter().enumerate() {
        let key = average.table().key(i as u32);
        let (node, bucket) = ((key % nodes) as u32, key / nodes);
        assert_eq!(layout.street(node), g.tree().node(node).street.index());
        let start = layout.start(node, bucket);
        let n = set.num_actions as usize;
        assert_eq!(n, layout.actions(node));
        let mut stored = vec![0.0; n];
        decode(&file.probs[start..start + n], &mut stored);
        let mut want = vec![0.0; n];
        if sums[set.range()].iter().sum::<f64>() > 0.0 {
            average.action_probs(key, &mut want);
        } else {
            current.action_probs(key, &mut want);
        }
        for (a, b) in stored.iter().zip(&want) {
            assert!((a - b).abs() < 1e-4, "{key}: {stored:?} against {want:?}");
        }
    }

    // Saved and read back whole; the same game passes, any other is refused.
    let back = StrategyFile::from_bytes(&file.to_bytes()).unwrap();
    assert_eq!(&back, file);
    assert!(back.check_game(g).is_ok());
    assert!(back.check_game(&table(4, 8)).is_err());
    assert!(back.check_game(&table(3, 9)).is_err());
    // Not the heads-up game either, even at two seats: a table menu makes another tree.
    let heads_up = trained(8, Menus::minimal(), 10);
    assert!(back.check_game(heads_up.game()).is_err());
    let two = StrategyFile::from_table_solver(&table_trained(2, 10), None, None, 0.0).file;
    assert!(two.check_game(heads_up.game()).is_err());
    assert!(two.header.game.menu.contains("two players"));

    // The change measure works on table files as on heads-up ones.
    let mut more = solver;
    more.run(iterations);
    let later = StrategyFile::from_table_solver(&more, None, None, 0.0);
    assert_eq!(file.change_from(file, &layout, &export.weights), 0.0);
    let change = later.file.change_from(file, &layout, &later.weights);
    assert!(change > 0.0 && change < 1.0, "{change}");
}

#[test]
fn heads_up_headers_are_unchanged() {
    let solver = trained(8, Menus::minimal(), 50);
    let file = StrategyFile::from_solver(&solver, None, None, 0.0).file;
    let header = serde_json::to_value(&file.header).unwrap();
    assert!(header["game"].get("players").is_none(), "{header}");
    assert!(header.get("table").is_none(), "{header}");
    assert_eq!(file.header.game.players, 2);
    // A header written before table games (no `players`, no `table`) reads as heads-up.
    let mut old = header.clone();
    old["game"].as_object_mut().unwrap().remove("players");
    let game: GameInfo = serde_json::from_value(old["game"].clone()).unwrap();
    assert_eq!(game, file.header.game);
}
