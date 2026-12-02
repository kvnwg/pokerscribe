//! A multiway subgame's tree (Phase 8b, 1.4), built over real `nlhe` states from the start
//! of a betting round to the end of the hand: the menu's actions at every decision (any
//! [`Offers`], so the blueprint's menu or a search menu), the real off-menu actions where
//! they were taken, a chance node wherever a card comes, and the hand's endings.
//!
//! The betting doesn't depend on the cards, so a chance node has one child, shared by every
//! card it can deal; the cards are in the solver's state and in its information keys, not
//! in the tree. A hand that ends at a showdown before the river (everyone all in) passes
//! through a chance node for each card still to come.
//!
//! A [`DepthRule`] can stop the tree short of the end (1.2): a leaf where the next card would
//! come, or right after the round's second bet or raise. The rest of the hand is played out
//! from a leaf by rollouts (`multi::game`), each seat still able to act choosing one of four
//! continuations there.

use abstract_game::{raises_this_street, winnings, Ending, Offers};
use nlhe::{Action, Chips, State, Street, MAX_PLAYERS};

use crate::street::{legalize, order_key, Extra};

/// What a node is.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Kind {
    /// A seat picks one of the node's actions.
    Decision,
    /// The street's card is dealt.
    Chance,
    /// The hand is over.
    Terminal,
    /// The subgame stops here; the hand goes on in a rollout.
    Leaf,
}

/// Where a subgame stops short of the end of the hand (1.2).
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct DepthRule {
    /// A leaf where the next card would come with the hand still to be played (a showdown
    /// with everyone all in runs its cards out instead).
    pub next_card: bool,
    /// A leaf right after this many bets and raises in the root's round.
    pub raises: Option<usize>,
}

impl DepthRule {
    /// To the end of the hand.
    pub const END: DepthRule = DepthRule {
        next_card: false,
        raises: None,
    };

    /// The plan's rule for a multiway subgame starting on `street` with `players` in the
    /// hand: from the flop to the turn's card or right after the second raise, whichever
    /// first; from the turn with five or six players to the river's card; otherwise to the
    /// end of the hand (two-player pots use Phase 7's search, not this one).
    pub fn for_round(street: Street, players: usize) -> DepthRule {
        match street {
            Street::Flop => DepthRule {
                next_card: true,
                raises: Some(2),
            },
            Street::Turn if players >= 5 => DepthRule {
                next_card: true,
                raises: None,
            },
            _ => DepthRule::END,
        }
    }
}

/// One node, compact. Its real state is in [`MultiTree::state`].
#[derive(Clone, Copy, Debug)]
pub struct MultiNode {
    pub kind: Kind,
    /// The seat to act (decisions only).
    pub seat: u8,
    /// The street the node is on; for a chance node, the street whose card it deals.
    pub street: Street,
    /// A decision's first edge, a chance node's child, a terminal's ending, or a leaf's
    /// index.
    first: u32,
    /// A decision's number of actions.
    len: u32,
}

/// What a build reads at every node.
struct Build<'a> {
    menus: &'a dyn Offers,
    extras: &'a [Extra],
    depth: DepthRule,
    root_street: Street,
    /// The build stops once it has more decision points than this.
    cap: usize,
}

/// A decision's action and the node it leads to.
#[derive(Clone, Copy, Debug)]
struct MultiEdge {
    action: Action,
    child: u32,
}

/// The tree of a subgame. Node 0 is the root (a decision); parents come before children,
/// and a node's subtree is the nodes after it up to the next sibling (depth first).
#[derive(Clone, Debug)]
pub struct MultiTree {
    nodes: Vec<MultiNode>,
    /// Each node's parent (`u32::MAX` for the root).
    parents: Vec<u32>,
    edges: Vec<MultiEdge>,
    endings: Vec<Ending>,
    /// Each leaf's choosers: the seats in the hand there with chips, a bit per seat.
    leaves: Vec<u8>,
    states: Vec<State>,
    /// What every seat had put in at the root.
    root_committed: [Chips; MAX_PLAYERS],
    /// The seats in the hand at the root (not folded), a bit per seat.
    holders: u8,
    /// The seats that decide somewhere in the tree, a bit per seat.
    deciders: u8,
    decisions: usize,
    /// A capped build went past its cap (the tree is then incomplete and dropped).
    over: bool,
}

impl MultiTree {
    /// The tree from `start` (the start of a betting round, someone to act) to the end of
    /// the hand or the leaves of `depth`: `menus` at every decision and each of `extras` at
    /// the decision its path (the actions since `start`) reaches.
    pub fn build(
        start: &State,
        menus: &dyn Offers,
        extras: &[Extra],
        depth: DepthRule,
    ) -> MultiTree {
        MultiTree::build_capped(start, menus, extras, depth, usize::MAX)
            .expect("an uncapped build is whole")
    }

    /// [`MultiTree::build`], or `None` as soon as the tree has more than `cap` decision
    /// points (so a wide menu is never built whole just to be counted: the ladder's way).
    pub fn build_capped(
        start: &State,
        menus: &dyn Offers,
        extras: &[Extra],
        depth: DepthRule,
        cap: usize,
    ) -> Option<MultiTree> {
        assert!(
            !start.is_terminal() && start.current_player().is_some(),
            "a subgame starts at a decision"
        );
        let mut root_committed = [0; MAX_PLAYERS];
        root_committed[..start.num_players()].copy_from_slice(start.committed());
        let mut tree = MultiTree {
            nodes: Vec::new(),
            parents: Vec::new(),
            edges: Vec::new(),
            endings: Vec::new(),
            leaves: Vec::new(),
            states: Vec::new(),
            root_committed,
            holders: start.active_mask(),
            deciders: 0,
            decisions: 0,
            over: false,
        };
        let mut scratch = Vec::new();
        let known = start.street().board_len();
        let build = Build {
            menus,
            extras,
            depth,
            root_street: start.street(),
            cap,
        };
        tree.grow(
            start.clone(),
            u32::MAX,
            known,
            &mut Vec::new(),
            &build,
            &mut scratch,
        );
        (!tree.over).then_some(tree)
    }

    /// Adds the node of `state` (with `known` board cards dealt before it) and its subtree;
    /// returns its id.
    fn grow(
        &mut self,
        state: State,
        parent: u32,
        known: usize,
        path: &mut Vec<Action>,
        b: &Build<'_>,
        scratch: &mut Vec<Action>,
    ) -> u32 {
        let id = self.nodes.len() as u32;
        if self.over {
            return id;
        }
        self.parents.push(parent);
        let contenders = state.active_mask();
        let needed = if state.is_terminal() {
            if contenders.count_ones() == 1 {
                known
            } else {
                5
            }
        } else {
            state.street().board_len()
        };
        let leaf = !state.is_terminal()
            && ((needed > known && b.depth.next_card)
                || (state.street() == b.root_street
                    && b.depth
                        .raises
                        .is_some_and(|r| raises_this_street(&state) >= r)));
        if leaf {
            let mut choosers = 0u8;
            for seat in 0..state.num_players() {
                if !state.is_folded(seat) && state.stacks()[seat] > 0 {
                    choosers |= 1 << seat;
                }
            }
            let index = self.leaves.len() as u32;
            self.leaves.push(choosers);
            self.push(Kind::Leaf, 0, state.street(), index, 0, state);
            return id;
        }
        if needed > known {
            let street = if known + 1 == 4 {
                Street::Turn
            } else {
                Street::River
            };
            self.push(Kind::Chance, 0, street, 0, 0, state.clone());
            let child = self.grow(state, id, known + 1, path, b, scratch);
            self.nodes[id as usize].first = child;
            return id;
        }
        if state.is_terminal() {
            let mut committed = [0; MAX_PLAYERS];
            committed[..state.num_players()].copy_from_slice(state.committed());
            let e = self.endings.len() as u32;
            // No rake: the multiway search plays the six-max blueprint's unraked game (Phase
            // 10's rake is in the two-player search only).
            self.endings.push(Ending {
                committed,
                contenders,
                rake: 0,
            });
            self.push(Kind::Terminal, 0, state.street(), e, 0, state);
            return id;
        }
        let seat = state.current_player().expect("someone acts");
        scratch.clear();
        b.menus.offer(&state, scratch);
        let mut actions = scratch.clone();
        for e in b.extras.iter().filter(|e| e.path == *path) {
            let a = legalize(&state, e.action);
            if !actions.contains(&a) {
                actions.push(a);
            }
        }
        actions.sort_by_key(order_key);
        assert!(!actions.is_empty(), "a decision with nothing on offer");
        let first = self.edges.len() as u32;
        self.edges.extend(actions.iter().map(|&action| MultiEdge {
            action,
            child: u32::MAX,
        }));
        self.push(
            Kind::Decision,
            seat as u8,
            state.street(),
            first,
            actions.len() as u32,
            state.clone(),
        );
        self.deciders |= 1 << seat;
        self.decisions += 1;
        if self.decisions > b.cap {
            self.over = true;
            return id;
        }
        for (i, &a) in actions.iter().enumerate() {
            let mut next = state.clone();
            next.apply(a).expect("menu and extra actions are legal");
            path.push(a);
            let child = self.grow(next, id, known, path, b, scratch);
            path.pop();
            self.edges[first as usize + i].child = child;
        }
        id
    }

    fn push(&mut self, kind: Kind, seat: u8, street: Street, first: u32, len: u32, s: State) {
        self.nodes.push(MultiNode {
            kind,
            seat,
            street,
            first,
            len,
        });
        self.states.push(s);
    }

    pub fn len(&self) -> usize {
        self.nodes.len()
    }

    pub fn is_empty(&self) -> bool {
        self.nodes.is_empty()
    }

    pub fn node(&self, id: u32) -> &MultiNode {
        &self.nodes[id as usize]
    }

    /// The real state at a node (for a chance node, the state its child starts from).
    pub fn state(&self, id: u32) -> &State {
        &self.states[id as usize]
    }

    /// A decision's number of actions.
    pub fn num_actions(&self, id: u32) -> usize {
        self.nodes[id as usize].len as usize
    }

    /// A decision's action `i`.
    pub fn action(&self, id: u32, i: usize) -> Action {
        let n = &self.nodes[id as usize];
        assert!(n.kind == Kind::Decision && i < n.len as usize);
        self.edges[n.first as usize + i].action
    }

    /// A decision's actions, in order (fold, check, call, raises from small to large).
    pub fn actions(&self, id: u32) -> impl Iterator<Item = Action> + '_ {
        let n = &self.nodes[id as usize];
        let range = match n.kind {
            Kind::Decision => n.first as usize..(n.first + n.len) as usize,
            _ => 0..0,
        };
        self.edges[range].iter().map(|e| e.action)
    }

    /// Where a decision's action `i` leads.
    pub fn child(&self, id: u32, i: usize) -> u32 {
        let n = &self.nodes[id as usize];
        debug_assert!(n.kind == Kind::Decision && i < n.len as usize);
        self.edges[n.first as usize + i].child
    }

    /// The node after a chance node's card.
    pub fn chance_child(&self, id: u32) -> u32 {
        let n = &self.nodes[id as usize];
        debug_assert!(n.kind == Kind::Chance);
        n.first
    }

    /// A terminal's ending: what everyone had put in, and who had not folded.
    pub fn ending(&self, id: u32) -> &Ending {
        let n = &self.nodes[id as usize];
        debug_assert!(n.kind == Kind::Terminal);
        &self.endings[n.first as usize]
    }

    /// Every way the hand ends, in the order of the terminals.
    pub fn endings(&self) -> &[Ending] {
        &self.endings
    }

    /// A leaf's choosers: the seats in the hand there with chips left, a bit per seat.
    pub fn choosers(&self, id: u32) -> u8 {
        let n = &self.nodes[id as usize];
        debug_assert!(n.kind == Kind::Leaf);
        self.leaves[n.first as usize]
    }

    /// The number of leaves.
    pub fn leaves(&self) -> usize {
        self.leaves.len()
    }

    /// What every seat had put in at the root.
    pub fn root_committed(&self) -> &[Chips; MAX_PLAYERS] {
        &self.root_committed
    }

    /// The seats in the hand at the root, a bit per seat.
    pub fn holders(&self) -> u8 {
        self.holders
    }

    /// The seats that make a decision somewhere in the tree, a bit per seat.
    pub fn deciders(&self) -> u8 {
        self.deciders
    }

    /// Decision points (the ladder's measure, 1.4).
    pub fn decisions(&self) -> usize {
        self.decisions
    }

    pub fn num_seats(&self) -> usize {
        self.states[0].num_players()
    }

    /// What `seat` wins or loses from the root to terminal `id` when the contenders' hands
    /// rank `ranks` (higher is better; only contenders' ranks are read): the chips it takes
    /// from the pots less what it put in since the root. The seats' results add up to the
    /// pot at the root.
    pub fn payoff(&self, id: u32, ranks: &[u32; MAX_PLAYERS], seat: usize) -> f64 {
        let ending = self.ending(id);
        let won = winnings(ending, self.num_seats(), ranks);
        won[seat] as f64 - (ending.committed[seat] - self.root_committed[seat]) as f64
    }

    /// Every seat's [`MultiTree::payoff`] at once.
    pub fn payoffs(&self, id: u32, ranks: &[u32; MAX_PLAYERS]) -> [f64; MAX_PLAYERS] {
        let ending = self.ending(id);
        let n = self.num_seats();
        let won = winnings(ending, n, ranks);
        std::array::from_fn(|s| {
            if s < n {
                won[s] as f64 - (ending.committed[s] - self.root_committed[s]) as f64
            } else {
                0.0
            }
        })
    }

    /// The tree's actions from the root to node `id` (the decisions' actions; a chance
    /// node's card is not one).
    pub fn path(&self, id: u32) -> Vec<Action> {
        let mut path = Vec::new();
        let mut at = id;
        while at != 0 {
            let parent = self.parents[at as usize];
            if self.nodes[parent as usize].kind == Kind::Decision {
                let i = (0..self.num_actions(parent))
                    .find(|&i| self.child(parent, i) == at)
                    .expect("a child of its parent");
                path.push(self.action(parent, i));
            }
            at = parent;
        }
        path.reverse();
        path
    }

    /// The node the tree's own `path` (as [`MultiTree::path`] gives it) leads to, past any
    /// card dealt after its last action: every action matched exactly, no raise read as
    /// another.
    pub fn node_at(&self, path: &[Action]) -> Option<u32> {
        let mut at = 0u32;
        let past_cards = |mut at: u32| {
            while self.node(at).kind == Kind::Chance {
                at = self.chance_child(at);
            }
            at
        };
        for &a in path {
            at = past_cards(at);
            if self.node(at).kind != Kind::Decision {
                return None;
            }
            let i = self.actions(at).position(|b| b == a)?;
            at = self.child(at, i);
        }
        Some(past_cards(at))
    }

    /// The node the round's real `actions` from the root lead to, a raise read as the
    /// nearest raise in the tree within [`crate::street::tolerance`]; `Err(k)` when the
    /// `k`-th action is not in the tree.
    pub fn walk(&self, actions: &[Action]) -> Result<u32, usize> {
        let mut at = 0u32;
        for (k, &a) in actions.iter().enumerate() {
            if self.node(at).kind != Kind::Decision {
                return Err(k);
            }
            let here: Vec<Action> = self.actions(at).collect();
            match crate::street::find_action(self.state(at), &here, a) {
                Some(i) => at = self.child(at, i),
                None => return Err(k),
            }
        }
        Ok(at)
    }
}
