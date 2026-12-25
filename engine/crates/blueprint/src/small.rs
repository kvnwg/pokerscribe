//! A strategy file in a small form: the same numbers, one by one, in a fraction of the room.
//!
//! In the plain form ([`crate::file`]) every row, a decision with one card group, takes the same room. But training
//! never reaches most rows (their numbers are all 0), and many others always play one move. Here each decision keeps
//! only which card groups were reached, which moves they play, and the numbers of the rows that mix. Nothing is
//! rounded: a row's numbers add up to 65,535, so its last one is left out and worked out again.
//!
//! [`StrategyFile::open`] sees from the first bytes which form a file has, so every program takes both under the same
//! name. `docs/research/runs/small_own_file/README.md` has the sizes, the proofs and the speed.
//!
//! **The file.** Numbers are little endian. "Block" is as in [`Layout`]: a decision, or a storage group.
//!
//! | Bytes | What |
//! | --- | --- |
//! | 8 | The text `PSSMALL` and a newline |
//! | 4 | Version of this form: 1 |
//! | 4 | Length `H` of the header |
//! | `H` | The header, byte for byte as in the plain file |
//! | `R` | The records, one after another in the order of the blocks |
//! | 56 for every 16 blocks | The index: where the first one's record starts (8 bytes), each record's length (2 each), each block's street and number of moves (1 each: `street x 64 + moves`) |
//! | 8, 8, 8 | How many blocks, `R`, and the plain file's own checksum |
//! | 8 | XXH64 (seed 0) of every byte before it |
//!
//! **A record** is empty if no card group was reached. Else:
//!
//! 1. A byte, how it says which groups were reached: 1 all of them, 2 a bit for every group, 3 a list (how many, then
//!    a byte each). 0: the record isn't in this form at all, it is the block's plain numbers. That is for a row that
//!    adds up to something else than 65,535 or 0, which no training writes.
//! 2. That list or those bits.
//! 3. For each reached group, a bit for every move: whether its number is more than 0.
//! 4. For each reached group in turn, those numbers, two bytes each, all but the last.
//!
//! Where a group's numbers start needs no list: it is the count of the bits before its own, less one for each group.

use std::fs;
use std::io::{self, BufReader, BufWriter, Read, Seek, SeekFrom, Write};
use std::ops::Range;
use std::path::Path;

use abstraction::xxh64::Xxh64;
use memmap2::{Advice, Mmap};
use rayon::prelude::*;
use serde::Serialize;

use crate::file::{same_file, Header, Layout, StrategyFile, ONE};
use crate::probs::{map_file, open_uncached, Load};

pub const MAGIC: &[u8; 8] = b"PSSMALL\n";
const VERSION: u32 = 1;
/// Blocks in one entry of the index, and how long an entry is.
const TOGETHER: usize = 16;
const ENTRY: usize = 8 + 3 * TOGETHER;
/// The three numbers after the index, and the checksum.
const TAIL: usize = 32;
/// The most moves a block may have.
pub(crate) const MOST_MOVES: usize = 63;
/// Blocks that one thread makes or reads in one go.
const SPAN: usize = 4096;
/// Spans in memory at once.
const SPANS: usize = 32;

const PLAIN: u8 = 0;
const ALL: u8 = 1;
const BITS: u8 = 2;
const LIST: u8 = 3;

fn bad(m: impl Into<String>) -> io::Error {
    io::Error::new(io::ErrorKind::InvalidData, m.into())
}

/// How many of the first `n` bits of `bytes` are set.
#[inline]
fn ones(bytes: &[u8], n: usize) -> usize {
    let (whole, rest) = (n / 8, n % 8);
    let mut words = bytes[..whole].chunks_exact(8);
    let mut count: u32 = words.by_ref().map(|w| u64::from_le_bytes(w.try_into().unwrap()).count_ones()).sum();
    count += words.remainder().iter().map(|b| b.count_ones()).sum::<u32>();
    if rest > 0 {
        count += (bytes[whole] & ((1 << rest) - 1)).count_ones();
    }
    count as usize
}

#[inline]
fn u16_at(bytes: &[u8], i: usize) -> u16 {
    u16::from_le_bytes([bytes[2 * i], bytes[2 * i + 1]])
}

fn u64_at(bytes: &[u8]) -> u64 {
    u64::from_le_bytes(bytes[..8].try_into().unwrap())
}

/// What a block's rows look like, and where its room goes.
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq, Serialize)]
pub struct Count {
    pub blocks: u64,
    /// Blocks without a single reached row.
    pub blocks_never_reached: u64,
    /// Blocks kept as plain numbers.
    pub blocks_plain: u64,
    pub rows: u64,
    pub rows_never_reached: u64,
    pub rows_one_move: u64,
    pub rows_mixed: u64,
    /// The bytes that say which card groups were reached, which moves they play, and the numbers.
    pub bytes_which: u64,
    pub bytes_moves: u64,
    pub bytes_numbers: u64,
}

impl Count {
    fn add(&mut self, x: &Count) {
        self.blocks += x.blocks;
        self.blocks_never_reached += x.blocks_never_reached;
        self.blocks_plain += x.blocks_plain;
        self.rows += x.rows;
        self.rows_never_reached += x.rows_never_reached;
        self.rows_one_move += x.rows_one_move;
        self.rows_mixed += x.rows_mixed;
        self.bytes_which += x.bytes_which;
        self.bytes_moves += x.bytes_moves;
        self.bytes_numbers += x.bytes_numbers;
    }
}

/// Appends the record of a block with these numbers, `moves` for every card group.
fn write_record(numbers: &[u16], moves: usize, out: &mut Vec<u8>, count: &mut Count) {
    let groups = numbers.len() / moves;
    let sum = |row: &[u16]| row.iter().map(|&q| q as u32).sum::<u32>();
    let reached: Vec<usize> = (0..groups).filter(|&g| sum(&numbers[g * moves..][..moves]) > 0).collect();
    count.blocks += 1;
    count.rows += groups as u64;
    count.rows_never_reached += (groups - reached.len()) as u64;
    if reached.is_empty() {
        count.blocks_never_reached += 1;
        return;
    }
    let row = |g: usize| &numbers[g * moves..][..moves];
    let one = reached.iter().filter(|&&g| row(g).iter().filter(|&&q| q > 0).count() == 1).count();
    count.rows_one_move += one as u64;
    count.rows_mixed += (reached.len() - one) as u64;
    if reached.iter().any(|&g| sum(row(g)) != ONE) {
        out.push(PLAIN);
        out.extend(numbers.iter().flat_map(|q| q.to_le_bytes()));
        count.blocks_plain += 1;
        count.bytes_numbers += 1 + 2 * numbers.len() as u64;
        return;
    }
    let start = out.len();
    if reached.len() == groups {
        out.push(ALL);
    } else if groups <= 256 && 1 + reached.len() < groups.div_ceil(8) {
        out.extend([LIST, reached.len() as u8]);
        out.extend(reached.iter().map(|&g| g as u8));
    } else {
        out.push(BITS);
        let at = out.len();
        out.resize(at + groups.div_ceil(8), 0);
        reached.iter().for_each(|g| out[at + g / 8] |= 1 << (g % 8));
    }
    let which = out.len();
    out.resize(which + (reached.len() * moves).div_ceil(8), 0);
    for (i, &g) in reached.iter().enumerate() {
        for (m, _) in row(g).iter().enumerate().filter(|(_, &q)| q > 0) {
            let bit = i * moves + m;
            out[which + bit / 8] |= 1 << (bit % 8);
        }
    }
    let first = out.len();
    for &g in &reached {
        let last = row(g).iter().rposition(|&q| q > 0).expect("a reached row");
        out.extend(row(g)[..last].iter().filter(|&&q| q > 0).flat_map(|q| q.to_le_bytes()));
    }
    count.bytes_which += (which - start) as u64;
    count.bytes_moves += (first - which) as u64;
    count.bytes_numbers += (out.len() - first) as u64;
}

/// A record that isn't empty, taken apart.
enum Record<'a> {
    Plain(&'a [u8]),
    Rows {
        /// How many groups were reached.
        reached: usize,
        how: u8,
        which: &'a [u8],
        /// The bits of the moves, and the numbers after them.
        rest: &'a [u8],
    },
}

impl<'a> Record<'a> {
    #[inline]
    fn of(bytes: &'a [u8], groups: usize) -> Record<'a> {
        let (how, rest) = (bytes[0], &bytes[1..]);
        let (reached, which, rest) = match how {
            ALL => (groups, &rest[..0], rest),
            BITS => {
                let (which, rest) = rest.split_at(groups.div_ceil(8));
                (ones(which, groups), which, rest)
            }
            LIST => {
                let (which, rest) = rest[1..].split_at(rest[0] as usize);
                (which.len(), which, rest)
            }
            PLAIN => return Record::Plain(rest),
            _ => panic!("a record of kind {how} in a small strategy file"),
        };
        Record::Rows { reached, how, which, rest }
    }

    /// The numbers of card group `group` into `out`, which has a place for every move and holds zeros.
    #[inline]
    fn row(&self, group: usize, out: &mut [u16]) {
        let moves = out.len();
        let (reached, how, which, rest) = match *self {
            Record::Plain(numbers) => {
                out.iter_mut().enumerate().for_each(|(m, o)| *o = u16_at(numbers, group * moves + m));
                return;
            }
            Record::Rows { reached, how, which, rest } => (reached, how, which, rest),
        };
        let place = match how {
            ALL => Some(group),
            BITS => (which[group / 8] >> (group % 8) & 1 == 1).then(|| ones(which, group)),
            _ => which.iter().position(|&g| g as usize == group),
        };
        let Some(i) = place else { return };
        let (bits, numbers) = rest.split_at((reached * moves).div_ceil(8));
        let first = i * moves;
        let mut at = ones(bits, first) - i;
        let (mut left, mut last) = (ONE as u16, None);
        for m in (0..moves).filter(|m| bits[(first + m) / 8] >> ((first + m) % 8) & 1 == 1) {
            // so the one before wasn't the last, and its number is in the file
            if let Some(before) = last.replace(m) {
                out[before] = u16_at(numbers, at);
                left = left.wrapping_sub(out[before]);
                at += 1;
            }
        }
        out[last.expect("a reached row plays a move")] = left;
    }

    /// How long the record should be, by what it says.
    fn bytes(&self, groups: usize, moves: usize) -> usize {
        match *self {
            Record::Plain(_) => 1 + 2 * groups * moves,
            Record::Rows { reached, how, which, rest } => {
                let bits = reached * moves;
                let numbers = ones(&rest[..bits.div_ceil(8)], bits) - reached;
                1 + (how == LIST) as usize + which.len() + bits.div_ceil(8) + 2 * numbers
            }
        }
    }
}

enum Bytes {
    Memory(Vec<u8>),
    Mapped(Mmap),
}

impl std::ops::Deref for Bytes {
    type Target = [u8];
    #[inline]
    fn deref(&self) -> &[u8] {
        match self {
            Bytes::Memory(v) => v,
            Bytes::Mapped(m) => m,
        }
    }
}

/// A small strategy file, open.
pub struct Small {
    bytes: Bytes,
    pub header: Header,
    /// Where the records and the index start in the file.
    records: usize,
    index: usize,
    blocks: usize,
    /// The plain file's checksum.
    plain: u64,
}

/// The first bytes of a file: the marker, and where its header is.
struct Start([u8; 16]);

impl Start {
    fn header(&self) -> Range<usize> {
        16..16 + u32::from_le_bytes(self.0[12..].try_into().unwrap()) as usize
    }
}

/// Whether the file at `path` has the small form.
pub fn is_small(path: &Path) -> io::Result<bool> {
    let mut start = [0u8; 8];
    let mut f = fs::File::open(path)?;
    Ok(f.read_exact(&mut start).is_ok() && &start == MAGIC)
}

fn parse_header(bytes: &[u8]) -> io::Result<Header> {
    let header: Header = serde_json::from_slice(bytes).map_err(|e| bad(e.to_string()))?;
    header.check_format().map_err(bad)?;
    Ok(header)
}

/// A small file's header alone, unchecked otherwise.
pub(crate) fn read_header(f: &mut fs::File) -> io::Result<Header> {
    let mut start = Start([0; 16]);
    f.read_exact(&mut start.0)?;
    known_version(&start.0)?;
    let mut header = vec![0; start.header().len()];
    f.read_exact(&mut header)?;
    parse_header(&header)
}

fn known_version(start: &[u8]) -> io::Result<()> {
    let version = u32::from_le_bytes(start[8..12].try_into().unwrap());
    if version != VERSION {
        return Err(bad(format!("a small strategy file of version {version}, this code reads {VERSION}")));
    }
    Ok(())
}

impl Small {
    /// Opens a small file, read into memory or memory-mapped, and checks it whole, as a plain one is.
    pub fn open(path: &Path, load: Load) -> io::Result<Small> {
        let damaged = || bad("the strategy file's checksum doesn't match: it is damaged");
        let bytes = match load {
            Load::Read => {
                let bytes = fs::read(path)?;
                let body = bytes.len().checked_sub(8).ok_or_else(damaged)?;
                let mut hash = Xxh64::new(0);
                hash.update(&bytes[..body]);
                if hash.finish() != u64_at(&bytes[body..]) {
                    return Err(damaged());
                }
                Bytes::Memory(bytes)
            }
            Load::Map => {
                let checked = open_uncached(path)?;
                let len = checked.metadata()?.len();
                let mut hash = Xxh64::new(0);
                let mut buf = vec![0u8; 1 << 20];
                let mut left = len.checked_sub(8).ok_or_else(damaged)?;
                while left > 0 {
                    let k = left.min(buf.len() as u64) as usize;
                    (&checked).read_exact(&mut buf[..k])?;
                    hash.update(&buf[..k]);
                    left -= k as u64;
                }
                let mut sum = [0u8; 8];
                (&checked).read_exact(&mut sum)?;
                if hash.finish() != u64::from_le_bytes(sum) {
                    return Err(damaged());
                }
                let file = fs::File::open(path)?;
                same_file(&checked, &file)?;
                let map = map_file(&file, Advice::Random)?;
                if map.len() as u64 != len {
                    return Err(bad("the strategy file changed while it was checked"));
                }
                Bytes::Mapped(map)
            }
        };
        Small::of(bytes)
    }

    fn of(bytes: Bytes) -> io::Result<Small> {
        if bytes.len() < 16 + TAIL || &bytes[..8] != MAGIC {
            return Err(bad("not a small strategy file"));
        }
        known_version(&bytes)?;
        let head = Start(bytes[..16].try_into().unwrap()).header();
        let tail = &bytes[bytes.len() - TAIL..];
        let [blocks, long, plain] = [0, 8, 16].map(|i| u64_at(&tail[i..]));
        let index = head.end as u64 + long;
        if index + blocks.div_ceil(TOGETHER as u64) * ENTRY as u64 + TAIL as u64 != bytes.len() as u64 {
            return Err(bad("the small strategy file's parts don't add up"));
        }
        let header = parse_header(&bytes[head.clone()])?;
        Ok(Small { header, records: head.end, index: index as usize, blocks: blocks as usize, plain, bytes })
    }

    pub fn is_mapped(&self) -> bool {
        matches!(self.bytes, Bytes::Mapped(_))
    }

    /// The bytes of the file.
    pub fn file_bytes(&self) -> usize {
        self.bytes.len()
    }

    pub fn blocks(&self) -> usize {
        self.blocks
    }

    /// A block's record, its card groups and its moves.
    #[inline]
    fn block(&self, block: usize) -> (&[u8], usize, usize) {
        assert!(block < self.blocks, "block {block} of {}", self.blocks);
        let entry = &self.bytes[self.index + block / TOGETHER * ENTRY..][..ENTRY];
        let (start, i) = (u64_at(entry) as usize, block % TOGETHER);
        let lengths = &entry[8..8 + 2 * TOGETHER];
        let before: usize = (0..i).map(|j| u16_at(lengths, j) as usize).sum();
        let shape = entry[8 + 2 * TOGETHER + i] as usize;
        let record = &self.bytes[self.records + start + before..][..u16_at(lengths, i) as usize];
        (record, self.header.game.buckets[shape >> 6] as usize, shape & MOST_MOVES)
    }

    /// Calls `f` with the numbers of `block` for card group `bucket`, as the plain file has them.
    #[inline]
    pub fn set<R>(&self, block: u32, bucket: u64, f: impl FnOnce(&[u16]) -> R) -> R {
        let (record, groups, moves) = self.block(block as usize);
        assert!((bucket as usize) < groups, "card group {bucket} of {groups}");
        let mut out = [0u16; MOST_MOVES + 1];
        if !record.is_empty() {
            Record::of(record, groups).row(bucket as usize, &mut out[..moves]);
        }
        f(&out[..moves])
    }

    /// Whether every block has the street and the moves of `layout`.
    pub(crate) fn check_shape(&self, layout: &Layout) -> Result<(), String> {
        if self.blocks != layout.len() {
            return Err(format!("{} decisions in the small strategy file, {} in the game", self.blocks, layout.len()));
        }
        let index = &self.bytes[self.index..][..self.blocks.div_ceil(TOGETHER) * ENTRY];
        let wrong = index.par_chunks_exact(ENTRY).enumerate().any(|(e, entry)| {
            let here = e * TOGETHER..((e + 1) * TOGETHER).min(self.blocks);
            here.zip(&entry[8 + 2 * TOGETHER..]).any(|(b, &s)| shape(layout, b as u32) != Ok(s))
        });
        if wrong { Err("the small strategy file's decisions aren't the game's".into()) } else { Ok(()) }
    }

    /// Hands `take` every number in the plain file's order, a stretch at a time, each asked as a bot asks it.
    pub fn each(&self, mut take: impl FnMut(&[u16]) -> io::Result<()>) -> io::Result<()> {
        let spans: Vec<usize> = (0..self.blocks.div_ceil(SPAN)).collect();
        for some in spans.chunks(SPANS) {
            let numbers = |&s: &usize| {
                let mut out = Vec::new();
                for block in s * SPAN..((s + 1) * SPAN).min(self.blocks) {
                    let (_, groups, _) = self.block(block);
                    (0..groups as u64).for_each(|g| self.set(block as u32, g, |row| out.extend_from_slice(row)));
                }
                out
            };
            let parts: Vec<Vec<u16>> = some.par_iter().map(numbers).collect();
            parts.iter().try_for_each(|p| take(p))?;
        }
        Ok(())
    }

    /// The plain file's bytes before its checksum, hashed after `change` had its way with the header.
    fn hash_plain(&self, header: &[u8]) -> u64 {
        let mut hash = Xxh64::new(0);
        hash.update(crate::file::MAGIC);
        hash.update(&self.header.format.to_le_bytes());
        hash.update(header);
        let mut bytes = Vec::new();
        self.each(|numbers| {
            bytes.clear();
            bytes.extend(numbers.iter().flat_map(|q| q.to_le_bytes()));
            hash.update(&bytes);
            Ok(())
        })
        .expect("hashing doesn't fail");
        hash.finish()
    }

    /// Whether the file, written out in the plain form, has the checksum of the plain file it was made from.
    pub fn is_the_plain_file(&self) -> bool {
        // the header's length and the header, as they stand in both forms
        self.hash_plain(&self.bytes[12..self.records]) == self.plain
    }

    /// [`StrategyFile::fingerprint`] of the plain file.
    pub(crate) fn fingerprint(&self) -> u64 {
        let header = Header { train_seconds: 0.0, ..self.header.clone() };
        self.hash_plain(&serde_json::to_vec(&header).expect("a header is always valid JSON"))
    }

    /// The strategy in the plain form.
    pub fn plain(&self) -> StrategyFile {
        let mut probs = Vec::with_capacity(self.header.slots as usize);
        self.each(|numbers| {
            probs.extend_from_slice(numbers);
            Ok(())
        })
        .expect("copying doesn't fail");
        StrategyFile { header: self.header.clone(), probs }
    }

    /// Whether the records are as long as what they say, and fill their part of the file without a gap.
    fn nothing_more(&self) -> bool {
        let long: Option<usize> = (0..self.blocks)
            .into_par_iter()
            .map(|b| {
                let (record, groups, moves) = self.block(b);
                let right = record.is_empty() || Record::of(record, groups).bytes(groups, moves) == record.len();
                right.then_some(record.len())
            })
            .sum();
        let entries = self.bytes[self.index..].chunks_exact(ENTRY).take(self.blocks.div_ceil(TOGETHER));
        let mut end = 0;
        for entry in entries {
            if u64_at(entry) != end {
                return false;
            }
            end += (0..TOGETHER).map(|i| u16_at(&entry[8..], i) as u64).sum::<u64>();
        }
        long == Some(self.index - self.records) && end as usize == self.index - self.records
    }
}

/// A block's byte in the index.
fn shape(layout: &Layout, block: u32) -> Result<u8, String> {
    let moves = layout.block_actions(block);
    if !(1..=MOST_MOVES).contains(&moves) {
        return Err(format!("a decision with {moves} moves: the small form takes 1 to {MOST_MOVES}"));
    }
    Ok((layout.block_street(block) << 6 | moves) as u8)
}

/// What [`make`] or [`look`] found.
#[derive(Clone, Debug, Serialize)]
pub struct Made {
    pub plain_bytes: u64,
    /// The size of the small file, whether it was written or not.
    pub small_bytes: u64,
    pub bytes_index: u64,
    #[serde(flatten)]
    pub count: Count,
}

/// Makes the small form of the plain table file `from` at `to`. It reads the file once, a stretch at a time.
pub fn make(from: &Path, to: &Path) -> io::Result<Made> {
    let layout = plain_layout(from)?;
    make_with(from, &layout, to)
}

/// What [`make`] would make, without writing it.
pub fn look(from: &Path) -> io::Result<Made> {
    convert(from, &plain_layout(from)?, &mut io::sink())
}

fn plain_layout(from: &Path) -> io::Result<Layout> {
    if is_small(from)? {
        return Err(bad(format!("{} is small already", from.display())));
    }
    crate::before_flop::layout_of_whole(&StrategyFile::read_header(from)?)
}

/// [`make`] for a file whose layout is known. It is written under another name first.
pub fn make_with(from: &Path, layout: &Layout, to: &Path) -> io::Result<Made> {
    let tmp = to.with_extension("tmp");
    let made = (|| {
        let mut w = BufWriter::with_capacity(1 << 20, fs::File::create(&tmp)?);
        let made = convert(from, layout, &mut w)?;
        w.into_inner().map_err(|e| e.into_error())?.sync_all()?;
        fs::rename(&tmp, to)?;
        Ok(made)
    })();
    if made.is_err() {
        let _ = fs::remove_file(&tmp);
    }
    made
}

/// Everything after the plain file's marker and format: a reader that hashes what it gives.
struct Plain {
    input: BufReader<fs::File>,
    hash: Xxh64,
}

impl Plain {
    fn take(&mut self, n: usize) -> io::Result<Vec<u8>> {
        let mut out = vec![0; n];
        self.input.read_exact(&mut out)?;
        self.hash.update(&out);
        Ok(out)
    }

    /// The plain file at `path`, read up to its numbers, with its first 16 bytes and its header.
    fn open(path: &Path, layout: &Layout) -> io::Result<(Plain, Vec<u8>, Vec<u8>)> {
        let header = StrategyFile::read_header(path)?;
        let f = fs::File::open(path)?;
        let len = f.metadata()?.len();
        let mut plain = Plain { input: BufReader::with_capacity(1 << 20, f), hash: Xxh64::new(0) };
        let start = plain.take(16)?;
        let words = plain.take(u32::from_le_bytes(start[12..].try_into().unwrap()) as usize)?;
        if &start[..8] != crate::file::MAGIC || header.slots != layout.slots() || len != 24 + words.len() as u64 + 2 * header.slots {
            return Err(bad("the strategy file isn't as long as its header says"));
        }
        Ok((plain, start, words))
    }

    /// The file's checksum, once all of it was taken. An error if it doesn't match.
    fn finish(mut self) -> io::Result<u64> {
        let sum = self.hash.finish();
        let mut tail = [0; 8];
        self.input.read_exact(&mut tail)?;
        if sum != u64::from_le_bytes(tail) {
            return Err(bad("the strategy file's checksum doesn't match: it is damaged"));
        }
        Ok(sum)
    }
}

fn convert(from: &Path, layout: &Layout, to: &mut dyn Write) -> io::Result<Made> {
    let (mut input, _, words) = Plain::open(from, layout)?;
    let mut hash = Xxh64::new(0);
    let mut written = 0;
    let mut put = |bytes: &[u8]| {
        hash.update(bytes);
        written += bytes.len() as u64;
        to.write_all(bytes)
    };
    put(MAGIC)?;
    put(&VERSION.to_le_bytes())?;
    put(&(words.len() as u32).to_le_bytes())?;
    put(&words)?;
    let blocks = layout.len();
    let slot = |block: usize| if block < blocks { layout.block_start(block as u32, 0) } else { layout.slots() as usize };
    let mut index = Vec::with_capacity(blocks.div_ceil(TOGETHER) * ENTRY);
    let (mut count, mut long) = (Count::default(), 0u64);
    let spans: Vec<usize> = (0..blocks.div_ceil(SPAN)).collect();
    for some in spans.chunks(SPANS) {
        let first = slot(some[0] * SPAN);
        let numbers = input.take(2 * (slot((some[some.len() - 1] + 1) * SPAN) - first))?;
        let span = |&s: &usize| -> Result<_, String> {
            let (mut out, mut shapes, mut count, mut row) = (Vec::new(), Vec::with_capacity(SPAN), Count::default(), Vec::new());
            for block in s * SPAN..((s + 1) * SPAN).min(blocks) {
                let bytes = &numbers[2 * (slot(block) - first)..2 * (slot(block + 1) - first)];
                row.clear();
                row.extend(bytes.chunks_exact(2).map(|c| u16::from_le_bytes([c[0], c[1]])));
                let before = out.len();
                write_record(&row, layout.block_actions(block as u32), &mut out, &mut count);
                let length = u16::try_from(out.len() - before)
                    .map_err(|_| format!("decision {block} takes {} bytes, more than the small form can say", out.len() - before))?;
                shapes.push((length, shape(layout, block as u32)?));
            }
            Ok((out, shapes, count))
        };
        // SPAN is a whole number of index entries, so each span fills its own
        for part in some.par_iter().map(span).collect::<Vec<_>>() {
            let (out, shapes, c) = part.map_err(bad)?;
            put(&out)?;
            count.add(&c);
            for some in shapes.chunks(TOGETHER) {
                index.extend(long.to_le_bytes());
                let all = |i: usize| some.get(i).copied().unwrap_or_default();
                index.extend((0..TOGETHER).flat_map(|i| all(i).0.to_le_bytes()));
                index.extend((0..TOGETHER).map(|i| all(i).1));
                long += some.iter().map(|x| x.0 as u64).sum::<u64>();
            }
        }
    }
    let plain = input.finish()?;
    put(&index)?;
    [blocks as u64, long, plain].iter().try_for_each(|x| put(&x.to_le_bytes()))?;
    let (sum, small_bytes) = (hash.finish(), written + 8);
    to.write_all(&sum.to_le_bytes())?;
    let plain_bytes = 24 + words.len() as u64 + 2 * layout.slots();
    Ok(Made { plain_bytes, small_bytes, bytes_index: index.len() as u64, count })
}

/// What [`check`] found.
#[derive(Clone, Debug, PartialEq, Eq, Serialize)]
pub struct Checked {
    /// Numbers of the plain file that were asked in the small one, and how many came out otherwise.
    pub numbers: u64,
    pub different: u64,
    /// The headers are the same, byte for byte.
    pub same_header: bool,
    /// The small file, written out in the plain form, has the plain file's checksum.
    pub same_checksum: bool,
    /// Nothing is in the small file beside the records and what they say.
    pub nothing_more: bool,
}

impl Checked {
    pub fn is_the_same(&self) -> bool {
        self.different == 0 && self.same_header && self.same_checksum && self.nothing_more
    }
}

/// Asks every number of the plain file `from` in the small file `to`, by the code that plays.
pub fn check(from: &Path, to: &Path) -> io::Result<Checked> {
    let small = Small::open(to, Load::Map)?;
    let mut f = BufReader::with_capacity(1 << 20, fs::File::open(from)?);
    let mut head = vec![0; small.records];
    f.read_exact(&mut head)?;
    let same_header = &head[..8] == crate::file::MAGIC
        && head[8..12] == small.header.format.to_le_bytes()
        && head[12..] == small.bytes[12..small.records];
    if !same_header {
        return Err(bad("the two files have other headers"));
    }
    let (mut numbers, mut different) = (0, 0);
    let mut plain = Vec::new();
    small.each(|ours| {
        plain.resize(2 * ours.len(), 0);
        f.read_exact(&mut plain)?;
        numbers += ours.len() as u64;
        different += ours.iter().zip(plain.chunks_exact(2)).filter(|(a, b)| a.to_le_bytes() != **b).count() as u64;
        Ok(())
    })?;
    // all that is left of the plain file is its checksum
    let at = f.stream_position()?;
    if at + 8 != f.seek(SeekFrom::End(0))? {
        return Err(bad("the plain file holds more numbers than the small one"));
    }
    f.seek(SeekFrom::Start(at))?;
    let mut sum = [0; 8];
    f.read_exact(&mut sum)?;
    let same_checksum = u64::from_le_bytes(sum) == small.plain && small.is_the_plain_file();
    Ok(Checked { numbers, different, same_header, same_checksum, nothing_more: small.nothing_more() })
}

#[cfg(test)]
mod tests {
    use super::*;

    /// Every row of a record against the numbers it was made from.
    fn there_and_back(numbers: &[u16], moves: usize) -> Vec<u8> {
        let (mut out, mut count) = (vec![], Count::default());
        write_record(numbers, moves, &mut out, &mut count);
        let groups = numbers.len() / moves;
        for g in 0..groups {
            let mut row = vec![0; moves];
            if !out.is_empty() {
                Record::of(&out, groups).row(g, &mut row);
            }
            assert_eq!(row, &numbers[g * moves..][..moves], "group {g} of {groups}, {moves} moves");
        }
        if !out.is_empty() {
            assert_eq!(Record::of(&out, groups).bytes(groups, moves), out.len());
        }
        assert_eq!(count.rows, count.rows_never_reached + count.rows_one_move + count.rows_mixed);
        assert_eq!(out.len() as u64, count.bytes_which + count.bytes_moves + count.bytes_numbers);
        out
    }

    /// Dice of our own: a row that is never reached, plays one move or mixes some of them.
    fn row(dice: &mut u64, moves: usize, reached: u64, out: &mut Vec<u16>) {
        let mut roll = |n: u64| {
            *dice = dice.wrapping_mul(6364136223846793005).wrapping_add(1442695040888963407);
            (*dice >> 33) % n
        };
        let start = out.len();
        out.resize(start + moves, 0);
        if roll(100) >= reached {
            return;
        }
        let weights: Vec<f64> = (0..moves).map(|_| if roll(3) == 0 { roll(1000) as f64 } else { 0.0 }).collect();
        crate::file::quantize(&weights, &mut out[start..]);
    }

    #[test]
    fn records_come_back_the_same() {
        let mut dice = 7;
        for (groups, moves) in [(1, 1), (10, 2), (169, 5), (200, 3), (200, 9), (256, 4), (300, 7), (200, 63)] {
            for reached in [0, 2, 50, 100] {
                for _ in 0..20 {
                    let mut numbers = vec![];
                    (0..groups).for_each(|_| row(&mut dice, moves, reached, &mut numbers));
                    there_and_back(&numbers, moves);
                }
            }
        }
    }

    #[test]
    fn every_kind_of_record_is_used() {
        let one = |m: usize| (0..3).map(|i| if i == m { ONE as u16 } else { 0 }).collect::<Vec<_>>();
        let none = vec![0u16; 3];
        let table = |rows: &[(usize, Vec<u16>)], groups: usize| {
            (0..groups).flat_map(|g| rows.iter().find(|r| r.0 == g).map_or(none.clone(), |r| r.1.clone())).collect::<Vec<_>>()
        };
        assert!(there_and_back(&table(&[], 200), 3).is_empty());
        assert_eq!(there_and_back(&table(&[(199, one(2)), (0, vec![1, 0, 65534])], 200), 3)[0], LIST);
        let many: Vec<_> = (0..200).step_by(3).map(|g| (g, one(g % 3))).collect();
        assert_eq!(there_and_back(&table(&many, 200), 3)[0], BITS);
        let all: Vec<_> = (0..200).map(|g| (g, vec![5, 60000, 5530])).collect();
        assert_eq!(there_and_back(&table(&all, 200), 3)[0], ALL);
        // rows that no training writes: they don't add up
        for odd in [vec![65535, 65535, 1], vec![0, 7, 0], vec![1, 0, 65535]] {
            assert_eq!(there_and_back(&table(&[(5, odd), (6, one(1))], 200), 3)[0], PLAIN);
        }
        assert_eq!(there_and_back(&table(&[(5, one(0))], 3000), 3)[0], BITS);
    }

    #[test]
    fn ones_counts_the_first_bits() {
        let bytes: Vec<u8> = (0..40).map(|i| (i * 37 + 11) as u8).collect();
        let bit = |i: usize| bytes[i / 8] >> (i % 8) & 1;
        for n in 0..=320 {
            assert_eq!(ones(&bytes, n), (0..n).map(|i| bit(i) as usize).sum::<usize>());
        }
    }
}
