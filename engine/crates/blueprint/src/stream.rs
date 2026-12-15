//! The streamed export (design B's E3, `docs/research/runs/s1b/blueprint2/DESIGN.md` 6; the
//! contract is part 9 of `docs/research/runs/s1b/blueprint2/INTERFACES.md`).
//!
//! [`StrategyFile::from_file_game`](crate::StrategyFile::from_file_game) holds the whole file
//! and a weight per information set in memory beside the solver: for design B about 15 GB of
//! probabilities and 28 GB of weights. [`export_streamed`] writes the same file block by block
//! from a dense solver, with neither in memory, and works out the change against an earlier
//! file (mapped) on the way.
//!
//! Contract: the bytes written are exactly `from_file_game(..).file.save(path)`'s (header,
//! probabilities and checksum), on any number of threads; `visited` and `from_regrets` are
//! the same numbers; `change` equals [`StrategyFile::change_from`](crate::StrategyFile::change_from)
//! with the in-memory export's weights to within 1e-12 relative (here it is the same figure,
//! bit for bit: the sums run in `change_from`'s order). It needs the dense layout (blocks are
//! written in layout order); an index solver is refused.
//!
//! How (INTERFACES.md, review finding 11): the header holds `visited`, which comes from the
//! same numbers as the probabilities, and is written before them inside the checksum, so the
//! solver is read twice ([`cfr::Mccfr::for_each_dense_set`], groups in layout order).
//!
//! 1. **Counting**: every information set's probabilities are made and counted (`visited`,
//!    `from_regrets`), and with an earlier file each set's change is added up, span by span of
//!    1,024 blocks as `change_from` adds it; spans run on every core and are added in order.
//! 2. **Writing**: the header, then the blocks in windows of at most 2^24 probabilities
//!    (32 MiB) made of whole spans of 256 blocks, each window's spans made on every core into
//!    their own places of one buffer, which is then hashed and written; the checksum last.
//!    The file goes to `path.tmp` and is renamed to `path` once complete, as
//!    [`StrategyFile::save`] does.
//!
//! So the memory beyond the solver is one window of probabilities (at most 32 MiB, more only
//! for a span bigger than that), the game's block layout, and a few numbers a span: no weight
//! is kept, each set's weight is used for the change as its set is made. The earlier file is
//! read through its [`OpenFile`]: mapped ([`crate::Load::Map`]), the pages read are the
//! file's, clean, which the system can drop again.
//!
//! The probabilities of a set are made as `from_file_game` makes them (its strategy sums, or
//! its positive regrets where it has no sums); the byte-for-byte tests
//! (`tests/bp2_p9_stream.rs` and this module's) hold the two to one rule.
//!
//! [`StrategyFile::save`]: crate::StrategyFile::save

use std::fs;
use std::io::{self, BufWriter, Write};
use std::ops::Range;
use std::path::Path;

use abstraction::xxh64::Xxh64;
use cfr::{DenseLayout, Mccfr};
use rayon::prelude::*;

use crate::buckets::TablesInfo;
use crate::file::{decode, quantize, FileGame, Header, Layout, OpenFile, MAGIC};
use crate::spec::{Spec, TableSpec};

/// Blocks in a span of the counting pass: `change_from`'s span, so that the change is added
/// up in its order and is its figure bit for bit.
const SPAN: usize = 1024;

/// Blocks in a span of the writing pass: small, so that a window holds many spans to make on
/// every core (design B: about 120,000 probabilities a span on average, 140 spans a window).
const WRITE_SPAN: usize = 256;

/// The most probabilities a window of the writing pass holds (two bytes each): 32 MiB. A
/// window takes whole spans, one at least.
const WINDOW: usize = 1 << 24;

/// What [`export_streamed`] wrote.
#[derive(Clone, Debug, PartialEq)]
pub struct StreamedExport {
    /// The header written (the in-memory export's, field for field).
    pub header: Header,
    /// Bytes written, checksum included.
    pub bytes: u64,
    /// Information sets stored from their regrets (no strategy sums).
    pub from_regrets: u64,
    /// The weighted change from `before` (`change_from`'s figure), when `before` was given.
    pub change: Option<f64>,
}

/// Writes `solver`'s average strategy to `path` (through `path.tmp` and a rename, as
/// [`StrategyFile::save`](crate::StrategyFile::save)), and the change from `before` when
/// given. Part 9.
///
/// The arguments are [`StrategyFile::from_file_game`](crate::StrategyFile::from_file_game)'s,
/// and the file is its file. Refused (`InvalidInput`, before anything is written): a solver
/// with the index rather than the dense layout, a dense layout whose groups are not the
/// file's blocks (the same count, and each group the block's buckets and actions), and an
/// earlier file of another game. An error while writing leaves no file at `path` and removes
/// `path.tmp`.
pub fn export_streamed<G: FileGame + Sync>(
    solver: &Mccfr<G>,
    spec: Option<Spec>,
    table: Option<TableSpec>,
    tables: Option<TablesInfo>,
    train_seconds: f64,
    path: &Path,
    before: Option<&OpenFile>,
) -> io::Result<StreamedExport> {
    stream(
        solver,
        spec,
        table,
        tables,
        train_seconds,
        path,
        before,
        Pieces {
            span: WRITE_SPAN,
            window: WINDOW,
        },
    )
}

/// How the writing pass cuts the blocks: spans of `span` blocks, made on every core, in
/// windows of at most `window` probabilities. The bytes are the same for any; the tests of
/// this module write with small ones.
#[derive(Clone, Copy, Debug)]
struct Pieces {
    span: usize,
    window: usize,
}

#[allow(clippy::too_many_arguments)]
fn stream<G: FileGame + Sync>(
    solver: &Mccfr<G>,
    spec: Option<Spec>,
    table: Option<TableSpec>,
    tables: Option<TablesInfo>,
    train_seconds: f64,
    path: &Path,
    before: Option<&OpenFile>,
    pieces: Pieces,
) -> io::Result<StreamedExport> {
    let refuse = |m: String| io::Error::new(io::ErrorKind::InvalidInput, m);
    let game = solver.game();
    let info = game.game_info();
    let layout = game.layout();
    let dense = solver.dense_layout().ok_or_else(|| {
        refuse(
            "the streamed export writes blocks in the dense layout's order, and this solver has \
             the index: export it in memory"
                .into(),
        )
    })?;
    in_layout_order(dense, &layout).map_err(refuse)?;
    if let Some(b) = before {
        // `StrategyFile::check_game`'s checks, without building a second layout.
        if b.header.game != info
            || b.header.format != info.format_version()
            || b.probs.len() as u64 != layout.slots()
        {
            return Err(refuse(format!(
                "the earlier strategy file is for another game: file {:?} (format {}, {} \
                 probabilities), game {:?} ({} slots)",
                b.header.game,
                b.header.format,
                b.probs.len(),
                info,
                layout.slots()
            )));
        }
    }
    // As `from_file_game`: a file without groups records no `share`.
    let table = table.map(|t| match info.groups {
        None => TableSpec { share: None, ..t },
        Some(_) => t,
    });

    // Pass 1: the counts, and the change span by span.
    let tallies: Vec<Tally> = (0..layout.len().div_ceil(SPAN))
        .into_par_iter()
        .map(|s| tally(solver, &layout, blocks(&layout, s, SPAN), before))
        .collect();
    let visited = tallies.iter().map(|t| t.visited).sum();
    let from_regrets = tallies.iter().map(|t| t.from_regrets).sum();
    let change = before.map(|_| {
        // `change_from`'s sum: the spans' in order.
        let (moved, total) = tallies
            .iter()
            .fold((0.0, 0.0), |t, s| (t.0 + s.moved, t.1 + s.total));
        if total > 0.0 {
            moved / total
        } else {
            0.0
        }
    });
    let header = Header {
        format: info.format_version(),
        built_by: format!("blueprint {}", env!("CARGO_PKG_VERSION")),
        game: info,
        spec,
        table,
        tables,
        info_sets: layout.info_sets(),
        visited,
        slots: layout.slots(),
        iterations: cfr::Solver::iterations(solver),
        train_seconds,
        post: None,
        snapshots: None,
    };

    // Pass 2: the file.
    let bytes = save(solver, &layout, &header, path, pieces)?;
    Ok(StreamedExport {
        header,
        bytes,
        from_regrets,
        change,
    })
}

/// Checks the dense layout's groups are the file's blocks in order: the same count, and each
/// group the block's buckets (members) and actions. A dense key (`member x groups + group`)
/// is then the file's (`bucket x blocks + block`), and the layout's order the file's.
fn in_layout_order(dense: &DenseLayout, layout: &Layout) -> Result<(), String> {
    if dense.groups() != layout.len() {
        return Err(format!(
            "the dense layout has {} groups and the strategy file {} blocks",
            dense.groups(),
            layout.len()
        ));
    }
    for g in 0..layout.len() {
        let (group, block) = (dense.group(g), g as u32);
        if group.sets != layout.block_buckets(block) || group.actions != layout.block_actions(block)
        {
            return Err(format!(
                "group {g} of the dense layout has {} sets of {} actions, block {g} of the \
                 strategy file {} buckets of {} actions",
                group.sets,
                group.actions,
                layout.block_buckets(block),
                layout.block_actions(block)
            ));
        }
    }
    Ok(())
}

/// The blocks of span `s` of `span` blocks each.
fn blocks(layout: &Layout, s: usize, span: usize) -> Range<usize> {
    s * span..((s + 1) * span).min(layout.len())
}

/// The slots of `blocks` (consecutive blocks).
fn slots(layout: &Layout, blocks: &Range<usize>) -> Range<usize> {
    let at = |block: usize| {
        if block == layout.len() {
            layout.slots() as usize
        } else {
            layout.block_start(block as u32, 0)
        }
    };
    at(blocks.start)..at(blocks.end)
}

/// One information set's stored probabilities, made as
/// [`StrategyFile::from_file_game`](crate::StrategyFile::from_file_game) makes them, with
/// buffers kept from set to set.
#[derive(Default)]
struct SetProbs {
    /// The probabilities: all zero for a set never reached.
    out: Vec<u16>,
    /// Whether they came from the regrets (no strategy sums).
    from_regrets: bool,
    positive: Vec<f64>,
}

impl SetProbs {
    /// Makes `out` from a set's regrets and strategy sums and returns its weight (its sums
    /// added up): the average where the sums weigh something, else regret matching where a
    /// regret is positive, else nothing (all zero, played uniformly).
    fn make(&mut self, regrets: &[f64], sums: &[f64]) -> f64 {
        let weight: f64 = sums.iter().sum();
        self.out.clear();
        self.out.resize(regrets.len(), 0);
        self.from_regrets = false;
        if weight > 0.0 {
            quantize(sums, &mut self.out);
        } else {
            self.positive.clear();
            self.positive.extend(regrets.iter().map(|&r| r.max(0.0)));
            if self.positive.iter().sum::<f64>() > 0.0 {
                quantize(&self.positive, &mut self.out);
                self.from_regrets = true;
            }
        }
        weight
    }

    /// Whether the set has a strategy (`visited` counts it).
    fn visited(&self) -> bool {
        self.out.iter().any(|&q| q > 0)
    }
}

/// What the counting pass adds up over a span.
#[derive(Clone, Copy, Debug, Default)]
struct Tally {
    visited: u64,
    from_regrets: u64,
    /// `change_from`'s sums over the span: each set's weight times its total variation
    /// distance from the earlier file, and the weights.
    moved: f64,
    total: f64,
}

/// The counting pass over `blocks`: the counts, and the change from `before` added up as
/// [`StrategyFile::change_from`](crate::StrategyFile::change_from) adds it over a span (sets
/// in layout order; a set that weighs nothing is left out; both sides decoded, so unreached
/// sets are uniform).
fn tally<G: FileGame + Sync>(
    solver: &Mccfr<G>,
    layout: &Layout,
    blocks: Range<usize>,
    before: Option<&OpenFile>,
) -> Tally {
    let mut t = Tally::default();
    let mut set = SetProbs::default();
    let (mut a, mut b) = (Vec::new(), Vec::new());
    solver.for_each_dense_set(blocks, |key, regrets, sums| {
        let weight = set.make(regrets, sums);
        t.visited += set.visited() as u64;
        t.from_regrets += set.from_regrets as u64;
        let Some(before) = before else {
            return;
        };
        if weight <= 0.0 {
            return;
        }
        let (block, bucket) = layout.place(key);
        let n = set.out.len();
        a.resize(n, 0.0);
        b.resize(n, 0.0);
        decode(&set.out, &mut a);
        before
            .probs
            .with(layout.block_start(block, bucket), n, |p| decode(p, &mut b));
        let tv: f64 = a
            .iter()
            .zip(b.iter())
            .map(|(x, y)| (x - y).abs())
            .sum::<f64>()
            / 2.0;
        t.moved += weight * tv;
        t.total += weight;
    });
    t
}

/// Writes the file under `path.tmp`, then renames it to `path`; on an error the temporary
/// file is removed. Returns the bytes written.
fn save<G: FileGame + Sync>(
    solver: &Mccfr<G>,
    layout: &Layout,
    header: &Header,
    path: &Path,
    pieces: Pieces,
) -> io::Result<u64> {
    let tmp = path.with_extension("tmp");
    let written = (|| {
        let mut w = BufWriter::with_capacity(1 << 20, fs::File::create(&tmp)?);
        let bytes = write_to(solver, layout, header, &mut w, pieces)?;
        w.into_inner().map_err(|e| e.into_error())?.sync_all()?;
        fs::rename(&tmp, path)?;
        Ok(bytes)
    })();
    if written.is_err() {
        let _ = fs::remove_file(&tmp);
    }
    written
}

/// The file's bytes to `w`: [`StrategyFile`](crate::StrategyFile)'s format (magic, format,
/// header, probabilities, XXH64 of all of it), the probabilities made window by window.
fn write_to<G: FileGame + Sync>(
    solver: &Mccfr<G>,
    layout: &Layout,
    header: &Header,
    w: &mut impl Write,
    pieces: Pieces,
) -> io::Result<u64> {
    let json = serde_json::to_vec(header).expect("the header is valid JSON");
    let mut hash = Xxh64::new(0);
    let mut put = |w: &mut dyn Write, bytes: &[u8]| {
        hash.update(bytes);
        w.write_all(bytes)
    };
    put(w, MAGIC)?;
    put(w, &header.format.to_le_bytes())?;
    put(w, &(json.len() as u32).to_le_bytes())?;
    put(w, &json)?;
    let spans = layout.len().div_ceil(pieces.span);
    let mut buf: Vec<u8> = Vec::new();
    let mut written = 0usize;
    let mut first = 0;
    while first < spans {
        // The window: spans `first..end`, as many whole ones as fit, one at least.
        let start = slots(layout, &blocks(layout, first, pieces.span)).start;
        let mut end = first + 1;
        while end < spans
            && slots(layout, &blocks(layout, end, pieces.span)).end - start <= pieces.window
        {
            end += 1;
        }
        let stop = slots(layout, &blocks(layout, end - 1, pieces.span)).end;
        buf.clear();
        buf.resize(2 * (stop - start), 0);
        let mut parts = Vec::with_capacity(end - first);
        let mut rest = buf.as_mut_slice();
        for s in first..end {
            let b = blocks(layout, s, pieces.span);
            let (part, tail) = rest.split_at_mut(2 * slots(layout, &b).len());
            parts.push((b, part));
            rest = tail;
        }
        debug_assert!(rest.is_empty());
        parts
            .into_par_iter()
            .for_each(|(b, part)| fill(solver, layout, b, part));
        put(w, &buf)?;
        written += stop - start;
        first = end;
    }
    debug_assert_eq!(written as u64, layout.slots());
    w.write_all(&hash.finish().to_le_bytes())?;
    Ok(24 + json.len() as u64 + 2 * written as u64)
}

/// The probabilities of `blocks` as little-endian bytes into `part`, which holds exactly their
/// slots.
fn fill<G: FileGame + Sync>(
    solver: &Mccfr<G>,
    layout: &Layout,
    blocks: Range<usize>,
    part: &mut [u8],
) {
    let first = slots(layout, &blocks).start;
    let mut set = SetProbs::default();
    solver.for_each_dense_set(blocks, |key, regrets, sums| {
        set.make(regrets, sums);
        let (block, bucket) = layout.place(key);
        let at = 2 * (layout.block_start(block, bucket) - first);
        for (b, q) in part[at..at + 2 * set.out.len()]
            .chunks_exact_mut(2)
            .zip(&set.out)
        {
            b.copy_from_slice(&q.to_le_bytes());
        }
    });
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::StrategyFile;
    use abstract_game::{Bucketer, Card, Menus, Size, Street, TableGame, TableMenus};
    use cfr::{MccfrConfig, Sampling, Solver};

    /// The 169 starting hands, then four buckets a street from the cards' sum: quick, and
    /// enough for the file's layout.
    #[derive(Clone, Copy, Debug)]
    struct Sum;

    impl Bucketer for Sum {
        fn num_buckets(&self, street: Street) -> u64 {
            if street == Street::Preflop {
                169
            } else {
                4
            }
        }

        fn bucket(&self, hole: [Card; 2], board: &[Card]) -> u64 {
            if board.is_empty() {
                return abstract_game::preflop_class(hole) as u64;
            }
            hole.iter().chain(board).map(|&c| c as u64).sum::<u64>() % 4
        }
    }

    /// A table of `players` at 10 big blinds with one raise size a street, then all in. Six
    /// seats have more than one span of the counting pass.
    fn table(players: usize) -> TableGame<Sum> {
        use Size::*;
        let menus = TableMenus::from_menus(&Menus {
            streets: [
                vec![vec![Times(3.0), AllIn], vec![AllIn]],
                vec![vec![Pot(0.75), AllIn], vec![AllIn]],
                vec![vec![Pot(1.0), AllIn], vec![AllIn]],
                vec![vec![AllIn]],
            ],
            limp: true,
        });
        TableGame::new(players, 10, &menus, Sum, 1 << 22).unwrap()
    }

    /// A dense run of six seats with integer regrets, linear weighting and pruning, so some
    /// sets come from their regrets.
    fn trained(iterations: u64) -> Mccfr<TableGame<Sum>> {
        let game = table(6);
        let layout = game.dense_layout().unwrap();
        let cfg = MccfrConfig::new(Sampling::External, 11)
            .compact(100.0)
            .regret_floor(-3.1e6)
            .linear(250, 4_000)
            .pruning(500, -2.0, 0.95);
        let mut solver = Mccfr::dense(game, cfg, layout);
        solver.run(iterations);
        solver
    }

    struct Dir(std::path::PathBuf);

    impl Dir {
        fn new(name: &str) -> Dir {
            let d = std::env::temp_dir().join(format!("{name}-{}", std::process::id()));
            fs::create_dir_all(&d).unwrap();
            Dir(d)
        }
    }

    impl Drop for Dir {
        fn drop(&mut self) {
            let _ = fs::remove_dir_all(&self.0);
        }
    }

    #[test]
    fn any_spans_and_windows_write_the_in_memory_file_and_the_change_is_change_from_s() {
        let dir = Dir::new("bp-stream-pieces");
        let before = StrategyFile::from_table_solver(&trained(300), None, None, 0.0).file;
        let solver = trained(1_500);
        let export = StrategyFile::from_table_solver(&solver, None, None, 3.0);
        assert!(export.from_regrets > 0, "some sets come from their regrets");
        assert!(export.file.header.visited < export.file.header.info_sets);
        let want = export.file.to_bytes();
        let layout = solver.game().layout();
        assert!(
            layout.len() > 3 * SPAN / 2,
            "more than one span of the counting pass: {}",
            layout.len()
        );
        let change = export.file.change_from(&before, &layout, &export.weights);
        let opened: OpenFile = before.into();
        let pieces = [
            (1, 1),
            (1, 1_000),
            (3, 7),
            (7, 5_000),
            (WRITE_SPAN, 1),
            (WRITE_SPAN, WINDOW),
            (SPAN, 300),
            (1 << 30, WINDOW),
        ];
        for (i, (span, window)) in pieces.into_iter().enumerate() {
            let path = dir.0.join(format!("{i}.bps"));
            let got = stream(
                &solver,
                None,
                None,
                None,
                3.0,
                &path,
                Some(&opened),
                Pieces { span, window },
            )
            .unwrap();
            assert_eq!(
                fs::read(&path).unwrap(),
                want,
                "spans of {span}, windows {window}"
            );
            assert!(!path.with_extension("tmp").exists());
            assert_eq!(got.bytes, want.len() as u64);
            assert_eq!(got.header, export.file.header);
            assert_eq!(got.from_regrets, export.from_regrets);
            // The same sums in the same order: the same figure, bit for bit.
            assert_eq!(got.change.unwrap().to_bits(), change.to_bits());
        }
        // Without an earlier file there is no change, and the file is the same.
        let path = dir.0.join("alone.bps");
        let got = export_streamed(&solver, None, None, None, 3.0, &path, None).unwrap();
        assert_eq!(got.change, None);
        assert_eq!(fs::read(&path).unwrap(), want);
    }

    #[test]
    fn what_cannot_be_written_in_layout_order_is_refused_before_anything_is_written() {
        let dir = Dir::new("bp-stream-refused");
        let path = dir.0.join("out.bps");
        // The index.
        let mut index = Mccfr::new(table(6), MccfrConfig::new(Sampling::External, 3));
        index.run(100);
        let e = export_streamed(&index, None, None, None, 0.0, &path, None).unwrap_err();
        assert_eq!(e.kind(), io::ErrorKind::InvalidInput);
        assert!(e.to_string().contains("index"), "{e}");
        // A dense layout that is not the file's blocks: one group fewer.
        let g = table(6);
        let full = g.dense_layout().unwrap();
        let short = DenseLayout::new((0..full.groups() - 1).map(|i| full.group(i)));
        let solver = Mccfr::dense(g, MccfrConfig::new(Sampling::External, 3), short);
        let e = export_streamed(&solver, None, None, None, 0.0, &path, None).unwrap_err();
        assert!(e.to_string().contains("groups"), "{e}");
        // An earlier file of another game (two seats).
        let solver = trained(10);
        let two = {
            let mut s = Mccfr::new(table(2), MccfrConfig::new(Sampling::External, 3));
            s.run(10);
            OpenFile::from(StrategyFile::from_table_solver(&s, None, None, 0.0).file)
        };
        let e = export_streamed(&solver, None, None, None, 0.0, &path, Some(&two)).unwrap_err();
        assert_eq!(e.kind(), io::ErrorKind::InvalidInput);
        assert!(e.to_string().contains("another game"), "{e}");
        assert!(!path.exists() && !path.with_extension("tmp").exists());
    }
}
