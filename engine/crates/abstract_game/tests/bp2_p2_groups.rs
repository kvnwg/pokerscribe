//! Part 2 (E4a, group ids for shared postflop) of
//! `docs/research/runs/s1b/blueprint2/INTERFACES.md`: the contract. Gated until part 2 lands;
//! part 2 removes the gate and every test here passes unchanged.
//!
//! - Labels: one per action, in the tree's order, fold, check and call as the tree has them,
//!   a raise labelled by the menu sizes that land on its amount.
//! - The rule, checked independently here by walking the tree with the real state: preflop
//!   decision points are groups of one; a line's first decision after the flop is grouped by
//!   its class (seats in, last preflop raiser, stack-to-pot band) with its seat, street and
//!   labels; every later one by its parent's group and the label of the action taken there,
//!   with its seat, street and labels. Different keys are different groups, groups are
//!   numbered in the order of their first member, and the build is the same every time.
//! - Sizes: six-lean shared by 13 bands has the counter's preflop and classes and at least its
//!   estimate after the flop (the estimate counts each class's largest member; labels that
//!   differ between members split groups, so the true count can only be larger). Part 2's PR
//!   reports the counts; more than 10% over the estimate on design B goes to Kevin (memory).

#![cfg(feature = "bp2-contracts")]

use std::collections::HashMap;

use abstract_game::{
    action_labels, preflop_class, table_root, ActionLabel, Bucketer, Card, GroupMap, Limp,
    ShareClass, ShareError, ShareSpec, Street, TableGame, TableMenus, TableNext, NO_RAISER,
};
use nlhe::{Action, State};

/// The 169 starting hands, one bucket a street after: the groups don't depend on buckets.
#[derive(Clone, Copy, Debug)]
struct One;

impl Bucketer for One {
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

fn lean(players: usize, stack_bb: u32) -> (TableGame<One>, TableMenus) {
    let menus = TableMenus::by_name("six-lean").unwrap();
    let g = TableGame::new(players, stack_bb, &menus, One, 1 << 30).unwrap();
    (g, menus)
}

/// What decides a decision point's group under the rule.
#[derive(Clone, Debug, PartialEq, Eq, Hash)]
enum Key {
    Alone(u32),
    Root(ShareClass, u8, usize, Vec<ActionLabel>),
    Child(u32, ActionLabel, u8, usize, Vec<ActionLabel>),
}

/// Every decision point's key under the rule, found by walking the tree with the real state.
fn keys(g: &TableGame<One>, menus: &TableMenus, spec: &ShareSpec, map: &GroupMap) -> Vec<Key> {
    let tree = g.tree();
    let mut out: Vec<Option<Key>> = vec![None; tree.len()];
    // (node, state, parent (node, label), last preflop raiser)
    let mut stack: Vec<(u32, State, Option<(u32, ActionLabel)>, u8)> = vec![(
        0,
        table_root(g.players(), g.stack_bb()).unwrap(),
        None,
        NO_RAISER,
    )];
    let mut labels = Vec::new();
    while let Some((id, state, parent, raiser)) = stack.pop() {
        let node = tree.node(id);
        labels.clear();
        action_labels(menus, &state, &mut labels);
        let actions: Vec<Action> = tree.actions(id).collect();
        assert_eq!(labels.len(), actions.len(), "node {id}: a label per action");
        for (a, l) in actions.iter().zip(&labels) {
            match (a, l) {
                (Action::Fold, ActionLabel::Fold)
                | (Action::Check, ActionLabel::Check)
                | (Action::Call, ActionLabel::Call) => {}
                (Action::RaiseTo(_), ActionLabel::Raise(mask)) => assert_ne!(*mask, 0),
                _ => panic!("node {id}: {a:?} labelled {l:?}"),
            }
        }
        let mut distinct = labels.clone();
        distinct.sort();
        distinct.dedup();
        assert_eq!(distinct.len(), labels.len(), "node {id}: labels differ");
        let street = node.street.index();
        let key = if node.street == Street::Preflop {
            Key::Alone(id)
        } else {
            match parent {
                Some((p, label)) if tree.node(p).street != Street::Preflop => {
                    Key::Child(map.group_of(p), label, node.player, street, labels.clone())
                }
                _ => {
                    let in_hand = (0..g.players())
                        .filter(|&s| !state.is_folded(s))
                        .fold(0u8, |m, s| m | 1 << s);
                    let class = ShareClass {
                        in_hand,
                        last_raiser: raiser,
                        band: spec.band(&state),
                    };
                    Key::Root(class, node.player, street, labels.clone())
                }
            }
        };
        out[id as usize] = Some(key);
        for (i, a) in actions.iter().enumerate() {
            if let TableNext::Node(next) = tree.next(id, i) {
                let mut s = state.clone();
                s.apply(*a).unwrap();
                let r = if node.street == Street::Preflop && matches!(a, Action::RaiseTo(_)) {
                    node.player
                } else {
                    raiser
                };
                stack.push((next, s, Some((id, labels[i])), r));
            }
        }
    }
    out.into_iter()
        .map(|k| k.expect("every node reached"))
        .collect()
}

fn check_rule(players: usize, stack_bb: u32, spec: &ShareSpec) -> GroupMap {
    let (g, menus) = lean(players, stack_bb);
    let root = table_root(players, stack_bb).unwrap();
    let map = GroupMap::build(g.tree(), &root, &menus, spec).unwrap();
    assert_eq!(map.nodes(), g.tree().len());
    let again = GroupMap::build(g.tree(), &root, &menus, spec).unwrap();
    assert_eq!(map, again, "the same every time");
    assert_eq!(map.spec(), Some(spec));
    let keys = keys(&g, &menus, spec, &map);
    let mut group_of_key: HashMap<&Key, u32> = HashMap::new();
    let mut key_of_group: HashMap<u32, &Key> = HashMap::new();
    let mut seen = 0u32;
    for (id, key) in keys.iter().enumerate() {
        let group = map.group_of(id as u32);
        // Numbered by first member.
        if group == seen {
            seen += 1;
        }
        assert!(
            group < seen,
            "node {id}: group {group} before its first member"
        );
        assert_eq!(
            *group_of_key.entry(key).or_insert(group),
            group,
            "node {id}"
        );
        assert_eq!(*key_of_group.entry(group).or_insert(key), key, "node {id}");
        if matches!(key, Key::Alone(_)) {
            assert_eq!(map.shape(group).members, 1);
        }
    }
    assert_eq!(seen as usize, map.len());
    let classes: std::collections::HashSet<_> = keys
        .iter()
        .filter_map(|k| match k {
            Key::Root(c, ..) => Some(*c),
            _ => None,
        })
        .collect();
    assert_eq!(map.classes(), classes.len());
    map
}

#[test]
fn groups_follow_the_rule_at_three_seats() {
    for spec in [ShareSpec::spr13(), ShareSpec::spr6()] {
        let map = check_rule(3, 20, &spec);
        assert!(map.len() < lean(3, 20).0.tree().len());
    }
}

#[test]
#[cfg_attr(
    debug_assertions,
    ignore = "slow without optimizations: run with --release"
)]
fn groups_follow_the_rule_at_six_seats() {
    let fine = check_rule(6, 20, &ShareSpec::spr13());
    let coarse = check_rule(6, 20, &ShareSpec::spr6());
    assert!(coarse.len() <= fine.len());
    assert!(coarse.classes() <= fine.classes());
}

#[test]
fn a_shared_game_has_its_groups_and_merged_trees_are_refused() {
    let (g, _) = lean(3, 20);
    let n = g.tree().len();
    let shared = g.shared(&ShareSpec::spr13()).unwrap();
    assert_eq!(shared.tree().len(), n, "the full tree");
    let map = shared.group_map().unwrap().clone();
    assert_eq!(shared.groups(), map.len());
    assert_eq!(shared.stored_size(), map.size());
    let mut menus = TableMenus::by_name("six-lean").unwrap();
    menus.limp = Limp::Merged;
    let merged = TableGame::new(3, 20, &menus, One, 1 << 30).unwrap();
    assert_eq!(
        merged.shared(&ShareSpec::spr13()).err(),
        Some(ShareError::Merged)
    );
}

#[test]
#[cfg_attr(
    debug_assertions,
    ignore = "slow without optimizations: run with --release"
)]
fn six_lean_shared_by_13_bands_has_at_least_the_counter_s_groups() {
    let (g, _) = lean(6, 100);
    let shared = g.shared(&ShareSpec::spr13()).unwrap();
    let size = shared.stored_size();
    let map = shared.group_map().unwrap();
    eprintln!(
        "six-lean spr13: groups {:?} (estimate [38836, 118392, 599820, 1682026]), classes {}",
        size.decisions,
        map.classes()
    );
    assert_eq!(size.decisions[0], 38_836);
    assert_eq!(map.classes(), 574);
    for (street, estimate) in [(1, 118_392), (2, 599_820), (3, 1_682_026)] {
        assert!(size.decisions[street] >= estimate, "street {street}");
    }
}

/// Design B's full tree (149.6 million decision points, about 6 GB with its group map): set
/// `BP2_FULL_B=1`, or it does nothing and passes (the nightly job's runners are too small).
#[test]
#[ignore = "design B's full tree, about 6 GB: set BP2_FULL_B=1"]
fn design_b_shared_by_13_bands_has_at_least_the_counter_s_groups() {
    if std::env::var_os("BP2_FULL_B").is_none() {
        eprintln!("BP2_FULL_B is not set: nothing to check");
        return;
    }
    let menus = TableMenus::by_name("six-bp2-b").unwrap();
    let g = TableGame::new(6, 100, &menus, One, 1 << 30).unwrap();
    let shared = g.shared(&ShareSpec::spr13()).unwrap();
    let size = shared.stored_size();
    let map = shared.group_map().unwrap();
    eprintln!(
        "six-bp2-b spr13: groups {:?} (estimate [1119024, 381048, 3281696, 11138870]), \
         classes {}",
        size.decisions,
        map.classes()
    );
    assert_eq!(size.decisions[0], 1_119_024);
    assert_eq!(map.classes(), 1_673);
    for (street, estimate) in [(1, 381_048), (2, 3_281_696), (3, 11_138_870)] {
        assert!(size.decisions[street] >= estimate, "street {street}");
    }
}
