//! `six-mwi`, the bigger six-max tree (`docs/research/runs/big_tree/PLAN.md`): limps from every
//! seat, a pot-size raise in pots of three or more, and opens that grow with the limpers.
//!
//! - It is the lab's tree: the menu of the audit's own spec, which `docs/research/runs/
//!   tree_choice/` trained. (`abstract_game`'s `the_named_menus_have_the_sizes_the_plan_quotes`
//!   pins its decision points and slots at 10 and at 200 groups.)
//! - The bot reads every line of the tree as itself, limps included, for every seat.
//! - Off the tree, a limp is still read as a limp and a raise as a raise.
//! - It trains on every hand, saves, stops, resumes and plays, against today's tree too.

mod common;

use std::sync::Arc;

use abstract_game::{parse_table_menus, Limp, TableGame, TableMenus, TableNext};
use blueprint::seat::answering_agent;
use blueprint::table_match::{run, OtherSeat, TableMatch};
use blueprint::{FileGame, Load, ReadRules, StrategyFile, TableBlueprint, TableSpec};
use cfr::{Mccfr, MccfrConfig, Rng, Sampling, Solver};
use common::{deal, real_table, Category};
use lbr::PublicState;
use nlhe::{Action, Card, State, Street};

const NAME: &str = "six-mwi";

fn game(menu: &str, stack_bb: u32) -> TableGame<Category> {
    let menus = TableMenus::by_name(menu).unwrap();
    TableGame::new(6, stack_bb, &menus, Category, 1 << 24).unwrap()
}

fn every_hand(menu: &str, stack_bb: u32, seed: u64, threads: usize) -> Mccfr<TableGame<Category>> {
    let game = game(menu, stack_bb);
    let layout = game.dense_layout().unwrap();
    let config = MccfrConfig::new(Sampling::EveryHand, seed)
        .threads(threads)
        .compact(100.0)
        .regret_floor(-3.1e6)
        .linear(20, 200);
    Mccfr::every_hand(game, config, layout)
}

fn file_of(solver: &Mccfr<TableGame<Category>>) -> StrategyFile {
    StrategyFile::from_table_solver(solver, None, None, 0.0).file
}

/// The rules every file plays with (`read=never-all-in+near-all-in`).
fn rules() -> ReadRules {
    ReadRules::parse("never-all-in+near-all-in").unwrap()
}

fn hand(stack_bb: u32, rng: &mut Rng) -> State {
    let cards = deal(rng, 17);
    let hole: Vec<[Card; 2]> = (0..6).map(|k| [cards[2 * k], cards[2 * k + 1]]).collect();
    let board = [cards[12], cards[13], cards[14], cards[15], cards[16]];
    real_table(stack_bb * 100, rng.below(6), &hole, board)
}

#[test]
fn the_named_tree_is_the_labs() {
    let specs = concat!(
        env!("CARGO_MANIFEST_DIR"),
        "/../../../docs/research/runs/audit_2026_12_23/programs/x21/specs"
    );
    let lab = |name: &str| {
        let text = std::fs::read_to_string(format!("{specs}/{name}.json")).unwrap();
        TableSpec::from_json(&text).unwrap()
    };
    let named = |menu: &str| TableSpec {
        menu: menu.into(),
        limp: None,
        ..lab("MWI")
    };
    assert_eq!(named(NAME).menus(), lab("MWI").menus());
    assert_eq!(named("six-lean").menus(), lab("S").menus());
    assert_ne!(named(NAME).menus(), lab("MW").menus());
    let menus = named(NAME).menus().unwrap();
    assert_eq!((menus.limp, menus.validate()), (Limp::Merged, Ok(())));
    // Its text, as a spec could write it out.
    let text = "pre_hu=2.5x+1.5l,a/3x,a/2.25x,a/a pre_mw=2.5x+1.5l,a/3x,a/2.25x,a/a \
                open_sb=3x+1.5l,a flop_mw=0.5,a/1,a/- turn_mw=0.66,a/1,a/- \
                river_mw=0.66,a/1,a/- limp=merged";
    assert_eq!(parse_table_menus(text), Ok(menus));
}

/// Random hands that only make the tree's own moves: the bot's reading is the hand itself.
#[test]
fn every_line_of_the_tree_is_read_as_itself() {
    const STACK: u32 = 40;
    let mut solver = every_hand(NAME, STACK, 1, 1);
    solver.run(5);
    let bp = TableBlueprint::new(game(NAME, STACK), file_of(&solver))
        .unwrap()
        .with_read_rules(rules());
    let tree = bp.game().tree();
    let mut rng = Rng::new(7);
    let (mut spots, mut limps, mut limped_flops) = (0, 0, 0);
    for _ in 0..4_000 {
        let mut real = hand(STACK, &mut rng);
        let (mut at, mut limped) = (0u32, false);
        loop {
            let public = PublicState::new(&real);
            let (node, line) = bp.reading(&public);
            assert_eq!(node, Some(at), "{:?}", real.history());
            assert_eq!(bp.decision_points_mapped(&public), vec![(at, 1.0)]);
            let own: Vec<Action> = real.history().iter().map(|m| m.action).collect();
            let read: Vec<Action> = line.iter().map(|&(_, a)| a).collect();
            assert_eq!(read, own);
            spots += 1;
            let actions: Vec<Action> = tree.actions(at).collect();
            // Limps and calls half the time before the flop: random moves seldom see a flop.
            let call = actions
                .iter()
                .position(|a| matches!(a, Action::Check | Action::Call));
            let i = match call {
                Some(i) if real.street() == Street::Preflop && rng.below(2) == 0 => i,
                _ => rng.below(actions.len()),
            };
            let unraised = real.street() == Street::Preflop && real.max_bet() == 100;
            if unraised && actions[i] == Action::Call {
                limps += 1;
                limped = true;
            }
            let street = real.street();
            real.apply(actions[i]).unwrap();
            match tree.next(at, i) {
                TableNext::Node(next) => at = next,
                _ => break,
            }
            if street == Street::Preflop && real.street() == Street::Flop && limped {
                limped_flops += 1;
            }
        }
    }
    assert!(
        spots > 20_000 && limps > 2_000 && limped_flops > 500,
        "{spots} {limps} {limped_flops}"
    );
}

/// Random hands with raises of any size: whatever the bot makes of the sizes, a limp or a call
/// is never read as a raise, nor a raise as a call.
#[test]
fn off_the_tree_a_limp_is_still_a_limp() {
    const STACK: u32 = 40;
    let bps: Vec<TableBlueprint<Category>> = [NAME, "six-lean"]
        .iter()
        .map(|menu| {
            let mut solver = every_hand(menu, STACK, 1, 1);
            solver.run(5);
            TableBlueprint::new(game(menu, STACK), file_of(&solver))
                .unwrap()
                .with_read_rules(rules())
        })
        .collect();
    let kind = |a: Action| match a {
        Action::Fold => 0,
        Action::Check | Action::Call => 1,
        Action::RaiseTo(_) => 2,
    };
    let mut rng = Rng::new(8);
    let (mut raises, mut misread) = (0, [0; 2]);
    for _ in 0..4_000 {
        let mut real = hand(STACK, &mut rng);
        while real.current_player().is_some() {
            for (bp, misread) in bps.iter().zip(&mut misread) {
                let (_, line) = bp.reading(&PublicState::new(&real));
                // The line may be shorter: the abstract hand can end first (an all-in).
                for (m, &(_, read)) in real.history().iter().zip(&line) {
                    *misread += (kind(m.action) != kind(read)) as usize;
                }
            }
            let legal = real.legal_actions();
            let range = legal.raise.filter(|_| rng.below(3) == 0);
            let action = match range {
                Some(r) => {
                    // Mostly small: up to five times the smallest raise.
                    let top = r.max_to.min(5 * r.min_to);
                    raises += 1;
                    Action::RaiseTo(r.min_to + rng.below((top - r.min_to) as usize + 1) as u32)
                }
                None if legal.check => Action::Check,
                None if rng.below(4) == 0 => Action::Fold,
                None => Action::Call,
            };
            real.apply(action).unwrap();
        }
    }
    assert!(raises > 4_000, "{raises}");
    assert_eq!(misread[0], 0);
    // The test can fail: today's tree reads limps as raises.
    assert!(misread[1] > 1_000, "{}", misread[1]);
}

#[test]
fn it_trains_stops_resumes_and_plays() {
    const STACK: u32 = 12;
    let dir = std::env::temp_dir().join(format!("big-tree-{}", std::process::id()));
    std::fs::create_dir_all(&dir).unwrap();
    let mut once = every_hand(NAME, STACK, 3, 1);
    once.run(400);
    let file = file_of(&once);
    // Stopped inside a weighting interval, and again after the last.
    let ckpt = dir.join("a.ckpt");
    let mut solver = every_hand(NAME, STACK, 3, 1);
    for stop in [70, 311] {
        solver.run(stop - solver.iterations());
        solver.save(&ckpt).unwrap();
        let game = game(NAME, STACK);
        let layout = game.dense_layout().unwrap();
        solver = Mccfr::resume_every_hand(game, layout, &ckpt).unwrap();
        assert_eq!(solver.iterations(), stop);
    }
    solver.run(400 - solver.iterations());
    assert!(file.to_bytes() == file_of(&solver).to_bytes());

    // At one table with a file of today's tree, its own file read from the disk and mapped:
    // every move legal.
    let path = dir.join("mwi.bps");
    file.save(&path).unwrap();
    let mapped = StrategyFile::open(&path, Load::Map).unwrap();
    let mut lean = every_hand("six-lean", STACK, 4, 2);
    lean.run(400);
    let bps = [
        TableBlueprint::from_open(game(NAME, STACK), mapped).unwrap(),
        TableBlueprint::new(game("six-lean", STACK), file_of(&lean)).unwrap(),
    ]
    .map(|bp| Arc::new(bp.with_read_rules(rules())));
    let hook = |name: &str, _: &TableMatch| -> Option<Result<OtherSeat, String>> {
        let lean = name == "lean";
        let bp = bps[lean as usize].clone();
        let menu = if lean { "six-lean" } else { NAME };
        let spec = format!(
            r#"{{"players": 6, "stack_bb": {STACK}, "menu": "{menu}", "abstraction": "",
                "training": {{"seed": 3, "threads": 1}}}}"#
        );
        Some(Ok(OtherSeat {
            make: Box::new(move |name| answering_agent(name, bp.clone())),
            label: name.into(),
            spec: TableSpec::from_json(&spec).unwrap(),
            report: Box::new(|| serde_json::json!({})),
        }))
    };
    let mut m = TableMatch::new(vec!["mwi".into(), "lean".into()]);
    m.lineup = Some(vec![0, 1, 0, 1, 0, 1]);
    m.deals = 200;
    m.seed = 9;
    m.threads = 2;
    let results = run(&m, &hook).unwrap()["report"]["results"].clone();
    for r in results.as_array().unwrap() {
        assert!(r["hands"].as_u64().unwrap() > 0, "{r}");
        assert_eq!(r["illegal_actions"], 0, "{r}");
    }
    std::fs::remove_dir_all(&dir).unwrap();
}

/// `streamed_export` in the cloud trainer's config: the stage files and what their lines say are
/// the same with it as without, and it is refused where it can't work.
#[test]
#[ignore = "needs built tables: set BLUEPRINT_TABLES to their directory"]
fn the_cloud_trainer_streams_the_same_files() {
    use serde_json::{json, Value};
    let tables = std::env::var("BLUEPRINT_TABLES").expect("set BLUEPRINT_TABLES");
    let base = std::env::temp_dir().join(format!("big-tree-cloud-{}", std::process::id()));
    let run = |name: &str, change: &dyn Fn(&mut Value)| {
        let dir = base.join(name);
        std::fs::create_dir_all(&dir).unwrap();
        let mut config = json!({
            "spec": {"players": 6, "stack_bb": 12, "menu": NAME, "abstraction": tables,
                     "training": {"seed": 3, "threads": 1, "compact_scale": 100.0,
                                  "regret_floor": -3100000.0, "linear": [50, 500],
                                  "dense": {}, "every_hand": true}},
            "until": 2_000, "strategies": {"at": [500, 1_000]}, "stage_prefix": "big"});
        change(&mut config);
        let path = dir.join("config.json");
        std::fs::write(&path, config.to_string()).unwrap();
        let out = std::process::Command::new(env!("CARGO_BIN_EXE_blueprint"))
            .arg("--config")
            .arg(&path)
            .arg("--checkpoint-dir")
            .arg(&dir)
            .output()
            .unwrap();
        (out.status.success(), dir)
    };
    let stream = |c: &mut Value| c["streamed_export"] = json!(true);
    let (ok, plain) = run("plain", &|_| ());
    let (streamed_ok, streamed) = run("streamed", &stream);
    assert!(ok && streamed_ok);
    let lines = |dir: &std::path::Path| -> Vec<Value> {
        std::fs::read_to_string(dir.join("stages.jsonl"))
            .unwrap()
            .lines()
            .map(|l| serde_json::from_str(l).unwrap())
            .collect()
    };
    let (a, b) = (lines(&plain), lines(&streamed));
    assert_eq!((a.len(), b.len()), (3, 3));
    // Each file's bytes without the training's seconds: its header holds them as text, as its line does, and no two runs
    // take the same time.
    let sizes = |dir: &std::path::Path| -> Vec<u64> {
        let text = std::fs::read_to_string(dir.join("stages.jsonl")).unwrap();
        let seconds = |l: &str| l.split("\"train_seconds\":").nth(1).unwrap().split([',', '}']).next().unwrap().len();
        let bytes = |l: &str| serde_json::from_str::<Value>(l).unwrap()["strategy_bytes"].as_u64().unwrap();
        text.lines().map(|l| bytes(l) - seconds(l) as u64).collect()
    };
    assert_eq!(sizes(&plain), sizes(&streamed), "strategy_bytes");
    for (a, b) in a.iter().zip(&b) {
        for key in [
            "iterations",
            "strategy",
            "fingerprint",
            "change_from",
            "info_sets",
            "visited",
            "from_regrets",
            "regrets",
        ] {
            assert_eq!(a[key], b[key], "{key}");
            assert!(key == "change_from" || !a[key].is_null(), "{key}");
        }
        let change = |l: &Value| l["change"].as_f64().unwrap_or(-1.0);
        assert!((change(a) - change(b)).abs() < 1e-9, "{a} {b}");
        assert_eq!((a.get("streamed"), &b["streamed"]), (None, &json!(true)));
        let name = b["strategy"].as_str().unwrap();
        let print = StrategyFile::fingerprint(&streamed.join(name)).unwrap();
        assert_eq!(b["fingerprint"], format!("{print:016x}"));
        assert!(!streamed.join(format!("{name}.part")).exists());
    }
    assert!(b[2]["change"].as_f64().unwrap() > 0.0);
    // Refused without the dense layout, and with no stage files to write.
    let no_dense = run("no-dense", &|c| {
        stream(c);
        let t = c["spec"]["training"].as_object_mut().unwrap();
        t.remove("dense");
        t.remove("every_hand");
    });
    let no_stages = run("no-stages", &|c| {
        stream(c);
        c.as_object_mut().unwrap().remove("strategies");
    });
    assert!(!no_dense.0 && !no_stages.0);
    std::fs::remove_dir_all(&base).unwrap();
}
