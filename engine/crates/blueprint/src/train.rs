//! Training a blueprint: external-sampling MCCFR from the cfr crate on the abstract game
//! with the abstraction crate's buckets, with checkpoints so a run can be stopped and
//! resumed (on the same machine or a bigger one).
//!
//! The heads-up game ([`Run`], from a [`Spec`]) and the table games of 2 to 6 players
//! ([`TableRun`], from a [`TableSpec`], Phase 8) train the same way: both are a
//! [`Trainer`], over the game their spec builds ([`RunSpec`]).
//!
//! A run lives in a directory:
//!
//! | File | What |
//! | --- | --- |
//! | `spec.json` | The spec. A resumed run must be given the same one (threads may differ) |
//! | `checkpoint.ckpt` | The cfr crate's checkpoint: every regret and strategy sum |
//! | `groups.json` | A run with shared storage only: its groups ([`GroupsInfo`]), see below |
//! | `log.jsonl` | One line per training session: iterations, seconds, speed, memory |
//!
//! A game with shared storage (design B's E4a, a spec with `share`) stores its information
//! sets by storage group, and its checkpoint holds regrets by group. The checkpoint (the cfr
//! crate's, unchanged) does not say which decision point is in which group: a dense one records
//! the groups' shapes and an index one nothing. So a shared run writes its groups' record,
//! `groups.json` (the count, the rule and the map's fingerprint, as a strategy file's
//! `game.groups`), before its first save, and a resume rebuilds the game and refuses when the
//! record differs, when a shared game finds none beside its checkpoint, or when an unshared
//! game finds one, with either layout ([`open_groups`]). A rule corrected under the same spec
//! text then never maps old regrets onto new groups (part 3 of
//! `docs/research/runs/s1b/blueprint2/INTERFACES.md`, review finding 9).
//!
//! A table run may update every hand the trained player could hold in each traversal
//! (`"every_hand": true` in its `training`, `cfr::hands`), where today's updates the one hand
//! dealt. Only the solver differs: the directory, the checkpoint, the log and the strategy
//! file are the same kinds of files, and everything that reads them reads these.
//!
//! [`Trainer::train`] trains and saves; [`Trainer::train_watched`] also reports as it goes
//! ([`Progress`]) and stops at iterations fixed in advance for a snapshot of the strategy.

use std::fs;
use std::io::{self, Write};
use std::path::{Path, PathBuf};
use std::sync::Arc;
use std::time::{Duration, Instant};

use abstract_game::{AbstractGame, BoardRows, Bucketer, TableGame};
use cfr::{Checkpoints, Mccfr, Solver, Stop};
use serde::de::DeserializeOwned;
use serde::{Deserialize, Serialize};

use crate::before_flop;
use crate::buckets::{Buckets, TablesInfo};
use crate::file::{Export, FileGame, GroupsInfo, Header, OpenFile, StrategyFile};
use crate::probs::Load;
use crate::regrets::RegretSummary;
use crate::spec::{Spec, TableSpec, Training, TrembleSettings, WeakSeatsSettings};
use crate::weak_seats;

/// The game a blueprint trains on.
pub type BlueprintGame = AbstractGame<Arc<Buckets>>;

/// The game a table blueprint trains on.
pub type TableBlueprintGame = TableGame<Arc<Buckets>>;

/// The largest betting tree a table run builds, in decision points: far above `six-wide`'s
/// (about 80 million), well below what the tree's 32-bit numbering allows.
pub const MAX_TABLE_DECISIONS: usize = 1 << 30;

/// What a run is trained from: the heads-up [`Spec`] or a [`TableSpec`]. It says where the
/// bucket tables are, how to train, which game to build and how its strategy file is made.
pub trait RunSpec: Clone + PartialEq + Serialize + DeserializeOwned {
    type Game: FileGame + Sync;
    /// True for a table spec, whose JSON names its `players`.
    const TABLE: bool;
    fn training(&self) -> &Training;
    fn training_mut(&mut self) -> &mut Training;
    /// The directory of bucket tables.
    fn abstraction(&self) -> &Path;
    /// The game, with the tables already loaded.
    fn build(&self, buckets: Arc<Buckets>) -> io::Result<Self::Game>;
    /// The game as [`RunSpec::build`] gives it, with whatever makes training it fast.
    fn quicken(&self, game: Self::Game, _buckets: &Arc<Buckets>) -> io::Result<Self::Game> {
        Ok(game)
    }
    /// The solver of a new run, or the one saved at `checkpoint`, with the traversal and the
    /// memory layout the spec asks for.
    fn solver(&self, game: Self::Game, checkpoint: Option<&Path>) -> io::Result<Mccfr<Self::Game>> {
        self.training().check(Self::TABLE).map_err(bad)?;
        let cfg = self.training().mccfr_config();
        match (dense_layout(self, &game)?, checkpoint) {
            (Some(layout), Some(path)) => Mccfr::resume_dense(game, layout, path),
            (Some(layout), None) => Ok(Mccfr::dense(game, cfg, layout)),
            (None, Some(path)) => Mccfr::resume(game, path),
            (None, None) => Ok(Mccfr::new(game, cfg)),
        }
    }
    /// The average strategy of `solver` as a strategy file whose header holds this spec.
    fn export(&self, solver: &Mccfr<Self::Game>, tables: TablesInfo, train_seconds: f64) -> Export;
}

impl RunSpec for Spec {
    type Game = BlueprintGame;
    const TABLE: bool = false;
    fn training(&self) -> &Training {
        &self.training
    }
    fn training_mut(&mut self) -> &mut Training {
        &mut self.training
    }
    fn abstraction(&self) -> &Path {
        &self.abstraction
    }
    fn build(&self, buckets: Arc<Buckets>) -> io::Result<BlueprintGame> {
        build_game(self, buckets)
    }
    fn export(
        &self,
        solver: &Mccfr<BlueprintGame>,
        tables: TablesInfo,
        train_seconds: f64,
    ) -> Export {
        StrategyFile::from_solver(solver, Some(self.clone()), Some(tables), train_seconds)
    }
}

impl RunSpec for TableSpec {
    type Game = TableBlueprintGame;
    const TABLE: bool = true;
    fn training(&self) -> &Training {
        &self.training
    }
    fn training_mut(&mut self) -> &mut Training {
        &mut self.training
    }
    fn abstraction(&self) -> &Path {
        &self.abstraction
    }
    fn build(&self, buckets: Arc<Buckets>) -> io::Result<TableBlueprintGame> {
        build_table_game(self, buckets)
    }
    /// An every-hand run looks up every hand's bucket at every board: from a table of them
    /// all (`abstract_game::BoardRows`, 202 MB, about a second to make), which changes no
    /// number.
    fn quicken(
        &self,
        game: TableBlueprintGame,
        buckets: &Arc<Buckets>,
    ) -> io::Result<TableBlueprintGame> {
        if !self.training.every_hand {
            return Ok(game);
        }
        if let Some(layout) = dense_layout(self, &game)? {
            cfr::hands::fits(&game, &layout, self.training.hands_per_deal).map_err(bad)?;
        }
        let rows = BoardRows::build(buckets, rayon::current_num_threads());
        Ok(game.with_board_rows(Arc::new(rows)))
    }
    fn solver(
        &self,
        game: TableBlueprintGame,
        checkpoint: Option<&Path>,
    ) -> io::Result<Mccfr<TableBlueprintGame>> {
        self.training.check(true).map_err(bad)?;
        let cfg = self.training.mccfr_config();
        match (dense_layout(self, &game)?, checkpoint) {
            (Some(layout), saved) if self.training.every_hand => {
                // First of all: a program without them is to stop before it takes any memory.
                let weak = self.training.weak_seats.as_ref().map(weak_seats::asked_for).transpose().map_err(bad)?;
                let mut solver = match saved {
                    Some(path) => Mccfr::resume_every_hand(game, layout, path)?,
                    None => {
                        cfr::hands::fits(&game, &layout, self.training.hands_per_deal).map_err(bad)?;
                        Mccfr::every_hand(game, cfg, layout)
                    }
                };
                // Also after a resume: the checkpoint doesn't know of it.
                solver.set_tremble(self.training.tremble.map(Into::into));
                solver.set_visitors(weak);
                Ok(solver)
            }
            (Some(layout), Some(path)) => Mccfr::resume_dense(game, layout, path),
            (Some(layout), None) => Ok(Mccfr::dense(game, cfg, layout)),
            (None, Some(path)) => Mccfr::resume(game, path),
            (None, None) => Ok(Mccfr::new(game, cfg)),
        }
    }
    fn export(
        &self,
        solver: &Mccfr<TableBlueprintGame>,
        tables: TablesInfo,
        train_seconds: f64,
    ) -> Export {
        StrategyFile::from_table_solver(solver, Some(self.clone()), Some(tables), train_seconds)
    }
}

/// Whether a run was asked to stop before `until`.
fn at_stop<G: cfr::Game + Sync>(solver: &Mccfr<G>, until: u64) -> bool {
    solver.iterations() < until && cfr::signal::stop_requested()
}

/// The dense layout of a spec's game when its training asks for it, else `None`: the index.
fn dense_layout<S: RunSpec>(spec: &S, game: &S::Game) -> io::Result<Option<cfr::DenseLayout>> {
    match spec.training().dense {
        Some(_) => game.dense_layout().map(Some).ok_or_else(|| {
            bad("the dense layout (`training.dense`) is for table runs only".into())
        }),
        None => Ok(None),
    }
}

/// One training session, as `log.jsonl` records it.
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct Session {
    /// Iterations at the start and the end of the session.
    pub from: u64,
    pub to: u64,
    pub seconds: f64,
    pub threads: usize,
    pub iterations_per_second: f64,
    /// Game states visited per second, over every thread.
    pub nodes_per_second: f64,
    /// Information sets met so far, and the memory the tables take for them: of the storage
    /// groups when the game shares storage (an information set is then a group's bucket).
    pub info_sets: usize,
    pub slots: usize,
    pub bytes_per_info_set: f64,
    pub table_bytes: usize,
    /// The resident memory of the whole process (bucket tables included), from
    /// `/proc/self/status`, when the system offers it.
    pub resident_bytes: Option<u64>,
    pub saves: u32,
    pub longest_save_seconds: f64,
    /// True when a stop was asked for (SIGTERM) before `to` was reached.
    pub stopped: bool,
    /// The storage groups of a game that shares storage, which `info_sets` and `slots`
    /// count over. Left out for an unshared game, so its lines are as before.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub groups: Option<u64>,
    /// The spec's `training.tremble`, left out without one. A checkpoint doesn't record it, so a
    /// new machine with the checkpoint and this log, but no `spec.json`, still knows.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub tremble: Option<TrembleSettings>,
    /// The spec's `training.weak_seats`, likewise.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub weak_seats: Option<WeakSeatsSettings>,
}

/// A run: its spec, its tables and the solver.
pub struct Trainer<S: RunSpec> {
    pub spec: S,
    pub buckets: Arc<Buckets>,
    pub solver: Mccfr<S::Game>,
    dir: PathBuf,
    sessions: Vec<Session>,
    /// Seconds of the session under way ([`Trainer::train_watched`]), at a snapshot.
    unlogged: f64,
    /// The bytes free on a folder's disk ([`free_bytes`]; a test brings its own).
    free: fn(&Path) -> Option<u64>,
}

/// How long the last save of a run waits for room on the disk: an upload of a large checkpoint
/// takes half an hour.
const WAIT_FOR_ROOM: Duration = Duration::from_secs(3600);
/// How often it says that it still waits: a job ends a trainer that says nothing for long.
const SAY_WAITING: Duration = Duration::from_secs(60);

/// The bytes that this process may still write on the disk of `dir`, or `None` where the system
/// doesn't say.
pub fn free_bytes(dir: &Path) -> Option<u64> {
    #[cfg(unix)]
    {
        use std::os::unix::ffi::OsStrExt;
        let name = std::ffi::CString::new(dir.as_os_str().as_bytes()).ok()?;
        let mut said = std::mem::MaybeUninit::<libc::statvfs>::zeroed();
        // SAFETY: `name` is a C string and `said` has room for the answer, which is read only if
        // the call says that it was filled in.
        let said = unsafe {
            if libc::statvfs(name.as_ptr(), said.as_mut_ptr()) != 0 {
                return None;
            }
            said.assume_init()
        };
        #[allow(clippy::unnecessary_cast)] // the types differ by system
        Some(said.f_bavail as u64 * said.f_frsize as u64)
    }
    #[cfg(not(unix))]
    {
        let _ = dir;
        None
    }
}

/// How a run is getting on, as [`Trainer::train_watched`] reports it.
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct Progress {
    pub iterations: u64,
    /// Since the report before.
    pub iterations_per_second: f64,
    pub nodes_per_second: f64,
    /// Situations (information sets) with a number that is not zero, and in the whole game.
    pub visited: u64,
    pub info_sets: u64,
    /// The bytes of the visited situations' regrets and strategy sums.
    pub row_bytes: u64,
    /// The memory of the whole process now, and its highest so far (bucket tables and tree
    /// included), when the system offers it.
    pub resident_bytes: Option<u64>,
    pub peak_resident_bytes: Option<u64>,
    /// Times a thread found the row it wanted to update taken by another, since the run was
    /// opened (every-hand runs; the others take no locks).
    pub lock_waits: u64,
    /// Where the regrets stand ([`RegretSummary::json`](crate::RegretSummary::json)).
    pub regrets: serde_json::Value,
    /// What counting the visited situations and their regrets took, for this report.
    pub count_seconds: f64,
}

/// What [`Trainer::train_watched`] does besides training.
pub struct Watch<'a, S: RunSpec> {
    /// A checkpoint this often, beside the one at the end.
    pub save_every: Duration,
    /// A report this often, beside the ones at snapshots and at the end.
    pub report_every: Duration,
    /// Iterations to stop at for a snapshot, rising. Those at or past the run's end, or
    /// behind it, are passed over.
    pub snapshots: &'a [u64],
    pub report: &'a mut dyn FnMut(&Progress) -> io::Result<()>,
    /// Called at each snapshot's iteration, before any save that is due there.
    pub snapshot: &'a mut dyn FnMut(&Trainer<S>) -> io::Result<()>,
    /// Called after each save, with the session it ended.
    pub saved: &'a mut dyn FnMut(&Session) -> io::Result<()>,
}

/// A heads-up run.
pub type Run = Trainer<Spec>;

/// A run on a table of 2 to 6 players.
pub type TableRun = Trainer<TableSpec>;

fn bad(m: String) -> io::Error {
    io::Error::new(io::ErrorKind::InvalidData, m)
}

/// The resident memory of this process in bytes (Linux), or `None`.
pub fn resident_bytes() -> Option<u64> {
    let status = fs::read_to_string("/proc/self/status").ok()?;
    let line = status.lines().find(|l| l.starts_with("VmRSS:"))?;
    let kb: u64 = line.split_whitespace().nth(1)?.parse().ok()?;
    Some(kb * 1024)
}

/// The highest resident memory of this process so far, in bytes (Linux), or `None`.
pub fn peak_resident_bytes() -> Option<u64> {
    let status = fs::read_to_string("/proc/self/status").ok()?;
    let line = status.lines().find(|l| l.starts_with("VmHWM:"))?;
    let kb: u64 = line.split_whitespace().nth(1)?.parse().ok()?;
    Some(kb * 1024)
}

/// Bytes of this process the kernel backs with transparent huge pages (Linux), from
/// `/proc/self/smaps_rollup`, or `None`.
pub fn anon_huge_bytes() -> Option<u64> {
    let text = fs::read_to_string("/proc/self/smaps_rollup").ok()?;
    let line = text.lines().find(|l| l.starts_with("AnonHugePages:"))?;
    let kb: u64 = line.split_whitespace().nth(1)?.parse().ok()?;
    Some(kb * 1024)
}

/// Builds the game of a spec with tables already loaded.
pub fn build_game(spec: &Spec, buckets: Arc<Buckets>) -> io::Result<BlueprintGame> {
    let config = spec.game_config().map_err(bad)?;
    AbstractGame::new(config, buckets).map_err(|e| bad(e.to_string()))
}

/// Builds the game of a table spec with tables already loaded, or with other card groups.
pub fn build_table_game<B: Bucketer>(spec: &TableSpec, buckets: B) -> io::Result<TableGame<B>> {
    let menus = spec.menus().map_err(bad)?;
    let rules = spec.rules().map_err(bad)?;
    let share = spec.share_spec();
    let build = match share {
        Some(_) => TableGame::for_sharing,
        None => TableGame::with_rules,
    };
    let game = build(
        spec.players,
        spec.stack_bb,
        rules,
        &menus,
        buckets,
        MAX_TABLE_DECISIONS,
    )
    .map_err(|e| bad(e.to_string()))?;
    let game = match spec.training.goal {
        Some(goal) => game.with_goal(goal),
        None => game,
    };
    // Shared postflop storage (design B's E4a): the full tree, its information sets stored
    // by group. Not set: the unshared game, as before.
    match share {
        Some(share) => game.shared(&share).map_err(|e| bad(e.to_string())),
        None => Ok(game),
    }
}

/// A table strategy file and its game: the spec its header records, built with the bucket
/// tables it was trained with (from `tables`, or the directory the spec names), whose
/// checksums must match the file's. Every number is in memory afterwards, in one array, also
/// those of a file in the small form ([`crate::small`]): the room of the ordinary file.
pub fn load_table_file(
    path: &Path,
    tables: Option<&Path>,
) -> io::Result<(TableSpec, TableBlueprintGame, StrategyFile)> {
    let file = StrategyFile::open(path, Load::Read)?.into_whole();
    let (spec, game) = table_game_for(path, &file.header, tables)?;
    file.check_game(&game).map_err(bad)?;
    Ok((spec, game, file))
}

/// [`load_table_file`], with the file read into memory or memory-mapped ([`Load`]).
pub fn open_table_file(
    path: &Path,
    tables: Option<&Path>,
    load: Load,
) -> io::Result<(TableSpec, TableBlueprintGame, OpenFile)> {
    let file = StrategyFile::open(path, load)?;
    let (spec, game) = table_game_for(path, &file.header, tables)?;
    file.check_game(&game).map_err(bad)?;
    Ok((spec, game, file))
}

/// The table game a strategy file's header records, with its bucket tables checked.
fn table_game_for(
    path: &Path,
    header: &Header,
    tables: Option<&Path>,
) -> io::Result<(TableSpec, TableBlueprintGame)> {
    let spec = header.table.clone().ok_or_else(|| {
        bad(format!(
            "{} is not a table strategy file: its header has no table spec",
            path.display()
        ))
    })?;
    if before_flop::is_cut(header) {
        return Err(bad(format!("{} {}", path.display(), before_flop::REFUSAL)));
    }
    let dir = tables.unwrap_or(&spec.abstraction);
    let buckets = Arc::new(Buckets::load(dir)?);
    if let Some(info) = &header.tables {
        if info != buckets.info() {
            return Err(bad(format!(
                "the tables in {} are not the ones the strategy was trained with",
                dir.display()
            )));
        }
    }
    let game = build_table_game(&spec, buckets)?;
    Ok((spec, game))
}

fn spec_json<S: Serialize>(spec: &S) -> String {
    serde_json::to_string_pretty(spec).expect("a spec is always valid JSON")
}

/// Checks `spec` against the spec saved in run directory `dir`, if one is there: the same
/// spec apart from the thread count, its `share` included, so a run is never resumed with
/// another sharing rule (or none) than it was started with.
pub fn check_saved_spec<S: RunSpec>(spec: &S, dir: &Path) -> io::Result<()> {
    let spec_path = dir.join("spec.json");
    if !spec_path.exists() {
        return Ok(());
    }
    let text = fs::read_to_string(&spec_path)?;
    let mismatch = || {
        bad(format!(
            "{} holds another run: its spec is\n{text}",
            dir.display()
        ))
    };
    // A heads-up spec is not a table spec and the other way round. (A heads-up spec reads a
    // table spec's JSON without complaint, leaving out `players`.)
    let value: serde_json::Value = serde_json::from_str(&text).map_err(|_| mismatch())?;
    if value.get("players").is_some() != S::TABLE {
        return Err(mismatch());
    }
    let saved: S = serde_json::from_value(value).map_err(|_| mismatch())?;
    let mut a = saved.clone();
    let mut b = spec.clone();
    a.training_mut().threads = 0;
    b.training_mut().threads = 0;
    if a != b {
        return Err(mismatch());
    }
    Ok(())
}

/// A run directory's checkpoint ([`Trainer::checkpoint_path`]).
fn checkpoint_in(dir: &Path) -> PathBuf {
    dir.join("checkpoint.ckpt")
}

/// The name of a shared run's record of its storage groups, beside its checkpoint.
pub const GROUPS_FILE: &str = "groups.json";

/// The groups record that goes with `checkpoint`: [`GROUPS_FILE`] in its directory.
pub fn groups_path(checkpoint: &Path) -> PathBuf {
    checkpoint.with_file_name(GROUPS_FILE)
}

fn describe_groups(groups: &GroupsInfo) -> String {
    let share = groups
        .share
        .as_ref()
        .map_or("an assignment".to_string(), |r| format!("rule {r}"));
    format!(
        "{} groups by {share}, fingerprint {:#018x}",
        groups.count, groups.fingerprint
    )
}

/// Checks the groups record beside an existing `checkpoint` against the game it is to be
/// resumed with, whose storage groups are `groups` (`None`: the unshared game). A shared
/// game needs [`GROUPS_FILE`] beside the checkpoint holding exactly its groups; an unshared
/// game refuses a checkpoint with one. The checkpoint itself cannot tell: a dense one records
/// the groups' shapes only, an index one nothing (see the module documentation).
pub fn check_groups(checkpoint: &Path, groups: Option<&GroupsInfo>) -> io::Result<()> {
    let path = groups_path(checkpoint);
    let saved = match fs::read_to_string(&path) {
        Ok(text) => Some(serde_json::from_str::<GroupsInfo>(&text).map_err(|e| {
            bad(format!(
                "{}: not a record of storage groups ({e})",
                path.display()
            ))
        })?),
        Err(e) if e.kind() == io::ErrorKind::NotFound => None,
        Err(e) => return Err(e),
    };
    match (groups, saved) {
        (None, None) => Ok(()),
        (Some(game), Some(saved)) if *game == saved => Ok(()),
        (Some(game), Some(saved)) => Err(bad(format!(
            "{} was trained with {} ({}), and this game has {}: a run is never resumed with \
             other storage groups",
            checkpoint.display(),
            describe_groups(&saved),
            path.display(),
            describe_groups(game)
        ))),
        (Some(game), None) => Err(bad(format!(
            "{} has no record of its storage groups ({} is not there), and this game shares \
             storage ({}): a shared checkpoint is resumed only with the groups it was trained \
             with",
            checkpoint.display(),
            path.display(),
            describe_groups(game)
        ))),
        (None, Some(saved)) => Err(bad(format!(
            "{} was trained with shared storage ({}, {}), and this game shares none",
            checkpoint.display(),
            describe_groups(&saved),
            path.display()
        ))),
    }
}

/// Before a run in `dir` trains a game whose storage groups are `groups` (`None`: the unshared
/// game): with a checkpoint there, checks its record ([`check_groups`]); with none, writes the
/// record for a shared game, so it is in place before the first save, and removes a stale one
/// for an unshared game. [`Trainer::open`] calls it, with either memory layout.
pub fn open_groups(dir: &Path, groups: Option<&GroupsInfo>) -> io::Result<()> {
    let checkpoint = checkpoint_in(dir);
    if checkpoint.exists() {
        return check_groups(&checkpoint, groups);
    }
    let path = groups_path(&checkpoint);
    match groups {
        Some(g) => {
            // Written whole or not at all.
            let tmp = dir.join(format!(".{GROUPS_FILE}.tmp"));
            let text = serde_json::to_string_pretty(g).expect("a record is always valid JSON");
            fs::write(&tmp, text)?;
            fs::rename(&tmp, &path)
        }
        None => match fs::remove_file(&path) {
            Err(e) if e.kind() != io::ErrorKind::NotFound => Err(e),
            _ => Ok(()),
        },
    }
}

/// Where the run ended that a new one goes on from ([`Trainer::open_from`]), with the three
/// settings that may change there. Everything else must be the same.
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct GoesOnFrom {
    pub iterations: u64,
    /// As [`Training::compact_scale`], [`Training::regret_floor`] and [`Training::linear`].
    pub compact_scale: f64,
    pub regret_floor: f64,
    pub linear: Option<[u64; 2]>,
}

/// Checks a checkpoint's settings against the spec's, which say how the run goes on: the same
/// but for the thread count, or those of `from` and then changed to the spec's.
fn settle<G: cfr::Game + Sync>(
    solver: &mut Mccfr<G>,
    training: &Training,
    from: Option<&GoesOnFrom>,
) -> io::Result<()> {
    let same = |training: &Training, has: &cfr::MccfrConfig| {
        training.mccfr_config().threads(has.threads) == *has
    };
    if same(training, solver.config()) {
        return Ok(());
    }
    let has = format!(
        "the checkpoint is of {} iterations with {:?}",
        solver.iterations(),
        solver.config()
    );
    let Some(from) = from else {
        return Err(bad(format!("{has}, not the spec's settings")));
    };
    let before = Training {
        compact_scale: Some(from.compact_scale),
        regret_floor: Some(from.regret_floor),
        linear: from.linear,
        ..training.clone()
    };
    if !same(&before, solver.config()) || solver.iterations() != from.iterations {
        return Err(bad(format!("{has}, not the one to go on from: {from:?}")));
    }
    let Some(scale) = training.compact_scale else {
        return Err(bad("a run goes on with whole-number regrets".into()));
    };
    let cfg = training.mccfr_config();
    solver.go_on_with(scale, cfg.regret_floor, cfg.linear);
    Ok(())
}

impl<S: RunSpec> Trainer<S> {
    pub fn checkpoint_path(dir: &Path) -> PathBuf {
        checkpoint_in(dir)
    }

    /// Opens the run in `dir`: resumes its checkpoint if there is one (the spec must be the
    /// one it was started with, apart from the thread count), else starts it.
    pub fn open(spec: S, dir: &Path) -> io::Result<Trainer<S>> {
        let buckets = Arc::new(Buckets::load(spec.abstraction())?);
        Trainer::open_with(spec, dir, buckets)
    }

    /// As [`Trainer::open`] with tables already loaded.
    pub fn open_with(spec: S, dir: &Path, buckets: Arc<Buckets>) -> io::Result<Trainer<S>> {
        Trainer::open_from(spec, dir, buckets, None)
    }

    /// As [`Trainer::open_with`]. With `from`, `dir` holds the checkpoint of a run that ended as
    /// it says, and that run goes on under `spec`: the checkpoint's regrets are put into the
    /// new unit, and the new discounts count from there. Once a checkpoint of the new run is
    /// there, that one is resumed. No other checkpoint is taken, and none is no start from nothing.
    pub fn open_from(
        spec: S,
        dir: &Path,
        buckets: Arc<Buckets>,
        from: Option<&GoesOnFrom>,
    ) -> io::Result<Trainer<S>> {
        fs::create_dir_all(dir)?;
        check_saved_spec(&spec, dir)?;
        spec.training().check(S::TABLE).map_err(bad)?;
        fs::write(dir.join("spec.json"), spec_json(&spec))?;
        let game = spec.build(buckets.clone())?;
        // The storage groups: checked against the checkpoint's record, or recorded before the
        // first save.
        open_groups(dir, game.game_info().groups.as_ref())?;
        let game = spec.quicken(game, &buckets)?;
        let path = Self::checkpoint_path(dir);
        // Only a checkpoint that isn't there starts the run: one that can't be looked at is an
        // error, never a run started over it.
        let saved = path.try_exists()?.then_some(path.as_path());
        if from.is_some() && saved.is_none() {
            return Err(bad(format!(
                "the run goes on from a checkpoint, and {} is not there",
                path.display()
            )));
        }
        let mut solver = spec.solver(game, saved)?;
        if saved.is_some() {
            settle(&mut solver, spec.training(), from)?;
        }
        let threads = spec.training().threads;
        if solver.config().threads != threads {
            solver.set_threads(threads);
        }
        let sessions = match fs::read_to_string(dir.join("log.jsonl")) {
            Ok(text) => text
                .lines()
                .filter(|l| !l.trim().is_empty())
                .map(|l| serde_json::from_str(l).map_err(|e| bad(e.to_string())))
                .collect::<io::Result<Vec<Session>>>()?,
            Err(e) if e.kind() == io::ErrorKind::NotFound => Vec::new(),
            Err(e) => return Err(e),
        };
        let Training { tremble, weak_seats, .. } = spec.training();
        if let Some(s) = sessions.iter().find(|s| (&s.tremble, &s.weak_seats) != (tremble, weak_seats)) {
            return Err(bad(format!(
                "{} was trained with {:?} and {:?} up to round {}, and the spec says {tremble:?} and \
                 {weak_seats:?}: a run keeps its trembling hand and its weak seats",
                dir.display(),
                s.tremble,
                s.weak_seats,
                s.to
            )));
        }
        Ok(Trainer {
            spec,
            buckets,
            solver,
            dir: dir.to_path_buf(),
            sessions,
            unlogged: 0.0,
            free: free_bytes,
        })
    }

    pub fn dir(&self) -> &Path {
        &self.dir
    }

    /// For the tests: what the disk says is free.
    #[doc(hidden)]
    pub fn set_free(&mut self, free: fn(&Path) -> Option<u64>) {
        self.free = free;
    }

    pub fn sessions(&self) -> &[Session] {
        &self.sessions
    }

    /// Seconds of training over every session so far.
    pub fn train_seconds(&self) -> f64 {
        self.sessions.iter().map(|s| s.seconds).sum::<f64>() + self.unlogged
    }

    /// Trains until `until` iterations in all, saving every `every_minutes` if given and at
    /// the end, and appends the session to `log.jsonl`. A SIGTERM (once
    /// `cfr::signal::watch_sigterm` is on) saves and returns early with `stopped` set.
    pub fn train(&mut self, until: u64, every_minutes: Option<f64>) -> io::Result<Session> {
        let mut saves = Checkpoints::new(Self::checkpoint_path(&self.dir));
        if let Some(m) = every_minutes {
            saves = saves.every_minutes(m);
        }
        let from = self.solver.iterations();
        let nodes_before = self.solver.nodes_touched();
        let start = Instant::now();
        let report = self.solver.train(until, Some(&saves))?;
        self.end_session(
            from,
            nodes_before,
            start.elapsed(),
            report.saves,
            report.longest_save,
            report.stop,
        )
    }

    /// Trains until `until` iterations in all with a report every so often and a snapshot at
    /// each of `watch`'s iterations, saving when a save is due and at the end. A SIGTERM saves
    /// and returns early ([`Stop::Requested`]). Each save ends a session of `log.jsonl`, whose
    /// seconds leave out the snapshots.
    ///
    /// A save is written beside the one before it, and an upload may still hold an older one. If
    /// the disk has no room for it and for a strategy file, a save that is due is put off and
    /// training goes on; the last one, and the one after a SIGTERM, waits. So a large run needs
    /// room for two and not for four.
    ///
    /// Reports, snapshots and saves change nothing about the training: on one thread the run
    /// is [`Trainer::train`]'s, bit for bit.
    pub fn train_watched(&mut self, until: u64, watch: Watch<'_, S>) -> io::Result<Stop> {
        let saves = Checkpoints::new(Self::checkpoint_path(&self.dir));
        let left = |since: Instant, every: Duration| every.saturating_sub(since.elapsed());
        // The report before: when, and the counters then.
        let mut told = (
            Instant::now(),
            self.solver.iterations(),
            self.solver.nodes_touched(),
        );
        loop {
            let (from, nodes) = (self.solver.iterations(), self.solver.nodes_touched());
            let start = Instant::now();
            let mut aside = Duration::ZERO;
            let mut put_off = false;
            let stop = loop {
                let at = self.solver.iterations();
                let next = watch.snapshots.iter().copied().find(|&s| s > at);
                let next = next.unwrap_or(until).min(until);
                let (report, save) = (left(told.0, watch.report_every), left(start, watch.save_every));
                // A save that was put off is tried again after each report.
                let time = if save.is_zero() { report } else { report.min(save) };
                let leg = self.solver.train_for(next, time);
                if leg.is_some() || left(told.0, watch.report_every).is_zero() {
                    let progress = self.progress(told);
                    // A run that ends right after a report has nothing more to say.
                    if progress.iterations > told.1 {
                        (watch.report)(&progress)?;
                    }
                    told = (
                        Instant::now(),
                        progress.iterations,
                        self.solver.nodes_touched(),
                    );
                }
                match leg {
                    // Asked to stop: the save comes first. A resumed run finds the snapshot
                    // missing and takes it then.
                    Some(_) if at_stop(&self.solver, until) => break Some(Stop::Requested),
                    Some(Stop::Finished) if next < until => {
                        self.unlogged = (start.elapsed() - aside).as_secs_f64();
                        let shot = Instant::now();
                        (watch.snapshot)(self)?;
                        aside += shot.elapsed();
                        self.unlogged = 0.0;
                        told.0 += shot.elapsed();
                    }
                    Some(stop) => break Some(stop),
                    None => {}
                }
                if left(start, watch.save_every).is_zero() {
                    let needs = self.save_needs(saves.path());
                    // A quarter more: a strategy file may come before the next save.
                    if self.has_room(needs + needs / 4) {
                        break None;
                    }
                    if !put_off {
                        eprintln!("a save is put off: no room on the disk for it. Tried again after each report");
                        put_off = true;
                    }
                }
            };
            let waiting = Instant::now();
            self.wait_for_room("the save", self.save_needs(saves.path()))?;
            aside += waiting.elapsed();
            let saving = Instant::now();
            self.solver.save(saves.path())?;
            let longest = saving.elapsed();
            told.0 += longest;
            let session = self.end_session(
                from,
                nodes,
                start.elapsed() - aside,
                1,
                longest,
                stop.unwrap_or(Stop::Finished),
            )?;
            (watch.saved)(&session)?;
            if let Some(stop) = stop {
                return Ok(stop);
            }
        }
    }

    /// The bytes that must be free for the next checkpoint: a little more than the one that is there, beside which it is written. What a save
    /// that was cut off has left behind goes first.
    fn save_needs(&self, path: &Path) -> u64 {
        let _ = fs::remove_file(cfr::unfinished(path));
        fs::metadata(path).map_or(0, |now| now.len() + now.len() / 100)
    }

    fn has_room(&self, bytes: u64) -> bool {
        (self.free)(&self.dir).is_none_or(|free| free >= bytes)
    }

    /// Waits up to an hour for `bytes` to be free: an upload that ends gives an older checkpoint's room back.
    pub fn wait_for_room(&self, what: &str, bytes: u64) -> io::Result<()> {
        self.wait_for_room_saying(what, bytes, SAY_WAITING, &mut |line| println!("{line}"))
    }

    /// [`TableRun::wait_for_room`] with a line for the job every `every` (a test brings its own time and reader).
    #[doc(hidden)]
    pub fn wait_for_room_saying(&self, what: &str, bytes: u64, every: Duration, say: &mut dyn FnMut(&serde_json::Value)) -> io::Result<()> {
        let waiting = Instant::now();
        let mut said = 0;
        while !self.has_room(bytes) {
            let waited = waiting.elapsed();
            if waited > WAIT_FOR_ROOM {
                return Err(io::Error::other(format!("{what} needs {bytes} bytes on the disk of {}, and there was no room for an hour", self.dir.display())));
            }
            if waited < Duration::from_secs(1) {
                eprintln!("{what} waits for room on the disk");
            }
            if waited >= every * (said + 1) {
                said += 1;
                say(&serde_json::json!({"event": "waiting for room", "what": what, "bytes": bytes, "seconds": waited.as_secs()}));
            }
            std::thread::sleep(Duration::from_secs(1).min(every));
        }
        Ok(())
    }

    /// The report after the one at `before` (when, iterations and nodes).
    fn progress(&self, before: (Instant, u64, u64)) -> Progress {
        let seconds = before.0.elapsed().as_secs_f64().max(1e-9);
        let started = Instant::now();
        let solver = &self.solver;
        let regrets = RegretSummary::of(solver, self.spec.training());
        let memory = solver.memory();
        let slot_bytes =
            (memory.regret_bytes + memory.strategy_bytes) as f64 / memory.slots.max(1) as f64;
        Progress {
            iterations: solver.iterations(),
            iterations_per_second: (solver.iterations() - before.1) as f64 / seconds,
            nodes_per_second: (solver.nodes_touched() - before.2) as f64 / seconds,
            visited: regrets.sets,
            info_sets: memory.info_sets as u64,
            row_bytes: (regrets.slots() as f64 * slot_bytes) as u64,
            resident_bytes: resident_bytes(),
            peak_resident_bytes: peak_resident_bytes(),
            lock_waits: solver.lock_waits(),
            regrets: regrets.json(),
            count_seconds: started.elapsed().as_secs_f64(),
        }
    }

    /// Records a session that ended with a save: what [`Trainer::train`] returns.
    fn end_session(
        &mut self,
        from: u64,
        nodes_before: u64,
        time: Duration,
        saves: u32,
        longest_save: Duration,
        stop: Stop,
    ) -> io::Result<Session> {
        let seconds = time.as_secs_f64();
        let done = self.solver.iterations() - from;
        let save_seconds = longest_save.as_secs_f64() * saves as f64;
        // Speed over the training only: the saves are left out (an upper bound on what
        // they took, since only the longest is known).
        let busy = (seconds - save_seconds).max(seconds * 0.5).max(1e-9);
        let memory = self.solver.memory();
        let groups = self.solver.game().game_info().groups.map(|g| g.count);
        let session = Session {
            from,
            to: self.solver.iterations(),
            seconds,
            threads: self.solver.config().threads,
            iterations_per_second: done as f64 / busy,
            nodes_per_second: (self.solver.nodes_touched() - nodes_before) as f64 / busy,
            info_sets: memory.info_sets,
            slots: memory.slots,
            bytes_per_info_set: memory.bytes_per_info_set(),
            table_bytes: memory.index_bytes + memory.regret_bytes + memory.strategy_bytes,
            resident_bytes: resident_bytes(),
            saves,
            longest_save_seconds: longest_save.as_secs_f64(),
            stopped: stop == Stop::Requested,
            groups,
            tremble: self.spec.training().tremble,
            weak_seats: self.spec.training().weak_seats.clone(),
        };
        let mut log = fs::OpenOptions::new()
            .create(true)
            .append(true)
            .open(self.dir.join("log.jsonl"))?;
        writeln!(
            log,
            "{}",
            serde_json::to_string(&session).expect("valid JSON")
        )?;
        self.sessions.push(session.clone());
        Ok(session)
    }

    /// The average strategy as a strategy file, with each information set's visit weight
    /// (the same with Pluribus's memory layout, which keeps the same numbers).
    pub fn export(&self) -> io::Result<Export> {
        Ok(self.spec.export(
            &self.solver,
            self.buckets.info().clone(),
            self.train_seconds(),
        ))
    }
}
