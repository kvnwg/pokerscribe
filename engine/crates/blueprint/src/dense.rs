//! Pluribus's memory layout for table runs (ROADMAP 4.1 item 4; `runs/phase8/README.md`,
//! B10): an efficiency change, never a strength claim.
//!
//! - **Regrets** are laid out by the betting tree (`cfr::DenseLayout`: a group per decision
//!   point, a member per bucket), so there is no key index: 4 bytes a slot with integer
//!   regrets, where today's layout takes 12 and the index 21 to 43 bytes an information set
//!   on top. The arrays cover the whole tree; the pages of information sets play never
//!   reaches are never written and take no memory.
//! - **The average strategy** is kept preflop only (8 bytes a preflop slot), as Pluribus
//!   kept it. Where the algorithm is unchanged the run is unchanged: on one thread every
//!   regret, every preflop strategy sum and every draw is the index's, bit for bit.
//! - **After the flop**, the strategy is the average of snapshots of the current strategy
//!   (regret matching) taken at fixed iterations ([`DenseSettings`]), as Pluribus took them
//!   every 200 minutes after the first 800. Each snapshot is a strategy file of its own,
//!   `snapshot-<iterations>.bps` in the run's directory (preflop the average so far, after
//!   the flop the current strategy; its header's `snapshots` is an empty list), so the cloud
//!   supervisor keeps them as it keeps the stage files (`*.bps`). An export at iteration
//!   `t` averages the snapshots taken up to `t` ([`Snapshots::average`]): the plain mean of
//!   their stored probabilities, an information set at a time over the snapshots that
//!   reached it (their integers summed, then rounded once), so the file is the same on any
//!   machine. A set no snapshot reached gets the current strategy at `t`; before the first
//!   snapshot every set after the flop does. The header's `snapshots` lists the snapshots
//!   averaged. A snapshot whose file is missing (a machine lost before the file reached the
//!   bucket, while a later checkpoint did) is left out of the average and of that list, and
//!   [`Snapshots::missing`] names it for the logs; a damaged one is an error.
//!
//! A session stops at each snapshot, saves there, then writes the snapshot file; a stop
//! between the save and the file is caught up when the run goes on ([`Snapshots::catch_up`]),
//! as the stages are.

use std::fs;
use std::io;
use std::path::{Path, PathBuf};
use std::time::Duration;

use cfr::{Checkpoints, Mccfr, Solver, Stop, TrainReport};
use rayon::prelude::*;

use crate::file::{quantize, Export, FileGame, FileStream, Header};
use crate::spec::DenseSettings;

/// Probabilities of all the snapshots read at a time, in whole decision points.
const BATCH: usize = 1 << 22;

/// The file of the snapshot at `iterations`.
pub fn snapshot_name(iterations: u64) -> String {
    format!("snapshot-{iterations}.bps")
}

fn bad(m: String) -> io::Error {
    io::Error::new(io::ErrorKind::InvalidData, m)
}

/// A dense run's snapshots: when they are taken and the directory their files are in.
#[derive(Clone, Debug, PartialEq)]
pub struct Snapshots {
    pub settings: DenseSettings,
    pub dir: PathBuf,
}

impl Snapshots {
    pub fn new(settings: DenseSettings, dir: &Path) -> Snapshots {
        Snapshots {
            settings,
            dir: dir.to_path_buf(),
        }
    }

    /// Where the snapshot at `iterations` is.
    pub fn path(&self, iterations: u64) -> PathBuf {
        self.dir.join(snapshot_name(iterations))
    }

    /// Writes the snapshot due at the solver's iteration if its file isn't there: a stop
    /// that came between the save at a snapshot and its file. `make` is the solver's export
    /// (the run's header). True if it wrote one.
    pub fn catch_up<G: FileGame + Sync>(
        &self,
        solver: &Mccfr<G>,
        make: impl Fn(&Mccfr<G>) -> Export,
    ) -> io::Result<bool> {
        let at = solver.iterations();
        if at == 0 || !self.settings.is_snapshot(at) || self.path(at).exists() {
            return Ok(false);
        }
        self.write(solver, &make)?;
        Ok(true)
    }

    /// The snapshot of the solver as it is now.
    fn write<G: FileGame + Sync>(
        &self,
        solver: &Mccfr<G>,
        make: &impl Fn(&Mccfr<G>) -> Export,
    ) -> io::Result<u64> {
        let export = make(solver);
        debug_assert_eq!(export.file.header.snapshots.as_deref(), Some(&[][..]));
        export.file.save(&self.path(solver.iterations()))
    }

    /// Trains to `until` iterations in all, as `Mccfr::train` does (saves to `saves`, a
    /// stop asked for returns at once), but stops at every snapshot on the way: it saves
    /// there, then writes the snapshot's file. A snapshot due where the solver already is
    /// and missing is written first ([`Snapshots::catch_up`]).
    pub fn train<G: FileGame + Sync>(
        &self,
        solver: &mut Mccfr<G>,
        until: u64,
        saves: Option<&Checkpoints>,
        make: impl Fn(&Mccfr<G>) -> Export,
    ) -> io::Result<TrainReport> {
        self.catch_up(solver, &make)?;
        let mut total = TrainReport {
            stop: Stop::Finished,
            saves: 0,
            longest_save: Duration::ZERO,
        };
        while solver.iterations() < until {
            let next = self.settings.next_after(solver.iterations()).min(until);
            let report = solver.train(next, saves)?;
            total.saves += report.saves;
            total.longest_save = total.longest_save.max(report.longest_save);
            if report.stop == Stop::Requested {
                // Saved; a snapshot due here is written when the run goes on.
                total.stop = Stop::Requested;
                break;
            }
            if self.settings.is_snapshot(solver.iterations()) {
                self.write(solver, &make)?;
            }
        }
        Ok(total)
    }

    /// The snapshots due before iteration `at` whose files are not in the directory.
    pub fn missing(&self, at: u64) -> Vec<u64> {
        let mut out = self.settings.upto(at);
        out.retain(|&t| t < at && !self.path(t).exists());
        out
    }

    /// The strategy of a dense run at its iteration, from `current`, the solver's export
    /// (the average strategy preflop, the current strategy after the flop): after the flop
    /// every information set some snapshot reached gets the average of those snapshots
    /// instead (see the module documentation). Each snapshot file must be of the same game,
    /// tables and run as `current`; one missing is left out ([`Snapshots::missing`]). A
    /// snapshot due at the solver's iteration is `current` itself, so its file isn't read (a
    /// stop may have come before it was written).
    pub fn average<G: FileGame>(&self, game: &G, current: Export) -> io::Result<Export> {
        let at = current.file.header.iterations;
        let mut points = self.settings.upto(at);
        points.retain(|&t| t == at || self.path(t).exists());
        if points.is_empty() {
            return Ok(current);
        }
        let layout = game.layout();
        let mut streams = Vec::with_capacity(points.len());
        // The snapshot at `at`, if one is due there, is the solver as it is: `current`.
        let at_now = points.last() == Some(&at);
        for &t in points.iter().filter(|&&t| t < at) {
            let path = self.path(t);
            let stream = FileStream::open(&path).map_err(|e| {
                io::Error::new(e.kind(), format!("snapshot {}: {e}", path.display()))
            })?;
            check_snapshot(stream.header(), &current.file.header, t)
                .map_err(|m| bad(format!("{}: {m}", path.display())))?;
            streams.push(stream);
        }
        let mut out = current;
        let first = layout.first_info_sets();
        let nodes = layout.len() as u32;
        let (mut acc, mut piece) = (Vec::<u32>::new(), Vec::<u16>::new());
        // Sets after the flop with a strategy in the export from the solver, all of them
        // from its regrets; and those that keep it because no snapshot reached them.
        let (mut were_current, mut still_current, mut visited) = (0u64, 0u64, 0u64);
        let mut node = 0u32;
        while node < nodes {
            let start = layout.start(node, 0);
            let mut end_node = node;
            let mut end = start;
            while end_node < nodes && (end == start || end - start < BATCH) {
                end += layout.buckets_at(end_node) as usize * layout.actions(end_node);
                end_node += 1;
            }
            acc.clear();
            acc.resize(end - start, 0);
            piece.resize(end - start, 0);
            if at_now {
                for (a, &p) in acc.iter_mut().zip(&out.file.probs[start..end]) {
                    *a = p as u32;
                }
            }
            for s in &mut streams {
                s.read(&mut piece)?;
                for (a, &p) in acc.iter_mut().zip(&piece) {
                    *a += p as u32;
                }
            }
            // Each decision point's block on its own core.
            let mut blocks = Vec::with_capacity((end_node - node) as usize);
            let mut rest = &mut out.file.probs[start..end];
            let mut from = 0;
            for n in node..end_node {
                let len = layout.buckets_at(n) as usize * layout.actions(n);
                let (block, tail) = rest.split_at_mut(len);
                blocks.push((n, block, &acc[from..from + len]));
                rest = tail;
                from += len;
            }
            let counts = blocks
                .into_par_iter()
                .map(|(n, block, sums)| {
                    let a = layout.actions(n);
                    let mut weights = vec![0.0; a];
                    let (mut were, mut still, mut seen) = (0u64, 0u64, 0u64);
                    let after_flop = layout.street(n) > 0;
                    for (probs, sums) in block.chunks_exact_mut(a).zip(sums.chunks_exact(a)) {
                        if after_flop {
                            let had = probs.iter().any(|&q| q > 0);
                            were += had as u64;
                            if sums.iter().any(|&x| x > 0) {
                                for (w, &x) in weights.iter_mut().zip(sums) {
                                    *w = x as f64;
                                }
                                quantize(&weights, probs);
                            } else {
                                still += had as u64;
                            }
                        }
                        seen += probs.iter().any(|&q| q > 0) as u64;
                    }
                    (were, still, seen)
                })
                .reduce(|| (0, 0, 0), |x, y| (x.0 + y.0, x.1 + y.1, x.2 + y.2));
            were_current += counts.0;
            still_current += counts.1;
            visited += counts.2;
            node = end_node;
        }
        for s in streams {
            s.finish()?;
        }
        debug_assert_eq!(first.len(), layout.len());
        out.file.header.visited = visited;
        out.file.header.snapshots = Some(points);
        out.from_regrets = out.from_regrets - were_current + still_current;
        Ok(out)
    }
}

/// Why a snapshot can't be averaged into `current`'s file, if it can't: another game,
/// tables, run or iteration, or not a snapshot.
fn check_snapshot(snapshot: &Header, current: &Header, at: u64) -> Result<(), String> {
    if snapshot.snapshots.as_deref() != Some(&[][..]) {
        return Err("not a snapshot of a dense run".into());
    }
    if snapshot.iterations != at {
        return Err(format!(
            "a snapshot at {} iterations, not {at}",
            snapshot.iterations
        ));
    }
    let same_run = |a: &Header, b: &Header| {
        let threads = |h: &Header| {
            h.table.clone().map(|mut t| {
                t.training.threads = 0;
                t
            })
        };
        a.game == b.game
            && a.tables == b.tables
            && a.slots == b.slots
            && a.info_sets == b.info_sets
            && threads(a) == threads(b)
            && a.spec == b.spec
    };
    if !same_run(snapshot, current) {
        return Err("a snapshot of another game, tables or run".into());
    }
    Ok(())
}

/// The snapshot files in `dir`, by iteration, in order.
pub fn snapshots_in(dir: &Path) -> io::Result<Vec<u64>> {
    let mut out = Vec::new();
    for entry in fs::read_dir(dir)? {
        let name = entry?.file_name();
        let name = name.to_string_lossy();
        if let Some(n) = name
            .strip_prefix("snapshot-")
            .and_then(|r| r.strip_suffix(".bps"))
            .and_then(|n| n.parse::<u64>().ok())
        {
            out.push(n);
        }
    }
    out.sort_unstable();
    Ok(out)
}
