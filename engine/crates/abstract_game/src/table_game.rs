//! A table game of 2 to 6 players as a [`cfr::Game`] (Phase 8 sizing): the betting tree of a
//! [`TableMenus`] built once with `nlhe`, a [`Bucketer`] for the cards, and payoffs from the
//! chips each seat put in, paid as `nlhe` pays them. It exists to measure training speed and
//! memory on a real six-max game before the Phase 8 trainer is built; the heads-up
//! [`crate::AbstractGame`] is unchanged.
//!
//! Seats are as in [`crate::table`]: the button is seat 0, every seat starts with the same
//! stack. Chance deals each seat's two cards, then the flop, the turn and the river, one
//! chance node each, at the start of the hand (the board stays face down until its street).
//! An action at a decision point is the index of the edge taken.

use std::collections::HashMap;
use std::sync::Arc;

use cfr::{Action, Game, InfoKey, Node, Rng};
use nlhe::{Action as Play, Card, Chips, HandRanker, Rake, State, Street, MAX_PLAYERS};

use crate::bucket::Bucketer;
use crate::goal::{Goal, Way};
use crate::hands::BoardRows;
use crate::ranker::EvalRanker;
use crate::share::{GroupMap, GroupShape, ShareError, ShareSpec};
use crate::size::TreeSize;
use crate::table::{
    count_meeting, table_root_with_ante, Line, Meeting, MeetingKey, Offers, TableMenus, TableSize,
};

/// Flag in an edge's target: the action ends the hand.
const END: u32 = 1 << 31;
/// A hand still being played.
const NOT_OVER: u32 = u32::MAX;

/// One decision point of a table tree.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct TableNode {
    /// The seat to act.
    pub player: u8,
    pub street: Street,
    len: u16,
    first: u32,
}

impl TableNode {
    /// Actions at this decision point.
    pub fn num_actions(&self) -> usize {
        self.len as usize
    }
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
struct TableEdge {
    action: Play,
    target: u32,
}

/// Where an action leads in a [`TableTree`].
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum TableNext {
    /// Another decision point.
    Node(u32),
    /// The end of the hand: an index into [`TableTree::endings`].
    End(u32),
}

/// How a hand ends: what each seat put in, after any uncalled bet went back, who is still
/// in, and the rake. The cards then say who wins.
#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash)]
pub struct Ending {
    pub committed: [Chips; MAX_PLAYERS],
    /// Seats that have not folded, a bit per seat.
    pub contenders: u8,
    /// The chips the house takes from the pots (0 without a rake): [`nlhe::rake`].
    pub rake: Chips,
}

impl Ending {
    /// How the hand ended for `player`.
    pub fn way(&self, player: usize) -> Way {
        match (self.contenders >> player & 1, self.contenders.count_ones()) {
            (0, _) => Way::Folded,
            (_, 1) => Way::Alone,
            _ => Way::Shown,
        }
    }
}

/// What a table game adds to the bets: antes and the rake (Phase 10). The default is
/// neither, today's game.
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq, Hash)]
pub struct TableRules {
    /// Posted by every seat before the blinds, in chips (blinds are 50 and 100).
    pub ante: Chips,
    /// What the house takes from each hand, in chips.
    pub rake: Rake,
}

/// Every betting sequence of a table game, numbered depth first from the root (0).
#[derive(Clone, Debug, Default)]
pub struct TableTree {
    nodes: Vec<TableNode>,
    edges: Vec<TableEdge>,
    endings: Vec<Ending>,
}

impl TableTree {
    /// Walks every line `menus` allow from `root`.
    pub fn build(root: &State, menus: &impl Offers) -> TableTree {
        TableTree::build_raked(root, menus, &Rake::NONE)
    }

    /// [`TableTree::build`] with the house taking `rake` at every ending: the same decision
    /// points and actions, numbered the same. With [`Rake::NONE`] it is `build`.
    pub fn build_raked(root: &State, menus: &impl Offers, rake: &Rake) -> TableTree {
        TableTree::build_meeting(root, menus, rake, Meeting::of(menus, false))
    }

    /// The tree of a game that shares its storage after the flop ([`crate::GroupMap::build`]).
    /// Without [`crate::Limp::Merged`] it is [`TableTree::build_raked`]'s. With it, that tree
    /// lets limp lines meet at the flop whoever raised last, which the groups must keep apart;
    /// here all lines, limped or not, meet that reach the same state with the same last raiser.
    pub fn build_for_sharing(root: &State, menus: &impl Offers, rake: &Rake) -> TableTree {
        TableTree::build_meeting(root, menus, rake, Meeting::of(menus, true))
    }

    fn build_meeting(
        root: &State,
        menus: &impl Offers,
        rake: &Rake,
        meeting: Meeting,
    ) -> TableTree {
        let mut tree = TableTree::default();
        let mut known = HashMap::new();
        let mut met = HashMap::new();
        if !root.is_terminal() {
            let line = Line::default();
            tree.grow(root, menus, rake, &mut known, line, meeting, &mut met);
        }
        tree
    }

    /// Builds the tree below `state`. Where lines meet ([`Meeting`]), `met` holds the first
    /// decision point of each such flop start built so far, and a line reaching the same start
    /// again leads there (the tree is then a graph, numbered depth first along the first line
    /// to reach each node).
    #[allow(clippy::too_many_arguments)]
    fn grow(
        &mut self,
        state: &State,
        menus: &impl Offers,
        rake: &Rake,
        known: &mut HashMap<Ending, u32>,
        line: Line,
        meeting: Meeting,
        met: &mut HashMap<MeetingKey, u32>,
    ) -> u32 {
        let Some(player) = state.current_player() else {
            let n = state.num_players();
            let mut ending = Ending {
                committed: [0; MAX_PLAYERS],
                contenders: 0,
                rake: state.rake(rake).expect("the hand is over"),
            };
            ending.committed[..n].copy_from_slice(&state.committed()[..n]);
            for i in 0..n {
                if !state.is_folded(i) {
                    ending.contenders |= 1 << i;
                }
            }
            let id = *known.entry(ending).or_insert_with(|| {
                self.endings.push(ending);
                (self.endings.len() - 1) as u32
            });
            return END | id;
        };
        let mut actions = Vec::new();
        menus.offer(state, &mut actions);
        assert!(!actions.is_empty(), "a player to act has an action");
        assert!(self.nodes.len() < END as usize, "too many decision points");
        let id = self.nodes.len() as u32;
        let first = self.edges.len();
        self.nodes.push(TableNode {
            player: player as u8,
            street: state.street(),
            len: actions.len() as u16,
            first: u32::try_from(first).expect("more than 2^32 actions"),
        });
        self.edges.extend(
            actions
                .iter()
                .map(|&action| TableEdge { action, target: 0 }),
        );
        for (i, &action) in actions.iter().enumerate() {
            let mut next = state.clone();
            next.apply(action)
                .expect("the menus only offer legal actions");
            let next_line = line.after(state, action);
            let key = Line::meets_at(next_line, meeting, state, &next);
            self.edges[first + i].target = match key.and_then(|key| met.get(&key)) {
                Some(&there) => there,
                None => {
                    let fresh = self.grow(&next, menus, rake, known, next_line, meeting, met);
                    if let Some(key) = key {
                        met.insert(key, fresh);
                    }
                    fresh
                }
            };
        }
        id
    }

    /// Decision points.
    pub fn len(&self) -> usize {
        self.nodes.len()
    }

    pub fn is_empty(&self) -> bool {
        self.nodes.is_empty()
    }

    /// Actions over all decision points.
    pub fn num_actions(&self) -> usize {
        self.edges.len()
    }

    pub fn node(&self, id: u32) -> &TableNode {
        &self.nodes[id as usize]
    }

    /// The real actions at decision point `id`, in edge order.
    pub fn actions(&self, id: u32) -> impl Iterator<Item = Play> + '_ {
        let n = &self.nodes[id as usize];
        self.edges[n.first as usize..n.first as usize + n.len as usize]
            .iter()
            .map(|e| e.action)
    }

    /// Where action `i` at decision point `id` leads: the next decision point, or the
    /// hand's end (an index into [`TableTree::endings`]).
    pub fn next(&self, id: u32, i: usize) -> TableNext {
        let n = &self.nodes[id as usize];
        assert!(i < n.len as usize, "not an action here");
        let target = self.edges[n.first as usize + i].target;
        if target & END != 0 {
            TableNext::End(target & !END)
        } else {
            TableNext::Node(target)
        }
    }

    /// The different ways the hand can end.
    pub fn endings(&self) -> &[Ending] {
        &self.endings
    }

    /// Bytes the tree takes.
    pub fn bytes(&self) -> usize {
        self.nodes.len() * std::mem::size_of::<TableNode>()
            + self.edges.len() * std::mem::size_of::<TableEdge>()
            + self.endings.len() * std::mem::size_of::<Ending>()
    }
}

/// The chips each seat takes from the pots at the end of a hand, as `nlhe` pays them:
/// pots by contribution level, hands that can't win any pot dropped and the pots formed
/// again, each pot split between its best hands, odd chips to the first of them clockwise
/// from the button (seat 0). The ending's rake comes off the pots first, as `nlhe` takes
/// it ([`nlhe::rake`]). `ranks` matter for contenders only.
pub fn winnings(ending: &Ending, n: usize, ranks: &[u32; MAX_PLAYERS]) -> [Chips; MAX_PLAYERS] {
    let mut won = [0; MAX_PLAYERS];
    let pot: Chips = ending.committed[..n].iter().sum();
    if ending.contenders.count_ones() == 1 {
        won[ending.contenders.trailing_zeros() as usize] = pot - ending.rake;
        return won;
    }
    let best_of = |mask: u8| {
        (0..n)
            .filter(|&i| mask & (1 << i) != 0)
            .map(|i| ranks[i])
            .max()
    };
    let mut alive = 0u8;
    for_each_pot(ending, n, ending.contenders, |_, eligible, _| {
        let best = best_of(eligible);
        for (i, &rank) in ranks.iter().enumerate().take(n) {
            if eligible & (1 << i) != 0 && Some(rank) == best {
                alive |= 1 << i;
            }
        }
    });
    let pot_rake = if ending.rake > 0 {
        rake_by_pot(ending, n, alive)
    } else {
        [0; MAX_PLAYERS + 1]
    };
    let mut paid = 0;
    for_each_pot(ending, n, alive, |amount, eligible, _| {
        let amount = amount - pot_rake[paid];
        paid += 1;
        let best = best_of(eligible);
        let mut winners = [0usize; MAX_PLAYERS];
        let mut k = 0;
        for j in 1..=n {
            let i = j % n;
            if eligible & (1 << i) != 0 && Some(ranks[i]) == best {
                winners[k] = i;
                k += 1;
            }
        }
        if k > 0 {
            let share = amount / k as Chips;
            for &w in &winners[..k] {
                won[w] += share;
            }
            won[winners[0]] += amount % k as Chips;
        }
    });
    won
}

/// What [`winnings`] pays seat `player`, without working out the others' shares. Nearly
/// every ending is one of the quick ones: the seat is out, or everyone still in put in as
/// much as anyone did, so there is one pot. The rest go through [`winnings`].
pub fn winnings_of(ending: &Ending, n: usize, ranks: &[u32; MAX_PLAYERS], player: usize) -> Chips {
    let contenders = ending.contenders;
    if contenders & (1 << player) == 0 {
        return 0;
    }
    let (mut pot, mut top) = (0, 0);
    for &c in &ending.committed[..n] {
        pot += c;
        top = top.max(c);
    }
    let pot: Chips = pot - ending.rake;
    if contenders.count_ones() == 1 {
        return pot;
    }
    let (mut one_pot, mut best, mut winners) = (true, 0, 0u8);
    for (i, (&rank, &put_in)) in ranks.iter().zip(&ending.committed).enumerate().take(n) {
        if contenders & (1 << i) != 0 {
            one_pot &= put_in == top;
            if winners == 0 || rank > best {
                (best, winners) = (rank, 1 << i);
            } else if rank == best {
                winners |= 1 << i;
            }
        }
    }
    if !one_pot {
        return winnings(ending, n, ranks)[player];
    }
    if winners & (1 << player) == 0 {
        return 0;
    }
    let k = winners.count_ones() as Chips;
    // The odd chips go to the first winner clockwise from the button, the button last.
    let first = match winners & !1 {
        0 => 0,
        others => others.trailing_zeros() as usize,
    };
    pot / k + if player == first { pot % k } else { 0 }
}

/// The rake each pot formed with `alive` as the contenders pays: the ending's rake split
/// over the pots formed with every seat still in ([`nlhe::rake::split`]), a pot formed again
/// paying the rake of the pots it joins.
fn rake_by_pot(ending: &Ending, n: usize, alive: u8) -> [Chips; MAX_PLAYERS + 1] {
    let mut amounts = [0 as Chips; MAX_PLAYERS + 1];
    let mut standing_tops = [0 as Chips; MAX_PLAYERS + 1];
    let mut len = 0;
    for_each_pot(ending, n, ending.contenders, |amount, _, top| {
        amounts[len] = amount;
        standing_tops[len] = top;
        len += 1;
    });
    let mut by_standing = [0 as Chips; MAX_PLAYERS + 1];
    nlhe::rake::split(ending.rake, &amounts[..len], &mut by_standing);
    let mut tops = [0 as Chips; MAX_PLAYERS + 1];
    let mut paid = 0;
    for_each_pot(ending, n, alive, |_, _, top| {
        tops[paid] = top;
        paid += 1;
    });
    let mut out = [0 as Chips; MAX_PLAYERS + 1];
    let mut k = 0;
    for j in 0..len {
        while standing_tops[j] > tops[k] {
            k += 1;
        }
        out[k] += by_standing[j];
    }
    out
}

/// Calls `f(amount, eligible, top)` for each main and side pot, as `nlhe` forms them: one
/// per contribution level, neighbouring levels with the same contenders merged; `top` is
/// the highest contribution level in the pot.
fn for_each_pot(ending: &Ending, n: usize, contenders: u8, mut f: impl FnMut(Chips, u8, Chips)) {
    let mut levels = [0 as Chips; MAX_PLAYERS];
    levels[..n].copy_from_slice(&ending.committed[..n]);
    levels[..n].sort_unstable();
    let mut pots: [(Chips, u8, Chips); MAX_PLAYERS + 1] = [(0, 0, 0); MAX_PLAYERS + 1];
    let mut len = 0;
    let mut previous = 0;
    for k in 0..n {
        let level = levels[k];
        if k > 0 && level == levels[k - 1] {
            continue;
        }
        let mut amount = 0;
        let mut eligible = 0u8;
        for i in 0..n {
            if ending.committed[i] >= level {
                amount += level - previous;
                if contenders & (1 << i) != 0 {
                    eligible |= 1 << i;
                }
            }
        }
        while len > 0 && pots[len - 1].1 == eligible {
            len -= 1;
            amount += pots[len].0;
        }
        if amount > 0 {
            pots[len] = (amount, eligible, level);
            len += 1;
        }
        previous = level;
    }
    for &(amount, eligible, top) in &pots[..len] {
        f(amount, eligible, top);
    }
}

/// A position in a table game: the cards, where the betting is, and once dealt the seats'
/// buckets on the streets and their showdown ranks, as far as they have been looked up
/// ([`TableGame`]'s `look`). What isn't there is worked out when it is asked for, so the
/// answers don't depend on it; nor does whether two positions are equal.
#[derive(Clone, Copy, Debug)]
pub struct TableState {
    /// Each seat's two cards in seat order, then the five board cards.
    cards: [Card; 2 * MAX_PLAYERS + 5],
    /// Chance steps done: one per seat's hand, then the flop, the turn and the river.
    steps: u8,
    out: u64,
    node: u32,
    ending: u32,
    /// [`UNKNOWN`] where not looked up yet.
    buckets: [[u32; 4]; MAX_PLAYERS],
    ranks: [u32; MAX_PLAYERS],
    /// Whether `ranks` is filled in.
    ranked: bool,
}

/// A bucket that hasn't been looked up.
const UNKNOWN: u32 = u32::MAX;

impl PartialEq for TableState {
    fn eq(&self, o: &TableState) -> bool {
        (self.cards, self.steps, self.out, self.node, self.ending)
            == (o.cards, o.steps, o.out, o.node, o.ending)
    }
}

impl Eq for TableState {}

/// Where the betting is in a dealt [`TableState`] ([`TableState::betting`]).
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct Betting {
    node: u32,
    ending: u32,
}

impl TableState {
    /// Where the betting is. Once every card is dealt a move changes this and nothing else, so
    /// [`TableState::take_back`] undoes moves without a copy of the state.
    #[inline]
    pub fn betting(&self) -> Betting {
        Betting {
            node: self.node,
            ending: self.ending,
        }
    }

    /// Back to where the betting was, on the same deal.
    #[inline]
    pub fn take_back(&mut self, betting: Betting) {
        self.node = betting.node;
        self.ending = betting.ending;
    }
}

/// Why a table game could not be built.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum TableError {
    /// Not 2 to 6 players, or stacks too short to play.
    Table,
    /// More decision points than the limit (the count is in the error).
    TooLarge { decisions: u128, limit: usize },
}

impl std::fmt::Display for TableError {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        match self {
            TableError::Table => write!(f, "not a playable table"),
            TableError::TooLarge { decisions, limit } => write!(
                f,
                "the betting tree has {decisions} decision points, more than the limit of {limit}"
            ),
        }
    }
}

impl std::error::Error for TableError {}

/// A table of 2 to 6 equal stacks shrunk to a menu of bets and a bucketing of hands. A copy shares the tree and the groups with the first.
#[derive(Clone)]
pub struct TableGame<B> {
    players: usize,
    stack_bb: u32,
    rules: TableRules,
    menus: TableMenus,
    tree: Arc<TableTree>,
    size: TableSize,
    bucketer: B,
    /// Streets with a decision: buckets are worked out for these only.
    streets: usize,
    /// Shared storage ([`crate::share`]): `None` is the unshared game, every decision point its
    /// own group with the group id its node id.
    groups: Option<Arc<GroupMap>>,
    /// How lines meet in `tree`.
    meeting: Meeting,
    /// Every hand's bucket on every board, for the every-hand trainer ([`crate::hands`]).
    rows: Option<Arc<BoardRows>>,
    /// What the players want instead of chips ([`crate::goal`]); `None`: chips.
    goal: Option<Goal>,
}

impl<B: Bucketer> TableGame<B> {
    /// Builds the game at `players` seats of `stack_bb` big blinds (blinds 50 and 100
    /// chips), refusing trees of more than `max_decisions` decision points.
    pub fn new(
        players: usize,
        stack_bb: u32,
        menus: &TableMenus,
        bucketer: B,
        max_decisions: usize,
    ) -> Result<Self, TableError> {
        Self::with_rules(
            players,
            stack_bb,
            TableRules::default(),
            menus,
            bucketer,
            max_decisions,
        )
    }

    /// [`TableGame::new`] with antes and a rake. With the default rules it is `new`.
    pub fn with_rules(
        players: usize,
        stack_bb: u32,
        rules: TableRules,
        menus: &TableMenus,
        bucketer: B,
        max_decisions: usize,
    ) -> Result<Self, TableError> {
        let meeting = Meeting::of(menus, false);
        Self::with_meeting(
            players,
            stack_bb,
            rules,
            menus,
            bucketer,
            max_decisions,
            meeting,
        )
    }

    /// [`TableGame::with_rules`] for a game that [`TableGame::shared`] is asked of next: the
    /// tree is the one it needs from the start ([`TableTree::build_for_sharing`]).
    pub fn for_sharing(
        players: usize,
        stack_bb: u32,
        rules: TableRules,
        menus: &TableMenus,
        bucketer: B,
        max_decisions: usize,
    ) -> Result<Self, TableError> {
        let meeting = Meeting::of(menus, true);
        Self::with_meeting(
            players,
            stack_bb,
            rules,
            menus,
            bucketer,
            max_decisions,
            meeting,
        )
    }

    fn with_meeting(
        players: usize,
        stack_bb: u32,
        rules: TableRules,
        menus: &TableMenus,
        bucketer: B,
        max_decisions: usize,
        meeting: Meeting,
    ) -> Result<Self, TableError> {
        if !(2..=MAX_PLAYERS).contains(&players) || !rules.rake.is_valid() {
            return Err(TableError::Table);
        }
        let root =
            table_root_with_ante(players, stack_bb, rules.ante).map_err(|_| TableError::Table)?;
        if root.is_terminal() {
            return Err(TableError::Table);
        }
        let size = count_meeting(&root, menus, meeting);
        let decisions = size.tree.decision_points();
        if decisions > max_decisions.min(END as usize) as u128 {
            return Err(TableError::TooLarge {
                decisions,
                limit: max_decisions,
            });
        }
        let tree = TableTree::build_meeting(&root, menus, &rules.rake, meeting);
        debug_assert_eq!(tree.len() as u128, decisions);
        let streets = size.tree.last_street().map_or(0, |s| s.index() + 1);
        Ok(TableGame {
            players,
            stack_bb,
            rules,
            menus: menus.clone(),
            tree: Arc::new(tree),
            size,
            bucketer,
            streets,
            groups: None,
            meeting,
            rows: None,
            goal: None,
        })
    }

    /// The same game with every hand's bucket on every board at hand, made from this game's
    /// bucketer: faster every-hand training ([`crate::hands`]), nothing else.
    pub fn with_board_rows(mut self, rows: Arc<BoardRows>) -> Self {
        self.rows = Some(rows);
        self
    }

    pub fn board_rows(&self) -> Option<&Arc<BoardRows>> {
        self.rows.as_ref()
    }

    /// The same game with everybody trained for `goal` instead of for chips: only what an
    /// ending pays changes, in both ways of training ([`crate::hands`] too).
    pub fn with_goal(mut self, goal: Goal) -> Self {
        self.goal = Some(goal);
        self
    }

    pub fn goal(&self) -> Option<&Goal> {
        self.goal.as_ref()
    }

    /// The game with its postflop decision points shared by `spec` (design B's E4a; part 2
    /// builds the map, [`GroupMap::build`]). With [`crate::Limp::Merged`] the tree becomes
    /// [`TableTree::build_for_sharing`]'s, if it isn't yet ([`TableGame::for_sharing`]).
    pub fn shared(mut self, spec: &ShareSpec) -> Result<Self, ShareError> {
        let root = table_root_with_ante(self.players, self.stack_bb, self.rules.ante)
            .expect("the game's table was checked when it was built");
        let meeting = Meeting::of(&self.menus, true);
        if self.meeting != meeting {
            self.tree = Arc::default();
            self.tree = Arc::new(TableTree::build_meeting(&root, &self.menus, &self.rules.rake, meeting));
            self.size = count_meeting(&root, &self.menus, meeting);
            self.meeting = meeting;
        }
        let map = GroupMap::build(&self.tree, &root, &self.menus, spec)?;
        self.with_group_map(map)
    }

    /// The game with storage groups `map` (any [`GroupMap`] for this tree: a built one, or an
    /// assignment for the equivalence tests).
    pub fn with_group_map(mut self, map: GroupMap) -> Result<Self, ShareError> {
        map.check(&self.tree)?;
        self.groups = Some(Arc::new(map));
        Ok(self)
    }

    /// The storage groups, `None` for the unshared game.
    pub fn group_map(&self) -> Option<&Arc<GroupMap>> {
        self.groups.as_ref()
    }

    /// Storage groups: the decision points when unshared.
    #[inline]
    pub fn groups(&self) -> usize {
        match &self.groups {
            Some(map) => map.len(),
            None => self.tree.len(),
        }
    }

    /// The storage group of decision point `node`: `node` itself when unshared.
    #[inline]
    pub fn group_of(&self, node: u32) -> u32 {
        match &self.groups {
            Some(map) => map.group_of(node),
            None => node,
        }
    }

    /// Group `group`'s shape: decision point `group`'s own when unshared.
    pub fn group_shape(&self, group: u32) -> GroupShape {
        match &self.groups {
            Some(map) => map.shape(group),
            None => {
                let n = self.tree.node(group);
                GroupShape {
                    player: n.player,
                    street: n.street,
                    actions: n.num_actions() as u16,
                    first: group,
                    members: 1,
                }
            }
        }
    }

    /// Decision points and actions by street over the storage groups: [`TableSize::tree`]
    /// when unshared, [`GroupMap::size`] when shared.
    pub fn stored_size(&self) -> TreeSize {
        match &self.groups {
            Some(map) => map.size(),
            None => self.size.tree,
        }
    }

    pub fn tree(&self) -> &TableTree {
        &self.tree
    }

    /// Seats at the table.
    pub fn players(&self) -> usize {
        self.players
    }

    /// Every seat's stack in big blinds, before the blinds (50 and 100 chips).
    pub fn stack_bb(&self) -> u32 {
        self.stack_bb
    }

    /// The antes and the rake.
    pub fn rules(&self) -> &TableRules {
        &self.rules
    }

    pub fn menus(&self) -> &TableMenus {
        &self.menus
    }

    pub fn bucketer(&self) -> &B {
        &self.bucketer
    }

    pub fn size(&self) -> &TableSize {
        &self.size
    }

    /// Buckets per street, 0 where nobody acts.
    pub fn buckets(&self) -> [u64; 4] {
        let mut out = [0; 4];
        for (s, n) in out.iter_mut().enumerate().take(self.streets) {
            *n = self.bucketer.num_buckets(Street::ALL[s]);
        }
        out
    }

    /// Information sets stored (an upper bound when a bucket is empty): over the storage
    /// groups when shared.
    pub fn info_sets(&self) -> u128 {
        self.stored_size().info_sets(self.buckets())
    }

    /// The decision point to act at, once dealt and while the hand is on.
    pub fn decision_point(&self, state: &TableState) -> Option<u32> {
        (self.dealt(state) && state.ending == NOT_OVER).then_some(state.node)
    }

    fn steps(&self) -> u8 {
        self.players as u8 + 3
    }

    fn dealt(&self, state: &TableState) -> bool {
        state.steps == self.steps()
    }

    /// Where step `k`'s cards go and how many there are.
    fn slot(&self, step: u8) -> (usize, usize) {
        let n = self.players;
        let k = step as usize;
        if k < n {
            (2 * k, 2)
        } else {
            let board = 2 * n;
            match k - n {
                0 => (board, 3),
                1 => (board + 3, 1),
                _ => (board + 4, 1),
            }
        }
    }

    /// Seat `p`'s bucket on street `s` of a dealt hand.
    fn bucket_of(&self, state: &TableState, p: usize, s: usize) -> u32 {
        let known = state.buckets[p][s];
        if known != UNKNOWN {
            return known;
        }
        let hole = [state.cards[2 * p], state.cards[2 * p + 1]];
        let board = &state.cards[2 * self.players..][..Street::ALL[s].board_len()];
        u32::try_from(self.bucketer.bucket(hole, board))
            .ok()
            .filter(|&b| b != UNKNOWN)
            .expect("bucket ids fit 32 bits")
    }

    /// The seats' showdown ranks in a dealt hand.
    fn ranks_of(&self, state: &TableState) -> [u32; MAX_PLAYERS] {
        if state.ranked {
            return state.ranks;
        }
        let mut ranks = [0; MAX_PLAYERS];
        let board = &state.cards[2 * self.players..2 * self.players + 5];
        for (p, rank) in ranks.iter_mut().enumerate().take(self.players) {
            *rank = EvalRanker.rank7(&[
                state.cards[2 * p],
                state.cards[2 * p + 1],
                board[0],
                board[1],
                board[2],
                board[3],
                board[4],
            ]);
        }
        ranks
    }

    /// Deals fixed cards (`hole` by seat, then the board) for tests and replays.
    pub fn deal(&self, hole: &[[Card; 2]], board: [Card; 5]) -> TableState {
        let mut s = self.root();
        for h in hole {
            self.apply(&mut s, encode(&[h[0], h[1]]));
        }
        self.apply(&mut s, encode(&board[..3]));
        self.apply(&mut s, encode(&board[3..4]));
        self.apply(&mut s, encode(&board[4..5]));
        s
    }
}

/// A chance outcome: up to three cards, 6 bits each.
fn encode(cards: &[Card]) -> Action {
    cards.iter().fold(0, |code, &c| (code << 6) | c as Action) | (cards.len() as Action) << 18
}

fn decode(code: Action) -> ([Card; 3], usize) {
    let len = (code >> 18) as usize;
    let mut cards = [0; 3];
    for (i, card) in cards.iter_mut().enumerate().take(len) {
        *card = ((code >> (6 * (len - 1 - i))) & 63) as Card;
    }
    (cards, len)
}

impl<B: Bucketer> Game for TableGame<B> {
    type State = TableState;

    fn num_players(&self) -> usize {
        self.players
    }

    fn root(&self) -> TableState {
        TableState {
            cards: [0; 2 * MAX_PLAYERS + 5],
            steps: 0,
            out: 0,
            node: 0,
            ending: NOT_OVER,
            buckets: [[UNKNOWN; 4]; MAX_PLAYERS],
            ranks: [0; MAX_PLAYERS],
            ranked: false,
        }
    }

    fn node(&self, state: &TableState) -> Node {
        if !self.dealt(state) {
            Node::Chance
        } else if state.ending != NOT_OVER {
            Node::Terminal
        } else {
            Node::Player(self.tree.nodes[state.node as usize].player as usize)
        }
    }

    fn chance_outcomes(&self, state: &TableState, out: &mut Vec<(Action, f64)>) {
        assert!(!self.dealt(state), "not a chance node");
        let (_, k) = self.slot(state.steps);
        let deck: Vec<Card> = (0..52).filter(|&c| state.out >> c & 1 == 0).collect();
        let start = out.len();
        match k {
            1 => out.extend(deck.iter().map(|&a| (encode(&[a]), 0.0))),
            2 => {
                for (i, &a) in deck.iter().enumerate() {
                    for &b in &deck[i + 1..] {
                        out.push((encode(&[a, b]), 0.0));
                    }
                }
            }
            _ => {
                for (i, &a) in deck.iter().enumerate() {
                    for (j, &b) in deck.iter().enumerate().skip(i + 1) {
                        for &c in &deck[j + 1..] {
                            out.push((encode(&[a, b, c]), 0.0));
                        }
                    }
                }
            }
        }
        let p = 1.0 / (out.len() - start) as f64;
        for o in &mut out[start..] {
            o.1 = p;
        }
    }

    fn sample_chance(
        &self,
        state: &TableState,
        rng: &mut Rng,
        _scratch: &mut Vec<(Action, f64)>,
    ) -> Action {
        assert!(!self.dealt(state), "not a chance node");
        let (_, k) = self.slot(state.steps);
        let mut out = state.out;
        let mut cards = [0 as Card; 3];
        for c in cards.iter_mut().take(k) {
            *c = loop {
                let card = rng.below(52);
                if out >> card & 1 == 0 {
                    break card as Card;
                }
            };
            out |= 1 << *c;
        }
        // Outcomes are unordered sets: list the cards in order.
        cards[..k].sort_unstable();
        encode(&cards[..k])
    }

    fn legal_actions(&self, state: &TableState, out: &mut Vec<Action>) {
        let node = self.decision_point(state).expect("not a player node");
        out.extend(0..self.tree.nodes[node as usize].len as Action);
    }

    fn apply(&self, state: &mut TableState, action: Action) {
        if !self.dealt(state) {
            let (at, k) = self.slot(state.steps);
            let (cards, len) = decode(action);
            assert_eq!(len, k, "a chance outcome of the wrong size");
            for (i, &c) in cards[..k].iter().enumerate() {
                assert!(
                    c < 52 && state.out >> c & 1 == 0,
                    "a card no longer in the deck"
                );
                state.cards[at + i] = c;
                state.out |= 1 << c;
            }
            state.steps += 1;
            return;
        }
        let node = &self.tree.nodes[state.node as usize];
        assert!((action as usize) < node.len as usize, "not an action here");
        let target = self.tree.edges[node.first as usize + action as usize].target;
        if target & END != 0 {
            state.ending = target & !END;
        } else {
            state.node = target;
        }
    }

    /// The bucket of the seat to act on its street, or at a showdown every seat's rank: kept
    /// in the state, and with [`TableState::take_back`] for the rest of the deal.
    #[inline]
    fn look(&self, state: &mut TableState) {
        if !self.dealt(state) {
            return;
        }
        if state.ending == NOT_OVER {
            let node = &self.tree.nodes[state.node as usize];
            let (p, s) = (node.player as usize, node.street.index());
            state.buckets[p][s] = self.bucket_of(state, p, s);
        } else if !state.ranked
            && self.tree.endings[state.ending as usize]
                .contenders
                .count_ones()
                > 1
        {
            state.ranks = self.ranks_of(state);
            state.ranked = true;
        }
    }

    #[inline]
    fn visit<R>(
        &self,
        state: &mut TableState,
        action: Action,
        then: impl FnOnce(&mut TableState) -> R,
    ) -> R {
        if !self.dealt(state) {
            return then(&mut cfr::child(self, state, action));
        }
        let before = state.betting();
        self.apply(state, action);
        let out = then(state);
        state.take_back(before);
        out
    }

    /// `bucket * groups + group`: with the unshared game `bucket * decision points + node`,
    /// as before storage groups.
    fn info_key(&self, state: &TableState) -> InfoKey {
        let node = &self.tree.nodes[state.node as usize];
        let bucket = self.bucket_of(state, node.player as usize, node.street.index()) as u64;
        bucket * self.groups() as u64 + self.group_of(state.node) as u64
    }

    fn utility(&self, state: &TableState, player: usize) -> f64 {
        let ending = &self.tree.endings[state.ending as usize];
        // Ranks matter where hands are shown.
        let ranks = match ending.contenders.count_ones() {
            1 => state.ranks,
            _ => self.ranks_of(state),
        };
        let won = winnings_of(ending, self.players, &ranks, player);
        let won = (won as f64 - ending.committed[player] as f64) / 100.0;
        match &self.goal {
            None => won,
            Some(goal) => goal.feels(won, ending.way(player)),
        }
    }

    fn prune_exempt(&self, state: &TableState) -> bool {
        self.tree.nodes[state.node as usize].street == Street::River
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::bucket::EquityBands;
    use crate::menu::Size::*;
    use crate::table::Limp;
    use cfr::{Mccfr, MccfrConfig, Sampling, Solver};
    use nlhe::{Config, Deal};

    fn menus() -> TableMenus {
        TableMenus {
            heads_up: [
                vec![vec![Times(2.5), AllIn], vec![AllIn]],
                vec![vec![Pot(0.5), AllIn], vec![AllIn]],
                vec![vec![Pot(1.0)], vec![AllIn]],
                vec![vec![AllIn]],
            ],
            multiway: [
                vec![vec![Times(3.0)], vec![AllIn], vec![]],
                vec![vec![Pot(0.75)], vec![]],
                vec![vec![AllIn], vec![]],
                vec![vec![Pot(1.0)], vec![]],
            ],
            opens: Default::default(),
            limp: Limp::SmallBlind,
        }
    }

    /// Lossless before the flop, nothing after it: free to compute.
    struct Coarse;
    impl Bucketer for Coarse {
        fn num_buckets(&self, street: Street) -> u64 {
            if street == Street::Preflop {
                169
            } else {
                3
            }
        }
        fn bucket(&self, hole: [Card; 2], board: &[Card]) -> u64 {
            if board.is_empty() {
                crate::preflop_class(hole) as u64
            } else {
                (hole[0] as u64 + board[0] as u64) % 3
            }
        }
    }

    #[test]
    fn the_tree_is_the_count() {
        for players in 2..=6 {
            let game = TableGame::new(players, 12, &menus(), Coarse, 1 << 24).unwrap();
            let size = game.size();
            assert_eq!(game.tree().len() as u128, size.tree.decision_points());
            assert_eq!(
                game.tree().num_actions() as u128,
                size.tree.actions.iter().sum()
            );
            assert!(game.tree().bytes() > 0);
        }
        assert!(matches!(
            TableGame::new(6, 100, &menus(), Coarse, 1_000),
            Err(TableError::TooLarge { .. })
        ));
    }

    /// Random hands through the tree pay what nlhe pays, to every seat: plain, and with an
    /// ante and the rake (K1, 5% capped at 3 big blinds with no flop no drop, and 5% of
    /// every pot with no cap).
    #[test]
    fn hands_pay_what_nlhe_pays() {
        let mut rng = Rng::new(11);
        let k1 = Rake::new(500, Some(300), true);
        let every = Rake::new(500, None, false);
        let rules = [
            TableRules::default(),
            TableRules { ante: 0, rake: k1 },
            TableRules {
                ante: 13,
                rake: every,
            },
        ];
        for (players, rules) in [2, 3, 6]
            .into_iter()
            .flat_map(|p| rules.iter().map(move |r| (p, *r)))
        {
            let game =
                TableGame::with_rules(players, 12, rules, &menus(), Coarse, 1 << 24).unwrap();
            assert_eq!(game.rules(), &rules);
            if rules == TableRules::default() {
                // The default rules are today's game.
                let plain = TableGame::new(players, 12, &menus(), Coarse, 1 << 24).unwrap();
                assert_eq!(plain.tree().endings(), game.tree().endings());
                assert_eq!(plain.tree().nodes, game.tree().nodes);
                assert_eq!(plain.tree().edges, game.tree().edges);
            }
            let stacks = vec![1_200; players];
            let config = Config::new(&stacks, 50, 100, rules.ante, 0).unwrap();
            let mut showdowns = 0;
            for _ in 0..3_000 {
                let mut s = game.root();
                let mut scratch = Vec::new();
                while game.node(&s) == Node::Chance {
                    let a = game.sample_chance(&s, &mut rng, &mut scratch);
                    game.apply(&mut s, a);
                }
                let hole: Vec<[Card; 2]> = (0..players)
                    .map(|p| [s.cards[2 * p], s.cards[2 * p + 1]])
                    .collect();
                let b = &s.cards[2 * players..2 * players + 5];
                let deal = Deal::new(&hole, [b[0], b[1], b[2], b[3], b[4]]).unwrap();
                let mut real = State::new(&config, deal).unwrap();
                let mut actions = Vec::new();
                while let Node::Player(p) = game.node(&s) {
                    assert_eq!(real.current_player(), Some(p));
                    actions.clear();
                    game.legal_actions(&s, &mut actions);
                    let i = rng.below(actions.len());
                    let play = game.tree().actions(s.node).nth(i).unwrap();
                    real.apply(play).unwrap();
                    game.apply(&mut s, actions[i]);
                }
                assert!(real.is_terminal());
                let paid = real.raked_payouts(&EvalRanker, &rules.rake).unwrap();
                let mut total = 0.0;
                for (p, &chips) in paid.iter().enumerate().take(players) {
                    let u = game.utility(&s, p);
                    assert_eq!(u, chips as f64 / 100.0, "{players} players, seat {p}");
                    total += u;
                }
                let rake = real.rake(&rules.rake).unwrap() as f64 / 100.0;
                assert!((total + rake).abs() < 1e-9);
                showdowns += (!real.pots().as_slice().is_empty()
                    && (0..players).filter(|&i| !real.is_folded(i)).count() > 1)
                    as usize;
            }
            assert!(showdowns > 100, "{players} players: {showdowns} showdowns");
        }
    }

    /// Side pots, killed hands and odd chips, on uneven contributions the tree never makes,
    /// with and without a rake.
    #[test]
    fn winnings_split_like_nlhe() {
        let mut rng = Rng::new(5);
        let rakes = [
            Rake::NONE,
            Rake::new(500, Some(6), true),
            Rake::new(1_000, None, false),
            Rake::new(37, None, false),
        ];
        for _ in 0..5_000 {
            let n = 2 + rng.below(5);
            let stacks: Vec<Chips> = (0..n).map(|_| 1 + rng.below(30) as Chips * 7).collect();
            let config = Config::new(&stacks, 1, 2, 0, 0).unwrap();
            let mut real = State::from_seed(&config, rng.next_u64());
            while let Some(p) = real.current_player() {
                let legal = real.legal_actions();
                let r = rng.below(4);
                let a = match (r, legal.raise) {
                    (0, _) if legal.fold => Play::Fold,
                    (3, Some(range)) => Play::RaiseTo(range.max_to),
                    _ if legal.check => Play::Check,
                    _ => Play::Call,
                };
                assert!(p < n);
                real.apply(a).unwrap();
            }
            let rake = rakes[rng.below(rakes.len())];
            let mut ending = Ending {
                committed: [0; MAX_PLAYERS],
                contenders: 0,
                rake: real.rake(&rake).unwrap(),
            };
            ending.committed[..n].copy_from_slice(&real.committed()[..n]);
            // Every other hand on coarse ranks: more ties, split pots and dead hands.
            let coarse = if rng.below(2) == 0 { 1 } else { 500 };
            let mut ranks = [0; MAX_PLAYERS];
            for (i, rank) in ranks.iter_mut().enumerate().take(n) {
                if !real.is_folded(i) {
                    ending.contenders |= 1 << i;
                }
                let [a, b] = real.hole_cards(i);
                let d = real.deal().board;
                *rank = EvalRanker.rank7(&[a, b, d[0], d[1], d[2], d[3], d[4]]) / coarse;
            }
            struct Ranks([u32; MAX_PLAYERS], [Card; 2 * MAX_PLAYERS]);
            impl HandRanker for Ranks {
                fn rank7(&self, cards: &[Card; 7]) -> u32 {
                    let seat = (0..MAX_PLAYERS)
                        .find(|&i| {
                            let hole = &self.1[2 * i..2 * i + 2];
                            hole.contains(&cards[0]) && hole.contains(&cards[1])
                        })
                        .unwrap();
                    self.0[seat]
                }
            }
            let mut holes = [0; 2 * MAX_PLAYERS];
            for i in 0..n {
                holes[2 * i..2 * i + 2].copy_from_slice(&real.hole_cards(i));
            }
            let won = winnings(&ending, n, &ranks);
            let paid = real.raked_payouts(&Ranks(ranks, holes), &rake).unwrap();
            for i in 0..n {
                assert_eq!(won[i], winnings_of(&ending, n, &ranks, i));
                assert_eq!(
                    won[i] as i64 - ending.committed[i] as i64,
                    paid[i],
                    "seat {i} of {n}, {rake:?}"
                );
            }
        }
    }

    #[test]
    fn chance_is_uniform_and_keys_are_private() {
        let game = TableGame::new(3, 12, &menus(), Coarse, 1 << 24).unwrap();
        let mut out = Vec::new();
        let root = game.root();
        game.chance_outcomes(&root, &mut out);
        assert_eq!(out.len(), 1_326);
        assert!((out.iter().map(|o| o.1).sum::<f64>() - 1.0).abs() < 1e-12);
        // A seat's key doesn't change with another seat's cards.
        let a = game.deal(&[[0, 1], [10, 20], [30, 40]], [44, 45, 46, 47, 48]);
        let b = game.deal(&[[0, 1], [11, 21], [31, 41]], [44, 45, 46, 47, 48]);
        // Three-handed the button (seat 0) acts first before the flop.
        assert_eq!(game.node(&a), Node::Player(0));
        assert_eq!(game.info_key(&a), game.info_key(&b));
        let c = game.deal(&[[2, 50], [10, 20], [30, 40]], [44, 45, 46, 47, 48]);
        assert_ne!(game.info_key(&a), game.info_key(&c));
        // The second seat's hand comes from the 50 cards left.
        let mut second = game.root();
        game.apply(&mut second, encode(&[5, 6]));
        out.clear();
        game.chance_outcomes(&second, &mut out);
        assert_eq!(out.len(), 1_225);
    }

    #[test]
    fn it_trains_on_several_threads() {
        let bands = EquityBands::new([169, 3, 3, 3]);
        let game = TableGame::new(3, 6, &menus(), bands, 1 << 24).unwrap();
        let info_sets = game.info_sets();
        let cfg = MccfrConfig::new(Sampling::External, 3)
            .compact(100.0)
            .threads(2);
        let mut solver = Mccfr::new(game, cfg);
        solver.run(2_000);
        let memory = solver.memory();
        assert!(memory.info_sets > 0 && memory.info_sets as u128 <= info_sets);
        assert!(solver.nodes_touched() > 2_000 * 3 * 7);
    }
}
