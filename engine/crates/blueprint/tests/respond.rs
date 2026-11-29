//! BR6 (Phase 8): a response trained against a fixed table strategy beats it in the
//! abstract game, by much more than the strategy beats itself, and its file is a strategy
//! file of the same game.

mod common;

use std::sync::Arc;

use abstract_game::{Menus, Size, TableGame, TableMenus};
use blueprint::{response_value, FileGame, ResponseGame, StrategyFile};
use cfr::{Game, Mccfr, MccfrConfig, Node, Rng, Sampling, Solver};
use common::Category;

fn table() -> TableGame<Category> {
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
    TableGame::new(3, 8, &menus, Category, 1 << 22).unwrap()
}

/// A weak blueprint: a few iterations of training.
fn weak(game: TableGame<Category>) -> (Arc<TableGame<Category>>, StrategyFile) {
    let mut solver = Mccfr::new(game, MccfrConfig::new(Sampling::External, 3));
    solver.run(if cfg!(debug_assertions) { 100 } else { 500 });
    let file = StrategyFile::from_table_solver(&solver, None, None, 0.0).file;
    // The same game again (the solver owns the one it trained on).
    (Arc::new(table()), file)
}

#[test]
fn the_response_game_draws_seats_and_the_files_actions() {
    let (game, file) = weak(table());
    let response = ResponseGame::new(game.clone(), &file).unwrap();
    assert_eq!(response.num_players(), 1);
    let mut out = Vec::new();
    let root = response.root();
    assert_eq!(response.node(&root), Node::Chance);
    response.chance_outcomes(&root, &mut out);
    assert_eq!(out.len(), 3);
    // Deal and walk: at another seat's decision the chances are the file's, summing to 1;
    // at the trained seat's it is player 0's, with the table's own key.
    let mut rng = Rng::new(9);
    let mut scratch = Vec::new();
    let (mut theirs, mut ours) = (0, 0);
    for _ in 0..200 {
        let mut s = response.root();
        loop {
            match response.node(&s) {
                Node::Terminal => break,
                Node::Chance => {
                    if s.seat != u8::MAX && matches!(game.node(&s.table), Node::Player(_)) {
                        out.clear();
                        response.chance_outcomes(&s, &mut out);
                        let total: f64 = out.iter().map(|o| o.1).sum();
                        assert!((total - 1.0).abs() < 1e-9);
                        theirs += 1;
                    }
                    let a = response.sample_chance(&s, &mut rng, &mut scratch);
                    response.apply(&mut s, a);
                }
                Node::Player(p) => {
                    assert_eq!(p, 0);
                    assert_eq!(game.node(&s.table), Node::Player(s.seat as usize));
                    assert_eq!(response.info_key(&s), game.info_key(&s.table));
                    ours += 1;
                    let mut legal = Vec::new();
                    response.legal_actions(&s, &mut legal);
                    response.apply(&mut s, legal[rng.below(legal.len())]);
                }
            }
        }
        let u = response.utility(&s, 0);
        assert_eq!(u, game.utility(&s.table, s.seat as usize));
    }
    assert!(theirs > 100 && ours > 100, "{theirs} {ours}");
    // One seat only: the trained seat is fixed.
    let fixed = ResponseGame::new(game.clone(), &file).unwrap().seat(2);
    assert_eq!(fixed.node(&fixed.root()), Node::Chance);
    assert_eq!(fixed.root().seat, 2);
    assert_eq!(fixed.game_info(), file.header.game);
}

#[test]
fn a_response_beats_the_strategy_it_answers() {
    let (game, file) = weak(table());
    let response = ResponseGame::new(game.clone(), &file).unwrap();
    let mut solver = Mccfr::new(response, MccfrConfig::new(Sampling::External, 1));
    solver.run(if cfg!(debug_assertions) {
        3_000
    } else {
        30_000
    });
    let br = StrategyFile::from_file_game(&solver, None, None, None, 0.0).file;
    // A file of the same game, which loads wherever the strategy does.
    assert_eq!(br.header.game, file.header.game);
    assert!(br.check_game(&*game).is_ok());

    let hands = if cfg!(debug_assertions) {
        20_000
    } else {
        200_000
    };
    let against = response_value(&game, &br, &file, None, hands, 8401).unwrap();
    let itself = response_value(&game, &file, &file, None, hands, 8401).unwrap();
    assert_eq!(against.hands, hands);
    assert_eq!(against.by_seat.iter().map(|s| s.2).sum::<u64>(), hands);
    // The strategy against itself wins nothing on average (zero-sum, seats drawn evenly);
    // the response wins clearly.
    assert!(itself.bb_per_100.abs() < 4.0 * itself.std_err, "{itself:?}");
    assert!(
        against.bb_per_100 - itself.bb_per_100 > 5.0 * against.std_err,
        "{against:?} against {itself:?}"
    );
    // The same seed gives the same hands, on any number of threads.
    assert_eq!(
        response_value(&game, &br, &file, None, 5_000, 3).unwrap(),
        response_value(&game, &br, &file, None, 5_000, 3).unwrap()
    );
    // One seat at a time: only that seat plays the response.
    let seat0 = response_value(&game, &br, &file, Some(0), 5_000, 3).unwrap();
    assert_eq!(seat0.by_seat[0].2, 5_000);
    assert_eq!(seat0.by_seat[1].2, 0);
}
