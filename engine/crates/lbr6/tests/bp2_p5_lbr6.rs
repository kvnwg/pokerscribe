//! Part 5 (play and search lookup of a node's group) of
//! `docs/research/runs/s1b/blueprint2/INTERFACES.md`, the LBR6 side. LBR6 asks a table
//! blueprint only `Strategy::action_probs` and `Strategy::action_prob_for_range`
//! (`src/player.rs`, `src/a6.rs`), and LBR6-wide-T is one of the two measures of the storage
//! rule (ROADMAP 13), read against the shared arm in L1. So:
//!
//! - a permuted identity (every decision point its own group, numbered backwards: the
//!   unshared game under another numbering) gives LBR6-wide-T and LBR6-fcpa6 the unshared
//!   file's value, deal for deal and bit for bit, at three and six seats;
//! - a file with real sharing gives the value of its expansion (the unshared file in which
//!   every decision point holds its group's numbers);
//! - and the check can fail: the permuted game's file with block `b` holding the numbers of
//!   decision point `b` (each decision point then reads another's, as a lookup taking a node
//!   id for a group id would) gives another value.
//!
//! The files are made up, not trained: this crate does not depend on `cfr`, and adding it
//! would change `Cargo.lock` (INTERFACES.md section 6). Each information set's numbers come
//! from a hash of the decision point (or group) and the bucket, about one set in eight left
//! unreached (all zeros, read as uniform), so every block differs from the others and a read
//! of the wrong block changes the answers. Each file is written block by block from the
//! map's assignment, never through `Layout::node_start`, so it does not lean on the lookup
//! under test.

use std::collections::HashMap;
use std::sync::Arc;

use abstract_game::{GroupMap, Menus, Size, Street, TableGame, TableMenus, TableTree};
use arena::MatchConfig;
use blueprint::{
    quantize, FileGame, Header, StrategyFile, TableBlueprint, FORMAT_VERSION, FORMAT_VERSION_SHARED,
};
use lbr6::lab::Category;
use lbr6::{run, DealScore, Lbr6Config, Lbr6Match, Lbr6Report, Lbr6Setup, Opponent, Shared};

const STACK_BB: u32 = 10;

/// A small table menu (as the blueprint crate's tests): one raise size a street, then all
/// in; only the small blind may limp.
fn menus() -> TableMenus {
    use Size::*;
    TableMenus::from_menus(&Menus {
        streets: [
            vec![vec![Times(3.0), AllIn], vec![AllIn]],
            vec![vec![Pot(0.75), AllIn], vec![AllIn]],
            vec![vec![Pot(1.0), AllIn], vec![AllIn]],
            vec![vec![AllIn]],
        ],
        limp: true,
    })
}

fn game(players: usize) -> TableGame<Category> {
    TableGame::new(players, STACK_BB, &menus(), Category, 1 << 22).unwrap()
}

/// Every decision point its own group, numbered backwards.
fn reversed(tree: &TableTree) -> GroupMap {
    let n = tree.len() as u32;
    GroupMap::from_assignment(tree, (0..n).map(|i| n - 1 - i).collect()).unwrap()
}

/// Real sharing that is not part 2's rule (as the blueprint crate's tests): preflop decision
/// points alone, later ones grouped by seat, street and number of actions. Groups numbered
/// by their first member.
fn coarse(tree: &TableTree) -> GroupMap {
    let mut ids: HashMap<(u32, u8, usize, usize), u32> = HashMap::new();
    let assignment = (0..tree.len() as u32)
        .map(|id| {
            let node = tree.node(id);
            let alone = if node.street == Street::Preflop {
                id
            } else {
                u32::MAX
            };
            let key = (alone, node.player, node.street.index(), node.num_actions());
            let next = ids.len() as u32;
            *ids.entry(key).or_insert(next)
        })
        .collect();
    GroupMap::from_assignment(tree, assignment).unwrap()
}

/// SplitMix64.
fn mix(mut z: u64) -> u64 {
    z = z.wrapping_add(0x9E37_79B9_7F4A_7C15);
    z = (z ^ (z >> 30)).wrapping_mul(0xBF58_476D_1CE4_E5B9);
    z = (z ^ (z >> 27)).wrapping_mul(0x94D0_49BB_1331_11EB);
    z ^ (z >> 31)
}

/// Made-up numbers for information set (`id`, `bucket`): one action usually leads, some
/// actions are never played, and about one set in eight is unreached (all zeros).
fn made_up(id: u32, bucket: u64, out: &mut [u16]) {
    let h = mix(0xB2_0005 ^ mix((id as u64) << 20 ^ bucket));
    if h.is_multiple_of(8) {
        out.fill(0);
        return;
    }
    let lead = (h >> 8) as usize % out.len();
    let weights: Vec<f64> = (0..out.len())
        .map(|i| {
            let r = (mix(h ^ i as u64) >> 11) as f64 / (1u64 << 53) as f64;
            if i == lead {
                1.0 + 3.0 * r
            } else if r < 0.3 {
                0.0
            } else {
                r
            }
        })
        .collect();
    quantize(&weights, out);
}

/// A made-up strategy file for `game`: block `b` holds the numbers of id `id_of(b)`.
fn stand_in(game: &TableGame<Category>, id_of: impl Fn(u32) -> u32) -> StrategyFile {
    let layout = FileGame::layout(game);
    let mut probs = vec![0u16; layout.slots() as usize];
    let mut visited = 0;
    for block in 0..layout.len() as u32 {
        let n = layout.block_actions(block);
        for bucket in 0..layout.block_buckets(block) {
            let s = layout.block_start(block, bucket);
            made_up(id_of(block), bucket, &mut probs[s..s + n]);
            visited += probs[s..s + n].iter().any(|&q| q > 0) as u64;
        }
    }
    let shared = game.group_map().is_some();
    assert_eq!(layout.is_shared(), shared);
    let header = Header {
        // What part 4 writes for a shared game (INTERFACES.md section 4).
        format: if shared {
            FORMAT_VERSION_SHARED
        } else {
            FORMAT_VERSION
        },
        built_by: "bp2_p5_lbr6 (made up)".into(),
        game: game.game_info(),
        spec: None,
        table: None,
        tables: None,
        info_sets: layout.info_sets(),
        visited,
        slots: layout.slots(),
        iterations: 0,
        train_seconds: 0.0,
        post: None,
        snapshots: None,
    };
    StrategyFile { header, probs }
}

/// What a match tells apart: every figure, every deal's scores and what LBR6 did, and the
/// blueprint's own decision count and off-tree share.
#[derive(Debug, PartialEq)]
struct Outcome {
    figures: String,
    rows: Vec<DealScore>,
    stats: String,
    decisions: u64,
    off_tree: u64,
}

/// LBR6 with `config` against `bp` in every other seat of a table of `players` (LBR6 playing
/// `bp` itself where `config` plays before the flop), `deals` duplicate deals.
fn lbr6(config: &Lbr6Config, bp: TableBlueprint<Category>, players: usize, deals: u64) -> Outcome {
    let bp = Arc::new(bp);
    let strategy: Shared = bp.clone();
    let play = config.plays().then(|| Arc::clone(&strategy));
    let setup = Lbr6Setup::new(config.clone(), vec![Arc::clone(&strategy)], play);
    let opponents = vec![Opponent::new("made up", strategy)];
    let mut arena = MatchConfig::new(&vec![0; players], deals, 41).with_block(4);
    arena.stack = 100 * STACK_BB;
    arena.threads = 2;
    arena.max_runouts = Some(200);
    let m = Lbr6Match {
        arena,
        a6: true,
        by_line: false,
    };
    let plays = config.plays().then_some("made up");
    let (report, rows, _) = run(&setup, &opponents, plays, &m).unwrap();
    assert_eq!(report.illegal_lbr6, 0, "LBR6 played an illegal action");
    assert_eq!(
        report.illegal_opponents, 0,
        "the blueprint played an illegal action"
    );
    assert!(
        report.stats.questions > 0,
        "LBR6 asked the blueprint about ranges"
    );
    let Lbr6Report {
        actual,
        all_in_equity,
        a6,
        a6_minus_all_in_equity,
        by_players_at_flop,
        by_seat,
        hands,
        stats,
        ..
    } = report;
    Outcome {
        figures: format!(
            "{actual:?} {all_in_equity:?} {a6:?} {a6_minus_all_in_equity:?} \
             {by_players_at_flop:?} {by_seat:?} {hands}"
        ),
        rows,
        stats: format!(
            "{:?} {:?} {:?} {} {} {} {} {}",
            stats.decisions,
            stats.local,
            stats.by_opponents,
            stats.folds,
            stats.passive,
            stats.raises,
            stats.questions,
            stats.unexplained
        ),
        decisions: bp.decisions(),
        off_tree: bp.off_tree_share().to_bits(),
    }
}

/// LBR6-wide-T with fewer boards for its equities, to keep the test short.
fn wide() -> Lbr6Config {
    let mut c = Lbr6Config::wide();
    c.equity.preflop_boards = 20;
    c.equity.flop_boards = Some(30);
    c
}

fn fcpa6() -> Lbr6Config {
    let mut c = Lbr6Config::fcpa6();
    c.equity.preflop_boards = 20;
    c.equity.flop_boards = Some(30);
    c
}

#[test]
fn lbr6_values_a_permuted_identity_as_the_unshared_file() {
    for (players, deals) in [(3, 40), (6, 16)] {
        let plain = || TableBlueprint::new(game(players), stand_in(&game(players), |b| b)).unwrap();
        let perm_game = || {
            let g = game(players);
            let m = reversed(g.tree());
            g.with_group_map(m).unwrap()
        };
        let nodes = game(players).tree().len() as u32;
        // Block `b` of the reversed game is decision point `nodes - 1 - b`.
        let perm = || {
            let g = perm_game();
            let file = stand_in(&g, |b| nodes - 1 - b);
            TableBlueprint::new(g, file).unwrap()
        };
        assert!(perm().layout().is_shared());
        for config in [wide(), fcpa6()] {
            let what = format!("{} at {players} seats", config.name);
            let a = lbr6(&config, plain(), players, deals);
            assert!(a.decisions > 0, "{what}");
            assert_eq!(a, lbr6(&config, perm(), players, deals), "{what}");
        }
        // The check can fail: the same game with block `b` holding decision point `b`'s
        // numbers, so each decision point reads another's, as a lookup taking a node id for a
        // group id would.
        let mixed_up = TableBlueprint::new(perm_game(), stand_in(&perm_game(), |b| b)).unwrap();
        assert_ne!(
            lbr6(&wide(), plain(), players, deals).rows,
            lbr6(&wide(), mixed_up, players, deals).rows,
            "{players} seats: a mix-up shows"
        );
    }
}

#[test]
fn lbr6_values_a_shared_file_as_its_expansion() {
    for (players, deals) in [(3, 40), (6, 16)] {
        let map = coarse(game(players).tree());
        assert!(map.len() < map.nodes(), "the coarse map shares");
        let shared = || {
            let g = game(players);
            let m = coarse(g.tree());
            g.with_group_map(m).unwrap()
        };
        // The shared file: group `g` holds id `g`. Its expansion: decision point `n`'s block
        // holds its group's.
        let bp = || TableBlueprint::new(shared(), stand_in(&shared(), |g| g)).unwrap();
        let expansion = || {
            TableBlueprint::new(
                game(players),
                stand_in(&game(players), |n| map.assignment()[n as usize]),
            )
            .unwrap()
        };
        assert!(bp().layout().is_shared() && !expansion().layout().is_shared());
        for config in [wide(), fcpa6()] {
            let what = format!("{} at {players} seats", config.name);
            assert_eq!(
                lbr6(&config, expansion(), players, deals),
                lbr6(&config, bp(), players, deals),
                "{what}"
            );
        }
    }
}
