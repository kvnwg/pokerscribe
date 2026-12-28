//! Card groups after the flop. A hand is described by its chance against eight kinds of starting
//! hands, and by how its final strength is spread over the cards to come; k-means puts alike hands together.
//! With 200 groups the file is the sealed bot's, byte for byte.
use crate::cards::*;
use std::io::{Read, Write};
use std::sync::atomic::{AtomicUsize, Ordering};
use std::sync::Mutex;

/// No group: a card of the hand is taken.
pub const NONE: u16 = u16::MAX;
const KINDS: usize = 8;
const SPREAD: usize = 7;
const DIM: usize = 16;
type Point = [f32; DIM];

pub struct Tables {
    pub eval: Eval,
    pub combos: Combos,
    pub boards: Boards,
    /// How many groups a street has.
    pub groups: usize,
    group: [Rows; 3],
    /// Each group's mean chance against a random hand.
    pub mean: [Vec<f32>; 3],
}

/// The group of every hand on every board: a byte each up to 254 groups, two above.
enum Rows {
    Small(Vec<u8>),
    Large(Vec<u8>),
}

/// Eight kinds of starting hands that meet a board differently.
fn kind([a, b]: [u8; 2]) -> usize {
    let (hi, lo, suited) = (a.max(b) / 4, a.min(b) / 4, a % 4 == b % 4);
    match () {
        _ if hi == lo && hi >= 8 => 0,
        _ if hi == lo => 1,
        _ if hi >= 11 && lo >= 9 => 2,
        _ if hi == 12 && suited => 3,
        _ if lo >= 7 => 4,
        _ if suited && hi - lo <= 2 && hi >= 3 => 5,
        _ if suited || hi >= 11 => 6,
        _ => 7,
    }
}

/// For each hand on a full board its chance against every kind, and against all hands (last).
fn river_points(t: (&Eval, &Combos), kinds: &[u8], board: u64, out: &mut [[f32; KINDS + 1]], order: &mut Vec<(u32, u16)>) {
    let (eval, combos) = t;
    order.clear();
    for h in 0..1326 {
        if combos.mask[h] & board == 0 {
            order.push((eval.rank(combos.mask[h] | board), h as u16));
        }
    }
    order.sort_unstable();
    let mut total = [0f32; KINDS];
    let mut card = [[0f32; KINDS]; 52];
    for &(_, h) in order.iter() {
        let k = kinds[h as usize] as usize;
        total[k] += 1.0;
        for c in combos.cards[h as usize] {
            card[c as usize][k] += 1.0;
        }
    }
    let mut below = [0f32; KINDS];
    let mut bcard = [[0f32; KINDS]; 52];
    let mut i = 0;
    while i < order.len() {
        let mut j = i;
        while j < order.len() && order[j].0 == order[i].0 {
            j += 1;
        }
        let mut same = [0f32; KINDS];
        let mut scard = [[0f32; KINDS]; 52];
        for &(_, h) in &order[i..j] {
            let k = kinds[h as usize] as usize;
            same[k] += 1.0;
            for c in combos.cards[h as usize] {
                scard[c as usize][k] += 1.0;
            }
        }
        for &(_, h) in &order[i..j] {
            let [a, b] = combos.cards[h as usize].map(|c| c as usize);
            let own = kinds[h as usize] as usize;
            let o = &mut out[h as usize];
            let (mut wa, mut na) = (0.0, 0.0);
            for k in 0..KINDS {
                let me = f32::from(k == own);
                let n = total[k] - card[a][k] - card[b][k] + me;
                let w = below[k] - bcard[a][k] - bcard[b][k] + 0.5 * (same[k] - scard[a][k] - scard[b][k] + me);
                o[k] = if n > 0.0 { w / n } else { 0.5 };
                wa += w;
                na += n;
            }
            o[KINDS] = wa / na;
        }
        for &(_, h) in &order[i..j] {
            let k = kinds[h as usize] as usize;
            below[k] += 1.0;
            for c in combos.cards[h as usize] {
                bcard[c as usize][k] += 1.0;
            }
        }
        i = j;
    }
}

fn points_of(t: (&Eval, &Combos), kinds: &[u8], board: u64, out: &mut Vec<(Point, f32)>) {
    let missing = 5 - board.count_ones();
    let mut order = Vec::with_capacity(1326);
    let mut one = vec![[0f32; KINDS + 1]; 1326];
    let mut sum = vec![[0f32; DIM + 1]; 1326];
    let mut n = vec![0f32; 1326];
    let mut add = |full: u64| {
        river_points(t, kinds, full, &mut one, &mut order);
        for &(_, h) in &order {
            let (h, o) = (h as usize, &one[h as usize]);
            let s = &mut sum[h];
            for k in 0..KINDS {
                s[k] += o[k];
            }
            let e = o[KINDS];
            for k in 0..SPREAD {
                // how often the final chance ends above 1/8, 2/8, ...
                s[KINDS + k] += f32::from(e > (k + 1) as f32 / 8.0);
            }
            s[DIM] += e;
            n[h] += 1.0;
        }
    };
    match missing {
        0 => add(board),
        1 => (0..52).filter(|c| board >> c & 1 == 0).for_each(|c| add(board | 1 << c)),
        _ => {
            for a in 0..52 {
                for b in 0..a {
                    if board & (1 << a | 1 << b) == 0 {
                        add(board | 1 << a | 1 << b);
                    }
                }
            }
        }
    }
    out.clear();
    for h in 0..1326 {
        let mut p = [0f32; DIM];
        if n[h] > 0.0 {
            for k in 0..DIM {
                p[k] = sum[h][k] / n[h];
            }
            for x in &mut p[KINDS..] {
                *x *= if missing == 0 { 0.0 } else { 0.7 };
            }
            p[DIM - 1] = 2.0 * sum[h][DIM] / n[h]; // the plain chance counts more
        }
        out.push((p, if n[h] > 0.0 { sum[h][DIM] / n[h] } else { -1.0 }));
    }
}

fn nearest(p: &Point, centres: &[Point]) -> (usize, f32) {
    let (mut best, mut at) = (f32::MAX, 0);
    for (i, c) in centres.iter().enumerate() {
        let mut d = 0.0;
        for k in 0..DIM {
            let x = p[k] - c[k];
            d += x * x;
        }
        if d < best {
            (best, at) = (d, i);
        }
    }
    (at, best)
}

fn kmeans(points: &[Point], k: usize, rng: &mut Rng) -> Vec<Point> {
    // k-means++ on a part, then plain rounds
    let part = &points[..points.len().min(20_000)];
    let mut centres = vec![part[rng.below(part.len())]];
    let mut d: Vec<f32> = part.iter().map(|p| nearest(p, &centres).1).collect();
    while centres.len() < k {
        let mut x = rng.f() * d.iter().sum::<f32>();
        let i = d.iter().position(|y| { x -= y; x <= 0.0 }).unwrap_or(0);
        centres.push(part[i]);
        let new = [part[i]];
        d.iter_mut().zip(part).for_each(|(d, p)| *d = d.min(nearest(p, &new).1));
    }
    for _ in 0..25 {
        let sums = Mutex::new(vec![([0f64; DIM], 0f64); k]);
        let size = points.len() / 4 + 1;
        std::thread::scope(|s| {
            for part in points.chunks(size) {
                let (centres, sums) = (&centres, &sums);
                s.spawn(move || {
                    let mut mine = vec![([0f64; DIM], 0f64); k];
                    for p in part {
                        let m = &mut mine[nearest(p, centres).0];
                        m.1 += 1.0;
                        for i in 0..DIM {
                            m.0[i] += p[i] as f64;
                        }
                    }
                    let mut all = sums.lock().unwrap();
                    for (a, m) in all.iter_mut().zip(mine) {
                        a.1 += m.1;
                        for i in 0..DIM {
                            a.0[i] += m.0[i];
                        }
                    }
                });
            }
        });
        for (c, (sum, n)) in centres.iter_mut().zip(sums.into_inner().unwrap()) {
            if n > 0.0 {
                for i in 0..DIM {
                    c[i] = ((sum[i] / n) * 1e4).round() as f32 / 1e4; // so that thread order can't matter
                }
            }
        }
    }
    centres
}

/// Runs `f` for every index on four threads and hands out the results in order.
fn parallel<T: Send>(n: usize, f: impl Fn(usize) -> T + Sync) -> Vec<T> {
    let next = AtomicUsize::new(0);
    let out = Mutex::new((0..n).map(|_| None).collect::<Vec<Option<T>>>());
    std::thread::scope(|s| {
        for _ in 0..4 {
            s.spawn(|| loop {
                let i = next.fetch_add(1, Ordering::Relaxed);
                if i >= n {
                    break;
                }
                let r = f(i);
                out.lock().unwrap()[i] = Some(r);
            });
        }
    });
    out.into_inner().unwrap().into_iter().map(|x| x.unwrap()).collect()
}

pub fn build(path: &str, groups: usize) {
    let (eval, combos) = (Eval::new(), Combos::new());
    let boards = Boards::new(&combos);
    let kinds: Vec<u8> = combos.cards.iter().map(|&c| kind(c) as u8).collect();
    let mut file = std::io::BufWriter::new(std::fs::File::create(path).unwrap());
    for s in 0..3 {
        let list = &boards.list[s];
        eprintln!("street {s}: {} boards", list.len());
        let mut rng = Rng::new(77 + s as u64);
        // a sample for the centres
        let picks: Vec<(usize, u64)> = (0..[1755, 2500, 3000][s]).map(|i| (if s == 0 { i } else { rng.below(list.len()) }, rng.next())).collect();
        let kept = parallel(if s == 0 { list.len() } else { 0 }, |i| {
            let mut v = vec![];
            points_of((&eval, &combos), &kinds, list[i], &mut v);
            v
        });
        let sample: Vec<Vec<Point>> = parallel(picks.len(), |i| {
            let (b, seed) = picks[i];
            let mut v = vec![];
            let v = if s == 0 { &kept[b] } else { points_of((&eval, &combos), &kinds, list[b], &mut v); &v };
            let mut r = Rng::new(seed);
            let mut out = vec![];
            while out.len() < 100 {
                let h = r.below(1326);
                if v[h].1 >= 0.0 {
                    out.push(v[h].0);
                }
            }
            out
        });
        let mut sample: Vec<Point> = sample.into_iter().flatten().collect();
        for i in (1..sample.len()).rev() {
            sample.swap(i, rng.below(i + 1));
        }
        let centres = kmeans(&sample, groups, &mut rng);
        eprintln!("  centres done");
        let rows = parallel(list.len(), |i| {
            let mut v = vec![];
            let v = if s == 0 { &kept[i] } else { points_of((&eval, &combos), &kinds, list[i], &mut v); &v };
            let mut sum = vec![(0f64, 0f64); groups];
            let row: Vec<u16> = v.iter().map(|(p, e)| {
                if *e < 0.0 { return NONE; }
                let g = nearest(p, &centres).0;
                sum[g].0 += *e as f64;
                sum[g].1 += 1.0;
                g as u16
            }).collect();
            (row, sum)
        });
        let mut mean = vec![(0f64, 0f64); groups];
        for (row, sum) in &rows {
            let bytes: Vec<u8> = if groups < 255 { row.iter().map(|&g| g as u8).collect() } else { row.iter().flat_map(|g| g.to_le_bytes()).collect() };
            file.write_all(&bytes).unwrap();
            for (m, x) in mean.iter_mut().zip(sum) {
                m.0 += x.0;
                m.1 += x.1;
            }
        }
        for m in mean {
            file.write_all(&((m.0 / m.1.max(1.0)) as f32).to_le_bytes()).unwrap();
        }
    }
}

impl Tables {
    pub fn load(path: &str) -> Result<Tables, String> {
        let (eval, combos) = (Eval::new(), Combos::new());
        let boards = Boards::new(&combos);
        let bad = |e: std::io::Error| format!("{path}: {e}; make it with `quick groups`");
        let mut file = std::fs::File::open(path).map_err(bad)?;
        // The size says how many groups there are: a hand's group on every board, then a number a group and street.
        let size = file.metadata().map_err(bad)?.len() as usize;
        let hands: usize = boards.list.iter().map(|l| l.len() * 1326).sum();
        let wide = usize::from(size >= 2 * hands) + 1;
        let groups = size.checked_sub(wide * hands).map(|x| x / 12).filter(|&g| g > 0 && g * 12 + wide * hands == size && (g < 255) == (wide == 1));
        let groups = groups.ok_or(format!("{path}: {size} bytes, not a file of card groups"))?;
        let mut read = |n: usize| {
            let mut v = vec![0; n];
            file.read_exact(&mut v).map(|()| v)
        };
        let (mut group, mut mean) = (vec![], <[Vec<f32>; 3]>::default());
        for s in 0..3 {
            let rows = read(boards.list[s].len() * 1326 * wide).map_err(bad)?;
            group.push(if wide == 1 { Rows::Small(rows) } else { Rows::Large(rows) });
            mean[s] = read(groups * 4).map_err(bad)?.chunks(4).map(|b| f32::from_le_bytes(b.try_into().unwrap())).collect();
        }
        Ok(Tables { eval, combos, boards, groups, group: group.try_into().ok().expect("three streets"), mean })
    }
    /// The group of a hand on a board of `street` (1 the flop), [`NONE`] where a card is taken.
    #[inline]
    pub fn at(&self, street: usize, found: (usize, usize), hand: usize) -> usize {
        let i = found.0 * 1326 + self.combos.perm[found.1 * 1326 + hand] as usize;
        match &self.group[street - 1] {
            Rows::Small(v) => if v[i] == 255 { NONE as usize } else { v[i] as usize },
            Rows::Large(v) => u16::from_le_bytes([v[2 * i], v[2 * i + 1]]) as usize,
        }
    }
}

#[cfg(test)]
impl Tables {
    /// Card groups by the strength of the hand so far, made in seconds.
    pub fn rough(groups: usize, path: &str) {
        let (eval, combos) = (Eval::new(), Combos::new());
        let boards = Boards::new(&combos);
        let mut out = vec![];
        for list in &boards.list {
            for &board in list {
                let mut order: Vec<(u32, usize)> = (0..1326).filter(|&h| combos.mask[h] & board == 0).map(|h| (eval.rank(combos.mask[h] | board), h)).collect();
                order.sort_unstable();
                let mut row = [255u8; 1326];
                order.iter().enumerate().for_each(|(i, x)| row[x.1] = (i * groups / order.len()) as u8);
                out.extend(row);
            }
            (0..groups).for_each(|g| out.extend(((g as f32 + 0.5) / groups as f32).to_le_bytes()));
        }
        std::fs::write(path, out).unwrap();
    }
    /// The same tables once more.
    pub fn load_same(t: &Tables) -> Tables {
        let copy = |r: &Rows| match r { Rows::Small(v) => Rows::Small(v.clone()), Rows::Large(v) => Rows::Large(v.clone()) };
        let combos = Combos::new();
        Tables { eval: Eval::new(), boards: Boards::new(&combos), combos, groups: t.groups, group: std::array::from_fn(|s| copy(&t.group[s])), mean: t.mean.clone() }
    }
}
