//! Design B's golden fixtures (part 10a of `docs/research/runs/s1b/blueprint2/INTERFACES.md`):
//! what the unshared game gives today, recorded on `main` at 3ce8f58 before any of design B's
//! code, so that every part can show it keeps unshared games bit for bit. The figures are
//! hashes of exact outputs: strategy files (index and dense, two, three and six seats, limps
//! off and on), the weights and counters of the export, play in the real game, a BR6
//! response value, and six-lean's tree. Nothing here may change: a part that changes one has
//! changed the unshared game. (The search crate's leaf tables: `search/tests/bp2_golden.rs`.)

mod common;

use abstract_game::{Bucketer, Limp, TableGame, TableMenus, TableNext};
use blueprint::{response_value, with_limp, FileGame, LimpRule, StrategyFile, TableBlueprint};
use cfr::{Mccfr, MccfrConfig, Rng, Sampling, Solver};
use common::{deal, real_table, table_menus, Category};
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::Card;

/// FNV-1a over 64 bits: the fixtures' hash (no dependency, the same on every machine).
struct Fnv(u64);

impl Fnv {
    fn new() -> Fnv {
        Fnv(0xcbf2_9ce4_8422_2325)
    }
    fn bytes(&mut self, bytes: &[u8]) {
        for &b in bytes {
            self.0 ^= b as u64;
            self.0 = self.0.wrapping_mul(0x0000_0100_0000_01b3);
        }
    }
    fn u64(&mut self, x: u64) {
        self.bytes(&x.to_le_bytes());
    }
}

fn hash(bytes: &[u8]) -> u64 {
    let mut h = Fnv::new();
    h.bytes(bytes);
    h.0
}

fn game(players: usize, stack_bb: u32, limps: bool) -> TableGame<Category> {
    let menus = with_limp(table_menus(), limps.then_some(LimpRule::Everyone));
    TableGame::new(players, stack_bb, &menus, Category, 1 << 22).unwrap()
}

/// What an export gives: the file's bytes, the weights' bits and the counters, hashed.
#[derive(Debug, PartialEq, Eq)]
struct Exported {
    file: u64,
    weights: u64,
    visited: u64,
    from_regrets: u64,
}

fn exported<B: Bucketer + Sync>(solver: &Mccfr<TableGame<B>>) -> (Exported, StrategyFile) {
    let export = StrategyFile::from_table_solver(solver, None, None, 0.0);
    let mut w = Fnv::new();
    for x in &export.weights {
        w.u64(x.to_bits());
    }
    (
        Exported {
            file: hash(&export.file.to_bytes()),
            weights: w.0,
            visited: export.file.header.visited,
            from_regrets: export.from_regrets,
        },
        export.file,
    )
}

/// The cases: seats, stack, limps for everyone, iterations on one thread (seed 5), the
/// golden export.
const CASES: [(usize, u32, bool, u64, Exported); 3] = [
    (
        2,
        10,
        false,
        1_500,
        Exported {
            file: 2384955250199219211,
            weights: 15466270587559117066,
            visited: 2169,
            from_regrets: 400,
        },
    ),
    (
        3,
        8,
        true,
        1_500,
        Exported {
            file: 11885364669445399745,
            weights: 424937430449059415,
            visited: 8578,
            from_regrets: 1504,
        },
    ),
    (
        6,
        10,
        false,
        600,
        Exported {
            file: 4713761253796291838,
            weights: 11022624064396012520,
            visited: 22359,
            from_regrets: 2050,
        },
    ),
];

fn trained(
    players: usize,
    stack_bb: u32,
    limps: bool,
    iterations: u64,
    dense: bool,
) -> Mccfr<TableGame<Category>> {
    let g = game(players, stack_bb, limps);
    let cfg = MccfrConfig::new(Sampling::External, 5);
    let mut solver = if dense {
        let layout = g.dense_layout().expect("a table game has one");
        Mccfr::dense(g, cfg, layout)
    } else {
        Mccfr::new(g, cfg)
    };
    solver.run(iterations);
    solver
}

#[test]
fn unshared_files_are_as_on_main() {
    let mut got = Vec::new();
    for (players, stack_bb, limps, iterations, _) in CASES {
        let (index, _) = exported(&trained(players, stack_bb, limps, iterations, false));
        let (dense, _) = exported(&trained(players, stack_bb, limps, iterations, true));
        eprintln!("golden {players} seats: {index:?}");
        assert_eq!(
            index, dense,
            "{players} seats: the dense run is the index's"
        );
        got.push(index);
    }
    for ((players, .., golden), index) in CASES.iter().zip(&got) {
        assert_eq!(index, golden, "{players} seats");
    }
}

const PLAY: u64 = 779933836537260722;
const RESPONSE: u64 = 5931032354102979480;

/// Three seats with limps: 300 real hands from every button, each decision's real actions
/// and probabilities hashed, the hand played on by a draw from them.
#[test]
fn unshared_play_and_response_are_as_on_main() {
    let (players, stack_bb, limps, iterations, _) = CASES[1];
    let (_, file) = exported(&trained(players, stack_bb, limps, iterations, false));
    let bp = TableBlueprint::new(game(players, stack_bb, limps), file.clone()).unwrap();
    let mut rng = Rng::new(31);
    let mut h = Fnv::new();
    let mut out = ActionProbs::new();
    for hand in 0..300 {
        let cards = deal(&mut rng, 2 * players + 5);
        let hole: Vec<[Card; 2]> = (0..players)
            .map(|k| [cards[2 * k], cards[2 * k + 1]])
            .collect();
        let board: [Card; 5] = cards[2 * players..].try_into().unwrap();
        let mut state = real_table(stack_bb * 100, hand % players, &hole, board);
        while let Some(p) = state.current_player() {
            out.clear();
            bp.action_probs(&PublicState::new(&state), state.hole_cards(p), &mut out);
            let mut x = rng.next_f64();
            let mut chosen = out.as_slice()[0].0;
            for &(a, prob) in out.as_slice() {
                h.bytes(format!("{a:?}").as_bytes());
                h.u64(prob.to_bits());
                if x < prob {
                    chosen = a;
                    x = f64::INFINITY;
                } else {
                    x -= prob;
                }
            }
            state.apply(chosen).unwrap();
        }
    }
    eprintln!("golden play: {}", h.0);

    let g = game(players, stack_bb, limps);
    let v = response_value(&g, &file, &file, None, 20_000, 3).unwrap();
    let mut r = Fnv::new();
    r.u64(v.bb_per_100.to_bits());
    r.u64(v.std_err.to_bits());
    eprintln!("golden response: {} ({v:?})", r.0);
    assert_eq!(h.0, PLAY, "play");
    assert_eq!(r.0, RESPONSE, "response");
}

const SIX_LEAN_TREE: u64 = 12245137884895948878;

/// Six-lean's tree at six seats and 20 big blinds, every node and edge: the menus part 1
/// names and part 2 labels must leave today's trees as they are.
#[test]
#[cfg_attr(
    debug_assertions,
    ignore = "slow without optimizations: run with --release"
)]
fn six_lean_s_tree_is_as_on_main() {
    let menus = TableMenus::by_name("six-lean").unwrap();
    assert_eq!(menus.limp, Limp::SmallBlind);
    let g = TableGame::new(6, 20, &menus, Category, 1 << 30).unwrap();
    let tree = g.tree();
    let mut h = Fnv::new();
    for id in 0..tree.len() as u32 {
        let node = tree.node(id);
        h.u64(node.player as u64);
        h.u64(node.street.index() as u64);
        for (i, a) in tree.actions(id).enumerate() {
            h.bytes(format!("{a:?}").as_bytes());
            match tree.next(id, i) {
                TableNext::Node(n) => h.u64(n as u64),
                TableNext::End(e) => h.u64(e as u64 | 1 << 40),
            }
        }
    }
    eprintln!(
        "golden six-lean tree: {} ({} decision points)",
        h.0,
        tree.len()
    );
    assert_eq!(h.0, SIX_LEAN_TREE);
}
