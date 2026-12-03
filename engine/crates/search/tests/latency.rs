//! The search agent behind the latency guard (`docs/research/README.md`, "Decision speed"):
//! on a small blueprint trained here, every guarded decision is legal, in time it plays
//! exactly as unguarded, and with a guard too short for any solve the blueprint plays every decision,
//! counted, before the deadline.

use std::sync::Arc;
use std::time::Duration;

use abstract_game::{preflop_class, AbstractGame, Bucketer, Card, GameConfig, Menus, Street};
use arena::latency::{record, run_set, summarize, Guarded, RunInfo, Source};
use arena::{Player, View};
use blueprint::{Blueprint, StrategyFile};
use cfr::{Mccfr, MccfrConfig, Sampling, Solver};
use nlhe::Config;
use search::leaf::{build, BuildConfig, MODICUM_LANES};
use search::play::strategy_agent;
use search::{SearchAgent, Settings};

/// The 169 starting hands, then the category of the best hand (as `tests/agent.rs`).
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

fn blueprint() -> Arc<Blueprint<Category>> {
    let game = AbstractGame::new(GameConfig::new(20, Menus::standard()), Category).unwrap();
    let mut solver = Mccfr::new(game, MccfrConfig::new(Sampling::External, 7));
    solver.run(3_000);
    let file = StrategyFile::from_solver(&solver, None, None, 0.0).file;
    let config = solver.game().config().clone();
    Arc::new(Blueprint::new(AbstractGame::new(config, Category).unwrap(), file).unwrap())
}

#[test]
fn search_behind_the_guard() {
    let bp = blueprint();
    let config = BuildConfig {
        deals: 20_000,
        seed: 3,
        block: 4096,
        lanes: MODICUM_LANES,
        start: Default::default(),
        rake: Default::default(),
    };
    let strategy = std::env::current_exe().unwrap();
    let leaf = Arc::new(build(&bp, &strategy, &config, |_| {}).unwrap());
    let settings = Settings {
        flop_iterations: 40,
        turn_iterations: 16,
        river_iterations: 60,
        prune: 0.02,
        ..Settings::default()
    };
    let search = || {
        strategy_agent(
            "search",
            Arc::new(SearchAgent::new(
                Arc::clone(&bp),
                Some(Arc::clone(&leaf)),
                settings.clone(),
            )),
        )
    };
    let blue = strategy_agent("blueprint", Arc::clone(&bp));

    // Postflop decisions of the blueprint against itself at 20 big blinds.
    let table = Config::new(&[2_000, 2_000], 50, 100, 0, 0).unwrap();
    let mut players = vec![blue.player(), blue.player()];
    let points = record(&mut players, &table, 40, 21, "sample", |s, _| {
        s.street() != nlhe::Street::Preflop
    });
    assert!(points.len() >= 5, "{} decisions", points.len());

    // In time: the same actions as the search agent unguarded, every one its own.
    let mut plain = search().player();
    let mut g = Guarded::new(search().player(), blue.player(), Duration::from_secs(60));
    for p in &points {
        let s = p.state().unwrap();
        let v = View::new(&s, p.seat, p.view_seed);
        assert_eq!(plain.act(&v), g.act(&v), "{}", p.id);
        assert_eq!(g.last().unwrap().source, Source::Agent);
    }

    // A guard of a microsecond: the blueprint decides, legally, and the report counts it.
    let mut g = Guarded::new(search().player(), blue.player(), Duration::from_micros(1))
        .with_drain(Duration::from_secs(60));
    let m = run_set(&mut g, &points).unwrap();
    for x in &m {
        assert!(x.ms < 1_000.0, "{}: {} ms", x.id, x.ms);
    }
    let info = RunInfo {
        agent: "search".into(),
        fallback: "blueprint".into(),
        condition: "D".into(),
        deadline_ms: 10_000.0,
        guard_ms: 0.001,
        threads: 1,
        ..Default::default()
    };
    let r = summarize(&info, &m, None);
    let all = &r["groups"]["all"];
    assert_eq!(all["n"], points.len());
    assert_eq!(all["deadline_violations"], 0);
    // Nearly every decision falls back (a cached solve may answer within a microsecond).
    assert!(all["fallbacks"].as_u64().unwrap() as usize * 10 >= points.len() * 8);
}
