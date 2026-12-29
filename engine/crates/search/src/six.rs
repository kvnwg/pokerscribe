//! Mark 4's agent, `search6` (Phase 8b, builds S4 and S4b; `docs/research/runs/phase8b/README.md`,
//! sections 1.1 to 1.7), on Mark 3 (a [`TableBlueprint`]).
//!
//! - **Before the flop** Mark 3 plays, with its mapping of off-menu raises and limps (1.1);
//!   with the preflop search on ([`Search6::with_preflop`], `preflop=two` in a `search6:`
//!   name; S1b's S_pf, `docs/research/runs/s1b/b_lab/PREREG_PF.md`), a [`TablePreflop`] on
//!   the same Mark 3 plays every decision before the flop: Mark 3 bit for bit, except in a
//!   pot of two after another seat's action off the menu, where it searches the rest of the
//!   preflop ([`crate::table_preflop`]). Off by default.
//! - **After the flop** every round is searched from its start, by the players in the pot then
//!   ([`crate::table::subgame`], 1.2). In a pot of two, Phase 7's search as its gate agent ran
//!   it ([`SixSettings::gate`]) on the table's pot (S2: the two seats by position, the folded
//!   seats' chips in the pot): the flop to its end with the leaf tables built for Mark 3's
//!   two-player turn starts, the turn and the river to the end of the hand. In a pot of three or
//!   more, Mark 3 plays ([`Multiway::Blueprint`], the plan's variant V1, two-player search
//!   only: the gate's setting until C1 sets the multiway budgets), or the multiway solver
//!   searches it ([`Multiway::Search`], S4b, below).
//!
//! **Ranges** (1.3, 1.5). Every seat starts the hand at weight 1 on every combo. Each action
//! multiplies its actor's weights by a model's probability of it for each combo, and each
//! street's board cards remove the combos holding them; when no live combo explains an action
//! the range is kept ([`TableRanges::update`], Phase 7's rule). Before the flop and in the
//! rounds Mark 3 plays, every seat's actions are read by Mark 3 (exactly on its menu; an
//! off-menu action as its mapping reads it, averaged over the mapping's draw). In a pot of two
//! the opponent's actions are read by Mark 3 too, and the searcher's own by the strategy of
//! the solve it played them from, so the hand it holds never leaves its range (Phase 7's rule).
//! With the preflop search on, the searcher's own actions before the flop are read by what it
//! played ([`TablePreflop`]'s reading: a decision it searched by the solve's strategy, a hand
//! the solve left out and every other decision by Mark 3), so the flop starts from the range
//! it has; everyone else's are read by Mark 3 as without it.
//! In a searched multiway round every seat's actions are read by the searcher's last solve
//! there (Pluribus's rule, 1.5; [`MultiRound::ranges_after`]): the others' by its average,
//! the searcher's own by what it played (the average, or V2's final iteration, frozen where
//! it was frozen), as far as the solve's tree and play go; Mark 3 reads the rest (past the
//! flop's leaves, or from a decision Mark 3 played).
//!
//! **Solving and re-solving** in a pot of two, as Phase 7's agent does: at the searcher's
//! first decision of a round the round is solved from its start with the ranges there; later
//! decisions reuse the solve while every action is in its tree (a raise within
//! [`crate::street::tolerance`] of one in the tree counts as it); an action that isn't is
//! added where it was made and the round solved again from its start, the searcher's earlier
//! decisions frozen to the strategy it played them with.
//!
//! **A multiway round** ([`Multiway::Search`], [`MultiSix`]; 1.2, 1.4, 1.6, 1.7) is solved by
//! `search::multi`'s batched Linear MCCFR from the round's start: on the flop to the turn's
//! card or right after the second raise (leaves played out by Mark 3's rollouts,
//! [`Mark3Rollouts`]), on a turn of three or four to the end of the hand (or to the river's
//! card with T5's switch), on a turn of five or six to the river's card, on the river to the
//! end. The round's first solve picks the widest rung of the ladder whose tree fits 2,000
//! decision points ([`multi::choose`]); its re-solves keep it. The searcher's exact hand in
//! the round, Mark 3's buckets after it ([`Mark3Hands`]). Later decisions reuse the solve
//! while every action is in its tree; an action that isn't is added where it was made and
//! the round solved again, the searcher's earlier decisions frozen to what it played. Each
//! solve runs its street's iterations, a seed made from its public state, within the limit's
//! work cap and clock; one stopped under its minimum leaves the round to Mark 3. Mark 3 also
//! plays a decision past the flop's second raise (beyond the round's leaves) and a hand the
//! solve never dealt to the decision. Off by default: the budgets come from C1's study (P2),
//! and multiway search passes or fails there (Kevin's decision 7).
//!
//! **The multiway fix** (`docs/research/runs/s1b/multiway_fix/DESIGN.md`; [`MultiSix::focus`],
//! [`MultiSix::keys`], `mfocus=on` and `mkeys=bucket` in a name), off by default. With the
//! focus, each multiway solve also trains the searcher's real hand in a traversal of its own
//! ([`MultiFix`]), so the solve depends on the hand: it is cached with it, and so are the
//! ranges and solves of the later rounds that read it. With bucket keys, the root round's
//! other hands are known by their Mark 3 bucket. A question about a range
//! ([`Strategy::action_prob_for_range`]) is then answered hand by hand, by each hand's own
//! solves, exactly what the agent plays.
//!
//! Every solve depends only on the public state and the searcher's seat (and, with the focus,
//! its hand), so it is cached by them, and a match repeats exactly.
//!
//! **The 10 s limit** (Kevin's decision 9; the plan's 2.3, [`Limit`]). Each solve of a pot of
//! two may be bounded by a work cap by street (turned into an iteration cap before it starts,
//! so a match still repeats) and by a clock guard counted from the moment the decision was
//! asked. A solve the bound wouldn't let reach its minimum iterations isn't played: Mark 3
//! plays the decision, and the rest of the round, and the searcher's range follows Mark 3
//! there. One solve a decision at most: a round's solves and fallbacks are kept, so a later
//! decision reuses them. The multiway solves have their own caps and minimum ([`MultiSix`])
//! and the same clock. [`Search6::take_counts`] reports what the limit did.
//!
//! **Leaf tables of design B** (`docs/research/runs/s1b/blueprint2/INTERFACES.md`, part 7).
//! The tables must agree with Mark 3 on storage ([`crate::solve::check_storage`]): a
//! blueprint with shared storage reads only tables keyed by its storage groups (a member
//! reads its group's table at its own pot, [`crate::solve::leaf_table_key`]) or tables at
//! every member, and an unshared one only tables keyed by decision point. Tables built with cells
//! ([`crate::cells`]) are read with exactly those cells ([`Search6::new_with_cells`],
//! `leaf-cells=DIR` in a `search6:` name), the flop solve then taking a hand's flop bucket
//! at its leaves from the cells ([`WithCells`]); tables built on Mark 3's own flop buckets
//! take none. Anything else is refused, by the loaders before the tables load.

use std::path::Path;
use std::sync::atomic::{AtomicU64, Ordering::Relaxed};
use std::sync::{Arc, Mutex};
use std::time::{Duration, Instant};

use abstract_game::Bucketer;
use blueprint::{Buckets, Load, ReadRules, StrategyFile, TableBlueprint, TablesInfo};
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, Street};

use crate::multi::{
    self, choose, DepthRule, Frozen, LaterHands, MultiBound, MultiFix, MultiRun, MultiSettings,
    MultiSolve, MultiSpot, MultiStop, RootKeys, Rollout, Rung, StrategyRollout,
};

use crate::agent::{
    extras_for, leaf_path, load_tables, plan_probs, Bounded, Plan, SolveRecord, CACHE_ENTRIES,
};
use crate::cards::{card_mask, combo_index};
use crate::floor;
use crate::grow;
use crate::cells::{Cells, WithCells};
use crate::equity::{flop_equity, Equity};
use crate::leaf::{Header, LeafTables, Start};
use crate::real::{board_at, config, rebuild, street_start};
use crate::solve::{
    check_storage, solve_street_with, Bound, Extras, Inputs, LeafBlueprint, LeafChoice, Settings,
    StreetSolve,
};
use crate::street::{find_action, legalize_with, player_of, pot_seats, Extra, Kind};
use crate::table::{ActionModel, End, RoundRoot, Subgame, TableRanges};
use crate::table_preflop::{preflop_leaf_for, TablePreflop, TablePreflopSettings};

/// How the rounds with three or more players at their start are played.
#[derive(Clone, Copy, Debug, PartialEq)]
pub enum Multiway {
    /// Mark 3 plays them (the plan's variant V1: two-player search only).
    Blueprint,
    /// The multiway solver searches them (1.4, S4b).
    Search(MultiSix),
}

/// Which strategy of a multiway solve the searcher plays (1.7).
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum MultiPlay {
    /// The average strategy (the plan's, Phase 7's gate agent's).
    Average,
    /// The final iteration's (Pluribus's; the plan's variant V2, reported). The other seats'
    /// ranges still follow the average (Pluribus's beliefs); the searcher's own range follows
    /// what it played.
    Final,
}

/// The multiway search (the plan's 1.4 to 1.7; S4b).
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct MultiSix {
    /// The iterations of a flop, a turn and a river solve. C1's study (P2) sets the plan's
    /// budgets, one a street; until then [`MultiSix::plan`] runs P3a's 4,096 x 2^6 on each.
    pub iterations: [u64; 3],
    pub play: MultiPlay,
    /// Trade-off T5 (to Kevin): a turn with three or four players ends at the river's card,
    /// its leaves played out by rollouts, as one with five or six does. Off: to the end of
    /// the hand (the plan's 1.2).
    pub turn_leaf: bool,
    /// The work cap of a flop, a turn and a river solve ([`MultiBound::work`]), from C1's
    /// calibration (P3a). `None`: no cap.
    pub work: [Option<u64>; 3],
    /// The fewest iterations a bounded solve must reach to be played (the plan's 4,096, P2's
    /// smallest budget); below, Mark 3 plays the decision and the rest of the round.
    pub min_iterations: u64,
    /// Iterations a batch ([`MultiSettings::batch`]).
    pub batch: usize,
    /// Threads a solve: the answer is the same on any number.
    pub threads: usize,
    /// Hands under this share of a range's largest weight are never dealt (Phase 7's prune,
    /// 0.1%).
    pub prune: f64,
    /// The multiway fix's focus (`mfocus=on`, DESIGN 2.1): each solve also trains the
    /// searcher's real hand in a traversal of its own, so the solve depends on the hand.
    pub focus: bool,
    /// How a solve's root round knows its hands (`mkeys`, DESIGN 2.2): exactly, or by Mark 3's
    /// bucket except the focused hand.
    pub keys: RootKeys,
}

impl MultiSix {
    /// The plan's multiway search: the average played, to the end of the hand on turns of
    /// three or four, Linear MCCFR in batches of 64, hands under 0.1% left out, 4,096
    /// iterations at least under a cap. The budgets are placeholders until C1 (P2), the work
    /// caps off until C1 (P3a); one thread.
    pub fn plan() -> MultiSix {
        MultiSix {
            iterations: [262_144; 3],
            play: MultiPlay::Average,
            turn_leaf: false,
            work: [None; 3],
            min_iterations: 4_096,
            batch: 64,
            threads: 1,
            prune: 0.001,
            focus: false,
            keys: RootKeys::Exact,
        }
    }

    /// Where a round of `street` with `players` in the hand at its start stops (1.2, and T5).
    pub fn depth(&self, street: Street, players: usize) -> DepthRule {
        match street {
            Street::Turn if self.turn_leaf => DepthRule {
                next_card: true,
                raises: None,
            },
            _ => DepthRule::for_round(street, players),
        }
    }

    pub(crate) fn bound(&self, street: Street, deadline: Option<Instant>) -> MultiBound {
        MultiBound {
            work: self.work[street_index(street)],
            deadline,
            min_iterations: self.min_iterations,
        }
    }
}

/// 0, 1, 2 for the flop, the turn and the river.
fn street_index(street: Street) -> usize {
    match street {
        Street::Flop => 0,
        Street::Turn => 1,
        _ => 2,
    }
}

/// Kevin's 10 s limit on a pot of two's solves (the plan's 2.3); the clock guard bounds the
/// multiway solves too ([`MultiSix`] has their caps). The default bounds nothing but keeps
/// the minimum, so the agent is S4a's bit for bit.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Limit {
    /// The work cap of a flop, a turn and a river solve ([`Bound::work`]), set by the
    /// calibration (P3a) so that it takes at most 8 s on 16 threads. `None`: no cap.
    pub work: [Option<u64>; 3],
    /// The clock guard: no solve runs past this long after its decision was asked (8.5 s
    /// where a decision has 16 threads to itself: the bench, the replays, an app). Off in
    /// matches, which must repeat.
    pub clock: Option<Duration>,
    /// The fewest iterations a bounded solve must reach to be played (32: the solves reach
    /// their targets at a mean of 46 to 71); below, Mark 3 plays the decision.
    pub min_iterations: u32,
}

impl Default for Limit {
    fn default() -> Limit {
        Limit {
            work: [None; 3],
            clock: None,
            min_iterations: 32,
        }
    }
}

impl Limit {
    pub(crate) fn bound(&self, street: Street, deadline: Option<Instant>) -> Bound {
        Bound {
            work: self.work[street_index(street)],
            deadline,
            min_iterations: self.min_iterations,
        }
    }
}

/// What the limit did, over the decisions asked of the agent ([`Strategy::action_probs`])
/// since the counts were last taken.
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq)]
pub struct LimitCounts {
    pub decisions: u64,
    /// Played from a solve.
    pub searched: u64,
    /// Of those, from a multiway solve.
    pub multiway: u64,
    /// Of those, from a solve the work cap cut short.
    pub work_capped: u64,
    /// Of those, from a solve the clock guard stopped.
    pub clock_stopped: u64,
    /// Played by Mark 3 in a searched round because a bound wouldn't let a solve reach its
    /// minimum iterations (this decision's, or an earlier one's in the round).
    pub fallback: u64,
    /// Played by Mark 3 in a searched round because the solve failed otherwise (an empty
    /// range, say).
    pub unsolved: u64,
    /// Played by Mark 3 because the hand was pruned from the solve (Phase 7's rule).
    pub pruned: u64,
    /// Played by Mark 3 because the multiway solve never met the hand's information set at
    /// the decision (its iterations didn't deal the hand there).
    pub unmet: u64,
    /// Played by Mark 3 on a multiway flop after the round's second raise: past the leaves of
    /// the round's subgame (1.2), where its solve has no decision.
    pub past_leaf: u64,
    /// The most work one decision did: the work of the solves it ran (Phase 7's cost model,
    /// [`StreetSolve::work`]).
    pub heaviest_work: u64,
    /// Solves run, of pots of two and multiway, re-solves and the ones a bound stopped under
    /// their minimum included, whatever asked for them (a decision, a range query, a plan);
    /// a solve is run once a round (and once more for each off-tree action) and its strategy
    /// reused for every decision and hand in the round.
    pub solves: u64,
    /// The multiway decisions a solve was asked to play (played from it, or `unmet`), by the
    /// regret updates of the row asked ([`MultiSolve::updates`]; 0 when unmet): 0, 1 to 2, 3
    /// to 9, 10 to 49, 50 or more (diagnostic (c)'s D6 classes; [`row_class`]).
    pub row_updates: [u64; 5],
}

/// The class of a row with `updates` regret updates in [`LimitCounts::row_updates`].
pub fn row_class(updates: u64) -> usize {
    match updates {
        0 => 0,
        1..=2 => 1,
        3..=9 => 2,
        10..=49 => 3,
        _ => 4,
    }
}

/// The agent's settings.
#[derive(Clone, Debug)]
pub struct SixSettings {
    /// Phase 7's search in pots of two.
    pub two: Settings,
    pub multiway: Multiway,
    /// The 10 s limit on the solves of pots of two, and its clock for the multiway ones.
    pub limit: Limit,
}

impl SixSettings {
    /// The plan's (1.3): Phase 7's gate agent in pots of two (both players choosing at the
    /// flop's leaves, the average played, 400, 300 and 1,000 iterations on the flop, the turn
    /// and the river, combos under 0.1% of a range's largest weight left out, f32 leaf values,
    /// no preflop search). Mark 3 plays the pots of three or more (V1) until C1 sets the
    /// multiway budgets and they pass their checks (Kevin's decision 7):
    /// [`Multiway::Search`] with [`MultiSix::plan`] is the plan's multiway search. The limit's
    /// work caps come from C1's calibration (`phase8b.json`), so here they are off.
    pub fn gate() -> SixSettings {
        SixSettings {
            two: Settings {
                leaf_choice: LeafChoice::Both,
                ..Settings::default()
            },
            multiway: Multiway::Blueprint,
            limit: Limit::default(),
        }
    }
}

/// Which hands are searched, by how many players see the flop ([`Search6::with_flops`]). Mark 3 plays the
/// others whole.
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq)]
pub enum Flops {
    #[default]
    All,
    /// Hands whose flop two players see.
    Two,
    /// Hands whose flop three or more see, on every street.
    Big,
}

impl Flops {
    pub fn named(name: &str) -> Option<Flops> {
        [Flops::All, Flops::Two, Flops::Big].into_iter().find(|f| f.name() == name)
    }

    pub fn name(self) -> &'static str {
        match self {
            Flops::All => "all",
            Flops::Two => "two",
            Flops::Big => "big",
        }
    }

    fn has(self, players: usize) -> bool {
        match self {
            Flops::All => true,
            Flops::Two => players == 2,
            Flops::Big => players > 2,
        }
    }
}

struct Caches<B: Bucketer + Sync + Send> {
    ranges: Bounded<Arc<TableRanges>>,
    solves: Bounded<Arc<StreetSolve>>,
    /// The multiway rounds' solves, by the key of the decision they were run for.
    multi: Bounded<Arc<MultiRound<B>>>,
    /// The decisions a bound left to Mark 3, by the same keys as the solves.
    fallbacks: Bounded<bool>,
    equity: Bounded<Arc<Equity>>,
}

impl<B: Bucketer + Sync + Send> Caches<B> {
    /// The caches, keeping `two` solves of pots of two, `multi` multiway rounds and
    /// [`CACHE_ENTRIES`] of the others.
    fn new(two: usize, multi: usize) -> Caches<B> {
        Caches {
            ranges: Bounded::new(CACHE_ENTRIES),
            solves: Bounded::new(two),
            multi: Bounded::new(multi),
            fallbacks: Bounded::new(CACHE_ENTRIES),
            equity: Bounded::new(64),
        }
    }
}

/// How a decision is played.
enum Decide<B: Bucketer + Sync + Send> {
    /// By Mark 3: before the flop, or in a round it plays.
    Blueprint,
    /// By Mark 3 in a searched round: a bound left the round's solve short of its minimum.
    Fallback,
    /// By Mark 3 in a searched round: the solve failed otherwise.
    Unsolved,
    /// By Mark 3 on a multiway flop past its subgame's leaves.
    PastLeaf,
    Search(Plan),
    Multi(MultiPlan<B>),
}

/// Mark 3's buckets: how a multiway solve knows a hand in the rounds after its first (1.4).
pub struct Mark3Hands<B>(pub Arc<TableBlueprint<B>>);

impl<B: Bucketer + Sync + Send> LaterHands for Mark3Hands<B> {
    fn hand_id(&self, hole: [Card; 2], board: &[Card]) -> u32 {
        let b = self.0.game().bucketer().bucket(hole, board);
        assert!(b < 1 << 20, "a bucket id past 2^20");
        b as u32
    }
}

/// Mark 3 as the rollouts play it from a multiway subgame's leaves (1.4): its play, without
/// counting the rollouts' draws as its decisions ([`TableBlueprint::action_probs_uncounted`]).
pub struct Mark3Rollouts<B>(pub Arc<TableBlueprint<B>>);

impl<B: Bucketer + Sync + Send> Strategy for Mark3Rollouts<B> {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        self.0.action_probs_uncounted(public, hole, out)
    }

    fn action_prob_for_range(
        &self,
        public: &PublicState<'_>,
        action: Action,
        hands: &[[Card; 2]],
        out: &mut [f64],
    ) {
        self.0.action_prob_for_range(public, action, hands, out)
    }
}

/// A multiway round's solve (S4b), and what its re-solves keep.
pub struct MultiRound<B: Bucketer + Sync + Send> {
    pub solve: MultiSolve<Mark3Hands<B>>,
    /// The rung of the round's first solve, chosen on the round's tree without off-tree
    /// actions: its re-solves keep it, so the searcher's frozen decisions keep their actions.
    pub rung: Rung,
    pub depth: DepthRule,
    /// The round's off-tree actions added so far (1.6).
    pub extras: Vec<Extra>,
    /// The solver's settings, its seed made from the decision's public state.
    pub settings: MultiSettings,
    /// The solve's bounded run.
    pub run: MultiRun,
    pub play: MultiPlay,
}

impl<B: Bucketer + Sync + Send> MultiRound<B> {
    /// The strategy at decision `node` of the root's round with `combo`: the one the searcher
    /// plays when `own` ([`MultiPlay`]; a frozen decision's own), else the solve's
    /// ([`MultiSolve::strategy`]: a frozen decision's own, else the average).
    pub fn row(&self, node: u32, combo: usize, own: bool, out: &mut [f64]) {
        match self.play {
            MultiPlay::Final if own && self.solve.game().frozen(node).is_none() => {
                self.solve.current(node, combo, out)
            }
            _ => self.solve.strategy(node, combo, out),
        }
    }

    /// Whether the solve plays `combo` of its seat at decision `node` of the root's round: it
    /// was dealt, and met there. Otherwise Mark 3 plays it ([`Unplayed`]).
    pub fn met(&self, node: u32, combo: usize) -> bool {
        let game = self.solve.game();
        let seat = game.tree().node(node).seat as usize;
        let dealt = game.ranges().iter().any(|r| r.seat == seat && r.weight(combo) > 0.0);
        dealt && self.solve.solver().table().get(game.decision_key(node, combo)).is_some()
    }

    /// The searcher's decision `node` frozen to the strategy it played there, for every
    /// combo: what the round's next solve keeps (1.6).
    pub fn freeze(&self, node: u32) -> Frozen {
        if self.play == MultiPlay::Average {
            return self.solve.freeze(node);
        }
        let tree = self.solve.tree();
        let m = tree.num_actions(node);
        let mut probs = vec![0.0; crate::cards::NUM_COMBOS * m];
        for (c, row) in probs.chunks_exact_mut(m).enumerate() {
            self.row(node, c, true, row);
        }
        Frozen {
            path: tree.path(node),
            actions: tree.actions(node).collect(),
            probs,
        }
    }

    /// Every seat's range in `ranges` (at the round's root) after the round's real `actions`
    /// (1.5): the actor's weights times [`MultiRound::row`] of the action, the searcher in
    /// seat `me` by what it played, a range the update would leave without weight kept as it
    /// was. Stops at the first action not in the root's round of the tree and returns how
    /// many it took. With the average played this is [`MultiSolve::ranges_after`].
    pub fn ranges_after(&self, ranges: &mut TableRanges, me: usize, actions: &[Action]) -> usize {
        let tree = self.solve.tree();
        let mut at = 0u32;
        let mut row = Vec::new();
        for (k, &a) in actions.iter().enumerate() {
            let Some((i, child)) = self.step(at, a) else {
                return k;
            };
            let seat = tree.node(at).seat as usize;
            row.resize(tree.num_actions(at), 0.0);
            let w = ranges.seat_mut(seat);
            let updated: Vec<f64> = w
                .iter()
                .enumerate()
                .map(|(c, &x)| {
                    if x == 0.0 {
                        return 0.0;
                    }
                    self.row(at, c, seat == me, &mut row);
                    x * row[i]
                })
                .collect();
            if updated.iter().any(|&x| x > 0.0) {
                w.copy_from_slice(&updated);
            }
            at = child;
        }
        actions.len()
    }

    /// The real `action` at decision `at` of the root's round, as [`MultiRound::ranges_after`]
    /// reads it: its index among the node's actions and the child it leads to, or `None` when
    /// `at` isn't a decision of the root's round or the action isn't one of the tree's there.
    pub fn step(&self, at: u32, action: Action) -> Option<(usize, u32)> {
        let tree = self.solve.tree();
        let n = tree.node(at);
        if n.kind != multi::Kind::Decision || n.street != tree.state(0).street() {
            return None;
        }
        let here: Vec<Action> = tree.actions(at).collect();
        let i = find_action(tree.state(at), &here, action)?;
        Some((i, tree.child(at, i)))
    }
}

/// Why a multiway solve doesn't play a hand (Mark 3 plays it).
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Unplayed {
    /// Under the prune: never dealt.
    Pruned,
    /// Dealt, but never to this decision.
    Unmet,
}

/// A decision played from a multiway round's solve: its node and the searcher's seat.
pub struct MultiPlan<B: Bucketer + Sync + Send> {
    pub round: Arc<MultiRound<B>>,
    pub node: u32,
    pub seat: usize,
}

impl<B: Bucketer + Sync + Send> MultiPlan<B> {
    /// The probabilities the searcher plays with `hole` at `public` ([`MultiRound::row`],
    /// actions made legal and merged as Phase 7's agent does), or why the solve doesn't play
    /// the hand (Mark 3 plays it then).
    pub fn probs(
        &self,
        public: &PublicState<'_>,
        hole: [Card; 2],
        out: &mut ActionProbs,
    ) -> Result<(), Unplayed> {
        let c = combo_index(hole[0], hole[1]);
        let solve = &self.round.solve;
        let dealt = solve
            .game()
            .ranges()
            .iter()
            .find(|r| r.seat == self.seat)
            .is_some_and(|r| r.weight(c) > 0.0);
        if !dealt {
            return Err(Unplayed::Pruned);
        }
        let key = solve.game().decision_key(self.node, c);
        if solve.solver().table().get(key).is_none() {
            return Err(Unplayed::Unmet);
        }
        let tree = solve.tree();
        let actions: Vec<Action> = tree.actions(self.node).collect();
        let mut row = vec![0.0; actions.len()];
        self.round.row(self.node, c, true, &mut row);
        let legal = public.legal_actions();
        let mut merged: Vec<(Action, f64)> = Vec::with_capacity(actions.len());
        for (&a, &p) in actions.iter().zip(&row) {
            if p <= 0.0 {
                continue;
            }
            let a = legalize_with(&legal, a);
            match merged.iter_mut().find(|(b, _)| *b == a) {
                Some(slot) => slot.1 += p,
                None => merged.push((a, p)),
            }
        }
        let total: f64 = merged.iter().map(|x| x.1).sum();
        if total <= 0.0 {
            return Err(Unplayed::Unmet);
        }
        for (a, p) in merged {
            out.push(a, p / total);
        }
        Ok(())
    }
}

/// A solve's seed, from the key of the decision it is run for: a solve depends only on its
/// public state and settings (1.4), so a match repeats.
fn seed_of(key: &str) -> u64 {
    key.bytes().fold(0xcbf2_9ce4_8422_2325u64, |h, b| {
        (h ^ b as u64).wrapping_mul(0x0100_0000_01b3)
    })
}

/// The work of the solves one decision ran.
#[derive(Default)]
struct Tally {
    work: AtomicU64,
}

/// Mark 4: Mark 3 before the flop, a search of every round after it (see the module notes).
pub struct Search6<B: Bucketer + Sync + Send = Arc<Buckets>> {
    pub bp: Arc<TableBlueprint<B>>,
    /// The leaf tables of Mark 3's two-player turn starts, for the flop of a pot of two
    /// (without them its leaves are checked down).
    pub leaf: Option<Arc<LeafTables>>,
    /// The cells the leaf tables were built with ([`crate::cells`], design B), through which
    /// the flop solve reads a hand's flop bucket at its leaves ([`WithCells`]); `None`: the
    /// tables are on Mark 3's own flop buckets, as before.
    pub cells: Option<Cells>,
    pub settings: SixSettings,
    /// The preflop search of pots of two, playing every decision before the flop
    /// ([`Search6::with_preflop`]); `None` (the default): Mark 3 plays them. Its solves are
    /// recorded by its own `keep_records` and counted by its own counts.
    pub preflop: Option<TablePreflop<B>>,
    /// The base share of every seat for [`crate::grow`] ([`Search6::knowing`]); `None`: nobody
    /// is known.
    bases: Option<Vec<f64>>,
    caches: Mutex<Caches<B>>,
    /// Reads only the other seats' ranges right ([`Search6::reading_others`]).
    others_only: bool,
    /// Which hands it searches ([`Search6::with_flops`]).
    flops: Flops,
    /// Whether it searches the flop, the turn, the river ([`Search6::with_streets`]).
    streets: [bool; 3],
    /// How many solves of pots of two the cache keeps ([`Search6::with_two_cache`];
    /// [`CACHE_ENTRIES`] by default).
    two_cache: usize,
    /// How many multiway rounds the cache keeps ([`Search6::with_multi_cache`];
    /// [`CACHE_ENTRIES`] by default).
    multi_cache: usize,
    records: Mutex<Vec<SolveRecord>>,
    counts: Mutex<LimitCounts>,
    /// Keep a record of every solve (for the timing report).
    pub keep_records: bool,
}

/// The fewest multiway rounds [`Search6::with_multi_cache`] keeps: the memory probe's count
/// (`docs/research/runs/phase8b/leaf_load/memprobe/`, every cache at 8 entries, the same deal
/// rows bit for bit).
pub const MIN_MULTI_CACHE: usize = 8;

impl Search6<Arc<Buckets>> {
    /// The agent for Mark 3's strategy file (its bucket tables from `tables`, else the folder
    /// the file names) with the leaf tables of its pots of two: `leaf`, else `<file>.leaf`.
    /// The leaf tables must be there and built from this file: without them every flop of a
    /// pot of two would be searched with its leaves checked down, and a run meant to measure
    /// Mark 4 would measure something weaker. `read` is the blueprint's reading of real
    /// actions (`blueprint::ReadRules`: R0's `never-all-in`, ROADMAP 4.1 item 2), in its play
    /// and in every range it reads; `load` reads the strategy file and the leaf tables whole
    /// or maps them (the same play either way). Tables built with cells are refused here:
    /// [`Search6::open_with_cells`] reads them.
    pub fn open(
        strategy: &Path,
        tables: Option<&Path>,
        leaf: Option<&Path>,
        read: ReadRules,
        settings: SixSettings,
        load: Load,
    ) -> std::io::Result<Search6> {
        Search6::open_with_cells(strategy, tables, leaf, None, read, settings, load)
    }

    /// [`Search6::open`], with the leaf tables' cells (design B, `leaf-cells=DIR` in a
    /// `search6:` name): `cells` the folder of the cell tables ([`load_leaf_cells`]: checked
    /// to be built over Mark 3's own turn table), or `None` for tables on Mark 3's own flop
    /// buckets. The tables must have been built with exactly these cells, or without cells
    /// when none are given, and must agree with Mark 3 on storage ([`check_storage`]): both
    /// are checked on the tables' header, before they load.
    pub fn open_with_cells(
        strategy: &Path,
        tables: Option<&Path>,
        leaf: Option<&Path>,
        cells: Option<&Path>,
        read: ReadRules,
        settings: SixSettings,
        load: Load,
    ) -> std::io::Result<Search6> {
        Search6::open_with_leaf_of(strategy, tables, leaf, None, cells, read, settings, load)
    }

    /// [`Search6::open_with_cells`] with leaf tables built from another strategy file, `leaf_of`
    /// (`leaf-of=FILE` in a `search6:` name; `None`: from `strategy` itself, any others are refused).
    /// That file must have the same tree and the same card tables ([`same_game`]), and the leaf tables
    /// must have been built from exactly it.
    #[allow(clippy::too_many_arguments)]
    pub fn open_with_leaf_of(
        strategy: &Path,
        tables: Option<&Path>,
        leaf: Option<&Path>,
        leaf_of: Option<&Path>,
        cells: Option<&Path>,
        read: ReadRules,
        settings: SixSettings,
        load: Load,
    ) -> std::io::Result<Search6> {
        let invalid = |e: String| std::io::Error::new(std::io::ErrorKind::InvalidInput, e);
        settings.two.check_rake().map_err(invalid)?;
        if settings.two.preflop.is_some() {
            return Err(invalid(
                "the heads-up preflop search (`two.preflop`) isn't the six-max one: turn the \
                 table's preflop search on with `with_preflop` (`preflop=two` in a name)"
                    .into(),
            ));
        }
        let source = leaf_of.unwrap_or(strategy);
        if leaf_of.is_some() {
            same_game(strategy, source)?;
        }
        let path = leaf
            .map(Path::to_path_buf)
            .unwrap_or_else(|| leaf_path(source));
        let none = || {
            std::io::Error::new(
                std::io::ErrorKind::NotFound,
                format!(
                    "{}: no leaf tables for this strategy file's pots of two (`search leaf`)",
                    path.display()
                ),
            )
        };
        if !path.exists() {
            return Err(none());
        }
        // Mark 3 first: its storage groups and its tables decide which leaf tables it reads.
        let bp = Arc::new(TableBlueprint::open(strategy, tables, load)?.with_read_rules(read));
        let cells = match cells {
            Some(dir) => Some(load_leaf_cells(dir, bp.game().bucketer().info())?),
            None => None,
        };
        let groups = bp.game().group_map().map(|m| &**m);
        let storage = |h: &Header| check_storage(h, groups, cells.as_ref());
        let Some(tables_loaded) =
            load_tables(&path, source, Start::Turn, &settings.two, load, &storage)?
        else {
            return Err(none());
        };
        Ok(Search6::new_with_cells(
            bp,
            Some(tables_loaded),
            cells,
            settings,
        ))
    }

    /// The agent that searches `streets`, not the flop ([`Search6::with_streets`]), or the flop with leaf values worked
    /// out on the spot ([`Settings::live`]): it never reads leaf tables, so it opens none.
    pub fn open_without_leaf(
        strategy: &Path,
        tables: Option<&Path>,
        streets: [bool; 3],
        read: ReadRules,
        settings: SixSettings,
        load: Load,
    ) -> std::io::Result<Search6> {
        let invalid = |e: String| std::io::Error::new(std::io::ErrorKind::InvalidInput, e);
        settings.two.check_rake().map_err(invalid)?;
        if streets[0] && settings.two.live.is_none() {
            return Err(invalid("a searched flop needs leaf tables, or leaf values on the spot (live=)".into()));
        }
        let bp = Arc::new(TableBlueprint::open(strategy, tables, load)?.with_read_rules(read));
        Ok(Search6::new(bp, None, settings).with_streets(streets))
    }

    /// [`Search6::with_preflop`] with the preflop leaf tables of `strategy` (this agent's
    /// file), `<file>.pfleaf`, read or mapped as `load` says. They must be there and built
    /// from this file (`search leaf --start flop`): without them the preflop search would
    /// play Mark 3, and a run meant to measure it would measure the agent without it.
    pub fn open_preflop(
        self,
        strategy: &Path,
        settings: TablePreflopSettings,
        load: Load,
    ) -> std::io::Result<Search6> {
        let leaf = preflop_leaf_for(
            strategy,
            &settings,
            load,
            self.bp.game().group_map().map(|m| &**m),
        )?;
        self.with_preflop(leaf, settings)
            .map_err(|e| std::io::Error::new(std::io::ErrorKind::InvalidData, e))
    }
}

/// An error unless the strategy files `a` and `b` are of one game: the same tree at the same stakes,
/// on the same card tables. Their training may differ.
fn same_game(a: &Path, b: &Path) -> std::io::Result<()> {
    let (x, y) = (StrategyFile::read_header(a)?, StrategyFile::read_header(b)?);
    let cards = |h: &blueprint::Header| h.tables.as_ref().map(|t| (t.buckets, t.checksums.clone()));
    if x.game == y.game && cards(&x) == cards(&y) {
        return Ok(());
    }
    let what = if x.game == y.game { "card tables" } else { "tree" };
    let text = format!("{}: another {what} than {}, so its leaf tables can't be used", b.display(), a.display());
    Err(std::io::Error::new(std::io::ErrorKind::InvalidData, text))
}

/// The cell tables in `dir` ([`Cells::load`]) for a blueprint trained on `blueprint` tables:
/// refused unless their flop table was built over the blueprint's own turn table
/// ([`Cells::check_chain`]). What `leaf-cells=DIR` loads ([`Search6::open_with_cells`]).
pub fn load_leaf_cells(dir: &Path, blueprint: &TablesInfo) -> std::io::Result<Cells> {
    let bad = |e: String| {
        std::io::Error::new(
            std::io::ErrorKind::InvalidData,
            format!("leaf cells {}: {e}", dir.display()),
        )
    };
    let cells = Cells::load(dir).map_err(|e| bad(e.to_string()))?;
    cells.check_chain(blueprint).map_err(bad)?;
    Ok(cells)
}

impl<B: Bucketer + Sync + Send + 'static> Search6<B> {
    /// The agent on a loaded Mark 3 and its leaf tables (none: the flop's leaves of a pot of
    /// two are checked down), built on Mark 3's own flop buckets. Panics for tables that
    /// disagree with Mark 3 on storage or were built with cells ([`check_storage`]), as for
    /// tables of the wrong lanes or rake.
    pub fn new(
        bp: Arc<TableBlueprint<B>>,
        leaf: Option<Arc<LeafTables>>,
        settings: SixSettings,
    ) -> Search6<B> {
        Search6::new_with_cells(bp, leaf, None, settings)
    }

    /// [`Search6::new`] with the cells the leaf tables were built with (`None`: Mark 3's own
    /// flop buckets): the flop solve reads a hand's flop bucket at its leaves from them
    /// ([`WithCells`]). Panics unless the tables were built with exactly these cells (or
    /// without cells when none are given) and agree with Mark 3 on storage
    /// ([`check_storage`]), and for cells without tables.
    pub fn new_with_cells(
        bp: Arc<TableBlueprint<B>>,
        leaf: Option<Arc<LeafTables>>,
        cells: Option<Cells>,
        settings: SixSettings,
    ) -> Search6<B> {
        if let Err(e) = settings.two.check_rake() {
            panic!("{e}");
        }
        assert!(
            settings.two.preflop.is_none(),
            "the heads-up preflop search isn't the six-max one (`with_preflop`)"
        );
        if let Some(tables) = &leaf {
            if let Err(e) = crate::solve::check_lanes(tables.header.lanes, settings.two.leaf_choice)
            {
                panic!("{e}");
            }
            if let Err(e) = crate::solve::check_table_rake(&tables.header, &settings.two.rake) {
                panic!("{e}");
            }
            assert_eq!(
                tables.precision(),
                settings.two.leaf_values,
                "the leaf tables are held as the settings say"
            );
            if let Err(e) = check_storage(
                &tables.header,
                bp.game().group_map().map(|m| &**m),
                cells.as_ref(),
            ) {
                panic!("{e}");
            }
        } else {
            assert!(
                cells.is_none(),
                "cells index leaf tables: without tables there is nothing to read them in"
            );
        }
        Search6 {
            bp,
            leaf,
            cells,
            settings,
            preflop: None,
            bases: None,
            caches: Mutex::new(Caches::new(CACHE_ENTRIES, CACHE_ENTRIES)),
            others_only: false,
            flops: Flops::All,
            streets: [true; 3],
            two_cache: CACHE_ENTRIES,
            multi_cache: CACHE_ENTRIES,
            records: Mutex::new(Vec::new()),
            counts: Mutex::new(LimitCounts::default()),
            keep_records: false,
        }
    }

    /// The same searcher for one hand with players it knows: `bases` is the base share of every
    /// seat ([`crate::grow::Note::base`]). It shares the files and starts with empty caches, since
    /// what it solves depends on who sits where.
    pub fn knowing(&self, bases: Vec<f64>) -> Search6<B> {
        assert!(self.preflop.is_none(), "the preflop search reads nobody's notes");
        assert_eq!(bases.len(), self.bp.game().players());
        Search6 {
            bp: Arc::clone(&self.bp),
            leaf: self.leaf.clone(),
            cells: self.cells.clone(),
            settings: self.settings.clone(),
            preflop: None,
            bases: Some(bases),
            others_only: self.others_only,
            caches: Mutex::new(Caches::new(self.two_cache, self.multi_cache)),
            flops: self.flops,
            streets: self.streets,
            two_cache: self.two_cache,
            multi_cache: self.multi_cache,
            records: Mutex::new(Vec::new()),
            counts: Mutex::new(LimitCounts::default()),
            keep_records: false,
        }
    }

    /// Turns the preflop search of pots of two on (see the module notes): a [`TablePreflop`]
    /// on this agent's Mark 3 with `settings`, `leaf` its preflop leaf tables (flop starts,
    /// a cell a starting hand: `search leaf --start flop` on this agent's file). From the flop
    /// on the agent plays as without it, from the ranges its preflop play gives. An error
    /// for tables [`TablePreflop::new`] refuses.
    pub fn with_preflop(
        mut self,
        leaf: Arc<LeafTables>,
        settings: TablePreflopSettings,
    ) -> Result<Search6<B>, String> {
        self.preflop = Some(TablePreflop::new(
            Arc::clone(&self.bp),
            Some(leaf),
            Some(settings),
        )?);
        self.clear();
        Ok(self)
    }

    /// Another agent on the same loaded files and settings, with caches, counts and records
    /// of its own: it plays exactly as this one (L3's X instances at the places of an LBR6
    /// run share one blueprint).
    pub fn sibling(&self) -> Search6<B> {
        let mut s = Search6::new_with_cells(
            Arc::clone(&self.bp),
            self.leaf.clone(),
            self.cells.clone(),
            self.settings.clone(),
        );
        if let Some(pre) = &self.preflop {
            if let (Some(leaf), Some(settings)) = (&pre.leaf, &pre.settings) {
                s = s
                    .with_preflop(Arc::clone(leaf), settings.clone())
                    .expect("the same preflop search as the agent's");
                if let Some(p) = &mut s.preflop {
                    p.keep_records = pre.keep_records;
                }
            }
        }
        s.keep_records = self.keep_records;
        s
    }

    /// The preflop search where it plays: on, and before the flop.
    fn preflop_at(&self, public: &PublicState<'_>) -> Option<&TablePreflop<B>> {
        self.preflop
            .as_ref()
            .filter(|_| public.street() == Street::Preflop)
    }

    /// The records of the solves run since the last call (the preflop search's are its own,
    /// [`TablePreflop::take_records`]).
    pub fn take_records(&self) -> Vec<SolveRecord> {
        std::mem::take(&mut self.records.lock().unwrap())
    }

    /// What the limit did since the last call.
    pub fn take_counts(&self) -> LimitCounts {
        std::mem::take(&mut self.counts.lock().unwrap())
    }

    /// Counts a solve where it runs, whatever asked for it: a decision, a range query (LBR6's
    /// questions, a table's reading of the actions) or a look at a plan.
    fn count_solve(&self) {
        self.counts.lock().unwrap().solves += 1;
    }

    /// This searcher for the checks that look at the other seats' ranges alone (`search quality`,
    /// check B), with caches of its own. In a pot of two the others' actions are read by Mark 3 and only
    /// the searcher's own by its solves, so those solves are left out: the others' ranges stay the
    /// same to the bit, and the searcher's own is Mark 3's reading. Not for play. None with the preflop
    /// search, whose own reading a pot of three starts from.
    pub fn reading_others(&self) -> Option<Search6<B>> {
        self.preflop.is_none().then(|| Search6 {
            bp: Arc::clone(&self.bp),
            leaf: self.leaf.clone(),
            cells: self.cells.clone(),
            settings: self.settings.clone(),
            preflop: None,
            bases: self.bases.clone(),
            others_only: true,
            caches: Mutex::new(Caches::new(self.two_cache, self.multi_cache)),
            flops: self.flops,
            streets: self.streets,
            two_cache: self.two_cache,
            multi_cache: self.multi_cache,
            records: Mutex::new(Vec::new()),
            counts: Mutex::new(LimitCounts::default()),
            keep_records: false,
        })
    }

    /// Keeps at most `rounds` multiway rounds in the cache (at least [`MIN_MULTI_CACHE`]),
    /// first in, first out, instead of [`CACHE_ENTRIES`]; the caches start empty. A round's
    /// whole solve is kept for its re-solves (about 7 MB at k10), so the default's 1,024 can
    /// reach about 7 GB a process over a long run (the README's To do). The caches only save
    /// time: a round dropped is solved again from the same inputs, so the play is the same
    /// bit for bit (`tests/six_multi.rs`). An error under the minimum.
    pub fn with_multi_cache(mut self, rounds: usize) -> Result<Search6<B>, String> {
        if rounds < MIN_MULTI_CACHE {
            return Err(format!(
                "the multiway cache keeps at least {MIN_MULTI_CACHE} rounds, not {rounds}"
            ));
        }
        self.multi_cache = rounds;
        self.clear();
        Ok(self)
    }

    /// Keeps at most `solves` solves of pots of two in the cache (at least [`MIN_MULTI_CACHE`]), as
    /// [`Search6::with_multi_cache`] does for bigger pots and with the same promise: the play is the
    /// same bit for bit. A solve is a few MB, so the default's 1,024 reach several GB over a long match.
    pub fn with_two_cache(mut self, solves: usize) -> Result<Search6<B>, String> {
        if solves < MIN_MULTI_CACHE {
            return Err(format!("the cache keeps at least {MIN_MULTI_CACHE} solves, not {solves}"));
        }
        self.two_cache = solves;
        self.clear();
        Ok(self)
    }

    /// How many multiway rounds the cache keeps.
    pub fn multi_cache(&self) -> usize {
        self.multi_cache
    }

    /// Forget every cached range, solve and fallback (the preflop search's too).
    pub fn clear(&self) {
        *self.caches.lock().unwrap() = Caches::new(self.two_cache, self.multi_cache);
        if let Some(pre) = &self.preflop {
            pre.clear();
        }
    }

    /// How the round being played at `public` is played: `None` before the flop and in the
    /// rounds Mark 3 plays, else the subgame it is searched with.
    pub fn searched(&self, public: &PublicState<'_>) -> Option<Subgame> {
        self.searched_at(public, public.street())
    }

    /// The same for the round of `street`.
    fn searched_at(&self, public: &PublicState<'_>, street: Street) -> Option<Subgame> {
        if street > Street::Preflop && !self.streets[street_index(street)] {
            return None;
        }
        if self.flops != Flops::All && !self.flops.has(RoundRoot::at(public, Street::Flop)?.players()) {
            return None;
        }
        searched_round(public, street, self.settings.multiway)
    }

    /// This searcher, searching only the hands `flops` says: for a match about those hands alone. Two
    /// searchers that part only in big pots play the same moves in every other hand, so with both on
    /// [`Flops::Big`] their difference is what it is without, and the rest costs nothing.
    pub fn with_flops(mut self, flops: Flops) -> Search6<B> {
        self.flops = flops;
        self
    }

    /// This searcher, searching only these of the flop, the turn and the river: the others are the file's,
    /// in its play and in every range it reads. Only a searched flop looks anything up in the leaf tables, so
    /// without it none are needed ([`Search6::open_without_leaf`]).
    pub fn with_streets(mut self, streets: [bool; 3]) -> Search6<B> {
        self.streets = streets;
        self
    }

    /// Every seat's weights over the 1,326 combos at the start of the round of `street`, for
    /// the agent in seat `me` (see the module notes).
    pub fn round_ranges(
        &self,
        public: &PublicState<'_>,
        street: Street,
        me: usize,
    ) -> Arc<TableRanges> {
        self.ranges_within(public, street, me, None, None, &Tally::default())
    }

    /// [`Search6::round_ranges`] for the searcher holding `hole`: with the multiway fix's
    /// focus, the ranges after a searched multiway round depend on the hand
    /// ([`Search6::focus_hand`]); without it, [`Search6::round_ranges`].
    pub fn round_ranges_for(
        &self,
        public: &PublicState<'_>,
        street: Street,
        me: usize,
        hole: [Card; 2],
    ) -> Arc<TableRanges> {
        let hand = self.focus_hand(hole);
        self.ranges_within(public, street, me, hand, None, &Tally::default())
    }

    /// The searcher's hand as its solves see it: `Some(combo)` with the multiway fix's focus
    /// on (a multiway solve, and whatever reads one, depends on the hand), else `None`.
    pub fn focus_hand(&self, hole: [Card; 2]) -> Option<usize> {
        self.focus_on().then(|| combo_index(hole[0], hole[1]))
    }

    /// Whether the multiway fix's focus is on ([`MultiSix::focus`]).
    pub fn focus_on(&self) -> bool {
        matches!(self.settings.multiway, Multiway::Search(m) if m.focus)
    }

    /// The part of a cache key that names the searcher's hand `hand` for what is cached at
    /// the round of `street`: empty without the focus, or when nothing there depends on the
    /// hand. `multiway`: the round's own multiway solve (it always does); else the round's
    /// ranges and the solves of a pot of two, which do when a round before it was a searched
    /// multiway round.
    fn hand_tag(
        &self,
        public: &PublicState<'_>,
        street: Street,
        hand: Option<usize>,
        multiway: bool,
    ) -> String {
        let Some(c) = hand else {
            return String::new();
        };
        let before = || {
            [Street::Flop, Street::Turn]
                .into_iter()
                .filter(|s| s.index() < street.index())
                .any(|s| {
                    matches!(
                        self.searched_at(public, s),
                        Some(Subgame::Multiway(_))
                    )
                })
        };
        if multiway || before() {
            format!("h{c}|")
        } else {
            String::new()
        }
    }

    /// The ranges the searcher holding `hole` solves the round of `street` from: the one place
    /// a round's solves take them ([`crate::quality`] checks the same ones):
    /// [`Search6::round_ranges_for`], and in every opponent's the blind share
    /// ([`Settings::blind`]).
    pub fn start_ranges_for(
        &self,
        public: &PublicState<'_>,
        street: Street,
        me: usize,
        hole: [Card; 2],
    ) -> Arc<TableRanges> {
        let hand = self.focus_hand(hole);
        self.start_ranges(public, street, me, hand, None, &Tally::default())
    }

    fn start_ranges(
        &self,
        public: &PublicState<'_>,
        street: Street,
        me: usize,
        hand: Option<usize>,
        deadline: Option<Instant>,
        tally: &Tally,
    ) -> Arc<TableRanges> {
        let tracked = self.ranges_within(public, street, me, hand, deadline, tally);
        let two = &self.settings.two;
        if !two.guesses() || street == Street::Preflop {
            return tracked;
        }
        let evidence = two.grow.map(|g| {
            let len = street_start(public.history(), street);
            (g, grow::evidence(public, len, &*self.bp, &|_| None))
        });
        let share = |seat: usize| match &evidence {
            Some((g, e)) => grow::share(self.bases.as_ref().map_or(g.start, |b| b[seat]), e[seat]),
            None => two.blind,
        };
        let cut = match self.searched_at(public, street) {
            Some(Subgame::Multiway(_)) => self.multi_prune(),
            _ => two.prune,
        };
        let board = card_mask(board_at(public.board(), street));
        let mut mixed = (*tracked).clone();
        for seat in 0..mixed.players() {
            let w = mixed.seat_mut(seat);
            floor::prune(w, board, cut);
            if seat != me {
                floor::apply(w, &floor::uniform(), board, share(seat));
            }
        }
        Arc::new(mixed)
    }

    /// The cut on small weights in a pot of three or more ([`MultiSix::prune`]).
    fn multi_prune(&self) -> f64 {
        match self.settings.multiway {
            Multiway::Search(m) => m.prune,
            Multiway::Blueprint => 0.0,
        }
    }

    /// [`Search6::round_ranges`] for the searcher's `hand` ([`Search6::focus_hand`]), any
    /// solve it needs bounded by `deadline` and its work added to `tally`.
    fn ranges_within(
        &self,
        public: &PublicState<'_>,
        street: Street,
        me: usize,
        hand: Option<usize>,
        deadline: Option<Instant>,
        tally: &Tally,
    ) -> Arc<TableRanges> {
        let history = public.history();
        let k = format!(
            "R{me}|{}{}",
            self.hand_tag(public, street, hand, false),
            table_key(public, street_start(history, street), street)
        );
        if let Some(r) = self.caches.lock().unwrap().ranges.get(&k) {
            return r;
        }
        let r = Arc::new(self.compute_ranges(public, street, me, hand, deadline, tally));
        self.caches.lock().unwrap().ranges.insert(k, Arc::clone(&r));
        r
    }

    fn compute_ranges(
        &self,
        public: &PublicState<'_>,
        street: Street,
        me: usize,
        hand: Option<usize>,
        deadline: Option<Instant>,
        tally: &Tally,
    ) -> TableRanges {
        let Some(prev) = previous(street) else {
            return TableRanges::uniform(public.num_players());
        };
        let mut r = (*self.ranges_within(public, prev, me, hand, deadline, tally)).clone();
        let history = public.history();
        let cfg = config(public);
        let (mut from, to) = (street_start(history, prev), street_start(history, street));
        let searched = self.searched_at(public, prev);
        // In a searched multiway round every seat's actions are read by the searcher's last
        // solve there, as far as its tree and its play go; Mark 3 reads the rest.
        if let Some(Subgame::Multiway(_)) = searched {
            from += self.multiway_ranges(
                public,
                prev,
                me,
                hand,
                (from, to),
                &mut r,
                deadline,
                tally,
            );
        }
        // In a searched pot of two the searcher's own actions are read by its solves; before
        // the flop, with the preflop search on, by what it played.
        let own_by_solve = searched == Some(Subgame::TwoPlayer) && !self.others_only;
        let own = Own {
            agent: self,
            hand,
            deadline,
            tally,
        };
        let own_preflop = match &self.preflop {
            Some(pre) if prev == Street::Preflop => Some(OwnPreflop { pre, bp: &self.bp }),
            _ => None,
        };
        let mut state = rebuild(&cfg, &history[..from], public.board());
        for m in &history[from..to] {
            let before = PublicState::new(&state);
            let model: &dyn ActionModel = if m.seat as usize != me {
                &*self.bp
            } else if own_by_solve {
                &own
            } else if let Some(p) = &own_preflop {
                p
            } else {
                &*self.bp
            };
            r.update(&before, m.action, model);
            state
                .apply(m.action)
                .expect("the public history is legal in its own table");
        }
        r.remove_cards(board_at(public.board(), street));
        r
    }

    /// `ranges` (at the start of the multiway round of `street`, whose actions are
    /// `history[from..to]`) after the round's actions as the searcher's last solve there reads
    /// them ([`MultiRound::ranges_after`]): the solve of its last decision played from a
    /// solve, through that decision and the others' actions after it, up to its next
    /// decision (played by Mark 3: a bound, a failed solve or past the leaves) or the first
    /// action not in the solve's round. Returns how many actions that took (none without
    /// such a decision).
    #[allow(clippy::too_many_arguments)]
    fn multiway_ranges(
        &self,
        public: &PublicState<'_>,
        street: Street,
        me: usize,
        hand: Option<usize>,
        (from, to): (usize, usize),
        ranges: &mut TableRanges,
        deadline: Option<Instant>,
        tally: &Tally,
    ) -> usize {
        match self.multiway_reader(public, street, me, hand, (from, to), deadline, tally) {
            Some((round, end)) => {
                let actions: Vec<Action> = public.history()[from..end].iter().map(|m| m.action).collect();
                round.ranges_after(ranges, me, &actions)
            }
            None => 0,
        }
    }

    /// The solve that reads the searched multiway round of `street` for the searcher in seat
    /// `me` ([`Search6::round_ranges`]): the round's solve at the searcher's last decision
    /// there played from one, and the end of what it reads (the searcher's next decision,
    /// played by Mark 3, or the round's end), as an index into the public history. `None`
    /// when the round isn't a searched multiway round or no decision of the searcher's in it
    /// was played from a solve. L3's X reads the round by it as S does (DESIGN 5.2). Without
    /// the searcher's hand: not with the multiway fix's focus (`adapt=on` refuses it).
    pub fn multiway_reading(
        &self,
        public: &PublicState<'_>,
        street: Street,
        me: usize,
    ) -> Option<(Arc<MultiRound<B>>, usize)> {
        if !matches!(self.searched_at(public, street), Some(Subgame::Multiway(_))) {
            return None;
        }
        let history = public.history();
        let from = street_start(history, street);
        let to = match Street::ALL.get(street.index() + 1) {
            Some(&next) => street_start(history, next),
            None => history.len(),
        };
        self.multiway_reader(public, street, me, None, (from, to), None, &Tally::default())
    }

    #[allow(clippy::too_many_arguments)]
    fn multiway_reader(
        &self,
        public: &PublicState<'_>,
        street: Street,
        me: usize,
        hand: Option<usize>,
        (from, to): (usize, usize),
        deadline: Option<Instant>,
        tally: &Tally,
    ) -> Option<(Arc<MultiRound<B>>, usize)> {
        let history = public.history();
        let cfg = config(public);
        let mine: Vec<usize> = (from..to)
            .filter(|&i| history[i].seat as usize == me)
            .collect();
        for (j, &i) in mine.iter().enumerate().rev() {
            let state = rebuild(&cfg, &history[..i], board_at(public.board(), street));
            if let Decide::Multi(plan) =
                self.decide(&PublicState::new(&state), hand, deadline, tally)
            {
                return Some((plan.round, mine.get(j + 1).copied().unwrap_or(to)));
            }
        }
        None
    }

    pub(crate) fn equity(&self, flop: &[Card], combos: [&[usize]; 2]) -> Arc<Equity> {
        let mut k = String::new();
        for c in flop {
            k.push_str(&format!("{c}."));
        }
        let h = combos
            .iter()
            .flat_map(|l| l.iter())
            .fold(0xcbf2_9ce4_8422_2325u64, |h, &c| {
                (h ^ c as u64).wrapping_mul(0x0100_0000_01b3)
            });
        k.push_str(&format!("{h:x}/{}/{}", combos[0].len(), combos[1].len()));
        if let Some(e) = self.caches.lock().unwrap().equity.get(&k) {
            return e;
        }
        let e = Arc::new(match flop.len() {
            4 => crate::equity::turn_equity(flop, combos),
            _ => flop_equity(flop, combos),
        });
        self.caches.lock().unwrap().equity.insert(k, Arc::clone(&e));
        e
    }

    /// The solve and node for the decision at `public` (the player to act searching) in a
    /// pot of two, or `None` when it isn't played from one: before the flop, in a round Mark
    /// 3 or the multiway solver plays, when a bound left the round's solve short (the limit),
    /// or when the round can't be solved.
    /// Without the searcher's hand: with the multiway fix's focus, [`Search6::plan_for`] is
    /// what the agent plays.
    pub fn plan(&self, public: &PublicState<'_>) -> Option<Plan> {
        match self.decide(public, None, None, &Tally::default()) {
            Decide::Search(plan) => Some(plan),
            _ => None,
        }
    }

    /// [`Search6::plan`] for the searcher holding `hole` (the same without the focus).
    pub fn plan_for(&self, public: &PublicState<'_>, hole: [Card; 2]) -> Option<Plan> {
        match self.decide(public, self.focus_hand(hole), None, &Tally::default()) {
            Decide::Search(plan) => Some(plan),
            _ => None,
        }
    }

    /// [`Search6::plan`] for a multiway round ([`Multiway::Search`]): the round's solve and
    /// the decision's node in it. Without the searcher's hand: with the multiway fix's focus,
    /// [`Search6::multi_plan_for`] is what the agent plays.
    pub fn multi_plan(&self, public: &PublicState<'_>) -> Option<MultiPlan<B>> {
        match self.decide(public, None, None, &Tally::default()) {
            Decide::Multi(plan) => Some(plan),
            _ => None,
        }
    }

    /// [`Search6::multi_plan`] for the searcher holding `hole`: with the focus, the solve
    /// focused on that hand (the same without the focus).
    pub fn multi_plan_for(&self, public: &PublicState<'_>, hole: [Card; 2]) -> Option<MultiPlan<B>> {
        match self.decide(public, self.focus_hand(hole), None, &Tally::default()) {
            Decide::Multi(plan) => Some(plan),
            _ => None,
        }
    }

    /// How the decision at `public` is played by the searcher with `hand`
    /// ([`Search6::focus_hand`]), any solve it runs bounded by the limit and `deadline`, its
    /// work added to `tally`.
    fn decide(
        &self,
        public: &PublicState<'_>,
        hand: Option<usize>,
        deadline: Option<Instant>,
        tally: &Tally,
    ) -> Decide<B> {
        match (self.searched(public), self.settings.multiway) {
            (Some(Subgame::TwoPlayer), _) => self.decide_two(public, hand, deadline, tally),
            (Some(Subgame::Multiway(_)), Multiway::Search(m)) => {
                self.decide_multi(public, &m, hand, deadline, tally)
            }
            _ => Decide::Blueprint,
        }
    }

    /// [`Search6::decide`] in a pot of two: Phase 7's search (the module notes).
    fn decide_two(
        &self,
        public: &PublicState<'_>,
        hand: Option<usize>,
        deadline: Option<Instant>,
        tally: &Tally,
    ) -> Decide<B> {
        let Some(me) = public.current_player() else {
            return Decide::Blueprint;
        };
        let street = public.street();
        let history = public.history();
        let cfg = config(public);
        let start = street_start(history, street);
        let actions: Vec<Action> = history[start..].iter().map(|m| m.action).collect();
        let mine: Vec<usize> = (0..actions.len())
            .filter(|&k| history[start + k].seat as usize == me)
            .chain(std::iter::once(actions.len()))
            .collect();
        let start_state = rebuild(&cfg, &history[..start], public.board());
        let seats = pot_seats(&start_state);
        let player = player_of(&start_state, me);
        let menus = self.bp.game().menus();
        let mut prev: Option<Arc<StreetSolve>> = None;
        let mut frozen: Vec<(Vec<Action>, Vec<f32>)> = Vec::new();
        let tag = self.hand_tag(public, street, hand, false);
        for &k in &mine {
            let ck = format!("S{me}|{tag}{}", table_key(public, start + k, street));
            let (cached, fell_back) = {
                let c = self.caches.lock().unwrap();
                (c.solves.get(&ck), c.fallbacks.get(&ck).is_some())
            };
            // A round a bound left to Mark 3 stays with it: no solve has the frozen
            // strategy of the decision it played.
            if fell_back {
                return Decide::Fallback;
            }
            let solve = match cached {
                Some(s) => s,
                None => {
                    let s = match &prev {
                        Some(p) if p.tree.walk(&actions[..k]).is_ok() => Arc::clone(p),
                        _ => {
                            let Some(extras) = extras_for(
                                &start_state,
                                menus,
                                prev.as_ref().map(|p| p.extras.clone()).unwrap_or_default(),
                                &actions[..k],
                            ) else {
                                return Decide::Unsolved;
                            };
                            let ranges =
                                self.start_ranges(public, street, me, hand, deadline, tally);
                            let weights = [ranges.seat(seats[0]), ranges.seat(seats[1])];
                            let inputs = Inputs {
                                start: &start_state,
                                board: board_at(public.board(), street),
                                weights,
                                extras,
                                frozen: frozen.clone(),
                                searcher: player,
                            };
                            let solve_extras = Extras {
                                bound: self.settings.limit.bound(street, deadline),
                                ..Extras::default()
                            };
                            self.count_solve();
                            let solved = match self.solve_two(
                                &inputs,
                                &self.settings.two,
                                &solve_extras,
                            ) {
                                Ok(solved) => solved,
                                Err(e) if e.is_bound() => {
                                    self.caches.lock().unwrap().fallbacks.insert(ck, true);
                                    return Decide::Fallback;
                                }
                                Err(_) => return Decide::Unsolved,
                            };
                            tally.work.fetch_add(solved.work, Relaxed);
                            if self.keep_records {
                                self.records.lock().unwrap().push(SolveRecord {
                                    street,
                                    ms: solved.ms,
                                    iterations: solved.iterations,
                                    exploitability: solved.exploitability,
                                    nash_conv: 2.0 * solved.exploitability,
                                    raked: !self.settings.two.rake.is_none(),
                                    combos: [solved.combos[0].len(), solved.combos[1].len()],
                                    resolve: prev.is_some(),
                                    solver_nodes: solved.solver_nodes,
                                });
                            }
                            Arc::new(solved)
                        }
                    };
                    self.caches
                        .lock()
                        .unwrap()
                        .solves
                        .insert(ck, Arc::clone(&s));
                    s
                }
            };
            if k < actions.len() {
                let Ok(node) = solve.tree.walk(&actions[..k]) else {
                    return Decide::Unsolved;
                };
                frozen.push((
                    solve.tree.nodes[node].path.clone(),
                    solve.strategy[node].clone(),
                ));
            }
            prev = Some(solve);
        }
        let Some(solve) = prev else {
            return Decide::Unsolved;
        };
        let Ok(node) = solve.tree.walk(&actions) else {
            return Decide::Unsolved;
        };
        match &solve.tree.nodes[node].kind {
            Kind::Decision { player: p, .. } if *p == player => Decide::Search(Plan {
                solve,
                node,
                player,
            }),
            _ => Decide::Unsolved,
        }
    }

    /// One solve of a round of a pot of two: `inputs` with this agent's menus, leaf tables,
    /// cells and cached equities, under `settings`.
    pub(crate) fn solve_two(
        &self,
        inputs: &Inputs<'_>,
        settings: &Settings,
        extras: &Extras<'_>,
    ) -> Result<StreetSolve, crate::solve::SolveError> {
        let eq = |f: &[Card], c: [&[usize]; 2]| self.equity(f, c);
        // With cells, a hand's flop bucket at the flop's leaves is its cell, as the tables
        // were built.
        let with_cells;
        let leaf_bp: &dyn LeafBlueprint = match &self.cells {
            Some(cells) => {
                with_cells = WithCells {
                    blueprint: &*self.bp,
                    cells,
                };
                &with_cells
            }
            None => &*self.bp,
        };
        let (leaf, menus) = (self.leaf.as_deref(), self.bp.game().menus());
        if settings.live.is_some() || settings.live_turn.is_some() {
            let extras = Extras { live: Some(&*self.bp), ..*extras };
            return solve_street_with(leaf_bp, leaf, &extras, menus, settings, inputs, Some(&eq));
        }
        solve_street_with(leaf_bp, leaf, extras, menus, settings, inputs, Some(&eq))
    }

    /// One solve of a multiway round: `spot` on `rung` with the settings `m`, focused on
    /// `focus` (the searcher's seat and hand), its seed `seed`, within `bound`. The leaves are
    /// played out by Mark 3. `None` when the round can't be solved.
    pub(crate) fn solve_multi(
        &self,
        m: &MultiSix,
        spot: &MultiSpot<'_>,
        rung: &Rung,
        focus: Option<(usize, usize)>,
        seed: u64,
        bound: &MultiBound,
    ) -> Option<MultiRound<B>> {
        let budget = m.iterations[street_index(spot.start.street())];
        let rollout: Arc<dyn Rollout> = Arc::new(StrategyRollout::new(Arc::new(Mark3Rollouts(
            Arc::clone(&self.bp),
        ))));
        let spot = MultiSpot {
            start: spot.start,
            board: spot.board,
            ranges: spot.ranges.clone(),
            extras: spot.extras,
            depth: spot.depth,
            rollout: Some(rollout),
            frozen: spot.frozen,
        };
        let settings = MultiSettings {
            iterations: budget,
            batch: m.batch,
            threads: m.threads,
            seed,
            prune: if self.settings.two.guesses() { 0.0 } else { m.prune },
            ..MultiSettings::default()
        };
        // The row updates are counted for the report (they change nothing).
        let fix = MultiFix {
            focus,
            keys: m.keys,
            count: true,
        };
        let later = Mark3Hands(Arc::clone(&self.bp));
        let mut solve = MultiSolve::new_with(&spot, &rung.menus, later, &settings, &fix).ok()?;
        self.count_solve();
        let run = solve.run_bounded(budget, bound);
        Some(MultiRound {
            solve,
            rung: rung.clone(),
            depth: spot.depth,
            extras: spot.extras.to_vec(),
            settings,
            run,
            play: m.play,
        })
    }

    /// [`Search6::decide`] in a multiway round (1.4 to 1.7): at the searcher's first decision
    /// of the round, the round solved from its start on the widest rung that fits; later
    /// decisions reuse the solve while every action is in its tree; an action that isn't is
    /// added where it was made and the round solved again from its start on the same rung,
    /// the searcher's earlier decisions frozen to what it played. Each solve's iterations are
    /// its street's budget under the limit's cap and clock; one stopped short of its minimum
    /// leaves the round to Mark 3.
    fn decide_multi(
        &self,
        public: &PublicState<'_>,
        m: &MultiSix,
        hand: Option<usize>,
        deadline: Option<Instant>,
        tally: &Tally,
    ) -> Decide<B> {
        let Some(me) = public.current_player() else {
            return Decide::Blueprint;
        };
        let street = public.street();
        let history = public.history();
        let cfg = config(public);
        let start = street_start(history, street);
        let start_state = rebuild(&cfg, &history[..start], public.board());
        let players = RoundRoot::from_state(&start_state, street, start).players();
        let depth = m.depth(street, players);
        let actions: Vec<Action> = history[start..].iter().map(|m| m.action).collect();
        // A leaf right after the flop's second raise: the decisions after it are past the
        // round's subgame (1.2).
        let raises = actions
            .iter()
            .filter(|a| matches!(a, Action::RaiseTo(_)))
            .count();
        if depth.raises.is_some_and(|r| raises >= r) {
            return Decide::PastLeaf;
        }
        let mine: Vec<usize> = (0..actions.len())
            .filter(|&k| history[start + k].seat as usize == me)
            .chain(std::iter::once(actions.len()))
            .collect();
        let mut prev: Option<Arc<MultiRound<B>>> = None;
        let mut frozen: Vec<Frozen> = Vec::new();
        let tag = self.hand_tag(public, street, hand, true);
        for &k in &mine {
            let ck = format!("M{me}|{tag}{}", table_key(public, start + k, street));
            let (cached, fell_back) = {
                let c = self.caches.lock().unwrap();
                (c.multi.get(&ck), c.fallbacks.get(&ck).is_some())
            };
            if fell_back {
                return Decide::Fallback;
            }
            let round = match cached {
                Some(r) => r,
                None => {
                    let r = match &prev {
                        Some(p) if p.solve.tree().walk(&actions[..k]).is_ok() => Arc::clone(p),
                        _ => {
                            let (rung, extras) = match &prev {
                                Some(p) => (p.rung.clone(), p.extras.clone()),
                                None => (choose(&start_state, &[], depth).rung, Vec::new()),
                            };
                            let Some(extras) = multi::extras_for(
                                &start_state,
                                &rung.menus,
                                depth,
                                extras,
                                &actions[..k],
                            ) else {
                                return Decide::Unsolved;
                            };
                            let ranges =
                                self.start_ranges(public, street, me, hand, deadline, tally);
                            let spot = MultiSpot {
                                start: &start_state,
                                board: board_at(public.board(), street),
                                ranges: (0..ranges.players())
                                    .map(|s| Some(ranges.seat(s)))
                                    .collect(),
                                extras: &extras,
                                depth,
                                rollout: None,
                                frozen: &frozen,
                            };
                            let (focus, seed) = (hand.map(|c| (me, c)), seed_of(&ck));
                            let bound = m.bound(street, deadline);
                            let solved = self.solve_multi(m, &spot, &rung, focus, seed, &bound);
                            let Some(solved) = solved else {
                                return Decide::Unsolved;
                            };
                            tally.work.fetch_add(solved.run.work, Relaxed);
                            if !solved.run.playable() {
                                self.caches.lock().unwrap().fallbacks.insert(ck, true);
                                return Decide::Fallback;
                            }
                            Arc::new(solved)
                        }
                    };
                    self.caches.lock().unwrap().multi.insert(ck, Arc::clone(&r));
                    r
                }
            };
            if k < actions.len() {
                let Ok(node) = round.solve.tree().walk(&actions[..k]) else {
                    return Decide::Unsolved;
                };
                frozen.push(round.freeze(node));
            }
            prev = Some(round);
        }
        let Some(round) = prev else {
            return Decide::Unsolved;
        };
        let Ok(node) = round.solve.tree().walk(&actions) else {
            return Decide::Unsolved;
        };
        let n = round.solve.tree().node(node);
        if n.kind == multi::Kind::Decision && n.seat as usize == me && n.street == street {
            Decide::Multi(MultiPlan {
                round,
                node,
                seat: me,
            })
        } else {
            Decide::Unsolved
        }
    }
}

impl<B: Bucketer + Sync + Send + 'static> Search6<B> {
    /// [`Strategy::action_prob_for_range`] after the flop with the multiway fix's focus: each
    /// hand by its own solves (its decision, and the ranges and solves its earlier rounds
    /// give), so what a range question reads is what the agent plays, hand by hand. A hand no
    /// solve plays is Mark 3's, as in [`Strategy::action_probs`]. A focused multiway round
    /// costs a solve for each hand asked (DESIGN 4).
    fn focused_prob_for_range(
        &self,
        public: &PublicState<'_>,
        action: Action,
        hands: &[[Card; 2]],
        out: &mut [f64],
    ) {
        let mut probs = ActionProbs::new();
        let mut missing = Vec::new();
        for (i, (hand, slot)) in hands.iter().zip(out.iter_mut()).enumerate() {
            probs.clear();
            let decide = self.decide(public, self.focus_hand(*hand), None, &Tally::default());
            let played = match &decide {
                Decide::Search(plan) => plan_probs(plan, public, *hand, &mut probs),
                Decide::Multi(plan) => plan.probs(public, *hand, &mut probs).is_ok(),
                _ => false,
            };
            if played {
                *slot = probs.prob(action);
            } else {
                missing.push(i);
            }
        }
        if !missing.is_empty() {
            let hs: Vec<[Card; 2]> = missing.iter().map(|&i| hands[i]).collect();
            let mut p = vec![0.0; hs.len()];
            self.bp.action_prob_for_range(public, action, &hs, &mut p);
            for (&i, x) in missing.iter().zip(p) {
                out[i] = x;
            }
        }
    }
}

/// The searcher's own actions in a searched pot of two, read by the strategy of the solve it
/// played them from (Mark 3's where it played).
struct Own<'a, B: Bucketer + Sync + Send> {
    agent: &'a Search6<B>,
    /// The searcher's hand, with the multiway fix's focus ([`Search6::focus_hand`]).
    hand: Option<usize>,
    deadline: Option<Instant>,
    tally: &'a Tally,
}

impl<B: Bucketer + Sync + Send + 'static> ActionModel for Own<'_, B> {
    fn probs(
        &self,
        before: &PublicState<'_>,
        action: Action,
        hands: &[[Card; 2]],
        out: &mut [f64],
    ) {
        let Decide::Search(plan) = self.agent.decide(before, self.hand, self.deadline, self.tally)
        else {
            return self.agent.bp.probs(before, action, hands, out);
        };
        let Kind::Decision { actions, .. } = &plan.solve.tree.nodes[plan.node].kind else {
            unreachable!("a plan is at a decision");
        };
        let node_state = &plan.solve.tree.nodes[plan.node].state;
        let Some(a) = find_action(node_state, actions, action) else {
            // Not an action of the solve it played: nothing explains it, the range is kept.
            out.fill(0.0);
            return;
        };
        for (hand, slot) in hands.iter().zip(out.iter_mut()) {
            let c = combo_index(hand[0], hand[1]);
            *slot = match plan.solve.position(plan.player, c) {
                Some(pos) => plan.solve.row(plan.node, pos)[a] as f64,
                None => 0.0,
            };
        }
    }
}

/// The searcher's own actions before the flop with the preflop search on: a decision the
/// search played read by [`TablePreflop`]'s reading of a range (the solve's strategy, Mark 3's
/// for a hand the solve left out), exactly what it played; every other by Mark 3, as without
/// the search.
struct OwnPreflop<'a, B> {
    pre: &'a TablePreflop<B>,
    bp: &'a TableBlueprint<B>,
}

impl<B: Bucketer + Sync + Send> ActionModel for OwnPreflop<'_, B> {
    fn probs(
        &self,
        before: &PublicState<'_>,
        action: Action,
        hands: &[[Card; 2]],
        out: &mut [f64],
    ) {
        if self.pre.plan(before).is_some() {
            self.pre.action_prob_for_range(before, action, hands, out)
        } else {
            self.bp.probs(before, action, hands, out)
        }
    }
}

/// How the round of `street` at `public` is searched under `multiway`: `None` before the flop
/// and when Mark 3 plays it.
pub(crate) fn searched_round(
    public: &PublicState<'_>,
    street: Street,
    multiway: Multiway,
) -> Option<Subgame> {
    let root = RoundRoot::at(public, street)?;
    match root.subgame() {
        Subgame::Blueprint => None,
        Subgame::TwoPlayer => Some(Subgame::TwoPlayer),
        Subgame::Multiway(end) => match multiway {
            Multiway::Blueprint => None,
            Multiway::Search(m) if m.turn_leaf && street == Street::Turn => {
                Some(Subgame::Multiway(End::Card))
            }
            Multiway::Search(_) => Some(Subgame::Multiway(end)),
        },
    }
}

/// The round before `street`'s (none before the flop).
pub(crate) fn previous(street: Street) -> Option<Street> {
    match street {
        Street::Preflop => None,
        Street::Flop => Some(Street::Preflop),
        Street::Turn => Some(Street::Flop),
        Street::River => Some(Street::Turn),
    }
}

/// A key for a public situation at a table: every seat's starting stack, the blinds, the ante
/// and the button, the board cards of `street`, and the first `len` actions with their seats.
pub fn table_key(public: &PublicState<'_>, len: usize, street: Street) -> String {
    use std::fmt::Write;
    let mut k = String::with_capacity(48 + 6 * len);
    for s in public.starting_stacks() {
        let _ = write!(k, "{s}/");
    }
    let _ = write!(
        k,
        "{}/{}/{}/{}|",
        public.small_blind(),
        public.big_blind(),
        public.ante(),
        public.button()
    );
    for &c in board_at(public.board(), street) {
        let _ = write!(k, "{c}.");
    }
    k.push('|');
    for m in &public.history()[..len] {
        let _ = write!(k, "{}{}", m.seat, m.action);
        k.push(',');
    }
    k
}

impl<B: Bucketer + Sync + Send + 'static> Strategy for Search6<B> {
    /// One decision: its clock (the limit's guard) starts here, and it is counted.
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        let deadline = self.settings.limit.clock.map(|c| Instant::now() + c);
        let tally = Tally::default();
        let decide = self.decide(public, self.focus_hand(hole), deadline, &tally);
        // What a solve played: whether the work cap and the clock cut it short; or why it
        // doesn't play the hand.
        let searched = match &decide {
            Decide::Search(plan) => Some(if plan_probs(plan, public, hole, out) {
                Ok((plan.solve.work_capped, plan.solve.clock_stopped))
            } else {
                Err(Unplayed::Pruned)
            }),
            Decide::Multi(plan) => Some(plan.probs(public, hole, out).map(|()| {
                let stop = plan.round.run.stop;
                (stop == MultiStop::Work, stop == MultiStop::Clock)
            })),
            _ => None,
        };
        let played = matches!(searched, Some(Ok(_)));
        if !played {
            out.clear();
        }
        {
            let mut c = self.counts.lock().unwrap();
            c.decisions += 1;
            c.heaviest_work = c.heaviest_work.max(tally.work.load(Relaxed));
            // The row a multiway solve was asked to play: its regret updates.
            if let (Decide::Multi(plan), Some(Ok(_) | Err(Unplayed::Unmet))) = (&decide, searched)
            {
                let combo = combo_index(hole[0], hole[1]);
                let updates = plan.round.solve.updates(plan.node, combo).map_or(0, |u| u[0]);
                c.row_updates[row_class(updates)] += 1;
            }
            match (&decide, searched) {
                (_, Some(Ok((capped, stopped)))) => {
                    c.searched += 1;
                    c.multiway += matches!(decide, Decide::Multi(_)) as u64;
                    c.work_capped += capped as u64;
                    c.clock_stopped += stopped as u64;
                }
                (_, Some(Err(Unplayed::Pruned))) => c.pruned += 1,
                (_, Some(Err(Unplayed::Unmet))) => c.unmet += 1,
                (Decide::Fallback, None) => c.fallback += 1,
                (Decide::Unsolved, None) => c.unsolved += 1,
                (Decide::PastLeaf, None) => c.past_leaf += 1,
                (_, None) => {}
            }
        }
        if !played {
            match self.preflop_at(public) {
                Some(pre) => pre.action_probs(public, hole, out),
                None => self.bp.action_probs(public, hole, out),
            }
        }
    }

    fn action_prob_for_range(
        &self,
        public: &PublicState<'_>,
        action: Action,
        hands: &[[Card; 2]],
        out: &mut [f64],
    ) {
        if self.focus_on() && public.street() != Street::Preflop {
            return self.focused_prob_for_range(public, action, hands, out);
        }
        let decide = self.decide(public, None, None, &Tally::default());
        if !matches!(decide, Decide::Search(_) | Decide::Multi(_)) {
            return match self.preflop_at(public) {
                Some(pre) => pre.action_prob_for_range(public, action, hands, out),
                None => self.bp.action_prob_for_range(public, action, hands, out),
            };
        }
        let mut probs = ActionProbs::new();
        let mut missing = Vec::new();
        for (i, (hand, slot)) in hands.iter().zip(out.iter_mut()).enumerate() {
            probs.clear();
            let played = match &decide {
                Decide::Search(plan) => plan_probs(plan, public, *hand, &mut probs),
                Decide::Multi(plan) => plan.probs(public, *hand, &mut probs).is_ok(),
                _ => unreachable!("a searched decision"),
            };
            if played {
                *slot = probs.prob(action);
            } else {
                missing.push(i);
            }
        }
        if !missing.is_empty() {
            let hs: Vec<[Card; 2]> = missing.iter().map(|&i| hands[i]).collect();
            let mut p = vec![0.0; hs.len()];
            self.bp.action_prob_for_range(public, action, &hs, &mut p);
            for (&i, x) in missing.iter().zip(p) {
                out[i] = x;
            }
        }
    }
}
