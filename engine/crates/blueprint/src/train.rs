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
//! | `log.jsonl` | One line per training session: iterations, seconds, speed, memory |
//! | `snapshot-<iterations>.bps` | With Pluribus's memory layout ([`crate::dense`]): the current strategy at each snapshot |

use std::fs;
use std::io::{self, Write};
use std::path::{Path, PathBuf};
use std::sync::Arc;
use std::time::Instant;

use abstract_game::{AbstractGame, TableGame};
use cfr::{Checkpoints, Mccfr, Solver, Stop};
use serde::de::DeserializeOwned;
use serde::{Deserialize, Serialize};

use crate::buckets::{Buckets, TablesInfo};
use crate::dense::Snapshots;
use crate::file::{Export, FileGame, Header, OpenFile, StrategyFile};
use crate::probs::Load;
use crate::spec::{Spec, TableSpec, Training};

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
    fn export(
        &self,
        solver: &Mccfr<TableBlueprintGame>,
        tables: TablesInfo,
        train_seconds: f64,
    ) -> Export {
        StrategyFile::from_table_solver(solver, Some(self.clone()), Some(tables), train_seconds)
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
    /// Information sets met so far, and the memory the tables take for them.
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
}

/// A run: its spec, its tables and the solver.
pub struct Trainer<S: RunSpec> {
    pub spec: S,
    pub buckets: Arc<Buckets>,
    pub solver: Mccfr<S::Game>,
    dir: PathBuf,
    sessions: Vec<Session>,
    /// With Pluribus's memory layout: the run's snapshots.
    snapshots: Option<Snapshots>,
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

/// Builds the game of a table spec with tables already loaded.
pub fn build_table_game(spec: &TableSpec, buckets: Arc<Buckets>) -> io::Result<TableBlueprintGame> {
    let menus = spec.menus().map_err(bad)?;
    let rules = spec.rules().map_err(bad)?;
    TableGame::with_rules(
        spec.players,
        spec.stack_bb,
        rules,
        &menus,
        buckets,
        MAX_TABLE_DECISIONS,
    )
    .map_err(|e| bad(e.to_string()))
}

/// A table strategy file and its game: the spec its header records, built with the bucket
/// tables it was trained with (from `tables`, or the directory the spec names), whose
/// checksums must match the file's.
pub fn load_table_file(
    path: &Path,
    tables: Option<&Path>,
) -> io::Result<(TableSpec, TableBlueprintGame, StrategyFile)> {
    let file = StrategyFile::load(path)?;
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

impl<S: RunSpec> Trainer<S> {
    pub fn checkpoint_path(dir: &Path) -> PathBuf {
        dir.join("checkpoint.ckpt")
    }

    /// Opens the run in `dir`: resumes its checkpoint if there is one (the spec must be the
    /// one it was started with, apart from the thread count), else starts it.
    pub fn open(spec: S, dir: &Path) -> io::Result<Trainer<S>> {
        let buckets = Arc::new(Buckets::load(spec.abstraction())?);
        Trainer::open_with(spec, dir, buckets)
    }

    /// As [`Trainer::open`] with tables already loaded.
    pub fn open_with(spec: S, dir: &Path, buckets: Arc<Buckets>) -> io::Result<Trainer<S>> {
        fs::create_dir_all(dir)?;
        let spec_path = dir.join("spec.json");
        if spec_path.exists() {
            let text = fs::read_to_string(&spec_path)?;
            let mismatch = || {
                bad(format!(
                    "{} holds another run: its spec is\n{text}",
                    dir.display()
                ))
            };
            // A heads-up spec is not a table spec and the other way round. (A heads-up spec
            // reads a table spec's JSON without complaint, leaving out `players`.)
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
        }
        let dense = spec.training().dense;
        if let Some(d) = dense {
            d.check().map_err(bad)?;
        }
        fs::write(&spec_path, spec_json(&spec))?;
        let game = spec.build(buckets.clone())?;
        let layout = match dense {
            Some(_) => Some(game.dense_layout().ok_or_else(|| {
                bad("the dense layout (`training.dense`) is for table runs only".into())
            })?),
            None => None,
        };
        let path = Self::checkpoint_path(dir);
        let resumed = match &layout {
            Some(layout) => Mccfr::resume_dense(game, layout.clone(), &path),
            None => Mccfr::resume(game, &path),
        };
        let mut solver = match resumed {
            Ok(solver) => solver,
            Err(e) if e.kind() == io::ErrorKind::NotFound => {
                let game = spec.build(buckets.clone())?;
                let cfg = spec.training().mccfr_config();
                match layout {
                    Some(layout) => Mccfr::dense(game, cfg, layout),
                    None => Mccfr::new(game, cfg),
                }
            }
            Err(e) => return Err(e),
        };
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
        Ok(Trainer {
            spec,
            buckets,
            solver,
            dir: dir.to_path_buf(),
            sessions,
            snapshots: dense.map(|d| Snapshots::new(d, dir)),
        })
    }

    pub fn dir(&self) -> &Path {
        &self.dir
    }

    pub fn sessions(&self) -> &[Session] {
        &self.sessions
    }

    /// Seconds of training over every session so far.
    pub fn train_seconds(&self) -> f64 {
        self.sessions.iter().map(|s| s.seconds).sum()
    }

    /// The run's snapshots, with Pluribus's memory layout.
    pub fn snapshots(&self) -> Option<&Snapshots> {
        self.snapshots.as_ref()
    }

    /// Trains until `until` iterations in all, saving every `every_minutes` if given and at
    /// the end, and appends the session to `log.jsonl`. A SIGTERM (once
    /// `cfr::signal::watch_sigterm` is on) saves and returns early with `stopped` set. With
    /// Pluribus's memory layout it also saves at each snapshot on the way and writes the
    /// snapshot's file ([`Snapshots::train`]).
    pub fn train(&mut self, until: u64, every_minutes: Option<f64>) -> io::Result<Session> {
        let mut saves = Checkpoints::new(Self::checkpoint_path(&self.dir));
        if let Some(m) = every_minutes {
            saves = saves.every_minutes(m);
        }
        let from = self.solver.iterations();
        let nodes_before = self.solver.nodes_touched();
        let start = Instant::now();
        let report = match &self.snapshots {
            Some(snapshots) => {
                let (spec, tables) = (&self.spec, self.buckets.info().clone());
                let seconds = self.sessions.iter().map(|s| s.seconds).sum::<f64>();
                snapshots.train(&mut self.solver, until, Some(&saves), |s| {
                    spec.export(s, tables.clone(), seconds)
                })?
            }
            None => self.solver.train(until, Some(&saves))?,
        };
        let seconds = start.elapsed().as_secs_f64();
        let done = self.solver.iterations() - from;
        let save_seconds = report.longest_save.as_secs_f64() * report.saves as f64;
        // Speed over the training only: the saves are left out (an upper bound on what
        // they took, since only the longest is known).
        let busy = (seconds - save_seconds).max(seconds * 0.5).max(1e-9);
        let memory = self.solver.memory();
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
            saves: report.saves,
            longest_save_seconds: report.longest_save.as_secs_f64(),
            stopped: report.stop == Stop::Requested,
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

    /// The average strategy as a strategy file, with each information set's visit weight.
    /// With Pluribus's memory layout: the average preflop, the average of the snapshots so
    /// far after the flop ([`Snapshots::average`]); a snapshot due now and missing is
    /// written first.
    pub fn export(&self) -> io::Result<Export> {
        let make = |s: &Mccfr<S::Game>| {
            self.spec
                .export(s, self.buckets.info().clone(), self.train_seconds())
        };
        match &self.snapshots {
            Some(snapshots) => {
                snapshots.catch_up(&self.solver, make)?;
                snapshots.average(self.solver.game(), make(&self.solver))
            }
            None => Ok(make(&self.solver)),
        }
    }
}
