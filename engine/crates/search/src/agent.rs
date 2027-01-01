//! The search agent: the blueprint before the flop, then a solve of every street from its
//! start, with both players' ranges there worked out from the betting.
//!
//! **Ranges.** Both players start the hand with every combo at weight 1. Each action
//! multiplies the actor's weights by the probability of that action for each combo, and
//! each board card removes the combos that hold it. The opponent's probabilities are the
//! blueprint's: the probability of the exact real action, or, when no live combo would make
//! it (an off-menu size), of the menu action the blueprint reads it as (the same
//! pseudo-harmonic mapping it plays with); when even that is 0 for every combo the weights
//! are kept. The searching player's own probabilities are those it really played with: the
//! blueprint's before the flop, and afterwards its own solved strategy at that decision, so
//! the hand it holds always stays in its range (with the blueprint's numbers it would drop
//! out whenever the search plays something the blueprint never would).
//!
//! **Range floor** (off by default, [`Settings::range_floor`]). An opponent off the
//! blueprint's model can reach a street with its real hand at weight 0. With a floor `f`,
//! the opponent's range at each street's start is mixed with `f` of its range at the start
//! of the street before (every combo at weight 1 before the flop), by mass
//! ([`crate::floor`]); the same at the preflop search's root, against the preflop's start.
//! After the flop the opponent's range is pruned first ([`Settings::prune`]) and the solve
//! takes it whole, so the floored combos are in it. The searcher's own range is never
//! floored.
//!
//! **Solving and re-solving.** At a decision on a street, the street is solved from its
//! start with the ranges there. Later on the same street the same solve is used while the
//! opponent's actions are in its tree (a raise within [`crate::street::tolerance`] of a
//! size in the tree counts as that size). When the opponent makes an action that is not in
//! it, the action is added to the tree and the street is solved again from its start, with
//! the searcher's earlier decisions on this street fixed to the strategy it played them with
//! (for every combo), so only the opponent's play and the searcher's later play can change.
//! This is unsafe re-solving (as Pluribus re-solves each betting round): the opponent's
//! range at the start of the street is taken as given, with no gadget holding the
//! opponent's values to what it could get before.
//!
//! **Preflop search** (off by default, [`Settings::preflop`]). Before the flop the blueprint
//! plays, unless the opponent has made a raise far from every raise of the menu there (a
//! share of the pot more than [`crate::solve::PreflopSettings::trigger`] from the nearest):
//! then the rest of the preflop is solved from just after that raise, over the 169
//! starting hands, with the flop starts valued from the preflop leaf tables
//! (`<strategy>.pfleaf`), and re-solved as the other streets are. The ranges at the raise
//! come from the betting before it, the raise itself read as the blueprint reads it
//! averaged over its draw; the ranges at the flop are those times the last preflop solve's
//! strategy at each action after the raise, for both players (the solve's model of the
//! opponent, and what the searcher played). Without the preflop tables the blueprint plays.
//! See the crate README, "Preflop search".
//!
//! **Value networks at the flop's leaves** (Phase 9, off by default,
//! [`Settings::leaf_source`]). With `fnet` or `tnet` the flop solve values every end of the
//! flop with a value network ([`SearchAgent::with_value_net`]) instead of the leaf tables;
//! the turn leaf tables are then not loaded. With a [`HarvestSink`]
//! ([`SearchAgent::with_harvest`]) each flop solve the agent runs also keeps its leaves'
//! ranges at one iteration (`crate::harvest`).
//!
//! Every solve depends only on the public state, so it is cached by the public betting, and
//! a match or an LBR run repeats exactly.

use std::collections::{HashMap, VecDeque};
use std::path::Path;
use std::sync::{Arc, Mutex};

use abstract_game::{pot_fraction, preflop_class, Bucketer, Menus, Offers};
use blueprint::{Blueprint, Buckets, Load};
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, Config, Move, State, Street};

use crate::cards::{blocked, card_mask, combo_cards, combo_index, NUM_COMBOS};
use crate::equity::{flop_equity, Equity};
use crate::harvest::HarvestSink;
use crate::leaf::{Header, LeafTables, Start};
use crate::netleaf::{LeafNet, NetLeaves};
use crate::real::{board_at, config, key, rebuild, street_start};
use crate::solve::{
    check_storage, solve_preflop, solve_street_with, Extras, Inputs, LeafSource, Settings,
    StreetSolve,
};
use crate::street::{find_action, legalize, legalize_with, player_of, Extra, Kind, StreetTree};

/// A map that forgets its oldest entries past a size.
pub(crate) struct Bounded<V> {
    map: HashMap<String, V>,
    order: VecDeque<String>,
    cap: usize,
}

impl<V: Clone> Bounded<V> {
    pub(crate) fn new(cap: usize) -> Self {
        Bounded {
            map: HashMap::new(),
            order: VecDeque::new(),
            cap,
        }
    }
    pub(crate) fn get(&self, k: &str) -> Option<V> {
        self.map.get(k).cloned()
    }
    pub(crate) fn insert(&mut self, k: String, v: V) {
        if self.map.insert(k.clone(), v).is_none() {
            self.order.push_back(k);
            while self.order.len() > self.cap {
                if let Some(old) = self.order.pop_front() {
                    self.map.remove(&old);
                }
            }
        }
    }
}

struct Caches {
    ranges: Bounded<Arc<[Vec<f64>; 2]>>,
    solves: Bounded<Arc<StreetSolve>>,
    /// Preflop solves, kept apart: there are few preflop lines and many boards, so the
    /// later streets' solves would push them out.
    preflop_solves: Bounded<Arc<StreetSolve>>,
    equity: Bounded<Arc<Equity>>,
}

/// One solve the agent ran, for timing reports.
#[derive(Clone, Debug)]
pub struct SolveRecord {
    pub street: Street,
    pub ms: f64,
    pub iterations: u32,
    /// The solve's stop, as a share of the pot: half its NashConv (its exploitability
    /// without a rake).
    pub exploitability: f64,
    /// The raw NashConv, as a share of the pot: twice `exploitability`, reported beside it at
    /// a raked table (Phase 10).
    pub nash_conv: f64,
    /// Whether the solve was at a raked table.
    pub raked: bool,
    pub combos: [usize; 2],
    pub resolve: bool,
    pub solver_nodes: usize,
}

/// Where a decision falls: the solve and its node, and the searcher's player there.
#[derive(Clone)]
pub struct Plan {
    pub solve: Arc<StreetSolve>,
    pub node: usize,
    pub player: usize,
}

pub struct SearchAgent<B = Arc<Buckets>> {
    pub bp: Arc<Blueprint<B>>,
    pub leaf: Option<Arc<LeafTables>>,
    /// The preflop leaf tables (flop starts), for the preflop search.
    pub preflop_leaf: Option<Arc<LeafTables>>,
    pub settings: Settings,
    menus: Menus,
    caches: Mutex<Caches>,
    records: Mutex<Vec<SolveRecord>>,
    /// Keep a record of every solve (for the timing report).
    pub keep_records: bool,
    /// What values the flop's leaves with [`Settings::leaf_source`] `fnet` or `tnet`.
    pub net: Option<Arc<dyn LeafNet>>,
    /// Where the flop solves' harvest goes, when it is kept.
    pub harvest: Option<Arc<HarvestSink>>,
}

/// How many entries each cache keeps.
pub const CACHE_ENTRIES: usize = 1024;
/// How many preflop solves the preflop cache keeps (under a megabyte each at 200 big
/// blinds).
pub const PREFLOP_CACHE_ENTRIES: usize = 4096;

impl SearchAgent<Arc<Buckets>> {
    /// The agent for a strategy file and its leaf tables (`<file>.leaf`, when there).
    pub fn load(strategy: &Path, settings: Settings) -> std::io::Result<SearchAgent> {
        SearchAgent::load_with(strategy, None, settings)
    }

    /// The same, with the bucket tables from `tables` instead of the folder the strategy
    /// file names (a file trained on another machine; the tables must still be the ones it
    /// was trained with).
    pub fn load_with(
        strategy: &Path,
        tables: Option<&Path>,
        settings: Settings,
    ) -> std::io::Result<SearchAgent> {
        SearchAgent::open(strategy, tables, settings, Load::Read)
    }

    /// [`SearchAgent::load_with`], with the strategy file and the leaf tables read into
    /// memory or memory-mapped ([`Load`], IDEAS.md A4): the same play, bit for bit. Mapped,
    /// the 200bb agent's 22 GB of leaf tables need not fit in memory: a decision reads the
    /// pages it needs and the system can drop them again.
    pub fn open(
        strategy: &Path,
        tables: Option<&Path>,
        settings: Settings,
        load: Load,
    ) -> std::io::Result<SearchAgent> {
        let bp = Arc::new(Blueprint::open(strategy, tables, load)?);
        SearchAgent::load_tables_for(bp, strategy, None, settings, load)
    }

    /// The agent on a loaded blueprint, with the leaf tables next to its strategy file
    /// (`<file>.leaf`, when there), checked against the file; and, with the preflop search
    /// on, the preflop leaf tables (`<file>.pfleaf`), which must be there
    /// ([`need_preflop_tables`]). Both are held as `settings.leaf_values` says.
    pub fn with_leaf_tables(
        bp: Arc<Blueprint<Arc<Buckets>>>,
        strategy: &Path,
        settings: Settings,
    ) -> std::io::Result<SearchAgent> {
        SearchAgent::load_tables_for(bp, strategy, None, settings, Load::Read)
    }

    /// [`SearchAgent::with_leaf_tables`], the tables read or mapped as `load` says.
    pub fn with_leaf_tables_as(
        bp: Arc<Blueprint<Arc<Buckets>>>,
        strategy: &Path,
        settings: Settings,
        load: Load,
    ) -> std::io::Result<SearchAgent> {
        SearchAgent::load_tables_for(bp, strategy, None, settings, load)
    }

    /// The same with the turn leaf tables in `leaf` (which must be there) instead of
    /// `<file>.leaf`, checked against the strategy file as those are. The preflop leaf
    /// tables are still `<file>.pfleaf`, needed with the preflop search on.
    pub fn with_leaf_file(
        bp: Arc<Blueprint<Arc<Buckets>>>,
        strategy: &Path,
        leaf: &Path,
        settings: Settings,
    ) -> std::io::Result<SearchAgent> {
        SearchAgent::load_tables_for(bp, strategy, Some(leaf), settings, Load::Read)
    }

    /// [`SearchAgent::with_leaf_file`], the tables read or mapped as `load` says.
    pub fn with_leaf_file_as(
        bp: Arc<Blueprint<Arc<Buckets>>>,
        strategy: &Path,
        leaf: &Path,
        settings: Settings,
        load: Load,
    ) -> std::io::Result<SearchAgent> {
        SearchAgent::load_tables_for(bp, strategy, Some(leaf), settings, load)
    }

    fn load_tables_for(
        bp: Arc<Blueprint<Arc<Buckets>>>,
        strategy: &Path,
        leaf: Option<&Path>,
        settings: Settings,
        load: Load,
    ) -> std::io::Result<SearchAgent> {
        settings
            .check_rake()
            .map_err(|e| std::io::Error::new(std::io::ErrorKind::InvalidInput, e))?;
        // With a value network at the flop's leaves the turn tables are never read.
        let by_net = settings.leaf_source != LeafSource::Tables;
        // A heads-up blueprint stores by decision point and its tables have no cells.
        let storage = |h: &Header| check_storage(h, None, None);
        let leaf = match leaf {
            _ if by_net => None,
            None => load_tables(
                &leaf_path(strategy),
                strategy,
                Start::Turn,
                &settings,
                load,
                &storage,
            )?,
            Some(path) => {
                match load_tables(path, strategy, Start::Turn, &settings, load, &storage)? {
                    Some(tables) => Some(tables),
                    None => {
                        return Err(std::io::Error::new(
                            std::io::ErrorKind::NotFound,
                            format!("{}: no such leaf table file", path.display()),
                        ))
                    }
                }
            }
        };
        let preflop_leaf = if settings.preflop.is_some() {
            let path = preflop_leaf_path(strategy);
            let tables = load_tables(&path, strategy, Start::Flop, &settings, load, &storage)?;
            need_preflop_tables(&settings, tables.is_some(), &path)?;
            tables
        } else {
            None
        };
        Ok(SearchAgent::new(bp, leaf, settings).with_preflop_leaf(preflop_leaf))
    }
}

/// With the preflop search on, an agent loaded from a strategy file needs its preflop leaf
/// tables: without them it would play the blueprint before the flop, as with the option
/// off, and a run meant to measure the search would measure nothing. An error naming the
/// file, then. (An agent built by hand, [`SearchAgent::new`] and
/// [`SearchAgent::with_preflop_leaf`], plays the blueprint there without them.)
pub fn need_preflop_tables(settings: &Settings, loaded: bool, path: &Path) -> std::io::Result<()> {
    if settings.preflop.is_some() && !loaded {
        return Err(std::io::Error::new(
            std::io::ErrorKind::NotFound,
            format!(
                "{}: the preflop search is on and needs these preflop leaf tables \
                 (`search leaf --start flop`)",
                path.display()
            ),
        ));
    }
    Ok(())
}

/// The leaf tables at `path` for `strategy`, when the file is there, held as
/// `settings.leaf_values` says, read or mapped as `load` says. The header is read first:
/// tables for another file, of another street, with too few lanes, or that `storage` refuses
/// (the blueprint's storage groups and the tables' cells, [`check_storage`], design B) are
/// refused before gigabytes load.
pub(crate) fn load_tables(
    path: &Path,
    strategy: &Path,
    start: Start,
    settings: &Settings,
    load: Load,
    storage: &dyn Fn(&Header) -> Result<(), String>,
) -> std::io::Result<Option<Arc<LeafTables>>> {
    if !path.exists() {
        return Ok(None);
    }
    let bad = |e: String| {
        std::io::Error::new(
            std::io::ErrorKind::InvalidData,
            format!("{}: {e}", path.display()),
        )
    };
    let header = LeafTables::read_header(path)?;
    crate::solve::check_lanes(header.lanes, settings.leaf_choice).map_err(bad)?;
    crate::solve::check_table_rake(&header, &settings.rake).map_err(bad)?;
    if header.start != start {
        return Err(bad(format!(
            "these are {} tables, not {} tables",
            header.start.name(),
            start.name()
        )));
    }
    storage(&header).map_err(bad)?;
    let hash = crate::leaf::file_hash(strategy)?;
    if header.strategy_hash != hash {
        return Err(bad("built from another strategy file".into()));
    }
    Ok(Some(Arc::new(LeafTables::open_as(
        path,
        settings.leaf_values,
        load,
    )?)))
}

impl<B: Bucketer + Sync + Send> SearchAgent<B> {
    pub fn new(
        bp: Arc<Blueprint<B>>,
        leaf: Option<Arc<LeafTables>>,
        settings: Settings,
    ) -> SearchAgent<B> {
        if let Err(e) = settings.check_rake() {
            panic!("{e}");
        }
        if let Err(e) = settings.check_range_floor() {
            panic!("{e}");
        }
        if let Some(tables) = &leaf {
            if let Err(e) = crate::solve::check_lanes(tables.header.lanes, settings.leaf_choice) {
                panic!("{e}");
            }
            if let Err(e) = crate::solve::check_table_rake(&tables.header, &settings.rake) {
                panic!("{e}");
            }
            // A heads-up blueprint stores by decision point, on its own flop buckets.
            if let Err(e) = check_storage(&tables.header, None, None) {
                panic!("{e}");
            }
            assert_eq!(
                tables.precision(),
                settings.leaf_values,
                "the leaf tables are held as the settings say"
            );
        }
        let menus = bp.game().config().menus.clone();
        SearchAgent {
            bp,
            leaf,
            preflop_leaf: None,
            settings,
            menus,
            caches: Mutex::new(Caches {
                ranges: Bounded::new(CACHE_ENTRIES),
                solves: Bounded::new(CACHE_ENTRIES),
                preflop_solves: Bounded::new(PREFLOP_CACHE_ENTRIES),
                equity: Bounded::new(64),
            }),
            records: Mutex::new(Vec::new()),
            keep_records: false,
            net: None,
            harvest: None,
        }
    }

    /// The agent with `net` at the flop's leaves: a network of the kind
    /// [`Settings::leaf_source`] names (F for `fnet`, T for `tnet`, averaged over the turn
    /// card).
    pub fn with_value_net(self, net: Arc<valuenet::Net>) -> Result<SearchAgent<B>, String> {
        let want = self.settings.leaf_source.net_kind().ok_or_else(|| {
            "a value network needs leaf source fnet or tnet".to_string()
        })?;
        if net.header.kind != want {
            return Err(format!(
                "leaf source {} needs a {} network, not a {} one",
                self.settings.leaf_source.name(),
                want.name(),
                net.header.kind.name()
            ));
        }
        let leaves = NetLeaves::new(net, 3)?;
        Ok(self.with_leaf_net(Arc::new(leaves)))
    }

    /// The agent with anything that values the flop's leaves (a network, or in the tests
    /// exact solves).
    pub fn with_leaf_net(mut self, net: Arc<dyn LeafNet>) -> SearchAgent<B> {
        assert_eq!(net.board_cards(), 3, "the flop's leaves have 3 board cards");
        self.net = Some(net);
        self
    }

    /// The agent keeping its flop solves' harvest in `sink`.
    pub fn with_harvest(mut self, sink: Arc<HarvestSink>) -> SearchAgent<B> {
        self.harvest = Some(sink);
        self
    }

    /// The agent with `tables` as its preflop leaf tables (flop starts, with the lanes the
    /// settings' leaf choice needs). The preflop is searched only with them and
    /// [`Settings::preflop`] on.
    pub fn with_preflop_leaf(mut self, tables: Option<Arc<LeafTables>>) -> SearchAgent<B> {
        if let Some(t) = &tables {
            assert_eq!(
                t.header.start,
                Start::Flop,
                "preflop leaf tables start the flop"
            );
            if let Err(e) = crate::solve::check_lanes(t.header.lanes, self.settings.leaf_choice) {
                panic!("{e}");
            }
            if let Err(e) = check_storage(&t.header, None, None) {
                panic!("{e}");
            }
            assert_eq!(
                t.precision(),
                self.settings.leaf_values,
                "the preflop leaf tables are held as the settings say"
            );
        }
        self.preflop_leaf = tables;
        self
    }

    /// Whether the preflop is searched after an off-menu raise.
    pub fn searches_preflop(&self) -> bool {
        self.settings.preflop.is_some() && self.preflop_leaf.is_some()
    }

    /// The preflop search's root in `history` for the searcher in seat `me`: the index of
    /// the opponent's first preflop raise that is off the menu (see
    /// [`crate::solve::PreflopSettings::trigger`]), or `None`.
    pub fn preflop_root(&self, cfg: &Config, history: &[Move], me: usize) -> Option<usize> {
        let trigger = self.settings.preflop.as_ref()?.trigger;
        let mut menu = Vec::new();
        for (i, m) in history.iter().enumerate() {
            if m.street != Street::Preflop {
                break;
            }
            let Action::RaiseTo(to) = m.action else {
                continue;
            };
            if m.seat as usize == me {
                continue;
            }
            let state = rebuild(cfg, &history[..i], &[]);
            menu.clear();
            self.menus.actions(&state, &mut menu);
            if off_menu(&state, &menu, to, trigger) {
                return Some(i);
            }
        }
        None
    }

    /// Both seats' per-combo weights just after the preflop search's root (history move
    /// `root`): every move before it as [`Self::update`] reads it, and the raise itself
    /// read the way the blueprint reads it, averaged over the blueprint's draw between the
    /// two sizes around it.
    fn root_ranges(&self, public: &PublicState<'_>, root: usize, me: usize) -> Arc<[Vec<f64>; 2]> {
        let k = format!("P{me}|{}", key(public, root + 1, Street::Preflop));
        if let Some(r) = self.caches.lock().unwrap().ranges.get(&k) {
            return r;
        }
        let cfg = config(public);
        let mut r = [vec![1.0; NUM_COMBOS], vec![1.0; NUM_COMBOS]];
        for i in 0..root {
            self.update(&cfg, public, i, me, &mut r);
        }
        let m = public.history()[root];
        let state = rebuild(&cfg, &public.history()[..root], &[]);
        let before = PublicState::new(&state);
        let w = &mut r[m.seat as usize];
        let live: Vec<usize> = (0..NUM_COMBOS).filter(|&c| w[c] > 0.0).collect();
        let hands: Vec<[Card; 2]> = live.iter().map(|&c| combo_cards(c)).collect();
        let mut p = vec![0.0; live.len()];
        self.bp
            .mapped_action_prob_for_range(&before, m.action, &hands, &mut p);
        if live.iter().zip(&p).map(|(&c, x)| w[c] * x).sum::<f64>() > 0.0 {
            for (&c, &x) in live.iter().zip(&p) {
                w[c] *= x;
            }
        }
        if let Some(f) = self.settings.range_floor {
            crate::floor::apply(&mut r[1 - me], &crate::floor::uniform(), 0, f);
        }
        let r = Arc::new(r);
        self.caches.lock().unwrap().ranges.insert(k, Arc::clone(&r));
        r
    }

    /// Both seats' weights at the start of the flop after a searched preflop: the ranges
    /// at the root times the last preflop solve's strategy at every action after it (the
    /// searcher's as it played, the opponent's as the solve models it). `None` when the
    /// preflop was not searched.
    fn searched_preflop_ranges(
        &self,
        public: &PublicState<'_>,
        me: usize,
    ) -> Option<[Vec<f64>; 2]> {
        if !self.searches_preflop() {
            return None;
        }
        let history = public.history();
        let end = street_start(history, Street::Flop);
        let cfg = config(public);
        let root = self.preflop_root(&cfg, &history[..end], me)?;
        let last = (root + 1..end)
            .rev()
            .find(|&j| history[j].seat as usize == me)?;
        let state = rebuild(&cfg, &history[..last], &[]);
        let plan = self.plan(&PublicState::new(&state))?;
        let solve = &plan.solve;
        let mut r = (*self.root_ranges(public, root, me)).clone();
        let mut at = 0;
        for m in &history[root + 1..end] {
            let node = &solve.tree.nodes[at];
            let Kind::Decision {
                player,
                actions,
                children,
            } = &node.kind
            else {
                return None;
            };
            let a = find_action(&node.state, actions, m.action)?;
            let k = actions.len();
            let probs = &solve.strategy[at];
            let w = &mut r[m.seat as usize];
            debug_assert_eq!(solve.tree.seats[*player], m.seat as usize);
            let p: Vec<f64> = (0..NUM_COMBOS)
                .map(|c| probs[preflop_class(combo_cards(c)) as usize * k + a] as f64)
                .collect();
            if w.iter().zip(&p).map(|(x, y)| x * y).sum::<f64>() > 0.0 {
                for (x, y) in w.iter_mut().zip(&p) {
                    *x *= y;
                }
            }
            at = children[a];
        }
        Some(r)
    }

    pub fn take_records(&self) -> Vec<SolveRecord> {
        std::mem::take(&mut self.records.lock().unwrap())
    }

    /// Forget every cached range and solve.
    pub fn clear(&self) {
        let mut c = self.caches.lock().unwrap();
        c.ranges = Bounded::new(CACHE_ENTRIES);
        c.solves = Bounded::new(CACHE_ENTRIES);
        c.preflop_solves = Bounded::new(PREFLOP_CACHE_ENTRIES);
        c.equity = Bounded::new(64);
    }

    /// Both seats' weights over the 1,326 combos at the start of `street`, for the
    /// agent searching in seat `me`.
    pub fn street_ranges(
        &self,
        public: &PublicState<'_>,
        street: Street,
        me: usize,
    ) -> Arc<[Vec<f64>; 2]> {
        let history = public.history();
        let len = street_start(history, street);
        let k = format!("R{me}|{}", key(public, len, street));
        if let Some(r) = self.caches.lock().unwrap().ranges.get(&k) {
            return r;
        }
        let r = Arc::new(self.compute_ranges(public, street, me));
        self.caches.lock().unwrap().ranges.insert(k, Arc::clone(&r));
        r
    }

    fn compute_ranges(&self, public: &PublicState<'_>, street: Street, me: usize) -> [Vec<f64>; 2] {
        if street == Street::Preflop {
            return [vec![1.0; NUM_COMBOS], vec![1.0; NUM_COMBOS]];
        }
        let prev = match street {
            Street::Flop => Street::Preflop,
            Street::Turn => Street::Flop,
            _ => Street::Turn,
        };
        let searched = match street {
            Street::Flop => self.searched_preflop_ranges(public, me),
            _ => None,
        };
        // The ranges at the start of the street whose actions are applied here: the floor's
        // `w0` (the preflop's every combo at weight 1, or the last street's ranges).
        let (mut r, start) = match searched {
            Some(r) => (r, None),
            None => {
                let start = self.street_ranges(public, prev, me);
                let mut r = (*start).clone();
                let history = public.history();
                let cfg = config(public);
                let (from, to) = (street_start(history, prev), street_start(history, street));
                for i in from..to {
                    self.update(&cfg, public, i, me, &mut r);
                }
                (r, Some(start))
            }
        };
        let mask = card_mask(board_at(public.board(), street));
        for w in r.iter_mut() {
            for (c, x) in w.iter_mut().enumerate() {
                if blocked(c, mask) {
                    *x = 0.0;
                }
            }
        }
        if let Some(f) = self.settings.range_floor {
            // Pruned first, as the solve would; the solve then takes it whole.
            let opp = 1 - me;
            crate::floor::prune(&mut r[opp], mask, self.settings.prune);
            match &start {
                Some(s) => crate::floor::apply(&mut r[opp], &s[opp], mask, f),
                None => crate::floor::apply(&mut r[opp], &crate::floor::uniform(), mask, f),
            }
        }
        r
    }

    /// Multiplies the weights of the actor of history move `i` by its probabilities.
    fn update(
        &self,
        cfg: &Config,
        public: &PublicState<'_>,
        i: usize,
        me: usize,
        r: &mut [Vec<f64>; 2],
    ) {
        let m = public.history()[i];
        let seat = m.seat as usize;
        let state = rebuild(cfg, &public.history()[..i], public.board());
        let before = PublicState::new(&state);
        let mask = card_mask(before.board());
        let w = &mut r[seat];
        let live: Vec<usize> = (0..NUM_COMBOS)
            .filter(|&c| w[c] > 0.0 && !blocked(c, mask))
            .collect();
        if live.is_empty() {
            return;
        }
        let mut p = vec![0.0; live.len()];
        if seat == me {
            if let Some(plan) = self.plan(&before) {
                let node = &plan.solve.tree.nodes[plan.node];
                let Kind::Decision { actions, .. } = &node.kind else {
                    return;
                };
                let Some(a) = find_action(&node.state, actions, m.action) else {
                    return;
                };
                let k = actions.len();
                let probs = &plan.solve.strategy[plan.node];
                for (slot, &c) in p.iter_mut().zip(&live) {
                    *slot = match plan.solve.position(plan.player, c) {
                        Some(pos) => probs[pos * k + a] as f64,
                        None => 0.0,
                    };
                }
                for (&c, &x) in live.iter().zip(&p) {
                    w[c] *= x;
                }
                return;
            }
            // The blueprint played this decision: fall through to its probabilities.
        }
        let hands: Vec<[Card; 2]> = live.iter().map(|&c| combo_cards(c)).collect();
        self.bp
            .action_prob_for_range(&before, m.action, &hands, &mut p);
        let mass = |p: &[f64]| live.iter().zip(p).map(|(&c, x)| w[c] * x).sum::<f64>();
        if mass(&p) <= 0.0 {
            self.bp
                .read_action_prob_for_range(&before, m.action, &hands, &mut p);
            if mass(&p) <= 0.0 {
                return; // nothing explains the action: keep the range
            }
        }
        for (&c, &x) in live.iter().zip(&p) {
            w[c] *= x;
        }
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
    /// `None` when the street can't be solved (the blueprint plays). Before the flop there
    /// is a solve only after an opponent's off-menu raise, with the preflop search on.
    pub fn plan(&self, public: &PublicState<'_>) -> Option<Plan> {
        // Without its network a flop solve would fail and the blueprint play the flop: a run
        // meant to measure the network would measure nothing.
        assert!(
            self.settings.leaf_source == LeafSource::Tables || self.net.is_some(),
            "leaf source {} needs a value network (SearchAgent::with_value_net)",
            self.settings.leaf_source.name()
        );
        let street = public.street();
        if public.num_players() != 2 {
            return None;
        }
        let me = public.current_player()?;
        let history = public.history();
        let cfg = config(public);
        // Where the solve starts: the street's start, or just after the preflop's root.
        let (start, root) = if street == Street::Preflop {
            if !self.searches_preflop() {
                return None;
            }
            let root = self.preflop_root(&cfg, history, me)?;
            (root + 1, Some(root))
        } else {
            (street_start(history, street), None)
        };
        let actions: Vec<Action> = history[start..].iter().map(|m| m.action).collect();
        let mine: Vec<usize> = (0..actions.len())
            .filter(|&k| history[start + k].seat as usize == me)
            .chain(std::iter::once(actions.len()))
            .collect();
        let start_state = rebuild(&cfg, &history[..start], public.board());
        let player = player_of(&start_state, me);
        let mut prev: Option<Arc<StreetSolve>> = None;
        let mut frozen: Vec<(Vec<Action>, Vec<f32>)> = Vec::new();
        for &k in &mine {
            let ck = format!("S{me}|{}", key(public, start + k, street));
            let cached = {
                let c = self.caches.lock().unwrap();
                match root {
                    Some(_) => c.preflop_solves.get(&ck),
                    None => c.solves.get(&ck),
                }
            };
            let solve = match cached {
                Some(s) => s,
                None => {
                    let s = match &prev {
                        Some(p) if p.tree.walk(&actions[..k]).is_ok() => Arc::clone(p),
                        _ => {
                            let extras = self.extras_for(
                                &start_state,
                                prev.as_ref().map(|p| p.extras.clone()).unwrap_or_default(),
                                &actions[..k],
                            )?;
                            let ranges = match root {
                                Some(i) => self.root_ranges(public, i, me),
                                None => self.street_ranges(public, street, me),
                            };
                            let bb = start_state.big_blind_seat();
                            let weights = [&ranges[bb][..], &ranges[1 - bb][..]];
                            let board = board_at(public.board(), street);
                            let inputs = Inputs {
                                start: &start_state,
                                board,
                                weights,
                                extras,
                                frozen: frozen.clone(),
                                searcher: player,
                            };
                            let eq = |f: &[Card], c: [&[usize]; 2]| self.equity(f, c);
                            let on_flop = street == Street::Flop;
                            let solve_extras = Extras {
                                net: self.net.as_deref(),
                                harvest: match &self.harvest {
                                    Some(h) if on_flop => Some(h.seed_for(&ck)),
                                    _ => None,
                                },
                                root_values: false,
                                best_response: false,
                                bound: Default::default(),
                                ..Extras::default()
                            };
                            let solved = match root {
                                Some(_) => solve_preflop(
                                    &*self.bp,
                                    self.preflop_leaf.as_deref(),
                                    &self.menus,
                                    &self.settings,
                                    &inputs,
                                ),
                                None => solve_street_with(
                                    &*self.bp,
                                    self.leaf.as_deref(),
                                    &solve_extras,
                                    &self.menus,
                                    &self.settings,
                                    &inputs,
                                    Some(&eq),
                                ),
                            }
                            .ok()?;
                            if let (Some(sink), true) = (&self.harvest, on_flop) {
                                let node = |st: &State| self.bp.decision_point(&PublicState::new(st));
                                sink.push(crate::harvest::records(
                                    &solved, &ck, player, board, &node,
                                ));
                            }
                            if self.keep_records {
                                self.records.lock().unwrap().push(SolveRecord {
                                    street,
                                    ms: solved.ms,
                                    iterations: solved.iterations,
                                    exploitability: solved.exploitability,
                                    nash_conv: 2.0 * solved.exploitability,
                                    raked: !self.settings.rake.is_none(),
                                    combos: [solved.combos[0].len(), solved.combos[1].len()],
                                    resolve: prev.is_some(),
                                    solver_nodes: solved.solver_nodes,
                                });
                            }
                            Arc::new(solved)
                        }
                    };
                    let mut c = self.caches.lock().unwrap();
                    match root {
                        Some(_) => c.preflop_solves.insert(ck, Arc::clone(&s)),
                        None => c.solves.insert(ck, Arc::clone(&s)),
                    }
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

    /// `extras` plus every action of `actions` (the street so far) the tree doesn't have.
    fn extras_for(
        &self,
        start: &nlhe::State,
        extras: Vec<Extra>,
        actions: &[Action],
    ) -> Option<Vec<Extra>> {
        extras_for(start, &self.menus, extras, actions)
    }
}

/// The searcher's action probabilities with `hole` at `plan`, as real actions legal
/// at `public`; `false` when the hand is not in the solve.
pub(crate) fn plan_probs(
    plan: &Plan,
    public: &PublicState<'_>,
    hole: [Card; 2],
    out: &mut ActionProbs,
) -> bool {
    let c = combo_index(hole[0], hole[1]);
    let Some(pos) = plan.solve.position(plan.player, c) else {
        return false;
    };
    let Kind::Decision { actions, .. } = &plan.solve.tree.nodes[plan.node].kind else {
        return false;
    };
    row_probs(actions, plan.solve.played(plan.node, pos), public, out)
}

/// A hand's row of a solve at a decision with `actions`, as probabilities of the real actions
/// legal at `public` ([`plan_probs`]): actions the real state reads as one merged, nothing for
/// an action at probability 0; `false` when the row has nothing.
pub(crate) fn row_probs(
    actions: &[Action],
    row: &[f32],
    public: &PublicState<'_>,
    out: &mut ActionProbs,
) -> bool {
    let legal = public.legal_actions();
    let mut merged: Vec<(Action, f64)> = Vec::with_capacity(actions.len());
    for (&a, &p) in actions.iter().zip(row) {
        if p <= 0.0 {
            continue;
        }
        let a = legalize_with(&legal, a);
        match merged.iter_mut().find(|(b, _)| *b == a) {
            Some(slot) => slot.1 += p as f64,
            None => merged.push((a, p as f64)),
        }
    }
    let total: f64 = merged.iter().map(|x| x.1).sum();
    if total <= 0.0 {
        return false;
    }
    for (a, p) in merged {
        out.push(a, p / total);
    }
    true
}

/// `extras` plus every action of `actions` (a street so far, from `start`) the tree built
/// with `menus` doesn't have; `None` when the tree can't reach one of them.
pub(crate) fn extras_for(
    start: &nlhe::State,
    menus: &dyn Offers,
    mut extras: Vec<Extra>,
    actions: &[Action],
) -> Option<Vec<Extra>> {
    for _ in 0..=actions.len() {
        let tree = StreetTree::build(start, menus, &extras);
        match tree.walk(actions) {
            Ok(_) => return Some(extras),
            Err(j) => {
                let at = tree.walk(&actions[..j]).ok()?;
                let node = &tree.nodes[at];
                if !matches!(node.kind, Kind::Decision { .. }) {
                    return None;
                }
                extras.push(Extra {
                    path: node.path.clone(),
                    action: legalize(&node.state, actions[j]),
                });
            }
        }
    }
    None
}

/// Whether a raise to `to` at `state` is off `menu` (the menu's actions there): its size as
/// a share of the pot ([`pot_fraction`]) more than `trigger` from every menu raise,
/// relatively. A raise within [`crate::street::tolerance`] of a menu raise is on it.
pub fn off_menu(state: &State, menu: &[Action], to: u32, trigger: f64) -> bool {
    if find_action(state, menu, Action::RaiseTo(to)).is_some() {
        return false;
    }
    let x = pot_fraction(state, to);
    menu.iter().all(|a| match *a {
        Action::RaiseTo(y) => {
            let f = pot_fraction(state, y);
            (x - f).abs() > trigger * f
        }
        _ => true,
    })
}

/// Where the leaf tables of a strategy file are kept.
pub fn leaf_path(strategy: &Path) -> std::path::PathBuf {
    let mut s = strategy.as_os_str().to_owned();
    s.push(".leaf");
    s.into()
}

/// Where the preflop leaf tables of a strategy file are kept (the leaves where the flop
/// starts, for the preflop search).
pub fn preflop_leaf_path(strategy: &Path) -> std::path::PathBuf {
    let mut s = strategy.as_os_str().to_owned();
    s.push(".pfleaf");
    s.into()
}

impl<B: Bucketer + Sync + Send> Strategy for SearchAgent<B> {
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
