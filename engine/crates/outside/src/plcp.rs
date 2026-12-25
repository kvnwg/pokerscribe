//! Our own reader of the outside bot's strategy file, with no server.
//!
//! The bot is Poker Sharingan (`docs/research/runs/outside_bot/README.md` has the version). Its
//! strategy file has the marker `PLCP1`, and its card groups are three tables of numbers. This
//! module is our own code, written from what the format is. Nothing of the bot's program is copied.
//! (Its code and its files are under the Apache License 2.0, copyright 2026 Marko Kraemer.)
//!
//! - this file: the strategy file and the card groups.
//! - [`walk`]: which situation of the bot's own game a real one is read as.
//! - [`rule`]: what the bot does where its file has no answer.
//! - [`reader`]: the three together, as a strategy our programs can ask.
//! - [`check`]: the reader against the bot's server, decision by decision.
//! - [`speed`]: how long a question takes.
//!
//! **The file.** Numbers are little endian. A header of 64-bit words: the marker, `n` (how many
//! entries), `d` (bits of the directory), the size of the blob, the places of the five parts, and
//! facts about the training. Then the directory (`2^d + 1` numbers: where in the keys the ones with
//! these first `d` bits start), the keys in rising order, one byte an entry with its number of moves,
//! the place in the blob of every 64th entry, and the blob: one byte a move, the chance in 255ths.

pub mod check;
pub mod reader;
pub mod rule;
pub mod small;
pub mod speed;
pub mod walk;

use std::fs::File;
use std::io;
use std::path::Path;

use abstraction::HandIndexer;
use blueprint::Advice;
use memmap2::Mmap;
use nlhe::Card;

const MARKER: &[u8; 8] = b"PLCP1\0\0\0";
/// Entries between two places kept in the file.
const STEP: usize = 64;
/// Groups of hands before the flop: the 169 starting hands.
pub const PREFLOP_GROUPS: usize = 169;

fn bad(path: &Path, what: impl std::fmt::Display) -> io::Error {
    io::Error::new(
        io::ErrorKind::InvalidData,
        format!("{}: {what}", path.display()),
    )
}

/// The strategy file, mapped.
pub struct Entries {
    map: Mmap,
    n: usize,
    shift: u32,
    directory: usize,
    keys: usize,
    moves: usize,
    places: usize,
    blob: usize,
    blob_len: usize,
    /// Entries of the training run the file was made from.
    pub trained: u64,
}

impl Entries {
    pub fn open(path: &Path) -> io::Result<Entries> {
        let map = blueprint::map_file(&File::open(path)?, Advice::Random)?;
        let word = |i: usize| {
            let bytes = map.get(i * 8..i * 8 + 8)?;
            Some(u64::from_le_bytes(bytes.try_into().expect("8 bytes")))
        };
        if map.get(..8) != Some(MARKER) {
            return Err(bad(path, "not a PLCP1 file"));
        }
        let mut h = [0usize; 15];
        for (i, slot) in h.iter_mut().enumerate().skip(1) {
            *slot = word(i).ok_or_else(|| bad(path, "no header"))? as usize;
        }
        let [_, n, bits, blob_len, directory, keys, moves, places, blob, trained, ..] = h;
        if h[14] != map.len() || !(1..=40).contains(&bits) {
            return Err(bad(path, "its header doesn't fit its size"));
        }
        for (at, len) in [
            (directory, ((1usize << bits) + 1) * 8),
            (keys, n * 8),
            (moves, n),
            (places, n.div_ceil(STEP) * 8),
            (blob, blob_len),
        ] {
            if at.checked_add(len).is_none_or(|end| end > map.len()) {
                return Err(bad(path, "a part lies outside the file"));
            }
        }
        Ok(Entries {
            n,
            shift: 64 - bits as u32,
            directory,
            keys,
            moves,
            places,
            blob,
            blob_len,
            trained: trained as u64,
            map,
        })
    }

    /// How many entries it has.
    pub fn len(&self) -> usize {
        self.n
    }

    pub fn is_empty(&self) -> bool {
        self.n == 0
    }

    #[inline(always)]
    fn word(&self, part: usize, i: usize) -> u64 {
        let at = part + i * 8;
        u64::from_le_bytes(self.map[at..at + 8].try_into().expect("8 bytes"))
    }

    /// The chances stored for `key`, in 255ths; `None` when it has no entry.
    #[inline]
    pub fn get(&self, key: u64) -> Option<&[u8]> {
        let first = (key >> self.shift) as usize;
        let mut lo = self.word(self.directory, first) as usize;
        let mut hi = self.word(self.directory, first + 1) as usize;
        while lo < hi {
            let mid = lo + (hi - lo) / 2;
            match self.word(self.keys, mid).cmp(&key) {
                std::cmp::Ordering::Less => lo = mid + 1,
                std::cmp::Ordering::Greater => hi = mid,
                std::cmp::Ordering::Equal => return self.entry(mid),
            }
        }
        None
    }

    /// [`Entries::get`] for many keys: `use_it` gets each key's place in `keys` and its chances. Every step is
    /// done for all keys before the next one starts, so the processor waits for many of them at once.
    pub fn get_many(&self, keys: &[u64], mut use_it: impl FnMut(usize, Option<&[u8]>)) {
        const AT_ONCE: usize = 64;
        for (k, keys) in keys.chunks(AT_ONCE).enumerate() {
            let mut at = [(0usize, 0usize); AT_ONCE];
            for (slot, key) in at.iter_mut().zip(keys) {
                let first = (key >> self.shift) as usize;
                *slot = (
                    self.word(self.directory, first) as usize,
                    self.word(self.directory, first + 1) as usize,
                );
            }
            // Few keys share their first bits, so they are simply counted through.
            let mut found = [None; AT_ONCE];
            for ((slot, &(lo, hi)), &key) in found.iter_mut().zip(&at).zip(keys) {
                let below = (lo..hi).filter(|&i| self.word(self.keys, i) < key).count();
                let i = lo + below;
                *slot = Some(i).filter(|&i| i < hi && self.word(self.keys, i) == key);
            }
            let mut places = [0u64; AT_ONCE];
            for (slot, i) in places.iter_mut().zip(&found) {
                *slot = i.map_or(0, |i| self.word(self.places, i / STEP));
            }
            let mut parts = [(0usize, 0usize); AT_ONCE];
            let moves = &self.map[self.moves..self.moves + self.n];
            for ((slot, i), &place) in parts.iter_mut().zip(&found).zip(&places) {
                if let Some(i) = *i {
                    let step = &moves[i / STEP * STEP..=i];
                    let all: usize = step.iter().map(|&m| m as usize).sum();
                    *slot = (place as usize + all, moves[i] as usize);
                }
            }
            let blob = &self.map[self.blob..self.blob + self.blob_len];
            for (j, i) in found[..keys.len()].iter().enumerate() {
                let (end, n) = parts[j];
                use_it(k * AT_ONCE + j, i.and_then(|_| blob.get(end - n..end)));
            }
        }
    }

    fn entry(&self, i: usize) -> Option<&[u8]> {
        let moves = &self.map[self.moves..self.moves + self.n];
        let before: usize = moves[i / STEP * STEP..i].iter().map(|&m| m as usize).sum();
        let at = self.word(self.places, i / STEP) as usize + before;
        let blob = &self.map[self.blob..self.blob + self.blob_len];
        blob.get(at..at + moves[i] as usize)
    }
}

/// The number of a starting hand among the 169: pairs, then suited hands, then the others.
#[inline]
pub fn preflop_group(hole: [Card; 2]) -> usize {
    let (a, b) = ((hole[0] >> 2) as usize, (hole[1] >> 2) as usize);
    let (hi, lo) = (a.max(b), a.min(b));
    if hi == lo {
        return hi;
    }
    let pair = hi * (hi - 1) / 2 + lo;
    if hole[0] & 3 == hole[1] & 3 {
        13 + pair
    } else {
        91 + pair
    }
}

/// Card groups a street, from `meta.txt` in `dir`: the 169 starting hands first.
pub fn counts(dir: &Path) -> io::Result<[usize; 4]> {
    let meta = dir.join("meta.txt");
    let text = std::fs::read_to_string(&meta).map_err(|e| bad(&meta, e))?;
    let mut counts = [PREFLOP_GROUPS, 0, 0, 0];
    let line = text.lines().find_map(|l| l.strip_prefix("buckets "));
    let mut numbers = line.unwrap_or("").split_whitespace();
    for slot in &mut counts[1..] {
        *slot = numbers
            .next()
            .and_then(|x| x.parse().ok())
            .ok_or_else(|| bad(&meta, "no line `buckets FLOP TURN RIVER`"))?;
    }
    Ok(counts)
}

/// The card groups: which of the groups of its street a hand is in.
pub struct Groups {
    /// The flop, the turn and the river: a hand's number, and the group of every number.
    streets: [(HandIndexer, Mmap); 3],
    /// Groups a street, the 169 starting hands first.
    pub counts: [usize; 4],
}

impl Groups {
    /// Opens `flop.u16`, `turn.u16`, `river.u16` and `meta.txt` in `dir`.
    pub fn open(dir: &Path) -> io::Result<Groups> {
        let counts = counts(dir)?;
        let open = |name: &str, board: u8| {
            let path = dir.join(name);
            let hands = HandIndexer::new(&[2, board]);
            let map = blueprint::map_file(&File::open(&path)?, Advice::Random)?;
            if map.len() as u64 != hands.size() * 2 {
                return Err(bad(&path, format!("not {} numbers", hands.size())));
            }
            Ok((hands, map))
        };
        Ok(Groups {
            streets: [
                open("flop.u16", 3)?,
                open("turn.u16", 4)?,
                open("river.u16", 5)?,
            ],
            counts,
        })
    }

    /// The group of `hole` on `board` (0, 3, 4 or 5 cards).
    #[inline]
    pub fn of(&self, hole: [Card; 2], board: &[Card]) -> usize {
        if board.is_empty() {
            return preflop_group(hole);
        }
        let (hands, table) = &self.streets[board.len() - 3];
        let mut cards = [0; 7];
        cards[..2].copy_from_slice(&hole);
        cards[2..2 + board.len()].copy_from_slice(board);
        let i = hands.index_smallest_first(&cards[..2 + board.len()]) as usize;
        u16::from_le_bytes([table[2 * i], table[2 * i + 1]]) as usize
    }
}

#[cfg(test)]
pub(crate) mod tests {
    use super::*;

    /// A small file in the format, with these entries.
    pub fn file(entries: &[(u64, Vec<u8>)]) -> Vec<u8> {
        let mut entries = entries.to_vec();
        entries.sort();
        const BITS: usize = 4;
        let n = entries.len();
        let words = |v: Vec<usize>| -> Vec<u8> {
            v.iter().flat_map(|&x| (x as u64).to_le_bytes()).collect()
        };
        let directory = (0..=1usize << BITS)
            .map(|b| {
                entries
                    .iter()
                    .filter(|e| ((e.0 >> (64 - BITS)) as usize) < b)
                    .count()
            })
            .collect();
        let keys = entries.iter().flat_map(|e| e.0.to_le_bytes()).collect();
        let blob: Vec<u8> = entries.iter().flat_map(|e| e.1.clone()).collect();
        let places = (0..n.div_ceil(STEP))
            .map(|j| entries[..j * STEP].iter().map(|e| e.1.len()).sum())
            .collect();
        let parts = [
            words(directory),
            keys,
            entries.iter().map(|e| e.1.len() as u8).collect(),
            words(places),
            blob.clone(),
        ];
        let (mut at, mut body) = (4096, Vec::new());
        let mut header = vec![0, n, BITS, blob.len()];
        for mut p in parts {
            header.push(at);
            p.resize(p.len().next_multiple_of(4096), 0);
            at += p.len();
            body.extend(p);
        }
        header.extend([n, 0, 0, 0, 0, at]);
        let mut out = words(header);
        out[..8].copy_from_slice(MARKER);
        out.resize(4096, 0);
        out.extend(body);
        out
    }

    pub fn temp(name: &str, bytes: &[u8]) -> std::path::PathBuf {
        let path = std::env::temp_dir().join(format!("plcp-{}-{name}", std::process::id()));
        std::fs::write(&path, bytes).unwrap();
        path
    }

    #[test]
    fn every_entry_is_found_and_no_other() {
        let mut rng = nlhe::Rng::new(5);
        // Keys that share their first bits, more than one step of them.
        let entries: Vec<(u64, Vec<u8>)> = (0..300u64)
            .map(|i| {
                let key = rng.next_u64() | 1;
                let key = if i % 3 == 0 { key >> 8 } else { key };
                (key, (0..2 + i % 6).map(|m| (i + m) as u8).collect())
            })
            .collect();
        let path = temp("entries", &file(&entries));
        let read = Entries::open(&path).unwrap();
        assert_eq!(read.len(), 300);
        for (key, chances) in &entries {
            assert_eq!(read.get(*key), Some(chances.as_slice()));
            assert_eq!(read.get(key ^ 2), None);
        }
        for key in [0, 1, u64::MAX] {
            assert_eq!(read.get(key), None);
        }
        let keys: Vec<u64> = entries.iter().flat_map(|e| [e.0, e.0 ^ 2]).collect();
        let mut asked = 0;
        read.get_many(&keys, |i, chances| {
            assert_eq!((i, chances), (asked, read.get(keys[i])));
            asked += 1;
        });
        assert_eq!(asked, 600);
        std::fs::remove_file(path).unwrap();
    }

    #[test]
    fn a_broken_file_is_refused() {
        let good = file(&[(7, vec![255, 0])]);
        let why = |bytes: &[u8]| {
            let path = temp("broken", bytes);
            let e = Entries::open(&path).err().unwrap().to_string();
            std::fs::remove_file(path).unwrap();
            e
        };
        assert!(why(&good[1..]).contains("not a PLCP1 file"));
        assert!(why(&good[..good.len() - 1]).contains("doesn't fit its size"));
    }

    #[test]
    fn the_169_starting_hands_have_their_own_numbers() {
        let mut seen = [0; PREFLOP_GROUPS];
        for a in 0..52 {
            for b in 0..a {
                assert_eq!(preflop_group([a, b]), preflop_group([b, a]));
                seen[preflop_group([a, b])] += 1;
            }
        }
        assert!(seen[..13].iter().all(|&n| n == 6));
        assert!(seen[13..91].iter().all(|&n| n == 4));
        assert!(seen[91..].iter().all(|&n| n == 12));
    }
}
