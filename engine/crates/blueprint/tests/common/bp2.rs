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

/// `game` trained for `iterations` on one thread from `seed`, with the index or the dense
/// layout.
pub fn trained<B: Bucketer + Sync>(
    game: TableGame<B>,
    dense: bool,
    iterations: u64,
    seed: u64,
) -> Mccfr<TableGame<B>> {
    let cfg = MccfrConfig::new(Sampling::External, seed);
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
