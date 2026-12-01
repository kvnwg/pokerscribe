//! The search at a raked table (Phase 10): leaf tables built with raked payoffs, the agent
//! searching at the table's rake, the runs at a raked table, what is refused, and without a
//! rake everything as it was, to the bit.

use std::panic::{catch_unwind, AssertUnwindSafe};
use std::sync::Arc;

use abstract_game::{preflop_class, AbstractGame, Bucketer, Card, GameConfig, Menus, Street};
use blueprint::{Blueprint, StrategyFile};
use cfr::{Mccfr, MccfrConfig, Sampling, Solver};
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Config, Deal, Rake, State};
use search::cards::mix;
use search::leaf::{
    build, build_part, build_reference, turn_starts, BuildConfig, LeafTables, LeafValues, Start,
    BOTH_LANES, MODICUM_LANES,
};
use search::runs::{self, Side};
use search::solve::{check_table_rake, LeafChoice};
use search::{LeafSource, PreflopSettings, SearchAgent, Settings};

/// K1 at blinds 50 and 100: 5%, at most 300 chips, no flop no drop.
const K1: Rake = Rake::new(500, Some(300), true);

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

fn tables_with(bp: &Blueprint<Category>, deals: u64, lanes: usize) -> LeafTables {
    let strategy = std::env::current_exe().unwrap();
    let config = BuildConfig {
        deals,
        seed: 3,
        block: 4096,
        lanes,
        ..Default::default()
    };
    build(bp, &strategy, &config, |_| {}).unwrap()
}

fn hand(seed: u64, actions: &[Action]) -> State {
    let config = Config::new(&[2_000, 2_000], 50, 100, 0, 0).unwrap();
    let mut cards: Vec<u8> = (0..52).collect();
    let mut x = seed;
    for i in 0..9 {
        x = mix(x.wrapping_add(i as u64 + 1));
        let j = i + (x % (52 - i as u64)) as usize;
        cards.swap(i, j);
    }
    let deal = Deal::new(
        &[[cards[0], cards[1]], [cards[2], cards[3]]],
        [cards[4], cards[5], cards[6], cards[7], cards[8]],
    )
    .unwrap();
    let mut s = State::new(&config, deal).unwrap();
    for &a in actions {
        s.apply(a).unwrap();
    }
    s
}

fn fnv(h: &mut u64, bytes: &[u8]) {
    for b in bytes {
        *h ^= *b as u64;
        *h = h.wrapping_mul(0x0100_0000_01b3);
    }
}

fn table_hash(t: &LeafTables, h: &mut u64) {
    let mut header = t.header.clone();
    header.seconds = 0.0;
    header.strategy = "x".into();
    header.strategy_hash = "x".into();
    fnv(h, serde_json::to_string(&header).unwrap().as_bytes());
    for v in t.file_values() {
        fnv(h, &v.to_bits().to_le_bytes());
    }
}

/// Plays hands with the search agent in seat `h % 2` and the blueprint in the other, and
/// hashes every probability the agent gives and every solve it plays from.
fn play_hash(
    bp: &Arc<Blueprint<Category>>,
    agent: &SearchAgent<Category>,
    hands: u64,
    h: &mut u64,
) {
    for i in 0..hands {
        let mut state = hand(mix(i + 100), &[]);
        let mut step = 0;
        while !state.is_terminal() {
            let seat = state.current_player().unwrap();
            let public = PublicState::new(&state);
            let hole = state.hole_cards(seat);
            let mut probs = ActionProbs::new();
            if seat == (i % 2) as usize {
                agent.action_probs(&public, hole, &mut probs);
                for &(a, p) in probs.as_slice() {
                    fnv(h, format!("{a:?}").as_bytes());
                    fnv(h, &p.to_bits().to_le_bytes());
                }
                if state.street() != nlhe::Street::Preflop {
                    if let Some(plan) = agent.plan(&public) {
                        fnv(h, &plan.solve.exploitability.to_bits().to_le_bytes());
                        fnv(h, &plan.solve.iterations.to_le_bytes());
                        for row in &plan.solve.strategy {
                            for p in row {
                                fnv(h, &p.to_bits().to_le_bytes());
                            }
                        }
                    }
                }
            } else {
                bp.action_probs(&public, hole, &mut probs);
            }
            step += 1;
            let u = (mix(i * 1000 + step) >> 11) as f64 / (1u64 << 53) as f64;
            state.apply(probs.sample(u).unwrap()).unwrap();
        }
    }
}

/// Leaf tables built, and hands played by the search agent on them (7 and 16 lanes) and
/// without them, hashed: every table value, every probability, every solve played from.
fn search_hash() -> u64 {
    let bp = blueprint();
    let mut h: u64 = 0xcbf2_9ce4_8422_2325;
    let seven = Arc::new(tables_with(&bp, 20_000, MODICUM_LANES));
    let sixteen = Arc::new(tables_with(&bp, 8_000, BOTH_LANES));
    table_hash(&seven, &mut h);
    table_hash(&sixteen, &mut h);
    let fast = Settings {
        flop_iterations: 40,
        turn_iterations: 16,
        river_iterations: 60,
        prune: 0.02,
        ..Settings::default()
    };
    let agent = SearchAgent::new(Arc::clone(&bp), Some(seven), fast.clone());
    play_hash(&bp, &agent, 8, &mut h);
    let both = SearchAgent::new(
        Arc::clone(&bp),
        Some(sixteen),
        Settings {
            leaf_choice: LeafChoice::Both,
            ..fast.clone()
        },
    );
    play_hash(&bp, &both, 4, &mut h);
    // No leaf tables: every leaf checked down.
    let bare = SearchAgent::new(Arc::clone(&bp), None, fast);
    play_hash(&bp, &bare, 4, &mut h);
    h
}

#[test]
fn without_a_rake_search_is_unchanged_to_the_bit() {
    // Printed on the commit before Phase 10's rake (7999d95), where the settings, the build
    // config and the tables had no rake.
    let h = search_hash();
    println!("hash: {h:#x}");
    assert_eq!(h, PINNED);
}

const PINNED: u64 = 0xcd6d_dcfa_fa36_c37f;

/// The preflop classes, and one bucket after the flop: each turn start's table is a single
/// cell, its plain mean over the deals.
#[derive(Clone, Copy, Debug, Default)]
struct OneBucket;

impl Bucketer for OneBucket {
    fn num_buckets(&self, street: Street) -> u64 {
        if street == Street::Preflop {
            169
        } else {
            1
        }
    }
    fn bucket(&self, hole: [Card; 2], board: &[Card]) -> u64 {
        if board.is_empty() {
            preflop_class(hole) as u64
        } else {
            0
        }
    }
}

#[test]
fn raked_leaf_tables_take_the_rake_from_the_pot() {
    let game = AbstractGame::new(GameConfig::new(20, Menus::standard()), OneBucket).unwrap();
    let mut solver = Mccfr::new(game, MccfrConfig::new(Sampling::External, 7));
    solver.run(3_000);
    let file = StrategyFile::from_solver(&solver, None, None, 0.0).file;
    let config = solver.game().config().clone();
    let bp = Blueprint::new(AbstractGame::new(config, OneBucket).unwrap(), file).unwrap();
    let strategy = std::env::current_exe().unwrap();
    let build_at = |rake: Rake| {
        let config = BuildConfig {
            deals: 4_000,
            seed: 3,
            block: 1_000,
            rake,
            ..Default::default()
        };
        build(&bp, &strategy, &config, |_| {}).unwrap()
    };
    let plain = build_at(Rake::NONE);
    let raked = build_at(K1);
    assert!(!plain.header.is_raked());
    assert_eq!(plain.header.rake(), Rake::NONE);
    assert_eq!(raked.header.rake(), K1);
    assert_eq!(plain.header.nodes, raked.header.nodes);
    assert_eq!(plain.header.buckets, 1);
    assert_eq!(raked.file_values().len(), 2 * plain.file_values().len());
    assert!(plain.header.nodes.len() > 10);
    for &node in &plain.header.nodes {
        assert!(plain.node_rake(node).is_none());
        let (u, b, r) = (
            plain.node(node).unwrap(),
            raked.node(node).unwrap(),
            raked.node_rake(node).unwrap(),
        );
        for lane in 0..MODICUM_LANES {
            let (u, b, r) = (
                u.get(0, 0, lane) as f64,
                b.get(0, 0, lane) as f64,
                r.get(0, 0, lane) as f64,
            );
            // Every hand from a turn start saw the flop: each pays at least 5% of 200 chips.
            assert!(r > 0.0, "{node} {lane}: {r}");
            // The same deals and strategies: the big blind's share falls by the rake of the
            // pots it takes, some of them but not all.
            let paid = u - b;
            assert!(paid > 0.0 && paid < r, "{node} {lane}: {u} {b} {r}");
            // And the small blind's by the rest: the in-position share is 1 - b - r.
            assert!(r - paid > 0.0);
        }
    }
    // A raked file saves and loads, its rake's shares with it, in f32 and f16.
    let path = std::env::temp_dir().join(format!("search-raked-{}.leaf", std::process::id()));
    raked.save(&path).unwrap();
    assert_eq!(LeafTables::read_header(&path).unwrap().rake(), K1);
    let back = LeafTables::load(&path).unwrap();
    assert!(back.file_values() == raked.file_values());
    let half = LeafTables::load_as(&path, LeafValues::F16).unwrap();
    // The memory: a raked table holds twice the values of an unraked one, in either
    // precision, and f16 halves it (the 200bb estimates in the README rest on this).
    assert_eq!(back.value_bytes(), 2 * plain.value_bytes());
    assert_eq!(half.value_bytes(), plain.value_bytes());
    assert_eq!(
        half.value_bytes(),
        plain.to_precision(LeafValues::F16).value_bytes() * 2
    );
    for &node in &raked.header.nodes {
        for lane in 0..MODICUM_LANES {
            let want = raked.node_rake(node).unwrap().get(0, 0, lane);
            let got = half.node_rake(node).unwrap().get(0, 0, lane);
            assert!(
                (got - want).abs() <= want.abs() * 1e-3 + 1e-6,
                "{got} {want}"
            );
        }
    }
    // A byte short is refused.
    let bytes = std::fs::read(&path).unwrap();
    std::fs::write(&path, &bytes[..bytes.len() - 1]).unwrap();
    assert!(LeafTables::load(&path).is_err());
    std::fs::remove_file(&path).unwrap();
}

#[test]
fn raked_leaf_tables_in_parts_are_the_sequential_build_bit_for_bit() {
    let bp = blueprint();
    let nodes = turn_starts(&bp);
    for (lanes, rake) in [
        (MODICUM_LANES, K1),
        (BOTH_LANES, Rake::new(1_000, None, false)),
    ] {
        let config = BuildConfig {
            deals: 3_000,
            seed: 11,
            block: 1_100,
            lanes,
            rake,
            ..Default::default()
        };
        let reference = build_reference(&bp, &nodes, &config);
        assert_eq!(reference.len(), 2 * nodes.len() * lanes * 81);
        let pool = rayon::ThreadPoolBuilder::new()
            .num_threads(3)
            .build()
            .unwrap();
        pool.install(|| {
            let whole = build_part(&bp, &nodes, &config, &|| false, |_| {}).unwrap();
            assert_eq!(whole.rake.len(), whole.q.len());
            assert!(
                *whole.file_values() == reference[..],
                "{lanes} lanes, one part"
            );
            let mut joined = Vec::new();
            for chunk in nodes.chunks(7) {
                let part = build_part(&bp, chunk, &config, &|| false, |_| {}).unwrap();
                joined.extend_from_slice(&part.file_values());
            }
            assert!(joined == reference, "{lanes} lanes, parts of 7 nodes");
        });
    }
    // The rake's shares differ from no rake's: the unraked build has none.
    let unraked = BuildConfig {
        deals: 1_000,
        seed: 11,
        ..Default::default()
    };
    let part = build_part(&bp, &nodes[..3], &unraked, &|| false, |_| {}).unwrap();
    assert!(part.rake.is_empty());
    assert!(*part.file_values() == part.q[..]);
}

#[test]
fn the_raked_leaf_job_gives_the_one_piece_tables() {
    use search::leaf_job::{run, JobConfig, JobEnd};
    let bp = blueprint();
    let dir = std::env::temp_dir().join(format!("search-raked-job-{}", std::process::id()));
    let _ = std::fs::remove_dir_all(&dir);
    let strategy = std::env::current_exe().unwrap();
    let config = JobConfig {
        strategy: strategy.clone(),
        tables: None,
        deals: 2_000,
        seed: 3,
        part_nodes: 9,
        lanes: MODICUM_LANES,
        out: Some("t.leaf".into()),
        start: Default::default(),
        rake: format::Rake::K1,
    };
    // The config names its rake; an unraked one is as before, without the key.
    let text = serde_json::to_string(&config).unwrap();
    assert!(text.contains("\"rake\":"), "{text}");
    let unraked = JobConfig {
        rake: format::Rake::NONE,
        ..config.clone()
    };
    assert!(!serde_json::to_string(&unraked)
        .unwrap()
        .contains("\"rake\":"));
    // Flop starts (the preflop search's tables) have no raked values yet.
    let flop = JobConfig {
        start: Start::Flop,
        out: Some("t.pfleaf".into()),
        ..config.clone()
    };
    let err = run(&bp, &flop, &dir, false, &|| false, &mut |_| {}).unwrap_err();
    assert!(err.contains("rake"), "{err}");
    let end = run(&bp, &config, &dir, false, &|| false, &mut |_| {}).unwrap();
    let JobEnd::Done(path) = end else {
        panic!("not done")
    };
    let job = LeafTables::load(&path).unwrap();
    assert_eq!(job.header.rake(), K1);
    let one = build(
        &bp,
        &strategy,
        &BuildConfig {
            deals: 2_000,
            seed: 3,
            rake: K1,
            ..Default::default()
        },
        |_| {},
    )
    .unwrap();
    assert!(job.file_values() == one.file_values());
    assert_eq!(job.header.nodes, one.header.nodes);
    // The same job without the rake is another build: its parts are not these.
    let err = run(&bp, &unraked, &dir, true, &|| false, &mut |_| {}).unwrap_err();
    assert!(err.contains("another build"), "{err}");
    std::fs::remove_dir_all(&dir).unwrap();
}

fn fast() -> Settings {
    Settings {
        flop_iterations: 40,
        turn_iterations: 16,
        river_iterations: 60,
        prune: 0.02,
        ..Settings::default()
    }
}

/// The probabilities the agent gives in `hands` hands against the blueprint, and whether
/// every solve it played from was within reach of the target.
fn play(bp: &Arc<Blueprint<Category>>, agent: &SearchAgent<Category>, hands: u64) -> Vec<f64> {
    let mut seen = Vec::new();
    for i in 0..hands {
        let mut state = hand(mix(i + 300), &[]);
        let mut step = 0;
        while !state.is_terminal() {
            let seat = state.current_player().unwrap();
            let public = PublicState::new(&state);
            let hole = state.hole_cards(seat);
            let mut probs = ActionProbs::new();
            if seat == (i % 2) as usize {
                agent.action_probs(&public, hole, &mut probs);
                let total: f64 = probs.as_slice().iter().map(|&(_, p)| p).sum();
                assert!((total - 1.0).abs() < 1e-6, "{total}");
                for &(a, p) in probs.as_slice() {
                    assert!(state.legal_actions().allows(a), "{a:?}");
                    seen.push(p);
                }
                if state.street() != nlhe::Street::Preflop {
                    if let Some(plan) = agent.plan(&public) {
                        let e = plan.solve.exploitability;
                        assert!(e.is_finite() && e >= -1e-9, "{e}");
                    }
                }
            } else {
                bp.action_probs(&public, hole, &mut probs);
            }
            step += 1;
            let u = (mix(i * 1000 + step) >> 11) as f64 / (1u64 << 53) as f64;
            state.apply(probs.sample(u).unwrap()).unwrap();
        }
    }
    seen
}

#[test]
fn the_search_agent_plays_at_a_raked_table() {
    let bp = blueprint();
    let strategy = std::env::current_exe().unwrap();
    let raked = Arc::new(
        build(
            &bp,
            &strategy,
            &BuildConfig {
                deals: 8_000,
                seed: 3,
                block: 4096,
                rake: K1,
                ..Default::default()
            },
            |_| {},
        )
        .unwrap(),
    );
    let settings = Settings { rake: K1, ..fast() };
    let agent = SearchAgent::new(Arc::clone(&bp), Some(raked), settings.clone());
    let at_k1 = play(&bp, &agent, 6);
    // Without tables every flop leaf is checked down, raked.
    let bare = SearchAgent::new(Arc::clone(&bp), None, settings);
    play(&bp, &bare, 2);
    // The rake changes the play: the same hands without it.
    let plain = Arc::new(tables_with(&bp, 8_000, MODICUM_LANES));
    let unraked = SearchAgent::new(Arc::clone(&bp), Some(plain), fast());
    let none = play(&bp, &unraked, 6);
    assert!(
        at_k1.len() != none.len() || at_k1.iter().zip(&none).any(|(x, y)| (x - y).abs() > 1e-3)
    );
}

#[test]
fn what_has_no_raked_values_is_refused() {
    // The settings: a rate over 100%, the preflop search, the value networks.
    let k1 = Settings { rake: K1, ..fast() };
    assert!(k1.check_rake().is_ok());
    assert!(fast().check_rake().is_ok());
    let over = Settings {
        rake: Rake::new(10_001, None, false),
        ..fast()
    };
    assert!(over.check_rake().is_err());
    let preflop = Settings {
        preflop: Some(PreflopSettings::default()),
        ..k1.clone()
    };
    assert!(preflop.check_rake().unwrap_err().contains("preflop"));
    let without_rake = Settings {
        preflop: Some(PreflopSettings::default()),
        ..fast()
    };
    assert!(without_rake.check_rake().is_ok());
    for source in [LeafSource::Fnet, LeafSource::Tnet] {
        let net = Settings {
            leaf_source: source,
            ..k1.clone()
        };
        assert!(net.check_rake().is_err());
    }
    // Leaf tables built at another rake, or none, value nothing at this one.
    let bp = blueprint();
    let plain = Arc::new(tables_with(&bp, 2_000, MODICUM_LANES));
    let strategy = std::env::current_exe().unwrap();
    let raked = Arc::new(
        build(
            &bp,
            &strategy,
            &BuildConfig {
                deals: 2_000,
                seed: 3,
                rake: K1,
                ..Default::default()
            },
            |_| {},
        )
        .unwrap(),
    );
    assert!(check_table_rake(&plain.header, &Rake::NONE).is_ok());
    assert!(check_table_rake(&raked.header, &K1).is_ok());
    let err = check_table_rake(&plain.header, &K1).unwrap_err();
    assert!(err.contains("built at rake none"), "{err}");
    assert!(check_table_rake(&raked.header, &Rake::NONE).is_err());
    assert!(check_table_rake(&raked.header, &Rake::new(500, Some(300), false)).is_err());
    let new = |tables: &Arc<LeafTables>, settings: &Settings| {
        let (bp, tables, settings) = (Arc::clone(&bp), Arc::clone(tables), settings.clone());
        catch_unwind(AssertUnwindSafe(move || {
            SearchAgent::new(bp, Some(tables), settings);
        }))
        .is_ok()
    };
    assert!(new(&raked, &k1));
    assert!(new(&plain, &fast()));
    assert!(!new(&plain, &k1));
    assert!(!new(&raked, &fast()));
    let both = Settings {
        leaf_choice: LeafChoice::Both,
        ..k1.clone()
    };
    // Too few lanes is refused as before.
    assert!(!new(&raked, &both));
}

#[test]
fn matches_and_lbr_at_a_raked_table() {
    let bp = blueprint();
    let side = |name| Side {
        name,
        strategy: Arc::clone(&bp) as Arc<dyn Strategy + Send + Sync>,
        answers: true,
    };
    // Without a rake the raked forms are the plain ones, to the bit.
    let plain = runs::head_to_head_with(side("a"), side("b"), 2_000, 30, 5, 2, false).unwrap();
    let none = runs::head_to_head_raked(
        side("a"),
        side("b"),
        2_000,
        30,
        5,
        2,
        false,
        format::Rake::NONE,
    )
    .unwrap();
    assert_eq!(plain.results, none.results);
    assert!(none.rake.is_none());
    // At K1 the house takes chips, and the two seats' results add up to minus that.
    let k1 = runs::head_to_head_raked(
        side("a"),
        side("b"),
        2_000,
        30,
        5,
        2,
        false,
        format::Rake::K1,
    )
    .unwrap();
    let rake = k1.rake.as_ref().expect("a rake report");
    assert!(rake.bb_per_100_hands > 0.0 && rake.raked_hands > 0);
    assert_ne!(plain.results, k1.results);
    // LBR against the blueprint: the same with no rake, after the rake at K1.
    let lbr = |rake: Rake| {
        runs::lbr_run_raked::<Category>(
            "blueprint",
            Arc::clone(&bp) as Arc<dyn Strategy + Send + Sync>,
            None,
            "fc34",
            2_000,
            40,
            9,
            rake,
        )
        .unwrap()
    };
    let (a, summary) = runs::lbr_run::<Category>(
        "blueprint",
        Arc::clone(&bp) as Arc<dyn Strategy + Send + Sync>,
        None,
        "fc34",
        2_000,
        40,
        9,
    )
    .unwrap();
    let (b, none_summary) = lbr(Rake::NONE);
    assert_eq!(a.won, b.won);
    assert!(summary.get("rake").is_none() && none_summary.get("rake").is_none());
    let (c, k1_summary) = lbr(K1);
    assert_ne!(a.won, c.won);
    assert_eq!(k1_summary["rake"]["basis_points"], 500);
    assert!(runs::lbr_run_raked::<Category>(
        "blueprint",
        Arc::clone(&bp) as Arc<dyn Strategy + Send + Sync>,
        None,
        "fc34",
        2_000,
        2,
        9,
        Rake::new(10_001, None, false),
    )
    .is_err());
}
