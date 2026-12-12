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

use std::io;

use abstract_game::{table_root, winnings, Bucketer, TableNext, PREFLOP_CLASSES};
use blueprint::TableBlueprint;
use nlhe::{Chips, Rake, State, Street, MAX_PLAYERS};

use crate::leaf::{biased, kind, lane_bias, Deal, LeafGame, Start, MAX_EDGES, MAX_LANES};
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

/// A table blueprint's pots of two as a [`LeafGame`].
pub struct TableLeaves<'a, B> {
    bp: &'a TableBlueprint<B>,
    start: Start,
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
            leaves: Vec::new(),
            nodes: Vec::new(),
            edges: Vec::new(),
            ends: Vec::new(),
            multiway: 0,
        };
        if !game.tree().is_empty() {
            out.find(0, &root);
        }
        out.leaves.sort_by_key(|l| l.node);
        out
    }

    /// These leaves with their tables' cells taken from `cells` rather than the blueprint's
    /// flop buckets: a deal's cells are its hands' cells, its turn and river buckets the
    /// blueprint's, and the header records `cells` (part 6 of
    /// `docs/research/runs/s1b/blueprint2/INTERFACES.md`; [`crate::cells`]).
    pub fn with_cells(self, cells: crate::cells::Cells) -> TableLeaves<'a, B> {
        let _ = cells;
        todo!("INTERFACES.md part 6: leaf tables with cells")
    }

    /// These leaves of a blueprint with shared storage planned with a table at every member
    /// (keyed and solved at its decision point, the groups recorded with
    /// [`crate::leaf::Representative::EveryMember`]) rather than one per group: the reference
    /// part 6's measurement of the representative's error plays against (review finding 7
    /// of #242). Part 6 of `docs/research/runs/s1b/blueprint2/INTERFACES.md`.
    pub fn every_member(self) -> TableLeaves<'a, B> {
        todo!("INTERFACES.md part 6: tables at every member")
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

    /// Walks the betting before the leaves' street, `state` the real hand at `id`.
    fn find(&mut self, id: u32, state: &State) {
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
            self.leaves.push(PotLeaf {
                node: id,
                seats,
                committed: state.committed()[seats[0]] as f64,
                pot: state.pot() as f64,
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
                self.find(next, &s);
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

impl<B: Bucketer + Sync> LeafGame for TableLeaves<'_, B> {
    type Bucketer = B;
    /// Nothing: a table's pots of two are built without a rake only.
    type Payoffs = ();

    fn deal_bucketer(&self) -> &B {
        self.bp.game().bucketer()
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
            Start::Turn => self.bp.game().bucketer().num_buckets(Street::Flop) as usize,
            Start::Flop => PREFLOP_CLASSES,
        }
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
