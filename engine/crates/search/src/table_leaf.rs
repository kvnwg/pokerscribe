//! Leaf tables for a table blueprint's pots of two (Phase 8b, S2): the values the two-player
//! flop search at a six-max table ([`crate::street::pot_seats`]) reads at its leaves, built by
//! [`crate::leaf::build_part`] exactly as the heads-up tables are.
//!
//! The leaves are the table tree's decision points where the turn starts (or the flop, for
//! [`Start::Flop`]) with exactly two seats still in. Each has its own tables, keyed by its
//! node in the table tree, which is what `TableBlueprint::decision_point` returns there. A
//! value is the share of the pot (the folded seats' chips included) of the player out of
//! position, `(net + committed) / pot` with `net` its chips won or lost over the hand and
//! `committed` and `pot` those at the leaf, as the heads-up tables give the big blind's.
//!
//! In a [`Deal`] the player in position takes the small blind's slot and the player out of
//! position the big blind's: a table's cells are `[out of position][in position]` and a
//! lane's choices `[in position, out of position]`, as the flop search reads them
//! (`crate::solve::leaf_table`). Payoffs are the table's own (`abstract_game::winnings`):
//! the pot and any side pots paid as `nlhe` pays them.
//!
//! Each leaf's subtree (the rest of the hand from it) is copied once into a compact form: its
//! decision points with the table node, the street and which of the two acts, its actions'
//! kinds, and at each end the out-of-position player's net chips for each showdown result.
//! The subtrees of different leaves never share a node, so together they hold at most the
//! table tree's own size.
//!
//! **Merged limps** ([`abstract_game::Limp::Merged`]): the tree is a graph whose limp lines
//! meet at the flop, at one decision point per state the flop starts in (who is in and what
//! each seat has put in). The walk to the leaves visits each decision point once: every line
//! that meets at a point has its pot, its seats and their stacks, so the first line to reach a
//! start finds the leaf every line would. Each leaf, and its subtree, is then found once,
//! as a table file needs (one table a key); a tree (no merged limps) is walked as before.
//!
//! **Shared storage** (design B's E4a, part 6 of
//! `docs/research/runs/s1b/blueprint2/INTERFACES.md`): a blueprint whose decision points are
//! stored by group gets one table per group of its two-seat starts ([`LeafGame::leaf_plan`]),
//! keyed by the group and solved at a representative member, the one with the median
//! stack-to-pot ratio at the start ([`Representative::MedianSpr`]). The values are shares of
//! the pot, so every member reads its group's table at its own pot; what the members do not
//! share (their stacks behind, within one band) is the representative's error, which
//! `examples/leaf_rep.rs` measures. [`TableLeaves::every_member`] plans a table at every member
//! instead (the reference that measurement plays against). A blueprint without a group map, or
//! with the identity map, is planned as before, bit for bit.
//!
//! **Cells** ([`TableLeaves::with_cells`], [`crate::cells`]): a turn table's cells are then the
//! cell table's flop buckets of the two hands, the deal's turn and river buckets still the
//! blueprint's ([`LeafBuckets`]), and the header records the cells.

use std::io;

use std::collections::BTreeMap;

use abstract_game::{table_root, winnings, Bucketer, TableNext, PREFLOP_CLASSES};
use blueprint::TableBlueprint;
use nlhe::{Card, Chips, Rake, State, Street, MAX_PLAYERS};

use crate::cells::{Cells, CellsInfo};
use crate::leaf::{
    biased, kind, lane_bias, Deal, LeafGame, LeafGroups, LeafPlan, Representative, Start,
    MAX_EDGES, MAX_LANES,
};
use crate::preflop::CLASSES;
use crate::shares::{Board, Ends, Row, Spot};
use crate::street::pot_seats;

/// An edge's target is an index into the ends, not a decision point.
const END: u32 = 1 << 31;

/// A leaf: a decision point of the table tree where the street starts with two seats in.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct PotLeaf {
    /// The decision point in the table tree.
    pub node: u32,
    /// The two seats still in (abstract seats, the button 0): out of position, in position.
    pub seats: [usize; 2],
    /// The out-of-position seat's chips in, and the pot, at the leaf.
    pub committed: f64,
    pub pot: f64,
    /// The smaller of the two seats' chips behind at the leaf (the stack-to-pot ratio a
    /// shared group's representative is chosen by is `behind / pot`).
    pub behind: f64,
    /// The leaf's decision point in the compact subtrees.
    root: u32,
}

/// A decision point of a leaf's subtree.
#[derive(Clone, Copy, Debug)]
struct SubNode {
    /// The decision point in the table tree (where its strategy is stored).
    node: u32,
    /// Who acts: the deal's slot, 0 in position, 1 out of position.
    slot: u8,
    /// The street, as an index into a deal's buckets (0 flop, 1 turn, 2 river).
    street: u8,
    first: u32,
    len: u8,
}

#[derive(Clone, Copy, Debug)]
struct SubEdge {
    /// [`kind`] of the action.
    kind: u8,
    /// A decision point of the subtrees, or `END |` an index into the ends.
    next: u32,
}

/// The bucketer a build's deals are bucketed with ([`LeafGame::deal_bucketer`]): the
/// blueprint's, except that with cells ([`TableLeaves::with_cells`]) a hand's flop bucket is
/// its cell. A turn start's subtree has no flop decisions, so a deal's flop buckets are then
/// only its cell, and its turn and river buckets stay the blueprint's.
pub struct LeafBuckets<'a, B> {
    blueprint: &'a B,
    cells: Option<Cells>,
}

impl<B: Bucketer> Bucketer for LeafBuckets<'_, B> {
    fn num_buckets(&self, street: Street) -> u64 {
        match (&self.cells, street) {
            (Some(c), Street::Flop) => c.count() as u64,
            _ => self.blueprint.num_buckets(street),
        }
    }
    #[inline]
    fn bucket(&self, hole: [Card; 2], board: &[Card]) -> u64 {
        match &self.cells {
            Some(c) if board.len() == 3 => c.cell(hole, board),
            _ => self.blueprint.bucket(hole, board),
        }
    }
}

/// A table blueprint's pots of two as a [`LeafGame`].
pub struct TableLeaves<'a, B> {
    bp: &'a TableBlueprint<B>,
    start: Start,
    /// The deals' bucketer: the blueprint's, with the cells' flop buckets when given.
    deal: LeafBuckets<'a, B>,
    /// A table at every member of a shared blueprint's groups ([`TableLeaves::every_member`]).
    every: bool,
    /// The leaves in node order.
    leaves: Vec<PotLeaf>,
    nodes: Vec<SubNode>,
    edges: Vec<SubEdge>,
    /// The out-of-position player's net chips over the hand at each end, for each showdown
    /// result of a deal (0 the player in position wins, 1 a tie, 2 the player out of
    /// position wins).
    ends: Vec<[f64; 3]>,
    /// Leaves where the street starts with three or more seats in (no tables).
    multiway: usize,
}

impl<'a, B: Bucketer + Sync> TableLeaves<'a, B> {
    /// The leaves of `bp` at `start` (turn or flop starts) with two seats in, and their
    /// subtrees.
    pub fn new(bp: &'a TableBlueprint<B>, start: Start) -> TableLeaves<'a, B> {
        let game = bp.game();
        let root =
            table_root(game.players(), game.stack_bb()).expect("the blueprint's table is valid");
        let mut out = TableLeaves {
            bp,
            start,
            deal: LeafBuckets {
                blueprint: game.bucketer(),
                cells: None,
            },
            every: false,
            leaves: Vec::new(),
            nodes: Vec::new(),
            edges: Vec::new(),
            ends: Vec::new(),
            multiway: 0,
        };
        if !game.tree().is_empty() {
            let mut seen = vec![false; game.tree().len()];
            out.find(0, &root, &mut seen);
        }
        out.leaves.sort_by_key(|l| l.node);
        out
    }

    /// These leaves with their tables' cells taken from `cells` rather than the blueprint's
    /// flop buckets: a deal's cells are its hands' cells, its turn and river buckets the
    /// blueprint's, and the header records `cells` (part 6 of
    /// `docs/research/runs/s1b/blueprint2/INTERFACES.md`; [`crate::cells`]).
    ///
    /// Turn starts only: a flop start's cells are the 169 starting hands (a panic for flop
    /// starts, as for any other misuse of the leaves' start).
    pub fn with_cells(mut self, cells: Cells) -> TableLeaves<'a, B> {
        assert_eq!(
            self.start,
            Start::Turn,
            "cells index turn tables: a flop start's cells are the starting hands"
        );
        self.deal.cells = Some(cells);
        self
    }

    /// These leaves of a blueprint with shared storage planned with a table at every member
    /// (keyed and solved at its decision point, the groups recorded with
    /// [`crate::leaf::Representative::EveryMember`]) rather than one per group: the reference
    /// part 6's measurement of the representative's error plays against (review finding 7
    /// of #242). Part 6 of `docs/research/runs/s1b/blueprint2/INTERFACES.md`.
    ///
    /// For a blueprint without shared storage (no group map, or the identity) every member is
    /// its own group already: the plan is today's, with no `groups` in the header.
    pub fn every_member(mut self) -> TableLeaves<'a, B> {
        self.every = true;
        self
    }

    /// Whether these leaves are planned with a table at every member
    /// ([`TableLeaves::every_member`]).
    pub fn is_every_member(&self) -> bool {
        self.every
    }

    /// The cells the tables are indexed by, when they are not the blueprint's flop buckets.
    pub fn cells(&self) -> Option<&Cells> {
        self.deal.cells.as_ref()
    }

    /// The leaf at decision point `node` (a start with two seats in), if it is one.
    pub fn leaf_at(&self, node: u32) -> Option<&PotLeaf> {
        let i = self.leaves.binary_search_by_key(&node, |l| l.node).ok()?;
        Some(&self.leaves[i])
    }

    /// The leaves with tables, in node order.
    pub fn leaves(&self) -> &[PotLeaf] {
        &self.leaves
    }

    /// Leaves where the street starts with three or more seats in: they have no tables.
    pub fn multiway(&self) -> usize {
        self.multiway
    }

    /// The decision points in all the subtrees.
    pub fn subtree_nodes(&self) -> usize {
        self.nodes.len()
    }

    fn street(&self) -> Street {
        match self.start {
            Start::Turn => Street::Turn,
            Start::Flop => Street::Flop,
        }
    }

    /// Walks the betting before the leaves' street, `state` the real hand at `id`, each
    /// decision point once (`seen`: a merged tree's limp lines meet at the flop).
    fn find(&mut self, id: u32, state: &State, seen: &mut [bool]) {
        if std::mem::replace(&mut seen[id as usize], true) {
            return;
        }
        let tree = self.bp.game().tree();
        let node = *tree.node(id);
        debug_assert_eq!(state.current_player(), Some(node.player as usize));
        if node.street == self.street() {
            let n = state.num_players();
            if (0..n).filter(|&s| !state.is_folded(s)).count() != 2 {
                self.multiway += 1;
                return;
            }
            let seats = pot_seats(state);
            let root = self.grow(id, seats);
            let stacks = state.stacks();
            self.leaves.push(PotLeaf {
                node: id,
                seats,
                committed: state.committed()[seats[0]] as f64,
                pot: state.pot() as f64,
                behind: stacks[seats[0]].min(stacks[seats[1]]) as f64,
                root,
            });
            return;
        }
        assert!(
            node.street < self.street(),
            "a {:?} decision before the {:?} starts",
            node.street,
            self.street()
        );
        let actions: Vec<_> = tree.actions(id).collect();
        for (i, action) in actions.into_iter().enumerate() {
            if let TableNext::Node(next) = tree.next(id, i) {
                let mut s = state.clone();
                s.apply(action).expect("the tree holds legal lines");
                self.find(next, &s, seen);
            }
        }
    }

    /// Copies the subtree under `id`, a pot between `seats`, and returns its decision point.
    fn grow(&mut self, id: u32, seats: [usize; 2]) -> u32 {
        let tree = self.bp.game().tree();
        let node = *tree.node(id);
        let k = node.num_actions();
        assert!(k <= MAX_EDGES, "too many actions at a decision point");
        let player = node.player as usize;
        assert!(seats.contains(&player), "a pot of two, seat {player} acts");
        let local = self.nodes.len() as u32;
        assert!(local < END, "too many decision points");
        let first = self.edges.len() as u32;
        self.nodes.push(SubNode {
            node: id,
            slot: u8::from(player == seats[0]),
            street: match node.street {
                Street::Flop => 0,
                Street::Turn => 1,
                Street::River => 2,
                s => panic!("a leaf's subtree has no {s:?} decisions"),
            },
            first,
            len: k as u8,
        });
        let actions: Vec<_> = tree.actions(id).collect();
        self.edges.extend(actions.iter().map(|&a| SubEdge {
            kind: kind(a) as u8,
            next: 0,
        }));
        for i in 0..k {
            let next = match tree.next(id, i) {
                TableNext::Node(c) => self.grow(c, seats),
                TableNext::End(e) => {
                    let n = self.bp.game().players();
                    let ending = &tree.endings()[e as usize];
                    let pair = (1u8 << seats[0]) | (1u8 << seats[1]);
                    assert_eq!(ending.contenders & !pair, 0, "a pot of two ends with two");
                    let [oop, ip] = seats;
                    let mut net = [0.0; 3];
                    for (result, v) in net.iter_mut().enumerate() {
                        let mut ranks = [0u32; MAX_PLAYERS];
                        (ranks[ip], ranks[oop]) = match result {
                            0 => (2, 1),
                            1 => (1, 1),
                            _ => (1, 2),
                        };
                        let won: [Chips; MAX_PLAYERS] = winnings(ending, n, &ranks);
                        *v = won[oop] as f64 - ending.committed[oop] as f64;
                    }
                    self.ends.push(net);
                    END | (self.ends.len() - 1) as u32
                }
            };
            self.edges[first as usize + i].next = next;
        }
        local
    }

    fn leaf(&self, node: u32) -> &PotLeaf {
        let i = self
            .leaves
            .binary_search_by_key(&node, |l| l.node)
            .unwrap_or_else(|_| panic!("node {node} is not a leaf of a pot of two"));
        &self.leaves[i]
    }

    pub(crate) fn blueprint_bucketer(&self) -> &B {
        self.deal.blueprint
    }

    /// Every end of the betting from the leaf `node` on one board, with both players' chances to come there with each of their hands
    /// ([`crate::shares`]), and what the first player takes home in pots of the leaf.
    pub(crate) fn ends_on(&self, node: u32, board: &Board, out: &mut Ends) {
        let all = [0, 1].map(|p: usize| board.ways[p].map(|w| if w > 0.0 { 1.0 } else { 0.0 }));
        let leaf = self.leaf(node);
        self.ends_from(leaf.root, board, &all, out);
        for x in out.lost.iter_mut().chain(&mut out.won) {
            *x = ((f64::from(*x) + leaf.committed) / leaf.pot) as f32;
        }
    }

    fn ends_from(&self, local: u32, board: &Board, come: &[Row; 2], out: &mut Ends) {
        let n = self.nodes[local as usize];
        let (k, slot) = (n.len as usize, n.slot as usize);
        let buckets = &board.buckets[n.street as usize][slot];
        let mut chances = [[0f32; CLASSES]; MAX_EDGES];
        let (mut probs, mut any) = ([0f64; MAX_EDGES], [false; MAX_EDGES]);
        for class in (0..CLASSES).filter(|&c| come[slot][c] > 0.0) {
            self.bp.strategy_into(n.node, buckets[class], &mut probs[..k]);
            for (a, &p) in probs[..k].iter().enumerate().filter(|x| *x.1 > 0.0) {
                chances[a][class] = come[slot][class] * p as f32;
                any[a] = true;
            }
        }
        let edges = &self.edges[n.first as usize..n.first as usize + k];
        let from = out.lost.len();
        for (a, e) in edges.iter().enumerate().filter(|x| any[x.0] && x.1.next & END != 0) {
            let [lost, _, won] = self.ends[(e.next & !END) as usize];
            out.chances.push(chances[a]);
            out.lost.push(lost as f32);
            out.won.push(won as f32);
        }
        if out.lost.len() > from {
            out.spots.push(Spot { first_acts: slot == 1, other: come[1 - slot], moves: from..out.lost.len() });
        }
        for (a, e) in edges.iter().enumerate().filter(|x| any[x.0] && x.1.next & END == 0) {
            let mut next = *come;
            next[slot] = chances[a];
            self.ends_from(e.next, board, &next, out);
        }
    }

    /// The out-of-position player's net chips over the hand, in each lane, from the subtree
    /// decision point `local` (as the heads-up walker, `crate::leaf`).
    fn walk_from(&self, local: u32, d: &Deal, lanes: usize, out: &mut [f64; MAX_LANES]) {
        let n = self.nodes[local as usize];
        let k = n.len as usize;
        let slot = n.slot as usize;
        let edges = &self.edges[n.first as usize..n.first as usize + k];
        let mut probs = [0f64; MAX_EDGES];
        self.bp
            .strategy_into(n.node, d.buckets[n.street as usize][slot], &mut probs[..k]);
        let mut kinds = [0usize; MAX_EDGES];
        for (k, e) in kinds.iter_mut().zip(edges) {
            *k = e.kind as usize;
        }
        let mut child = [[0f64; MAX_LANES]; MAX_EDGES];
        for (a, e) in edges.iter().enumerate() {
            if probs[a] == 0.0 {
                continue; // no lane ever takes it
            }
            if e.next & END != 0 {
                child[a] = [self.ends[(e.next & !END) as usize][d.result]; MAX_LANES];
            } else {
                self.walk_from(e.next, d, lanes, &mut child[a]);
            }
        }
        let mut biased_probs = [[0f64; MAX_EDGES]; 3];
        for (f, b) in biased_probs.iter_mut().enumerate() {
            biased(&probs[..k], &kinds[..k], f, &mut b[..k]);
        }
        for (lane, o) in out[..lanes].iter_mut().enumerate() {
            let w = match lane_bias(lanes, lane, slot) {
                Some(f) => &biased_probs[f][..k],
                None => &probs[..k],
            };
            *o = (0..k).map(|a| w[a] * child[a][lane]).sum();
        }
    }
}

/// The leaves grouped by `group_of`, in increasing group order, each group's members sorted
/// by stack-to-pot ratio at the start (`behind / pot`) and then by node id.
fn by_group<'l>(
    leaves: &'l [PotLeaf],
    group_of: impl Fn(u32) -> u32,
) -> BTreeMap<u32, Vec<&'l PotLeaf>> {
    let mut groups: BTreeMap<u32, Vec<&PotLeaf>> = BTreeMap::new();
    for l in leaves {
        groups.entry(group_of(l.node)).or_default().push(l);
    }
    for members in groups.values_mut() {
        members.sort_by(|a, b| {
            (a.behind / a.pot)
                .total_cmp(&(b.behind / b.pot))
                .then(a.node.cmp(&b.node))
        });
    }
    groups
}

impl<B: Bucketer + Sync> TableLeaves<'_, B> {
    /// Each group's two-seat starts, as [`LeafGame::leaf_plan`] orders them: groups
    /// increasing, a group's members by stack-to-pot ratio and then node id (the
    /// representative is the one at `(len - 1) / 2`). `None` for a blueprint without shared
    /// storage (no group map, or the identity).
    pub fn groups(&self) -> Option<BTreeMap<u32, Vec<&PotLeaf>>> {
        let map = self.bp.game().group_map().filter(|m| !m.is_identity())?;
        Some(by_group(&self.leaves, |n| map.group_of(n)))
    }
}

impl<'a, B: Bucketer + Sync> LeafGame for TableLeaves<'a, B> {
    /// The blueprint's bucketer, with the cells' flop buckets when there are cells.
    type Bucketer = LeafBuckets<'a, B>;
    /// Nothing: a table's pots of two are built without a rake only.
    type Payoffs = ();

    fn deal_bucketer(&self) -> &LeafBuckets<'a, B> {
        &self.deal
    }

    fn leaf_nodes(&self, start: Start) -> Vec<u32> {
        assert_eq!(
            start, self.start,
            "the leaves were found for {:?}",
            self.start
        );
        self.leaves.iter().map(|l| l.node).collect()
    }

    fn leaf_cells(&self, start: Start) -> usize {
        assert_eq!(
            start, self.start,
            "the leaves were found for {:?}",
            self.start
        );
        match start {
            Start::Turn => self.deal.num_buckets(Street::Flop) as usize,
            Start::Flop => PREFLOP_CLASSES,
        }
    }

    /// A blueprint with shared storage: a table per group of the two-seat starts (groups
    /// increasing), solved at its member with the median stack-to-pot ratio
    /// ([`Representative::MedianSpr`]); with [`TableLeaves::every_member`], a table at every
    /// start, keyed by its decision point ([`Representative::EveryMember`]). Either way the
    /// header records the map's fingerprint. Without shared storage: today's plan.
    fn leaf_plan(&self, start: Start) -> LeafPlan {
        let nodes = self.leaf_nodes(start);
        let shared = self.bp.game().group_map().filter(|m| !m.is_identity());
        let Some(map) = shared else {
            return LeafPlan {
                keys: nodes.clone(),
                solve_at: nodes,
                groups: None,
            };
        };
        if self.every {
            return LeafPlan {
                keys: nodes.clone(),
                solve_at: nodes.clone(),
                groups: Some(LeafGroups {
                    fingerprint: map.fingerprint(),
                    representative: Representative::EveryMember,
                    representatives: nodes,
                }),
            };
        }
        let groups = by_group(&self.leaves, |n| map.group_of(n));
        let keys: Vec<u32> = groups.keys().copied().collect();
        let solve_at: Vec<u32> = groups.values().map(|m| m[(m.len() - 1) / 2].node).collect();
        LeafPlan {
            keys,
            solve_at: solve_at.clone(),
            groups: Some(LeafGroups {
                fingerprint: map.fingerprint(),
                representative: Representative::MedianSpr,
                representatives: solve_at,
            }),
        }
    }

    fn leaf_cells_info(&self) -> Option<CellsInfo> {
        self.deal.cells.as_ref().map(|c| c.info().clone())
    }

    fn committed_and_pot(&self, node: u32) -> (f64, f64) {
        let l = self.leaf(node);
        (l.committed, l.pot)
    }

    fn big_blind(&self) -> Chips {
        // A table game's blinds are 50 and 100 chips.
        100
    }

    /// The six-max blueprint's game has no rake yet (Phase 10's rake is heads-up): a build
    /// at a rake, or from a blueprint trained at one, is refused.
    fn payoffs(&self, rake: &Rake) -> io::Result<()> {
        if !rake.is_none() || !self.bp.game().rules().rake.is_none() {
            return Err(io::Error::new(
                io::ErrorKind::InvalidInput,
                "a table blueprint's pots of two have no raked tables yet",
            ));
        }
        Ok(())
    }

    fn walk<const RAKED: bool>(
        &self,
        _payoffs: &(),
        node: u32,
        d: &Deal,
        lanes: usize,
        out: &mut [f64; MAX_LANES],
        _rake: &mut [f64; MAX_LANES],
    ) {
        assert!(!RAKED, "a table's pots of two are built without a rake");
        self.walk_from(self.leaf(node).root, d, lanes, out)
    }
}
