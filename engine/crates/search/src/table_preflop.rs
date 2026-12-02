//! Preflop search at a six-max table (ROADMAP 4.1 item 2c, Phase 8b's S11), in pots of two
//! only (Manager Fred, 2 Dec 2026): a table blueprint that plays its stored strategy
//! everywhere except before the flop in a pot of two after another seat's action off the
//! menu, where it searches the rest of the preflop as the heads-up search does
//! ([`crate::preflop`], [`crate::solve::solve_preflop`]). After the flop the blueprint plays
//! again, reading the real line as it always does. Off by default
//! ([`TablePreflop::settings`] `None`): then every answer is the blueprint's, bit for bit.
//!
//! **When it searches.** Pluribus's rule (its supplement; Phase 8b's README, 1.1): an
//! action before the flop of another seat whose size is more than one big blind
//! ([`TablePreflopSettings::trigger_bb`]) from the size of every action of the blueprint's
//! menu there ([`off_menu_by`]: a raise by the amount it raises to, a check or call by the
//! bet it matches; folds never). A limp where the menu has no call (in `six-lean` every seat
//! but the small blind) is one, when the smallest open is more than a big blind above the big
//! blind. Pluribus searched with four or fewer players left; here only once the pot is of
//! two (three- and four-way preflop search is deferred, `runs/phase8b/s1a/OFF_MENU.md`).
//!
//! **The root.** The later of where the pot became one of two and just after the first such
//! action: the real state there, its two seats ([`crate::street::pot_seats`]: 0 out of
//! position after the flop, 1 in position) and the folded seats' chips as dead money
//! ([`crate::preflop::Problem::dead`]). Each seat's range there is the blueprint's reading of
//! every action before it: each action of the seat multiplies its weights by the
//! blueprint's probability of it, an off-menu raise averaged over the mapping's draw
//! (`TableBlueprint::mapped_action_prob_for_range`); an action nothing in the range explains
//! keeps the range (Phase 7's rule). Folded seats remove nothing from anyone's range
//! (Pluribus). With a range floor ([`TablePreflopSettings::range_floor`], off by default)
//! the other seat's range there gets that share of every combo back ([`crate::floor`]).
//!
//! **The solve.** The rest of the preflop, the menu's actions plus the real ones off it, over
//! the 169 starting hands; the flop starts valued from the preflop leaf tables of the table
//! file's pots of two (`<file>.pfleaf`, `search leaf --start flop`, [`crate::table_leaf`]),
//! as a mix over every flop start of the table tree the real line can be read as
//! (`TableBlueprint::decision_points_mapped`), or checked down where there is none. Later
//! decisions re-use the solve while the other seat's actions are in its tree, and re-solve
//! from the root with this seat's earlier decisions fixed when one is not, as the heads-up
//! agent does ([`crate::agent`]). Every solve depends only on the public state, so it is
//! cached and a match repeats exactly.

use std::path::Path;
use std::sync::{Arc, Mutex};

use abstract_game::{Bucketer, Offers, TableMenus};
use blueprint::{Buckets, Load, ReadRules, TableBlueprint};
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, Config, Move, State, Street};

use crate::agent::{
    extras_for, load_tables, plan_probs, preflop_leaf_path, Bounded, Plan, SolveRecord,
    CACHE_ENTRIES, PREFLOP_CACHE_ENTRIES,
};
use crate::cards::{combo_cards, NUM_COMBOS};
use crate::leaf::{LeafTables, Start};
use crate::real::{config, rebuild};
use crate::solve::{
    check_lanes, solve_preflop, Inputs, LeafChoice, PreflopSettings, Settings, StreetSolve,
};
use crate::street::{player_of, pot_seats, Kind};
pub use subgame::Play;

/// When and how the table preflop is searched.
#[derive(Clone, Debug, PartialEq)]
pub struct TablePreflopSettings {
    /// Another seat's action before the flop starts the search when its size is more than
    /// this many big blinds from every action's size on the menu there (Pluribus: 1).
    pub trigger_bb: f64,
    /// Exploitability target (share of the pot at the root, dead chips included) and
    /// iteration cap of each solve.
    pub target: f64,
    pub iterations: u32,
    /// Who picks a continuation strategy at the flop starts.
    pub leaf_choice: LeafChoice,
    /// The strategy a solve plays: the average over its iterations or the last one's.
    pub play: Play,
    /// Each iteration's leaves valued on every core.
    pub parallel: bool,
    /// A floor on the other seat's range at the root ([`crate::floor`]): this share of its
    /// range at the preflop's start (every combo at weight 1) mixed back in, by mass. `None`
    /// (the default): the root's ranges as the betting gives them, bit for bit. A strategy
    /// change, off until judged (ROADMAP 4.1 item 3).
    pub range_floor: Option<f64>,
}

impl Default for TablePreflopSettings {
    fn default() -> TablePreflopSettings {
        let heads_up = PreflopSettings::default();
        TablePreflopSettings {
            trigger_bb: 1.0,
            target: heads_up.target,
            iterations: heads_up.iterations,
            leaf_choice: LeafChoice::Opponent,
            play: Play::Average,
            parallel: true,
            range_floor: None,
        }
    }
}

impl TablePreflopSettings {
    /// The settings [`solve_preflop`] reads (its `preflop` trigger, the heads-up rule, is
    /// not used here).
    pub fn solve_settings(&self) -> Settings {
        Settings {
            preflop: Some(PreflopSettings {
                target: self.target,
                iterations: self.iterations,
                ..PreflopSettings::default()
            }),
            leaf_choice: self.leaf_choice,
            play: self.play,
            flop_parallel: self.parallel,
            ..Settings::default()
        }
    }
}

/// Whether `action`, by the seat to act at `state`, is more than `chips` from the size of
/// every action of `menu` (the menu's actions there): sizes are what the seat's bet becomes,
/// the amount raised to for a raise and the bet matched for a check or call (so a limp is
/// the big blind). A fold is never off the menu.
pub fn off_menu_by(state: &State, menu: &[Action], action: Action, chips: f64) -> bool {
    let size = |a: Action| match a {
        Action::Fold => None,
        Action::Check | Action::Call => Some(state.max_bet() as f64),
        Action::RaiseTo(to) => Some(to as f64),
    };
    let Some(x) = size(action) else {
        return false;
    };
    menu.iter()
        .filter_map(|&a| size(a))
        .all(|y| (x - y).abs() > chips)
}

/// A key for a table's public situation after `history[..len]`: the stacks, blinds, ante
/// and button, and the betting.
fn key(public: &PublicState<'_>, len: usize) -> String {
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
    for m in &public.history()[..len] {
        let _ = write!(k, "{}{},", m.seat, m.action);
    }
    k
}

struct Caches {
    ranges: Bounded<Arc<[Vec<f64>; 2]>>,
    solves: Bounded<Arc<StreetSolve>>,
}

/// A table blueprint with the preflop search of pots of two.
pub struct TablePreflop<B = Arc<Buckets>> {
    pub bp: Arc<TableBlueprint<B>>,
    /// The preflop leaf tables (the flop starts of the table tree's pots of two).
    pub leaf: Option<Arc<LeafTables>>,
    /// `None` (off): the blueprint plays every decision.
    pub settings: Option<TablePreflopSettings>,
    solve_settings: Settings,
    menus: TableMenus,
    caches: Mutex<Caches>,
    records: Mutex<Vec<SolveRecord>>,
    /// Keep a record of every solve (for timing reports).
    pub keep_records: bool,
}

impl TablePreflop<Arc<Buckets>> {
    /// The agent for a table strategy file (its bucket tables from `tables`, or the folder
    /// the file names), read or mapped as `load` says, reading the table with `read` (the
    /// blueprint's rules for actions off its tree, which also give the ranges at a searched
    /// decision). With the search on, the preflop leaf
    /// tables `<file>.pfleaf` must be there, built from this file: without them it would
    /// play the blueprint, and a run meant to measure the search would measure nothing.
    pub fn open(
        strategy: &Path,
        tables: Option<&Path>,
        read: ReadRules,
        settings: Option<TablePreflopSettings>,
        load: Load,
    ) -> std::io::Result<TablePreflop> {
        let bp = Arc::new(TableBlueprint::open(strategy, tables, load)?.with_read_rules(read));
        let leaf = match &settings {
            Some(s) => {
                let path = preflop_leaf_path(strategy);
                let loaded = load_tables(&path, strategy, Start::Flop, &s.solve_settings(), load)?;
                if loaded.is_none() {
                    return Err(std::io::Error::new(
                        std::io::ErrorKind::NotFound,
                        format!(
                            "{}: the preflop search is on and needs these preflop leaf tables \
                             (`search leaf --start flop`)",
                            path.display()
                        ),
                    ));
                }
                loaded
            }
            None => None,
        };
        TablePreflop::new(bp, leaf, settings)
            .map_err(|e| std::io::Error::new(std::io::ErrorKind::InvalidData, e))
    }
}

impl<B: Bucketer + Sync> TablePreflop<B> {
    /// The agent on a loaded blueprint, with `leaf` its preflop leaf tables: flop starts,
    /// one cell a starting hand, with the lanes the leaf choice needs. It searches only with
    /// `settings` and the tables.
    pub fn new(
        bp: Arc<TableBlueprint<B>>,
        leaf: Option<Arc<LeafTables>>,
        settings: Option<TablePreflopSettings>,
    ) -> Result<TablePreflop<B>, String> {
        let solve_settings = settings.clone().unwrap_or_default().solve_settings();
        if let Some(f) = settings.as_ref().and_then(|s| s.range_floor) {
            crate::floor::check(f)?;
        }
        if let Some(t) = &leaf {
            if t.header.start != Start::Flop || t.header.buckets != crate::preflop::CLASSES {
                return Err(
                    "the preflop leaf tables start the flop, a cell a starting hand".into(),
                );
            }
            check_lanes(t.header.lanes, solve_settings.leaf_choice)?;
        }
        let menus = bp.game().menus().clone();
        Ok(TablePreflop {
            bp,
            leaf,
            settings,
            solve_settings,
            menus,
            caches: Mutex::new(Caches {
                ranges: Bounded::new(CACHE_ENTRIES),
                solves: Bounded::new(PREFLOP_CACHE_ENTRIES),
            }),
            records: Mutex::new(Vec::new()),
            keep_records: false,
        })
    }

    /// Whether the preflop of a pot of two is searched: the settings on and the tables there.
    pub fn searches(&self) -> bool {
        self.settings.is_some() && self.leaf.is_some()
    }

    pub fn take_records(&self) -> Vec<SolveRecord> {
        std::mem::take(&mut self.records.lock().unwrap())
    }

    /// Forget every cached range and solve.
    pub fn clear(&self) {
        let mut c = self.caches.lock().unwrap();
        c.ranges = Bounded::new(CACHE_ENTRIES);
        c.solves = Bounded::new(PREFLOP_CACHE_ENTRIES);
    }

    /// Where the search for the seat to act at `public` starts: the number of actions of the
    /// history before its root, or `None` when it doesn't search there (off, after the flop,
    /// a pot of more than two, or no action of another seat off the menu before the flop).
    pub fn root(&self, public: &PublicState<'_>) -> Option<usize> {
        if !self.searches() || public.street() != Street::Preflop {
            return None;
        }
        let me = public.current_player()?;
        self.root_in(&config(public), public.history(), me)
    }

    fn root_in(&self, cfg: &Config, history: &[Move], me: usize) -> Option<usize> {
        let chips = self.settings.as_ref()?.trigger_bb * cfg.big_blind() as f64;
        let mut state = rebuild(cfg, &[], &[]);
        let in_hand = |s: &State| (0..s.num_players()).filter(|&k| !s.is_folded(k)).count();
        let mut two = (in_hand(&state) == 2).then_some(0);
        let mut trigger = None;
        let mut menu = Vec::new();
        for (i, m) in history.iter().enumerate() {
            if m.street != Street::Preflop {
                return None;
            }
            if trigger.is_none() && m.seat as usize != me {
                menu.clear();
                self.menus.offer(&state, &mut menu);
                if off_menu_by(&state, &menu, m.action, chips) {
                    trigger = Some(i);
                }
            }
            state
                .apply(m.action)
                .expect("the public history is legal in its own table");
            if two.is_none() && in_hand(&state) == 2 {
                two = Some(i + 1);
            }
        }
        Some(two?.max(trigger? + 1))
    }

    /// The two seats' weights over the 1,326 combos at the root (after `start` actions of
    /// `public`'s history), `seats[0]`'s first: every action before it read by the
    /// blueprint (see the module's notes).
    pub fn root_ranges(
        &self,
        public: &PublicState<'_>,
        start: usize,
        seats: [usize; 2],
    ) -> Arc<[Vec<f64>; 2]> {
        let k = format!("W{}{}|{}", seats[0], seats[1], key(public, start));
        if let Some(r) = self.caches.lock().unwrap().ranges.get(&k) {
            return r;
        }
        let cfg = config(public);
        let history = public.history();
        let hands: Vec<[Card; 2]> = (0..NUM_COMBOS).map(combo_cards).collect();
        let mut p = vec![0.0; NUM_COMBOS];
        let mut r = [vec![1.0; NUM_COMBOS], vec![1.0; NUM_COMBOS]];
        for (i, m) in history[..start].iter().enumerate() {
            let Some(q) = seats.iter().position(|&s| s == m.seat as usize) else {
                continue;
            };
            let state = rebuild(&cfg, &history[..i], &[]);
            self.bp.mapped_action_prob_for_range(
                &PublicState::new(&state),
                m.action,
                &hands,
                &mut p,
            );
            let w = &mut r[q];
            if w.iter().zip(&p).map(|(x, y)| x * y).sum::<f64>() > 0.0 {
                for (x, y) in w.iter_mut().zip(&p) {
                    *x *= y;
                }
            }
        }
        let r = Arc::new(r);
        self.caches.lock().unwrap().ranges.insert(k, Arc::clone(&r));
        r
    }

    /// The two seats' weights at the root as the solve for `player` (its index in `seats`,
    /// 0 or 1) takes them: [`Self::root_ranges`], with the other seat's range floored when
    /// [`TablePreflopSettings::range_floor`] is set ([`crate::floor`]; the range at the
    /// preflop's start is every combo at weight 1). The searcher's own range is never
    /// floored. Without a floor, `root_ranges` itself.
    pub fn searched_ranges(
        &self,
        public: &PublicState<'_>,
        start: usize,
        seats: [usize; 2],
        player: usize,
    ) -> Arc<[Vec<f64>; 2]> {
        let ranges = self.root_ranges(public, start, seats);
        let Some(f) = self.settings.as_ref().and_then(|s| s.range_floor) else {
            return ranges;
        };
        let k = format!("F{player}{}{}|{}", seats[0], seats[1], key(public, start));
        if let Some(r) = self.caches.lock().unwrap().ranges.get(&k) {
            return r;
        }
        let mut r = (*ranges).clone();
        crate::floor::apply(&mut r[1 - player], &crate::floor::uniform(), 0, f);
        let r = Arc::new(r);
        self.caches.lock().unwrap().ranges.insert(k, Arc::clone(&r));
        r
    }

    /// The solve and node for the decision at `public` (the seat to act searching), or
    /// `None` where the blueprint plays.
    pub fn plan(&self, public: &PublicState<'_>) -> Option<Plan> {
        let start = self.root(public)?;
        let me = public.current_player()?;
        let history = public.history();
        let cfg = config(public);
        let actions: Vec<Action> = history[start..].iter().map(|m| m.action).collect();
        let mine: Vec<usize> = (0..actions.len())
            .filter(|&k| history[start + k].seat as usize == me)
            .chain(std::iter::once(actions.len()))
            .collect();
        let start_state = rebuild(&cfg, &history[..start], &[]);
        let seats = pot_seats(&start_state);
        let player = player_of(&start_state, me);
        let mut prev: Option<Arc<StreetSolve>> = None;
        let mut frozen: Vec<(Vec<Action>, Vec<f32>)> = Vec::new();
        for &k in &mine {
            let ck = format!("T{me}|{}", key(public, start + k));
            let cached = self.caches.lock().unwrap().solves.get(&ck);
            let solve = match cached {
                Some(s) => s,
                None => {
                    let s = match &prev {
                        Some(p) if p.tree.walk(&actions[..k]).is_ok() => Arc::clone(p),
                        _ => {
                            let extras = extras_for(
                                &start_state,
                                &self.menus,
                                prev.as_ref().map(|p| p.extras.clone()).unwrap_or_default(),
                                &actions[..k],
                            )?;
                            let ranges = self.searched_ranges(public, start, seats, player);
                            let inputs = Inputs {
                                start: &start_state,
                                board: &[],
                                weights: [&ranges[0], &ranges[1]],
                                extras,
                                frozen: frozen.clone(),
                                searcher: player,
                            };
                            let solved = solve_preflop(
                                &*self.bp,
                                self.leaf.as_deref(),
                                &self.menus,
                                &self.solve_settings,
                                &inputs,
                            )
                            .ok()?;
                            if self.keep_records {
                                self.records.lock().unwrap().push(SolveRecord {
                                    street: Street::Preflop,
                                    ms: solved.ms,
                                    iterations: solved.iterations,
                                    exploitability: solved.exploitability,
                                    nash_conv: 2.0 * solved.exploitability,
                                    raked: false,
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

impl<B: Bucketer + Sync + Send> Strategy for TablePreflop<B> {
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
