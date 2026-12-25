//! The network and the distribution of styles, as one file for each range of people.
//!
//! `train/` fits it. A side (before or after the flop) is a small network from the spot, the
//! player's mood and their style to weights on hidden traits of a hand; the chance of a move is
//! those weights times the traits of the hand they hold.

use nlhe::Rng;

use crate::held::{KINDS, STARTS};
use crate::num::{bell, exp, pick};
use crate::spot::{AFTER, BEFORE, MOODS, SIZE_KINDS};

const MAGIC: &[u8; 8] = b"FOLK 01\n";
/// Kinds of size for each kind of bet, and quantiles kept of each.
pub const SIZES: usize = 8;
pub const INSIDE: usize = 16;

/// A layer: `out` rows of `from` weights, then `out` constants.
#[derive(Clone, Debug, PartialEq)]
struct Layer {
    from: usize,
    weights: Vec<f32>,
    constants: Vec<f32>,
}

impl Layer {
    /// One of the outputs. Sums in blocks of eight, always in the same order.
    #[inline]
    fn one(&self, i: usize, x: &[f32]) -> f32 {
        dot(&self.weights[i * self.from..][..self.from], x) + self.constants[i]
    }
}

/// The sum of products, in eight lanes added up in a fixed order: fast and the same everywhere.
#[inline]
fn dot(a: &[f32], b: &[f32]) -> f32 {
    debug_assert_eq!(a.len(), b.len());
    let mut lanes = [0.0f32; 8];
    let (mut x, mut y) = (a.chunks_exact(8), b.chunks_exact(8));
    for (p, q) in (&mut x).zip(&mut y) {
        for i in 0..8 {
            lanes[i] += p[i] * q[i];
        }
    }
    let rest: f32 = x.remainder().iter().zip(y.remainder()).map(|(p, q)| p * q).sum();
    lanes.iter().sum::<f32>() + rest
}

#[derive(Clone, Debug, PartialEq)]
struct Side {
    first: Layer,
    who: Vec<f32>,
    second: Layer,
    moves: Layer,
    sizes: Layer,
}

/// A group of the distribution of styles: bell curves over many people each.
#[derive(Clone, Debug, PartialEq)]
struct Group {
    /// Its part of the seats.
    share: f64,
    weights: Vec<f64>,
    middles: Vec<f32>,
    /// Lower triangles, row by row.
    widths: Vec<f32>,
}

#[derive(Clone, Debug, PartialEq)]
pub struct Net {
    style: usize,
    wide: usize,
    traits: usize,
    sides: [Side; 2],
    starts: Vec<f32>,
    kinds: Vec<f32>,
    /// `SIZE_KINDS * SIZES * INSIDE` sizes people used.
    used: Vec<f32>,
    /// Weak people, then solid ones.
    groups: [Group; 2],
}

/// Reads numbers one after the other.
struct Reader<'a>(&'a [u8]);

impl Reader<'_> {
    fn many(&mut self, n: usize) -> Result<Vec<f32>, String> {
        let (a, b) = self.0.split_at_checked(4 * n).ok_or("cut short")?;
        self.0 = b;
        let v: Vec<f32> = a.chunks_exact(4).map(|x| f32::from_le_bytes([x[0], x[1], x[2], x[3]])).collect();
        if v.iter().all(|x| x.is_finite()) { Ok(v) } else { Err("not a number".into()) }
    }
    fn count(&mut self) -> Result<usize, String> {
        let x = self.many(1)?[0];
        if (0.0..100_000.0).contains(&x) && x.fract() == 0.0 { Ok(x as usize) } else { Err(format!("{x} is no count")) }
    }
    fn layer(&mut self, from: usize, out: usize) -> Result<Layer, String> {
        Ok(Layer { from, weights: self.many(from * out)?, constants: self.many(out)? })
    }
}

impl Net {
    pub fn from_bytes(bytes: &[u8]) -> Result<Net, String> {
        let mut r = Reader(bytes.strip_prefix(MAGIC).ok_or("not a file of folk")?);
        let head: Vec<usize> = (0..8).map(|_| r.count()).collect::<Result<_, _>>()?;
        if head[..5] != [BEFORE, AFTER, MOODS, SIZES, INSIDE] {
            return Err(format!("made for other spots: {head:?}"));
        }
        let (style, wide, traits) = (head[5], head[6], head[7]);
        let mut side = |spot: usize| -> Result<Side, String> {
            Ok(Side {
                first: r.layer(spot + MOODS, wide)?,
                who: r.many(style * wide)?,
                second: r.layer(wide, wide)?,
                moves: r.layer(wide, 2 * (traits + 1))?,
                sizes: r.layer(wide, SIZES * (traits + 1))?,
            })
        };
        let sides = [side(BEFORE)?, side(AFTER)?];
        let (starts, kinds) = (r.many(STARTS * traits)?, r.many(3 * KINDS * traits)?);
        let used = r.many(SIZE_KINDS * SIZES * INSIDE)?;
        let mut group = || -> Result<Group, String> {
            let (share, n) = (r.many(1)?[0] as f64, r.count()?);
            Ok(Group {
                share,
                weights: r.many(n)?.into_iter().map(f64::from).collect(),
                middles: r.many(n * style)?,
                widths: r.many(n * style * (style + 1) / 2)?,
            })
        };
        let groups = [group()?, group()?];
        if !r.0.is_empty() {
            return Err(format!("{} bytes too many", r.0.len()));
        }
        Ok(Net { style, wide, traits, sides, starts, kinds, used, groups })
    }

    /// The part of the seats solid people have.
    pub fn solid(&self) -> f64 {
        self.groups[1].share
    }

    /// How many bell curves the weak and the solid people have.
    pub fn curves(&self) -> [usize; 2] {
        [self.groups[0].weights.len(), self.groups[1].weights.len()]
    }

    /// Somebody new: whether they are solid, and their style.
    pub fn somebody(&self, rng: &mut Rng) -> (bool, Vec<f32>) {
        let g = pick(&[self.groups[0].share, self.groups[1].share], rng);
        let group = &self.groups[g];
        let c = pick(&group.weights, rng);
        let bells: Vec<f64> = (0..self.style).map(|_| bell(rng)).collect();
        let (n, tri) = (self.style, self.style * (self.style + 1) / 2);
        let widths = &group.widths[c * tri..][..tri];
        let one = |i: usize| {
            let row = &widths[i * (i + 1) / 2..][..=i];
            group.middles[c * n + i] as f64 + row.iter().zip(&bells).map(|(&w, b)| w as f64 * b).sum::<f64>()
        };
        (g == 1, (0..n).map(|i| one(i) as f32).collect())
    }

    /// What a style adds to the first layer of each side: the same at every decision.
    pub fn seat(&self, style: &[f32]) -> [Vec<f32>; 2] {
        assert_eq!(style.len(), self.style);
        let one = |s: &Side| (0..self.wide).map(|i| dot(&s.who[i * self.style..][..self.style], style)).collect();
        [one(&self.sides[0]), one(&self.sides[1])]
    }

    /// The deep layer at a spot (its numbers, then the moods) for somebody seated.
    pub fn deep(&self, side: usize, spot: &[f32], seat: &[f32]) -> Vec<f32> {
        let s = &self.sides[side];
        let h: Vec<f32> = (0..self.wide).map(|i| (s.first.one(i, spot) + seat[i]).max(0.0)).collect();
        (0..self.wide).map(|i| h[i] + s.second.one(i, &h).max(0.0)).collect()
    }

    /// The hidden traits of a hand: a starting hand's (street 0) or a kind's on a street.
    pub fn traits(&self, street: usize, kind: usize) -> &[f32] {
        let at = if street == 0 { kind } else { (street - 1) * KINDS + kind };
        let from = if street == 0 { &self.starts } else { &self.kinds };
        &from[at * self.traits..][..self.traits]
    }

    /// Rows `first` to `first + n - 1` of a layer that weighs traits.
    fn weigh(&self, layer: &Layer, deep: &[f32], traits: &[f32], n: usize) -> Vec<f64> {
        let one = |row: usize| {
            let at = row * (self.traits + 1);
            let sum = traits.iter().enumerate().map(|(t, x)| x * layer.one(at + t, deep)).sum::<f32>();
            (sum + layer.one(at + self.traits, deep)) as f64
        };
        (0..n).map(one).collect()
    }

    /// The chances of folding (or checking), calling and raising.
    pub fn moves(&self, side: usize, deep: &[f32], traits: &[f32], call: bool, raise: bool) -> [f64; 3] {
        let x = self.weigh(&self.sides[side].moves, deep, traits, 2);
        let of = |on: bool, x: f64| if on { exp(x.clamp(-60.0, 60.0)) } else { 0.0 };
        let (c, r) = (of(call, x[0]), of(raise, x[1]));
        let all = 1.0 + c + r;
        [1.0 / all, c / all, r / all]
    }

    /// The chances of the [`SIZES`] kinds of size.
    pub fn sizes(&self, side: usize, deep: &[f32], traits: &[f32]) -> [f64; SIZES] {
        let x = self.weigh(&self.sides[side].sizes, deep, traits, SIZES);
        let top = x.iter().copied().fold(f64::MIN, f64::max);
        let v: [f64; SIZES] = std::array::from_fn(|i| exp(x[i] - top));
        let all: f64 = v.iter().sum();
        v.map(|y| y / all)
    }

    /// One of the sizes people used in a kind of size.
    pub fn used(&self, kind: usize, size: usize, inside: usize) -> f64 {
        self.used[(kind * SIZES + size) * INSIDE + inside] as f64
    }
}
