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
//!     [--stack-bb 100] [--shared-randomness on|off] [--aivat on|off]
//! cargo run --release -p blueprint --example six_max_lab -- coverage --files A,B \
//!     [--lineup 1,0,0,0,0,0] --deals N --seed S [--threads T] [--stack-bb 100] \
//!     [--shared-randomness on|off]
//! cargo run --release -p blueprint --example six_max_lab -- respond --file A \
//!     --stages N,N,... [--threads T] [--seed S] [--value-hands N] [--value-seed S] \
//!     [--seat K] [--out DIR]
//! cargo run --release -p blueprint --example six_max_lab -- profile --files A,B \
//!     [--lineup 1,0,0,0,0,0] --deals N --seed S [--threads 1] [--stack-bb 100] \
//!     [--shared-randomness on|off]
//! ```
//!
//! `train` writes `strategy-<iterations>.bps` at each stage and `lab.json` (the game) in
//! DIR. `match` seats the files as `blueprint table-match` does (the agent at each place of
//! the lineup, by index into `--files`; by default the second file among five of the
//! first), duplicate with all-in equity and AIVAT, and prints the report; `--rows` saves
//! every hand of the agent at the lineup's first place for `tools/variance.py`. `--aivat off`
//! plays the same match without AIVAT (no rows), to time what AIVAT costs.
//!
//! `coverage` plays the deals of `match` (same seats, seeds and options) without AIVAT and
//! counts the situations limps make ([`Limps`]): hands with a limp the small-blind rule
//! doesn't allow, how many of them reach the flop (in a `limp: merged` game, where the limp
//! lines meet), how many are raised after the limp, and so on. It changes no score.
//!
//! `profile` plays the deals of `match` three times (docs/research/runs/speed/): with real
//! chips and no AIVAT, with all-in equity and no AIVAT, and with both (`match`'s default),
//! timing each and, inside each, the strategies' answers to the decisions played and to
//! AIVAT's questions; it prints one line of JSON with the split and checks that the three
//! plain figures agree where they must (AIVAT changes none).
//!
//! `respond` trains BR6 (`blueprint::respond`, Phase 8's exploiter) against a lab file, as
//! `blueprint respond` does against a real one: at each stage of iterations it measures what
//! the response wins against the file in the abstract game (`response_value`, every seat drawn
//! hand by hand unless `--seat`) and prints a line; `--out` saves the response at each stage.

use std::collections::HashMap;
use std::path::{Path, PathBuf};
use std::sync::atomic::{AtomicU64, Ordering};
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

/// The largest tree accepted. `six-lean` at 100bb has 6.9M decision points; with limps,
/// `spec:limp=merged` has 16.7M and `spec:limp=all` 50.4M (the AIVAT validation for limp
/// menus, `docs/research/runs/variance/limps/`). A larger cap changes no smaller game.
const MAX_DECISIONS: usize = 1 << 26;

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
        let value =
            blueprint::response_value(&game, &export.file, &file, seat, value_hands, value_seed)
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

/// The files seated as `match` and `coverage` seat them, the lineup, and the match's config
/// (AIVAT on when `aivat`).
fn seated(
    a: &HashMap<String, String>,
    aivat: bool,
) -> (
    Vec<PathBuf>,
    Vec<arena::Agent>,
    Vec<usize>,
    arena::MatchConfig,
) {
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
    let mut config = arena::MatchConfig::new(&lineup, deals, seed);
    if aivat {
        config = config.with_aivat();
    }
    config.threads = num(a, "threads", 0usize);
    config.stack = num(a, "stack-bb", 100u32) * config.big_blind;
    config.shared_randomness = a.get("shared-randomness").is_some_and(|v| v == "on");
    (files, agents, lineup, config)
}

fn play(a: &HashMap<String, String>) {
    let aivat = match a.get("aivat").map_or("on", |s| s.as_str()) {
        "on" => true,
        "off" => false,
        other => panic!("--aivat: on or off, not {other:?}"),
    };
    assert!(
        aivat || !a.contains_key("rows"),
        "--rows needs AIVAT (--aivat on)"
    );
    let (files, agents, lineup, config) = seated(a, aivat);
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

/// What limps did in one hand, read from its moves ([`Limps::of`]).
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq)]
struct Limps {
    /// A seat other than the small blind called the big blind before anyone raised: a limp
    /// the small-blind rule doesn't allow.
    limp: bool,
    /// The small blind completed before anyone raised (the limp every menu allows).
    complete: bool,
    /// Someone raised after a limp of either kind.
    raised_after_limp: bool,
    /// Someone acted on the flop: with `limp`, the hand reached a flop start that
    /// `limp: merged` shares (`abstract_game::table::Line::merges_at`).
    flop: bool,
    /// Players who had not folded when the preflop betting ended (0 if no flop was played).
    at_flop: usize,
}

impl Limps {
    /// Reads `moves` (a hand's history) at a table whose small blind sits at `small_blind`.
    fn of(moves: &[nlhe::Move], players: usize, small_blind: usize) -> Limps {
        let mut out = Limps::default();
        let mut raised = false;
        let mut folded = 0usize;
        for m in moves {
            if m.street != nlhe::Street::Preflop {
                if !out.flop {
                    out.flop = true;
                    out.at_flop = players - folded;
                }
                continue;
            }
            match m.action {
                nlhe::Action::Call if !raised => {
                    if m.seat as usize == small_blind {
                        out.complete = true;
                    } else {
                        out.limp = true;
                    }
                }
                nlhe::Action::RaiseTo(_) => {
                    out.raised_after_limp |= out.limp || out.complete;
                    raised = true;
                }
                nlhe::Action::Fold => folded += 1,
                _ => {}
            }
        }
        out
    }
}

/// Counts of [`Limps`] over every hand of a match (a scorer that changes no score).
#[derive(Default)]
struct LimpCounter {
    hands: AtomicU64,
    limp: AtomicU64,
    limp_flop: AtomicU64,
    limp_raised: AtomicU64,
    complete_only: AtomicU64,
    flop: AtomicU64,
    multiway_flop: AtomicU64,
    limp_multiway_flop: AtomicU64,
}

impl arena::Scorer for LimpCounter {
    fn name(&self) -> String {
        "actual chips (counting limps)".to_string()
    }

    fn score(&self, hand: &arena::HandRecord<'_>, _scores: &mut [f64]) {
        let state = hand.state;
        let l = Limps::of(
            state.history(),
            state.num_players(),
            state.small_blind_seat(),
        );
        let add = |c: &AtomicU64, yes: bool| {
            if yes {
                c.fetch_add(1, Ordering::Relaxed);
            }
        };
        add(&self.hands, true);
        add(&self.limp, l.limp);
        add(&self.limp_flop, l.limp && l.flop);
        add(&self.limp_raised, l.limp && l.raised_after_limp);
        add(&self.complete_only, l.complete && !l.limp);
        add(&self.flop, l.flop);
        add(&self.multiway_flop, l.flop && l.at_flop >= 3);
        add(&self.limp_multiway_flop, l.limp && l.flop && l.at_flop >= 3);
    }
}

fn coverage(a: &HashMap<String, String>) {
    let (files, agents, lineup, config) = seated(a, false);
    let counter = LimpCounter::default();
    let started = Instant::now();
    arena::run_match_scored(&config, &agents, &counter).unwrap();
    let get = |c: &AtomicU64| c.load(Ordering::Relaxed);
    let hands = get(&counter.hands);
    let share = |c: &AtomicU64| get(c) as f64 / hands as f64;
    println!(
        "{}",
        json!({"files": files, "lineup": lineup, "deals": config.deals, "seed": config.seed,
            "shared_randomness": config.shared_randomness, "hands": hands,
            "counts": {"limp": get(&counter.limp), "limp_flop": get(&counter.limp_flop),
                "limp_raised": get(&counter.limp_raised),
                "complete_only": get(&counter.complete_only), "flop": get(&counter.flop),
                "multiway_flop": get(&counter.multiway_flop),
                "limp_multiway_flop": get(&counter.limp_multiway_flop)},
            "shares": {"limp": share(&counter.limp), "limp_flop": share(&counter.limp_flop),
                "limp_raised": share(&counter.limp_raised),
                "complete_only": share(&counter.complete_only), "flop": share(&counter.flop),
                "multiway_flop": share(&counter.multiway_flop),
                "limp_multiway_flop": share(&counter.limp_multiway_flop)},
            "seconds": started.elapsed().as_secs_f64()})
    );
}

/// Time spent in a player's answers, summed over every seat and thread ([`profile`]).
#[derive(Default)]
struct Clock {
    act_ns: AtomicU64,
    acts: AtomicU64,
    ask_ns: AtomicU64,
    asks: AtomicU64,
}

/// A player whose answers are timed: the decisions it plays ([`arena::Player::act`]) and
/// AIVAT's questions ([`arena::Player::chances_at`]). It plays as the player it wraps.
struct Timed {
    inner: Box<dyn arena::Player>,
    clock: Arc<Clock>,
}

impl arena::Player for Timed {
    fn act(&mut self, view: &arena::View<'_>) -> nlhe::Action {
        let t = Instant::now();
        let a = self.inner.act(view);
        self.clock
            .act_ns
            .fetch_add(t.elapsed().as_nanos() as u64, Ordering::Relaxed);
        self.clock.acts.fetch_add(1, Ordering::Relaxed);
        a
    }

    fn begin_hand(&mut self, view: &arena::View<'_>) {
        self.inner.begin_hand(view)
    }

    fn end_hand(&mut self, view: &arena::View<'_>) {
        self.inner.end_hand(view)
    }

    fn probabilities(&self) -> Option<&[(nlhe::Action, f64)]> {
        self.inner.probabilities()
    }

    fn chances_at(&self, view: &arena::View<'_>, out: &mut Vec<(nlhe::Action, f64)>) -> bool {
        let t = Instant::now();
        let known = self.inner.chances_at(view, out);
        self.clock
            .ask_ns
            .fetch_add(t.elapsed().as_nanos() as u64, Ordering::Relaxed);
        self.clock.asks.fetch_add(1, Ordering::Relaxed);
        known
    }
}

/// All-in equity ([`arena::AllInEquity`], the scores unchanged) counting the hands it scores:
/// every hand, and the all-in runouts by the board cards face up (0, 3 or 4) and by the
/// players still in (2, or 3 and more).
struct CountedEquity {
    equity: arena::AllInEquity,
    hands: AtomicU64,
    runouts: [[AtomicU64; 2]; 3],
}

impl arena::Scorer for CountedEquity {
    fn name(&self) -> String {
        self.equity.name()
    }

    fn score(&self, hand: &arena::HandRecord<'_>, scores: &mut [f64]) {
        self.hands.fetch_add(1, Ordering::Relaxed);
        if let Some(known) = arena::all_in_runout(hand.state) {
            let street = match known {
                0 => 0,
                3 => 1,
                _ => 2,
            };
            let many = (hand.state.active_mask().count_ones() > 2) as usize;
            self.runouts[street][many].fetch_add(1, Ordering::Relaxed);
        }
        self.equity.score(hand, scores)
    }
}

fn profile(a: &HashMap<String, String>) {
    let mut a = a.clone();
    a.entry("threads".into()).or_insert_with(|| "1".into());
    let (files, agents, lineup, base) = seated(&a, false);
    let mut runs = Vec::new();
    let mut plain = Vec::new();
    // All-in runouts, [two players, three or more] for each street.
    let mut runouts = json!(null);
    for (label, equity, aivat) in [
        ("chips", false, false),
        ("equity", true, false),
        ("equity_aivat", true, true),
    ] {
        let clock = Arc::new(Clock::default());
        let timed: Vec<arena::Agent> = agents
            .iter()
            .map(|agent| {
                let (agent, clock) = (agent.clone(), Arc::clone(&clock));
                arena::Agent::new(agent.name().to_string(), move || {
                    Box::new(Timed {
                        inner: agent.player(),
                        clock: Arc::clone(&clock),
                    }) as Box<dyn arena::Player>
                })
            })
            .collect();
        let mut config = base.clone();
        config.all_in_equity = equity;
        if aivat {
            config = config.with_aivat();
        }
        let counted = CountedEquity {
            equity: arena::AllInEquity {
                max_runouts: config.max_runouts,
            },
            hands: AtomicU64::new(0),
            runouts: Default::default(),
        };
        let started = Instant::now();
        let report = if equity {
            arena::run_match_scored(&config, &timed, &counted).unwrap()
        } else {
            arena::run_match(&config, &timed).unwrap()
        };
        let seconds = started.elapsed().as_secs_f64();
        if equity && !aivat {
            let get = |c: &AtomicU64| c.load(Ordering::Relaxed);
            let r = &counted.runouts;
            runouts = json!({"hands": get(&counted.hands),
                "preflop": [get(&r[0][0]), get(&r[0][1])], "flop": [get(&r[1][0]), get(&r[1][1])],
                "turn": [get(&r[2][0]), get(&r[2][1])]});
        }
        let get = |c: &AtomicU64| c.load(Ordering::Relaxed);
        let ns = |c: &AtomicU64| get(c) as f64 * 1e-9;
        // The plain figures, to check AIVAT changes none of them.
        let mut v = serde_json::to_value(&report).unwrap();
        let o = v.as_object_mut().unwrap();
        for key in ["timing", "aivat_scoring", "scoring"] {
            o.remove(key);
        }
        for key in ["aivat", "all_in_equity"] {
            o["config"].as_object_mut().unwrap().remove(key);
        }
        for r in o["results"].as_array_mut().unwrap() {
            r.as_object_mut().unwrap().remove("aivat");
        }
        plain.push((label, v));
        runs.push(json!({"run": label, "seconds": seconds,
            "hands_per_second": report.timing.hands_per_second, "threads": report.timing.threads,
            "act_seconds": ns(&clock.act_ns), "acts": get(&clock.acts),
            "ask_seconds": ns(&clock.ask_ns), "asks": get(&clock.asks)}));
    }
    // AIVAT changes no plain figure: the last two runs agree but for AIVAT's own fields.
    assert_eq!(plain[1].1, plain[2].1, "AIVAT changed a plain figure");
    let s = |k: usize, f: &str| runs[k][f].as_f64().unwrap();
    let threads = s(0, "threads");
    // Thread-seconds: wall-clock times threads (1 thread: the CPU time).
    let cpu = |k: usize| s(k, "seconds") * threads;
    let split = json!({
        "lookups_played": s(2, "act_seconds"),
        "rest_of_play": cpu(0) - s(0, "act_seconds"),
        "all_in_equity": cpu(1) - cpu(0) - (s(1, "act_seconds") - s(0, "act_seconds")),
        "aivat_questions": s(2, "ask_seconds"),
        "aivat_boards_and_corrections":
            cpu(2) - cpu(1) - s(2, "ask_seconds") - (s(2, "act_seconds") - s(1, "act_seconds")),
        "aivat_on_over_off": s(2, "seconds") / s(1, "seconds"),
    });
    println!(
        "{}",
        json!({"files": files, "lineup": lineup, "deals": base.deals, "seed": base.seed,
            "shared_randomness": base.shared_randomness, "hands": base.hands(),
            "runs": runs, "split_seconds": split, "all_in_runouts": runouts})
    );
}

fn main() {
    let (cmd, a) = args();
    match cmd.as_str() {
        "train" => train(&a),
        "match" => play(&a),
        "coverage" => coverage(&a),
        "respond" => respond(&a),
        "profile" => profile(&a),
        other => panic!("unknown command {other:?}: train, match, coverage, respond or profile"),
    }
}

#[cfg(test)]
mod tests {
    use super::Limps;
    use nlhe::{Action, Move, Street};

    // Six seats, button 0: the small blind is seat 1, the big blind seat 2, then 3, 4, 5, 0.
    fn mv(street: Street, seat: u8, action: Action) -> Move {
        Move {
            street,
            seat,
            action,
            added: 0,
        }
    }

    #[test]
    fn a_raise_first_in_is_no_limp() {
        let p = Street::Preflop;
        let moves = [
            mv(p, 3, Action::RaiseTo(250)),
            mv(p, 4, Action::Fold),
            mv(p, 5, Action::Fold),
            mv(p, 0, Action::Fold),
            mv(p, 1, Action::Fold),
            mv(p, 2, Action::Call),
            mv(Street::Flop, 2, Action::Check),
        ];
        let l = Limps::of(&moves, 6, 1);
        assert_eq!(
            l,
            Limps {
                flop: true,
                at_flop: 2,
                ..Limps::default()
            }
        );
    }

    #[test]
    fn a_limp_then_a_raise_and_a_multiway_flop() {
        let p = Street::Preflop;
        let moves = [
            mv(p, 3, Action::Call),
            mv(p, 4, Action::Call),
            mv(p, 5, Action::RaiseTo(500)),
            mv(p, 0, Action::Fold),
            mv(p, 1, Action::Fold),
            mv(p, 2, Action::Fold),
            mv(p, 3, Action::Call),
            mv(p, 4, Action::Call),
            mv(Street::Flop, 3, Action::Check),
        ];
        let l = Limps::of(&moves, 6, 1);
        assert!(l.limp && !l.complete && l.raised_after_limp && l.flop);
        assert_eq!(l.at_flop, 3);
    }

    #[test]
    fn the_small_blinds_complete_is_not_a_limp() {
        let p = Street::Preflop;
        let moves = [
            mv(p, 3, Action::Fold),
            mv(p, 4, Action::Fold),
            mv(p, 5, Action::Fold),
            mv(p, 0, Action::Fold),
            mv(p, 1, Action::Call),
            mv(p, 2, Action::Check),
            mv(Street::Flop, 1, Action::Check),
        ];
        let l = Limps::of(&moves, 6, 1);
        assert!(!l.limp && l.complete && !l.raised_after_limp && l.flop);
        assert_eq!(l.at_flop, 2);
    }

    #[test]
    fn a_call_of_a_raise_is_not_a_limp_and_all_in_preflop_sees_no_flop() {
        let p = Street::Preflop;
        let moves = [
            mv(p, 3, Action::RaiseTo(10_000)),
            mv(p, 4, Action::Call),
            mv(p, 5, Action::Fold),
            mv(p, 0, Action::Fold),
            mv(p, 1, Action::Fold),
            mv(p, 2, Action::Fold),
        ];
        assert_eq!(Limps::of(&moves, 6, 1), Limps::default());
    }
}
