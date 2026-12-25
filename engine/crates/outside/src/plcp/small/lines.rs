//! Which betting lines of the bot's own game its file has entries for.
//!
//! A key can't be read backwards into a line and a card group without trying, but the other way round it is easy:
//! from the start of its game, every line it can reach is asked for all its card groups. A line with nothing stored
//! isn't followed further: a training run stores something at every place it passes through.

use std::sync::atomic::{AtomicUsize, Ordering};

use super::super::walk::{key, Walk};

/// Moves after which the walk is split among the threads.
const SPLIT_AT: usize = 9;
/// At most so many first bits of a key say which bucket it is in. The next 16 are kept.
const BUCKET_BITS: u32 = 28;

/// All keys, 16 bits each and their bucket: enough to say "surely not there" or "very likely there".
pub struct Prints {
    /// The first bits that say which bucket: about 8 to 16 keys share one.
    bits: u32,
    /// Where each bucket starts; one more at the end.
    starts: Vec<u32>,
    prints: Vec<u16>,
}

impl Prints {
    /// For `n` keys that come in rising order.
    pub fn new(n: usize) -> Prints {
        assert!(n < u32::MAX as usize, "more entries than 32 bits count");
        let bits = (n / 8).max(1).ilog2().clamp(1, BUCKET_BITS);
        Prints {
            bits,
            starts: Vec::with_capacity((1 << bits) + 1),
            prints: Vec::with_capacity(n),
        }
    }

    pub fn push(&mut self, key: u64) {
        let bucket = (key >> (64 - self.bits)) as usize;
        while self.starts.len() <= bucket {
            self.starts.push(self.prints.len() as u32);
        }
        self.prints.push((key >> (48 - self.bits)) as u16);
    }

    /// After the last key.
    pub fn done(&mut self) {
        self.starts.resize((1 << self.bits) + 1, self.prints.len() as u32);
    }

    /// Which of `groups` card groups very likely have an entry for `line`, a bit each.
    pub fn likely(&self, line: u64, groups: usize) -> Bits {
        let mut keys = [0u64; 256];
        let keys = &mut keys[..groups];
        for (g, k) in keys.iter_mut().enumerate() {
            *k = key(line, g);
        }
        // One step for all keys, then the next: the processor waits for many of them at once.
        let mut ranges = [(0u32, 0u32); 256];
        for (r, k) in ranges.iter_mut().zip(keys.iter()) {
            let b = (k >> (64 - self.bits)) as usize;
            *r = (self.starts[b], self.starts[b + 1]);
        }
        let mut out = Bits::default();
        for (g, (&(lo, hi), k)) in ranges.iter().zip(keys.iter()).enumerate() {
            let print = (k >> (48 - self.bits)) as u16;
            if self.prints[lo as usize..hi as usize].contains(&print) {
                out.set(g);
            }
        }
        out
    }
}

/// One bit a card group.
#[derive(Clone, Copy, Debug, Default, PartialEq)]
pub struct Bits(pub [u8; 32]);

impl Bits {
    pub fn set(&mut self, g: usize) {
        self.0[g / 8] |= 1 << (g % 8);
    }

    pub fn clear(&mut self, g: usize) {
        self.0[g / 8] &= !(1 << (g % 8));
    }

    pub fn count(&self) -> usize {
        self.0.iter().map(|b| b.count_ones() as usize).sum()
    }

    /// The card groups in rising order.
    #[inline(always)]
    pub fn each(&self, mut use_it: impl FnMut(usize)) {
        for (i, word) in self.0.chunks_exact(8).enumerate() {
            let mut word = u64::from_le_bytes(word.try_into().expect("8 bytes"));
            while word != 0 {
                use_it(i * 64 + word.trailing_zeros() as usize);
                word &= word - 1;
            }
        }
    }
}

/// A betting line with entries.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Line {
    pub line: u64,
    /// The card groups that very likely have an entry.
    pub groups: Bits,
    /// How many moves the bot has there.
    pub moves: u8,
    /// 0 before the flop, to 3 on the river.
    pub street: u8,
}

/// What a walk over the bot's game found.
#[derive(Default)]
pub struct Found {
    /// In the order of the game: a line, then all that follow its first move, and so on.
    pub lines: Vec<Line>,
    /// Lines asked that have nothing.
    pub empty: u64,
}

/// Something that knows which card groups have an entry at a place of the bot's game.
pub trait Holds: Sync {
    fn groups(&self, at: &Walk) -> Bits;
}

/// All keys of a file, and its card groups a street.
struct Likely {
    prints: Prints,
    counts: [usize; 4],
}

impl Holds for Likely {
    fn groups(&self, at: &Walk) -> Bits {
        self.prints.likely(at.line(), self.counts[at.street().index()])
    }
}

fn visit(at: &Walk, file: &impl Holds, depth: usize, units: &mut Vec<Walk>, out: &mut Found) {
    if depth == 0 {
        units.push(at.clone());
        return;
    }
    let groups = file.groups(at);
    if groups == Bits::default() {
        out.empty += 1;
        return;
    }
    out.lines.push(Line {
        line: at.line(),
        groups,
        moves: at.moves().as_slice().len() as u8,
        street: at.street().index() as u8,
    });
    for next in at.next() {
        visit(&next, file, depth - 1, units, out);
    }
}

/// Every line that very likely has entries.
pub fn likely_lines(prints: Prints, counts: [usize; 4], threads: usize) -> Found {
    lines(Likely { prints, counts }, threads)
}

/// Every line with entries. The order doesn't depend on `threads`. `file` is dropped before the lines of all
/// threads are put together, because both are large.
pub fn lines(file: impl Holds, threads: usize) -> Found {
    let (mut out, mut units) = (Found::default(), Vec::new());
    visit(&Walk::start(), &file, SPLIT_AT, &mut units, &mut out);
    let next = AtomicUsize::new(0);
    let mut parts: Vec<(usize, Found)> = std::thread::scope(|scope| {
        let work = || {
            let mut mine = Vec::new();
            loop {
                let i = next.fetch_add(1, Ordering::Relaxed);
                let Some(unit) = units.get(i) else { return mine };
                let mut found = Found::default();
                visit(unit, &file, usize::MAX, &mut Vec::new(), &mut found);
                found.lines.shrink_to_fit();
                mine.push((i, found));
            }
        };
        let all: Vec<_> = (0..threads).map(|_| scope.spawn(work)).collect();
        all.into_iter().flat_map(|t| t.join().expect("a walker")).collect()
    });
    drop((file, units));
    parts.sort_by_key(|p| p.0);
    out.lines.reserve_exact(parts.iter().map(|p| p.1.lines.len()).sum());
    for (_, p) in parts {
        out.lines.extend(p.lines);
        out.empty += p.empty;
    }
    out
}
