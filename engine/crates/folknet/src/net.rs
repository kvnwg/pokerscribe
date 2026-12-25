//! The network and the distribution of styles, as one file for each range of people.
//!
//! `train/` fits it. A side (before or after the flop) is a small network from the spot, the
//! player's mood and their style to weights on hidden traits of a hand; the chance of a move is
//! those weights times the traits of the hand they hold.

use nlhe::Rng;

use crate::held::{KINDS, STARTS};
use crate::num::{bell, exp, exp8, pick, unit};
use crate::spot::{AFTER, BEFORE, MOODS, SIZE_KINDS};

/// Kinds of hand on a street, at most.
const MOST: usize = if KINDS > STARTS { KINDS } else { STARTS };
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

/// A layer laid out by input, for all outputs at once: what is 0 costs nothing, and most of a middle layer is. The sums are [`Layer::one`]'s in another
/// order, so they may differ in the last digits, and are the same on every machine too.
#[derive(Clone, Debug, PartialEq)]
struct Across {
    weights: Vec<f32>,
    constants: Vec<f32>,
}

impl Across {
    /// The first `outs` outputs of a layer.
    fn of(layer: &Layer, outs: usize) -> Across {
        let weights = (0..layer.from).flat_map(|j| (0..outs).map(move |i| layer.weights[i * layer.from + j])).collect();
        Across { weights, constants: layer.constants[..outs].to_vec() }
    }

    /// Output `i` alone, to the last bit what [`Across::all`] says.
    fn one(&self, i: usize, x: &[f32]) -> f32 {
        let n = self.constants.len();
        let mut parts = x.iter().enumerate().filter(|x| *x.1 != 0.0).map(|(j, v)| self.weights[j * n + i] * v);
        let mut out = self.constants[i];
        while let Some(a) = parts.next() {
            match (parts.next(), parts.next(), parts.next()) {
                (Some(b), Some(c), Some(d)) => out += a + b + c + d,
                (b, c, _) => [Some(a), b, c].into_iter().flatten().for_each(|x| out += x),
            }
        }
        out
    }

    #[inline(always)]
    fn all(&self, x: &[f32], out: &mut [f32]) {
        let n = out.len();
        out.copy_from_slice(&self.constants);
        let mut four = [(&self.weights[..0], 0.0f32); 4];
        let mut have = 0;
        for (j, &v) in x.iter().enumerate() {
            if v != 0.0 {
                four[have] = (&self.weights[j * n..][..n], v);
                have += 1;
            }
            if have == 4 {
                let [(a, p), (b, q), (c, r), (d, s)] = four;
                for i in 0..n {
                    out[i] += a[i] * p + b[i] * q + c[i] * r + d[i] * s;
                }
                have = 0;
            }
        }
        for (a, p) in &four[..have] {
            for i in 0..n {
                out[i] += a[i] * p;
            }
        }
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
    /// The four layers again, for [`Net::part`], [`Net::stance`] and [`Net::sizes_of`].
    across: [Across; 4],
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
    /// The two tables again, by street, laid out by trait ([`Net::does_with`]).
    by_trait: [Across; 4],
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
/// the same eight lanes, [`Across::all`] in the same order, and nothing is multiplied and added in one step.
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
            let (first, who, second) = (r.layer(spot + MOODS, wide)?, r.many(style * wide)?, r.layer(wide, wide)?);
            let (moves, sizes) = (r.layer(wide, 2 * (traits + 1))?, r.layer(wide, SIZES * (traits + 1))?);
            let across = [(&first, wide), (&second, wide), (&moves, 2 * (traits + 1)), (&sizes, SIZES * (traits + 1))].map(|(layer, outs)| Across::of(layer, outs));
            Ok(Side { first, who, second, moves, sizes, across })
        };
        let sides = [side(BEFORE)?, side(AFTER)?];
        let (starts, kinds) = (r.many(STARTS * traits)?, r.many(3 * KINDS * traits)?);
        let by_trait = std::array::from_fn(|street| {
            let (table, n) = if street == 0 { (&starts[..], STARTS) } else { (&kinds[(street - 1) * KINDS * traits..], KINDS) };
            let weights = (0..traits).flat_map(|t| (0..n).map(move |i| table[i * traits + t])).collect();
            Across { weights, constants: vec![0.0; n] }
        });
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
        Ok(Net { style, wide, traits, sides, starts, kinds, by_trait, used, styles })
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
        let mut out = vec![0.0; self.wide];
        by_eight(|| self.sides[side].across[0].all(spot, &mut out));
        out
    }

    /// What somebody seated does at a spot, before their cards are known: the sums of [`Net::deep`] and [`Net::moves`] in another order, laid
    /// out so that every kind of hand costs a few products only. `part` is [`Net::part`]'s.
    pub fn stance(&self, side: usize, part: &[f32], seat: &[f32]) -> Stance {
        let s = &self.sides[side];
        let (mut h, mut deep, mut rows) = (vec![0.0f32; self.wide], vec![0.0f32; self.wide], vec![0.0; 2 * (self.traits + 1)]);
        by_eight(|| {
            for i in 0..h.len() {
                h[i] = (part[i] + seat[i]).max(0.0);
            }
            s.across[1].all(&h, &mut deep);
            for i in 0..h.len() {
                deep[i] = h[i] + deep[i].max(0.0);
            }
            s.across[2].all(&deep, &mut rows);
        });
        Stance { deep, rows }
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

    /// One of the three chances of [`Net::does`] with every kind of hand in `hands`, the sums again in another order: the same for a hand whatever others
    /// are asked about.
    pub fn does_with(&self, stance: &Stance, street: usize, hands: &[u8], call: bool, raise: bool, which: usize) -> Vec<f64> {
        let (one, two) = stance.rows.split_at(self.traits + 1);
        let table = &self.by_trait[street];
        let mut x = [[0.0f32; MOST]; 2];
        let mut out = vec![0.0; hands.len()];
        by_eight(|| {
            for (x, row) in x.iter_mut().zip([one, two]) {
                if hands.len() > 8 {
                    table.all(&row[..self.traits], &mut x[..table.constants.len()]);
                } else {
                    hands.iter().for_each(|&hand| x[hand as usize] = table.one(hand as usize, &row[..self.traits]));
                }
            }
            for (some, out) in hands.chunks(8).zip(out.chunks_mut(8)) {
                let (mut c, mut r) = ([0.0; 8], [0.0; 8]);
                for (j, &hand) in some.iter().enumerate() {
                    let of = |x: f32, row: &[f32]| ((x + row[self.traits]) as f64).clamp(-60.0, 60.0);
                    (c[j], r[j]) = (of(x[0][hand as usize], one), of(x[1][hand as usize], two));
                }
                if call { exp8(&mut c) } else { c = [0.0; 8] }
                if raise { exp8(&mut r) } else { r = [0.0; 8] }
                let up = [[1.0; 8], c, r][which];
                for (j, out) in out.iter_mut().enumerate() {
                    *out = up[j] / (1.0 + c[j] + r[j]);
                }
            }
        });
        out
    }

    /// The chances of the [`SIZES`] kinds of size.
    pub fn sizes(&self, side: usize, deep: &[f32], traits: &[f32]) -> [f64; SIZES] {
        shares(&self.weigh(&self.sides[side].sizes, deep, traits, SIZES))
    }

    /// The same for [`Net::stance`]'s people, with the sums in another order.
    pub fn sizes_of(&self, side: usize, stance: &Stance, traits: &[f32]) -> [f64; SIZES] {
        let n = self.traits + 1;
        let mut rows = vec![0.0; SIZES * n];
        let mut x = [0.0; SIZES];
        by_eight(|| {
            self.sides[side].across[3].all(&stance.deep, &mut rows);
            for (x, row) in x.iter_mut().zip(rows.chunks_exact(n)) {
                *x = (dot(&row[..self.traits], traits) + row[self.traits]) as f64;
            }
        });
        shares(&x)
    }

    /// One of the sizes people used in a kind of size.
    pub fn used(&self, kind: usize, size: usize, inside: usize) -> f64 {
        self.used[(kind * SIZES + size) * INSIDE + inside] as f64
    }
}

/// Numbers as parts of a whole.
fn shares(x: &[f64]) -> [f64; SIZES] {
    let top = x.iter().copied().fold(f64::MIN, f64::max);
    let v: [f64; SIZES] = std::array::from_fn(|i| exp(x[i] - top));
    let all: f64 = v.iter().sum();
    v.map(|y| y / all)
}
