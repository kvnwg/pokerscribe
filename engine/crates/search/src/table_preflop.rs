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

use std::path::{Path, PathBuf};
use std::sync::{Arc, Mutex};

use abstract_game::{Bucketer, GroupMap, Offers, TableMenus};
use blueprint::{Buckets, Load, ReadRules, TableBlueprint};
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, Config, Move, State, Street};

use crate::agent::{
    extras_for, load_tables, plan_probs, preflop_leaf_path, Bounded, Plan, SolveRecord,
    CACHE_ENTRIES, PREFLOP_CACHE_ENTRIES,
};
use crate::cards::{combo_cards, NUM_COMBOS};
use crate::leaf::{Header, LeafTables, Start};
use crate::real::{config, rebuild};
use crate::solve::{
    check_lanes, check_storage, solve_preflop, Inputs, LeafChoice, PreflopSettings, Settings,
    StreetSolve,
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
    /// The preflop leaf tables' file; `None` (the default): `<file>.pfleaf` beside the
    /// strategy file ([`preflop_leaf_path`]). Another build of them from the same file (more
    /// deals, another seed, 16 lanes) is named here.
    pub leaf: Option<PathBuf>,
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
            leaf: None,
        }
    }
}

/// The keys of the preflop search's own options in a name (`pfsearch:` and `search6:` with
/// `preflop=two`), in the order a label writes them: `pf-trigger=BB` ([`trigger_bb`], at
/// least 0), `pf-target=SHARE` ([`target`], at least 0), `pf-iters=N` ([`iterations`], at
/// least 1), `pf-leaf-choice=opponent|both` ([`leaf_choice`]; both needs 16-lane tables),
/// `pf-play=average|final` ([`play`]), `pf-floor=SHARE` ([`range_floor`], strictly between 0
/// and 1) and `pf-leaf=FILE` ([`leaf`]). Not given: the default's value, so a name without
/// them plays as before, bit for bit.
///
/// [`trigger_bb`]: TablePreflopSettings::trigger_bb
/// [`target`]: TablePreflopSettings::target
/// [`iterations`]: TablePreflopSettings::iterations
/// [`leaf_choice`]: TablePreflopSettings::leaf_choice
/// [`play`]: TablePreflopSettings::play
/// [`range_floor`]: TablePreflopSettings::range_floor
/// [`leaf`]: TablePreflopSettings::leaf
pub const OPTION_KEYS: [&str; 7] = [
    "pf-trigger",
    "pf-target",
    "pf-iters",
    "pf-leaf-choice",
    "pf-play",
    "pf-floor",
    "pf-leaf",
];

impl TablePreflopSettings {
    /// Sets the option `key` (one of [`OPTION_KEYS`]) to `value`; an error for another key or
    /// a value it can't take.
    pub fn set(&mut self, key: &str, value: &str) -> Result<(), String> {
        let number = |v: &str| -> Option<f64> { v.parse::<f64>().ok().filter(|x| x.is_finite()) };
        match key {
            "pf-trigger" => {
                self.trigger_bb = number(value)
                    .filter(|&x| x >= 0.0)
                    .ok_or_else(|| format!("pf-trigger={value}: big blinds, 0 or more"))?
            }
            "pf-target" => {
                self.target = number(value)
                    .filter(|&x| x >= 0.0)
                    .ok_or_else(|| format!("pf-target={value}: a share of the pot, 0 or more"))?
            }
            "pf-iters" => {
                self.iterations = value
                    .replace('_', "")
                    .parse::<u32>()
                    .ok()
                    .filter(|&n| n > 0)
                    .ok_or_else(|| format!("pf-iters={value}: a positive number"))?
            }
            "pf-leaf-choice" => {
                self.leaf_choice = LeafChoice::named(value)
                    .ok_or_else(|| format!("pf-leaf-choice={value}: opponent or both"))?
            }
            "pf-play" => {
                self.play = match value {
                    "average" => Play::Average,
                    "final" => Play::Final,
                    _ => return Err(format!("pf-play={value}: average or final")),
                }
            }
            "pf-floor" => {
                let f = number(value).ok_or_else(|| format!("pf-floor={value}: a share"))?;
                crate::floor::check(f).map_err(|e| format!("pf-floor={value}: {e}"))?;
                self.range_floor = Some(f);
            }
            "pf-leaf" => {
                if value.is_empty() {
                    return Err("pf-leaf=: a file".into());
                }
                self.leaf = Some(PathBuf::from(value));
            }
            _ => {
                return Err(format!(
                    "{key}=: the preflop search's options are {}",
                    OPTION_KEYS.join(", ")
                ))
            }
        }
        Ok(())
    }

    /// The options that differ from the default's, as a name writes them, in
    /// [`OPTION_KEYS`]' order (`pf-leaf` by its file's name, no directories).
    pub fn options(&self) -> Vec<String> {
        let d = TablePreflopSettings::default();
        let mut o = Vec::new();
        if self.trigger_bb != d.trigger_bb {
            o.push(format!("pf-trigger={}", self.trigger_bb));
        }
        if self.target != d.target {
            o.push(format!("pf-target={}", self.target));
        }
        if self.iterations != d.iterations {
            o.push(format!("pf-iters={}", self.iterations));
        }
        if self.leaf_choice != d.leaf_choice {
            o.push(format!("pf-leaf-choice={}", self.leaf_choice.name()));
        }
        if self.play != d.play {
            o.push(match self.play {
                Play::Average => "pf-play=average".into(),
                Play::Final => "pf-play=final".into(),
            });
        }
        if let Some(f) = self.range_floor {
            o.push(format!("pf-floor={f}"));
        }
        if let Some(p) = &self.leaf {
            let n = p
                .file_name()
                .map_or_else(|| p.display().to_string(), |n| n.to_string_lossy().into());
            o.push(format!("pf-leaf={n}"));
        }
        o
    }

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

/// What the agent did over the decisions asked of it ([`Strategy::action_probs`]) since the
/// counts were last taken ([`TablePreflop::take_counts`]). Everything but `preflop` and
/// `solves` is counted with the search on only.
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq)]
pub struct PreflopCounts {
    /// Decisions before the flop.
    pub preflop: u64,
    /// Of those, after an action of another seat off the menu by more than the trigger.
    pub off_menu: u64,
    /// Of those, in a pot of two: the decisions the rule searches. The rest (`off_menu`
    /// minus `two`) are in pots of three or more, which the blueprint plays (three- and
    /// four-way preflop search is deferred).
    pub two: u64,
    /// Of `two`, played from a solve.
    pub searched: u64,
    /// Of `two`, played by the blueprint: the solve failed, the real line left its tree or
    /// the hand was pruned from the searcher's range.
    pub fallback: u64,
    /// Solves run, whatever asked for them: a decision, a range question (LBR6's, a table's
    /// reading of the actions) or a look at a plan.
    pub solves: u64,
}

/// What [`TablePreflop`] reads in a decision's preflop history: where another seat first
/// acted off the menu and where the pot became one of two (each a number of actions).
#[derive(Clone, Copy, Debug)]
struct Scan {
    trigger: Option<usize>,
    two: Option<usize>,
}

impl Scan {
    /// The search's root: the later of the pot of two and just after the trigger.
    fn root(self) -> Option<usize> {
        Some(self.two?.max(self.trigger? + 1))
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
    counts: Mutex<PreflopCounts>,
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
            Some(s) => Some(preflop_leaf_for(
                strategy,
                s,
                load,
                bp.game().group_map().map(|m| &**m),
            )?),
            None => None,
        };
        TablePreflop::new(bp, leaf, settings)
            .map_err(|e| std::io::Error::new(std::io::ErrorKind::InvalidData, e))
    }
}

/// The preflop leaf tables of a table strategy file, `<file>.pfleaf`, held as `settings`
/// say, read or mapped as `load` says: an error when they aren't there (the search needs
/// them) or weren't built from this file, or were built with cells (a preflop table's cells
/// are the starting hands). Their storage groups are checked against the blueprint's by
/// [`TablePreflop::new`], which every search on them goes through; [`TablePreflop::open`]
/// and `search6:`'s `preflop=two` (`crate::six::Search6::open_preflop`) check them before
/// the tables load ([`preflop_leaf_for`]).
pub fn preflop_leaf(
    strategy: &Path,
    settings: &TablePreflopSettings,
    load: Load,
) -> std::io::Result<Arc<LeafTables>> {
    load_preflop_leaf(strategy, settings, load, &|h| {
        crate::cells::check_cells(h, None)
    })
}

/// [`preflop_leaf`] for a blueprint with group map `groups` (`None` or the identity:
/// unshared), the tables' storage checked against it ([`check_storage`]) on their header,
/// before they load: tables keyed by group only for the blueprint whose groups they record,
/// and a blueprint with shared storage only with tables that record its groups.
pub fn preflop_leaf_for(
    strategy: &Path,
    settings: &TablePreflopSettings,
    load: Load,
    groups: Option<&GroupMap>,
) -> std::io::Result<Arc<LeafTables>> {
    load_preflop_leaf(strategy, settings, load, &|h| {
        check_storage(h, groups, None)
    })
}

fn load_preflop_leaf(
    strategy: &Path,
    settings: &TablePreflopSettings,
    load: Load,
    storage: &dyn Fn(&Header) -> Result<(), String>,
) -> std::io::Result<Arc<LeafTables>> {
    let path = settings
        .leaf
        .clone()
        .unwrap_or_else(|| preflop_leaf_path(strategy));
    load_tables(
        &path,
        strategy,
        Start::Flop,
        &settings.solve_settings(),
        load,
        storage,
    )?
    .ok_or_else(|| {
        std::io::Error::new(
            std::io::ErrorKind::NotFound,
            format!(
                "{}: the preflop search is on and needs these preflop leaf tables \
                 (`search leaf --start flop`)",
                path.display()
            ),
        )
    })
}

impl<B: Bucketer + Sync> TablePreflop<B> {
    /// The agent on a loaded blueprint, with `leaf` its preflop leaf tables: flop starts,
    /// one cell a starting hand, with the lanes the leaf choice needs, agreeing with the
    /// blueprint on storage ([`check_storage`]: keyed by its storage groups for a blueprint
    /// with shared storage, by decision point for one without) and without cells. It
    /// searches only with `settings` and the tables.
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
            check_storage(&t.header, bp.game().group_map().map(|m| &**m), None)
                .map_err(|e| format!("the preflop leaf tables: {e}"))?;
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
            counts: Mutex::new(PreflopCounts::default()),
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

    /// The counts since they were last taken, which starts them again ([`PreflopCounts`]).
    pub fn take_counts(&self) -> PreflopCounts {
        std::mem::take(&mut self.counts.lock().unwrap())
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
        self.scan(public)?.root()
    }

    /// The preflop history of the decision at `public` as the rule reads it, or `None` when
    /// it doesn't search there whatever the history (off, or after the flop).
    fn scan(&self, public: &PublicState<'_>) -> Option<Scan> {
        if !self.searches() || public.street() != Street::Preflop {
            return None;
        }
        let me = public.current_player()?;
        self.scan_in(&config(public), public.history(), me)
    }

    fn scan_in(&self, cfg: &Config, history: &[Move], me: usize) -> Option<Scan> {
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
        Some(Scan { trigger, two })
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
        self.plan_from(public, self.root(public)?)
    }

    /// [`Self::plan`] with the search's root, `start`, already found.
    fn plan_from(&self, public: &PublicState<'_>, start: usize) -> Option<Plan> {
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
                            self.counts.lock().unwrap().solves += 1;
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
        let scan = self.scan(public);
        let searched = match scan.and_then(Scan::root) {
            Some(start) => match self.plan_from(public, start) {
                Some(plan) if plan_probs(&plan, public, hole, out) => true,
                Some(_) => {
                    out.clear();
                    false
                }
                None => false,
            },
            None => false,
        };
        if !searched {
            self.bp.action_probs(public, hole, out);
        }
        if public.street() == Street::Preflop {
            let mut c = self.counts.lock().unwrap();
            c.preflop += 1;
            if let Some(Scan {
                trigger: Some(_),
                two,
            }) = scan
            {
                c.off_menu += 1;
                if two.is_some() {
                    c.two += 1;
                    if searched {
                        c.searched += 1;
                    } else {
                        c.fallback += 1;
                    }
                }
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

/// The name of a table strategy file played with the preflop search on, its default
/// settings unless the name's preflop options ([`OPTION_KEYS`], [`split_settings`]) say
/// otherwise: `pfsearch:FILE` in the Python bindings and in `search lbr6`.
pub const PREFIX: &str = "pfsearch:";

/// A `pfsearch:` name after its prefix, as the Python bindings read it:
/// `FILE[?tables=DIR][&read=RULES][&map=1]`, the options in this order, the first after `?`
/// and the others after `&` (`FILE?tables=DIR&read=never-all-in&map=1`). The file, the
/// tables' directory, how it is loaded (`map=1` or `map=on` memory-maps it, `map=0` or
/// `map=off` reads it) and its reading (`blueprint::ReadRules`, the default without
/// `read=`); `None` for an option not given.
pub fn split_name(rest: &str) -> Result<(&Path, Option<&Path>, Option<Load>, ReadRules), String> {
    let (rest, load) = match rest.rsplit_once(['?', '&']) {
        Some((head, last)) => match last.strip_prefix("map=") {
            Some("1" | "on") => (head, Some(Load::Map)),
            Some("0" | "off") => (head, Some(Load::Read)),
            Some(other) => return Err(format!("map={other}: map=1 or map=0")),
            None => (rest, None),
        },
        None => (rest, None),
    };
    let (rest, read) = ReadRules::split(rest)?;
    let (path, tables) = match rest.rsplit_once("?tables=") {
        Some((path, tables)) => (path, Some(Path::new(tables))),
        None => (rest, None),
    };
    if path.contains('?') {
        return Err(format!(
            "{path}: the options are tables=, read= and map=, in this order"
        ));
    }
    Ok((Path::new(path), tables, load, read))
}

/// A `pfsearch:` name's preflop options ([`OPTION_KEYS`]), which come after its other
/// options (`FILE?tables=DIR&read=RULES&map=1&pf-iters=1600&pf-floor=0.02`, or
/// `FILE?pf-trigger=0.25`): the name without them, for [`split_name`] (or the bindings' own
/// reading), and the settings they give, the default's for every option not given. A key
/// given twice is an error.
pub fn split_settings(rest: &str) -> Result<(&str, TablePreflopSettings), String> {
    let at = [rest.find("?pf-"), rest.find("&pf-")]
        .into_iter()
        .flatten()
        .min();
    let mut settings = TablePreflopSettings::default();
    let Some(at) = at else {
        return Ok((rest, settings));
    };
    let mut seen: Vec<&str> = Vec::new();
    for option in rest[at + 1..].split('&') {
        let (key, value) = option
            .split_once('=')
            .ok_or_else(|| format!("{option:?}: an option is KEY=VALUE"))?;
        if !OPTION_KEYS.contains(&key) {
            return Err(format!(
                "{key}=: the preflop options ({}) come last, and nothing else after them",
                OPTION_KEYS.join(", ")
            ));
        }
        if seen.contains(&key) {
            return Err(format!("{key}= is given twice"));
        }
        seen.push(key);
        settings.set(key, value)?;
    }
    Ok((&rest[..at], settings))
}

/// `search lbr6`'s opponents for `pfsearch:` names ([`lbr6::cli::OpponentHook`]): the file
/// with the preflop search on ([`TablePreflopSettings::default`], with the name's preflop
/// options, [`split_settings`]), the name's other options as the bindings read them
/// ([`split_name`]), the command's `--tables` and `--load` for those it
/// doesn't give (as for `lbr6`'s own `blueprint:` names). The name for reports is the name
/// as given. Its preflop leaf tables, `FILE.pfleaf`, must be there (`search leaf --start
/// flop`). `None` for any other name; an error for a name it can't read, a file without a
/// table spec, or a file or tables that can't be loaded. The agent is returned to be kept,
/// to read its counts after the run ([`report`]).
pub fn lbr6_searcher(
    spec: &str,
    tables: Option<&Path>,
    load: Load,
) -> Option<Result<(String, Arc<TablePreflop>), String>> {
    let rest = spec.strip_prefix(PREFIX)?;
    Some((|| {
        let (rest, settings) = split_settings(rest).map_err(|e| format!("{spec}: {e}"))?;
        let (path, own_tables, own_load, read) =
            split_name(rest).map_err(|e| format!("{spec}: {e}"))?;
        match TableBlueprint::spec_of(path) {
            Ok(Some(_)) => {}
            Ok(None) => return Err(format!("{spec}: pfsearch: is for table strategy files")),
            Err(e) => return Err(format!("{}: {e}", path.display())),
        }
        let agent = TablePreflop::open(
            path,
            own_tables.or(tables),
            read,
            Some(settings),
            own_load.unwrap_or(load),
        )
        .map_err(|e| format!("{spec}: {e}"))?;
        Ok((spec.to_string(), Arc::new(agent)))
    })())
}

/// What the agent did, for a report: its counts ([`TablePreflop::take_counts`], which this
/// takes) and the blueprint's decisions and off-tree share.
pub fn report<B: Bucketer + Sync>(agent: &TablePreflop<B>) -> serde_json::Value {
    let c = agent.take_counts();
    serde_json::json!({
        "preflop": c.preflop,
        "off_menu": c.off_menu,
        "two": c.two,
        "searched": c.searched,
        "fallback": c.fallback,
        "solves": c.solves,
        "blueprint_decisions": agent.bp.decisions(),
        "blueprint_off_tree_share": agent.bp.off_tree_share(),
    })
}
