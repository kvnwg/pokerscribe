//! Shared storage for games where everybody may limp (`docs/research/runs/shared_tree/README.md`).
//!
//! With `Limp::Merged` the tree of a game that shares is a graph: lines that reach one flop start
//! with the same last raiser meet there. Checked against the same game with `Limp::Everyone`, whose
//! tree has every line apart:
//!
//! - Both trees are walked together, line by line, in full: the same decisions, actions and endings,
//!   and the same group at every one.
//! - Every group really holds one seat, street and list of labels, and decisions of one class: the
//!   seats in at the flop, the last raiser, the ratio's band.
//! - Without sharing, trees and counts are as before.

use std::collections::HashMap;

use abstract_game::{
    action_labels, count_table, count_table_for_sharing, parse_table_menus, preflop_class,
    table_root, ActionLabel, Bucketer, Card, GroupMap, Limp, ShareClass, ShareSpec, Street,
    TableGame, TableMenus, TableNext, TableRules, TableTree, NO_RAISER,
};
use nlhe::{Action, Rake, State};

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

/// Two opens, two re-raises, sizes that grow with the limpers and a raise in pots of three.
const RICH: &str = "pre_hu=2x+1l,2.5x+1.5l,a/3x,1.25,a/2.25x,a/a pre_mw=2x+1l,2.5x+1.5l,a/3x,1.25,a/2.25x,a/a \
    open_sb=2x+1l,3x+1.5l,a flop_mw=0.5,a/1,a/- turn_mw=0.66,a/1,a/- river_mw=0.66,a/1,a/- limp=merged";

fn menus(text: &str, limp: Limp) -> TableMenus {
    let mut menus = TableMenus::by_name(text).unwrap_or_else(|| parse_table_menus(text).unwrap());
    menus.limp = limp;
    menus
}

/// Walks every line of both trees together. Returns how many lines' decisions there were.
fn same_game(players: usize, stack_bb: u32, text: &str, spec: &ShareSpec) -> usize {
    let (apart, meeting) = (menus(text, Limp::Everyone), menus(text, Limp::Merged));
    let make = |m: &TableMenus| {
        let rules = TableRules::default();
        let game = TableGame::for_sharing(players, stack_bb, rules, m, One, 1 << 26).unwrap();
        game.shared(spec).unwrap()
    };
    let (full, graph) = (make(&apart), make(&meeting));
    let (a, b) = (full.tree(), graph.tree());
    let (ga, gb) = (full.group_map().unwrap(), graph.group_map().unwrap());
    assert!(b.len() < a.len(), "lines meet");
    assert_eq!(ga.len(), gb.len(), "as many groups");
    assert_eq!(ga.classes(), gb.classes());
    assert_eq!(full.stored_size(), graph.stored_size());
    assert_eq!(graph.size().tree.decision_points(), b.len() as u128);

    type Kind = (Option<ShareClass>, usize, Street, Vec<ActionLabel>);
    let mut kinds: HashMap<u32, Kind> = HashMap::new();
    let mut members: HashMap<u32, u32> = HashMap::new();
    let mut lines = 0;
    struct At {
        a: u32,
        b: u32,
        state: State,
        raiser: u8,
        class: Option<ShareClass>,
    }
    let mut stack = vec![At {
        a: 0,
        b: 0,
        state: table_root(players, stack_bb).unwrap(),
        raiser: NO_RAISER,
        class: None,
    }];
    while let Some(at) = stack.pop() {
        lines += 1;
        let seat = at.state.current_player().unwrap();
        let street = at.state.street();
        for (tree, id) in [(a, at.a), (b, at.b)] {
            let node = tree.node(id);
            assert_eq!((node.player as usize, node.street), (seat, street));
        }
        let actions: Vec<Action> = a.actions(at.a).collect();
        assert!(b.actions(at.b).eq(actions.iter().copied()));
        let group = ga.group_of(at.a);
        assert_eq!(group, gb.group_of(at.b), "the same group");
        *members.entry(group).or_default() += 1;
        let class = at.class.or_else(|| {
            (street != Street::Preflop).then(|| {
                let seats = (0..players).filter(|&s| !at.state.is_folded(s));
                let behind = seats.clone().map(|s| at.state.stacks()[s]).min().unwrap() as f64;
                let ratio = behind / at.state.pot() as f64;
                let edges = spec.band_halves.iter();
                ShareClass {
                    in_hand: seats.fold(0, |mask, s| mask | 1 << s),
                    last_raiser: at.raiser,
                    band: edges.filter(|&&h| ratio > h as f64 / 2.0).count() as u8,
                }
            })
        });
        let mut labels = Vec::new();
        action_labels(&apart, &at.state, &mut labels);
        let kind = (class, seat, street, labels);
        assert_eq!(
            *kinds.entry(group).or_insert(kind.clone()),
            kind,
            "one kind a group"
        );
        for (i, &action) in actions.iter().enumerate() {
            match (a.next(at.a, i), b.next(at.b, i)) {
                (TableNext::End(x), TableNext::End(y)) => {
                    assert_eq!(a.endings()[x as usize], b.endings()[y as usize]);
                }
                (TableNext::Node(x), TableNext::Node(y)) => {
                    let mut state = at.state.clone();
                    state.apply(action).unwrap();
                    let raises = street == Street::Preflop && matches!(action, Action::RaiseTo(_));
                    let raiser = if raises { seat as u8 } else { at.raiser };
                    stack.push(At {
                        a: x,
                        b: y,
                        state,
                        raiser,
                        class,
                    });
                }
                _ => panic!("one tree ends where the other goes on"),
            }
        }
    }
    assert_eq!(lines, a.len(), "every line of the full tree");
    assert_eq!(kinds.len(), ga.len(), "every group met");
    for (&group, &n) in &members {
        assert_eq!(ga.shape(group).members, n);
    }
    lines
}

#[test]
fn a_shared_graph_is_the_shared_full_tree() {
    same_game(3, 20, RICH, &ShareSpec::spr13());
    same_game(3, 100, "six-mwi", &ShareSpec::spr6());
}

#[test]
#[cfg_attr(
    debug_assertions,
    ignore = "slow without optimizations: run with --release"
)]
fn a_shared_graph_is_the_shared_full_tree_with_more_seats() {
    let lines = same_game(4, 30, RICH, &ShareSpec::spr13());
    same_game(6, 12, RICH, &ShareSpec::spr13());
    assert!(lines > 200_000, "{lines}");
}

#[test]
fn asked_at_once_or_later_the_shared_game_is_the_same() {
    let m = menus(RICH, Limp::Merged);
    let spec = ShareSpec::spr13();
    let later = TableGame::new(3, 20, &m, One, 1 << 26).unwrap();
    let unshared = later.tree().len();
    let later = later.shared(&spec).unwrap();
    let rules = TableRules::default();
    let once = TableGame::for_sharing(3, 20, rules, &m, One, 1 << 26).unwrap();
    let once = once.shared(&spec).unwrap();
    assert_eq!(later.group_map(), once.group_map());
    assert_eq!(later.tree().len(), once.tree().len());
    assert_ne!(
        once.tree().len(),
        unshared,
        "another tree than the unshared game's"
    );
    assert_eq!(later.size().tree, once.size().tree);
}

/// `count_table`'s and `TableTree`'s figures from before sharing knew limps, and every rule without
/// merged lines has one tree, shared or not.
#[test]
fn without_sharing_nothing_changes() {
    let root = table_root(3, 100).unwrap();
    let mwi = TableMenus::by_name("six-mwi").unwrap();
    assert_eq!(
        TableTree::build(&root, &mwi).len() as u128,
        count_table(&root, &mwi).tree.decision_points()
    );
    for limp in [Limp::Nobody, Limp::SmallBlind, Limp::Everyone] {
        let m = menus("six-mwi", limp);
        let (own, shared) = (
            TableTree::build(&root, &m),
            TableTree::build_for_sharing(&root, &m, &Rake::NONE),
        );
        assert_eq!(own.len(), shared.len());
        assert_eq!(count_table(&root, &m), count_table_for_sharing(&root, &m));
        let map = GroupMap::build(&own, &root, &m, &ShareSpec::spr13()).unwrap();
        assert_eq!(
            map,
            GroupMap::build(&shared, &root, &m, &ShareSpec::spr13()).unwrap()
        );
    }
}
