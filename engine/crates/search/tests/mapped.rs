//! The leaf tables memory-mapped rather than read into memory (`docs/research/IDEAS.md`,
//! A4): every value is the loaded one bit for bit (7 and 16 lanes, f32 and f16, turn and
//! preflop tables, raked tables with their rake's shares), a mapped file is refused for the
//! same reasons as a loaded one, and the search agent on a mapped strategy file and mapped
//! tables plays exactly as on loaded ones: the same probabilities to the last bit at every
//! decision, flop leaves and preflop search included, and at a raked table.

use std::path::{Path, PathBuf};
use std::sync::Arc;

use abstract_game::{preflop_class, AbstractGame, Bucketer, Card, GameConfig, Menus, Street};
use blueprint::{Blueprint, Load, StrategyFile};
use cfr::{Mccfr, MccfrConfig, Sampling, Solver};
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Config, Deal, Rake, State};
use search::cards::mix;
use search::leaf::{
    build, write_f32s, write_header, BuildConfig, LeafTables, LeafValues, NodeTable, Start,
    BOTH_LANES, MODICUM_LANES,
};
use search::solve::LeafChoice;
use search::{PreflopSettings, SearchAgent, Settings};

/// K1 at blinds 50 and 100: 5%, at most 300 chips, no flop no drop.
const K1: Rake = Rake::new(500, Some(300), true);

/// The 169 starting hands, then the category of the best hand (9 buckets a street).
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

fn temp(name: &str) -> PathBuf {
    let dir = std::env::temp_dir().join(format!("search-mapped-{}", std::process::id()));
    std::fs::create_dir_all(&dir).unwrap();
    dir.join(name)
}

fn trained() -> StrategyFile {
    let game = AbstractGame::new(GameConfig::new(20, Menus::standard()), Category).unwrap();
    let mut solver = Mccfr::new(game, MccfrConfig::new(Sampling::External, 7));
    solver.run(3_000);
    StrategyFile::from_solver(&solver, None, None, 0.0).file
}

/// The blueprint of the strategy file at `path`, read or mapped.
fn blueprint(path: &Path, load: Load) -> Arc<Blueprint<Category>> {
    let file = StrategyFile::open(path, load).unwrap();
    assert_eq!(file.probs.is_mapped(), load == Load::Map);
    let game = AbstractGame::new(GameConfig::new(20, Menus::standard()), Category).unwrap();
    Arc::new(Blueprint::from_open(game, file).unwrap())
}

fn tables(
    bp: &Blueprint<Category>,
    start: Start,
    deals: u64,
    lanes: usize,
    rake: Rake,
) -> LeafTables {
    let strategy = std::env::current_exe().unwrap(); // any file: only hashed
    let config = BuildConfig {
        deals,
        seed: 3,
        block: 4096,
        lanes,
        start,
        rake,
    };
    build(bp, &strategy, &config, |_| {}).unwrap()
}

fn same_bits(a: &[f32], b: &[f32]) {
    assert_eq!(a.len(), b.len());
    for (x, y) in a.iter().zip(b) {
        assert_eq!(x.to_bits(), y.to_bits());
    }
}

/// Every value of two node tables read every way a solve reads them, compared bit for bit.
fn same_table(ta: NodeTable<'_>, tb: NodeTable<'_>, k: usize, lanes: usize) {
    let (mut ca, mut cb) = (vec![0f32; lanes], vec![0f32; lanes]);
    for bb in 0..k {
        for sb in 0..k {
            ta.cell(bb, sb, &mut ca);
            tb.cell(bb, sb, &mut cb);
            same_bits(&ca, &cb);
            for (lane, x) in ca.iter().enumerate() {
                assert_eq!(ta.get(bb, sb, lane).to_bits(), x.to_bits());
                assert_eq!(tb.get(bb, sb, lane).to_bits(), x.to_bits());
            }
        }
    }
    for lane in 0..lanes {
        let (la, lb) = (ta.lane(lane), tb.lane(lane));
        assert_eq!(la.len(), lb.len());
        for cell in 0..la.len() {
            assert_eq!(la.at(cell).to_bits(), lb.at(cell).to_bits());
        }
    }
}

/// Every value of `a` and `b` (with a rake, the rake's shares too) read every way a solve
/// reads them, compared bit for bit.
fn same_values(a: &LeafTables, b: &LeafTables) {
    assert_eq!(a.header.nodes, b.header.nodes);
    assert_eq!(a.header.rake, b.header.rake);
    assert_eq!(a.precision(), b.precision());
    let (k, lanes) = (a.header.buckets, a.header.lanes);
    for &node in &a.header.nodes {
        same_table(a.node(node).unwrap(), b.node(node).unwrap(), k, lanes);
        match (a.node_rake(node), b.node_rake(node)) {
            (Some(ra), Some(rb)) => same_table(ra, rb, k, lanes),
            (None, None) => assert!(!a.header.is_raked()),
            _ => panic!("the rake's shares in one and not the other"),
        }
        for lane in 0..lanes {
            same_bits(&a.table(node, lane).unwrap(), &b.table(node, lane).unwrap());
        }
    }
    same_bits(&a.file_values(), &b.file_values());
}

#[test]
fn mapped_leaf_tables_hold_the_loaded_values_bit_for_bit() {
    let bp = Arc::new(
        Blueprint::new(
            AbstractGame::new(GameConfig::new(20, Menus::standard()), Category).unwrap(),
            trained(),
        )
        .unwrap(),
    );
    // Raked tables (turn starts only) hold each node's rake shares after its shares.
    for (start, lanes, rake) in [
        (Start::Turn, MODICUM_LANES, Rake::NONE),
        (Start::Turn, BOTH_LANES, Rake::NONE),
        (Start::Flop, MODICUM_LANES, Rake::NONE),
        (Start::Turn, MODICUM_LANES, K1),
        (Start::Turn, BOTH_LANES, K1),
    ] {
        let built = tables(&bp, start, 3_000, lanes, rake);
        assert_eq!(built.header.is_raked(), rake != Rake::NONE);
        let raked = if built.header.is_raked() {
            "-raked"
        } else {
            ""
        };
        let path = temp(&format!("{}-{lanes}{raked}.leaf", start.name()));
        built.save(&path).unwrap();
        for values in [LeafValues::F32, LeafValues::F16] {
            let loaded = LeafTables::load_as(&path, values).unwrap();
            let mapped = LeafTables::map_as(&path, values).unwrap();
            assert!(!loaded.is_mapped() && mapped.is_mapped());
            assert_eq!(mapped.precision(), values);
            assert!(LeafTables::open_as(&path, values, Load::Map)
                .unwrap()
                .is_mapped());
            same_values(&loaded, &mapped);
            // Mapped, the bytes are the file's f32 values whatever the precision.
            assert_eq!(mapped.value_bytes(), built.value_bytes());
            // A copy in memory is the loaded tables.
            same_values(&loaded, &mapped.to_precision(values));
            assert!(!mapped.to_precision(values).is_mapped());
        }
        // Mapped f32 tables save as loaded ones do. (Not always to the original bytes: the
        // header's float `seconds` may not come back from JSON to the last bit, loaded or
        // mapped alike; the values always do.)
        let again = temp(&format!("{}-{lanes}{raked}-again.leaf", start.name()));
        let reload = temp(&format!("{}-{lanes}{raked}-reload.leaf", start.name()));
        LeafTables::map_as(&path, LeafValues::F32)
            .unwrap()
            .save(&again)
            .unwrap();
        LeafTables::load_as(&path, LeafValues::F32)
            .unwrap()
            .save(&reload)
            .unwrap();
        let (x, y) = (
            std::fs::read(&path).unwrap(),
            std::fs::read(&again).unwrap(),
        );
        assert!(y == std::fs::read(&reload).unwrap());
        let values = 4 * built.file_values().len();
        assert!(x[x.len() - values..] == y[y.len() - values..]);
        assert!(LeafTables::map_as(&path, LeafValues::F16)
            .unwrap()
            .save(&again)
            .is_err());
    }
}

#[test]
fn mapping_leaf_tables_refuses_what_loading_refuses() {
    let bp = Arc::new(
        Blueprint::new(
            AbstractGame::new(GameConfig::new(20, Menus::standard()), Category).unwrap(),
            trained(),
        )
        .unwrap(),
    );
    let built = tables(&bp, Start::Turn, 2_000, MODICUM_LANES, Rake::NONE);
    let good_path = temp("good.leaf");
    built.save(&good_path).unwrap();
    let good = std::fs::read(&good_path).unwrap();
    // A raked file, whole, a byte short, and its header over an unraked file's values.
    let raked = tables(&bp, Start::Turn, 2_000, MODICUM_LANES, K1);
    let raked_path = temp("good-raked.leaf");
    raked.save(&raked_path).unwrap();
    let good_raked = std::fs::read(&raked_path).unwrap();
    let mut header_only = Vec::new();
    write_header(&mut header_only, &raked.header).unwrap();
    let mut half_raked = header_only.clone();
    write_f32s(&mut half_raked, &built.file_values()).unwrap();
    let mut cases: Vec<Vec<u8>> = vec![
        good.clone(),
        good_raked.clone(),
        good_raked[..good_raked.len() - 1].to_vec(),
        half_raked,
        Vec::new(),
        b"PSLEAF1\n".to_vec(),
    ];
    let mut bad_magic = good.clone();
    bad_magic[3] ^= 1;
    cases.push(bad_magic);
    for cut in [1, 4, 400] {
        cases.push(good[..good.len() - cut].to_vec());
    }
    let mut longer = good.clone();
    longer.push(0);
    cases.push(longer);
    let mut long_header = good.clone();
    long_header[8..16].copy_from_slice(&(1u64 << 31).to_le_bytes());
    cases.push(long_header);
    // Five lanes: a header no table has, the values to match.
    let mut five = Vec::new();
    let mut header = built.header.clone();
    header.lanes = 5;
    write_header(&mut five, &header).unwrap();
    let k = header.buckets;
    write_f32s(&mut five, &vec![0.5; header.nodes.len() * 5 * k * k]).unwrap();
    cases.push(five);
    for (i, bytes) in cases.iter().enumerate() {
        let path = temp(&format!("damaged-{i}.leaf"));
        std::fs::write(&path, bytes).unwrap();
        let what = |r: std::io::Result<LeafTables>| {
            r.map(|t| t.file_values().len())
                .map_err(|e| (e.kind(), e.to_string()))
        };
        let loaded = what(LeafTables::load_as(&path, LeafValues::F32));
        let mapped = what(LeafTables::map_as(&path, LeafValues::F32));
        assert_eq!(mapped, loaded, "case {i}");
        assert_eq!(mapped.is_ok(), i <= 1, "case {i}: {mapped:?}");
        std::fs::remove_file(&path).unwrap();
    }
}

/// A hand at 2,000 chips, blinds 50 and 100, the button in seat 0, after `actions`.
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

fn bits(p: &ActionProbs) -> Vec<(Action, u64)> {
    p.as_slice()
        .iter()
        .map(|&(a, x)| (a, x.to_bits()))
        .collect()
}

#[test]
fn the_agent_plays_the_same_on_mapped_files_bit_for_bit() {
    let strategy = temp("agent.bps");
    trained().save(&strategy).unwrap();
    let read_bp = blueprint(&strategy, Load::Read);
    let map_bp = blueprint(&strategy, Load::Map);
    let turn = temp("agent.leaf");
    let flop = temp("agent.pfleaf");
    tables(&read_bp, Start::Turn, 5_000, BOTH_LANES, Rake::NONE)
        .save(&turn)
        .unwrap();
    tables(&read_bp, Start::Flop, 5_000, BOTH_LANES, Rake::NONE)
        .save(&flop)
        .unwrap();
    let settings = Settings {
        flop_iterations: 40,
        turn_iterations: 16,
        river_iterations: 60,
        prune: 0.02,
        leaf_choice: LeafChoice::Both,
        preflop: Some(PreflopSettings {
            iterations: 100,
            ..PreflopSettings::default()
        }),
        ..Settings::default()
    };
    let agent = |bp: &Arc<Blueprint<Category>>, load: Load| {
        let t = LeafTables::open_as(&turn, settings.leaf_values, load).unwrap();
        let p = LeafTables::open_as(&flop, settings.leaf_values, load).unwrap();
        assert_eq!(t.is_mapped(), load == Load::Map);
        let mut x = SearchAgent::new(Arc::clone(bp), Some(Arc::new(t)), settings.clone())
            .with_preflop_leaf(Some(Arc::new(p)));
        x.keep_records = true;
        x
    };
    let a = agent(&read_bp, Load::Read);
    let b = agent(&map_bp, Load::Map);
    let (mut decisions, mut flops, mut preflop_solves) = (0, 0, 0);
    for h in 0..40u64 {
        // Half the hands open with an off-menu raise, for the preflop search.
        let start: &[Action] = if h % 2 == 0 {
            &[Action::RaiseTo(600)]
        } else {
            &[]
        };
        let mut state = hand(mix(h + 4_000), start);
        let mut step = 0;
        while !state.is_terminal() {
            let seat = state.current_player().unwrap();
            let public = PublicState::new(&state);
            let hole = state.hole_cards(seat);
            let (mut pa, mut pb) = (ActionProbs::new(), ActionProbs::new());
            a.action_probs(&public, hole, &mut pa);
            b.action_probs(&public, hole, &mut pb);
            assert_eq!(bits(&pa), bits(&pb), "hand {h}, step {step}");
            decisions += 1;
            if state.street() == nlhe::Street::Flop {
                flops += 1;
            }
            step += 1;
            let u = (mix(h * 1000 + step) >> 11) as f64 / (1u64 << 53) as f64;
            state.apply(pa.sample(u).unwrap()).unwrap();
        }
    }
    let records = |x: &SearchAgent<Category>| {
        x.take_records()
            .iter()
            .map(|r| {
                (
                    r.street,
                    r.iterations,
                    r.exploitability.to_bits(),
                    r.combos,
                    r.resolve,
                    r.solver_nodes,
                )
            })
            .collect::<Vec<_>>()
    };
    let (ra, rb) = (records(&a), records(&b));
    for r in &ra {
        if r.0 == nlhe::Street::Preflop {
            preflop_solves += 1;
        }
    }
    assert_eq!(ra, rb);
    assert!(decisions > 60, "{decisions}");
    assert!(flops > 0, "no flop decision");
    assert!(preflop_solves > 0, "no preflop search");
}

#[test]
fn the_agent_plays_the_same_at_a_raked_table_on_mapped_files() {
    let strategy = temp("agent-raked.bps");
    trained().save(&strategy).unwrap();
    let read_bp = blueprint(&strategy, Load::Read);
    let map_bp = blueprint(&strategy, Load::Map);
    let turn = temp("agent-raked.leaf");
    tables(&read_bp, Start::Turn, 5_000, BOTH_LANES, K1)
        .save(&turn)
        .unwrap();
    let settings = Settings {
        flop_iterations: 40,
        turn_iterations: 16,
        river_iterations: 60,
        prune: 0.02,
        leaf_choice: LeafChoice::Both,
        rake: K1,
        ..Settings::default()
    };
    let agent = |bp: &Arc<Blueprint<Category>>, load: Load| {
        let t = LeafTables::open_as(&turn, settings.leaf_values, load).unwrap();
        assert!(t.header.is_raked());
        assert_eq!(t.is_mapped(), load == Load::Map);
        let mut x = SearchAgent::new(Arc::clone(bp), Some(Arc::new(t)), settings.clone());
        x.keep_records = true;
        x
    };
    let a = agent(&read_bp, Load::Read);
    let b = agent(&map_bp, Load::Map);
    let (mut decisions, mut flops) = (0, 0);
    for h in 0..24u64 {
        let mut state = hand(mix(h + 9_000), &[]);
        let mut step = 0;
        while !state.is_terminal() {
            let seat = state.current_player().unwrap();
            let public = PublicState::new(&state);
            let hole = state.hole_cards(seat);
            let (mut pa, mut pb) = (ActionProbs::new(), ActionProbs::new());
            a.action_probs(&public, hole, &mut pa);
            b.action_probs(&public, hole, &mut pb);
            assert_eq!(bits(&pa), bits(&pb), "hand {h}, step {step}");
            decisions += 1;
            if state.street() == nlhe::Street::Flop {
                flops += 1;
            }
            step += 1;
            let u = (mix(h * 1000 + step) >> 11) as f64 / (1u64 << 53) as f64;
            state.apply(pa.sample(u).unwrap()).unwrap();
        }
    }
    let records = |x: &SearchAgent<Category>| {
        x.take_records()
            .iter()
            .map(|r| {
                (
                    r.street,
                    r.iterations,
                    r.exploitability.to_bits(),
                    r.nash_conv.to_bits(),
                    r.raked,
                    r.solver_nodes,
                )
            })
            .collect::<Vec<_>>()
    };
    let (ra, rb) = (records(&a), records(&b));
    assert!(!ra.is_empty() && ra.iter().all(|r| r.4));
    assert_eq!(ra, rb);
    assert!(decisions > 40, "{decisions}");
    assert!(flops > 0, "no flop decision");
}
