//! The network and the distribution of styles, as one file for each range of people.
//!
//! `train/` fits it. A side (before or after the flop) is a small network from the spot, the
//! player's mood and their style to weights on hidden traits of a hand; the chance of a move is
//! those weights times the traits of the hand they hold.

use nlhe::Rng;

use crate::held::{KINDS, STARTS};
use crate::num::{bell, exp, pick, unit};
use crate::spot::{AFTER, BEFORE, MOODS, SIZE_KINDS};

const MAGIC: &[u8; 8] = b"FOLK 02\n";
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
    #[inline(always)]
    fn one(&self, i: usize, x: &[f32]) -> f32 {
        dot(&self.weights[i * self.from..][..self.from], x) + self.constants[i]
    }
}

/// The sum of products, in eight lanes added up in a fixed order: fast and the same everywhere.
#[inline(always)]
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

/// The distribution of styles: bell curves over many people each.
#[derive(Clone, Debug, PartialEq)]
struct Styles {
    weights: Vec<f64>,
    middles: Vec<f32>,
    /// Lower triangles, row by row.
    widths: Vec<f32>,
    /// What people of a style win a hand before the house takes its part: a constant, then a weight for
    /// each number. Whoever breaks even or better is solid.
    wins: Vec<f32>,
    /// The part of the solid ones who may sit down, and the part of the seats they have then.
    keep: f64,
    solid: f64,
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
    styles: Styles,
}

/// Somebody at a spot ([`Net::stance`]).
#[derive(Clone, Debug)]
pub struct Stance {
    pub deep: Vec<f32>,
    /// For calling, then for raising: a weight for each trait of a hand, and a constant.
    rows: Vec<f32>,
}

/// Runs sums eight numbers at a time where the processor can. The results are the same bit for bit: [`dot`] always adds up in
/// the same eight lanes, and nothing is multiplied and added in one step.
#[inline(always)]
fn by_eight<T>(f: impl FnOnce() -> T) -> T {
    #[cfg(target_arch = "x86_64")]
    {
        #[target_feature(enable = "avx2")]
        fn wide<T>(f: impl FnOnce() -> T) -> T {
            f()
        }
        if std::arch::is_x86_feature_detected!("avx2") {
            // SAFETY: the processor has AVX2, asked for one line above.
            return unsafe { wide(f) };
        }
    }
    f()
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
        let n = r.count()?;
        let styles = Styles {
            weights: r.many(n)?.into_iter().map(f64::from).collect(),
            middles: r.many(n * style)?,
            widths: r.many(n * style * (style + 1) / 2)?,
            wins: r.many(1 + style)?,
            keep: r.many(1)?[0] as f64,
            solid: r.many(1)?[0] as f64,
        };
        if !r.0.is_empty() {
            return Err(format!("{} bytes too many", r.0.len()));
        }
        Ok(Net { style, wide, traits, sides, starts, kinds, used, styles })
    }

    /// The part of the seats solid people have.
    pub fn solid(&self) -> f64 {
        self.styles.solid
    }

    /// How many bell curves the people come from.
    pub fn curves(&self) -> usize {
        self.styles.weights.len()
    }

    /// Somebody new: whether they are solid, and their style.
    pub fn somebody(&self, rng: &mut Rng) -> (bool, Vec<f32>) {
        loop {
            let style = self.style(rng);
            let solid = self.styles.wins[0] + dot(&self.styles.wins[1..], &style) >= 0.0;
            if !solid || unit(rng) < self.styles.keep {
                return (solid, style);
            }
        }
    }

    fn style(&self, rng: &mut Rng) -> Vec<f32> {
        let c = pick(&self.styles.weights, rng);
        let bells: Vec<f64> = (0..self.style).map(|_| bell(rng)).collect();
        let (n, tri) = (self.style, self.style * (self.style + 1) / 2);
        let widths = &self.styles.widths[c * tri..][..tri];
        let one = |i: usize| {
            let row = &widths[i * (i + 1) / 2..][..=i];
            self.styles.middles[c * n + i] as f64 + row.iter().zip(&bells).map(|(&w, b)| w as f64 * b).sum::<f64>()
        };
        (0..n).map(|i| one(i) as f32).collect()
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

    /// The sum of the first layer at a spot (its numbers, then the moods), before anybody's style: the same for all people.
    pub fn part(&self, side: usize, spot: &[f32]) -> Vec<f32> {
        by_eight(|| (0..self.wide).map(|i| self.sides[side].first.one(i, spot)).collect())
    }

    /// What somebody seated does at a spot, before their cards are known: the same sums as [`Net::deep`] and [`Net::moves`], laid
    /// out so that every kind of hand costs a few products only. `part` is [`Net::part`]'s.
    pub fn stance(&self, side: usize, part: &[f32], seat: &[f32]) -> Stance {
        let s = &self.sides[side];
        by_eight(|| {
            let h: Vec<f32> = part.iter().zip(seat).map(|(x, y)| (x + y).max(0.0)).collect();
            let deep: Vec<f32> = (0..self.wide).map(|i| h[i] + s.second.one(i, &h).max(0.0)).collect();
            let rows = (0..2 * (self.traits + 1)).map(|row| s.moves.one(row, &deep)).collect();
            Stance { deep, rows }
        })
    }

    /// The chances of folding (or checking), calling and raising with a hand of these traits.
    #[inline]
    pub fn does(&self, stance: &Stance, traits: &[f32], call: bool, raise: bool) -> [f64; 3] {
        let (one, two) = stance.rows.split_at(self.traits + 1);
        let of = |on: bool, row: &[f32]| if on { exp(((dot(&row[..self.traits], traits) + row[self.traits]) as f64).clamp(-60.0, 60.0)) } else { 0.0 };
        let (c, r) = (of(call, one), of(raise, two));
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
