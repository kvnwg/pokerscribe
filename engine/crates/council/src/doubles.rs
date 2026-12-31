//! Doubles of single real people: one small network that is told the spot, the hand and six numbers
//! that say how a player plays, and answers how likely that player folds, stays in and raises
//! (`data/README.md`).

use std::sync::OnceLock;

use folknet::num::{bell, exp, unit};
use nlhe::{Action, Card, Rng, State, Street};

use crate::cards::{kind, mask, Laid, OnBoard, Starts, KINDS, STARTS};
use crate::dice::Dice;
use crate::invented::LEAST;
use crate::learned::Reader;
use crate::spot::{calls, raise_to, Did, Facts, Seen};

const SPOT: usize = 44;
const HOLDING: usize = 13 + KINDS;
const STYLE: usize = 6;
const FIRST: usize = 64;
const SECOND: usize = 48;

/// What everybody can see, for the network.
pub type Situation = [f32; SPOT];
/// The six numbers that say how somebody plays.
pub type Style = [f32; STYLE];

/// Before the flop this many of the network's numbers about a hand say something, after it fewer.
const SAID: usize = 10;

/// A hand as the network sees it: those of its [`HOLDING`] numbers that aren't 0, in their order.
#[derive(Clone, Copy, Debug)]
pub(crate) struct Holding {
    len: u8,
    which: [u8; SAID],
    said: [f32; SAID],
}

impl Holding {
    fn of<const N: usize>(all: [(usize, f32); N]) -> Holding {
        let mut hand = Holding { len: 0, which: [0; SAID], said: [0.0; SAID] };
        for (k, x) in all.into_iter().filter(|x| x.1 != 0.0) {
            let at = hand.len as usize;
            (hand.which[at], hand.said[at]) = (k as u8, x);
            hand.len += 1;
        }
        hand
    }

    /// Which numbers, and what they are.
    #[inline(always)]
    #[cfg_attr(not(target_arch = "x86_64"), expect(dead_code, reason = "only what is written out by hand asks for it"))]
    fn said(&self) -> (&[u8], &[f32]) {
        (&self.which[..self.len as usize], &self.said[..self.len as usize])
    }
}

/// The bet sizes people used, [`Sizes::EACH`] of each kind.
#[derive(Clone, Debug)]
pub struct Sizes(Vec<Vec<f32>>);

impl Sizes {
    const EACH: usize = 64;
    const KINDS: usize = 6;

    pub(crate) fn read(r: &mut Reader<'_>) -> Result<Sizes, String> {
        (0..Sizes::KINDS).map(|_| r.floats(Sizes::EACH)).collect::<Result<_, _>>().map(Sizes)
    }

    /// The sizes that were seen, by [`Sizes::kind`], each kind as [`Sizes::EACH`] of its usual ones. A kind that never came up is `other`'s.
    pub fn of(mut seen: [Vec<f32>; 6], other: &Sizes) -> Sizes {
        let of = |(k, x): (usize, &mut Vec<f32>)| {
            x.sort_by(f32::total_cmp);
            if x.is_empty() { other.0[k].clone() } else { (0..Sizes::EACH).map(|i| x[(2 * i + 1) * x.len() / (2 * Sizes::EACH)]).collect() }
        };
        Sizes(seen.iter_mut().enumerate().map(of).collect())
    }

    /// Which kind of bet somebody would make here.
    fn kind(s: &State, f: &Facts) -> usize {
        match (f.preflop, f.bet) {
            (true, _) => !f.unraised() as usize,
            (false, 0.0) => 1 + s.street().index(),
            _ => 5,
        }
    }

    /// Which kind of bet a raise to `to` is, and its size.
    pub fn size(s: &State, f: &Facts, to: f64) -> (usize, f32) {
        let kind = Sizes::kind(s, f);
        let size = match kind {
            0 => to / f.bb - calls(s),
            1 | 5 => to / f.bet,
            _ => to / f.pot,
        };
        (kind, size as f32)
    }

    /// A bet or raise of one of these sizes.
    pub fn raise(&self, s: &State, f: &Facts, dice: &mut Dice) -> Action {
        let kind = Sizes::kind(s, f);
        let size = self.0[kind][dice.below(Sizes::EACH)] as f64;
        let to = match kind {
            0 => (size + calls(s)) * f.bb,
            1 | 5 => f.bet * size,
            _ => (size * f.pot).max(f.bb),
        };
        raise_to(s, to)
    }
}

/// The network's weights, layer by layer.
#[derive(Clone, Debug)]
struct Net {
    spot: Vec<[f32; FIRST]>,
    holding: Vec<[f32; FIRST]>,
    style: Vec<[f32; FIRST]>,
    first: Vec<f32>,
    to_second: Vec<[f32; SECOND]>,
    second: Vec<f32>,
    /// Three numbers each, and a 0.
    to_last: Vec<[f32; 4]>,
    last: [f32; 4],
}

/// The network and the people it can copy.
#[derive(Clone, Debug)]
pub struct Doubles {
    net: Net,
    /// Each person's numbers, and how often they played.
    people: Vec<(Style, f32)>,
    pub sizes: Sizes,
}

#[inline(always)]
fn bent(x: f32) -> f32 {
    if x > 0.0 {
        x
    } else {
        0.05 * x
    }
}

/// `out[j] += x * weights[j]`.
#[inline(always)]
fn add<const N: usize>(out: &mut [f32; N], x: f32, weights: &[f32; N]) {
    out.iter_mut().zip(weights).for_each(|(o, w)| *o += x * w);
}

/// Hands that go through the network side by side: the processor adds up one while it waits for the others.
const BESIDE: usize = 4;

/// The network's three answers as chances, of what the table allows.
fn made_chances(mut z: [f32; 3], can_fold: bool, can_raise: bool) -> [f32; 3] {
    const NEVER: f32 = -1e9;
    if !can_fold {
        z[0] = NEVER;
    }
    if !can_raise {
        z[2] = NEVER;
    }
    let top = z.iter().copied().fold(f32::MIN, f32::max);
    let p = z.map(|x| if x == NEVER { 0.0 } else { (x - top).exp() });
    let all = p[0] + p[1] + p[2];
    p.map(|x| x / all)
}

/// [`Net::add_up`] and [`Net::answers`] with sixteen or eight numbers at a time where the processor can. The results are the same bit for bit: every sum is added up in
/// the same order, and nothing is multiplied and added in one step. Written out by hand, because the sums have to stay in the processor's registers and the compiler puts
/// them back into memory after every step.
#[cfg(target_arch = "x86_64")]
macro_rules! at_once {
    ($name:ident, $feature:literal, $wide:literal, $together:literal, $load:ident, $store:ident, $all:ident, $times:ident, $plus:ident, $bent:expr) => {
        mod $name {
            use std::arch::x86_64::*;

            use super::{Holding, Net, FIRST, SECOND};

            const WIDE: usize = $wide;

            #[target_feature(enable = $feature)]
            pub(super) fn add_up(start: &[f32; FIRST], rows: &[[f32; FIRST]], (which, said): (&[u8], &[f32]), bend: bool) -> [f32; FIRST] {
                let mut out = [0f32; FIRST];
                for ((out, from), at) in out.as_chunks_mut::<WIDE>().0.iter_mut().zip(start.as_chunks::<WIDE>().0).zip((0..).step_by(WIDE)) {
                    // SAFETY: as many numbers as are read or written, here and below.
                    let mut sum = unsafe { $load(from.as_ptr()) };
                    for (&k, &x) in which.iter().zip(said) {
                        let w = unsafe { $load(rows[k as usize][at..at + WIDE].as_ptr()) };
                        sum = $plus(sum, $times($all(x), w));
                    }
                    unsafe { $store(out.as_mut_ptr(), if bend { $bent(sum) } else { sum }) };
                }
                out
            }

            /// The second layer's sums, bent.
            #[inline]
            #[target_feature(enable = $feature)]
            fn second<const N: usize>(net: &Net, a: &[[f32; FIRST]; N]) -> [[f32; SECOND]; N] {
                let start: &[f32; SECOND] = net.second.first_chunk().expect("the second layer");
                let mut sums = [[$all(0.0); SECOND / WIDE]; N];
                for sums in &mut sums {
                    for (sum, from) in sums.iter_mut().zip(start.as_chunks::<WIDE>().0) {
                        *sum = unsafe { $load(from.as_ptr()) };
                    }
                }
                for (i, w) in net.to_second.iter().enumerate() {
                    let w = w.as_chunks::<WIDE>().0;
                    for (sums, a) in sums.iter_mut().zip(a) {
                        let x = $all(a[i]);
                        for (sum, w) in sums.iter_mut().zip(w) {
                            *sum = $plus(*sum, $times(x, unsafe { $load(w.as_ptr()) }));
                        }
                    }
                }
                let mut out = [[0f32; SECOND]; N];
                for (out, sums) in out.iter_mut().zip(&sums) {
                    for (out, sum) in out.as_chunks_mut::<WIDE>().0.iter_mut().zip(sums) {
                        unsafe { $store(out.as_mut_ptr(), $bent(*sum)) };
                    }
                }
                out
            }

            #[target_feature(enable = $feature)]
            pub(super) fn answers<const N: usize>(net: &Net, spot_part: &[f32; FIRST], hands: &[Holding; N]) -> [[f32; 3]; N] {
                let mut a = [[0f32; FIRST]; N];
                for (a, hand) in a.iter_mut().zip(hands) {
                    *a = add_up(spot_part, &net.holding, hand.said(), true);
                }
                let mut b = [[0f32; SECOND]; N];
                let ((some, one), (from, from_one)) = (b.as_chunks_mut::<$together>(), a.as_chunks::<$together>());
                for (b, a) in some.iter_mut().zip(from) {
                    *b = second(net, a);
                }
                for (b, a) in one.iter_mut().zip(from_one) {
                    [*b] = second(net, &[*a]);
                }
                let mut sums = [unsafe { _mm_loadu_ps(net.last.as_ptr()) }; N];
                for (j, w) in net.to_last.iter().enumerate() {
                    let w = unsafe { _mm_loadu_ps(w.as_ptr()) };
                    for (sum, b) in sums.iter_mut().zip(&b) {
                        *sum = _mm_add_ps(*sum, _mm_mul_ps(_mm_set1_ps(b[j]), w));
                    }
                }
                sums.map(|sum| {
                    let mut four = [0f32; 4];
                    unsafe { _mm_storeu_ps(four.as_mut_ptr(), sum) };
                    [four[0], four[1], four[2]]
                })
            }
        }
    };
}

#[cfg(target_arch = "x86_64")]
at_once!(by_sixteen, "avx512f", 16, 4, _mm512_loadu_ps, _mm512_storeu_ps, _mm512_set1_ps, _mm512_mul_ps, _mm512_add_ps, |x| {
    _mm512_mask_blend_ps(_mm512_cmp_ps_mask::<_CMP_GT_OQ>(x, _mm512_setzero_ps()), _mm512_mul_ps(_mm512_set1_ps(0.05), x), x)
});
#[cfg(target_arch = "x86_64")]
at_once!(by_eight, "avx2", 8, 2, _mm256_loadu_ps, _mm256_storeu_ps, _mm256_set1_ps, _mm256_mul_ps, _mm256_add_ps, |x| {
    _mm256_blendv_ps(_mm256_mul_ps(_mm256_set1_ps(0.05), x), x, _mm256_cmp_ps::<_CMP_GT_OQ>(x, _mm256_setzero_ps()))
});

/// The best way this processor has.
#[cfg(target_arch = "x86_64")]
macro_rules! best {
    ($what:ident($($x:expr),*), $else:expr) => {
        if std::arch::is_x86_feature_detected!("avx512f") {
            // SAFETY: the processor has AVX-512, asked for one line above.
            unsafe { by_sixteen::$what($($x),*) }
        } else if std::arch::is_x86_feature_detected!("avx2") {
            // SAFETY: the same for AVX2.
            unsafe { by_eight::$what($($x),*) }
        } else {
            $else
        }
    };
}
#[cfg(not(target_arch = "x86_64"))]
macro_rules! best {
    ($what:ident($($x:expr),*), $else:expr) => {
        $else
    };
}

impl Net {
    /// `start`, and each of the rows that are named times its number, one after the other.
    fn add_up(start: &[f32; FIRST], rows: &[[f32; FIRST]], said: (&[u8], &[f32])) -> [f32; FIRST] {
        best!(add_up(start, rows, said, false), {
            let mut out = *start;
            said.0.iter().zip(said.1).for_each(|(&k, &x)| add(&mut out, x, &rows[k as usize]));
            out
        })
    }

    /// The network's three answers with each of these hands, before they are made chances.
    fn answers<const N: usize>(&self, spot_part: &[f32; FIRST], hands: &[Holding; N]) -> [[f32; 3]; N] {
        best!(answers(self, spot_part, hands), hands.each_ref().map(|h| self.answers_anywhere(spot_part, h)))
    }

    /// The same for one hand, by any processor.
    fn answers_anywhere(&self, spot_part: &[f32; FIRST], hand: &Holding) -> [f32; 3] {
        let mut a = *spot_part;
        hand.which.iter().zip(hand.said).take(hand.len as usize).for_each(|(&k, x)| add(&mut a, x, &self.holding[k as usize]));
        let mut b: [f32; SECOND] = *self.second.first_chunk().expect("the second layer");
        a.iter().zip(&self.to_second).for_each(|(&x, w)| add(&mut b, bent(x), w));
        let mut z = self.last;
        b.iter().zip(&self.to_last).for_each(|(&x, w)| add(&mut z, bent(x), w));
        [z[0], z[1], z[2]]
    }
}

/// One bell curve over the six numbers.
#[derive(Clone, Debug)]
struct Bell {
    /// Its part of all people.
    share: f64,
    middle: [f64; STYLE],
    /// By number: how strongly each of the bell's dice pulls it.
    pulls: Vec<Vec<f64>>,
}

/// A smooth distribution of styles, from which people are drawn whom nobody ever was (`data/styles.txt`, `docs/research/runs/council/smooth_d/README.md`).
#[derive(Clone, Debug)]
pub struct Styles {
    /// By number: a lopsided one is drawn as a logarithm, `log(x + shift)`.
    shifts: [Option<f64>; STYLE],
    bells: Vec<Bell>,
}

impl Styles {
    /// Nobody lies further from the middle of their bell than this, in spreads of each number. The limit comes from the curve, never from a person.
    const FAR: f64 = 3.0;

    /// The shape called `name` in a file like `data/styles.txt`.
    pub fn read(file: &str, name: &str) -> Result<Styles, String> {
        let mut lines = file.lines().map(str::trim).filter(|x| !x.is_empty() && !x.starts_with('#')).skip_while(|x| *x != format!("shape {name}"));
        lines.next().ok_or(format!("no shape {name}"))?;
        let number = |x: &str| x.parse::<f64>().ok().filter(|x| x.is_finite()).ok_or(format!("{x}: not a number"));
        let six = |x: Vec<f64>| <[f64; STYLE]>::try_from(x).map_err(|x| format!("six numbers, not {}", x.len()));
        let (mut shifts, mut bells) = ([None; STYLE], Vec::<Bell>::new());
        let mut thread = [0.0; STYLE];
        for line in lines.take_while(|x| !x.starts_with("shape ")) {
            let (word, rest) = line.split_once(' ').ok_or(format!("{line}: no numbers"))?;
            let rest = rest.split_whitespace();
            if word == "shift" {
                let all: Vec<Option<f64>> = rest.map(|x| if x == "-" { Ok(None) } else { number(x).map(Some) }).collect::<Result<_, _>>()?;
                shifts = all.try_into().map_err(|_| "six shifts".to_string())?;
                continue;
            }
            let numbers = rest.map(number).collect::<Result<Vec<f64>, _>>()?;
            if word == "bell" {
                bells.push(Bell { share: numbers[0], middle: [0.0; STYLE], pulls: vec![] });
                continue;
            }
            let bell = bells.last_mut().ok_or("a bell comes first")?;
            match word {
                "middle" => bell.middle = six(numbers)?,
                "pull" => bell.pulls.push(numbers),
                // One hidden number pulls all six, and each has a die of its own.
                "thread" => thread = six(numbers)?,
                "own" => {
                    let own = six(numbers)?;
                    bell.pulls = (0..STYLE).map(|k| (0..=STYLE).map(|j| if j == 0 { thread[k] } else if j == k + 1 { own[k] } else { 0.0 }).collect()).collect();
                }
                _ => return Err(format!("{word}?")),
            }
        }
        if bells.is_empty() || bells.iter().any(|x| x.pulls.len() != STYLE) || (bells.iter().map(|x| x.share).sum::<f64>() - 1.0).abs() > 1e-9 {
            return Err(format!("shape {name} isn't whole"));
        }
        Ok(Styles { shifts, bells })
    }

    /// How many figures the shape is kept in.
    pub fn figures(&self) -> usize {
        let pulls = |x: &Bell| x.pulls.iter().flatten().filter(|p| **p != 0.0).count();
        self.shifts.iter().flatten().count() + self.bells.len() - 1 + self.bells.iter().map(|x| STYLE + pulls(x)).sum::<usize>()
    }

    /// Somebody new.
    fn somebody(&self, rng: &mut Rng) -> Style {
        loop {
            let mut left = unit(rng);
            let one = self.bells.iter().find(|x| {
                left -= x.share;
                left < 0.0
            });
            let one = one.unwrap_or(&self.bells[self.bells.len() - 1]);
            let dice: Vec<f64> = (0..one.pulls.iter().map(Vec::len).max().expect("six pulls")).map(|_| bell(rng)).collect();
            let off: Vec<f64> = one.pulls.iter().map(|x| x.iter().zip(&dice).map(|(p, d)| p * d).sum()).collect();
            let near = |(x, pulls): (&f64, &Vec<f64>)| x.abs() <= Styles::FAR * pulls.iter().map(|p| p * p).sum::<f64>().sqrt();
            if off.iter().zip(&one.pulls).all(near) {
                return std::array::from_fn(|k| {
                    let x = one.middle[k] + off[k];
                    self.shifts[k].map_or(x, |shift| exp(x) - shift) as f32
                });
            }
        }
    }

    /// `count` new people. The first is the one nearest the middle of them all, by the numbers that say how far two people are apart.
    pub fn crowd(&self, count: usize, seed: u64) -> Vec<Style> {
        let mut rng = Rng::new(seed);
        let mut all: Vec<Style> = (0..count).map(|_| self.somebody(&mut rng)).collect();
        let of = |k: usize| {
            let mean = all.iter().map(|x| x[k] as f64).sum::<f64>() / count as f64;
            (mean, all.iter().map(|x| (x[k] as f64 - mean).powi(2)).sum::<f64>() / count as f64)
        };
        let middle: [(f64, f64); APART] = std::array::from_fn(of);
        let off = |x: &Style| middle.iter().zip(x).map(|((mean, var), &x)| (x as f64 - mean).powi(2) / var).sum::<f64>();
        let first = (0..count).min_by(|&a, &b| off(&all[a]).total_cmp(&off(&all[b]))).expect("somebody");
        all.swap(0, first);
        all
    }
}

/// So many of the six numbers say how far two people are apart: the first ones.
const APART: usize = 5;

/// `count` of these people who differ as much as they can: the first one, then always the one furthest from those already in.
pub fn furthest(people: &[Style], count: usize) -> Vec<Style> {
    let apart = |a: &Style, b: &Style| (0..APART).map(|k| (a[k] - b[k]).powi(2)).sum::<f32>();
    let mut kept = vec![people[0]];
    let mut nearest: Vec<f32> = people.iter().map(|x| apart(x, &people[0])).collect();
    while kept.len() < count.min(people.len()) {
        let next = (0..people.len()).max_by(|&a, &b| nearest[a].total_cmp(&nearest[b])).expect("somebody");
        kept.push(people[next]);
        nearest.iter_mut().zip(people).for_each(|(near, x)| *near = near.min(apart(x, &people[next])));
    }
    kept
}

impl Doubles {
    pub fn from_bytes(bytes: &[u8]) -> Result<Doubles, String> {
        let filled = |&[a, b, c]: &[f32; 3]| [a, b, c, 0.0];
        let mut r = Reader(bytes);
        let net = Net {
            spot: r.floats(SPOT * FIRST)?.as_chunks().0.to_vec(),
            holding: r.floats(HOLDING * FIRST)?.as_chunks().0.to_vec(),
            style: r.floats(STYLE * FIRST)?.as_chunks().0.to_vec(),
            first: r.floats(FIRST)?,
            to_second: r.floats(FIRST * SECOND)?.as_chunks().0.to_vec(),
            second: r.floats(SECOND)?,
            to_last: r.floats(SECOND * 3)?.as_chunks().0.iter().map(filled).collect(),
            last: filled(r.floats(3)?.first_chunk().expect("three numbers")),
        };
        let sizes = Sizes::read(&mut r)?;
        let count = r.count()?;
        let people = (0..count)
            .map(|_| {
                let numbers = r.floats(STYLE)?;
                Ok((numbers.try_into().expect("six numbers"), r.float()?))
            })
            .collect::<Result<_, String>>()?;
        r.end()?;
        Ok(Doubles { net, people, sizes })
    }

    /// The same network with `count` people who differ as much as they can: first the one who
    /// played most, then always the one furthest from those already in.
    pub fn unlike(mut self, count: usize) -> Doubles {
        self.people.sort_by(|a, b| b.1.total_cmp(&a.1));
        let people: Vec<Style> = self.styles().copied().collect();
        self.peopled(furthest(&people, count))
    }

    /// The same network with these people after its own.
    pub(crate) fn and(mut self, more: impl IntoIterator<Item = Style>) -> Doubles {
        self.people.extend(more.into_iter().map(|style| (style, 0.0)));
        self
    }

    /// The same network with these people in place of its own.
    pub fn peopled(&self, people: impl IntoIterator<Item = Style>) -> Doubles {
        Doubles { people: vec![], ..self.clone() }.and(people)
    }

    /// Everybody's six numbers.
    pub fn styles(&self) -> impl Iterator<Item = &Style> {
        self.people.iter().map(|x| &x.0)
    }

    pub fn len(&self) -> usize {
        self.people.len()
    }

    pub fn is_empty(&self) -> bool {
        self.people.is_empty()
    }

    /// The first layer's sum without the cards: the same for every hand.
    pub(crate) fn spot_part(&self, spot: &Situation, person: usize) -> [f32; FIRST] {
        let first: &[f32; FIRST] = self.net.first.first_chunk().expect("the first layer");
        let (mut which, mut said, mut n) = ([0; SPOT], [0.0; SPOT], 0);
        for (k, &x) in spot.iter().enumerate().filter(|x| *x.1 != 0.0) {
            (which[n], said[n]) = (k as u8, x);
            n += 1;
        }
        let out = Net::add_up(first, &self.net.spot, (&which[..n], &said[..n]));
        Net::add_up(&out, &self.net.style, (&std::array::from_fn::<u8, STYLE, _>(|k| k as u8), &self.people[person].0))
    }

    /// The chances of folding, staying in and raising with each of these hands.
    pub(crate) fn chances_of_each(&self, spot_part: &[f32; FIRST], hands: &[Holding], can_fold: bool, can_raise: bool) -> Vec<[f32; 3]> {
        let mut all = Vec::with_capacity(hands.len());
        let (many, rest) = hands.as_chunks::<BESIDE>();
        many.iter().for_each(|some| all.extend(self.net.answers(spot_part, some).map(|z| made_chances(z, can_fold, can_raise))));
        rest.iter().for_each(|h| all.push(self.chances(spot_part, h, can_fold, can_raise)));
        all
    }

    /// The chances of folding, staying in and raising.
    pub(crate) fn chances(&self, spot_part: &[f32; FIRST], h: &Holding, can_fold: bool, can_raise: bool) -> [f32; 3] {
        let [z] = self.net.answers(spot_part, &[*h]);
        made_chances(z, can_fold, can_raise)
    }

    /// Which of [`Doubles::chances`] is that of `did`.
    fn which(did: Did) -> usize {
        match did {
            Did::Fold => 0,
            Did::Raise => 2,
            _ => 1,
        }
    }

    /// The chance that this person does `o` with hand `i`, whose place and kind on the board are `on_board` (nothing before the flop).
    pub fn chance(&self, person: usize, o: &Seen, i: usize, on_board: Option<(f32, u8)>) -> f64 {
        let h = on_board.map_or_else(|| before(Starts::get().hands[i]), |(place, kind)| after(place, kind));
        self.does(person, o, &[h])[0]
    }

    /// The chance that this person does `o`, a move before the flop, by starting hand.
    pub fn before(&self, person: usize, o: &Seen) -> [f64; STARTS] {
        self.does(person, o, starts()).try_into().expect("a number for each start")
    }

    /// The chance that this person does `o` with each of these hands.
    fn does(&self, person: usize, o: &Seen, hands: &[Holding]) -> Vec<f64> {
        let (which, spot) = (Doubles::which(o.did), self.spot_part(&o.situation, person));
        self.chances_of_each(&spot, hands, !o.facts.free(), o.facts.can_raise).iter().map(|p| (p[which] as f64).max(LEAST)).collect()
    }

    /// The chance that this person does `o`, a move on board `b`, by [`OnBoard::alike`].
    pub fn alike(&self, person: usize, o: &Seen, b: &OnBoard) -> Vec<f64> {
        self.does(person, o, b.holdings(after))
    }

    /// The chances of folding and of raising, by [`OnBoard::alike`].
    pub(crate) fn alike_both(&self, person: usize, o: &Seen, b: &OnBoard) -> [Vec<f64>; 2] {
        self.both(person, o, b.holdings(after))
    }

    /// The chances of folding and of raising with each of these hands.
    fn both(&self, person: usize, o: &Seen, hands: &[Holding]) -> [Vec<f64>; 2] {
        let all = self.chances_of_each(&self.spot_part(&o.situation, person), hands, !o.facts.free(), o.facts.can_raise);
        [0, 2].map(|which: usize| all.iter().map(|p| (p[which] as f64).max(LEAST)).collect())
    }

    /// The chances of folding and of raising before the flop, by starting hand.
    pub(crate) fn both_before(&self, person: usize, o: &Seen) -> [Vec<f64>; 2] {
        self.both(person, o, starts())
    }

    /// Multiplies each hand's weight by the chance that this person does `o` with it on board `b`.
    pub fn weigh(&self, person: usize, o: &Seen, b: &OnBoard, weights: &mut [f64]) {
        b.spread(&self.alike(person, o, b), weights);
    }

    /// The chances of the four actions with a hand ([`holding`]).
    pub(crate) fn chances_at(&self, person: usize, s: &State, h: &Holding) -> [f64; 4] {
        let legal = s.legal_actions();
        let [fold, stay, raise] = self.chances(&self.spot_part(&situation(s), person), h, !legal.check, legal.raise.is_some());
        let [fold, stay, raise] = [fold, stay, raise].map(|x| x as f64);
        if legal.check { [0.0, stay, 0.0, raise] } else { [fold, 0.0, stay, raise] }
    }

    /// What the person does with a hand ([`holding`]).
    pub(crate) fn act(&self, person: usize, s: &State, f: &Facts, h: &Holding, dice: &mut Dice) -> Action {
        let legal = s.legal_actions();
        let spot = self.spot_part(&situation(s), person);
        let [fold, stay, _] = self.chances(&spot, h, !legal.check, legal.raise.is_some());
        let x = dice.unit() as f32;
        if x < fold {
            Action::Fold
        } else if x - fold < stay || legal.raise.is_none() {
            crate::spot::check_or_call(f)
        } else {
            self.sizes.raise(s, f, dice)
        }
    }
}

/// Random hands a hand is compared with in a play-out.
const GUESSES: usize = 80;

/// The share of other hands beaten, from a few random ones.
fn guess(hand: [Card; 2], board: &[Card], dice: &mut Dice) -> f32 {
    Laid::out(board).beaten::<GUESSES>(hand, mask(&hand) | mask(board), dice) as f32 / GUESSES as f32
}

/// A hand as the network sees it. After the flop its place is guessed from [`GUESSES`] random hands.
pub(crate) fn holding(hand: [Card; 2], board: &[Card], dice: &mut Dice) -> Holding {
    if board.is_empty() {
        before(hand)
    } else {
        after(guess(hand, board, dice), kind(hand, board))
    }
}

pub(crate) fn before(hand: [Card; 2]) -> Holding {
    let starts = Starts::get();
    let (a, b) = ((hand[0] / 4) as f32, (hand[1] / 4) as f32);
    let (high, low) = (a.max(b), a.min(b));
    let place = 1.0 - starts.place[starts.at(hand)] as f32;
    Holding::of([
        (0, 1.0),
        (1, one(high == low)),
        (2, one(hand[0] % 4 == hand[1] % 4)),
        (3, high / 12.0),
        (4, low / 12.0),
        (5, (high - low) / 12.0),
        (6, place),
        (7, place * place * place),
        (8, one(high - low <= 2.0 && high != low)),
        (9, if high == low { high / 12.0 } else { 0.0 }),
    ])
}

pub(crate) fn after(place: f32, kind: u8) -> Holding {
    Holding::of([(10, place), (11, place * place * place), (12, (place - 0.5).abs() * 2.0), (13 + kind as usize, 1.0)])
}

/// By starting hand, a hand that stands for it.
fn starts() -> &'static [Holding] {
    static ALL: OnceLock<Vec<Holding>> = OnceLock::new();
    ALL.get_or_init(|| Starts::get().stands.iter().map(|h| before(*h)).collect())
}

fn one(yes: bool) -> f32 {
    yes as u8 as f32
}

/// What everybody at the table can see, for the player to act.
pub fn situation(s: &State) -> Situation {
    let mut x = [0f32; SPOT];
    let p = s.current_player().expect("somebody is to act");
    let n = s.num_players();
    let bb = s.big_blind() as f32;
    let street = s.street();
    let after_flop = street != Street::Preflop;
    let owed = (s.max_bet() - s.bets()[p]).min(s.stacks()[p]) as f32;
    let pot = s.pot() as f32;
    let stack = s.stacks()[p] as f32;
    x[street.index()] = 1.0;
    x[4] = owed / (pot + owed).max(1.0);
    x[5] = owed / stack.max(1.0);
    x[6] = (pot / bb).max(0.1).ln() / 4.0;

    let others = || (1..n).map(|k| (p + k) % n).filter(|&q| !s.is_folded(q));
    let live = others().count();
    let deepest = others().map(|q| s.stacks()[q] as f32).fold(0.0, f32::max);
    // Who still acts after this player on this street if nobody raises.
    let settled = |q: usize| {
        s.bets()[q] >= s.max_bet() && s.history().iter().any(|m| m.street == street && m.seat as usize == q)
    };
    let behind = others().filter(|&q| !s.is_all_in(q) && !settled(q)).count();
    x[7] = (deepest.min(stack) / pot.max(1.0) + 0.05).ln() / 3.0;
    x[8 + live.clamp(1, 5) - 1] = 1.0;
    x[13] = behind as f32 / 5.0;
    x[14 + ((p + n - s.button()) % n).min(5)] = 1.0;

    let (mut limps, mut mine, mut theirs, mut in_it) = (0, 0, 0, false);
    // Raises, calls and checks of the street; the last raise's step in big blinds and as a multiple
    // of the bet before (kept while the next street has seen nothing but checks).
    let (mut raises, mut called, mut checks, mut step, mut times) = (0, 0, 0, 0f32, 0f32);
    let mut top = bb;
    // Who raised last, on this street or before, and before this street began.
    let (mut leader, mut led) = (None, None);
    let mut at = Street::Preflop;
    for m in s.history() {
        if m.street != at {
            at = m.street;
            led = leader;
            (raises, called, checks, top) = (0, 0, 0, 0.0);
        }
        let me = m.seat as usize == p;
        match m.action {
            Action::RaiseTo(to) => {
                raises += 1;
                called = 0;
                *if me { &mut mine } else { &mut theirs } += 1;
                leader = Some(me);
                step = (to as f32 - top) / bb;
                times = to as f32 / top.max(bb);
                top = to as f32;
            }
            Action::Call => {
                *if at == Street::Preflop && raises == 0 { &mut limps } else { &mut called } += 1;
                in_it |= me;
            }
            Action::Check => checks += 1,
            Action::Fold => {}
        }
    }
    if at != street {
        led = leader;
        (raises, called, checks, step, times) = (0, 0, 0, 0.0, 0.0);
    }
    let few = |n: i32, most: i32| n.min(most) as f32 / 2.0;
    x[20 + raises.min(3)] = 1.0;
    x[24] = few(called, 3);
    x[25] = few(limps, 4);
    x[26] = few(mine, 4);
    x[27] = few(theirs, 5);
    x[28] = one(in_it);
    x[29] = one(after_flop && led == Some(true));
    x[30] = one(after_flop && led != Some(true) && raises == 0);
    x[31] = few(checks, 4);
    x[32] = (step + 0.3).max(0.1).ln() / 3.0;
    x[33] = times.min(12.0) / 5.0;
    x[34] = owed / bb / 20.0;
    x[35] = one(owed <= 0.0);
    let board = s.board();
    if let Some((&last, before)) = board.split_last() {
        let mut suits = [0u8; 4];
        let mut ranks = [0u8; 13];
        for &c in board {
            suits[(c % 4) as usize] += 1;
            ranks[(c / 4) as usize] += 1;
        }
        let suited = suits.into_iter().max().expect("four suits");
        let close = (0..9).map(|r| ranks[r..r + 5].iter().filter(|&&k| k > 0).count()).max();
        x[36] = one(suited >= 3);
        x[37] = one(suited == 2);
        x[38] = one(ranks.iter().any(|&r| r >= 2));
        x[39] = board.iter().map(|c| c / 4).max().expect("a board") as f32 / 12.0;
        x[40] = close.expect("nine places") as f32 / 5.0;
        if board.len() > 3 {
            // What the last card changed: a pair on the board, a third of a suit, a new high card.
            x[41] = one(ranks[(last / 4) as usize] >= 2);
            x[42] = one(suits[(last % 4) as usize] >= 3);
            x[43] = one(before.iter().all(|c| c / 4 < last / 4));
        }
    }
    x
}

#[cfg(test)]
mod tests {
    use super::*;

    /// However many hands go through at once, and however wide the processor counts: the same answers, bit for bit.
    #[test]
    fn hands_side_by_side_get_the_answers_they_get_alone() {
        let doubles = Doubles::from_bytes(include_bytes!("../data/doubles.bin")).expect("the file in the repo is whole");
        let mut dice = Dice::new(1_320_325);
        let bits = |z: [f32; 3]| z.map(f32::to_bits);
        for n in 0..300 {
            let spot: Situation = std::array::from_fn(|_| if dice.below(3) == 0 { 2.0 * dice.unit() as f32 - 0.5 } else { 0.0 });
            let part = doubles.spot_part(&spot, n % doubles.len());
            let mut slow: [f32; FIRST] = *doubles.net.first.first_chunk().unwrap();
            spot.iter().zip(&doubles.net.spot).for_each(|(&x, w)| add(&mut slow, x, w));
            doubles.people[n % doubles.len()].0.iter().zip(&doubles.net.style).for_each(|(&x, w)| add(&mut slow, x, w));
            assert_eq!(part.map(f32::to_bits), slow.map(f32::to_bits));
            let hands: Vec<Holding> = match n % 2 {
                0 => (0..7).map(|_| before(dice.hand(0))).collect(),
                _ => (0..7).map(|k| after(if k == 0 { 0.0 } else { dice.unit() as f32 }, dice.below(KINDS) as u8)).collect(),
            };
            let alone: Vec<[f32; 3]> = hands.iter().map(|h| doubles.net.answers_anywhere(&part, h)).collect();
            assert_eq!(doubles.net.answers(&part, hands.first_chunk::<4>().unwrap()).map(bits), std::array::from_fn(|k| bits(alone[k])));
            #[cfg(target_arch = "x86_64")]
            if std::arch::is_x86_feature_detected!("avx2") {
                // SAFETY: the processor has AVX2, asked for one line above.
                let by_eight = unsafe { by_eight::answers(&doubles.net, &part, hands.first_chunk::<7>().unwrap()) };
                assert_eq!(by_eight.map(bits), std::array::from_fn(|k| bits(alone[k])));
            }
            for (can_fold, can_raise) in [(true, true), (false, true), (true, false)] {
                let all = doubles.chances_of_each(&part, &hands, can_fold, can_raise);
                for (h, p) in hands.iter().zip(all) {
                    assert_eq!(bits(p), bits(doubles.chances(&part, h, can_fold, can_raise)));
                    assert!((p[0] == 0.0) == !can_fold && (p[2] == 0.0) == !can_raise && (p.iter().sum::<f32>() - 1.0).abs() < 1e-5);
                }
            }
        }
    }
}
