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

use std::path::Path;
use std::sync::{Arc, Mutex};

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
use crate::solve::{solve_street_with, Extras, Inputs, LeafChoice, Settings, StreetSolve};
use crate::street::{find_action, player_of, pot_seats, Kind};
use crate::table::{ActionModel, RoundRoot, Subgame, TableRanges};

/// How the rounds with three or more players at their start are played.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Multiway {
    /// Mark 3 plays them (the plan's variant V1: two-player search only).
    Blueprint,
}

/// The agent's settings.
#[derive(Clone, Debug)]
pub struct SixSettings {
    /// Phase 7's search in pots of two.
    pub two: Settings,
    pub multiway: Multiway,
}

impl SixSettings {
    /// The plan's (1.3): Phase 7's gate agent in pots of two (both players choosing at the
    /// flop's leaves, the average played, 400, 300 and 1,000 iterations on the flop, the turn
    /// and the river, combos under 0.1% of a range's largest weight left out, f32 leaf values,
    /// no preflop search). Until S4b, Mark 3 plays the pots of three or more.
    pub fn gate() -> SixSettings {
        SixSettings {
            two: Settings {
                leaf_choice: LeafChoice::Both,
                ..Settings::default()
            },
            multiway: Multiway::Blueprint,
        }
    }
}

struct Caches {
    ranges: Bounded<Arc<TableRanges>>,
    solves: Bounded<Arc<StreetSolve>>,
    equity: Bounded<Arc<Equity>>,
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
            caches: Mutex::new(Caches {
                ranges: Bounded::new(CACHE_ENTRIES),
                solves: Bounded::new(CACHE_ENTRIES),
                equity: Bounded::new(64),
            }),
            records: Mutex::new(Vec::new()),
            keep_records: false,
        }
    }

    /// The records of the solves run since the last call.
    pub fn take_records(&self) -> Vec<SolveRecord> {
        std::mem::take(&mut self.records.lock().unwrap())
    }

    /// Forget every cached range and solve.
    pub fn clear(&self) {
        let mut c = self.caches.lock().unwrap();
        c.ranges = Bounded::new(CACHE_ENTRIES);
        c.solves = Bounded::new(CACHE_ENTRIES);
        c.equity = Bounded::new(64);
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
        let history = public.history();
        let k = format!(
            "R{me}|{}",
            table_key(public, street_start(history, street), street)
        );
        if let Some(r) = self.caches.lock().unwrap().ranges.get(&k) {
            return r;
        }
        let r = Arc::new(self.compute_ranges(public, street, me));
        self.caches.lock().unwrap().ranges.insert(k, Arc::clone(&r));
        r
    }

    fn compute_ranges(&self, public: &PublicState<'_>, street: Street, me: usize) -> TableRanges {
        let Some(prev) = previous(street) else {
            return TableRanges::uniform(public.num_players());
        };
        let mut r = (*self.round_ranges(public, prev, me)).clone();
        let history = public.history();
        let cfg = config(public);
        let (from, to) = (street_start(history, prev), street_start(history, street));
        // In a searched pot of two the searcher's own actions are read by its solves.
        let own_by_solve =
            searched_round(public, prev, self.settings.multiway) == Some(Subgame::TwoPlayer);
        let own = Own { agent: self };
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
    /// `None` when Mark 3 plays it: before the flop, in a round Mark 3 plays, or when the
    /// round can't be solved.
    pub fn plan(&self, public: &PublicState<'_>) -> Option<Plan> {
        if self.searched(public)? != Subgame::TwoPlayer {
            return None;
        }
        let street = public.street();
        let me = public.current_player()?;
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
            let cached = self.caches.lock().unwrap().solves.get(&ck);
            let solve = match cached {
                Some(s) => s,
                None => {
                    let s = match &prev {
                        Some(p) if p.tree.walk(&actions[..k]).is_ok() => Arc::clone(p),
                        _ => {
                            let extras = extras_for(
                                &start_state,
                                menus,
                                prev.as_ref().map(|p| p.extras.clone()).unwrap_or_default(),
                                &actions[..k],
                            )?;
                            let ranges = self.round_ranges(public, street, me);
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
                            let solved = solve_street_with(
                                &*self.bp,
                                self.leaf.as_deref(),
                                &Extras::default(),
                                menus,
                                &self.settings.two,
                                &inputs,
                                Some(&eq),
                            )
                            .ok()?;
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
                let node = solve.tree.walk(&actions[..k]).ok()?;
                frozen.push((
                    solve.tree.nodes[node].path.clone(),
                    solve.strategy[node].clone(),
                ));
            }
            prev = Some(solve);
        }
        let solve = prev?;
        let node = solve.tree.walk(&actions).ok()?;
        match &solve.tree.nodes[node].kind {
            Kind::Decision { player: p, .. } if *p == player => Some(Plan {
                solve,
                node,
                player,
            }),
            _ => None,
        }
    }
}

/// The searcher's own actions in a searched pot of two, read by the strategy of the solve it
/// played them from (Mark 3's where it played).
struct Own<'a, B> {
    agent: &'a Search6<B>,
}

impl<B: Bucketer + Sync + Send> ActionModel for Own<'_, B> {
    fn probs(
        &self,
        before: &PublicState<'_>,
        action: Action,
        hands: &[[Card; 2]],
        out: &mut [f64],
    ) {
        let Some(plan) = self.agent.plan(before) else {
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
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        if let Some(plan) = self.plan(public) {
            if plan_probs(&plan, public, hole, out) {
                return;
            }
            out.clear();
        }
        self.bp.action_probs(public, hole, out)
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
