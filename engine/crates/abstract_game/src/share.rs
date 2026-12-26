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

use std::collections::{HashMap, HashSet};
use std::fmt;
use std::hash::{BuildHasherDefault, Hasher};
use std::sync::Arc;

use nlhe::{Action, State, Street, MAX_PLAYERS};

use crate::menu::{offer_labelled, raises_this_street};
use crate::size::TreeSize;
use crate::table::{in_hand, TableMenus};
use crate::table_game::{TableNext, TableTree};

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
/// [`TableMenus::actions`] gives the actions (one label per action; nothing once the hand
/// is over). The labels come from the same walk over the sizes as the actions
/// (`menu::offer_labelled`), so they agree action for action.
///
/// Panics on a list of 64 sizes or more (bit 63 is [`ActionLabel::ALL_IN`]).
pub fn action_labels(menus: &TableMenus, state: &State, out: &mut Vec<ActionLabel>) {
    let mut actions = Vec::new();
    let start = out.len();
    labelled_actions(menus, state, &mut actions, out);
    debug_assert_eq!(
        {
            let mut offered = Vec::new();
            menus.actions(state, &mut offered);
            offered
        },
        actions,
        "the labelled actions are the menu's"
    );
    debug_assert_eq!(out.len() - start, actions.len());
}

/// [`TableMenus::actions`]'s actions at `state`, appended to `actions`, and their labels,
/// appended to `labels`. The list in force and whether the call is offered are chosen as
/// `TableMenus::actions` chooses them (the seat's opens for a first raise before the flop,
/// else the street's list for the raises so far and the players in; before the flop with no
/// raise, the call only where the menu's limp rule allows it). [`GroupMap::build`] checks
/// the actions against its tree at every decision point, so a difference cannot pass
/// unseen.
fn labelled_actions(
    menus: &TableMenus,
    state: &State,
    actions: &mut Vec<Action>,
    labels: &mut Vec<ActionLabel>,
) {
    let Some(seat) = state.current_player() else {
        return;
    };
    let street = state.street();
    let raises = raises_this_street(state);
    let sizes = match &menus.opens[seat] {
        Some(opens) if street == Street::Preflop && raises == 0 => opens.as_slice(),
        _ => menus.sizes(street, raises, in_hand(state)),
    };
    let unopened = street == Street::Preflop && raises == 0;
    let may_limp = unopened && menus.limp.allows(state, seat);
    offer_labelled(state, sizes, !unopened || may_limp, actions, labels);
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
    /// Lines with different last raisers meet at one decision point of the tree, and the groups
    /// must keep them apart: a tree of [`crate::Limp::Merged`] made for a game that shares
    /// nothing. [`TableTree::build_for_sharing`] makes the right one.
    Merged,
    /// An assignment of another length than the tree's decision points.
    Length { nodes: usize, assigned: usize },
    /// Group ids that are not `0..groups` with every group used.
    Numbering { group: u32 },
    /// Two members of one group that differ in seat, street or number of actions.
    Shape { group: u32, node: u32, first: u32 },
    /// More groups than a `u32` numbers.
    TooMany,
    /// Returned by [`GroupMap::build`] until it was built (INTERFACES.md part 2); nothing
    /// returns it now. It stays because part 0's types are frozen (INTERFACES.md, rule 2).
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
                "share: lines with different last raisers meet in this tree (limp \"merged\"): it \
                 must be built for sharing"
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
    /// `spec` (INTERFACES.md part 2, the rule):
    ///
    /// 1. A decision point before the flop is a group of one.
    /// 2. A line's first decision point after the preflop betting closes has the class
    ///    ([`ShareClass`]) of its state: the seats not folded, the seat of the last raise
    ///    before the flop ([`NO_RAISER`] for none) and [`ShareSpec::band`]. Its key is the
    ///    class, its seat, its street and its labels ([`action_labels`]).
    /// 3. Every later decision point's key is its parent's group (the previous decision point
    ///    on the line, whatever the street), the label of the action taken there, its seat,
    ///    its street and its labels.
    /// 4. Equal keys are one group and different keys different groups, so members agree in
    ///    seat, street and actions by construction. Groups are numbered in the order of their
    ///    first member's node id; [`GroupMap::classes`] counts the classes met.
    ///
    /// With [`crate::Limp::Merged`] the tree is a graph: lines meet at the flop. Every line that
    /// reaches a flop start is checked to have the same key there, so `tree` must be
    /// [`TableTree::build_for_sharing`]'s; one where lines of different last raisers meet is
    /// refused ([`ShareError::Merged`]).
    ///
    /// The walk replays every line up to where it meets an earlier one, from `root`, and checks
    /// each decision point's seat, street and actions against `tree`, so a tree that `menus`
    /// does not make from `root` panics rather than sharing wrongly.
    pub fn build(
        tree: &TableTree,
        root: &State,
        menus: &TableMenus,
        spec: &ShareSpec,
    ) -> Result<GroupMap, ShareError> {
        spec.validate()?;
        let mut builder = Builder {
            group_of: Vec::with_capacity(tree.len()),
            shapes: Vec::new(),
            label_ids: HashMap::default(),
            roots: HashMap::default(),
            children: HashMap::default(),
            classes: HashSet::default(),
        };
        if !tree.is_empty() {
            builder.walk(tree, root, menus, spec)?;
        }
        assert_eq!(
            builder.group_of.len(),
            tree.len(),
            "every decision point once"
        );
        let Builder {
            group_of,
            shapes,
            label_ids,
            roots,
            children,
            classes,
        } = builder;
        let classes = classes.len();
        // The keys go before the assignment is copied into its `Arc` (design B's maps are
        // hundreds of megabytes).
        drop((label_ids, roots, children));
        let fingerprint = fingerprint(&group_of, shapes.len());
        Ok(GroupMap {
            group_of: group_of.into(),
            shapes,
            spec: Some(spec.clone()),
            classes,
            fingerprint,
        })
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

/// The key of a line's first decision point after the flop (rule 2): its class, its seat, its
/// street (an index) and its labels (an id from [`Builder::label_ids`]).
type RootKey = (ShareClass, u8, u8, u32);

/// The key of a later decision point (rule 3): its parent's group, its seat, its street, its
/// labels, and in place of the label of the action taken at the parent, that action's index
/// there. The two say the same: the parent's members share its labels (they are in its key),
/// and a decision point's labels are distinct (fold, check and call are themselves, and two
/// raises have different amounts, so disjoint size bits), so the index of a label is the
/// same at every member and two labels have two indices. The index is smaller to hold.
#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash)]
struct ChildKey {
    parent: u32,
    labels: u32,
    edge: u16,
    seat: u8,
    street: u8,
}

/// A decision point still to visit in [`Builder::walk`].
struct Visit {
    node: u32,
    state: State,
    /// The parent's group and the index of the action taken there, when the parent is after
    /// the flop; `None` before the flop and at a line's first decision point after it.
    parent: Option<(u32, u16)>,
    /// The seat that raised last before the flop ([`NO_RAISER`] for none).
    raiser: u8,
}

/// [`GroupMap::build`]'s working state.
struct Builder {
    group_of: Vec<u32>,
    shapes: Vec<GroupShape>,
    /// An id for each distinct list of labels met after the flop.
    label_ids: HashMap<Vec<ActionLabel>, u32, Mix>,
    roots: HashMap<RootKey, u32, Mix>,
    children: HashMap<ChildKey, u32, Mix>,
    classes: HashSet<ShareClass, Mix>,
}

impl Builder {
    /// Walks every line of `tree` from `root` depth first, children in action order, which is
    /// the order [`TableTree`] numbers its decision points in, so each is visited in node
    /// order and a group's first member is met first. A line that meets an earlier one ends
    /// there: its key must be the earlier one's, and what follows is the same for both.
    fn walk(
        &mut self,
        tree: &TableTree,
        root: &State,
        menus: &TableMenus,
        spec: &ShareSpec,
    ) -> Result<(), ShareError> {
        let mut actions = Vec::new();
        let mut labels = Vec::new();
        let mut stack = vec![Visit {
            node: 0,
            state: root.clone(),
            parent: None,
            raiser: NO_RAISER,
        }];
        while let Some(visit) = stack.pop() {
            let id = visit.node;
            let met = (id as usize) < self.group_of.len();
            assert!(
                met || id as usize == self.group_of.len(),
                "decision points are numbered depth first"
            );
            let node = *tree.node(id);
            actions.clear();
            labels.clear();
            labelled_actions(menus, &visit.state, &mut actions, &mut labels);
            assert!(
                visit.state.current_player() == Some(node.player as usize)
                    && visit.state.street() == node.street
                    && tree.actions(id).eq(actions.iter().copied()),
                "decision point {id}: the tree is not the one these menus make from this root"
            );
            let postflop = node.street != Street::Preflop;
            if met {
                assert!(
                    postflop && visit.parent.is_none(),
                    "decision point {id}: lines meet at the flop's first decision only"
                );
                if self.postflop_group(&visit, &labels, spec) != self.group_of[id as usize] {
                    return Err(ShareError::Merged);
                }
                continue;
            }
            let group = if postflop {
                self.postflop_group(&visit, &labels, spec)
            } else {
                self.fresh_group()
            };
            let shape = &mut self.shapes[group as usize];
            if shape.members == 0 {
                shape.player = node.player;
                shape.street = node.street;
                shape.actions = actions.len() as u16;
                shape.first = id;
            }
            debug_assert!(
                shape.player == node.player
                    && shape.street == node.street
                    && shape.actions as usize == actions.len(),
                "a key fixes the seat, the street and the actions"
            );
            shape.members += 1;
            self.group_of.push(group);
            // Children last first, so the first child is visited next.
            for (i, &action) in actions.iter().enumerate().rev() {
                if let TableNext::Node(next) = tree.next(id, i) {
                    let mut state = visit.state.clone();
                    state
                        .apply(action)
                        .expect("the menus only offer legal actions");
                    let raiser = if !postflop && matches!(action, Action::RaiseTo(_)) {
                        node.player
                    } else {
                        visit.raiser
                    };
                    stack.push(Visit {
                        node: next,
                        state,
                        parent: postflop.then_some((group, i as u16)),
                        raiser,
                    });
                }
            }
        }
        Ok(())
    }

    /// A new group with no members yet (its shape is set by its first member).
    fn fresh_group(&mut self) -> u32 {
        let group = self.shapes.len() as u32;
        self.shapes.push(GroupShape {
            player: 0,
            street: Street::Preflop,
            actions: 0,
            first: 0,
            members: 0,
        });
        group
    }

    /// The group of a decision point after the flop (rules 2 and 3): the group of its key,
    /// new if the key is.
    fn postflop_group(&mut self, visit: &Visit, labels: &[ActionLabel], spec: &ShareSpec) -> u32 {
        let state = &visit.state;
        let seat = state.current_player().expect("a decision") as u8;
        let street = state.street().index() as u8;
        let next_labels = self.label_ids.len() as u32;
        let labels = match self.label_ids.get(labels) {
            Some(&id) => id,
            None => {
                self.label_ids.insert(labels.to_vec(), next_labels);
                next_labels
            }
        };
        let next = self.shapes.len() as u32;
        let group = match visit.parent {
            Some((parent, edge)) => *self
                .children
                .entry(ChildKey {
                    parent,
                    labels,
                    edge,
                    seat,
                    street,
                })
                .or_insert(next),
            None => {
                let in_hand = (0..state.num_players())
                    .filter(|&s| !state.is_folded(s))
                    .fold(0u8, |mask, s| mask | 1 << s);
                let class = ShareClass {
                    in_hand,
                    last_raiser: visit.raiser,
                    band: spec.band(state),
                };
                self.classes.insert(class);
                *self
                    .roots
                    .entry((class, seat, street, labels))
                    .or_insert(next)
            }
        };
        if group == next {
            self.fresh_group();
        }
        group
    }
}

/// A hasher for [`Builder`]'s keys (small integers and short lists of labels): a
/// multiply-rotate over 64-bit words, mixed at the end. It is not keyed, which is fine for
/// keys made from our own trees, and the maps are never iterated, so the groups and their
/// numbering do not depend on it.
#[derive(Clone, Copy, Debug, Default)]
struct Mixer(u64);

type Mix = BuildHasherDefault<Mixer>;

impl Mixer {
    #[inline]
    fn word(&mut self, w: u64) {
        self.0 = (self.0.rotate_left(26) ^ w).wrapping_mul(0x9E37_79B9_7F4A_7C15);
    }
}

impl Hasher for Mixer {
    fn write(&mut self, bytes: &[u8]) {
        for chunk in bytes.chunks(8) {
            let mut word = [0u8; 8];
            word[..chunk.len()].copy_from_slice(chunk);
            self.word(u64::from_le_bytes(word));
        }
    }

    fn write_u8(&mut self, x: u8) {
        self.word(x as u64);
    }

    fn write_u16(&mut self, x: u16) {
        self.word(x as u64);
    }

    fn write_u32(&mut self, x: u32) {
        self.word(x as u64);
    }

    fn write_u64(&mut self, x: u64) {
        self.word(x);
    }

    fn write_usize(&mut self, x: usize) {
        self.word(x as u64);
    }

    fn finish(&self) -> u64 {
        // MurmurHash3's finaliser: every bit of the state reaches the high bits the table
        // uses for its control bytes and the low bits it uses for the slot.
        let mut h = self.0;
        h ^= h >> 33;
        h = h.wrapping_mul(0xff51_afd7_ed55_8ccd);
        h ^= h >> 33;
        h = h.wrapping_mul(0xc4ce_b9fe_1a85_ec53);
        h ^ h >> 33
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
    fn a_built_map_is_an_assignment_with_its_rule_s_record() {
        // six-lean at three seats: six-test opens one size and re-raises all in only, so
        // each of its classes has one flop start and nothing is shared.
        let root = table_root(3, 20).unwrap();
        let menus = TableMenus::by_name("six-lean").unwrap();
        let tree = TableTree::build(&root, &menus);
        let spec = ShareSpec::spr13();
        let built = GroupMap::build(&tree, &root, &menus, &spec).unwrap();
        assert_eq!(built.nodes(), tree.len());
        assert!(built.len() < tree.len(), "something is shared");
        assert_eq!(built.spec(), Some(&spec));
        assert!(built.classes() > 0);
        built.check(&tree).unwrap();
        // The same groups as an assignment: the same shapes and fingerprint, no rule.
        let plain = GroupMap::from_assignment(&tree, built.assignment().to_vec()).unwrap();
        assert_eq!(plain.fingerprint(), built.fingerprint());
        assert_eq!(plain.size(), built.size());
        assert_eq!((plain.spec(), plain.classes()), (None, 0));
        for g in 0..built.len() as u32 {
            assert_eq!(plain.shape(g), built.shape(g));
            let first = built.shape(g).first;
            assert_eq!(built.group_of(first), g);
            // Before the flop, groups of one.
            if built.shape(g).street == Street::Preflop {
                assert_eq!(built.shape(g).members, 1);
            }
        }
        // Numbered by first member.
        assert!((1..built.len() as u32).all(|g| built.shape(g - 1).first < built.shape(g).first));
        // Invalid bands are refused before anything is built.
        let none = ShareSpec {
            band_halves: vec![],
        };
        assert_eq!(
            GroupMap::build(&tree, &root, &menus, &none),
            Err(ShareError::Bands)
        );
    }

    #[test]
    #[should_panic(expected = "the tree is not the one these menus make")]
    fn a_tree_of_other_menus_is_refused() {
        let (root, _, tree) = six_test();
        let lean = TableMenus::by_name("six-lean").unwrap();
        let _ = GroupMap::build(&tree, &root, &lean, &ShareSpec::spr13());
    }

    #[test]
    fn a_tree_where_lines_of_two_raisers_meet_is_refused() {
        let root = table_root(4, 30).unwrap();
        let menus = TableMenus::by_name("six-mwi").unwrap();
        let spec = ShareSpec::spr13();
        let forgets = TableTree::build(&root, &menus);
        let refused = GroupMap::build(&forgets, &root, &menus, &spec);
        assert_eq!(refused, Err(ShareError::Merged));
        let right = TableTree::build_for_sharing(&root, &menus, &nlhe::Rake::NONE);
        assert!(GroupMap::build(&right, &root, &menus, &spec).is_ok());
    }
}
