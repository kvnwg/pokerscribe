//! Shared postflop storage for table games (design B's E4a,
//! `docs/research/runs/s1b/blueprint2/DESIGN.md` 3.3; the contract is
//! `docs/research/runs/s1b/blueprint2/INTERFACES.md`, part 2).
//!
//! Every decision point of a [`crate::TableTree`] belongs to one **storage group**. The
//! information sets of a group (one per bucket of its street) are stored once and shared by
//! every member: the tree stays the full tree (each line keeps its real chips and payoffs),
//! only where its regrets, averages and strategy live is shared. A game without a
//! [`GroupMap`] is unshared: every decision point is its own group and the group id is the
//! node id, so keys, layouts and files are today's, bit for bit.
//!
//! [`GroupMap::build`] (part 2) shares postflop decision points by [`ShareSpec`]: at the
//! first decision of the flop a line's [`ShareClass`] is the seats still in, the seat that
//! raised last before the flop and the stack-to-pot band; below it a decision point's group
//! is fixed by its parent's group, the [`ActionLabel`] of the edge taken, its own seat,
//! street and labels. Preflop decision points are always groups of one.
//!
//! [`GroupMap::from_assignment`] takes any assignment whose members agree in shape (seat,
//! street, number of actions). The parts' equivalence tests use it with every decision point
//! its own group under a permuted numbering: the game is then the unshared game, so any
//! consumer that confuses a node id with a group id fails them.

use std::fmt;
use std::sync::Arc;

use nlhe::{State, Street, MAX_PLAYERS};

use crate::size::TreeSize;
use crate::table::{Offers, TableMenus};
use crate::table_game::TableTree;

/// `last_raiser` of a [`ShareClass`] when nobody raised before the flop (the small blind
/// completed and the big blind checked).
pub const NO_RAISER: u8 = u8::MAX;

/// How postflop decision points are shared: the stack-to-pot bands. `band_halves` are the
/// band edges, each twice a ratio so that they are integers (13 bands: 0.5, 1, 1.5, 2, 3, 4,
/// 6, 8, 11, 16, 22 and 32 are `[1, 2, 3, 4, 6, 8, 12, 16, 22, 32, 44, 64]`), strictly
/// increasing. A flop start's band is how many edges its ratio is above ([`ShareSpec::band`]).
#[derive(Clone, Debug, PartialEq, Eq, Hash)]
pub struct ShareSpec {
    pub band_halves: Vec<u32>,
}

impl ShareSpec {
    /// DESIGN.md 3.3's 13 bands (the design's choice): edges 0.5, 1, 1.5, 2, 3, 4, 6, 8, 11,
    /// 16, 22 and 32.
    pub const SPR13_HALVES: [u32; 12] = [1, 2, 3, 4, 6, 8, 12, 16, 22, 32, 44, 64];
    /// DESIGN.md 3.3's coarse 6 bands: edges 1, 2, 4, 8 and 16.
    pub const SPR6_HALVES: [u32; 5] = [2, 4, 8, 16, 32];

    /// The design's 13 bands.
    pub fn spr13() -> ShareSpec {
        ShareSpec {
            band_halves: Self::SPR13_HALVES.to_vec(),
        }
    }

    /// The coarse 6 bands.
    pub fn spr6() -> ShareSpec {
        ShareSpec {
            band_halves: Self::SPR6_HALVES.to_vec(),
        }
    }

    /// Bands: one more than the edges.
    pub fn bands(&self) -> usize {
        self.band_halves.len() + 1
    }

    /// Refuses no edges, more than 254, a zero edge or edges not strictly increasing.
    pub fn validate(&self) -> Result<(), ShareError> {
        let h = &self.band_halves;
        if h.is_empty() || h.len() > 254 || h[0] == 0 || h.windows(2).any(|w| w[0] >= w[1]) {
            return Err(ShareError::Bands);
        }
        Ok(())
    }

    /// The band of a flop start: the number of edges `h` with `2 * behind > h * pot`, where
    /// `behind` is the smallest stack behind among the seats not folded and `pot` every
    /// seat's chips in (antes included). Integer arithmetic, so the same on every machine.
    /// This is the counter's definition (`examples/bp2_sizes.rs` on PR #241: `behind / pot >
    /// b` with equal starting stacks).
    pub fn band(&self, state: &State) -> u8 {
        let n = state.num_players();
        let behind = (0..n)
            .filter(|&i| !state.is_folded(i))
            .map(|i| state.stacks()[i] as u64)
            .min()
            .unwrap_or(0);
        let pot = state.pot() as u64;
        self.band_halves
            .iter()
            .filter(|&&h| 2 * behind > h as u64 * pot)
            .count() as u8
    }
}

/// What a flop start's postflop tree is shared by ([`ShareSpec`]): the seats still in (a bit
/// per seat, button 0), the seat that made the last raise before the flop ([`NO_RAISER`] for
/// none) and the stack-to-pot band.
#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash, PartialOrd, Ord)]
pub struct ShareClass {
    pub in_hand: u8,
    pub last_raiser: u8,
    pub band: u8,
}

/// An action as the menu means it, the same at every member of a group: fold, check, call,
/// or a raise labelled by the menu sizes that land on its amount: bit `i` for the `i`-th size
/// of the list [`TableMenus::actions`] uses there (the seat's opens for a first raise before
/// the flop when the menu has them, else [`TableMenus::sizes`] for the street, the raises so
/// far and the players in), in the list's own order, not the order of the amounts; and
/// [`ActionLabel::ALL_IN`] when the raise puts the actor all in. A size skipped where it
/// offers nothing (a multiple with no bet to multiply) sets no bit. Two sizes that land on one
/// amount (after `offer`'s rounding and clamping: a pot-sized bet that is all in for these
/// stacks, a size below the minimum raise) make one label with both bits, so a member where
/// they land apart has other labels and another group.
#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash, PartialOrd, Ord)]
pub enum ActionLabel {
    Fold,
    Check,
    Call,
    Raise(u64),
}

impl ActionLabel {
    /// The bit of a raise's mask set when the raise is all in for the actor (its amount is
    /// the most the actor can raise to), whatever sizes land there. With a list that has
    /// `a` this adds nothing (the all-in size's bit is set too); with one that has none it
    /// keeps a bet that is all in for some members apart from the same bet with chips behind
    /// (review finding 14 of #242). Menus have at most a few sizes, so bit 63 is free.
    pub const ALL_IN: u64 = 1 << 63;
}

/// The labels of the actions `menus` offers at `state`, appended to `out` in the order
/// [`TableMenus::actions`] gives the actions (one label per action).
///
/// Part 2 implements it (beside `menu::offer`, which it must agree with action for action).
pub fn action_labels(menus: &TableMenus, state: &State, out: &mut Vec<ActionLabel>) {
    let _ = (menus, state, out);
    todo!("INTERFACES.md part 2 (E4a): action labels")
}

/// One storage group's shape, which every member shares: the seat to act, the street and the
/// number of actions; and its first member (lowest node id) and how many members it has.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct GroupShape {
    pub player: u8,
    pub street: Street,
    pub actions: u16,
    pub first: u32,
    pub members: u32,
}

/// Why a [`GroupMap`] could not be made.
#[derive(Clone, Debug, PartialEq, Eq)]
pub enum ShareError {
    /// [`ShareSpec::validate`] refused the bands.
    Bands,
    /// [`crate::Limp::Merged`]'s tree is a graph: it is not shared by band.
    Merged,
    /// An assignment of another length than the tree's decision points.
    Length { nodes: usize, assigned: usize },
    /// Group ids that are not `0..groups` with every group used.
    Numbering { group: u32 },
    /// Two members of one group that differ in seat, street or number of actions.
    Shape { group: u32, node: u32, first: u32 },
    /// More groups than a `u32` numbers.
    TooMany,
    /// The part that builds shared maps (INTERFACES.md part 2) is not merged yet.
    NotBuilt,
}

impl fmt::Display for ShareError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            ShareError::Bands => write!(
                f,
                "share: the band edges must be 1 to 254 positive numbers, strictly increasing"
            ),
            ShareError::Merged => write!(
                f,
                "share: a tree with merged limp lines (limp \"merged\") is not shared by band"
            ),
            ShareError::Length { nodes, assigned } => write!(
                f,
                "share: {assigned} groups assigned for a tree of {nodes} decision points"
            ),
            ShareError::Numbering { group } => {
                write!(f, "share: group ids must be 0..groups, each used ({group})")
            }
            ShareError::Shape { group, node, first } => write!(
                f,
                "share: decision point {node} differs in seat, street or actions from {first}, \
                 the first member of group {group}"
            ),
            ShareError::TooMany => write!(f, "share: more than 2^32 - 1 groups"),
            ShareError::NotBuilt => write!(
                f,
                "share: shared postflop storage is not built yet (INTERFACES.md part 2)"
            ),
        }
    }
}

impl std::error::Error for ShareError {}

/// Each decision point's storage group (see the module documentation).
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct GroupMap {
    /// The group of each decision point, in node order (shared with a strategy file's layout,
    /// so play holds it once).
    group_of: Arc<[u32]>,
    shapes: Vec<GroupShape>,
    /// The bands the map was built with; `None` for an assignment.
    spec: Option<ShareSpec>,
    /// Flop-start classes met (built maps only).
    classes: usize,
    fingerprint: u64,
}

impl GroupMap {
    /// Shares the postflop decision points of `tree`, the tree `menus` makes from `root`, by
    /// `spec` (part 2). Groups are numbered in the order of their first member's node id.
    /// Refused for [`crate::Limp::Merged`].
    pub fn build(
        tree: &TableTree,
        root: &State,
        menus: &TableMenus,
        spec: &ShareSpec,
    ) -> Result<GroupMap, ShareError> {
        spec.validate()?;
        if menus.merges_limp_lines() {
            return Err(ShareError::Merged);
        }
        let _ = (tree, root);
        Err(ShareError::NotBuilt)
    }

    /// Every decision point its own group, numbered as the nodes: the unshared game.
    pub fn identity(tree: &TableTree) -> GroupMap {
        GroupMap::from_assignment(tree, (0..tree.len() as u32).collect())
            .expect("every node its own group")
    }

    /// The groups `group_of` assigns, one per decision point of `tree` in node order. Any
    /// numbering of `0..groups` with every group used is taken (the equivalence tests permute
    /// it); members must agree in seat, street and number of actions.
    pub fn from_assignment(tree: &TableTree, group_of: Vec<u32>) -> Result<GroupMap, ShareError> {
        if group_of.len() != tree.len() {
            return Err(ShareError::Length {
                nodes: tree.len(),
                assigned: group_of.len(),
            });
        }
        let groups = match group_of.iter().max() {
            None => 0,
            Some(&m) if m == u32::MAX => return Err(ShareError::TooMany),
            Some(&m) => m as usize + 1,
        };
        let mut shapes: Vec<Option<GroupShape>> = vec![None; groups];
        for (node, &g) in group_of.iter().enumerate() {
            let n = tree.node(node as u32);
            let shape = &mut shapes[g as usize];
            match shape {
                None => {
                    *shape = Some(GroupShape {
                        player: n.player,
                        street: n.street,
                        actions: n.num_actions() as u16,
                        first: node as u32,
                        members: 1,
                    })
                }
                Some(s) => {
                    if s.player != n.player
                        || s.street != n.street
                        || s.actions as usize != n.num_actions()
                    {
                        return Err(ShareError::Shape {
                            group: g,
                            node: node as u32,
                            first: s.first,
                        });
                    }
                    s.members += 1;
                }
            }
        }
        let shapes = shapes
            .into_iter()
            .enumerate()
            .map(|(g, s)| s.ok_or(ShareError::Numbering { group: g as u32 }))
            .collect::<Result<Vec<_>, _>>()?;
        let fingerprint = fingerprint(&group_of, groups);
        Ok(GroupMap {
            group_of: group_of.into(),
            shapes,
            spec: None,
            classes: 0,
            fingerprint,
        })
    }

    /// Groups.
    pub fn len(&self) -> usize {
        self.shapes.len()
    }

    pub fn is_empty(&self) -> bool {
        self.shapes.is_empty()
    }

    /// Decision points of the tree the map is for.
    pub fn nodes(&self) -> usize {
        self.group_of.len()
    }

    /// The group of decision point `node`.
    #[inline]
    pub fn group_of(&self, node: u32) -> u32 {
        self.group_of[node as usize]
    }

    /// Every decision point's group, in node order.
    pub fn assignment(&self) -> &[u32] {
        &self.group_of
    }

    /// [`GroupMap::assignment`], shared rather than copied (a layout over the map holds the
    /// same array).
    pub fn assignment_shared(&self) -> Arc<[u32]> {
        Arc::clone(&self.group_of)
    }

    /// Checks the map is one for `tree`: a group per decision point, and every member of the
    /// shape of its group (seat, street, number of actions). [`GroupMap::from_assignment`]
    /// and [`GroupMap::build`] make maps that pass for their own tree; this is for a map handed
    /// to another game ([`crate::TableGame::with_group_map`]).
    pub fn check(&self, tree: &TableTree) -> Result<(), ShareError> {
        if self.group_of.len() != tree.len() {
            return Err(ShareError::Length {
                nodes: tree.len(),
                assigned: self.group_of.len(),
            });
        }
        for (node, &g) in self.group_of.iter().enumerate() {
            let n = tree.node(node as u32);
            let s = self.shapes[g as usize];
            if s.player != n.player || s.street != n.street || s.actions as usize != n.num_actions()
            {
                return Err(ShareError::Shape {
                    group: g,
                    node: node as u32,
                    first: s.first,
                });
            }
        }
        Ok(())
    }

    /// Group `group`'s shape.
    #[inline]
    pub fn shape(&self, group: u32) -> GroupShape {
        self.shapes[group as usize]
    }

    /// Whether every decision point is its own group numbered as the nodes.
    pub fn is_identity(&self) -> bool {
        self.group_of
            .iter()
            .enumerate()
            .all(|(i, &g)| g as usize == i)
    }

    /// The bands a built map shares by; `None` for an assignment.
    pub fn spec(&self) -> Option<&ShareSpec> {
        self.spec.as_ref()
    }

    /// Flop-start classes a built map met (0 for an assignment).
    pub fn classes(&self) -> usize {
        self.classes
    }

    /// A number that changes with any node's group and the group count: strategy files and
    /// checkpoints record it, so a shared file is never read with another sharing.
    pub fn fingerprint(&self) -> u64 {
        self.fingerprint
    }

    /// Decision points and actions by street, counted over groups: the shared game's size for
    /// [`TreeSize::info_sets`] and [`TreeSize::regrets`] (the other fields are 0).
    pub fn size(&self) -> TreeSize {
        let mut size = TreeSize::default();
        for s in &self.shapes {
            let street = s.street.index();
            size.decisions[street] += 1;
            size.actions[street] += s.actions as u128;
            size.max_actions = size.max_actions.max(s.actions as usize);
        }
        size
    }
}

/// FNV-style mixing (as `cfr::DenseLayout::fingerprint`) of the group count and every node's
/// group.
fn fingerprint(group_of: &[u32], groups: usize) -> u64 {
    let mut h = 0xcbf2_9ce4_8422_2325u64;
    let mut word = |w: u64| {
        h = (h ^ w).wrapping_mul(0x9E37_79B9_7F4A_7C15);
        h ^= h >> 29;
    };
    word(group_of.len() as u64);
    word(groups as u64);
    for pair in group_of.chunks(2) {
        word(pair[0] as u64 | (pair.get(1).copied().unwrap_or(u32::MAX) as u64) << 32);
    }
    h
}

/// Seats in a hand of `MAX_PLAYERS` at most: a [`ShareClass::in_hand`] mask fits a `u8`.
const _: () = assert!(MAX_PLAYERS <= 8);

#[cfg(test)]
mod tests {
    use super::*;
    use crate::table::table_root;
    use crate::table_game::TableTree;

    fn six_test() -> (State, TableMenus, TableTree) {
        let root = table_root(3, 12).unwrap();
        let menus = TableMenus::by_name("six-test").unwrap();
        let tree = TableTree::build(&root, &menus);
        (root, menus, tree)
    }

    #[test]
    fn bands_count_the_edges_below_the_ratio() {
        let spec = ShareSpec::spr13();
        spec.validate().unwrap();
        assert_eq!(spec.bands(), 13);
        assert!(ShareSpec {
            band_halves: vec![]
        }
        .validate()
        .is_err());
        assert!(ShareSpec {
            band_halves: vec![2, 2]
        }
        .validate()
        .is_err());
        // Heads-up after a 2.5bb open called by the big blind, 100bb: 97.5 behind over a pot
        // of 5.5 (the small blind's 0.5 dead) is 17.7, band 10 (above 16, below 22).
        let mut s = table_root(6, 100).unwrap();
        use nlhe::Action::*;
        for a in [Fold, Fold, Fold, RaiseTo(250), Fold, Call] {
            s.apply(a).unwrap();
        }
        assert_eq!(s.street(), Street::Flop);
        assert_eq!(spec.band(&s), 10);
        assert_eq!(ShareSpec::spr6().band(&s), 5);
    }

    #[test]
    fn an_assignment_keeps_its_shapes() {
        let (_, _, tree) = six_test();
        let id = GroupMap::identity(&tree);
        assert!(id.is_identity());
        assert_eq!(id.len(), tree.len());
        assert_eq!(id.size().decision_points(), tree.len() as u128);
        // Reversed: still every node its own group, another numbering and fingerprint.
        let n = tree.len() as u32;
        let rev = GroupMap::from_assignment(&tree, (0..n).map(|i| n - 1 - i).collect()).unwrap();
        assert!(!rev.is_identity());
        assert_eq!(rev.group_of(0), n - 1);
        assert_eq!(rev.shape(n - 1).first, 0);
        assert_ne!(rev.fingerprint(), id.fingerprint());
        // Two nodes of different shapes in one group are refused, and so are gaps.
        let mut bad: Vec<u32> = (0..n).collect();
        bad[1] = 0;
        assert!(matches!(
            GroupMap::from_assignment(&tree, bad),
            Err(ShareError::Shape { .. }) | Err(ShareError::Numbering { .. })
        ));
        let mut gap: Vec<u32> = (0..n).collect();
        gap[0] = n;
        assert!(matches!(
            GroupMap::from_assignment(&tree, gap),
            Err(ShareError::Numbering { group: 0 })
        ));
    }

    #[test]
    fn merged_trees_are_refused() {
        let (root, menus, tree) = six_test();
        let mut merged = menus.clone();
        merged.limp = crate::table::Limp::Merged;
        assert_eq!(
            GroupMap::build(&tree, &root, &merged, &ShareSpec::spr13()),
            Err(ShareError::Merged)
        );
    }
}
