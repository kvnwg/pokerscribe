//! The outside bot's file kept by betting line: the same answers in about a seventh of the room.
//!
//! The bot's own file keeps 8 bytes of key for every entry, although a key is made from two small things: the
//! betting so far and the card group. Here every betting line is kept once, with the card groups that have an
//! entry and then their chances. Nothing is rounded. An entry's chances add up to 255, so the last one is left out.
//!
//! - this file: the format, and asking it.
//! - [`lines`]: which betting lines the bot's file has entries for.
//! - [`make`]: from the bot's file to this one, and the check of one against the other.
//!
//! **The file.** Numbers are little endian.
//!
//! 1. A header of 64-bit words: the marker, how many entries, how many entries the training made, the card groups
//!    of the four streets, how many lines, where the four parts start, how long the last two are, and the file's size.
//! 2. The directory: `2^24 + 1` numbers of 32 bits, where in the index the lines with these first 24 bits start.
//! 3. The index, 10 bytes a line, in rising order of the lines: the line's other 40 bits, then its place in the
//!    records (35 bits), its street (2) and its number of moves (3).
//! 4. The records, in the order of the game, so that what follows on each other in a hand is close together. A
//!    record has a byte `c`, the card groups with an entry. Then which ones: nothing if it is all of them, their
//!    numbers in a byte each if that is shorter than a bit for every group, else those bits. Then for each its
//!    chances in 255ths, all but the last.
//! 5. The rest: entries that no line explains, or with another number of moves than their line has. How many as
//!    a 64-bit number, their keys, and then for each a byte with its number of moves and seven for its chances.

pub mod lines;
pub mod make;

use std::fs::File;
use std::io;
use std::path::Path;

use memmap2::{Advice, Mmap};

use super::bad;
use super::walk::{key, Walk, MAX_MOVES};

pub const MARKER: &[u8; 8] = b"BYLINE1\0";
/// The first bits of a line, which the directory knows.
const FIRST_BITS: u32 = 24;
const INDEX_BYTES: usize = 10;
const MOVES_BITS: u32 = 3;
/// Bits of the index for a line's street and moves.
const KIND_BITS: u32 = 2 + MOVES_BITS;
/// An entry of the rest, without its key.
const REST_BYTES: usize = 1 + MAX_MOVES;

/// What the file holds for one card group: the chances in 255ths, which add up to 255.
pub type Stored = [u8; MAX_MOVES];

/// Bytes that say which of `groups` card groups are the `c` with an entry.
fn which_bytes(c: usize, groups: usize) -> usize {
    match c {
        _ if c == groups => 0,
        _ => c.min(groups.div_ceil(8)),
    }
}

/// How long a record is.
fn record_bytes(c: usize, groups: usize, moves: usize) -> usize {
    1 + which_bytes(c, groups) + c * (moves - 1)
}

/// A line's record, taken apart.
struct Record<'a> {
    c: usize,
    groups: usize,
    which: &'a [u8],
    /// `moves - 1` bytes for each card group with an entry.
    chances: &'a [u8],
    moves: usize,
}

impl<'a> Record<'a> {
    /// The record at the start of `bytes`.
    #[inline]
    fn at(bytes: &'a [u8], groups: usize, moves: usize) -> Record<'a> {
        let c = bytes[0] as usize;
        let (which, rest) = bytes[1..].split_at(which_bytes(c, groups));
        Record { c, groups, which, chances: &rest[..c * (moves - 1)], moves }
    }

    /// Which of the entries is `group`'s.
    #[inline]
    fn place(&self, group: usize) -> Option<usize> {
        if self.which.is_empty() {
            return (group < self.c).then_some(group);
        }
        if self.c < self.groups.div_ceil(8) {
            return self.which.iter().position(|&g| g as usize == group);
        }
        let (byte, bit) = (group / 8, group % 8);
        if self.which.get(byte)? >> bit & 1 == 0 {
            return None;
        }
        let before: u32 = self.which[..byte].iter().map(|b| b.count_ones()).sum();
        Some(before as usize + (self.which[byte] & ((1 << bit) - 1)).count_ones() as usize)
    }

    /// Every card group with an entry, in rising order.
    #[inline]
    fn each(&self, mut use_it: impl FnMut(usize, usize)) {
        if self.which.is_empty() {
            (0..self.c).for_each(|g| use_it(g, g));
        } else if self.c < self.groups.div_ceil(8) {
            self.which.iter().enumerate().for_each(|(i, &g)| use_it(g as usize, i));
        } else {
            let mut i = 0;
            for (byte, &bits) in self.which.iter().enumerate() {
                let mut bits = bits;
                while bits != 0 {
                    use_it(byte * 8 + bits.trailing_zeros() as usize, i);
                    bits &= bits - 1;
                    i += 1;
                }
            }
        }
    }

    /// The chances of the `i`th entry, the last one worked out.
    #[inline]
    fn stored(&self, i: usize) -> Stored {
        let mut out = [0; MAX_MOVES];
        let first = self.moves - 1;
        let mut left = 255u8;
        for (o, &q) in out.iter_mut().zip(&self.chances[i * first..(i + 1) * first]) {
            *o = q;
            left = left.wrapping_sub(q);
        }
        out[first] = left;
        out
    }
}

impl lines::Holds for &Lines {
    fn groups(&self, at: &Walk) -> lines::Bits {
        let mut out = lines::Bits::default();
        if let Some(r) = self.record(at.line(), at.street().index(), at.moves().as_slice().len()) {
            r.each(|g, _| out.set(g));
        }
        out
    }
}

/// The strategy file kept by line, mapped.
pub struct Lines {
    map: Mmap,
    n: usize,
    lines: usize,
    directory: usize,
    index: usize,
    records: usize,
    records_len: usize,
    rest: usize,
    rest_n: usize,
    /// Card groups a street, as the file was made with.
    pub groups: [usize; 4],
    /// Entries of the training run the file was made from.
    pub trained: u64,
}

impl Lines {
    /// Whether the file starts with this format's marker.
    pub fn is(map: &[u8]) -> bool {
        map.get(..8) == Some(MARKER)
    }

    pub fn open(path: &Path) -> io::Result<Lines> {
        let map = blueprint::map_file(&File::open(path)?, Advice::Random)?;
        if !Lines::is(&map) {
            return Err(bad(path, "not a BYLINE1 file"));
        }
        let mut h = [0usize; 15];
        for (i, slot) in h.iter_mut().enumerate().skip(1) {
            let word = map.get(i * 8..i * 8 + 8).ok_or_else(|| bad(path, "no header"))?;
            *slot = u64::from_le_bytes(word.try_into().expect("8 bytes")) as usize;
        }
        let [_, n, trained, g0, g1, g2, g3, lines, directory, index, records, rest, records_len, rest_len, size] = h;
        let groups = [g0, g1, g2, g3];
        if size != map.len() || groups.iter().any(|&g| g == 0 || g > 255) {
            return Err(bad(path, "its header doesn't fit its size"));
        }
        let parts = [
            (directory, ((1usize << FIRST_BITS) + 1).checked_mul(4)),
            (index, lines.checked_mul(INDEX_BYTES)),
            (records, Some(records_len)),
            (rest, Some(rest_len)),
        ];
        for (at, len) in parts {
            if len.and_then(|len| at.checked_add(len)).is_none_or(|end| end > map.len()) {
                return Err(bad(path, "a part lies outside the file"));
            }
        }
        let rest_n = map.get(rest..rest + 8).map(|w| u64::from_le_bytes(w.try_into().expect("8 bytes")) as usize);
        let Some(rest_n) = rest_n.filter(|&k| k.checked_mul(8 + REST_BYTES) == rest_len.checked_sub(8)) else {
            return Err(bad(path, "its rest doesn't fit its size"));
        };
        Ok(Lines { n, lines, directory, index, records, records_len, rest, rest_n, groups, trained: trained as u64, map })
    }

    /// How many entries it has.
    pub fn len(&self) -> usize {
        self.n
    }

    pub fn is_empty(&self) -> bool {
        self.n == 0
    }

    /// How many betting lines, and how many entries in the rest.
    pub fn counts(&self) -> (usize, usize) {
        (self.lines, self.rest_n)
    }

    #[inline(always)]
    fn first(&self, i: usize) -> usize {
        let at = self.directory + i * 4;
        u32::from_le_bytes(self.map[at..at + 4].try_into().expect("4 bytes")) as usize
    }

    /// The `i`th of the index: the line's last 40 bits, its street and number of moves in one, and its place in the records.
    #[inline(always)]
    fn indexed(&self, i: usize) -> (u64, usize, usize) {
        let at = self.index + i * INDEX_BYTES;
        let b: &[u8; INDEX_BYTES] = self.map[at..at + INDEX_BYTES].try_into().expect("10 bytes");
        let low = u64::from_le_bytes([b[0], b[1], b[2], b[3], b[4], 0, 0, 0]);
        let place = u64::from_le_bytes([b[5], b[6], b[7], b[8], b[9], 0, 0, 0]);
        (low, (place & ((1 << KIND_BITS) - 1)) as usize, (place >> KIND_BITS) as usize)
    }

    /// Goes through some of its lines, in the order of the index: each line's number, street and number of moves.
    fn each_line(&self, which: std::ops::Range<usize>, mut use_it: impl FnMut(u64, usize, usize)) {
        // The last of the first bits whose lines start at or before this one.
        let (mut lo, mut hi) = (0, 1usize << FIRST_BITS);
        while lo < hi {
            let mid = (lo + hi).div_ceil(2);
            if self.first(mid) <= which.start {
                lo = mid;
            } else {
                hi = mid - 1;
            }
        }
        let mut first = lo;
        for i in which {
            while self.first(first + 1) <= i {
                first += 1;
            }
            let (low, kind, _) = self.indexed(i);
            use_it((first as u64) << (64 - FIRST_BITS) | low, kind >> MOVES_BITS, kind & ((1 << MOVES_BITS) - 1));
        }
    }

    /// The record of a line of this street, if it has one for this many moves.
    #[inline]
    fn record(&self, line: u64, street: usize, moves: usize) -> Option<Record<'_>> {
        let first = (line >> (64 - FIRST_BITS)) as usize;
        let low = line & ((1 << (64 - FIRST_BITS)) - 1);
        let (mut lo, mut hi) = (self.first(first), self.first(first + 1));
        while lo < hi {
            let mid = lo + (hi - lo) / 2;
            let (here, kind, place) = self.indexed(mid);
            match here.cmp(&low) {
                std::cmp::Ordering::Less => lo = mid + 1,
                std::cmp::Ordering::Greater => hi = mid,
                std::cmp::Ordering::Equal if kind != street << MOVES_BITS | moves => return None,
                std::cmp::Ordering::Equal => {
                    let records = &self.map[self.records..self.records + self.records_len];
                    return Some(Record::at(&records[place..], self.groups[street], moves));
                }
            }
        }
        None
    }

    /// The `i`th entry of the rest: its key, its number of moves and its chances.
    pub fn rest(&self, i: usize) -> (u64, usize, Stored) {
        let at = self.rest + 8 + i * 8;
        let key = u64::from_le_bytes(self.map[at..at + 8].try_into().expect("8 bytes"));
        let at = self.rest + 8 + self.rest_n * 8 + i * REST_BYTES;
        let e = &self.map[at..at + REST_BYTES];
        (key, e[0] as usize, e[1..].try_into().expect("7 bytes"))
    }

    /// An entry of the rest, if it is one for this many moves.
    fn in_rest(&self, key: u64, moves: usize) -> Option<Stored> {
        let (mut lo, mut hi) = (0, self.rest_n);
        while lo < hi {
            let mid = lo + (hi - lo) / 2;
            let (here, m, chances) = self.rest(mid);
            match here.cmp(&key) {
                std::cmp::Ordering::Less => lo = mid + 1,
                std::cmp::Ordering::Greater => hi = mid,
                std::cmp::Ordering::Equal => return (m == moves).then_some(chances),
            }
        }
        None
    }

    /// What it holds for one card group of a line of a street, if it is for this many moves.
    pub fn one(&self, line: u64, street: usize, group: usize, moves: usize) -> Option<Stored> {
        let record = self.record(line, street, moves);
        let found = record.and_then(|r| r.place(group).map(|i| r.stored(i)));
        found.or_else(|| if self.rest_n == 0 { None } else { self.in_rest(key(line, group), moves) })
    }

    /// [`Lines::one`] for every card group of the street at once. `out` has a place for each, all `None`.
    pub fn all(&self, line: u64, street: usize, moves: usize, out: &mut [Option<Stored>]) {
        if let Some(r) = self.record(line, street, moves) {
            r.each(|g, i| out[g] = Some(r.stored(i)));
        }
        if self.rest_n > 0 {
            for (g, slot) in out.iter_mut().enumerate() {
                *slot = slot.or_else(|| self.in_rest(key(line, g), moves));
            }
        }
    }
}

#[cfg(test)]
mod tests {
    use super::super::tests::{file, temp};
    use super::super::Entries;
    use super::make::{check, make, Source};
    use super::*;
    use nlhe::Rng;
    use std::collections::BTreeMap;
    use std::path::PathBuf;

    /// Few groups after the flop, so that a small file has full, nearly empty and half full lines.
    const GROUPS: [usize; 4] = [169, 40, 40, 9];

    /// A made-up file: some lines of the bot's game, up to eight moves deep, and entries no line explains.
    fn made_up(seed: u64, others: bool) -> (Vec<Walk>, BTreeMap<u64, Vec<u8>>) {
        let mut rng = Rng::new(seed);
        let (mut lines, mut entries) = (Vec::new(), BTreeMap::new());
        let mut open = vec![(Walk::start(), 0)];
        while let Some((at, depth)) = open.pop() {
            let (groups, moves) = (GROUPS[at.street().index()], at.moves().as_slice().len());
            // All of them, a few, or some share.
            let share = [100, 3, 10, 30, 60, 99][rng.below(6) as usize];
            let mut some = false;
            for g in 0..groups {
                if rng.below(100) < share || (g + 1 == groups && !some) {
                    some = true;
                    entries.insert(at.key(g), chances(&mut rng, moves));
                }
            }
            if depth < 8 {
                let next: Vec<Walk> = at.next().collect();
                let keep = |rng: &mut Rng| depth < 1 || rng.below(100) < 30;
                open.extend(next.into_iter().filter(|_| keep(&mut rng)).map(|w| (w, depth + 1)));
            }
            lines.push(at);
        }
        if others {
            for i in 0..50 {
                let moves = 2 + rng.below(6) as usize;
                entries.insert(rng.next_u64() | 1, chances(&mut rng, moves));
                // The right key with another number of moves.
                let at = &lines[i];
                let more = at.moves().as_slice().len() % 6 + 2;
                entries.insert(at.key(i), chances(&mut rng, more));
            }
        }
        (lines, entries)
    }

    /// Numbers that add up to 255.
    fn chances(rng: &mut Rng, moves: usize) -> Vec<u8> {
        let mut left = 255;
        let mut out: Vec<u8> = (1..moves)
            .map(|_| {
                let q = if rng.below(4) == 0 { 0 } else { rng.below(left + 1) };
                left -= q;
                q as u8
            })
            .collect();
        out.push(left as u8);
        out
    }

    struct Files(PathBuf);

    impl Files {
        /// A folder with the bot's file `old` and the card groups' `meta.txt`.
        fn new(name: &str, entries: &BTreeMap<u64, Vec<u8>>) -> Files {
            let dir = std::env::temp_dir().join(format!("small-{}-{name}", std::process::id()));
            std::fs::create_dir_all(&dir).unwrap();
            let [_, a, b, c] = GROUPS;
            std::fs::write(dir.join("meta.txt"), format!("buckets {a} {b} {c}\n")).unwrap();
            let entries: Vec<_> = entries.iter().map(|(k, c)| (*k, c.clone())).collect();
            std::fs::write(dir.join("old"), file(&entries)).unwrap();
            Files(dir)
        }

        fn at(&self, name: &str) -> PathBuf {
            self.0.join(name)
        }

        fn old(&self) -> Source {
            Source(self.at("old").to_str().unwrap().into())
        }

        fn make(&self, name: &str, threads: usize) -> serde_json::Value {
            make(&self.old(), &self.at(name), &self.0, threads).unwrap()
        }
    }

    impl Drop for Files {
        fn drop(&mut self) {
            let _ = std::fs::remove_dir_all(&self.0);
        }
    }

    #[test]
    fn it_answers_as_the_bots_file_does_everywhere() {
        for (name, others) in [("same", false), ("same-others", true)] {
            let (walked, entries) = made_up(3, others);
            let files = Files::new(name, &entries);
            let made = files.make("new", 3);
            assert_eq!(made["entries"], entries.len());
            assert_eq!(made["rest_other_moves"].as_u64().unwrap() > 0, others);
            assert_eq!(made["rest_no_line"].as_u64().unwrap() >= 50, others);
            let (old, new) = (Entries::open(&files.at("old")).unwrap(), Lines::open(&files.at("new")).unwrap());
            assert_eq!((new.len(), new.trained), (entries.len(), old.trained));
            assert!(std::fs::metadata(files.at("new")).unwrap().len() > 0);
            let theirs = |key: u64, moves: usize| {
                old.get(key).filter(|c| c.len() == moves).map(|c| {
                    let mut out = [0; MAX_MOVES];
                    out[..moves].copy_from_slice(c);
                    out
                })
            };
            let (mut some, mut nothing) = (0, 0);
            // Every line of the file, and those after them that have nothing.
            for at in walked.iter().cloned().chain(walked.iter().flat_map(|w| w.next().collect::<Vec<_>>())) {
                let street = at.street().index();
                let right = at.moves().as_slice().len();
                for moves in [right, right % 6 + 2] {
                    let mut all = vec![None; GROUPS[street]];
                    new.all(at.line(), street, moves, &mut all);
                    for (g, &here) in all.iter().enumerate() {
                        assert_eq!(here, theirs(at.key(g), moves));
                        assert_eq!(new.one(at.line(), street, g, moves), here);
                        *(if here.is_some() { &mut some } else { &mut nothing }) += 1;
                    }
                }
            }
            assert!(some > 10_000 && nothing > 10_000, "{some} {nothing}");
            let checked = check(&files.old(), &files.at("new"), 2).unwrap();
            assert_eq!(checked["the_same"], entries.len());
        }
    }

    #[test]
    fn it_is_the_same_file_every_time_and_from_a_commands_output() {
        let files = Files::new("again", &made_up(4, true).1);
        files.make("one", 1);
        files.make("four", 4);
        let old = files.at("old");
        let half = std::fs::metadata(&old).unwrap().len() / 2;
        let old = old.display();
        let parts = Source(format!("|head -c {half} {old}; tail -c +{} {old}", half + 1));
        make(&parts, &files.at("parts"), &files.0, 2).unwrap();
        check(&parts, &files.at("parts"), 2).unwrap();
        let read = |name: &str| std::fs::read(files.at(name)).unwrap();
        assert_eq!(read("one"), read("four"));
        assert_eq!(read("one"), read("parts"));
        assert!(!files.at("one.part").exists());
    }

    #[test]
    fn the_check_finds_one_changed_missing_or_added_entry() {
        let (_, mut entries) = made_up(5, true);
        let files = Files::new("differs", &entries);
        files.make("new", 2);
        let fails = |entries: &BTreeMap<u64, Vec<u8>>| {
            let other = Files::new("differs-old", entries);
            let e = check(&other.old(), &files.at("new"), 2).unwrap_err().to_string();
            println!("{e}");
            e
        };
        let (&key, chances) = entries.iter().nth(1000).unwrap();
        let chances = chances.clone();
        let mut changed = chances.clone();
        changed.rotate_left(1);
        assert_ne!(changed, chances);
        entries.insert(key, changed);
        assert!(fails(&entries).contains(&format!("key {key}")));
        entries.remove(&key);
        assert!(fails(&entries).contains(&format!("key {key}")));
        entries.insert(key, chances.clone());
        entries.insert(key + 2, chances);
        assert!(fails(&entries).contains(&format!("key {}", key + 2)));
        // The last one missing, too.
        entries.remove(&(key + 2));
        entries.pop_last();
        assert!(fails(&entries).contains("after the bot's last one"));
    }

    #[test]
    fn a_broken_file_is_refused() {
        let files = Files::new("broken", &made_up(6, false).1);
        files.make("new", 2);
        let good = std::fs::read(files.at("new")).unwrap();
        let why = |bytes: &[u8]| {
            let path = temp("small-broken", bytes);
            let e = Lines::open(&path).err().unwrap().to_string();
            std::fs::remove_file(path).unwrap();
            e
        };
        assert!(why(&good[1..]).contains("not a BYLINE1 file"));
        assert!(why(&good[..good.len() - 1]).contains("doesn't fit its size"));
        // Half of the bot's file, and one whose numbers don't add up to 255, aren't made into anything.
        let old = std::fs::read(files.at("old")).unwrap();
        for (name, bytes) in [("cut", old[..old.len() / 2].to_vec()), ("sum", file(&[(Walk::start().key(0), vec![1; 7])]))] {
            std::fs::write(files.at(name), bytes).unwrap();
            let source = Source(files.at(name).to_str().unwrap().into());
            assert!(make(&source, &files.at("none"), &files.0, 2).is_err());
            assert!(!files.at("none").exists());
        }
    }
}
