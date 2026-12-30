//! A strategy file in a small form: every number the same, without the room for rows that hold nothing.
//!
//! The ordinary file ([`crate::file`]) gives every card group of every decision its numbers, also where training never
//! came. Most of a six-max file is such zeros. Here a decision has a record only if training reached it, the record
//! has only the groups that were reached, and of a group's numbers it has only what can't be worked out from the
//! others: they add up to 65,535, so the last one is left out. Nothing is rounded.
//!
//! - this file: the form, and asking it. A question reads one place in the index and one in the records, so a mapped
//!   file is never read whole and never unpacked.
//! - [`make`]: from the ordinary file to this one and back, and the check of one against the other.
//!
//! **Only the first pages.** [`make::cut`] leaves out the records of every street from the flop, the turn or the river on.
//! Such a file says so, and whoever asks it about a street that isn't there gets a panic, never an answer
//! ([`Small::until`]). Its card groups for those streets can stay at home too (`abstraction::Table::name_only`).
//! Its index has only the 16 decisions at a time of which any still has a record, and before them a bit for every 16 that
//! says whether they are there (filled up to whole 8 bytes).
//!
//! [`crate::StrategyFile::open`] sees from the first bytes which kind a file is, so every program that plays a file
//! plays both. "Decision" means a block of [`Layout`]: a decision point, or a storage group of a game that shares.
//!
//! **The file.** Numbers are little endian.
//!
//! | Bytes | What |
//! | --- | --- |
//! | 8 | The text `PSBLUES` and a newline |
//! | 4 | The form's version, 1 |
//! | 4 | Length `H` of the header |
//! | `H` | The ordinary file's header, byte for byte ([`Header`]) |
//! | `R` | The records of the decisions that were reached, in the file's order, one right after the other |
//! | 53 for each 16 decisions | The index: where in the records the 16 begin (5 bytes); the length of each one's record (2 bytes each), 0 if training never reached it; the shape of each (1 byte each): the number of moves in the lower 6 bits, the street in the upper 2. The last 16 are filled up with zeros |
//! | 96 | Twelve numbers of 8 bytes: the ordinary file's format, its checksum, the decisions, the ordinary file's numbers, `R`, the card groups of the four streets, and how many rows were reached, how many of those play one move, and how many numbers the records hold |
//! | 8 | XXH64 (seed 0) of every byte before it |
//!
//! **A record** of a decision with `G` card groups and `n` moves:
//!
//! 1. `c - 1`, where `c` is how many groups were reached: 1 byte, or 2 if `G` is above 256.
//! 2. Which groups. Nothing if it is all of them. Else the shortest of three: the numbers of the reached ones, the
//!    numbers of the missing ones (1 byte each, or 2 if `G` is above 256), or a bit for each group. Which of the three
//!    it is follows from `c` and `G` ([`which`]).
//! 3. For each reached group, `n` bits: is this move ever played? One group after the other, filled up to a whole byte.
//! 4. For each reached group, 2 bytes for every move it plays but the last. A row with one move has none.

pub mod make;

use std::fs;
use std::io::{self, Read};
use std::path::Path;

use abstraction::xxh64::Xxh64;
use memmap2::Mmap;

use crate::file::{check_format, same_file, Header, Layout, ONE};
use crate::probs::{map_file, open_uncached, Advice, Load};

pub const MAGIC: &[u8; 8] = b"PSBLUES\n";
pub const VERSION: u32 = 1;
/// A cut file ([`make::cut`]) says `VERSION` plus this many times the street before which it was cut, 1 to 3, so whoever doesn't know of cuts refuses it.
const CUT: u32 = 256;
/// The most moves a decision can have here: a row's bits are read as one 64-bit number that may begin inside a byte.
pub const MOST_MOVES: usize = 56;

/// Decisions that share a full place in the index.
const TOGETHER: usize = 16;
const PLACE_BYTES: usize = 5;
const LENGTH_BYTES: usize = 2;
/// Where in an entry of the index the shapes begin.
const SHAPES: usize = PLACE_BYTES + TOGETHER * LENGTH_BYTES;
const INDEX_BYTES: usize = SHAPES + TOGETHER;
/// The bits of a shape that are the number of moves.
const MOVES_BITS: u32 = 6;
const NUMBERS: usize = 12;
/// Bytes after the index: the numbers and the checksum.
const TAIL: usize = 8 * NUMBERS + 8;

fn bad(problem: impl Into<String>) -> io::Error {
    io::Error::new(io::ErrorKind::InvalidData, problem.into())
}

/// What a program says that needs every number of a strategy in one array.
pub(crate) fn whole_needed(path: Option<&Path>) -> io::Error {
    let name = path.map_or("this strategy file".into(), |p| p.display().to_string());
    bad(format!(
        "{name} is in the small form, which can be played but not worked on here: this program needs the ordinary \
         file. `blueprint small undo SMALL OUT` makes it again, byte for byte"
    ))
}

/// How a record says which groups it has.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
enum Which {
    All,
    Reached,
    Missing,
    Bits,
}

/// How a record says which `c` of `groups` it has, and in how many bytes.
#[inline]
fn which(c: usize, groups: usize) -> (Which, usize) {
    let bits = groups.div_ceil(8);
    let (reached, missing) = (c * name_bytes(groups), (groups - c) * name_bytes(groups));
    if missing == 0 {
        (Which::All, 0)
    } else if reached < bits && reached <= missing {
        (Which::Reached, reached)
    } else if missing < bits {
        (Which::Missing, missing)
    } else {
        (Which::Bits, bits)
    }
}

/// Bytes for a group's number, and for how many groups a record has.
#[inline]
fn name_bytes(groups: usize) -> usize {
    1 + (groups > 256) as usize
}

#[inline]
fn u64_at(bytes: &[u8], at: usize) -> u64 {
    u64::from_le_bytes(bytes[at..at + 8].try_into().expect("8 bytes"))
}

/// How many of the first `bits` bits from byte `at` are set. Reads up to 7 bytes past them.
#[inline]
fn ones(bytes: &[u8], mut at: usize, mut bits: usize) -> usize {
    let mut n = 0;
    while bits >= 64 {
        n += u64_at(bytes, at).count_ones();
        at += 8;
        bits -= 64;
    }
    if bits > 0 {
        n += (u64_at(bytes, at) & ((1 << bits) - 1)).count_ones();
    }
    n as usize
}

/// A decision's record, taken apart.
struct Record<'a> {
    /// From the record's start to the end of the file, so that whole words can be read near its end.
    bytes: &'a [u8],
    c: usize,
    groups: usize,
    moves: usize,
    which: Which,
    /// Where in `bytes` the names, the bits of the moves and the numbers begin.
    names: usize,
    played: usize,
    numbers: usize,
}

impl<'a> Record<'a> {
    #[inline]
    fn at(bytes: &'a [u8], groups: usize, moves: usize) -> Record<'a> {
        let names = name_bytes(groups);
        let c = 1 + if names == 1 { bytes[0] as usize } else { u16::from_le_bytes([bytes[0], bytes[1]]) as usize };
        assert!(c <= groups, "a record of {c} card groups where there are {groups}");
        let (which, len) = which(c, groups);
        let played = names + len;
        Record { bytes, c, groups, moves, which, names, played, numbers: played + (c * moves).div_ceil(8) }
    }

    /// The `i`th name of its list.
    #[inline]
    fn name(&self, i: usize) -> usize {
        if name_bytes(self.groups) == 1 {
            self.bytes[self.names + i] as usize
        } else {
            u16::from_le_bytes([self.bytes[self.names + 2 * i], self.bytes[self.names + 2 * i + 1]]) as usize
        }
    }

    /// Which of the reached groups `group` is.
    #[inline]
    fn place(&self, group: usize) -> Option<usize> {
        match self.which {
            Which::All => Some(group),
            Which::Reached => (0..self.c).find(|&i| self.name(i) == group),
            Which::Missing => {
                // The missing ones are in rising order.
                let missing = self.groups - self.c;
                let before = (0..missing).find(|&i| self.name(i) >= group).unwrap_or(missing);
                (before == missing || self.name(before) != group).then_some(group - before)
            }
            Which::Bits => {
                let set = self.bytes[self.names + group / 8] >> (group % 8) & 1 == 1;
                set.then(|| ones(self.bytes, self.names, group))
            }
        }
    }

    /// Every reached group, in rising order.
    #[inline]
    fn each(&self, mut use_it: impl FnMut(usize)) {
        match self.which {
            Which::All => (0..self.groups).for_each(use_it),
            Which::Reached => (0..self.c).for_each(|i| use_it(self.name(i))),
            Which::Missing => {
                let mut next = 0;
                for i in 0..self.groups - self.c {
                    let missing = self.name(i);
                    (next..missing).for_each(&mut use_it);
                    next = missing + 1;
                }
                (next..self.groups).for_each(use_it);
            }
            Which::Bits => {
                for (byte, &bits) in self.bytes[self.names..self.played].iter().enumerate() {
                    let mut bits = bits;
                    while bits != 0 {
                        use_it(byte * 8 + bits.trailing_zeros() as usize);
                        bits &= bits - 1;
                    }
                }
            }
        }
    }

    /// The moves the `i`th reached group plays, a bit each.
    #[inline]
    fn moves_of(&self, i: usize) -> u64 {
        let bit = i * self.moves;
        u64_at(self.bytes, self.played + bit / 8) >> (bit % 8) & ((1 << self.moves) - 1)
    }

    /// Writes a row into `out`, which holds zeros: the moves of `played`, their numbers from the `number`th on.
    /// Returns where the next row's numbers begin.
    #[inline]
    fn fill(&self, mut played: u64, mut number: usize, out: &mut [u16]) -> usize {
        let mut left = ONE as u16;
        while played != 0 {
            let a = played.trailing_zeros() as usize;
            played &= played - 1;
            if played == 0 {
                out[a] = left;
            } else {
                let at = self.numbers + 2 * number;
                let q = u16::from_le_bytes([self.bytes[at], self.bytes[at + 1]]);
                out[a] = q;
                left = left.wrapping_sub(q);
                number += 1;
            }
        }
        number
    }

    /// The row of `group` into `out`, which holds zeros.
    #[inline]
    fn row(&self, group: usize, out: &mut [u16]) {
        assert!(group < self.groups, "card group {group} of {}", self.groups);
        if let Some(i) = self.place(group) {
            // Every row before it has one number less than moves.
            let number = ones(self.bytes, self.played, i * self.moves) - i;
            self.fill(self.moves_of(i), number, out);
        }
    }

    /// Every group's row into `out`, which holds zeros.
    #[inline]
    fn rows(&self, out: &mut [u16]) {
        let (mut i, mut number) = (0, 0);
        self.each(|group| {
            let start = group * self.moves;
            number = self.fill(self.moves_of(i), number, &mut out[start..start + self.moves]);
            i += 1;
        });
    }

    /// How long the record is.
    fn len(&self) -> usize {
        self.numbers + 2 * (ones(self.bytes, self.played, self.c * self.moves) - self.c)
    }

    /// Whether the bits that fill up a byte are 0 and the names rise: nothing is in it that isn't asked for.
    fn is_tidy(&self) -> bool {
        let spare = |from: usize, bits: usize| bits % 8 == 0 || self.bytes[from + bits / 8] >> (bits % 8) == 0;
        let names = match self.which {
            Which::All => true,
            Which::Bits => {
                spare(self.names, self.groups) && ones(self.bytes, self.names, self.groups) == self.c
            }
            Which::Reached | Which::Missing => {
                let n = if self.which == Which::Reached { self.c } else { self.groups - self.c };
                (1..n).all(|i| self.name(i - 1) < self.name(i)) && self.name(n - 1) < self.groups
            }
        };
        names && spare(self.played, self.c * self.moves) && (0..self.c).all(|i| self.moves_of(i) != 0)
    }
}

/// How many rows and numbers a file has.
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq)]
pub struct Counts {
    /// Rows that training reached: a row is one card group at one decision.
    pub reached: u64,
    /// Of them the ones that always play one move.
    pub one_move: u64,
    /// Numbers in the records.
    pub stored: u64,
}

/// The bytes of a small file, in memory or mapped.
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

/// A strategy in the small form, open to be asked.
pub struct Small {
    bytes: Bytes,
    /// Where the two parts begin.
    records: usize,
    index: usize,
    decisions: usize,
    slots: u64,
    /// Card groups a street.
    groups: [u64; 4],
    /// The ordinary file's format and checksum.
    old_format: u32,
    old_checksum: u64,
    /// The first street that isn't there, 4 if all are.
    until: usize,
    /// Where the index's entries begin and end. In a cut file the bits that say which are there lie before them.
    entries: usize,
    end: usize,
    /// In a cut file: by 64 bits, how many entries lie before theirs.
    before: Option<Vec<u32>>,
    pub counts: Counts,
}

impl std::fmt::Debug for Small {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        write!(f, "Small({} numbers in {} bytes)", self.slots, self.bytes.len())
    }
}

/// Whether a file that begins with `start` is in the small form.
pub fn is_small(start: &[u8]) -> bool {
    start.get(..8) == Some(MAGIC)
}

/// Whether the file at `path` is in the small form.
pub fn is_small_file(path: &Path) -> io::Result<bool> {
    let mut start = Vec::new();
    fs::File::open(path)?.take(8).read_to_end(&mut start)?;
    Ok(is_small(&start))
}

/// Where a file of this version is cut: before no street (4), or before street 1 to 3. `None`: a version nobody knows here.
fn cut_of(version: u32) -> Option<usize> {
    match (version % CUT, version / CUT) {
        (VERSION, 0) => Some(4),
        (VERSION, until @ 1..=3) => Some(until as usize),
        _ => None,
    }
}

/// The header of the small file `f`, which has been read up to its first 16 bytes, `start`; and its bytes.
pub(crate) fn header_after(start: &[u8; 16], f: &mut impl Read) -> io::Result<(Header, Vec<u8>)> {
    let version = u32::from_le_bytes(start[8..12].try_into().expect("4 bytes"));
    if cut_of(version).is_none() {
        return Err(bad(format!("small strategy file version {version}, this code reads {VERSION}")));
    }
    let h = u32::from_le_bytes(start[12..16].try_into().expect("4 bytes")) as u64;
    let mut text = Vec::new();
    f.take(h).read_to_end(&mut text)?;
    if text.len() as u64 != h {
        return Err(bad("the header runs past the end of the file"));
    }
    let header: Header = serde_json::from_slice(&text).map_err(|e| bad(e.to_string()))?;
    check_format(header.format, header.format, header.game.groups.is_some()).map_err(bad)?;
    Ok((header, text))
}

impl Small {
    /// Opens and checks a small file: its checksum, and that its parts fill it exactly. A mapped file's bytes are read
    /// once for the checksum, without keeping them, as an ordinary one's are.
    pub fn open(path: &Path, load: Load) -> io::Result<(Header, Small)> {
        let mut checked = open_uncached(path)?;
        let bytes = match load {
            Load::Read => {
                let mut v = Vec::with_capacity(checked.metadata()?.len() as usize);
                checked.read_to_end(&mut v)?;
                Bytes::Memory(v)
            }
            Load::Map => {
                let file = fs::File::open(path)?;
                same_file(&checked, &file)?;
                Bytes::Mapped(map_file(&file, Advice::Random)?)
            }
        };
        if !is_small(&bytes) {
            return Err(bad("not a small strategy file"));
        }
        let end = bytes.len().checked_sub(8).filter(|&n| n >= 16 + TAIL - 8);
        let end = end.ok_or_else(|| bad("the small strategy file is cut short"))?;
        let mut hash = Xxh64::new(0);
        match &bytes {
            Bytes::Memory(v) => hash.update(&v[..end]),
            Bytes::Mapped(_) => {
                let (mut left, mut buf) = (end, vec![0u8; 1 << 20]);
                while left > 0 {
                    let k = left.min(buf.len());
                    checked.read_exact(&mut buf[..k])?;
                    hash.update(&buf[..k]);
                    left -= k;
                }
            }
        }
        if hash.finish() != u64_at(&bytes, end) {
            return Err(bad("the small strategy file's checksum doesn't match: it is damaged"));
        }
        let start: [u8; 16] = bytes[..16].try_into().expect("16 bytes");
        let (header, text) = header_after(&start, &mut &bytes[16..end])?;
        let number = |i: usize| u64_at(&bytes, end - 8 * NUMBERS + 8 * i);
        let (decisions, len) = (number(2), number(4));
        let records = (16 + text.len()) as u64;
        let index = records.checked_add(len);
        let unfit = || bad("the small strategy file's parts don't fit its size");
        let (until, over) = (cut_of(u32::from_le_bytes(start[8..12].try_into().expect("4 bytes"))).expect("the header was read"), end - 8 * NUMBERS);
        let index = index.filter(|&x| x <= over as u64).ok_or_else(unfit)? as usize;
        let mut entries = (index, decisions.div_ceil(TOGETHER as u64));
        let mut before = None;
        if until < 4 {
            let words = entries.1.div_ceil(64);
            entries.0 = words.checked_mul(8).filter(|&n| n <= (over - index) as u64).ok_or_else(unfit)? as usize + index;
            let mut so_far = 0;
            let count = |k: usize| {
                let here = so_far;
                so_far += u64_at(&bytes, index + 8 * k).count_ones();
                here
            };
            before = Some((0..words as usize).map(count).collect::<Vec<u32>>());
            entries.1 = so_far as u64;
        }
        if entries.1.checked_mul(INDEX_BYTES as u64) != Some((over - entries.0) as u64) {
            return Err(unfit());
        }
        let small = Small {
            records: records as usize,
            index,
            entries: entries.0,
            end: over,
            before,
            decisions: decisions as usize,
            slots: number(3),
            groups: [5, 6, 7, 8].map(number),
            old_format: number(0) as u32,
            old_checksum: number(1),
            until,
            counts: Counts { reached: number(9), one_move: number(10), stored: number(11) },
            bytes,
        };
        if (header.format, header.slots, header.game.buckets) != (small.old_format, small.slots, small.groups) {
            return Err(bad("the small strategy file's numbers don't fit its header"));
        }
        Ok((header, small))
    }

    /// The ordinary file's numbers, zeros included.
    pub fn slots(&self) -> u64 {
        self.slots
    }

    /// The first street about which the file can't be asked: 1 to 3 for a file that holds only its first pages, 4 for a whole one.
    pub fn until(&self) -> usize {
        self.until
    }

    #[inline]
    fn has(&self, layout: &Layout, decision: u32) {
        assert!(self.until > 3 || layout.block_street(decision) < self.until, "only the first {} streets of this strategy file are here", self.until);
    }

    pub fn is_mapped(&self) -> bool {
        matches!(self.bytes, Bytes::Mapped(_))
    }

    /// The file's size, and of its two parts: records and index.
    pub fn sizes(&self) -> (usize, [usize; 2]) {
        (self.bytes.len(), [self.index - self.records, self.end - self.index])
    }

    /// Checks that the decisions are `layout`'s, one by one.
    pub fn fits(&self, layout: &Layout) -> Result<(), String> {
        let same = self.decisions == layout.len()
            && self.groups == layout.buckets()
            && self.slots == layout.slots()
            && (0..self.decisions).all(|d| self.entry(d).is_none() || self.shape(d) == (layout.block_actions(d as u32), layout.block_street(d as u32)));
        same.then_some(()).ok_or_else(|| "the small strategy file's decisions are another game's".into())
    }

    /// A decision's number of moves, and its street.
    #[inline]
    fn shape(&self, decision: usize) -> (usize, usize) {
        let shape = self.entry(decision).expect("a decision that is here")[SHAPES + decision % TOGETHER];
        ((shape & ((1 << MOVES_BITS) - 1)) as usize, (shape >> MOVES_BITS) as usize)
    }

    /// The entry of the index that a decision shares. A cut file has none where no decision that shares it has a record.
    #[inline]
    fn entry(&self, decision: usize) -> Option<&[u8; INDEX_BYTES]> {
        assert!(decision < self.decisions, "decision {decision} of {}", self.decisions);
        let mut row = decision / TOGETHER;
        if let Some(before) = &self.before {
            let (word, bit) = (u64_at(&self.bytes, self.index + row / 64 * 8), 1u64 << (row % 64));
            if word & bit == 0 {
                return None;
            }
            row = before[row / 64] as usize + (word & (bit - 1)).count_ones() as usize;
        }
        let at = self.entries + row * INDEX_BYTES;
        Some(self.bytes[at..at + INDEX_BYTES].try_into().expect("its length"))
    }

    /// Where in the records a decision's begins and how long it is, if training reached it.
    #[inline]
    fn place(&self, decision: usize) -> Option<(usize, usize)> {
        let entry = self.entry(decision)?;
        let length = |i: usize| u16::from_le_bytes([entry[PLACE_BYTES + 2 * i], entry[PLACE_BYTES + 2 * i + 1]]) as usize;
        let (i, first) = (decision % TOGETHER, [entry[0], entry[1], entry[2], entry[3], entry[4], 0, 0, 0]);
        let len = length(i);
        (len > 0).then(|| (u64::from_le_bytes(first) as usize + (0..i).map(length).sum::<usize>(), len))
    }

    #[inline]
    fn record(&self, decision: usize, groups: usize, moves: usize) -> Option<Record<'_>> {
        self.place(decision).map(|(at, _)| Record::at(&self.bytes[self.records + at..], groups, moves))
    }

    /// The numbers of card group `group` at `decision` of `layout` into `out`, one a move.
    #[inline]
    pub fn row(&self, layout: &Layout, decision: u32, group: u64, out: &mut [u16]) {
        self.has(layout, decision);
        out.fill(0);
        let (groups, moves) = (layout.block_buckets(decision) as usize, layout.block_actions(decision));
        assert!(group < groups as u64, "card group {group} of {groups}");
        if let Some(r) = self.record(decision as usize, groups, moves) {
            r.row(group as usize, out);
        }
    }

    /// The numbers of every card group at `decision` of `layout` into `out`, group after group.
    #[inline]
    pub fn rows(&self, layout: &Layout, decision: u32, out: &mut [u16]) {
        self.has(layout, decision);
        self.rows_of(decision as usize, layout.block_buckets(decision) as usize, layout.block_actions(decision), out);
    }

    #[inline]
    fn rows_of(&self, decision: usize, groups: usize, moves: usize, out: &mut [u16]) {
        out.fill(0);
        if let Some(r) = self.record(decision, groups, moves) {
            r.rows(out);
        }
    }
}
