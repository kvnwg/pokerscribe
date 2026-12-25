//! Training by self-play: Monte Carlo CFR with sampled opponents, on four threads that share one table.
//! Now and then a seat plays loosely on purpose, so that the bot also meets limpers and callers.
use crate::cards::*;
use crate::game::*;
use crate::groups::*;
use std::cell::UnsafeCell;
use std::collections::HashMap;
use std::io::{Read, Write};
use std::sync::atomic::*;

const SLOTS: usize = 1 << 21;
#[repr(C)]
#[derive(Clone, Copy)]
pub struct Cell {
    regret: [f32; MOVES],
    sum: [f32; MOVES],
}
/// The shared table. Threads write without locks; a lost update now and then does no harm.
struct Table {
    keys: Vec<AtomicU64>,
    place: Vec<AtomicU32>,
    cells: UnsafeCell<Vec<Cell>>,
    used: AtomicUsize,
}
unsafe impl Sync for Table {}

fn width(key_street: u8) -> usize {
    if key_street == 0 { 169 } else { GROUPS }
}

impl Table {
    fn new(cells: usize) -> Table {
        let mut v: Vec<Cell> = Vec::new();
        // zeroed memory from the system, touched only when used
        unsafe {
            let layout = std::alloc::Layout::array::<Cell>(cells).unwrap();
            let p = std::alloc::alloc_zeroed(layout) as *mut Cell;
            assert!(!p.is_null());
            drop(std::mem::replace(&mut v, Vec::from_raw_parts(p, cells, cells)));
        }
        Table {
            keys: (0..SLOTS).map(|_| AtomicU64::new(0)).collect(),
            place: (0..SLOTS).map(|_| AtomicU32::new(u32::MAX)).collect(),
            cells: UnsafeCell::new(v),
            used: AtomicUsize::new(0),
        }
    }
    #[inline]
    fn row(&self, key: u64, street: u8) -> usize {
        let mut i = (key.wrapping_mul(0x9E37_79B9_7F4A_7C15) >> 43) as usize;
        loop {
            let k = self.keys[i].load(Ordering::Acquire);
            if k == key {
                loop {
                    let p = self.place[i].load(Ordering::Acquire);
                    if p != u32::MAX {
                        return p as usize;
                    }
                    std::hint::spin_loop();
                }
            }
            if k == 0 {
                match self.keys[i].compare_exchange(0, key, Ordering::AcqRel, Ordering::Acquire) {
                    Ok(_) => {
                        let p = self.used.fetch_add(width(street), Ordering::Relaxed);
                        assert!(p + 256 < unsafe { (*self.cells.get()).len() }, "table full");
                        self.place[i].store(p as u32, Ordering::Release);
                        return p;
                    }
                    Err(_) => continue,
                }
            }
            i = (i + 1) & (SLOTS - 1);
        }
    }
    #[allow(clippy::mut_from_ref)]
    #[inline]
    fn cell(&self, i: usize) -> &mut Cell {
        unsafe { (&mut *self.cells.get()).get_unchecked_mut(i) }
    }
}

pub struct Deal {
    pub hole: [[u8; 2]; N],
    pub board: [u8; 5],
    pub strength: [u32; N],
    /// per street and seat
    pub group: [[u16; N]; 4],
}
impl Deal {
    pub fn new(t: &Tables, rng: &mut Rng) -> Deal {
        let mut used = 0u64;
        let mut draw = || loop {
            let c = rng.below(52);
            if used >> c & 1 == 0 {
                used |= 1 << c;
                return c as u8;
            }
        };
        let hole = std::array::from_fn(|_| [draw(), draw()]);
        let board = std::array::from_fn(|_| draw());
        Deal::of(t, hole, board)
    }
    pub fn of(t: &Tables, hole: [[u8; 2]; N], board: [u8; 5]) -> Deal {
        let mask = board.iter().fold(0u64, |m, &c| m | 1 << c);
        let found = [t.boards.find(&board[..3]), t.boards.find(&board[..4]), t.boards.find(&board)];
        let ids: [usize; N] = hole.map(|[a, b]| t.combos.of(a, b));
        let group = std::array::from_fn(|s| {
            ids.map(|h| if s == 0 { t.combos.class[h] as u16 } else { t.at(s, found[s - 1], h) as u16 })
        });
        Deal { hole, board, strength: ids.map(|h| t.eval.rank(t.combos.mask[h] | mask)), group }
    }
}

fn match_regrets(c: &Cell, menu: &[Option<Act>; MOVES]) -> [f32; MOVES] {
    let mut p = [0f32; MOVES];
    let mut sum = 0.0;
    let mut n = 0;
    for k in 0..MOVES {
        if menu[k].is_some() {
            n += 1;
            p[k] = c.regret[k].max(0.0);
            sum += p[k];
        }
    }
    for k in 0..MOVES {
        p[k] = if sum > 1e-6 { p[k] / sum } else if menu[k].is_some() { 1.0 / n as f32 } else { 0.0 };
    }
    p
}

struct Walk<'a> {
    table: &'a Table,
    deal: Deal,
    me: usize,
    loose: u8,
    rng: Rng,
    prune: bool,
    weight: f32,
    nodes: u64,
}
const START: [i32; N] = [STACK; N];
/// Regrets are kept above this many big blinds below zero.
const FLOOR: f32 = -3000.0;

impl Walk<'_> {
    fn walk(&mut self, h: &Hand) -> f32 {
        if h.over {
            return h.result(self.me, &self.deal.strength, &START) / BB as f32;
        }
        let i = h.actor as usize;
        if h.folded >> self.me & 1 == 1 {
            return -(STACK - h.stacks[self.me]) as f32 / BB as f32;
        }
        self.nodes += 1;
        let loose = self.loose >> i & 1 == 1;
        let stretch = if loose { (-1.05 + 2.0 * self.rng.f()).exp() } else { 0.8 + 0.45 * self.rng.f() };
        let mut menu = h.menu(stretch);
        let at = self.table.row(h.situation(), h.street) + self.deal.group[h.street as usize][i] as usize;
        let cell = self.table.cell(at);
        let p = match_regrets(cell, &menu);
        if i == self.me {
            let mut value = [0f32; MOVES];
            let mut mean = 0.0;
            let mut seen = [false; MOVES];
            for k in 0..MOVES {
                if let Some(a) = menu[k] {
                    if self.prune && h.street < 3 && p[k] == 0.0 && cell.regret[k] < 0.4 * FLOOR && k > 0 {
                        continue;
                    }
                    let mut next = *h;
                    next.apply(a);
                    value[k] = self.walk(&next);
                    mean += p[k] * value[k];
                    seen[k] = true;
                }
            }
            let cell = self.table.cell(at);
            for k in 0..MOVES {
                if seen[k] {
                    cell.regret[k] = (cell.regret[k] + value[k] - mean).max(FLOOR);
                }
            }
            return mean;
        }
        let mut q = p;
        if loose {
            menu[1] = Some(Act::Call);
            // half its own play, half: mostly call, sometimes raise, seldom fold
            let style = [0.25, 0.58, 0.06, 0.05, 0.02, 0.04];
            let all: f32 = (0..MOVES).filter(|&k| menu[k].is_some()).map(|k| style[k]).sum();
            for k in 0..MOVES {
                q[k] = 0.5 * p[k] + if menu[k].is_some() { 0.5 * style[k] / all } else { 0.0 };
            }
        } else {
            for k in 0..MOVES {
                cell.sum[k] += self.weight * p[k];
            }
        }
        let mut x = self.rng.f();
        let mut pick = 1;
        for k in 0..MOVES {
            if menu[k].is_some() {
                pick = k;
                x -= q[k];
                if x < 0.0 {
                    break;
                }
            }
        }
        let mut next = *h;
        next.apply(menu[pick].unwrap());
        self.walk(&next)
    }
}

pub fn train(groups: &str, out: &str, minutes: f64, seed: u64) {
    let t = Tables::load(groups);
    let table = Table::new(420_000_000 / 2);
    let rounds = AtomicU64::new(0);
    let nodes = AtomicU64::new(0);
    let begin = std::time::Instant::now();
    let stop = AtomicBool::new(false);
    // Linear weights through occasional shrinking, in the first half
    let pause = AtomicBool::new(false);
    let waiting = AtomicUsize::new(0);
    std::thread::scope(|s| {
        for th in 0..4u64 {
            let (t, table, rounds, nodes, stop, pause, waiting) = (&t, &table, &rounds, &nodes, &stop, &pause, &waiting);
            s.spawn(move || {
                let mut rng = Rng::new(seed * 1000 + th);
                while !stop.load(Ordering::Relaxed) {
                    if pause.load(Ordering::Acquire) {
                        waiting.fetch_add(1, Ordering::AcqRel);
                        while pause.load(Ordering::Acquire) {
                            std::thread::sleep(std::time::Duration::from_millis(1));
                        }
                        waiting.fetch_sub(1, Ordering::AcqRel);
                    }
                    let warm = rounds.load(Ordering::Relaxed) > 20_000_000;
                    let mut n = 0;
                    for _ in 0..200 {
                        let mut loose = 0;
                        for j in 0..N {
                            if rng.f() < 0.07 {
                                loose |= 1 << j;
                            }
                        }
                        let deal = Deal::new(t, &mut rng);
                        let mut w = Walk { table, deal, me: 0, loose: 0, rng: Rng::new(rng.next()), prune: false, weight: 1.0, nodes: 0 };
                        for me in 0..N {
                            w.me = me;
                            w.loose = loose & !(1 << me);
                            w.prune = warm && w.rng.f() < 0.95;
                            w.walk(&Hand::new(START));
                        }
                        n += w.nodes;
                    }
                    rounds.fetch_add(200, Ordering::Relaxed);
                    nodes.fetch_add(n, Ordering::Relaxed);
                }
            });
        }
        let total = minutes * 60.0;
        let step = total / 60.0;
        let mut k = 0;
        loop {
            std::thread::sleep(std::time::Duration::from_millis(500));
            let e = begin.elapsed().as_secs_f64();
            if e >= step * (k + 1) as f64 {
                k += 1;
                eprintln!("{:.0}s rounds {:.1}M nodes {:.0}M rows {} cells {:.1}M", e, rounds.load(Ordering::Relaxed) as f64 / 1e6, nodes.load(Ordering::Relaxed) as f64 / 1e6,
                    table.keys.iter().filter(|k| k.load(Ordering::Relaxed) != 0).count(), table.used.load(Ordering::Relaxed) as f64 / 1e6);
                if k <= 40 {
                    pause.store(true, Ordering::Release);
                    while waiting.load(Ordering::Acquire) < 4 {
                        std::thread::sleep(std::time::Duration::from_millis(1));
                    }
                    let d = k as f32 / (k + 1) as f32;
                    let used = table.used.load(Ordering::Relaxed);
                    let cells = unsafe { &mut (&mut *table.cells.get())[..used] };
                    std::thread::scope(|s| {
                        for part in cells.chunks_mut(used / 4 + 1) {
                            s.spawn(move || part.iter_mut().for_each(|c| {
                                c.regret.iter_mut().for_each(|x| *x *= d);
                                c.sum.iter_mut().for_each(|x| *x *= d);
                            }));
                        }
                    });
                    pause.store(false, Ordering::Release);
                    while waiting.load(Ordering::Acquire) > 0 {
                        std::thread::yield_now();
                    }
                }
                if k % 10 == 0 && e < total {
                    save(&table, &format!("{out}.part"));
                }
            }
            if e >= total {
                stop.store(true, Ordering::Relaxed);
                break;
            }
        }
    });
    save(&table, out);
    eprintln!("done: {} rounds", rounds.load(Ordering::Relaxed));
}

/// Everything counted in training: the rows' keys, then six sums for every hand group.
fn save(table: &Table, path: &str) {
    let mut rows: Vec<(u64, usize)> = (0..SLOTS).filter_map(|i| {
        let k = table.keys[i].load(Ordering::Relaxed);
        (k != 0).then(|| (k, table.place[i].load(Ordering::Relaxed) as usize))
    }).collect();
    rows.sort_unstable();
    let mut f = std::io::BufWriter::new(std::fs::File::create(path).unwrap());
    f.write_all(&(rows.len() as u64).to_le_bytes()).unwrap();
    rows.iter().for_each(|r| f.write_all(&r.0.to_le_bytes()).unwrap());
    for (k, p) in rows {
        for g in 0..width(street_of(k)) {
            table.cell(p + g).sum.iter().for_each(|x| f.write_all(&x.to_le_bytes()).unwrap());
        }
    }
}

/// Makes the bot's file from the counts: how many rows; each row's key; then its chances, a byte a
/// move in steps of 2 percent, one hand group after the other. Rows seen fewer than `seen` times are left out. A group seen
/// fewer than `few` times borrows from the groups of the row whose plain chance is closest to its own.
pub fn export(groups: &str, from: &str, to: &str, seen: f32, few: f32) {
    let t = Tables::load(groups);
    let mut f = std::io::BufReader::with_capacity(1 << 20, std::fs::File::open(from).unwrap());
    let mut b8 = [0; 8];
    f.read_exact(&mut b8).unwrap();
    let keys: Vec<u64> = (0..u64::from_le_bytes(b8)).map(|_| {
        f.read_exact(&mut b8).unwrap();
        u64::from_le_bytes(b8)
    }).collect();
    let near: Vec<Vec<Vec<usize>>> = (0..3).map(|s| (0..GROUPS).map(|g| {
        let mut v: Vec<usize> = (0..GROUPS).collect();
        let m = &t.mean[s];
        v.sort_by(|&a, &b| (m[a] - m[g]).abs().total_cmp(&(m[b] - m[g]).abs()));
        v
    }).collect()).collect();
    let mut count = [[0usize; 4]; 8];
    let (mut kept, mut body) = (vec![], vec![]);
    for k in keys {
        let s = street_of(k);
        let mut raw = vec![0; width(s) * MOVES * 4];
        f.read_exact(&mut raw).unwrap();
        let sum: Vec<f32> = raw.chunks(4).map(|b| f32::from_le_bytes(b.try_into().unwrap())).collect();
        let all: f32 = sum.iter().sum();
        let c = &mut count[(k >> 61) as usize];
        for (i, x) in [0.0, seen, 1e4, 1e5].iter().enumerate() {
            c[i] += usize::from(all >= *x);
        }
        // the river between two players is always solved on the spot
        if all < seen || k >> 61 == 7 {
            continue;
        }
        kept.push(k);
        for g in 0..width(s) {
            let mut v: [f32; MOVES] = sum[g * MOVES..][..MOVES].try_into().unwrap();
            if s > 0 && v.iter().sum::<f32>() < few {
                for &o in &near[s as usize - 1][g][1..] {
                    (0..MOVES).for_each(|m| v[m] += sum[o * MOVES + m]);
                    if v.iter().sum::<f32>() >= few {
                        break;
                    }
                }
            }
            let n: f32 = v.iter().sum();
            body.extend(v.map(|x| if n < 3.0 { 0 } else { 5 * (51.0 * x / n).round() as u8 }));
        }
    }
    println!("rows: all, kept, seen 10,000 and 100,000 times; before the flop, -, then flop turn river, many and two players:\n{count:?}");
    let mut out = (kept.len() as u64).to_le_bytes().to_vec();
    kept.iter().for_each(|k| out.extend(k.to_le_bytes()));
    out.extend(body);
    std::fs::write(to, out).unwrap();
}

/// A key carries its street in the two top bits.
pub fn street_of(key: u64) -> u8 {
    (key >> 62) as u8
}

pub struct Policy {
    rows: HashMap<u64, usize>,
    body: Vec<u8>,
}
impl Policy {
    pub fn load(path: &str) -> Policy {
        let f = std::fs::read(path).unwrap_or_else(|e| panic!("{path}: {e}"));
        let n = u64::from_le_bytes(f[..8].try_into().unwrap()) as usize;
        let mut rows = HashMap::with_capacity(n);
        let mut at = 0;
        for k in 0..n {
            let key = u64::from_le_bytes(f[8 + 8 * k..16 + 8 * k].try_into().unwrap());
            rows.insert(key, at);
            at += width(street_of(key)) * MOVES;
        }
        let body = f[8 + 8 * n..].to_vec();
        assert_eq!(body.len(), at);
        Policy { rows, body }
    }
    /// The chances of every hand group in a situation.
    pub fn row(&self, key: u64) -> Option<&[u8]> {
        let &a = self.rows.get(&key)?;
        Some(&self.body[a..a + width(street_of(key)) * MOVES])
    }
    pub fn len(&self) -> usize {
        self.rows.len()
    }
}
