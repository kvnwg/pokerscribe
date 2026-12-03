//! Mark 4's agent, `search6` (Phase 8b, build S4; `docs/research/runs/phase8b/README.md`,
//! sections 1.1 to 1.3, 1.5 and 1.7), on Mark 3 (a [`TableBlueprint`]).
//!
//! - **Before the flop** Mark 3 plays, with its mapping of off-menu raises and limps (1.1).
//! - **After the flop** every round is searched from its start, by the players in the pot then
//!   ([`crate::table::subgame`], 1.2). In a pot of two, Phase 7's search as its gate agent ran
//!   it ([`SixSettings::gate`]) on the table's pot (S2: the two seats by position, the folded
//!   seats' chips in the pot): the flop to its end with the leaf tables built for Mark 3's
//!   two-player turn starts, the turn and the river to the end of the hand. In a pot of three or
//!   more Mark 3 plays ([`Multiway::Blueprint`], the plan's variant V1, two-player search only;
//!   the multiway solver comes in S4b).
//!
//! **Ranges** (1.3, 1.5). Every seat starts the hand at weight 1 on every combo. Each action
//! multiplies its actor's weights by a model's probability of it for each combo, and each
//! street's board cards remove the combos holding them; when no live combo explains an action
//! the range is kept ([`TableRanges::update`], Phase 7's rule). Before the flop and in the
//! rounds Mark 3 plays, every seat's actions are read by Mark 3 (exactly on its menu; an
//! off-menu action as its mapping reads it, averaged over the mapping's draw). In a pot of two
//! the opponent's actions are read by Mark 3 too, and the searcher's own by the strategy of
//! the solve it played them from, so the hand it holds never leaves its range (Phase 7's rule).
//!
//! **Solving and re-solving** in a pot of two, as Phase 7's agent does: at the searcher's
//! first decision of a round the round is solved from its start with the ranges there; later
//! decisions reuse the solve while every action is in its tree (a raise within
//! [`crate::street::tolerance`] of one in the tree counts as it); an action that isn't is
//! added where it was made and the round solved again from its start, the searcher's earlier
//! decisions frozen to the strategy it played them with.
//!
//! Every solve depends only on the public state and the searcher's seat, so it is cached by
//! them, and a match repeats exactly.
//!
//! **The 10 s limit** (Kevin's decision 9; the plan's 2.3, [`Limit`]). Each solve of a pot of
//! two may be bounded by a work cap by street (turned into an iteration cap before it starts,
//! so a match still repeats) and by a clock guard counted from the moment the decision was
//! asked. A solve the bound wouldn't let reach its minimum iterations isn't played: Mark 3
//! plays the decision, and the rest of the round, and the searcher's range follows Mark 3
//! there. One solve a decision at most: a round's solves and fallbacks are kept, so a later
//! decision reuses them. [`Search6::take_counts`] reports what the limit did.

use std::path::Path;
use std::sync::atomic::{AtomicU64, Ordering::Relaxed};
use std::sync::{Arc, Mutex};
use std::time::{Duration, Instant};

use abstract_game::Bucketer;
use blueprint::{Buckets, Load, ReadRules, TableBlueprint};
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, Street};

use crate::agent::{
    extras_for, leaf_path, load_tables, plan_probs, Bounded, Plan, SolveRecord, CACHE_ENTRIES,
};
use crate::cards::combo_index;
use crate::equity::{flop_equity, Equity};
use crate::leaf::{LeafTables, Start};
use crate::real::{board_at, config, rebuild, street_start};
use crate::solve::{solve_street_with, Bound, Extras, Inputs, LeafChoice, Settings, StreetSolve};
use crate::street::{find_action, player_of, pot_seats, Kind};
use crate::table::{ActionModel, RoundRoot, Subgame, TableRanges};

/// How the rounds with three or more players at their start are played.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Multiway {
    /// Mark 3 plays them (the plan's variant V1: two-player search only).
    Blueprint,
}

/// Kevin's 10 s limit on a pot of two's solves (the plan's 2.3). The default bounds nothing
/// but keeps the minimum, so the agent is S4a's bit for bit.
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
    fn bound(&self, street: Street, deadline: Option<Instant>) -> Bound {
        let i = match street {
            Street::Flop => 0,
            Street::Turn => 1,
            _ => 2,
        };
        Bound {
            work: self.work[i],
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
    /// The most work one decision did: the work of the solves it ran (Phase 7's cost model,
    /// [`StreetSolve::work`]).
    pub heaviest_work: u64,
}

/// The agent's settings.
#[derive(Clone, Debug)]
pub struct SixSettings {
    /// Phase 7's search in pots of two.
    pub two: Settings,
    pub multiway: Multiway,
    /// The 10 s limit on the solves of pots of two.
    pub limit: Limit,
}

impl SixSettings {
    /// The plan's (1.3): Phase 7's gate agent in pots of two (both players choosing at the
    /// flop's leaves, the average played, 400, 300 and 1,000 iterations on the flop, the turn
    /// and the river, combos under 0.1% of a range's largest weight left out, f32 leaf values,
    /// no preflop search). Until S4b, Mark 3 plays the pots of three or more. The limit's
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

struct Caches {
    ranges: Bounded<Arc<TableRanges>>,
    solves: Bounded<Arc<StreetSolve>>,
    /// The decisions a bound left to Mark 3, by the same key as the solves.
    fallbacks: Bounded<bool>,
    equity: Bounded<Arc<Equity>>,
}

impl Caches {
    fn new() -> Caches {
        Caches {
            ranges: Bounded::new(CACHE_ENTRIES),
            solves: Bounded::new(CACHE_ENTRIES),
            fallbacks: Bounded::new(CACHE_ENTRIES),
            equity: Bounded::new(64),
        }
    }
}

/// How a decision is played.
enum Decide {
    /// By Mark 3: before the flop, or in a round it plays.
    Blueprint,
    /// By Mark 3 in a searched round: a bound left the round's solve short of its minimum.
    Fallback,
    /// By Mark 3 in a searched round: the solve failed otherwise.
    Unsolved,
    Search(Plan),
}

/// The work of the solves one decision ran.
#[derive(Default)]
struct Tally {
    work: AtomicU64,
}

/// Mark 4: Mark 3 before the flop, a search of every round after it (see the module notes).
pub struct Search6<B = Arc<Buckets>> {
    pub bp: Arc<TableBlueprint<B>>,
    /// The leaf tables of Mark 3's two-player turn starts, for the flop of a pot of two
    /// (without them its leaves are checked down).
    pub leaf: Option<Arc<LeafTables>>,
    pub settings: SixSettings,
    caches: Mutex<Caches>,
    records: Mutex<Vec<SolveRecord>>,
    counts: Mutex<LimitCounts>,
    /// Keep a record of every solve (for the timing report).
    pub keep_records: bool,
}

impl Search6<Arc<Buckets>> {
    /// The agent for Mark 3's strategy file (its bucket tables from `tables`, else the folder
    /// the file names) with the leaf tables of its pots of two: `leaf`, else `<file>.leaf`.
    /// The leaf tables must be there and built from this file: without them every flop of a
    /// pot of two would be searched with its leaves checked down, and a run meant to measure
    /// Mark 4 would measure something weaker. `read` is the blueprint's reading of real
    /// actions (`blueprint::ReadRules`: R0's `never-all-in`, ROADMAP 4.1 item 2), in its play
    /// and in every range it reads; `load` reads the strategy file and the leaf tables whole
    /// or maps them (the same play either way).
    pub fn open(
        strategy: &Path,
        tables: Option<&Path>,
        leaf: Option<&Path>,
        read: ReadRules,
        settings: SixSettings,
        load: Load,
    ) -> std::io::Result<Search6> {
        let invalid = |e: String| std::io::Error::new(std::io::ErrorKind::InvalidInput, e);
        settings.two.check_rake().map_err(invalid)?;
        if settings.two.preflop.is_some() {
            return Err(invalid(
                "Mark 4 plays Mark 3 before the flop: the preflop search is S11's".into(),
            ));
        }
        let path = leaf
            .map(Path::to_path_buf)
            .unwrap_or_else(|| leaf_path(strategy));
        let Some(tables_loaded) = load_tables(&path, strategy, Start::Turn, &settings.two, load)?
        else {
            return Err(std::io::Error::new(
                std::io::ErrorKind::NotFound,
                format!(
                    "{}: no leaf tables for this strategy file's pots of two (`search leaf`)",
                    path.display()
                ),
            ));
        };
        let bp = Arc::new(TableBlueprint::open(strategy, tables, load)?.with_read_rules(read));
        Ok(Search6::new(bp, Some(tables_loaded), settings))
    }
}

impl<B: Bucketer + Sync + Send> Search6<B> {
    /// The agent on a loaded Mark 3 and its leaf tables (none: the flop's leaves of a pot of
    /// two are checked down).
    pub fn new(
        bp: Arc<TableBlueprint<B>>,
        leaf: Option<Arc<LeafTables>>,
        settings: SixSettings,
    ) -> Search6<B> {
        if let Err(e) = settings.two.check_rake() {
            panic!("{e}");
        }
        assert!(
            settings.two.preflop.is_none(),
            "Mark 4 plays Mark 3 before the flop"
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
        }
        Search6 {
            bp,
            leaf,
            settings,
            caches: Mutex::new(Caches::new()),
            records: Mutex::new(Vec::new()),
            counts: Mutex::new(LimitCounts::default()),
            keep_records: false,
        }
    }

    /// The records of the solves run since the last call.
    pub fn take_records(&self) -> Vec<SolveRecord> {
        std::mem::take(&mut self.records.lock().unwrap())
    }

    /// What the limit did since the last call.
    pub fn take_counts(&self) -> LimitCounts {
        std::mem::take(&mut self.counts.lock().unwrap())
    }

    /// Forget every cached range, solve and fallback.
    pub fn clear(&self) {
        *self.caches.lock().unwrap() = Caches::new();
    }

    /// How the round being played at `public` is played: `None` before the flop and in the
    /// rounds Mark 3 plays, else the subgame it is searched with.
    pub fn searched(&self, public: &PublicState<'_>) -> Option<Subgame> {
        searched_round(public, public.street(), self.settings.multiway)
    }

    /// Every seat's weights over the 1,326 combos at the start of the round of `street`, for
    /// the agent in seat `me` (see the module notes).
    pub fn round_ranges(
        &self,
        public: &PublicState<'_>,
        street: Street,
        me: usize,
    ) -> Arc<TableRanges> {
        self.ranges_within(public, street, me, None, &Tally::default())
    }

    /// [`Search6::round_ranges`], any solve it needs bounded by `deadline` and its work
    /// added to `tally`.
    fn ranges_within(
        &self,
        public: &PublicState<'_>,
        street: Street,
        me: usize,
        deadline: Option<Instant>,
        tally: &Tally,
    ) -> Arc<TableRanges> {
        let history = public.history();
        let k = format!(
            "R{me}|{}",
            table_key(public, street_start(history, street), street)
        );
        if let Some(r) = self.caches.lock().unwrap().ranges.get(&k) {
            return r;
        }
        let r = Arc::new(self.compute_ranges(public, street, me, deadline, tally));
        self.caches.lock().unwrap().ranges.insert(k, Arc::clone(&r));
        r
    }

    fn compute_ranges(
        &self,
        public: &PublicState<'_>,
        street: Street,
        me: usize,
        deadline: Option<Instant>,
        tally: &Tally,
    ) -> TableRanges {
        let Some(prev) = previous(street) else {
            return TableRanges::uniform(public.num_players());
        };
        let mut r = (*self.ranges_within(public, prev, me, deadline, tally)).clone();
        let history = public.history();
        let cfg = config(public);
        let (from, to) = (street_start(history, prev), street_start(history, street));
        // In a searched pot of two the searcher's own actions are read by its solves.
        let own_by_solve =
            searched_round(public, prev, self.settings.multiway) == Some(Subgame::TwoPlayer);
        let own = Own {
            agent: self,
            deadline,
            tally,
        };
        let mut state = rebuild(&cfg, &history[..from], public.board());
        for m in &history[from..to] {
            let before = PublicState::new(&state);
            let model: &dyn ActionModel = if own_by_solve && m.seat as usize == me {
                &own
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

    fn equity(&self, flop: &[Card], combos: [&[usize]; 2]) -> Arc<Equity> {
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
        let e = Arc::new(flop_equity(flop, combos));
        self.caches.lock().unwrap().equity.insert(k, Arc::clone(&e));
        e
    }

    /// The solve and node for the decision at `public` (the player to act searching), or
    /// `None` when Mark 3 plays it: before the flop, in a round Mark 3 plays, when a bound
    /// left the round's solve short (the limit), or when the round can't be solved.
    pub fn plan(&self, public: &PublicState<'_>) -> Option<Plan> {
        match self.decide(public, None, &Tally::default()) {
            Decide::Search(plan) => Some(plan),
            _ => None,
        }
    }

    /// How the decision at `public` is played, any solve it runs bounded by the limit and
    /// `deadline`, its work added to `tally`.
    fn decide(&self, public: &PublicState<'_>, deadline: Option<Instant>, tally: &Tally) -> Decide {
        if self.searched(public) != Some(Subgame::TwoPlayer) {
            return Decide::Blueprint;
        }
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
        for &k in &mine {
            let ck = format!("S{me}|{}", table_key(public, start + k, street));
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
                            let ranges = self.ranges_within(public, street, me, deadline, tally);
                            let weights = [ranges.seat(seats[0]), ranges.seat(seats[1])];
                            let inputs = Inputs {
                                start: &start_state,
                                board: board_at(public.board(), street),
                                weights,
                                extras,
                                frozen: frozen.clone(),
                                searcher: player,
                            };
                            let eq = |f: &[Card], c: [&[usize]; 2]| self.equity(f, c);
                            let solve_extras = Extras {
                                bound: self.settings.limit.bound(street, deadline),
                                ..Extras::default()
                            };
                            let solved = match solve_street_with(
                                &*self.bp,
                                self.leaf.as_deref(),
                                &solve_extras,
                                menus,
                                &self.settings.two,
                                &inputs,
                                Some(&eq),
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
}

/// The searcher's own actions in a searched pot of two, read by the strategy of the solve it
/// played them from (Mark 3's where it played).
struct Own<'a, B> {
    agent: &'a Search6<B>,
    deadline: Option<Instant>,
    tally: &'a Tally,
}

impl<B: Bucketer + Sync + Send> ActionModel for Own<'_, B> {
    fn probs(
        &self,
        before: &PublicState<'_>,
        action: Action,
        hands: &[[Card; 2]],
        out: &mut [f64],
    ) {
        let Decide::Search(plan) = self.agent.decide(before, self.deadline, self.tally) else {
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

/// How the round of `street` at `public` is searched under `multiway`: `None` before the flop
/// and when Mark 3 plays it.
fn searched_round(public: &PublicState<'_>, street: Street, multiway: Multiway) -> Option<Subgame> {
    let root = RoundRoot::at(public, street)?;
    match root.subgame() {
        Subgame::Blueprint => None,
        Subgame::TwoPlayer => Some(Subgame::TwoPlayer),
        Subgame::Multiway(_) => match multiway {
            Multiway::Blueprint => None,
        },
    }
}

/// The round before `street`'s (none before the flop).
fn previous(street: Street) -> Option<Street> {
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

impl<B: Bucketer + Sync + Send> Strategy for Search6<B> {
    /// One decision: its clock (the limit's guard) starts here, and it is counted.
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        let deadline = self.settings.limit.clock.map(|c| Instant::now() + c);
        let tally = Tally::default();
        let decide = self.decide(public, deadline, &tally);
        let mut searched = None;
        if let Decide::Search(plan) = &decide {
            if plan_probs(plan, public, hole, out) {
                searched = Some((plan.solve.work_capped, plan.solve.clock_stopped));
            } else {
                out.clear();
            }
        }
        {
            let mut c = self.counts.lock().unwrap();
            c.decisions += 1;
            c.heaviest_work = c.heaviest_work.max(tally.work.load(Relaxed));
            match (&decide, searched) {
                (Decide::Search(_), Some((capped, stopped))) => {
                    c.searched += 1;
                    c.work_capped += capped as u64;
                    c.clock_stopped += stopped as u64;
                }
                (Decide::Search(_), None) => c.pruned += 1,
                (Decide::Fallback, _) => c.fallback += 1,
                (Decide::Unsolved, _) => c.unsolved += 1,
                (Decide::Blueprint, _) => {}
            }
        }
        if searched.is_none() {
            self.bp.action_probs(public, hole, out)
        }
    }

    fn action_prob_for_range(
        &self,
        public: &PublicState<'_>,
        action: Action,
        hands: &[[Card; 2]],
        out: &mut [f64],
    ) {
        let Some(plan) = self.plan(public) else {
            return self.bp.action_prob_for_range(public, action, hands, out);
        };
        let mut probs = ActionProbs::new();
        let mut missing = Vec::new();
        for (i, (hand, slot)) in hands.iter().zip(out.iter_mut()).enumerate() {
            probs.clear();
            if plan_probs(&plan, public, *hand, &mut probs) {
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
