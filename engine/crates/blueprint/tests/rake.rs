//! Antes and the rake in blueprint files (Phase 10): the header records them, and leaves
//! them out when there are none so older files read and write the same; a game without
//! them refuses the file; the blueprint plays real hands with antes along its tree; and a
//! strategy trained with a rake plays only at the same rake unless asked. Without them files
//! and specs are the same, byte for byte (a hash printed on the commit before, 7999d95).

mod common;

use abstract_game::{AbstractGame, GameConfig, Menus, Rake, TableGame, TableRules};
use blueprint::{check_ante, check_rake, Blueprint, RakeInfo, Spec, StrategyFile, TableBlueprint};
use cfr::{Mccfr, MccfrConfig, Rng, Sampling, Solver};
use common::{deal, table, table_menus, table_trained, trained, Category};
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
    assert!(back
        .check_game(&raked_game(10, Rake::new(500, None, true)))
        .is_err());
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

#[test]
fn a_strategy_trained_with_an_ante_plays_only_at_its_ante_unless_asked() {
    assert!(check_ante(0, 0, false).is_ok());
    assert!(check_ante(0, 25, false).is_ok());
    assert!(check_ante(25, 25, false).is_ok());
    let err = check_ante(25, 0, false).unwrap_err();
    assert!(
        err.contains("ante of 25 chips") && err.contains("is 0"),
        "{err}"
    );
    assert!(check_ante(25, 50, false).is_err());
    assert!(check_ante(25, 0, true).is_ok());
}

/// The gate's LBR (`gate::lbr_table`) plays a spec's blueprint at the spec's rake, and a spec
/// with an ante is refused before any training: LBR plays without antes.
#[test]
fn the_gate_measures_at_the_specs_rake_and_refuses_an_ante() {
    use blueprint::gate::{lbr_table, run_plan, LbrPlan, Plan, PlannedRun, StopRule};
    use blueprint::Training;
    let spec = |ante: u32, rake: format::Rake| Spec {
        stack_bb: 20,
        menu: "minimal".into(),
        abstraction: "no-such-tables".into(),
        training: Training::default(),
        ante,
        rake,
    };
    let lbr = LbrPlan {
        hands: 100,
        seed: 3,
        settings: vec!["fc34".into()],
    };
    let plain = lbr_table(&spec(0, format::Rake::NONE), &lbr).unwrap();
    assert_eq!((plain.stack, plain.rake), (2_000, Rake::NONE));
    assert_eq!((plain.hands, plain.seed), (100, 3));
    // K1 in chips at blinds of 50 and 100: 5%, at most 300, no flop no drop.
    let raked = lbr_table(&spec(0, format::Rake::K1), &lbr).unwrap();
    assert_eq!(raked.rake, K1);
    let err = lbr_table(&spec(25, format::Rake::NONE), &lbr).unwrap_err();
    assert!(err.contains("LBR plays without antes"), "{err}");
    // A plan with such a run stops at once, before opening the run (its bucket tables
    // don't even exist) or training anything.
    let dir = std::env::temp_dir().join(format!("blueprint-gate-ante-{}", std::process::id()));
    let plan = Plan {
        dir: dir.clone(),
        first: 10,
        max: 20,
        save_every_minutes: None,
        stage_lbr: lbr.clone(),
        final_lbr: lbr,
        stop: StopRule {
            relative: 0.1,
            sigmas: 1.0,
            max_change: None,
        },
        runs: vec![PlannedRun {
            name: "anted".into(),
            spec: spec(25, format::Rake::NONE),
        }],
        final_readings: vec![],
    };
    let err = run_plan(&plan).unwrap_err().to_string();
    assert!(
        err.contains("anted") && err.contains("LBR plays without antes"),
        "{err}"
    );
    assert!(!dir.join("anted").exists());
    std::fs::remove_dir_all(&dir).unwrap();
}

fn fnv(h: &mut u64, bytes: &[u8]) {
    for &b in bytes {
        *h ^= b as u64;
        *h = h.wrapping_mul(0x0100_0000_01b3);
    }
}

/// FNV-1a of the bytes below, printed on the commit before the rake (7999d95).
const PINNED: u64 = 0x6fa8_514a_b411_a58b;

#[test]
fn files_and_specs_without_a_rake_are_byte_for_byte_as_before() {
    let mut h = 0xcbf2_9ce4_8422_2325u64;
    let hu = StrategyFile::from_solver(&trained(8, Menus::minimal(), 2_000), None, None, 0.0).file;
    fnv(&mut h, &hu.to_bytes());
    let table = StrategyFile::from_table_solver(&table_trained(3, 8, 300), None, None, 0.0).file;
    fnv(&mut h, &table.to_bytes());
    let root = std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join("../../..");
    for spec in [
        "docs/research/runs/phase5_100bb/run/standard-k200/spec.json",
        "docs/research/runs/phase5_gate/after/rich/spec.json",
        "docs/research/runs/phase5_gate/after/specs/bench-standard-k200-prune1e4.json",
    ] {
        let text = std::fs::read_to_string(root.join(spec)).unwrap();
        fnv(&mut h, Spec::from_json(&text).unwrap().to_json().as_bytes());
    }
    assert_eq!(h, PINNED, "{h:#018x}");
}
