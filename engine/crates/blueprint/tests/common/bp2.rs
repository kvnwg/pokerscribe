//! Design B's test helpers (`docs/research/runs/s1b/blueprint2/INTERFACES.md`, "Test
//! contracts"): group maps any part can test against before part 2's rule lands, and the
//! numbers of a run by key.

use std::collections::HashMap;

use abstract_game::{Bucketer, GroupMap, Street, TableGame, TableTree};
use blueprint::FileGame;
use cfr::{Mccfr, MccfrConfig, Sampling, Solver};

/// The bits of each information set's regrets and strategy sums, by key.
pub type Numbers = HashMap<u64, (Vec<u64>, Vec<u64>)>;

/// Every decision point its own group, numbered backwards: the unshared game under another
/// numbering (the "permuted identity"). A consumer that reads a node id where it means a
/// group id, or the reverse, reads the wrong numbers and fails.
pub fn reversed(tree: &TableTree) -> GroupMap {
    let n = tree.len() as u32;
    GroupMap::from_assignment(tree, (0..n).map(|i| n - 1 - i).collect()).unwrap()
}

/// The key of `key` (an unshared game's, `bucket x nodes + node`) in the reversed game.
pub fn reversed_key(nodes: u64, key: u64) -> u64 {
    let (node, bucket) = (key % nodes, key / nodes);
    bucket * nodes + (nodes - 1 - node)
}

/// A game with real sharing that is not part 2's rule: preflop decision points alone, later
/// ones grouped by seat, street and number of actions (members of a group then meet different
/// pots and lines: an imperfect-recall game). Groups numbered by their first member.
pub fn coarse(tree: &TableTree) -> GroupMap {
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

/// The trainer settings an equivalence test runs with (ROADMAP 13 (1)(a): "the cloud
/// trainer's settings (integer regrets, the floor, linear weighting, pruning)").
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Settings {
    /// `MccfrConfig::new`'s defaults.
    Plain,
    /// Integer regrets, the regret floor, linear weighting and pruning, scaled to a test's
    /// few thousand iterations (pruning starts at 1,000, so runs of 1,500 or more prune).
    Cloud,
}

pub const SETTINGS: [Settings; 2] = [Settings::Plain, Settings::Cloud];

pub fn config(settings: Settings, seed: u64) -> MccfrConfig {
    let cfg = MccfrConfig::new(Sampling::External, seed);
    match settings {
        Settings::Plain => cfg,
        Settings::Cloud => cfg
            .compact(100.0)
            .regret_floor(-3.1e6)
            .linear(250, 4_000)
            .pruning(1_000, -2.0, 0.95),
    }
}

/// The tests' table game ([`super::table`]) with every seat allowed to limp, not only the
/// small blind (`LimpRule::Everyone`).
pub fn table_limps(players: usize, stack_bb: u32) -> TableGame<super::Category> {
    let menus = blueprint::with_limp(super::table_menus(), Some(blueprint::LimpRule::Everyone));
    TableGame::new(players, stack_bb, &menus, super::Category, 1 << 22).unwrap()
}

/// Buckets that differ by street after the flop (design B has 1,000 on the flop and 200 on
/// the turn and river): the hand's category (9) on the flop, half of it (5) on the turn, at
/// most 2 (3) on the river. A layout that reads one street's count for another fails.
#[derive(Clone, Copy, Debug, Default)]
pub struct Uneven;

impl Bucketer for Uneven {
    fn num_buckets(&self, street: Street) -> u64 {
        match street {
            Street::Preflop => 169,
            Street::Flop => 9,
            Street::Turn => 5,
            Street::River => 3,
        }
    }
    fn bucket(&self, hole: [abstract_game::Card; 2], board: &[abstract_game::Card]) -> u64 {
        let b = super::Category.bucket(hole, board);
        match board.len() {
            0 | 3 => b,
            4 => b / 2,
            _ => b.min(2),
        }
    }
}

/// The tests' table game ([`super::table`]) with [`Uneven`] buckets.
pub fn table_uneven(players: usize, stack_bb: u32) -> TableGame<Uneven> {
    TableGame::new(players, stack_bb, &super::table_menus(), Uneven, 1 << 22).unwrap()
}

/// `game` trained for `iterations` on one thread from `seed`, with the index or the dense
/// layout, with `MccfrConfig::new`'s defaults.
pub fn trained<B: Bucketer + Sync>(
    game: TableGame<B>,
    dense: bool,
    iterations: u64,
    seed: u64,
) -> Mccfr<TableGame<B>> {
    trained_with(game, dense, iterations, seed, Settings::Plain)
}

/// [`trained`] with `settings`.
pub fn trained_with<B: Bucketer + Sync>(
    game: TableGame<B>,
    dense: bool,
    iterations: u64,
    seed: u64,
    settings: Settings,
) -> Mccfr<TableGame<B>> {
    let cfg = config(settings, seed);
    let mut solver = if dense {
        let layout = game.dense_layout().expect("a table game has one");
        Mccfr::dense(game, cfg, layout)
    } else {
        Mccfr::new(game, cfg)
    };
    solver.run(iterations);
    solver
}

pub fn numbers<G: cfr::Game + Sync>(solver: &Mccfr<G>) -> Numbers {
    let mut out = HashMap::new();
    for part in 0..solver.set_parts() {
        solver.for_each_set_in(part, |key, regrets, sums| {
            let bits = |x: &[f64]| x.iter().map(|v| v.to_bits()).collect::<Vec<_>>();
            assert!(out.insert(key, (bits(regrets), bits(sums))).is_none());
        });
    }
    out
}

/// `a` (an unshared run) and `b` (the same run of the reversed game) hold the same numbers,
/// key for key.
pub fn same_numbers_reversed(nodes: u64, a: &Numbers, b: &Numbers) {
    assert_eq!(a.len(), b.len(), "the same information sets");
    for (key, v) in a {
        assert_eq!(b.get(&reversed_key(nodes, *key)), Some(v), "key {key}");
    }
}
