//! A file cut down to its play before the flop ([`crate::before_flop`]), packed as small as it gets
//! without losing a bit, so that it can travel.
//!
//! The numbers go through an arithmetic coder. What it knows beforehand:
//!
//! - an information set adds up to 65,535, so its last number isn't written;
//! - most numbers are nothing or all that is left;
//! - neighbours in the chart of starting hands (one rank lower) are mostly played alike.
//!
//! The packed file: [`MAGIC`], the header's length and the header as in the strategy file, the
//! coded numbers, and the strategy file's own checksum. [`unpack`] gives the same strategy file
//! again, byte for byte, or an error.

use std::io;

use crate::before_flop::{self, kinds_in_chart_order};
use crate::file::{Header, StrategyFile, ONE};

pub const MAGIC: &[u8; 8] = b"PSCUT01\n";

/// The chance that a bit is 0, in 65,536ths, learned on the way.
#[derive(Clone, Copy)]
struct Bit(u16);

impl Bit {
    const NEW: Bit = Bit(1 << 15);

    fn split(self, range: u32) -> u32 {
        (range >> 16) * (self.0 as u32).max(1 << 6)
    }

    fn learn(&mut self, one: bool) {
        if one {
            self.0 -= self.0 >> 5;
        } else {
            self.0 += (u16::MAX - self.0) >> 5;
        }
    }
}

/// Writes or reads one bit. Writing takes `one` and gives it back; reading ignores it. So one walk
/// over the numbers ([`walk`]) does both, and they can't disagree.
trait Coder {
    fn bit(&mut self, chance: &mut Bit, one: bool) -> bool;
}

struct Writer {
    low: u64,
    range: u32,
    /// The last byte, which a carry may still change, and how many bytes of 255 follow it.
    held: Option<u8>,
    full: usize,
    out: Vec<u8>,
}

impl Writer {
    fn new(out: Vec<u8>) -> Writer {
        Writer { low: 0, range: u32::MAX, held: None, full: 0, out }
    }

    fn shift(&mut self) {
        let carry = (self.low >> 32) as u8;
        let byte = (self.low >> 24) as u8;
        if carry == 0 && byte == 255 {
            self.full += 1;
        } else {
            self.out.extend(self.held.map(|x| x.wrapping_add(carry)));
            self.out.extend(std::iter::repeat_n(255u8.wrapping_add(carry), self.full));
            (self.held, self.full) = (Some(byte), 0);
        }
        self.low = (self.low & 0x00FF_FFFF) << 8;
    }

    fn finish(mut self) -> Vec<u8> {
        (0..5).for_each(|_| self.shift());
        self.out
    }
}

impl Coder for Writer {
    fn bit(&mut self, chance: &mut Bit, one: bool) -> bool {
        let split = chance.split(self.range);
        if one {
            self.low += split as u64;
            self.range -= split;
        } else {
            self.range = split;
        }
        while self.range < 1 << 24 {
            self.shift();
            self.range <<= 8;
        }
        chance.learn(one);
        one
    }
}

struct Reader<'a> {
    code: u32,
    range: u32,
    rest: std::slice::Iter<'a, u8>,
}

impl<'a> Reader<'a> {
    fn new(bytes: &'a [u8]) -> Reader<'a> {
        let mut reader = Reader { code: 0, range: u32::MAX, rest: bytes.iter() };
        (0..4).for_each(|_| reader.shift());
        reader
    }

    /// Past the end it reads zeros: the checksum finds out.
    fn shift(&mut self) {
        self.code = self.code << 8 | self.rest.next().copied().unwrap_or(0) as u32;
    }
}

impl Coder for Reader<'_> {
    fn bit(&mut self, chance: &mut Bit, _: bool) -> bool {
        let split = chance.split(self.range);
        let one = self.code >= split;
        if one {
            self.code -= split;
            self.range -= split;
        } else {
            self.range = split;
        }
        while self.range < 1 << 24 {
            self.shift();
            self.range <<= 8;
        }
        chance.learn(one);
        one
    }
}

/// What is learned about the numbers.
struct Model {
    /// Whether training never came here, by whether it came to the two neighbours.
    empty: [Bit; 9],
    /// Whether a number is 0, and whether it is all that is left, by the neighbours' ([`like`]) and
    /// the action's place.
    none: [[Bit; 4]; 25],
    all: [[Bit; 4]; 25],
    /// Any other number, from its highest bit: the first six by those before them, the neighbours'
    /// mean and whether anything is gone already.
    high: Vec<[Bit; 64]>,
    low: [Bit; 10],
}

/// What a neighbour did with an action: no neighbour or never met, nothing, all, less than half, more.
fn like(neighbour: Option<u16>) -> usize {
    match neighbour {
        None => 0,
        Some(0) => 1,
        Some(q) if q as u32 == ONE => 2,
        Some(q) if q < 1 << 15 => 3,
        Some(_) => 4,
    }
}

/// Goes over the numbers of every information set, `actions` a decision, and codes them.
fn walk(coder: &mut impl Coder, actions: impl Iterator<Item = usize>, numbers: &mut [u16]) {
    let mut model = Model {
        empty: [Bit::NEW; 9],
        none: [[Bit::NEW; 4]; 25],
        all: [[Bit::NEW; 4]; 25],
        high: vec![[Bit::NEW; 64]; 36],
        low: [Bit::NEW; 10],
    };
    let chart = kinds_in_chart_order();
    let mut rest = numbers;
    for n in actions {
        let (decision, after) = std::mem::take(&mut rest).split_at_mut(n * chart.len());
        rest = after;
        // By place in the chart: whether training came here.
        let mut met = [false; 169];
        for (place, &kind) in chart.iter().enumerate() {
            let left = (place % 13 > 0).then(|| place - 1);
            let above = (place >= 13).then(|| place - 13);
            let state = |x: Option<usize>| x.map_or(0, |x| 1 + met[x] as usize);
            let at = kind * n;
            let set = &decision[at..at + n];
            let empty = coder.bit(&mut model.empty[state(left) * 3 + state(above)], set.iter().all(|&q| q == 0));
            if empty {
                decision[at..at + n].fill(0);
                continue;
            }
            met[place] = true;
            let mut left_over = ONE as u16;
            for a in 0..n - 1 {
                let of = |x: Option<usize>| x.filter(|&x| met[x]).map(|x| decision[chart[x] * n + a]);
                let (l, u) = (of(left), of(above));
                let seen = like(l) * 5 + like(u);
                let q = decision[at + a];
                let q = if coder.bit(&mut model.none[seen][a.min(3)], q == 0) {
                    0
                } else if coder.bit(&mut model.all[seen][a.min(3)], q == left_over) {
                    left_over
                } else {
                    let about = match (l, u) {
                        (None, None) => 17,
                        (Some(x), None) | (None, Some(x)) => (x >> 12) as usize,
                        (Some(x), Some(y)) => ((x as u32 + y as u32) >> 13) as usize,
                    };
                    let high = &mut model.high[about + 18 * (left_over < ONE as u16) as usize];
                    let mut x = 1usize;
                    for k in (0..16).rev() {
                        let one = q >> k & 1 == 1;
                        let chance = if k >= 10 { &mut high[x] } else { &mut model.low[k] };
                        x = x << 1 | coder.bit(chance, one) as usize;
                    }
                    x as u16
                };
                decision[at + a] = q;
                left_over = left_over.saturating_sub(q);
            }
            decision[at + n - 1] = left_over;
        }
    }
}

fn bad(problem: &str) -> io::Error {
    io::Error::new(io::ErrorKind::InvalidData, format!("packed play before the flop: {problem}"))
}

/// The packed file of a cut one.
pub fn pack(cut: &StrategyFile) -> io::Result<Vec<u8>> {
    let layout = before_flop::layout_of(&cut.header)?;
    let header = serde_json::to_vec(&cut.header)?;
    let mut out = MAGIC.to_vec();
    out.extend((header.len() as u32).to_le_bytes());
    out.extend(header);
    let mut writer = Writer::new(out);
    let mut numbers = cut.probs.clone();
    walk(&mut writer, before_flop::actions(&layout), &mut numbers);
    if numbers != cut.probs {
        return Err(bad("an information set doesn't add up to 65,535"));
    }
    let mut out = writer.finish();
    out.extend(checksum(cut));
    Ok(out)
}

/// The last eight bytes of the strategy file.
fn checksum(cut: &StrategyFile) -> [u8; 8] {
    *cut.to_bytes().last_chunk().expect("a strategy file ends with its checksum")
}

/// The strategy file again, byte for byte.
pub fn unpack(bytes: &[u8]) -> io::Result<StrategyFile> {
    let rest = bytes.strip_prefix(MAGIC).ok_or_else(|| bad("not such a file"))?;
    let short = || bad("it is cut short");
    let (length, rest) = rest.split_first_chunk::<4>().ok_or_else(short)?;
    let (header, rest) = rest.split_at_checked(u32::from_le_bytes(*length) as usize).ok_or_else(short)?;
    let (coded, check) = rest.split_last_chunk::<8>().ok_or_else(short)?;
    let header: Header = serde_json::from_slice(header)?;
    let layout = before_flop::layout_of(&header)?;
    let mut cut = StrategyFile { header, probs: vec![0; layout.slots() as usize] };
    walk(&mut Reader::new(coded), before_flop::actions(&layout), &mut cut.probs);
    if checksum(&cut) != *check {
        return Err(bad("its checksum is wrong"));
    }
    Ok(cut)
}
