//! A six-max table blueprint small enough to train on a laptop, for local checks of the
//! arena's estimators (`docs/research/runs/variance/`): the real `six-lean` betting tree at
//! 100 big blinds, as Phase 8 trained it, but with coarse buckets (the 169 starting hands,
//! then the category of the best hand on the board, high card to straight flush: 9 a
//! street), trained by external-sampling MCCFR on every core. About 2 to 4 GB of memory.
//!
//! ```text
//! cargo run --release -p blueprint --example six_max_lab -- train --out DIR \
//!     --stages 1000000,4000000 [--threads 4] [--seed 1] [--stack-bb 100] [--menu six-lean]
//! cargo run --release -p blueprint --example six_max_lab -- match --files A,B \
//!     [--lineup 1,0,0,0,0,0] --deals N --seed S [--threads T] [--out FILE] [--rows FILE] \
//!     [--stack-bb 100] [--shared-randomness on|off]
//! cargo run --release -p blueprint --example six_max_lab -- respond --file A \
//!     --stages N,N,... [--threads T] [--seed S] [--value-hands N] [--value-seed S] \
//!     [--seat K] [--out DIR]
//! ```
//!
//! `train` writes `strategy-<iterations>.bps` at each stage and `lab.json` (the game) in
//! DIR. `match` seats the files as `blueprint table-match` does (the agent at each place of
//! the lineup, by index into `--files`; by default the second file among five of the
//! first), duplicate with all-in equity and AIVAT, and prints the report; `--rows` saves
//! every hand of the agent at the lineup's first place for `tools/variance.py`.
//!
//! `respond` trains BR6 (`blueprint::respond`, Phase 8's exploiter) against a lab file, as
//! `blueprint respond` does against a real one: at each stage of iterations it measures what
//! the response wins against the file in the abstract game (`response_value`, every seat drawn
//! hand by hand unless `--seat`) and prints a line; `--out` saves the response at each stage.

use std::collections::HashMap;
use std::path::{Path, PathBuf};
use std::sync::Arc;
use std::time::Instant;

use abstract_game::{preflop_class, Bucketer, Card, Street, TableGame};
use blueprint::{table_menus, StrategyFile, TableBlueprint};
use cfr::{Mccfr, MccfrConfig, Sampling, Solver};
use serde_json::json;

/// The 169 starting hands, then the category of the best hand on the board.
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

/// The largest tree accepted (six-lean at 100bb has 6.9M decision points).
const MAX_DECISIONS: usize = 1 << 24;

fn args() -> (String, HashMap<String, String>) {
    let mut it = std::env::args().skip(1);
    let cmd = it.next().expect("train, match or respond");
    let mut map = HashMap::new();
    while let Some(k) = it.next() {
        let key = k.trim_start_matches("--").to_string();
        let value = it.next().unwrap_or_else(|| panic!("{k} needs a value"));
        map.insert(key, value);
    }
    (cmd, map)
}

fn num<T: std::str::FromStr>(a: &HashMap<String, String>, key: &str, default: T) -> T {
    a.get(key).map_or(default, |v| {
        v.parse()
            .unwrap_or_else(|_| panic!("--{key}: {v:?} is not a number"))
    })
}

fn game(players: usize, stack_bb: u32, menu: &str) -> TableGame<Category> {
    let menus = table_menus(menu).expect("a table menu");
    TableGame::new(players, stack_bb, &menus, Category, MAX_DECISIONS).expect("a table game")
}

fn train(a: &HashMap<String, String>) {
    let out = PathBuf::from(a.get("out").expect("--out DIR"));
    std::fs::create_dir_all(&out).unwrap();
    let players = num(a, "players", 6usize);
    let stack_bb = num(a, "stack-bb", 100u32);
    let menu = a.get("menu").map_or("six-lean", |s| s.as_str()).to_string();
    let threads = num(a, "threads", 4usize);
    let seed = num(a, "seed", 1u64);
    let stages: Vec<u64> = a
        .get("stages")
        .expect("--stages N,N,...")
        .split(',')
        .map(|x| x.parse().expect("a number"))
        .collect();
    let lab = json!({"players": players, "stack_bb": stack_bb, "menu": menu, "seed": seed,
        "buckets": "169 preflop classes, then the hand category (9) a street"});
    std::fs::write(out.join("lab.json"), lab.to_string() + "\n").unwrap();
    let mut config = MccfrConfig::new(Sampling::External, seed);
    config.threads = threads;
    let mut solver = Mccfr::new(game(players, stack_bb, &menu), config);
    let started = Instant::now();
    let mut done = 0u64;
    for &stage in &stages {
        solver.run(stage - done);
        done = stage;
        let file = StrategyFile::from_table_solver(&solver, None, None, 0.0).file;
        let path = out.join(format!("strategy-{stage}.bps"));
        file.save(&path).unwrap();
        println!(
            "{}",
            json!({"stage": stage, "seconds": started.elapsed().as_secs_f64(),
                "file": path, "peak_resident_bytes": blueprint::peak_resident_bytes()})
        );
    }
}

/// The game of a lab file (`lab.json` beside it).
fn lab_game(path: &Path) -> TableGame<Category> {
    let lab: serde_json::Value = serde_json::from_str(
        &std::fs::read_to_string(path.parent().unwrap().join("lab.json")).unwrap(),
    )
    .unwrap();
    game(
        lab["players"].as_u64().unwrap() as usize,
        lab["stack_bb"].as_u64().unwrap() as u32,
        lab["menu"].as_str().unwrap(),
    )
}

fn load(path: &Path) -> Arc<TableBlueprint<Category>> {
    let g = lab_game(path);
    Arc::new(TableBlueprint::new(g, StrategyFile::load(path).unwrap()).unwrap())
}

fn respond(a: &HashMap<String, String>) {
    let path = PathBuf::from(a.get("file").expect("--file A"));
    let stages: Vec<u64> = a
        .get("stages")
        .expect("--stages N,N,...")
        .split(',')
        .map(|x| x.parse().expect("a number"))
        .collect();
    let seat: Option<usize> = a.get("seat").map(|s| s.parse().expect("a seat"));
    let value_hands = num(a, "value-hands", 1_000_000u64);
    let value_seed = num(a, "value-seed", 8401u64);
    let out = a.get("out").map(PathBuf::from);
    if let Some(dir) = &out {
        std::fs::create_dir_all(dir).unwrap();
    }
    let game = Arc::new(lab_game(&path));
    let file = StrategyFile::load(&path).unwrap();
    let mut response = blueprint::ResponseGame::new(Arc::clone(&game), &file).unwrap();
    if let Some(k) = seat {
        response = response.seat(k);
    }
    let mut config = MccfrConfig::new(Sampling::External, num(a, "seed", 1u64));
    config.threads = num(a, "threads", 4usize);
    let mut solver = Mccfr::new(response, config);
    let mut done = 0u64;
    let mut train_seconds = 0.0;
    for &stage in &stages {
        let started = Instant::now();
        solver.run(stage - done);
        train_seconds += started.elapsed().as_secs_f64();
        done = stage;
        let export = StrategyFile::from_file_game(&solver, None, None, None, train_seconds);
        let valued = Instant::now();
        let value = blueprint::response_value(
            &game,
            &export.file,
            &file,
            seat,
            value_hands,
            value_seed,
        )
        .unwrap();
        let saved = out.as_ref().map(|dir| {
            let p = dir.join(format!("response-{stage}.bps"));
            export.file.save(&p).unwrap();
            p
        });
        println!(
            "{}",
            json!({"file": path, "stage": stage, "train_seconds": train_seconds,
                "value_seconds": valued.elapsed().as_secs_f64(), "value": value,
                "visited": export.file.header.visited, "info_sets": export.file.header.info_sets,
                "response": saved, "peak_resident_bytes": blueprint::peak_resident_bytes()})
        );
    }
}

fn play(a: &HashMap<String, String>) {
    let files: Vec<PathBuf> = a
        .get("files")
        .expect("--files A,B")
        .split(',')
        .map(PathBuf::from)
        .collect();
    let agents: Vec<arena::Agent> = files
        .iter()
        .enumerate()
        .map(|(i, f)| {
            let name = format!("{i}:{}", f.file_name().unwrap().to_string_lossy());
            blueprint::seat::answering_agent(&name, load(f))
        })
        .collect();
    let lineup: Vec<usize> = a
        .get("lineup")
        .map_or("1,0,0,0,0,0", |s| s.as_str())
        .split(',')
        .map(|x| x.parse().unwrap())
        .collect();
    let deals = num(a, "deals", 10_000u64);
    let seed = num(a, "seed", 1u64);
    let mut config = arena::MatchConfig::new(&lineup, deals, seed).with_aivat();
    config.threads = num(a, "threads", 0usize);
    config.stack = num(a, "stack-bb", 100u32) * config.big_blind;
    config.shared_randomness = a.get("shared-randomness").is_some_and(|v| v == "on");
    let started = Instant::now();
    let report = match a.get("rows") {
        None => arena::run_match(&config, &agents).unwrap(),
        Some(rows) => {
            let (report, r) = arena::run_match_rows(&config, &agents, lineup[0]).unwrap();
            let header = json!({"agent": lineup[0], "agents": files, "config": config});
            arena::save_rows(Path::new(rows), header, &r).unwrap();
            report
        }
    };
    if let Some(out) = a.get("out") {
        report.save(Path::new(out)).unwrap();
    }
    eprintln!("{}", report.summary());
    eprintln!("{:.1} s", started.elapsed().as_secs_f64());
}

fn main() {
    let (cmd, a) = args();
    match cmd.as_str() {
        "train" => train(&a),
        "match" => play(&a),
        "respond" => respond(&a),
        other => panic!("unknown command {other:?}: train, match or respond"),
    }
}
