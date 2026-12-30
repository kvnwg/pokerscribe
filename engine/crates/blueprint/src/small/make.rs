//! From an ordinary strategy file to a small one and back, and the check of one against the other.
//!
//! All of it streams: a window of the ordinary file at a time, its decisions on every core (rayon's pool,
//! `RAYON_NUM_THREADS` to limit it), with the same bytes on any number. The memory is the betting tree, which says how
//! many moves each decision has, and 3.3 bytes a decision for the index.

use std::fs;
use std::io::{self, BufReader, BufWriter, Read, Write};
use std::ops::Range;
use std::path::Path;

use abstract_game::AbstractGame;
use abstraction::xxh64::Xxh64;
use rayon::prelude::*;
use serde::Serialize;

use super::{
    bad, is_small, name_bytes, which, Counts, Small, Which, CUT, INDEX_BYTES, LENGTH_BYTES, MAGIC, MOST_MOVES, MOVES_BITS,
    PLACE_BYTES, SHAPES, TAIL, TOGETHER, VERSION,
};
use crate::before_flop::{self, BeforeTheFlop};
use crate::file::{self, check_format, known_format, GameInfo, Header, Layout, StrategyFile, ONE};
use crate::probs::Load;
use crate::train::build_table_game;

/// Numbers of the ordinary file read or written at a time (32 MiB), more only for a decision bigger than that.
const WINDOW: usize = 1 << 24;
/// Decisions that one core takes at a time.
const SPAN: usize = 256;

/// The numbers' places in an ordinary file, by its header alone: no card tables are needed.
pub fn layout_of(header: &Header) -> io::Result<Layout> {
    if before_flop::is_cut(header) {
        return before_flop::layout_of(header);
    }
    let [_, flop, turn, river] = header.game.buckets;
    let groups = BeforeTheFlop::with_groups_after([flop, turn, river]);
    let (game, layout) = match (&header.table, &header.spec) {
        (Some(spec), _) => {
            let game = build_table_game(spec, groups)?;
            (GameInfo::of_table(&game), Layout::of_table(&game))
        }
        (None, Some(spec)) => {
            let game = AbstractGame::new(spec.game_config().map_err(bad)?, groups).map_err(|e| bad(e.to_string()))?;
            (GameInfo::of(&game), Layout::of(&game))
        }
        (None, None) => return Err(bad("the strategy file has no spec, so its betting tree isn't known")),
    };
    if game != header.game || layout.slots() != header.slots {
        return Err(bad("the header is for another game than its spec"));
    }
    Ok(layout)
}

/// What `look` and `make` say about a file.
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq, Serialize)]
pub struct Rows {
    /// Rows (one card group at one decision) that training never reached, that always play one move, and the others.
    pub never: u64,
    pub one_move: u64,
    pub mixed: u64,
    /// Decisions, and those that training reached with at least one card group.
    pub decisions: u64,
    pub decisions_reached: u64,
    /// Bytes of the records: which groups, which moves, and the numbers.
    pub groups_bytes: u64,
    pub moves_bytes: u64,
    pub numbers_bytes: u64,
}

impl Rows {
    fn add(&mut self, x: &Rows) {
        self.never += x.never;
        self.one_move += x.one_move;
        self.mixed += x.mixed;
        self.decisions += x.decisions;
        self.decisions_reached += x.decisions_reached;
        self.groups_bytes += x.groups_bytes;
        self.moves_bytes += x.moves_bytes;
        self.numbers_bytes += x.numbers_bytes;
    }

    fn records(&self) -> u64 {
        self.groups_bytes + self.moves_bytes + self.numbers_bytes
    }

    fn counts(&self) -> Counts {
        Counts { reached: self.one_move + self.mixed, one_move: self.one_move, stored: self.numbers_bytes / 2 }
    }
}

/// A file as [`look`] found it, or as [`make`] made it.
#[derive(Clone, Debug, PartialEq, Eq, Serialize)]
pub struct Made {
    pub old_bytes: u64,
    pub new_bytes: u64,
    /// The index.
    pub directory_bytes: u64,
    pub all: Rows,
    pub by_street: [Rows; 4],
}

/// An ordinary file being read from front to back.
struct Old {
    input: BufReader<fs::File>,
    hash: Xxh64,
    header: Header,
    /// The header as it stands in the file.
    text: Vec<u8>,
    bytes: u64,
}

impl Old {
    fn open(path: &Path) -> io::Result<Old> {
        let file = fs::File::open(path)?;
        let bytes = file.metadata()?.len();
        let mut input = BufReader::with_capacity(1 << 20, file);
        let mut start = [0u8; 16];
        if bytes < 24 || input.read_exact(&mut start).is_err() || (&start[..8] != file::MAGIC && !is_small(&start)) {
            return Err(bad("not a blueprint strategy file"));
        }
        if is_small(&start) {
            return Err(bad("the file is in the small form already"));
        }
        let version = u32::from_le_bytes(start[8..12].try_into().expect("4 bytes"));
        known_format(version).map_err(bad)?;
        let h = u32::from_le_bytes(start[12..16].try_into().expect("4 bytes")) as u64;
        let mut text = Vec::new();
        (&mut input).take(h).read_to_end(&mut text)?;
        let header: Header = serde_json::from_slice(&text).map_err(|e| bad(e.to_string()))?;
        check_format(version, header.format, header.game.groups.is_some()).map_err(bad)?;
        if header.slots.checked_mul(2).and_then(|n| n.checked_add(24 + h)) != Some(bytes) {
            return Err(bad(format!("{bytes} bytes don't fit the {} numbers of its header", header.slots)));
        }
        let mut hash = Xxh64::new(0);
        hash.update(&start);
        hash.update(&text);
        Ok(Old { input, hash, header, text, bytes })
    }

    /// Hands every number to `use_it`, whole decisions at a time and in order, and then checks the file's checksum,
    /// which it returns.
    fn read(mut self, layout: &Layout, mut use_it: impl FnMut(Range<usize>, &[u16]) -> io::Result<()>) -> io::Result<u64> {
        let (mut bytes, mut numbers) = (Vec::new(), Vec::new());
        let mut first = 0;
        while first < layout.len() {
            let window = first..window_end(layout, first);
            let n = slot(layout, window.end) - slot(layout, first);
            bytes.resize(2 * n, 0);
            self.input.read_exact(&mut bytes)?;
            self.hash.update(&bytes);
            numbers.clear();
            numbers.extend(bytes.chunks_exact(2).map(|c| u16::from_le_bytes([c[0], c[1]])));
            use_it(window.clone(), &numbers)?;
            first = window.end;
        }
        let mut tail = [0u8; 8];
        self.input.read_exact(&mut tail)?;
        let checksum = self.hash.finish();
        if checksum != u64::from_le_bytes(tail) {
            return Err(bad("the strategy file's checksum doesn't match: it is damaged"));
        }
        Ok(checksum)
    }
}

/// The first number of a decision, or how many there are for the one past the last.
fn slot(layout: &Layout, decision: usize) -> usize {
    if decision == layout.len() {
        layout.slots() as usize
    } else {
        layout.block_start(decision as u32, 0)
    }
}

/// The end of the window that begins with `first`: as many decisions as fit, one at least.
fn window_end(layout: &Layout, first: usize) -> usize {
    let from = slot(layout, first);
    let (mut fits, mut not) = (first + 1, layout.len() + 1);
    while not - fits > 1 {
        let mid = fits + (not - fits) / 2;
        if slot(layout, mid) - from <= WINDOW {
            fits = mid;
        } else {
            not = mid;
        }
    }
    fits
}

fn spans(window: &Range<usize>) -> Vec<Range<usize>> {
    window.clone().step_by(SPAN).map(|d| d..(d + SPAN).min(window.end)).collect()
}

/// Appends the record of a decision to `out`: nothing if no group was reached. `Err` names a group whose numbers
/// don't add up, with their sum.
fn encode(numbers: &[u16], moves: usize, out: &mut Vec<u8>, rows: &mut Rows) -> Result<(), (usize, u32)> {
    let groups = numbers.len() / moves;
    rows.decisions += 1;
    if numbers.iter().all(|&q| q == 0) {
        rows.never += groups as u64;
        return Ok(());
    }
    let mut reached: Vec<(usize, u64)> = Vec::with_capacity(groups);
    for (group, row) in numbers.chunks_exact(moves).enumerate() {
        let sum: u32 = row.iter().map(|&q| q as u32).sum();
        if sum == 0 {
            continue;
        }
        if sum != ONE {
            return Err((group, sum));
        }
        reached.push((group, row.iter().enumerate().fold(0, |bits, (a, &q)| bits | ((q > 0) as u64) << a)));
    }
    let (c, names) = (reached.len(), name_bytes(groups));
    let start = out.len();
    let name = |out: &mut Vec<u8>, x: usize| out.extend_from_slice(&(x as u16).to_le_bytes()[..names]);
    name(out, c - 1);
    let (kind, len) = which(c, groups);
    match kind {
        Which::All => {}
        Which::Reached => reached.iter().for_each(|&(g, _)| name(out, g)),
        Which::Missing => {
            let mut has = vec![false; groups];
            reached.iter().for_each(|&(g, _)| has[g] = true);
            (0..groups).filter(|&g| !has[g]).for_each(|g| name(out, g));
        }
        Which::Bits => {
            let at = out.len();
            out.resize(at + len, 0);
            reached.iter().for_each(|&(g, _)| out[at + g / 8] |= 1 << (g % 8));
        }
    }
    rows.groups_bytes += (out.len() - start) as u64;
    let at = out.len();
    out.resize(at + (c * moves).div_ceil(8), 0);
    rows.moves_bytes += (out.len() - at) as u64;
    for (i, &(group, played)) in reached.iter().enumerate() {
        for a in (0..moves).filter(|a| played >> a & 1 == 1) {
            let bit = i * moves + a;
            out[at + bit / 8] |= 1 << (bit % 8);
        }
        let mut rest = played;
        while rest & (rest - 1) != 0 {
            let a = rest.trailing_zeros() as usize;
            out.extend_from_slice(&numbers[group * moves + a].to_le_bytes());
            rows.numbers_bytes += 2;
            rest &= rest - 1;
        }
        if played.is_power_of_two() {
            rows.one_move += 1;
        } else {
            rows.mixed += 1;
        }
    }
    rows.never += (groups - c) as u64;
    rows.decisions_reached += 1;
    Ok(())
}

/// Bytes on their way to a file, with the checksum of all so far.
struct Out<W> {
    w: W,
    hash: Xxh64,
    bytes: u64,
}

impl<W: Write> Out<W> {
    fn new(w: W) -> Out<W> {
        Out { w, hash: Xxh64::new(0), bytes: 0 }
    }

    fn put(&mut self, bytes: &[u8]) -> io::Result<()> {
        self.hash.update(bytes);
        self.bytes += bytes.len() as u64;
        self.w.write_all(bytes)
    }

    /// The checksum at the end. Returns it and the size.
    fn end(mut self) -> io::Result<(u64, u64)> {
        let checksum = self.hash.finish();
        self.w.write_all(&checksum.to_le_bytes())?;
        self.w.flush()?;
        Ok((checksum, self.bytes + 8))
    }
}

/// The small form of `old`, written to `w`.
fn write_small(old: Old, layout: &Layout, w: impl Write) -> io::Result<Made> {
    let groups = layout.buckets();
    for d in 0..layout.len() as u32 {
        let (g, n) = (layout.block_buckets(d), layout.block_actions(d));
        // A file cut before the flop has decisions without card groups: nobody ever reached those.
        if !(1..=MOST_MOVES).contains(&n) || g > 1 << 16 {
            return Err(bad(format!(
                "decision {d} has {n} moves and {g} card groups: the small form takes 1 to {MOST_MOVES} moves and up to \
                 65,536 groups"
            )));
        }
    }
    let mut out = Out::new(w);
    out.put(MAGIC)?;
    out.put(&VERSION.to_le_bytes())?;
    out.put(&(old.text.len() as u32).to_le_bytes())?;
    out.put(&old.text)?;
    let (format, old_bytes) = (old.header.format, old.bytes);
    let records = out.bytes;
    let (mut index, mut d) = (vec![0u8; layout.len().div_ceil(TOGETHER) * INDEX_BYTES], 0);
    let mut by_street = [Rows::default(); 4];
    let checksum = old.read(layout, |window, numbers| {
        let from = slot(layout, window.start);
        let pieces: Vec<_> = spans(&window)
            .into_par_iter()
            .map(|span| {
                let (mut bytes, mut ends) = (Vec::new(), Vec::with_capacity(span.len()));
                let mut rows = [Rows::default(); 4];
                for d in span {
                    let here = &numbers[slot(layout, d) - from..slot(layout, d + 1) - from];
                    let (moves, street) = (layout.block_actions(d as u32), layout.block_street(d as u32));
                    encode(here, moves, &mut bytes, &mut rows[street]).map_err(|(group, sum)| {
                        bad(format!(
                            "decision {d}, card group {group}: its numbers add up to {sum}, not to {ONE}. The small form \
                             can't hold that, and nothing is rounded"
                        ))
                    })?;
                    ends.push(bytes.len());
                }
                Ok((bytes, ends, rows))
            })
            .collect::<io::Result<_>>()?;
        for (bytes, ends, rows) in pieces {
            let (piece, mut start) = (out.bytes - records, 0);
            for end in ends {
                let entry = &mut index[d / TOGETHER * INDEX_BYTES..][..INDEX_BYTES];
                let (here, i) = (piece + start as u64, d % TOGETHER);
                if i == 0 {
                    if here >> (8 * PLACE_BYTES) != 0 {
                        return Err(bad("the records are too long for the small form's index"));
                    }
                    entry[..PLACE_BYTES].copy_from_slice(&here.to_le_bytes()[..PLACE_BYTES]);
                }
                let length = u16::try_from(end - start).map_err(|_| {
                    bad(format!("the record of decision {d} takes {} bytes, the small form's index can say 65,535", end - start))
                })?;
                entry[PLACE_BYTES + LENGTH_BYTES * i..][..LENGTH_BYTES].copy_from_slice(&length.to_le_bytes());
                let (moves, street) = (layout.block_actions(d as u32), layout.block_street(d as u32));
                entry[SHAPES + i] = moves as u8 | (street as u8) << MOVES_BITS;
                (start, d) = (end, d + 1);
            }
            out.put(&bytes)?;
            by_street.iter_mut().zip(&rows).for_each(|(all, r)| all.add(r));
        }
        Ok(())
    })?;
    let mut all = Rows::default();
    by_street.iter().for_each(|r| all.add(r));
    let counts = all.counts();
    let len = out.bytes - records;
    debug_assert_eq!(len, all.records());
    out.put(&index)?;
    let [a, b, c, d] = groups;
    let numbers = [
        format as u64, checksum, layout.len() as u64, layout.slots(), len, a, b, c, d,
        counts.reached, counts.one_move, counts.stored,
    ];
    for n in numbers {
        out.put(&n.to_le_bytes())?;
    }
    let (_, new_bytes) = out.end()?;
    Ok(Made { old_bytes, new_bytes, directory_bytes: index.len() as u64, all, by_street })
}

/// Writes a file through `path.tmp` and a rename. If it fails, neither is there.
fn beside<T>(path: &Path, write: impl FnOnce(&mut BufWriter<fs::File>) -> io::Result<T>) -> io::Result<T> {
    let tmp = path.with_extension("tmp");
    let written = (|| {
        let mut w = BufWriter::with_capacity(1 << 20, fs::File::create(&tmp)?);
        let made = write(&mut w)?;
        w.into_inner().map_err(|e| e.into_error())?.sync_all()?;
        fs::rename(&tmp, path)?;
        Ok(made)
    })();
    if written.is_err() {
        let _ = fs::remove_file(&tmp);
    }
    written
}

/// What the ordinary file at `path` holds and how long its small form would be. Writes nothing.
pub fn look(path: &Path) -> io::Result<Made> {
    let old = Old::open(path)?;
    let layout = layout_of(&old.header)?;
    write_small(old, &layout, io::sink())
}

/// Makes the small form of the ordinary file at `path`.
pub fn make(path: &Path, out: &Path) -> io::Result<Made> {
    let old = Old::open(path)?;
    let layout = layout_of(&old.header)?;
    beside(out, |w| write_small(old, &layout, w))
}

/// [`make`] for a file whose header has no spec: `layout` says where its numbers are.
pub fn make_with(path: &Path, out: &Path, layout: &Layout) -> io::Result<Made> {
    let old = Old::open(path)?;
    if layout.slots() != old.header.slots || layout.buckets() != old.header.game.buckets {
        return Err(bad("the layout is another game's"));
    }
    beside(out, |w| write_small(old, layout, w))
}

/// What [`check`] found.
#[derive(Clone, Debug, Default, PartialEq, Eq, Serialize)]
pub struct Checked {
    /// Numbers of the ordinary file asked in the small one, each twice: alone with its row, and with its whole decision.
    pub numbers: u64,
    /// Those with another answer.
    pub different: u64,
    /// The first of them.
    pub first: Option<String>,
    /// Anything else that isn't as it should be.
    pub problems: Vec<String>,
}

impl Checked {
    pub fn is_same(&self) -> bool {
        self.different == 0 && self.problems.is_empty()
    }
}

/// Asks every number of the ordinary file at `old` in the small one at `new`, by the code that the bots play with, and
/// looks whether the small one holds anything more.
pub fn check(old: &Path, new: &Path) -> io::Result<Checked> {
    let old = Old::open(old)?;
    let layout = layout_of(&old.header)?;
    check_old(old, new, &layout)
}

/// [`check`] for files whose header has no spec.
pub fn check_with(old: &Path, new: &Path, layout: &Layout) -> io::Result<Checked> {
    check_old(Old::open(old)?, new, layout)
}

fn check_old(old: Old, new: &Path, layout: &Layout) -> io::Result<Checked> {
    let file = StrategyFile::open(new, Load::Map)?;
    let small = file.probs.small().ok_or_else(|| bad("the second file isn't in the small form"))?;
    let mut found = Checked::default();
    if let Err(e) = small.fits(layout) {
        found.problems.push(e);
        return Ok(found);
    }
    if small.header_bytes() != old.text {
        found.problems.push("the headers differ".into());
    }
    let checksum = old.read(layout, |window, numbers| {
        let from = slot(layout, window.start);
        let pieces: Vec<(u64, Option<String>)> = spans(&window)
            .into_par_iter()
            .map(|span| {
                let (mut different, mut first) = (0, None);
                for d in span {
                    let want = &numbers[slot(layout, d) - from..slot(layout, d + 1) - from];
                    let moves = layout.block_actions(d as u32);
                    file.probs.rows(layout, d as u32, |all| {
                        for (group, want) in want.chunks_exact(moves).enumerate() {
                            file.probs.row(layout, d as u32, group as u64, |alone| {
                                let together = &all[group * moves..(group + 1) * moves];
                                let wrong = (0..moves).filter(|&a| alone[a] != want[a] || together[a] != want[a]).count();
                                if wrong > 0 {
                                    different += wrong as u64;
                                    first.get_or_insert_with(|| {
                                        format!("decision {d}, card group {group}: {want:?}, the small file says {alone:?} and {together:?}")
                                    });
                                }
                            });
                        }
                    });
                }
                (different, first)
            })
            .collect();
        found.numbers += numbers.len() as u64;
        for (different, first) in pieces {
            found.different += different;
            found.first = found.first.take().or(first);
        }
        Ok(())
    })?;
    if small.old_checksum != checksum {
        found.problems.push("the small file was made from another file: its checksum differs".into());
    }
    found.problems.extend(small.nothing_more());
    Ok(found)
}

/// Only the first pages of the small file at `path`: every record of a street before `until` (1: only before the flop, 2: up to
/// the flop, 3: up to the turn) as it is, and none of the others. The three counts of rows stay those of the whole file.
/// Returns the size before and after.
pub fn cut(path: &Path, out: &Path, until: usize) -> io::Result<[u64; 2]> {
    if !(1..=3).contains(&until) {
        return Err(bad("a file is cut before the flop (1), the turn (2) or the river (3)"));
    }
    let (_, small) = Small::open(path, Load::Map)?;
    if small.until < until {
        return Err(bad(format!("only its first {} streets are there", small.until)));
    }
    beside(out, |w| {
        let mut out = Out::new(w);
        out.put(MAGIC)?;
        out.put(&(VERSION + CUT * until as u32).to_le_bytes())?;
        out.put(&small.bytes[12..small.records])?;
        let rows = small.decisions.div_ceil(TOGETHER);
        let (mut there, mut index, mut at) = (vec![0u8; rows.div_ceil(64) * 8], Vec::new(), 0u64);
        for row in 0..rows {
            let first = row * TOGETHER;
            let Some(mut entry) = small.entry(first).copied() else { continue };
            let from = at;
            for d in first..(first + TOGETHER).min(small.decisions) {
                let Some((place, long)) = small.place(d) else { continue };
                if small.shape(d).1 < until {
                    out.put(&small.bytes[small.records + place..][..long])?;
                    at += long as u64;
                } else {
                    entry[PLACE_BYTES + LENGTH_BYTES * (d - first)..][..LENGTH_BYTES].fill(0);
                }
            }
            if at > from {
                entry[..PLACE_BYTES].copy_from_slice(&from.to_le_bytes()[..PLACE_BYTES]);
                there[row / 8] |= 1 << (row % 8);
                index.extend_from_slice(&entry);
            }
        }
        out.put(&there)?;
        out.put(&index)?;
        let mut numbers = small.bytes[small.bytes.len() - TAIL..small.bytes.len() - 8].to_vec();
        numbers[32..40].copy_from_slice(&at.to_le_bytes());
        out.put(&numbers)?;
        Ok([small.bytes.len() as u64, out.end()?.1])
    })
}

/// The ordinary file again, from the small one at `path`, byte for byte: its checksum must be the one it had. Returns
/// its size.
pub fn undo(path: &Path, out: &Path) -> io::Result<u64> {
    let (_, small) = Small::open(path, Load::Map)?;
    if small.until < 4 {
        return Err(bad("it holds only its first pages, so the whole file can't be made from it"));
    }
    beside(out, |w| {
        let mut out = Out::new(w);
        out.put(file::MAGIC)?;
        out.put(&small.old_format.to_le_bytes())?;
        out.put(&(small.header_bytes().len() as u32).to_le_bytes())?;
        out.put(small.header_bytes())?;
        small.expand(|bytes| out.put(bytes))?;
        let (checksum, bytes) = out.end()?;
        if checksum != small.old_checksum {
            return Err(bad("the file made again doesn't have the old one's checksum: it isn't written"));
        }
        Ok(bytes)
    })
}

impl Small {
    /// The ordinary file's header as it stood there.
    fn header_bytes(&self) -> &[u8] {
        &self.bytes[16..self.records]
    }

    fn numbers_at(&self, decision: usize) -> (usize, usize) {
        let (moves, street) = self.shape(decision);
        (self.groups[street] as usize, moves)
    }

    /// The ordinary file's numbers as its bytes, from front to back, a window at a time.
    pub fn expand(&self, mut use_it: impl FnMut(&[u8]) -> io::Result<()>) -> io::Result<()> {
        if self.until < 4 {
            return Err(bad("only the first pages of this strategy file are here"));
        }
        let (mut first, mut written) = (0, 0);
        while first < self.decisions {
            let (mut end, mut size) = (first, 0);
            while end < self.decisions && (size < WINDOW || end == first) {
                size += (end..(end + SPAN).min(self.decisions)).map(|d| self.numbers_at(d)).map(|(g, n)| g * n).sum::<usize>();
                end = (end + SPAN).min(self.decisions);
            }
            let pieces: Vec<Vec<u8>> = spans(&(first..end))
                .into_par_iter()
                .map(|span| {
                    let (mut bytes, mut row) = (Vec::new(), Vec::new());
                    for d in span {
                        let (groups, moves) = self.numbers_at(d);
                        row.resize(groups * moves, 0);
                        self.rows_of(d, groups, moves, &mut row);
                        bytes.extend(row.iter().flat_map(|q| q.to_le_bytes()));
                    }
                    bytes
                })
                .collect();
            for piece in pieces {
                written += piece.len() as u64;
                use_it(&piece)?;
            }
            first = end;
        }
        if written != 2 * self.slots {
            return Err(bad("the small strategy file's shapes don't fit its numbers"));
        }
        Ok(())
    }

    /// What the file holds beside the answers, which should be nothing: every record begins where the one before
    /// ended, the last one ends with the records, and no spare bit is set. Says what isn't so.
    fn nothing_more(&self) -> Vec<String> {
        let mut problems = Vec::new();
        let (mut at, mut counts) = (0, Counts::default());
        for d in 0..self.decisions {
            if d % TOGETHER == 0 {
                let mut first = [0u8; 8];
                first[..PLACE_BYTES].copy_from_slice(&self.entry(d).expect("a whole file")[..PLACE_BYTES]);
                if u64::from_le_bytes(first) != at as u64 {
                    problems.push(format!("the index at decision {d} doesn't follow the records"));
                }
            }
            let Some((place, long)) = self.place(d) else { continue };
            let (groups, moves) = self.numbers_at(d);
            let r = self.record(d, groups, moves).expect("it has a place");
            if place != at || r.len() != long || !r.is_tidy() {
                problems.push(format!("the record of decision {d} isn't as it should be"));
            }
            at = place + r.len();
            counts.reached += r.c as u64;
            counts.one_move += (0..r.c).filter(|&i| r.moves_of(i).is_power_of_two()).count() as u64;
            counts.stored += (r.len() - r.numbers) as u64 / 2;
            if problems.len() > 9 {
                return problems;
            }
        }
        if at != self.index - self.records {
            problems.push("there is something after the last record".into());
        }
        if counts != self.counts {
            problems.push(format!("it counts {counts:?} and says {:?}", self.counts));
        }
        let (last, used) = (self.entry(self.decisions - 1).expect("a whole file"), (self.decisions - 1) % TOGETHER + 1);
        let spare = [&last[PLACE_BYTES + LENGTH_BYTES * used..SHAPES], &last[SHAPES + used..]];
        if spare.iter().any(|bytes| bytes.iter().any(|&b| b != 0)) {
            problems.push("the index has more decisions than the game".into());
        }
        problems
    }
}
