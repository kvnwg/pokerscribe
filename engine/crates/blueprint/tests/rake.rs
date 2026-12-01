//! Antes and the rake in blueprint files (Phase 10): the header records them, and leaves
//! them out when there are none so older files read and write the same; a game without
//! them refuses the file; the blueprint plays real hands with antes along its tree; and a
//! strategy trained with a rake plays only at the same rake unless asked.

mod common;

use abstract_game::{AbstractGame, GameConfig, Menus, Rake, TableGame, TableRules};
use blueprint::{check_rake, Blueprint, RakeInfo, StrategyFile, TableBlueprint};
use cfr::{Mccfr, MccfrConfig, Rng, Sampling, Solver};
use common::{deal, table, table_menus, trained, Category};
use lbr::PublicState;
use nlhe::{Card, Config, Deal, State};

const K1: Rake = Rake::new(500, Some(300), true);

fn raked_game(ante: u32, rake: Rake) -> AbstractGame<Category> {
    let config = GameConfig::new(8, Menus::minimal())
        .with_ante(ante)
        .with_rake(rake);
    AbstractGame::new(config, Category).unwrap()
}

#[test]
fn a_heads_up_file_records_its_ante_and_rake() {
    let mut solver = Mccfr::new(raked_game(10, K1), MccfrConfig::new(Sampling::External, 7));
    solver.run(if cfg!(debug_assertions) { 100 } else { 1_000 });
    let file = StrategyFile::from_solver(&solver, None, None, 0.0).file;
    assert_eq!(file.header.game.ante, 10);
    assert_eq!(
        file.header.game.rake,
        Some(RakeInfo {
            basis_points: 500,
            cap: Some(300),
            no_flop_no_drop: true
        })
    );
    assert_eq!(file.header.game.rake(), K1);
    let header = serde_json::to_value(&file.header).unwrap();
    assert_eq!(header["game"]["ante"], 10, "{header}");
    assert_eq!(header["game"]["rake"]["cap"], 300, "{header}");
    let back = StrategyFile::from_bytes(&file.to_bytes()).unwrap();
    assert_eq!(back, file);

    // The same game passes; without the ante, the rake or both it is another game.
    assert!(back.check_game(solver.game()).is_ok());
    assert!(back.check_game(&raked_game(0, K1)).is_err());
    assert!(back.check_game(&raked_game(10, Rake::NONE)).is_err());
    assert!(back.check_game(&raked_game(10, Rake::new(500, None, true))).is_err());
    assert!(back.check_game(&common::game(8, Menus::minimal())).is_err());
    let plain = StrategyFile::from_solver(&trained(8, Menus::minimal(), 50), None, None, 0.0).file;
    assert!(plain.check_game(solver.game()).is_err());
    assert_eq!(plain.header.game.rake(), Rake::NONE);
    assert_eq!(plain.header.game.ante, 0);

    // Real hands with the ante follow the tree from the root.
    let bp = Blueprint::new(raked_game(10, K1), back).unwrap();
    let tree = bp.game().tree();
    let mut rng = Rng::new(3);
    let mut decisions = 0;
    for hand in 0..200 {
        let cards = deal(&mut rng, 9);
        let board: [Card; 5] = cards[4..9].try_into().unwrap();
        let button = hand % 2;
        let config = Config::new(&[800, 800], 50, 100, 10, button).unwrap();
        let hole = [[cards[0], cards[1]], [cards[2], cards[3]]];
        let mut real = State::new(&config, Deal::new(&hole, board).unwrap()).unwrap();
        let mut node = 0u32;
        loop {
            assert_eq!(bp.decision_point(&PublicState::new(&real)), Some(node));
            decisions += 1;
            let edges = tree.edges(node);
            let edge = edges[rng.below(edges.len())];
            real.apply(bp_action(&real, edge.action)).unwrap();
            match edge.next() {
                abstract_game::Next::Decision(n) => node = n,
                abstract_game::Next::End(_) => break,
            }
            if real.is_terminal() {
                break;
            }
        }
    }
    assert!(decisions > 400);
}

/// The real action of a tree action: the tree's chips are the real chips here, as the
/// real hand starts where the tree does.
fn bp_action(real: &State, action: nlhe::Action) -> nlhe::Action {
    match action {
        nlhe::Action::Check | nlhe::Action::Call => {
            if real.legal_actions().check {
                nlhe::Action::Check
            } else {
                nlhe::Action::Call
            }
        }
        other => other,
    }
}

#[test]
fn a_table_file_records_its_ante_and_rake() {
    let rules = TableRules { ante: 12, rake: K1 };
    let game = || TableGame::with_rules(3, 8, rules, &table_menus(), Category, 1 << 22).unwrap();
    let mut solver = Mccfr::new(game(), MccfrConfig::new(Sampling::External, 5));
    solver.run(if cfg!(debug_assertions) { 100 } else { 1_000 });
    let file = StrategyFile::from_table_solver(&solver, None, None, 0.0).file;
    assert_eq!(file.header.game.players, 3);
    assert_eq!(file.header.game.ante, 12);
    assert_eq!(file.header.game.rake(), K1);
    assert!(file.check_game(&game()).is_ok());
    assert!(file.check_game(&table(3, 8)).is_err());
    let plain = StrategyFile::from_table_solver(&common::table_trained(3, 8, 20), None, None, 0.0);
    assert!(plain.file.check_game(&game()).is_err());
    let header = serde_json::to_value(&plain.file.header).unwrap();
    assert!(header["game"].get("ante").is_none(), "{header}");
    assert!(header["game"].get("rake").is_none(), "{header}");

    // The blueprint starts real hands with the ante at the root.
    let bp = TableBlueprint::new(game(), file).unwrap();
    let mut rng = Rng::new(4);
    for button in 0..3 {
        let cards = deal(&mut rng, 11);
        let hole: Vec<[Card; 2]> = (0..3).map(|i| [cards[2 * i], cards[2 * i + 1]]).collect();
        let board: [Card; 5] = cards[6..11].try_into().unwrap();
        let config = Config::new(&[800; 3], 50, 100, 12, button).unwrap();
        let real = State::new(&config, Deal::new(&hole, board).unwrap()).unwrap();
        assert_eq!(bp.decision_point(&PublicState::new(&real)), Some(0));
    }
}

#[test]
fn a_raked_strategy_plays_only_at_its_rake_unless_asked() {
    let none = Rake::NONE;
    let other = Rake::new(500, Some(200), true);
    // Unraked strategies play anywhere.
    assert!(check_rake(&none, &none, false).is_ok());
    assert!(check_rake(&none, &K1, false).is_ok());
    // Raked ones at their own rake, or when asked.
    assert!(check_rake(&K1, &K1, false).is_ok());
    let err = check_rake(&K1, &none, false).unwrap_err();
    assert!(err.contains("the table's is none"), "{err}");
    assert!(check_rake(&K1, &other, false).is_err());
    assert!(check_rake(&K1, &none, true).is_ok());
    assert!(check_rake(&K1, &other, true).is_ok());
}
