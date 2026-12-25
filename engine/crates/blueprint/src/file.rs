//! The strategy file: a trained blueprint's average strategy, compact and dense.
//!
//! Every information set of the abstract game is a decision point of the betting tree and
//! a bucket of its street, so the strategy is stored as one block per decision point,
//! `buckets x actions` probabilities each, in decision point order. No keys are stored:
//! the place of a probability says which information set and action it is for.
//!
//! A game that shares storage (design B's E4a, [`GameInfo::groups`]) has one block per
//! storage group instead, in group order, which every decision point of the group reads
//! ([`Layout::node_start`]). Its file is format 2 ([`FORMAT_VERSION_SHARED`]) and its header
//! records the groups; every other file is format 1, byte for byte as before. Readers take
//! both and refuse a file whose format and groups disagree (part 4 of
//! `docs/research/runs/s1b/blueprint2/INTERFACES.md`).
//!
//! | Bytes | What |
//! | --- | --- |
//! | 8 | The text `PSBLUEP` and a newline |
//! | 4 | Format version: 1, or 2 when the game shares storage |
//! | 4 | Length `H` of the header |
//! | `H` | The header as JSON ([`Header`]) |
//! | slots x 2 | Each probability times 65,535, rounded, as a little-endian `u16`. An information set's numbers sum to exactly 65,535, or are all 0 when training never reached it (it is then played uniformly) |
//! | 8 | XXH64 (seed 0) of every byte before it |
//!
//! Writing a file from a solver, and measuring how far it moved from another, run on every
//! core (rayon's pool, `RAYON_NUM_THREADS` to limit it), with the same bytes on any number;
//! saving and loading stream, so a file takes its own size in memory and no more.
//!
//! A table game's file (Phase 8, [`StrategyFile::from_table_solver`]) is the same format:
//! its header's game records the seats (`players`) and a table menu, and `table` holds its
//! [`TableSpec`]. A heads-up header has neither, so heads-up files are as they were.
//!
//! The same strategy can also lie in a small form ([`crate::small`]), which begins with other bytes.
//! [`StrategyFile::open`], [`StrategyFile::read_header`] and [`StrategyFile::fingerprint`] take both.
//! [`StrategyFile::load`] and [`StrategyFile::from_bytes`], which hold every number in one array, refuse it.

use std::fs;
use std::io::{self, BufReader, BufWriter, Read, Seek, SeekFrom, Write};
use std::path::Path;
use std::sync::atomic::{AtomicU16, AtomicU64, Ordering};
use std::sync::Arc;

use abstract_game::{AbstractGame, BettingTree, Bucketer, Rake, TableGame};
use abstraction::xxh64::Xxh64;
use cfr::{DenseLayout, Game, Mccfr};
use memmap2::Advice;
use rayon::prelude::*;
use serde::{Deserialize, Serialize};

use crate::buckets::TablesInfo;
use crate::probs::{map_file, open_uncached, Load, Probs};
use crate::small::{self, Small};
use crate::spec::{describe_menu, describe_table_menus, ShareRule, Spec, TableSpec};

pub const MAGIC: &[u8; 8] = b"PSBLUEP\n";
pub const FORMAT_VERSION: u32 = 1;
/// The format of a file whose game shares storage ([`GameInfo::groups`], design B's E4a).
/// Files of unshared games stay format 1, byte for byte; readers that know groups take both
/// (part 4 of `docs/research/runs/s1b/blueprint2/INTERFACES.md`), and older readers refuse a
/// shared file by its format rather than misread it.
pub const FORMAT_VERSION_SHARED: u32 = 2;
/// What an information set's numbers sum to.
pub const ONE: u32 = u16::MAX as u32;

/// Probabilities written or read at a time when a file streams.
const CHUNK: usize = 1 << 19;

/// The game a strategy is for, as the header records it.
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct GameInfo {
    pub stack: u32,
    pub small_blind: u32,
    pub big_blind: u32,
    /// The menu in words ([`describe_menu`]).
    pub menu: String,
    pub decision_points: u64,
    pub actions: u64,
    /// Buckets on each street (0 for streets nobody acts on).
    pub buckets: [u64; 4],
    /// Seats at the table. Left out of the header for the heads-up game, so heads-up files
    /// read and write as they did before table games.
    #[serde(default = "two", skip_serializing_if = "is_two")]
    pub players: u32,
    /// Each seat's ante in chips (Phase 10). Left out of the header when 0, so files
    /// without antes read and write as before.
    #[serde(default, skip_serializing_if = "is_zero")]
    pub ante: u32,
    /// The rake the strategy was trained with, in chips (Phase 10). Left out of the header
    /// when there is none.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub rake: Option<RakeInfo>,
    /// The storage groups when the game shares storage (design B's E4a): blocks are then
    /// one per group, not one per decision point. Left out of the header for unshared games,
    /// so their files read and write as before.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub groups: Option<GroupsInfo>,
}

/// A shared game's storage groups as the header records them ([`abstract_game::GroupMap`]).
/// `decision_points` and `actions` in [`GameInfo`] stay the tree's; the blocks are `count`.
#[derive(Clone, Debug, PartialEq, Eq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct GroupsInfo {
    /// Storage groups.
    pub count: u64,
    /// The bands the groups were built with (`None` for an assignment made in a test).
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub share: Option<ShareRule>,
    /// [`abstract_game::GroupMap::fingerprint`]: the assignment, checked when a file is
    /// opened against its game.
    pub fingerprint: u64,
}

impl GroupsInfo {
    /// The record of `game`'s groups: `None` for an unshared game.
    pub fn of_table<B: Bucketer>(game: &TableGame<B>) -> Option<GroupsInfo> {
        game.group_map().map(|map| GroupsInfo {
            count: map.len() as u64,
            share: map.spec().map(ShareRule::of),
            fingerprint: map.fingerprint(),
        })
    }
}

/// A rake in chips as a header records it: [`nlhe::Rake`]'s fields.
#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct RakeInfo {
    /// The rate in hundredths of a percent: 500 is 5%.
    pub basis_points: u32,
    /// The most a hand pays, in chips, or none.
    pub cap: Option<u32>,
    pub no_flop_no_drop: bool,
}

impl RakeInfo {
    /// The record of a rake: `None` for none.
    pub fn of(rake: &Rake) -> Option<RakeInfo> {
        (*rake != Rake::NONE).then_some(RakeInfo {
            basis_points: rake.basis_points,
            cap: rake.cap,
            no_flop_no_drop: rake.no_flop_no_drop,
        })
    }

    /// The rake a record names; `None` is no rake.
    pub fn rake(info: Option<RakeInfo>) -> Rake {
        info.map_or(Rake::NONE, |r| {
            Rake::new(r.basis_points, r.cap, r.no_flop_no_drop)
        })
    }
}

fn two() -> u32 {
    2
}

fn is_two(n: &u32) -> bool {
    *n == 2
}

fn is_zero(n: &u32) -> bool {
    *n == 0
}

impl GameInfo {
    pub fn of<B: Bucketer>(game: &AbstractGame<B>) -> GameInfo {
        let c = game.config();
        GameInfo {
            stack: c.stack,
            small_blind: c.small_blind,
            big_blind: c.big_blind,
            menu: describe_menu(&c.menus),
            decision_points: game.tree().len() as u64,
            actions: game.tree().num_actions() as u64,
            buckets: game.buckets(),
            players: 2,
            ante: c.ante,
            rake: RakeInfo::of(&c.rake),
            groups: None,
        }
    }

    /// The header's record of a table game. A table game of two players is not the heads-up
    /// game (its tree comes from a table menu), so its menu reads as a table menu.
    pub fn of_table<B: Bucketer>(game: &TableGame<B>) -> GameInfo {
        GameInfo {
            stack: game.stack_bb() * 100,
            small_blind: 50,
            big_blind: 100,
            menu: describe_table_menus(game.menus()),
            decision_points: game.tree().len() as u64,
            actions: game.tree().num_actions() as u64,
            buckets: game.buckets(),
            players: game.players() as u32,
            ante: game.rules().ante,
            rake: RakeInfo::of(&game.rules().rake),
            groups: GroupsInfo::of_table(game),
        }
    }

    /// The record of `game`'s exact version: the same table, every decision point its own
    /// block (no `groups`). A response to a shared strategy file ([`crate::respond`]) is a
    /// file of this game. For an unshared game it is [`GameInfo::of_table`].
    pub fn of_table_exact<B: Bucketer>(game: &TableGame<B>) -> GameInfo {
        GameInfo {
            groups: None,
            ..GameInfo::of_table(game)
        }
    }

    /// The rake the strategy was trained with, in chips.
    pub fn rake(&self) -> Rake {
        RakeInfo::rake(self.rake)
    }

    /// The format of a file of this game: [`FORMAT_VERSION_SHARED`] when it shares storage,
    /// [`FORMAT_VERSION`] otherwise.
    pub fn format_version(&self) -> u32 {
        if self.groups.is_some() {
            FORMAT_VERSION_SHARED
        } else {
            FORMAT_VERSION
        }
    }
}

/// Whether a strategy trained with `trained`'s rake may play at a table with `table`'s: a
/// strategy trained with a rake plays only where the rake is the same, unless `asked`
/// (Phase 10, section 3.2). A strategy trained without one plays anywhere: an unraked
/// blueprint is the opponent the raked agents are measured against.
pub fn check_rake(trained: &Rake, table: &Rake, asked: bool) -> Result<(), String> {
    if *trained == Rake::NONE || trained == table || asked {
        return Ok(());
    }
    Err(format!(
        "the strategy was trained with a rake ({} basis points, cap {:?} chips, no flop no \
         drop {}) and the table's is {}: ask for it to play anyway",
        trained.basis_points,
        trained.cap,
        trained.no_flop_no_drop,
        if *table == Rake::NONE {
            "none".to_string()
        } else {
            format!(
                "{} basis points, cap {:?} chips, no flop no drop {}",
                table.basis_points, table.cap, table.no_flop_no_drop
            )
        }
    ))
}

/// Whether a strategy trained with an ante of `trained` chips may play at a table whose
/// ante is `table` chips, as [`check_rake`] for the rake: a strategy trained with an ante
/// plays only where the ante is the same, unless `asked` (Phase 10). A strategy trained
/// without one plays anywhere.
pub fn check_ante(trained: u32, table: u32, asked: bool) -> Result<(), String> {
    if trained == 0 || trained == table || asked {
        return Ok(());
    }
    Err(format!(
        "the strategy was trained with an ante of {trained} chips and the table's is \
         {table}: ask for it to play anyway"
    ))
}

/// A game whose average strategy a strategy file holds: one block of `buckets x actions`
/// probabilities per decision point, or per storage group when the game shares storage, found
/// from information set keys numbered `bucket x blocks + block`, as both abstract games number
/// them ([`Layout::place`]).
pub trait FileGame: Game {
    /// What the header records of the game.
    fn game_info(&self) -> GameInfo;
    /// Where each block starts.
    fn layout(&self) -> Layout;
    /// Pluribus's memory layout for training ([`crate::dense`]): a group per decision point,
    /// a member per bucket, strategy sums kept everywhere. `None` where a game has none.
    fn dense_layout(&self) -> Option<DenseLayout> {
        None
    }
}

impl<B: Bucketer> FileGame for AbstractGame<B> {
    fn game_info(&self) -> GameInfo {
        GameInfo::of(self)
    }
    fn layout(&self) -> Layout {
        Layout::of(self)
    }
}

impl<B: Bucketer> FileGame for TableGame<B> {
    fn game_info(&self) -> GameInfo {
        GameInfo::of_table(self)
    }
    fn layout(&self) -> Layout {
        Layout::of_table(self)
    }
    fn dense_layout(&self) -> Option<DenseLayout> {
        Some(crate::dense::table_dense_layout(self))
    }
}

/// The JSON header of a strategy file.
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct Header {
    pub format: u32,
    /// The version of this crate that wrote the file.
    pub built_by: String,
    pub game: GameInfo,
    /// The run's settings, when it had a spec.
    pub spec: Option<Spec>,
    /// A table run's settings, when it had a spec (`spec` is then empty).
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub table: Option<TableSpec>,
    /// The bucket tables, when they came from the abstraction crate.
    pub tables: Option<TablesInfo>,
    /// Information sets in the game (decision points times their street's buckets).
    pub info_sets: u64,
    /// Information sets with a strategy: the rest were never reached in training.
    pub visited: u64,
    /// Probabilities stored.
    pub slots: u64,
    /// Training iterations behind the strategy.
    pub iterations: u64,
    /// Seconds of training behind it, over every session of the run.
    pub train_seconds: f64,
    /// The post-processing for play applied after training (`blueprint post-process`,
    /// [`crate::post`]), if any. Left out of files as trained, so they are byte for byte as
    /// before.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub post: Option<crate::post::PostProcess>,
    /// Files of the dense layout's first version only (the snapshot mean, dropped on 2 Dec
    /// 2026, [`crate::spec::DenseSettings`]): after the flop such a file held the average of
    /// the snapshots of the current strategy taken at these iterations, or the current
    /// strategy at `iterations` when the list is empty. Read so those files load; never
    /// written, so every file holds the average everywhere.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub snapshots: Option<Vec<u64>>,
}

/// Where each block starts: one block of `buckets x actions` probabilities per storage
/// group, in group order. In an unshared game a block is a decision point and the group id is
/// the node id, as before groups. In a shared game ([`GameInfo::groups`]) blocks are groups:
/// `block_start`, `block_actions`, `block_buckets`, `block_street` and `len` take and count
/// blocks (so decoding an information set key, `bucket x blocks + block`, is unchanged), and
/// the `node_` accessors take a decision point of the tree. Code holding a node id uses the
/// `node_` accessors (parts 4 and 5 of `docs/research/runs/s1b/blueprint2/INTERFACES.md`).
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct Layout {
    offsets: Vec<u64>,
    actions: Vec<u16>,
    streets: Vec<u8>,
    buckets: [u64; 4],
    info_sets: u64,
    slots: u64,
    /// Each decision point's block, for a shared game; `None`: the block is the node.
    block_of: Option<Arc<[u32]>>,
}

impl Layout {
    /// The layout for a tree and its buckets per street.
    pub fn new(tree: &BettingTree, buckets: [u64; 4]) -> Layout {
        Layout::from_nodes(
            (0..tree.len() as u32).map(|id| (tree.edges(id).len(), tree.node(id).street.index())),
            buckets,
        )
    }

    /// The layout for decision points given in order as (actions, street index), and the
    /// buckets per street.
    pub fn from_nodes(
        nodes: impl ExactSizeIterator<Item = (usize, usize)>,
        buckets: [u64; 4],
    ) -> Layout {
        let mut offsets = Vec::with_capacity(nodes.len());
        let mut actions = Vec::with_capacity(nodes.len());
        let mut streets = Vec::with_capacity(nodes.len());
        let (mut slots, mut info_sets) = (0u64, 0u64);
        for (n, street) in nodes {
            let n = n as u64;
            let b = buckets[street];
            offsets.push(slots);
            actions.push(n as u16);
            streets.push(street as u8);
            slots += b * n;
            info_sets += b;
        }
        Layout {
            offsets,
            actions,
            streets,
            buckets,
            info_sets,
            slots,
            block_of: None,
        }
    }

    /// This layout's blocks shared by decision points: `block_of[node]` is node's block.
    /// Every block must have a member; members share the block's actions and street (a
    /// [`abstract_game::GroupMap`] guarantees both).
    pub fn with_blocks(mut self, block_of: Arc<[u32]>) -> Layout {
        debug_assert!(block_of.iter().all(|&b| (b as usize) < self.offsets.len()));
        self.block_of = Some(block_of);
        self
    }

    pub fn of<B: Bucketer>(game: &AbstractGame<B>) -> Layout {
        Layout::new(game.tree(), game.buckets())
    }

    /// A table game's layout: a block per decision point, or per storage group when the game
    /// shares storage.
    pub fn of_table<B: Bucketer>(game: &TableGame<B>) -> Layout {
        match game.group_map() {
            None => Layout::of_table_exact(game),
            Some(map) => Layout::from_nodes(
                (0..map.len() as u32).map(|g| {
                    let shape = map.shape(g);
                    (shape.actions as usize, shape.street.index())
                }),
                game.buckets(),
            )
            .with_blocks(map.assignment_shared()),
        }
    }

    /// The layout of `game`'s exact version ([`GameInfo::of_table_exact`]): a block per
    /// decision point, whatever the game's storage. For an unshared game it is
    /// [`Layout::of_table`].
    pub fn of_table_exact<B: Bucketer>(game: &TableGame<B>) -> Layout {
        let tree = game.tree();
        Layout::from_nodes(
            (0..tree.len() as u32).map(|id| {
                let node = tree.node(id);
                (node.num_actions(), node.street.index())
            }),
            game.buckets(),
        )
    }

    /// The first slot of the information set of block `block` in `bucket`. Blocks are
    /// storage groups for a shared game: a decision point's own start is
    /// [`Layout::node_start`] (the two are named apart so that every caller says which id it
    /// holds; INTERFACES.md, review finding 8).
    #[inline]
    pub fn block_start(&self, block: u32, bucket: u64) -> usize {
        (self.offsets[block as usize] + bucket * self.actions[block as usize] as u64) as usize
    }

    /// Actions in block `block`.
    #[inline]
    pub fn block_actions(&self, block: u32) -> usize {
        self.actions[block as usize] as usize
    }

    /// Whether blocks are shared by decision points.
    #[inline]
    pub fn is_shared(&self) -> bool {
        self.block_of.is_some()
    }

    /// The block of decision point `node`: `node` itself unless shared.
    #[inline]
    pub fn block_of(&self, node: u32) -> u32 {
        match &self.block_of {
            Some(b) => b[node as usize],
            None => node,
        }
    }

    /// Decision points of the tree: the blocks unless shared.
    pub fn nodes(&self) -> usize {
        match &self.block_of {
            Some(b) => b.len(),
            None => self.offsets.len(),
        }
    }

    /// The first slot of the information set at decision point `node` in `bucket`.
    #[inline]
    pub fn node_start(&self, node: u32, bucket: u64) -> usize {
        self.block_start(self.block_of(node), bucket)
    }

    /// Actions at decision point `node`.
    #[inline]
    pub fn node_actions(&self, node: u32) -> usize {
        self.block_actions(self.block_of(node))
    }

    /// Buckets at decision point `node`: its street's.
    #[inline]
    pub fn node_buckets(&self, node: u32) -> u64 {
        self.block_buckets(self.block_of(node))
    }

    /// The street of decision point `node`, as an index (0 preflop to 3 river).
    #[inline]
    pub fn node_street(&self, node: u32) -> usize {
        self.block_street(self.block_of(node))
    }

    /// The block and bucket of information set key `key` (`bucket x blocks + block`).
    #[inline]
    pub fn place(&self, key: u64) -> (u32, u64) {
        let blocks = self.offsets.len() as u64;
        ((key % blocks) as u32, key / blocks)
    }

    pub fn buckets(&self) -> [u64; 4] {
        self.buckets
    }

    /// Blocks: decision points unless shared, storage groups when shared.
    pub fn len(&self) -> usize {
        self.offsets.len()
    }

    pub fn is_empty(&self) -> bool {
        self.offsets.is_empty()
    }

    /// Buckets in block `block`: its street's.
    #[inline]
    pub fn block_buckets(&self, block: u32) -> u64 {
        self.buckets[self.streets[block as usize] as usize]
    }

    /// The street of block `block`, as an index (0 preflop to 3 river).
    #[inline]
    pub fn block_street(&self, block: u32) -> usize {
        self.streets[block as usize] as usize
    }

    pub fn info_sets(&self) -> u64 {
        self.info_sets
    }

    pub fn slots(&self) -> u64 {
        self.slots
    }

    /// For each block, the index of its first information set in layout order (block, then
    /// bucket): where its sets start in [`Export::weights`].
    pub fn first_info_sets(&self) -> Vec<u64> {
        let mut at = 0u64;
        (0..self.len() as u32)
            .map(|block| {
                let first = at;
                at += self.block_buckets(block);
                first
            })
            .collect()
    }
}

/// `slice` as atomics, for threads that each write elements of their own.
fn atomic_u16s(slice: &mut [u16]) -> &[AtomicU16] {
    const _: () = assert!(std::mem::align_of::<AtomicU16>() == std::mem::align_of::<u16>());
    // SAFETY: `AtomicU16` has the size and bit validity of `u16`, and its alignment (checked
    // above). The `&mut` borrow is held for as long as the atomics live, so nothing else
    // reaches these elements meanwhile (this is `AtomicU16::from_mut_slice`).
    unsafe { &*(slice as *mut [u16] as *const [AtomicU16]) }
}

/// `slice` as atomics holding each `f64`'s bits, as [`atomic_u16s`].
fn atomic_f64s(slice: &mut [f64]) -> &[AtomicU64] {
    const _: () = assert!(std::mem::align_of::<AtomicU64>() == std::mem::align_of::<f64>());
    const _: () = assert!(std::mem::size_of::<AtomicU64>() == std::mem::size_of::<f64>());
    // SAFETY: as in `atomic_u16s`: same size and alignment (checked above), and any bits are
    // a valid `u64` and a valid `f64`.
    unsafe { &*(slice as *mut [f64] as *const [AtomicU64]) }
}

/// A strategy in memory: the header and the probabilities.
#[derive(Clone, Debug, PartialEq)]
pub struct StrategyFile {
    pub header: Header,
    pub probs: Vec<u16>,
}

/// Rounds weights to numbers that sum to exactly [`ONE`]. All zeros stay zeros.
pub fn quantize(weights: &[f64], out: &mut [u16]) {
    let sum: f64 = weights.iter().filter(|w| **w > 0.0).sum();
    if sum <= 0.0 || !sum.is_finite() {
        out.fill(0);
        return;
    }
    let mut total = 0i64;
    let mut best = 0;
    for (i, (o, &w)) in out.iter_mut().zip(weights).enumerate() {
        let q = if w > 0.0 {
            (w / sum * ONE as f64).round() as i64
        } else {
            0
        };
        *o = q as u16;
        total += q;
        if w > weights[best] {
            best = i;
        }
    }
    // Rounding can miss by a few units: the largest absorbs it.
    let fixed = out[best] as i64 + (ONE as i64 - total);
    out[best] = fixed.clamp(0, ONE as i64) as u16;
}

/// One information set's probabilities. Unreached ones are uniform.
#[inline]
pub fn decode(stored: &[u16], out: &mut [f64]) {
    let sum: u32 = stored.iter().map(|&q| q as u32).sum();
    if sum == 0 {
        out.fill(1.0 / out.len() as f64);
    } else {
        for (o, &q) in out.iter_mut().zip(stored) {
            *o = q as f64 / sum as f64;
        }
    }
}

/// What came out of a solver besides the strategy: each information set's visit weight
/// (its strategy sums added up), for measuring how much the strategy moved.
pub struct Export {
    pub file: StrategyFile,
    /// One weight per stored information set in layout order (block, then bucket): a
    /// storage group's weight is its members' together.
    pub weights: Vec<f64>,
    /// Information sets reached only while their own player was traversing: they have
    /// no average strategy, so the current one (regret matching) was stored.
    pub from_regrets: u64,
}

impl StrategyFile {
    /// The average strategy of a trained solver. Information sets that have regrets but
    /// no strategy sums get their current strategy (regret matching) instead (sets reached
    /// only while their own player was traversing). With Pluribus's memory layout
    /// ([`crate::dense`]) the solver keeps the same numbers, so the file is the same.
    ///
    /// The solver is read one information set at a time (`Mccfr::for_each_set_in`, its parts
    /// on every core), so this needs the file and the weights on top of the solver's own
    /// memory, nothing more: for the Phase 6 game, 1.3 GB rather than the 10 GB or so that
    /// copying every regret and strategy sum first would take. Each information set has slots
    /// of its own in the file, so the file is the same on any number of threads.
    pub fn from_solver<B: Bucketer + Sync>(
        solver: &Mccfr<AbstractGame<B>>,
        spec: Option<Spec>,
        tables: Option<TablesInfo>,
        train_seconds: f64,
    ) -> Export
    where
        AbstractGame<B>: Game,
    {
        StrategyFile::from_file_game(solver, spec, None, tables, train_seconds)
    }

    /// As [`StrategyFile::from_solver`] for a table game, with its spec if it had one.
    pub fn from_table_solver<B: Bucketer + Sync>(
        solver: &Mccfr<TableGame<B>>,
        spec: Option<TableSpec>,
        tables: Option<TablesInfo>,
        train_seconds: f64,
    ) -> Export {
        StrategyFile::from_file_game(solver, None, spec, tables, train_seconds)
    }

    /// As [`StrategyFile::from_solver`] for any game a strategy file can hold ([`FileGame`]),
    /// with the spec of either kind it had.
    ///
    /// A game that shares storage writes format 2 with its groups, a block per group; any
    /// other game format 1, as before. The table spec recorded is the file's own game's: a
    /// file without groups records no `share` (a response to a shared file trains the exact
    /// game, [`crate::respond`], and its file opens by its spec as a file of that game).
    pub fn from_file_game<G: FileGame + Sync>(
        solver: &Mccfr<G>,
        spec: Option<Spec>,
        table: Option<TableSpec>,
        tables: Option<TablesInfo>,
        train_seconds: f64,
    ) -> Export {
        let game = solver.game();
        let info = game.game_info();
        let table = table.map(|t| match info.groups {
            None => TableSpec { share: None, ..t },
            Some(_) => t,
        });
        let layout = game.layout();
        let blocks = layout.len() as u64;
        let mut probs = vec![0u16; layout.slots as usize];
        let mut weights = vec![0.0f64; layout.info_sets as usize];
        let first = layout.first_info_sets();
        let (visited, from_regrets) = {
            let probs = atomic_u16s(&mut probs);
            let weights = atomic_f64s(&mut weights);
            (0..solver.set_parts())
                .into_par_iter()
                .map(|part| {
                    let (mut visited, mut from_regrets) = (0u64, 0u64);
                    let mut positive = Vec::new();
                    let mut out = Vec::new();
                    solver.for_each_set_in(part, |key, regrets, sums| {
                        let block = (key % blocks) as u32;
                        let bucket = key / blocks;
                        assert!(
                            bucket < layout.block_buckets(block),
                            "bucket {bucket} on street {} is outside the bucketer's count: the \
                             dense layout needs buckets numbered from 0",
                            layout.block_street(block)
                        );
                        assert!(sums.is_empty() || sums.len() == layout.block_actions(block));
                        let weight: f64 = sums.iter().sum();
                        weights[(first[block as usize] + bucket) as usize]
                            .store(weight.to_bits(), Ordering::Relaxed);
                        out.clear();
                        out.resize(regrets.len(), 0u16);
                        if weight > 0.0 {
                            quantize(sums, &mut out);
                        } else {
                            positive.clear();
                            positive.extend(regrets.iter().map(|&r| r.max(0.0)));
                            if positive.iter().sum::<f64>() > 0.0 {
                                quantize(&positive, &mut out);
                                from_regrets += 1;
                            }
                        }
                        let start = layout.block_start(block, bucket);
                        for (slot, &q) in probs[start..start + out.len()].iter().zip(&out) {
                            slot.store(q, Ordering::Relaxed);
                        }
                        if out.iter().any(|&q| q > 0) {
                            visited += 1;
                        }
                    });
                    (visited, from_regrets)
                })
                .reduce(|| (0, 0), |a, b| (a.0 + b.0, a.1 + b.1))
        };
        let header = Header {
            format: info.format_version(),
            built_by: format!("blueprint {}", env!("CARGO_PKG_VERSION")),
            game: info,
            spec,
            table,
            tables,
            info_sets: layout.info_sets,
            visited,
            slots: layout.slots,
            iterations: cfr::Solver::iterations(solver),
            train_seconds,
            post: None,
            snapshots: None,
        };
        Export {
            file: StrategyFile { header, probs },
            weights,
            from_regrets,
        }
    }

    /// The file's bytes, checksum included.
    pub fn to_bytes(&self) -> Vec<u8> {
        let mut out = Vec::with_capacity(24 + 2 * self.probs.len() + 4096);
        self.write_to(&mut out).expect("writing to memory");
        out
    }

    /// Writes the file's bytes to `w` as they are made, checksum last. Returns how many. The
    /// format written is the header's (`format`, which [`StrategyFile::from_file_game`] sets
    /// from the game), so the two never disagree; a reader refuses a format that disagrees
    /// with the header's groups.
    fn write_to(&self, w: &mut impl Write) -> io::Result<u64> {
        let header = serde_json::to_vec(&self.header).expect("the header is valid JSON");
        let mut hash = Xxh64::new(0);
        let mut put = |w: &mut dyn Write, bytes: &[u8]| {
            hash.update(bytes);
            w.write_all(bytes)
        };
        put(w, MAGIC)?;
        put(w, &self.header.format.to_le_bytes())?;
        put(w, &(header.len() as u32).to_le_bytes())?;
        put(w, &header)?;
        let mut buf = Vec::with_capacity(2 * CHUNK);
        for chunk in self.probs.chunks(CHUNK) {
            buf.clear();
            buf.extend(chunk.iter().flat_map(|q| q.to_le_bytes()));
            put(w, &buf)?;
        }
        w.write_all(&hash.finish().to_le_bytes())?;
        Ok(24 + header.len() as u64 + 2 * self.probs.len() as u64)
    }

    /// Writes the file under a temporary name, then renames it: a stopped write never
    /// leaves half a file. The bytes stream out, so saving takes no memory beyond the
    /// strategy itself. Returns the size in bytes.
    pub fn save(&self, path: &Path) -> io::Result<u64> {
        let tmp = path.with_extension("tmp");
        let bytes = {
            let mut w = BufWriter::with_capacity(1 << 20, fs::File::create(&tmp)?);
            let bytes = self.write_to(&mut w)?;
            w.into_inner().map_err(|e| e.into_error())?.sync_all()?;
            bytes
        };
        fs::rename(&tmp, path)?;
        Ok(bytes)
    }

    /// Reads a file's header alone, without the probabilities or the checksum: to see what
    /// a file is before reading gigabytes of it.
    pub fn read_header(path: &Path) -> io::Result<Header> {
        use std::io::Read;
        let bad = |m: String| io::Error::new(io::ErrorKind::InvalidData, m);
        let mut f = fs::File::open(path)?;
        let mut start = [0u8; 16];
        f.read_exact(&mut start)?;
        if small::is_small(&start) {
            return Ok(small::header_after(&start, &mut f)?.0);
        }
        if &start[..8] != MAGIC {
            return Err(bad("not a blueprint strategy file".into()));
        }
        let version = u32::from_le_bytes(start[8..12].try_into().unwrap());
        known_format(version).map_err(bad)?;
        let h = u32::from_le_bytes(start[12..16].try_into().unwrap()) as usize;
        let mut header = vec![0u8; h];
        f.read_exact(&mut header)?;
        let header: Header = serde_json::from_slice(&header).map_err(|e| bad(e.to_string()))?;
        check_format(version, header.format, header.game.groups.is_some()).map_err(bad)?;
        Ok(header)
    }

    /// A file's fingerprint: the XXH64 of its bytes with the header's training time set to 0,
    /// and without the checksum. Two runs that made the same strategy from the same spec have
    /// the same fingerprint, however long each took, where the files' own checksums differ.
    /// It reads the file once and checks its header only. A file in the small form has the fingerprint
    /// of the ordinary file it was made from: it is the same strategy.
    pub fn fingerprint(path: &Path) -> io::Result<u64> {
        let mut header = StrategyFile::read_header(path)?;
        header.train_seconds = 0.0;
        if small::is_small_file(path)? {
            let (_, small) = Small::open(path, Load::Map)?;
            let mut hash = Xxh64::new(0);
            hash.update(MAGIC);
            hash.update(&header.format.to_le_bytes());
            hash.update(&serde_json::to_vec(&header).expect("a header is always valid JSON"));
            small.expand(|bytes| {
                hash.update(bytes);
                Ok(())
            })?;
            return Ok(hash.finish());
        }
        let mut f = fs::File::open(path)?;
        let mut start = [0u8; 16];
        f.read_exact(&mut start)?;
        let h = u32::from_le_bytes(start[12..16].try_into().unwrap()) as u64;
        let body = f.metadata()?.len().checked_sub(16 + h + 8);
        let mut left = body.ok_or_else(|| {
            io::Error::new(io::ErrorKind::InvalidData, "the strategy file is cut short")
        })?;
        let mut hash = Xxh64::new(0);
        hash.update(&start[..12]);
        hash.update(&serde_json::to_vec(&header).expect("a header is always valid JSON"));
        f.seek(SeekFrom::Start(16 + h))?;
        let mut buf = vec![0u8; 1 << 20];
        while left > 0 {
            let k = left.min(buf.len() as u64) as usize;
            f.read_exact(&mut buf[..k])?;
            hash.update(&buf[..k]);
            left -= k as u64;
        }
        Ok(hash.finish())
    }

    /// Reads a file and checks it whole: magic, version, length, checksum. It streams: the
    /// probabilities are decoded as they are read, so loading takes the strategy's memory
    /// and no copy of the file. A file is refused for the same reasons, in the same order,
    /// as by [`StrategyFile::from_bytes`].
    ///
    /// A file in the small form is refused, with what to do about it: the callers work on the whole
    /// array. To play one, [`StrategyFile::open`].
    pub fn load(path: &Path) -> io::Result<StrategyFile> {
        if small::is_small_file(path)? {
            return Err(small::whole_needed(Some(path)));
        }
        let f = fs::File::open(path)?;
        let (header, probs, _) = read_checked(&f, true)?;
        Ok(StrategyFile { header, probs })
    }

    /// Opens a file to play, read into memory ([`Load::Read`], as [`StrategyFile::load`])
    /// or memory-mapped ([`Load::Map`]). A mapped file is checked as a loaded one is, for
    /// the same reasons in the same order (its bytes are read once for the checksum, without
    /// keeping them), and then its probabilities are read from the mapping as decisions
    /// need them: the same numbers, bit for bit. A file in the small form ([`crate::small`]) opens the
    /// same way, seen from its first bytes, and gives the same numbers again.
    pub fn open(path: &Path, load: Load) -> io::Result<OpenFile> {
        if small::is_small_file(path)? {
            let (header, small) = Small::open(path, load)?;
            return Ok(OpenFile { header, probs: Probs::from(small) });
        }
        match load {
            Load::Read => Ok(StrategyFile::load(path)?.into()),
            Load::Map => {
                let checked = open_uncached(path)?;
                let (header, _, start) = read_checked(&checked, false)?;
                let file = fs::File::open(path)?;
                same_file(&checked, &file)?;
                // A decision reads one block: reading ahead would only bring in pages no
                // decision asked for.
                let map = map_file(&file, Advice::Random)?;
                if map.len() as u64 != start + 2 * header.slots + 8 {
                    return Err(io::Error::new(
                        io::ErrorKind::InvalidData,
                        "the strategy file changed while it was checked",
                    ));
                }
                let probs = Probs::mapped(map, start as usize, header.slots as usize);
                Ok(OpenFile { header, probs })
            }
        }
    }

    pub fn from_bytes(bytes: &[u8]) -> io::Result<StrategyFile> {
        let bad = |m: String| io::Error::new(io::ErrorKind::InvalidData, m);
        if small::is_small(bytes) {
            return Err(small::whole_needed(None));
        }
        if bytes.len() < 24 || &bytes[..8] != MAGIC {
            return Err(bad("not a blueprint strategy file".into()));
        }
        let version = u32::from_le_bytes(bytes[8..12].try_into().unwrap());
        known_format(version).map_err(bad)?;
        let (body, tail) = bytes.split_at(bytes.len() - 8);
        let mut hash = Xxh64::new(0);
        hash.update(body);
        if hash.finish() != u64::from_le_bytes(tail.try_into().unwrap()) {
            return Err(bad(
                "the strategy file's checksum doesn't match: it is damaged".into(),
            ));
        }
        let h = u32::from_le_bytes(bytes[12..16].try_into().unwrap()) as usize;
        if 16 + h > body.len() {
            return Err(bad("the header runs past the end of the file".into()));
        }
        let header: Header =
            serde_json::from_slice(&bytes[16..16 + h]).map_err(|e| bad(e.to_string()))?;
        check_format(version, header.format, header.game.groups.is_some()).map_err(bad)?;
        let data = &body[16 + h..];
        if data.len() as u64 != 2 * header.slots {
            return Err(bad(format!(
                "{} bytes of probabilities, the header says {} slots",
                data.len(),
                header.slots
            )));
        }
        let probs = data
            .chunks_exact(2)
            .map(|c| u16::from_le_bytes([c[0], c[1]]))
            .collect();
        Ok(StrategyFile { header, probs })
    }

    /// Checks the strategy is for `game`: same seats, chips, betting tree and buckets, and the
    /// same storage groups (a shared file opens only against a game with its groups, and an
    /// unshared one only against the unshared game).
    pub fn check_game<G: FileGame>(&self, game: &G) -> Result<Layout, String> {
        check_layout(&self.header, self.probs.len() as u64, game)
    }

    /// Checks the strategy is for the exact version of `game` ([`GameInfo::of_table_exact`]):
    /// the same table with a block per decision point, whatever `game`'s storage. A response to
    /// a shared file ([`crate::respond`]) is checked this way. For an unshared game it is
    /// [`StrategyFile::check_game`].
    pub fn check_exact_table<B: Bucketer>(&self, game: &TableGame<B>) -> Result<Layout, String> {
        check_against(
            &self.header,
            self.probs.len() as u64,
            &GameInfo::of_table_exact(game),
            || Layout::of_table_exact(game),
        )
    }

    /// How much the strategy moved from `before`, the same game's earlier strategy: the
    /// total variation distance (half the sum of the differences, 0 to 1) at each
    /// information set, averaged with `weights` (from [`Export`]). Unreached information
    /// sets count as uniform on both sides. A shared file's sets are its stored ones (a group
    /// and a bucket), each weighted by its members together.
    pub fn change_from(&self, before: &StrategyFile, layout: &Layout, weights: &[f64]) -> f64 {
        assert_eq!(self.probs.len(), before.probs.len(), "the same game");
        assert_eq!(weights.len() as u64, layout.info_sets(), "a weight per set");
        let first = layout.first_info_sets();
        // Blocks in fixed spans on every core, the spans' sums added in order: the same figure
        // on any number of threads.
        const SPAN: usize = 1024;
        let blocks = layout.len();
        let sums: Vec<(f64, f64)> = (0..blocks.div_ceil(SPAN))
            .into_par_iter()
            .map_init(
                || (Vec::new(), Vec::new()),
                |(a, b), g| {
                    let (mut moved, mut total) = (0.0, 0.0);
                    for block in (g * SPAN..((g + 1) * SPAN).min(blocks)).map(|b| b as u32) {
                        let n = layout.block_actions(block);
                        a.resize(n, 0.0);
                        b.resize(n, 0.0);
                        for bucket in 0..layout.block_buckets(block) {
                            let weight = weights[(first[block as usize] + bucket) as usize];
                            if weight <= 0.0 {
                                continue;
                            }
                            let s = layout.block_start(block, bucket);
                            decode(&self.probs[s..s + n], a);
                            decode(&before.probs[s..s + n], b);
                            let tv: f64 = a
                                .iter()
                                .zip(b.iter())
                                .map(|(x, y)| (x - y).abs())
                                .sum::<f64>()
                                / 2.0;
                            moved += weight * tv;
                            total += weight;
                        }
                    }
                    (moved, total)
                },
            )
            .collect();
        let (moved, total) = sums.iter().fold((0.0, 0.0), |t, s| (t.0 + s.0, t.1 + s.1));
        if total > 0.0 {
            moved / total
        } else {
            0.0
        }
    }
}

/// A strategy file opened to play ([`StrategyFile::open`]): its header, and its
/// probabilities in memory or mapped from the file.
#[derive(Debug)]
pub struct OpenFile {
    pub header: Header,
    pub probs: Probs,
}

impl From<StrategyFile> for OpenFile {
    fn from(file: StrategyFile) -> OpenFile {
        OpenFile {
            header: file.header,
            probs: file.probs.into(),
        }
    }
}

impl OpenFile {
    /// Every number in one array in memory, as in the ordinary file, whichever kind it is.
    pub fn into_whole(self) -> StrategyFile {
        StrategyFile { header: self.header, probs: self.probs.into_vec() }
    }

    /// Checks the strategy is for `game`, as [`StrategyFile::check_game`]. A small file's own list of
    /// decisions must be the game's too.
    pub fn check_game<G: FileGame>(&self, game: &G) -> Result<Layout, String> {
        let layout = check_layout(&self.header, self.probs.len() as u64, game)?;
        if let Some(small) = self.probs.small() {
            small.fits(&layout)?;
        }
        Ok(layout)
    }
}

/// Checks a strategy of `slots` probabilities with `header` is for `game`.
fn check_layout<G: FileGame>(header: &Header, slots: u64, game: &G) -> Result<Layout, String> {
    check_against(header, slots, &game.game_info(), || game.layout())
}

/// Checks a strategy of `slots` probabilities with `header` is for the game `want` records,
/// whose layout `layout` makes: the same game (groups included), the format of that game and
/// the same number of slots.
fn check_against(
    header: &Header,
    slots: u64,
    want: &GameInfo,
    layout: impl FnOnce() -> Layout,
) -> Result<Layout, String> {
    if header.game != *want {
        return Err(format!(
            "the strategy is for another game: file {:?}, game {:?}",
            header.game, want
        ));
    }
    if header.format != want.format_version() {
        return Err(format!(
            "the strategy is format {}, a file of this game is format {}",
            header.format,
            want.format_version()
        ));
    }
    let layout = layout();
    if layout.slots != slots {
        return Err(format!(
            "{} probabilities for a game with {} slots",
            slots, layout.slots
        ));
    }
    Ok(layout)
}

/// Fails unless `a` and `b` are the same file (Unix: the same device and inode), so a file
/// checked through one and mapped through the other is one file.
pub(crate) fn same_file(a: &fs::File, b: &fs::File) -> io::Result<()> {
    #[cfg(unix)]
    {
        use std::os::unix::fs::MetadataExt;
        let (x, y) = (a.metadata()?, b.metadata()?);
        if (x.dev(), x.ino(), x.len()) != (y.dev(), y.ino(), y.len()) {
            return Err(io::Error::new(
                io::ErrorKind::InvalidData,
                "the strategy file changed while it was checked",
            ));
        }
    }
    #[cfg(not(unix))]
    let _ = (a, b);
    Ok(())
}

/// Refuses a file of format `version` whose header records `groups` or not: format 1 has no
/// groups (a format 1 file that records them, as files written before format 2 existed did,
/// is half made), format 2 has them, and no other format exists. `header_format` is the
/// header's own `format`, which must be the file's.
pub(crate) fn check_format(version: u32, header_format: u32, groups: bool) -> Result<(), String> {
    match (version, groups) {
        (FORMAT_VERSION, false) | (FORMAT_VERSION_SHARED, true) if header_format == version => {
            Ok(())
        }
        (FORMAT_VERSION | FORMAT_VERSION_SHARED, _) if header_format != version => Err(format!(
            "the strategy file is format {version} but its header says {header_format}"
        )),
        (FORMAT_VERSION, true) => Err(
            "a format 1 strategy file that records storage groups: a shared game's file is \
             format 2"
                .into(),
        ),
        (FORMAT_VERSION_SHARED, false) => {
            Err("a format 2 strategy file without its storage groups".into())
        }
        _ => Err(format!(
            "strategy file format {version}, this code reads {FORMAT_VERSION} and \
             {FORMAT_VERSION_SHARED}"
        )),
    }
}

/// Refuses a format number this code doesn't read, before the rest of the file is read.
pub(crate) fn known_format(version: u32) -> Result<(), String> {
    if version == FORMAT_VERSION || version == FORMAT_VERSION_SHARED {
        Ok(())
    } else {
        Err(format!(
            "strategy file format {version}, this code reads {FORMAT_VERSION} and \
             {FORMAT_VERSION_SHARED}"
        ))
    }
}

/// Reads a strategy file through `f` and checks it whole: magic, version, length, checksum,
/// header, the format against the header's groups ([`check_format`]), then the number of
/// probabilities against the header, refusing a file for the same reasons in the same order
/// as [`StrategyFile::from_bytes`]. It streams, keeping the probabilities (decoded as they are
/// read) only when `keep`. Returns the header, the probabilities (empty unless kept) and the
/// byte where they start in the file.
fn read_checked(f: &fs::File, keep: bool) -> io::Result<(Header, Vec<u16>, u64)> {
    let bad = |m: String| io::Error::new(io::ErrorKind::InvalidData, m);
    let len = f.metadata()?.len();
    let mut start = [0u8; 16];
    let mut first = f;
    if len < 24 || first.read_exact(&mut start).is_err() || &start[..8] != MAGIC {
        return Err(bad("not a blueprint strategy file".into()));
    }
    let version = u32::from_le_bytes(start[8..12].try_into().unwrap());
    known_format(version).map_err(bad)?;
    let body = len - 8;
    let h = u32::from_le_bytes(start[12..16].try_into().unwrap()) as u64;
    let mut hash = Xxh64::new(0);
    hash.update(&start);
    let mut input = BufReader::with_capacity(1 << 20, f);
    let mut buf = vec![0u8; 2 * CHUNK];
    // Reads `n` bytes of the body, hashing them and handing each piece to `take`.
    let mut read = |n: u64, take: &mut dyn FnMut(&[u8])| -> io::Result<()> {
        let mut left = n;
        while left > 0 {
            let k = left.min(buf.len() as u64) as usize;
            input.read_exact(&mut buf[..k])?;
            hash.update(&buf[..k]);
            take(&buf[..k]);
            left -= k as u64;
        }
        Ok(())
    };
    let (mut header, mut probs) = (Vec::new(), Vec::new());
    let fits = 16 + h <= body;
    if fits {
        let data = body - 16 - h;
        read(h, &mut |b| header.extend_from_slice(b))?;
        if keep && data.is_multiple_of(2) {
            probs.reserve_exact((data / 2) as usize);
            // Pieces are an even number of bytes (the buffer's size) until the last.
            read(data, &mut |b| {
                probs.extend(b.chunks_exact(2).map(|c| u16::from_le_bytes([c[0], c[1]])))
            })?;
        } else {
            read(data, &mut |_| {})?;
        }
    } else {
        read(body - 16, &mut |_| {})?;
    }
    let mut tail = [0u8; 8];
    input.read_exact(&mut tail)?;
    let read_data = body.saturating_sub(16 + h);
    if hash.finish() != u64::from_le_bytes(tail) {
        return Err(bad(
            "the strategy file's checksum doesn't match: it is damaged".into(),
        ));
    }
    if !fits {
        return Err(bad("the header runs past the end of the file".into()));
    }
    let header: Header = serde_json::from_slice(&header).map_err(|e| bad(e.to_string()))?;
    check_format(version, header.format, header.game.groups.is_some()).map_err(bad)?;
    if read_data != 2 * header.slots {
        return Err(bad(format!(
            "{read_data} bytes of probabilities, the header says {} slots",
            header.slots
        )));
    }
    Ok((header, probs, 16 + h))
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn quantized_numbers_sum_to_one() {
        let mut out = [0u16; 4];
        for w in [
            vec![1.0, 1.0, 1.0, 0.0],
            vec![0.1, 0.2, 0.3, 0.4],
            vec![1e-9, 5.0, 0.0, 1e-3],
            vec![2.0, 2.0, 2.0, 2.0],
        ] {
            quantize(&w, &mut out);
            assert_eq!(out.iter().map(|&q| q as u32).sum::<u32>(), ONE, "{w:?}");
        }
        quantize(&[0.0, 0.0, 0.0, 0.0], &mut out);
        assert_eq!(out, [0; 4]);
        let mut probs = [0.0; 4];
        decode(&out, &mut probs);
        assert_eq!(probs, [0.25; 4]);
        quantize(&[0.3, 0.7, 0.0, 0.0], &mut out);
        decode(&out, &mut probs);
        assert!((probs[0] - 0.3).abs() < 1e-4 && (probs[1] - 0.7).abs() < 1e-4);
    }
}
