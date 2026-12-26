//! Training by self-play: Monte Carlo CFR with sampled opponents, on four threads that share one table.
//! Now and then a seat plays loosely on purpose, so that the bot also meets limpers and callers.
//! [`Recipe`] switches its parts off or makes it longer; as it stands it is the sealed bot's.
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
    groups: usize,
}
unsafe impl Sync for Table {}

/// How the bot is trained.
#[derive(Clone, Debug)]
pub struct Recipe {
    /// Rounds of six walks each. The sealed bot had 795.7 million, 90 minutes of four cores.
    pub rounds: u64,
    pub seed: u64,
    /// The chance that a seat plays loosely in a hand.
    pub loose: f32,
    /// Every bet is made a little smaller or larger at random.
    pub stretch: bool,
    /// Room for this many hand-and-situation cells, 48 bytes each once used.
    pub cells: usize,
    /// The sums are saved on the way after these sixtieths of the rounds, as `OUT.s5`.
    pub snaps: Vec<usize>,
    /// Minutes between two saved states to go on from (`OUT.state`). 0: none.
    pub keep: f64,
}
impl Default for Recipe {
    fn default() -> Recipe {
        Recipe { rounds: 795_700_000, seed: 7, loose: 0.07, stretch: true, cells: 210_000_000, snaps: vec![], keep: 0.0 }
    }
}

fn width(key_street: u8, groups: usize) -> usize {
    if key_street == 0 { 169 } else { groups }
}

impl Table {
    fn new(cells: usize, groups: usize) -> Table {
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
            groups,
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
                        let p = self.used.fetch_add(width(street, self.groups), Ordering::Relaxed);
                        assert!(p + self.groups.max(169) < unsafe { (*self.cells.get()).len() }, "table full");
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
    stretch: bool,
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
        let stretch = if self.stretch { stretch } else { 1.0 };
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

/// Trains by `recipe` and writes the sums to `out`, for [`export`]. It goes on from `OUT.state` if that is there.
pub fn train(groups: &str, out: &str, recipe: &Recipe) -> Result<(), String> {
    let t = Tables::load(groups)?;
    let mut table = Table::new(recipe.cells, t.groups);
    let state = format!("{out}.state");
    let (mut k, had, before) = if std::path::Path::new(&state).exists() { table.go_on(&state).map_err(|e| format!("{state}: {e}"))? } else { (0, 0, 0) };
    let table = table;
    let rounds = AtomicU64::new(had);
    let nodes = AtomicU64::new(0);
    let begin = std::time::Instant::now();
    let stop = AtomicBool::new(false);
    // Linear weights through occasional shrinking, in the first two thirds
    let pause = AtomicBool::new(false);
    let waiting = AtomicUsize::new(0);
    std::thread::scope(|s| {
        for th in 0..4u64 {
            let (t, table, rounds, nodes, stop, pause, waiting) = (&t, &table, &rounds, &nodes, &stop, &pause, &waiting);
            s.spawn(move || {
                let mut rng = Rng::new(recipe.seed * 1000 + th + 1_000_000_007 * before);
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
                            if rng.f() < recipe.loose {
                                loose |= 1 << j;
                            }
                        }
                        let deal = Deal::new(t, &mut rng);
                        let mut w = Walk { table, deal, me: 0, loose: 0, rng: Rng::new(rng.next()), prune: false, stretch: recipe.stretch, weight: 1.0, nodes: 0 };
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
        let step = recipe.rounds as f64 / 60.0;
        let mut kept = std::time::Instant::now();
        while k < 60 {
            std::thread::sleep(std::time::Duration::from_millis(200));
            if (rounds.load(Ordering::Relaxed) as f64) < step * (k + 1) as f64 {
                continue;
            }
            k += 1;
            eprintln!("{k}/60 {:.0}s rounds {:.1}M nodes {:.0}M rows {} cells {:.1}M", begin.elapsed().as_secs_f64(), rounds.load(Ordering::Relaxed) as f64 / 1e6, nodes.load(Ordering::Relaxed) as f64 / 1e6,
                table.keys.iter().filter(|k| k.load(Ordering::Relaxed) != 0).count(), table.used.load(Ordering::Relaxed) as f64 / 1e6);
            let snap = recipe.snaps.contains(&k) && k < 60;
            let keep = k < 60 && recipe.keep > 0.0 && kept.elapsed().as_secs_f64() > 60.0 * recipe.keep;
            if k > 40 && !snap && !keep {
                continue;
            }
            pause.store(true, Ordering::Release);
            while waiting.load(Ordering::Acquire) < 4 {
                std::thread::sleep(std::time::Duration::from_millis(1));
            }
            if snap {
                save(&table, &format!("{out}.s{k}"));
            }
            if k <= 40 {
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
            }
            if keep {
                table.keep(&state, k, rounds.load(Ordering::Relaxed), before + 1).expect("the state is saved");
                kept = std::time::Instant::now();
            }
            pause.store(false, Ordering::Release);
            while waiting.load(Ordering::Acquire) > 0 {
                std::thread::yield_now();
            }
        }
        stop.store(true, Ordering::Relaxed);
    });
    save(&table, out);
    let _ = std::fs::remove_file(&state);
    eprintln!("done: {} rounds", rounds.load(Ordering::Relaxed));
    Ok(())
}

impl Table {
    /// The used cells as bytes.
    fn bytes(&self) -> &mut [u8] {
        let used = self.used.load(Ordering::Relaxed);
        // Cells are plain numbers without gaps, and nobody else writes while the threads wait.
        unsafe { std::slice::from_raw_parts_mut((*self.cells.get()).as_mut_ptr().cast(), used * std::mem::size_of::<Cell>()) }
    }
    /// Everything, to go on from: the step, the rounds, how often it has gone on, the rows and the cells.
    fn keep(&self, path: &str, k: usize, rounds: u64, before: u64) -> std::io::Result<()> {
        let new = format!("{path}.new");
        let mut f = std::io::BufWriter::with_capacity(1 << 22, std::fs::File::create(&new)?);
        for x in [k as u64, rounds, before, self.groups as u64, self.used.load(Ordering::Relaxed) as u64] {
            f.write_all(&x.to_le_bytes())?;
        }
        for (key, place) in self.keys.iter().zip(&self.place) {
            f.write_all(&key.load(Ordering::Relaxed).to_le_bytes())?;
            f.write_all(&place.load(Ordering::Relaxed).to_le_bytes())?;
        }
        f.write_all(self.bytes())?;
        f.into_inner().map_err(|e| e.into_error())?.sync_all()?;
        std::fs::rename(new, path)
    }
    fn go_on(&mut self, path: &str) -> std::io::Result<(usize, u64, u64)> {
        let mut f = std::io::BufReader::with_capacity(1 << 22, std::fs::File::open(path)?);
        let mut b = [0; 8];
        let mut word = |f: &mut std::io::BufReader<std::fs::File>| f.read_exact(&mut b).map(|()| u64::from_le_bytes(b));
        let head = [word(&mut f)?, word(&mut f)?, word(&mut f)?, word(&mut f)?, word(&mut f)?];
        let [k, rounds, before, groups, used] = head;
        assert!(groups as usize == self.groups && used as usize <= unsafe { (*self.cells.get()).len() }, "the state is of another recipe");
        for i in 0..SLOTS {
            self.keys[i] = AtomicU64::new(word(&mut f)?);
            let mut p = [0; 4];
            f.read_exact(&mut p)?;
            self.place[i] = AtomicU32::new(u32::from_le_bytes(p));
        }
        self.used = AtomicUsize::new(used as usize);
        f.read_exact(self.bytes())?;
        eprintln!("goes on after {k}/60, {:.1}M rounds", rounds as f64 / 1e6);
        Ok((k as usize, rounds, before))
    }
}

/// Everything counted in training: the rows' keys, then six sums for every hand group. The file is there only when it is whole.
fn save(table: &Table, path: &str) {
    let mut rows: Vec<(u64, usize)> = (0..SLOTS).filter_map(|i| {
        let k = table.keys[i].load(Ordering::Relaxed);
        (k != 0).then(|| (k, table.place[i].load(Ordering::Relaxed) as usize))
    }).collect();
    rows.sort_unstable();
    let mut f = std::io::BufWriter::new(std::fs::File::create(format!("{path}.new")).unwrap());
    f.write_all(&(rows.len() as u64).to_le_bytes()).unwrap();
    rows.iter().for_each(|r| f.write_all(&r.0.to_le_bytes()).unwrap());
    for (k, p) in rows {
        for g in 0..width(street_of(k), table.groups) {
            table.cell(p + g).sum.iter().for_each(|x| f.write_all(&x.to_le_bytes()).unwrap());
        }
    }
    f.flush().unwrap();
    std::fs::rename(format!("{path}.new"), path).unwrap();
}

/// Makes the bot's file from the counts: how many rows; each row's key; then its chances, a byte a
/// move in steps of 2 percent, one hand group after the other. Rows seen fewer than `seen` times are left out. A group seen
/// fewer than `few` times borrows from the groups of the row whose plain chance is closest to its own. `river`: the river
/// between two is kept too (the sealed bot always solves it and has dropped it).
pub fn export(groups: &str, from: &str, to: &str, seen: f32, few: f32, river: bool) -> Result<(), String> {
    let t = Tables::load(groups)?;
    let mut f = std::io::BufReader::with_capacity(1 << 20, std::fs::File::open(from).unwrap());
    let mut b8 = [0; 8];
    f.read_exact(&mut b8).unwrap();
    let keys: Vec<u64> = (0..u64::from_le_bytes(b8)).map(|_| {
        f.read_exact(&mut b8).unwrap();
        u64::from_le_bytes(b8)
    }).collect();
    let near: Vec<Vec<Vec<usize>>> = (0..3).map(|s| (0..t.groups).map(|g| {
        let mut v: Vec<usize> = (0..t.groups).collect();
        let m = &t.mean[s];
        v.sort_by(|&a, &b| (m[a] - m[g]).abs().total_cmp(&(m[b] - m[g]).abs()));
        v
    }).collect()).collect();
    let mut count = [[0usize; 4]; 8];
    let (mut kept, mut body) = (vec![], vec![]);
    for k in keys {
        let s = street_of(k);
        let mut raw = vec![0; width(s, t.groups) * MOVES * 4];
        f.read_exact(&mut raw).unwrap();
        let sum: Vec<f32> = raw.chunks(4).map(|b| f32::from_le_bytes(b.try_into().unwrap())).collect();
        let all: f32 = sum.iter().sum();
        let c = &mut count[(k >> 61) as usize];
        for (i, x) in [0.0, seen, 1e4, 1e5].iter().enumerate() {
            c[i] += usize::from(all >= *x);
        }
        if all < seen || (k >> 61 == 7 && !river) {
            continue;
        }
        kept.push(k);
        for g in 0..width(s, t.groups) {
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
    std::fs::write(to, out).map_err(|e| format!("{to}: {e}"))
}

/// A key carries its street in the two top bits.
pub fn street_of(key: u64) -> u8 {
    (key >> 62) as u8
}

#[derive(Clone)]
pub struct Policy {
    rows: HashMap<u64, usize>,
    body: Vec<u8>,
    groups: usize,
}
impl Policy {
    pub fn load(path: &str, groups: usize) -> Result<Policy, String> {
        let f = std::fs::read(path).map_err(|e| format!("{path}: {e}"))?;
        let word = |i: usize| f.get(8 * i..8 * i + 8).map(|b| u64::from_le_bytes(b.try_into().unwrap()));
        let bad = || format!("{path}: not a trained file for {groups} card groups");
        let n = word(0).filter(|&n| n < f.len() as u64 / 8).ok_or_else(bad)? as usize;
        let mut rows = HashMap::with_capacity(n);
        let mut at = 0;
        for k in 0..n {
            let key = word(1 + k).ok_or_else(bad)?;
            rows.insert(key, at);
            at += width(street_of(key), groups) * MOVES;
        }
        let body = f[8 + 8 * n..].to_vec();
        if body.len() != at {
            return Err(bad());
        }
        Ok(Policy { rows, body, groups })
    }
    /// The chances of every hand group in a situation.
    pub fn row(&self, key: u64) -> Option<&[u8]> {
        let &a = self.rows.get(&key)?;
        Some(&self.body[a..a + width(street_of(key), self.groups) * MOVES])
    }
    /// Situations.
    pub fn len(&self) -> usize {
        self.rows.len()
    }
    pub fn is_empty(&self) -> bool {
        self.rows.is_empty()
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn a_saved_state_goes_on_where_it_stopped() {
        let path = std::env::temp_dir().join(format!("quick-state-{}", std::process::id()));
        let path = path.to_str().unwrap();
        let old = Table::new(5_000, 20);
        for (i, key) in [5u64, 77, 1 << 62 | 3, 2 << 62 | 9].into_iter().enumerate() {
            let at = old.row(key, street_of(key));
            old.cell(at + i).regret[i] = i as f32 - 0.5;
            old.cell(at + 2 * i).sum[1] = 7.0 + i as f32;
        }
        old.keep(path, 12, 3_000, 2).unwrap();
        let mut new = Table::new(5_000, 20);
        assert_eq!(new.go_on(path).unwrap(), (12, 3_000, 2));
        assert_eq!(new.bytes(), old.bytes());
        assert_eq!(new.used.load(Ordering::Relaxed), 2 * 169 + 2 * 20);
        // A row that is there is found again, a new one goes behind the others.
        assert_eq!(new.row(77, 0), old.row(77, 0));
        assert_eq!(new.row(78, 0), 2 * 169 + 2 * 20);
        std::fs::remove_file(path).unwrap();
    }
}
