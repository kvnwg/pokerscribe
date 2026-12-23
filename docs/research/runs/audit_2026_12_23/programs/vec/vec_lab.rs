//! PROTOTYPE, not production code: external-sampling MCCFR for a table game that updates every
//! hand the traverser could hold on one sample of the opponents' hands, the board and the
//! opponents' actions. The production trainer updates one hand a traversal. Everything else is
//! production's: one traversal a seat an iteration, fresh cards for each, the opponents'
//! actions from their current strategy, the average added at the opponents' decision points,
//! the bucket tables, the tree, the strategy file.
//!
//! Inside a street every hand of a bucket has the same strategy, so a decision point works on
//! rows with one number a bucket; single hands matter only where the street changes and at
//! showdowns. Rows are f32 and are given to a decision point at its first visit. Threads share
//! them without locks, as the production trainer's do (here with plain loads and stores: fine
//! for an experiment on x86-64 and AArch64, not for the repository).
//!
//! vec_lab train   --spec SPEC.json --out DIR (--wall S,S,... | --cpu S,S,...) [--threads N]
//!                 [--linear INTERVAL,UNTIL] [--seed S] [--name vec] [--rows CACHE] [--hands K]
//!                 [--avg opp|walk|own]
//! vec_lab eval    --spec SPEC.json --pairs A.bps:B.bps,... --deals N [--seed S] [--rows CACHE]
//!                 A at one seat among five B, every seat in turn; exact over A's hands and
//!                 actions, the others sampled; bets are always on the menu, so it is the same
//!                 game as `blueprint table-match`
//! vec_lab respond --spec SPEC.json --file F.bps,... --cpu S,... --deals N [--rows CACHE]
//!                 a best response trained in the abstract game (a lower bound)
//! vec_lab scalar  --spec SPEC.json --out DIR --cpu S,... : the production solver as a library
use std::collections::HashMap;
use std::path::{Path, PathBuf};
use std::sync::Arc;

use abstract_game::TableNext;
use blueprint::file::{quantize, FileGame, Header, Layout};
use std::sync::atomic::{AtomicU64, Ordering};
use std::sync::Mutex;
use blueprint::{build_table_game, Buckets, StrategyFile, TableSpec};
use cfr::{Mccfr, Rng, Solver};

const H: usize = 992;
const MAXA: usize = 8;

fn cpu() -> f64 {
    let mut t = libc::timespec { tv_sec: 0, tv_nsec: 0 };
    unsafe { libc::clock_gettime(libc::CLOCK_PROCESS_CPUTIME_ID, &mut t) };
    t.tv_sec as f64 + t.tv_nsec as f64 * 1e-9
}

#[inline]
fn combo(a: u8, b: u8) -> usize {
    let (lo, hi) = if a < b { (a as usize, b as usize) } else { (b as usize, a as usize) };
    hi * (hi - 1) / 2 + lo
}

/// Buckets of all 1,326 hands on every canonical board (suits sorted by their rank mask).
struct Rows {
    maps: [HashMap<u64, u32>; 3],
    data: [Vec<u8>; 3],
    pre: Vec<u8>,
    /// perm[k][combo]: the combo after the k-th relabelling of the suits.
    perm: Vec<[u16; 1326]>,
}

fn perm_id(p: [u8; 4]) -> usize {
    // Lehmer code
    let mut id = 0;
    for i in 0..4 {
        let mut c = 0;
        for j in i + 1..4 {
            if p[j] < p[i] {
                c += 1;
            }
        }
        id = id * (4 - i) + c;
    }
    id
}

/// Canonical key of a board and the suit relabelling (old suit -> new suit).
#[inline]
fn canon(board: &[u8]) -> (u64, [u8; 4]) {
    let mut m = [0u16; 4];
    for &c in board {
        m[(c & 3) as usize] |= 1 << (c >> 2);
    }
    let mut order = [0u8, 1, 2, 3];
    // insertion sort, largest mask first (stable)
    for i in 1..4 {
        let mut j = i;
        while j > 0 && m[order[j - 1] as usize] < m[order[j] as usize] {
            order.swap(j - 1, j);
            j -= 1;
        }
    }
    let mut to = [0u8; 4];
    let mut key = 0u64;
    for (new, &old) in order.iter().enumerate() {
        to[old as usize] = new as u8;
        key = key << 13 | m[old as usize] as u64;
    }
    (key, to)
}

impl Rows {
    fn build(b: &Buckets) -> Rows {
        use abstract_game::Bucketer;
        let mut perm = vec![[0u16; 1326]; 24];
        for p0 in 0..4u8 {
            for p1 in 0..4u8 {
                for p2 in 0..4u8 {
                    for p3 in 0..4u8 {
                        let p = [p0, p1, p2, p3];
                        let mut seen = 0;
                        for x in p {
                            seen |= 1 << x;
                        }
                        if seen != 15 {
                            continue;
                        }
                        let id = perm_id(p);
                        for hi in 1..52u8 {
                            for lo in 0..hi {
                                let f = |c: u8| (c & !3) | p[(c & 3) as usize];
                                perm[id][combo(lo, hi)] = combo(f(lo), f(hi)) as u16;
                            }
                        }
                    }
                }
            }
        }
        let mut pre = vec![0u8; 1326];
        for hi in 1..52u8 {
            for lo in 0..hi {
                pre[combo(lo, hi)] = b.bucket([lo, hi], &[]) as u8;
            }
        }
        let mut maps: [HashMap<u64, u32>; 3] = Default::default();
        let mut data: [Vec<u8>; 3] = Default::default();
        for (s, k) in [(0usize, 3usize), (1, 4), (2, 5)] {
            let mut idx: Vec<u8> = (0..k as u8).collect();
            loop {
                let (key, to) = canon(&idx);
                if !maps[s].contains_key(&key) {
                    let board: Vec<u8> =
                        idx.iter().map(|&c| (c & !3) | to[(c & 3) as usize]).collect();
                    let id = maps[s].len() as u32;
                    maps[s].insert(key, id);
                    let mut mask = 0u64;
                    for &c in &board {
                        mask |= 1 << c;
                    }
                    let at = data[s].len();
                    data[s].resize(at + 1326, 255);
                    for hi in 1..52u8 {
                        if mask >> hi & 1 == 1 {
                            continue;
                        }
                        for lo in 0..hi {
                            if mask >> lo & 1 == 0 {
                                let x = b.bucket([lo, hi], &board);
                                assert!(x < 255);
                                data[s][at + combo(lo, hi)] = x as u8;
                            }
                        }
                    }
                }
                // next combination
                let mut i = k;
                loop {
                    if i == 0 {
                        break;
                    }
                    i -= 1;
                    if idx[i] < (52 - k + i) as u8 {
                        idx[i] += 1;
                        for j in i + 1..k {
                            idx[j] = idx[j - 1] + 1;
                        }
                        i = 99;
                        break;
                    }
                }
                if i != 99 {
                    break;
                }
            }
            eprintln!("rows street {s}: {} boards", maps[s].len());
        }
        Rows { maps, data, pre, perm }
    }

    fn save(&self, path: &Path) {
        use std::io::Write;
        let mut f = std::io::BufWriter::new(std::fs::File::create(path).unwrap());
        for s in 0..3 {
            let mut keys: Vec<(u32, u64)> = self.maps[s].iter().map(|(k, v)| (*v, *k)).collect();
            keys.sort();
            f.write_all(&(keys.len() as u64).to_le_bytes()).unwrap();
            for (_, k) in keys {
                f.write_all(&k.to_le_bytes()).unwrap();
            }
            f.write_all(&self.data[s]).unwrap();
        }
    }

    fn load_or_build(path: Option<&Path>, b: &Buckets) -> Rows {
        if let Some(p) = path {
            if p.exists() {
                use std::io::Read;
                let mut r = Rows::skeleton(b);
                let mut f = std::io::BufReader::new(std::fs::File::open(p).unwrap());
                let mut w = [0u8; 8];
                for s in 0..3 {
                    f.read_exact(&mut w).unwrap();
                    let n = u64::from_le_bytes(w) as usize;
                    for i in 0..n {
                        f.read_exact(&mut w).unwrap();
                        r.maps[s].insert(u64::from_le_bytes(w), i as u32);
                    }
                    r.data[s] = vec![0; n * 1326];
                    f.read_exact(&mut r.data[s]).unwrap();
                }
                return r;
            }
        }
        let r = Rows::build(b);
        if let Some(p) = path {
            r.save(p);
        }
        r
    }

    fn skeleton(b: &Buckets) -> Rows {
        use abstract_game::Bucketer;
        let mut perm = vec![[0u16; 1326]; 24];
        for code in 0..256u32 {
            let p = [
                (code & 3) as u8,
                (code >> 2 & 3) as u8,
                (code >> 4 & 3) as u8,
                (code >> 6 & 3) as u8,
            ];
            let mut seen = 0;
            for x in p {
                seen |= 1 << x;
            }
            if seen != 15 {
                continue;
            }
            let id = perm_id(p);
            for hi in 1..52u8 {
                for lo in 0..hi {
                    let f = |c: u8| (c & !3) | p[(c & 3) as usize];
                    perm[id][combo(lo, hi)] = combo(f(lo), f(hi)) as u16;
                }
            }
        }
        let mut pre = vec![0u8; 1326];
        for hi in 1..52u8 {
            for lo in 0..hi {
                pre[combo(lo, hi)] = b.bucket([lo, hi], &[]) as u8;
            }
        }
        Rows { maps: Default::default(), data: Default::default(), pre, perm }
    }
}


const BB: usize = 256;
const NONE: u64 = u64::MAX;

/// f32s the system backs only where they are touched.
struct Big(*mut f32);
unsafe impl Sync for Big {}
unsafe impl Send for Big {}
impl Big {
    fn new(n: u64) -> Big {
        let p = unsafe {
            libc::mmap(
                std::ptr::null_mut(),
                (n * 4) as usize,
                libc::PROT_READ | libc::PROT_WRITE,
                libc::MAP_PRIVATE | libc::MAP_ANONYMOUS | libc::MAP_NORESERVE,
                -1,
                0,
            )
        };
        assert!(p != libc::MAP_FAILED);
        Big(p as *mut f32)
    }
}

/// A strategy file, mapped.
struct FileStrat {
    at: *const u8,
    layout: Layout,
}
unsafe impl Sync for FileStrat {}
unsafe impl Send for FileStrat {}
impl FileStrat {
    fn open(path: &str, game: &blueprint::TableBlueprintGame) -> FileStrat {
        let layout = Layout::of_table(game);
        // The same tree and the same bucket tables, or the file would be read wrongly.
        let h = StrategyFile::read_header(Path::new(path)).unwrap();
        let (info, tables) = (game.game_info(), &game.bucketer().info().checksums);
        assert!(h.game == info, "{path}: another game than the spec's");
        assert_eq!(h.tables.as_ref().map(|t| &t.checksums), Some(tables), "{path}: other bucket tables");
        let f = std::fs::File::open(path).unwrap();
        let len = f.metadata().unwrap().len();
        let start = len - 8 - 2 * layout.slots();
        let p = unsafe {
            use std::os::fd::AsRawFd;
            libc::mmap(std::ptr::null_mut(), len as usize, libc::PROT_READ, libc::MAP_SHARED, f.as_raw_fd(), 0)
        };
        assert!(p != libc::MAP_FAILED, "{path}");
        FileStrat { at: unsafe { (p as *const u8).add(start as usize) }, layout }
    }
    #[inline]
    unsafe fn set(&self, id: u32, b: usize, an: usize, out: &mut [f32; MAXA]) {
        let p = (self.at as *const u16).byte_add(2 * self.layout.node_start(id, b as u64));
        let mut tot = 0u32;
        for a in 0..an {
            let x = p.byte_add(2 * a).read_unaligned() as u32;
            tot += x;
            out[a] = x as f32;
        }
        for x in &mut out[..an] {
            *x = if tot == 0 { 1.0 / an as f32 } else { *x / tot as f32 };
        }
    }
}

struct Shared {
    game: blueprint::TableBlueprintGame,
    rows: Rows,
    nb: [usize; 4],
    base: Vec<AtomicU64>,
    next: Mutex<u64>,
    r: Big,
    s: Big,
}

impl Shared {
    fn new(game: blueprint::TableBlueprintGame, rows: Rows) -> Shared {
        let g = game.buckets();
        let tree = game.tree();
        let nb = [g[0] as usize, g[1] as usize, g[2] as usize, g[3] as usize];
        let slots: u64 = (0..tree.len() as u32)
            .map(|i| (tree.node(i).num_actions() * nb[tree.node(i).street.index()]) as u64)
            .sum();
        let base = (0..tree.len()).map(|_| AtomicU64::new(NONE)).collect();
        Shared { game, rows, nb, base, next: Mutex::new(0), r: Big::new(slots), s: Big::new(slots) }
    }
    /// Where a decision point's rows start, given to it at its first visit.
    #[inline]
    fn place(&self, id: u32, n: usize) -> usize {
        let b = self.base[id as usize].load(Ordering::Acquire);
        if b != NONE {
            return b as usize;
        }
        let mut next = self.next.lock().unwrap();
        let b = self.base[id as usize].load(Ordering::Acquire);
        if b != NONE {
            return b as usize;
        }
        let at = *next;
        *next += n as u64;
        self.base[id as usize].store(at, Ordering::Release);
        at as usize
    }
    fn used(&self) -> usize {
        *self.next.lock().unwrap() as usize
    }
    fn arrays(&self) -> (&mut [f32], &mut [f32]) {
        let n = self.used();
        unsafe { (std::slice::from_raw_parts_mut(self.r.0, n), std::slice::from_raw_parts_mut(self.s.0, n)) }
    }
}

#[derive(Clone, Copy, PartialEq, Debug)]
enum Avg {
    Own,
    Opp,
    Walk,
    Off,
}

struct Entry {
    st: usize,
    reach: *const f32,
    rb: *const f32,
    v: *mut f32,
    acc_c: *mut f32,
    any_c: bool,
    /// Showdown accumulators [threshold][win, tie, lose][bucket].
    acc: *mut f32,
    used: u8,
}

struct Worker<'a> {
    sh: &'a Shared,
    fixed: Option<&'a FileStrat>,
    own: Option<&'a FileStrat>,
    eval: bool,
    avg: Avg,
    want: usize,
    rng: Rng,
    p: usize,
    n: usize,
    board: [u8; 5],
    hole: [[u8; 2]; 6],
    combos: [u16; H],
    cards: [[u8; 2]; H],
    hb: Box<[[u8; H]; 4]>,
    have: [bool; 4],
    ob: [[u16; 4]; 6],
    rank: Box<[u16; H]>,
    have_rank: bool,
    orank: [u16; 6],
    arena: Vec<f32>,
    top: usize,
    cnt: Box<[[f32; BB]; 4]>,
    thr: [u16; 6],
    n_thr: usize,
    cls: Box<[[u16; H]; 6]>,
    wtl: Box<[[[[f32; BB]; 3]; 4]; 6]>,
    have_wtl: [[bool; 4]; 6],
    nodes: u64,
    own_nodes: u64,
    ends: u64,
}

/// out[b] += the sum of x[h] over the hands h in bucket b, in four interleaved tables so that
/// neighbouring hands of one bucket don't wait for each other.
#[inline(always)]
unsafe fn scatter(n: usize, nb: usize, hb: *const u8, x: *const f32, out: *mut f32) {
    let mut t = [[0f32; BB]; 4];
    let m = n & !3;
    let mut h = 0;
    while h < m {
        *t[0].get_unchecked_mut(*hb.add(h) as usize) += *x.add(h);
        *t[1].get_unchecked_mut(*hb.add(h + 1) as usize) += *x.add(h + 1);
        *t[2].get_unchecked_mut(*hb.add(h + 2) as usize) += *x.add(h + 2);
        *t[3].get_unchecked_mut(*hb.add(h + 3) as usize) += *x.add(h + 3);
        h += 4;
    }
    while h < n {
        *t[0].get_unchecked_mut(*hb.add(h) as usize) += *x.add(h);
        h += 1;
    }
    let out = std::slice::from_raw_parts_mut(out, nb);
    let (a, b, c, d) = (&t[0][..nb], &t[1][..nb], &t[2][..nb], &t[3][..nb]);
    for i in 0..nb {
        out[i] += (a[i] + b[i]) + (c[i] + d[i]);
    }
}

impl<'a> Worker<'a> {
    fn new(sh: &'a Shared, seed: u64, thread: usize, avg: Avg, want: usize) -> Worker<'a> {
        Worker {
            sh,
            fixed: None,
            own: None,
            eval: false,
            avg,
            want,
            rng: Rng::for_thread(seed, thread),
            p: 0,
            n: 0,
            board: [0; 5],
            hole: [[0; 2]; 6],
            combos: [0; H],
            cards: [[0; 2]; H],
            hb: Box::new([[0; H]; 4]),
            have: [false; 4],
            ob: [[u16::MAX; 4]; 6],
            rank: Box::new([0; H]),
            have_rank: false,
            orank: [u16::MAX; 6],
            arena: vec![0.0; H * 8 * 64],
            top: 0,
            cnt: Box::new([[0.0; BB]; 4]),
            thr: [0; 6],
            n_thr: 0,
            cls: Box::new([[0; H]; 6]),
            wtl: Box::new([[[[0.0; BB]; 3]; 4]; 6]),
            have_wtl: [[false; 4]; 6],
            nodes: 0,
            own_nodes: 0,
            ends: 0,
        }
    }

    fn deal(&mut self, p: usize) {
        self.p = p;
        let np = self.sh.game.players();
        let mut deck = [0u8; 52];
        for (i, c) in deck.iter_mut().enumerate() {
            *c = i as u8;
        }
        let k = 2 * (np - 1) + 5;
        for i in 0..k {
            let j = i + self.rng.below(52 - i);
            deck.swap(i, j);
        }
        let mut at = 0;
        for q in 0..np {
            if q != p {
                self.hole[q] = [deck[at], deck[at + 1]];
                at += 2;
            }
        }
        self.board.copy_from_slice(&deck[at..at + 5]);
        let live = &mut deck[k..];
        live.sort_unstable();
        let mut n = 0;
        for i in 1..live.len() {
            for j in 0..i {
                if n < H {
                    self.combos[n] = combo(live[j], live[i]) as u16;
                    self.cards[n] = [live[j], live[i]];
                }
                n += 1;
            }
        }
        // Fewer seats leave more hands than H holds: take a uniform subset.
        if n > H || (self.want > 0 && self.want < n) {
            let want = if self.want > 0 { self.want.min(H) } else { H };
            // sample `want` distinct hands by cards
            let live: Vec<u8> = live.to_vec();
            let total = n;
            let mut idx: Vec<u32> = (0..total as u32).collect();
            for t in 0..want {
                let j = t + self.rng.below(total - t);
                idx.swap(t, j);
                let x = idx[t] as usize;
                // unrank pair x: i*(i-1)/2 + j with i in 1..
                let mut i = ((2.0 * x as f64 + 0.25).sqrt() + 0.5) as usize;
                while i * (i - 1) / 2 > x {
                    i -= 1;
                }
                while (i + 1) * i / 2 <= x {
                    i += 1;
                }
                let jj = x - i * (i - 1) / 2;
                self.combos[t] = combo(live[jj], live[i]) as u16;
                self.cards[t] = [live[jj], live[i]];
            }
            n = want;
        }
        self.n = n;
        self.have = [false; 4];
        self.have_rank = false;
        self.ob = [[u16::MAX; 4]; 6];
        self.orank = [u16::MAX; 6];
    }

    #[inline]
    fn row(&self, st: usize) -> (&[u8], &[u16; 1326]) {
        let k = [0, 3, 4, 5][st];
        let (key, to) = canon(&self.board[..k]);
        let id = self.sh.rows.maps[st - 1][&key] as usize;
        (
            &self.sh.rows.data[st - 1][id * 1326..(id + 1) * 1326],
            &self.sh.rows.perm[perm_id(to)],
        )
    }

    fn need(&mut self, st: usize) {
        if self.have[st] {
            return;
        }
        self.have[st] = true;
        let mut out = [0u8; H];
        if st == 0 {
            for h in 0..self.n {
                out[h] = self.sh.rows.pre[self.combos[h] as usize];
            }
        } else {
            let (row, perm) = self.row(st);
            for h in 0..self.n {
                out[h] = row[perm[self.combos[h] as usize] as usize];
            }
        }
        self.hb[st] = out;
    }

    #[inline]
    fn opp_bucket(&mut self, q: usize, st: usize) -> usize {
        let b = self.ob[q][st];
        if b != u16::MAX {
            return b as usize;
        }
        let c = combo(self.hole[q][0], self.hole[q][1]);
        let b = if st == 0 {
            self.sh.rows.pre[c]
        } else {
            let (row, perm) = self.row(st);
            row[perm[c] as usize]
        };
        self.ob[q][st] = b as u16;
        b as usize
    }

    fn need_ranks(&mut self) {
        if self.have_rank {
            return;
        }
        self.have_rank = true;
        let card = |c: u8| eval::Card::from_index(c).unwrap();
        let mut bd = eval::Hand::new();
        for &c in &self.board {
            bd = bd.add(card(c));
        }
        for h in 0..self.n {
            let r = bd.add(card(self.cards[h][0])).add(card(self.cards[h][1])).eval7();
            // SAFETY: HandRank is a transparent-sized u16 newtype compared by value.
            self.rank[h] = unsafe { std::mem::transmute::<eval::HandRank, u16>(r) };
        }
        for q in 0..self.sh.game.players() {
            if q != self.p {
                let r = bd.add(card(self.hole[q][0])).add(card(self.hole[q][1])).eval7();
                self.orank[q] = unsafe { std::mem::transmute::<eval::HandRank, u16>(r) };
            }
        }
    }

    #[inline(always)]
    unsafe fn alloc(&mut self, n: usize) -> *mut f32 {
        let at = self.top;
        self.top += n;
        debug_assert!(self.top <= self.arena.len());
        self.arena.as_mut_ptr().add(at)
    }

    fn need2(&mut self, st: usize) {
        if self.have[st] {
            return;
        }
        self.need(st);
        let mut c = [0f32; BB];
        let ones = [1f32; H];
        unsafe { scatter(self.n, self.sh.nb[st], self.hb[st].as_ptr(), ones.as_ptr(), c.as_mut_ptr()) };
        self.cnt[st] = c;
    }

    /// The index of a best opposing rank among this deal's, with its hands' classes.
    fn threshold(&mut self, best: u16) -> usize {
        for k in 0..self.n_thr {
            if self.thr[k] == best {
                return k;
            }
        }
        let k = self.n_thr;
        self.n_thr += 1;
        self.thr[k] = best;
        self.have_wtl[k] = [false; 4];
        for h in 0..self.n {
            let r = self.rank[h];
            self.cls[k][h] = if r > best { 0 } else if r == best { BB as u16 } else { 2 * BB as u16 };
        }
        k
    }

    /// Plays from the first decision point of a street: `v[h]` is each hand's value.
    unsafe fn enter(&mut self, id: u32, reach: *const f32, v: *mut f32) {
        let st = self.sh.game.tree().node(id).street.index();
        self.need2(st);
        let n = self.n;
        let mark = self.top;
        let rb = self.alloc(BB);
        let acc_c = self.alloc(BB);
        let ones = self.alloc(BB);
        let vb = self.alloc(BB);
        let acc = self.alloc(6 * 3 * BB);
        std::slice::from_raw_parts_mut(rb, 2 * BB).fill(0.0);
        std::slice::from_raw_parts_mut(ones, BB).fill(1.0);
        std::slice::from_raw_parts_mut(v, n).fill(0.0);
        let hb: *const u8 = self.hb[st].as_ptr();
        scatter(n, self.sh.nb[st], hb, reach, rb);
        let mut e = Entry { st, reach, rb, v, acc_c, any_c: false, acc, used: 0 };
        self.node2(id, &mut e, ones, vb);
        if e.any_c {
            for h in 0..n {
                *v.add(h) += *acc_c.add(*hb.add(h) as usize);
            }
        }
        for k in 0..self.n_thr {
            if e.used >> k & 1 == 1 {
                let a = acc.add(k * 3 * BB);
                let cls = self.cls[k].as_ptr();
                for h in 0..n {
                    *v.add(h) += *a.add(*cls.add(h) as usize + *hb.add(h) as usize);
                }
            }
        }
        self.top = mark;
    }

    #[inline(always)]
    unsafe fn step2(&mut self, id: u32, a: usize, e: &mut Entry, f: *const f32, out: *mut f32) {
        match self.sh.game.tree().next(id, a) {
            TableNext::Node(m) => {
                if self.sh.game.tree().node(m).street.index() == e.st {
                    self.node2(m, e, f, out);
                } else {
                    let mark = self.top;
                    let n = self.n;
                    let g = self.alloc(H);
                    let r2 = self.alloc(H);
                    let v2 = self.alloc(H);
                    let hb: *const u8 = self.hb[e.st].as_ptr();
                    for h in 0..n {
                        *g.add(h) = *f.add(*hb.add(h) as usize);
                    }
                    for h in 0..n {
                        *r2.add(h) = *e.reach.add(h) * *g.add(h);
                    }
                    self.enter(m, r2, v2);
                    std::slice::from_raw_parts_mut(out, BB).fill(0.0);
                    scatter(n, self.sh.nb[e.st], hb, v2, out);
                    for h in 0..n {
                        *e.v.add(h) += *g.add(h) * *v2.add(h);
                    }
                    self.top = mark;
                }
            }
            TableNext::End(x) => self.end2(x, e, f, out),
        }
    }

    unsafe fn end2(&mut self, x: u32, e: &mut Entry, f: *const f32, out: *mut f32) {
        self.ends += 1;
        let end = self.sh.game.tree().endings()[x as usize];
        let np = self.sh.game.players();
        let cp = end.committed[self.p] as f32;
        let pot = (end.committed[..np].iter().sum::<u32>() - end.rake) as f32;
        let me = 1u8 << self.p;
        let nb = self.sh.nb[e.st];
        let out = std::slice::from_raw_parts_mut(out, nb);
        let f = std::slice::from_raw_parts(f, nb);
        if end.contenders & me == 0 || end.contenders == me {
            let c = if end.contenders == me { (pot - cp) / 100.0 } else { -cp / 100.0 };
            let cnt = &self.cnt[e.st][..nb];
            let acc = std::slice::from_raw_parts_mut(e.acc_c, nb);
            for b in 0..nb {
                out[b] = c * cnt[b];
                acc[b] += c * f[b];
            }
            e.any_c = true;
            return;
        }
        self.need_ranks();
        let mut best = 0u16;
        let mut tied = 0;
        for q in 0..np {
            if q != self.p && end.contenders >> q & 1 == 1 {
                assert!(end.committed[q] == end.committed[self.p], "equal stacks only");
                if self.orank[q] > best {
                    best = self.orank[q];
                    tied = 1;
                } else if self.orank[q] == best {
                    tied += 1;
                }
            }
        }
        let k = self.threshold(best);
        if !self.have_wtl[k][e.st] {
            self.have_wtl[k][e.st] = true;
            let mut c = [[0f32; BB]; 3];
            for h in 0..self.n {
                c[self.cls[k][h] as usize / BB][self.hb[e.st][h] as usize] += 1.0;
            }
            self.wtl[k][e.st] = c;
        }
        let pay = [(pot - cp) / 100.0, (pot / (tied + 1) as f32 - cp) / 100.0, -cp / 100.0];
        let acc = std::slice::from_raw_parts_mut(e.acc.add(k * 3 * BB), 3 * BB);
        if e.used >> k & 1 == 0 {
            e.used |= 1 << k;
            acc.fill(0.0);
        }
        let c = &self.wtl[k][e.st];
        let (w, t, l) = (&c[0][..nb], &c[1][..nb], &c[2][..nb]);
        for b in 0..nb {
            out[b] = pay[0] * w[b] + pay[1] * t[b] + pay[2] * l[b];
        }
        for (i, a) in acc.chunks_exact_mut(BB).enumerate() {
            let a = &mut a[..nb];
            for b in 0..nb {
                a[b] += pay[i] * f[b];
            }
        }
    }

    unsafe fn node2(&mut self, id: u32, e: &mut Entry, f: *const f32, out: *mut f32) {
        self.nodes += 1;
        let node = *self.sh.game.tree().node(id);
        let st = e.st;
        let an = node.num_actions();
        let nb = self.sh.nb[st];
        let q = node.player as usize;
        let base = if self.own.is_some() || self.eval || (q != self.p && self.fixed.is_some()) {
            0
        } else {
            self.sh.place(id, nb * an)
        };
        let r = self.sh.r.0.add(base);
        if q != self.p {
            let b = self.opp_bucket(q, st);
            let mut probs = [0f32; MAXA];
            let mut tot = 0f32;
            if let Some(f) = self.fixed {
                f.set(id, b, an, &mut probs);
                tot = 1.0;
            } else {
                for a in 0..an {
                    let x = (*r.add(a * nb + b)).max(0.0);
                    probs[a] = x;
                    tot += x;
                }
                if self.avg == Avg::Opp {
                    let s = self.sh.s.0.add(base);
                    for a in 0..an {
                        *s.add(a * nb + b) += if tot > 0.0 { probs[a] / tot } else { 1.0 / an as f32 };
                    }
                }
            }
            let mut u = self.rng.next_f64() as f32;
            let mut a = 0;
            if tot > 0.0 {
                u *= tot;
                let mut c = probs[0];
                while a + 1 < an && u >= c {
                    a += 1;
                    c += probs[a];
                }
                while a > 0 && probs[a] == 0.0 {
                    a -= 1;
                }
            } else {
                a = ((u * an as f32) as usize).min(an - 1);
            }
            self.step2(id, a, e, f, out);
            return;
        }
        self.own_nodes += 1;
        if self.eval {
            return self.own_value(id, an, nb, e, f, out);
        }
        let mark = self.top;
        let sig = self.alloc(BB * an);
        let fa = self.alloc(BB);
        let va = self.alloc(BB * an);
        {
            let tot = std::slice::from_raw_parts_mut(fa, nb);
            tot.fill(0.0);
            for a in 0..an {
                let ra = std::slice::from_raw_parts(r.add(a * nb), nb);
                let sa = std::slice::from_raw_parts_mut(sig.add(a * BB), nb);
                for b in 0..nb {
                    let x = ra[b].max(0.0);
                    sa[b] = x;
                    tot[b] += x;
                }
            }
            let u = 1.0 / an as f32;
            for a in 0..an {
                let sa = std::slice::from_raw_parts_mut(sig.add(a * BB), nb);
                for b in 0..nb {
                    let t = tot[b];
                    let q = sa[b] / t;
                    sa[b] = if t > 0.0 { q } else { u };
                }
            }
        }
        if self.avg == Avg::Own {
            let rb = std::slice::from_raw_parts(e.rb, nb);
            let f = std::slice::from_raw_parts(f, nb);
            for a in 0..an {
                let s = std::slice::from_raw_parts_mut(self.sh.s.0.add(base + a * nb), nb);
                let sa = std::slice::from_raw_parts(sig.add(a * BB), nb);
                for b in 0..nb {
                    s[b] += sa[b] * f[b] * rb[b];
                }
            }
        }
        for a in 0..an {
            {
                let fa = std::slice::from_raw_parts_mut(fa, nb);
                let f = std::slice::from_raw_parts(f, nb);
                let sa = std::slice::from_raw_parts(sig.add(a * BB), nb);
                for b in 0..nb {
                    fa[b] = f[b] * sa[b];
                }
            }
            self.step2(id, a, e, fa, va.add(a * BB));
        }
        let out = std::slice::from_raw_parts_mut(out, nb);
        out.fill(0.0);
        for a in 0..an {
            let sa = std::slice::from_raw_parts(sig.add(a * BB), nb);
            let v = std::slice::from_raw_parts(va.add(a * BB), nb);
            for b in 0..nb {
                out[b] += sa[b] * v[b];
            }
        }
        for a in 0..an {
            let ra = std::slice::from_raw_parts_mut(r.add(a * nb), nb);
            let v = std::slice::from_raw_parts(va.add(a * BB), nb);
            for b in 0..nb {
                ra[b] += v[b] - out[b];
            }
        }
        self.top = mark;
    }

    /// Average walk: the seat's own reach only. The others' actions are uniform, so a
    /// decision point's weight does not change with time.
    unsafe fn avg_enter(&mut self, id: u32, reach: *const f32) {
        let st = self.sh.game.tree().node(id).street.index();
        self.need(st);
        let n = self.n;
        let mark = self.top;
        let rb = self.alloc(BB);
        let ones = self.alloc(BB);
        std::slice::from_raw_parts_mut(rb, BB).fill(0.0);
        std::slice::from_raw_parts_mut(ones, BB).fill(1.0);
        let hb: *const u8 = self.hb[st].as_ptr();
        scatter(n, self.sh.nb[st], hb, reach, rb);
        self.avg_node(id, st, reach, rb, ones);
        self.top = mark;
    }

    unsafe fn avg_node(&mut self, id: u32, st: usize, reach: *const f32, rb: *const f32, f: *const f32) {
        let node = *self.sh.game.tree().node(id);
        if node.street.index() != st {
            let mark = self.top;
            let r2 = self.alloc(H);
            let hb: *const u8 = self.hb[st].as_ptr();
            let mut any = 0f32;
            for h in 0..self.n {
                let x = *reach.add(h) * *f.add(*hb.add(h) as usize);
                *r2.add(h) = x;
                any += x;
            }
            if any > 0.0 {
                self.avg_enter(id, r2);
            }
            self.top = mark;
            return;
        }
        let an = node.num_actions();
        let nb = self.sh.nb[st];
        if node.player as usize != self.p {
            let a = self.rng.below(an);
            if let TableNext::Node(m) = self.sh.game.tree().next(id, a) {
                self.avg_node(m, st, reach, rb, f);
            }
            return;
        }
        let base = self.sh.place(id, nb * node.num_actions());
        let mark = self.top;
        let sig = self.alloc(BB * an);
        let tot = self.alloc(BB);
        let r = self.sh.r.0.add(base);
        for b in 0..nb {
            *tot.add(b) = 0.0;
        }
        for a in 0..an {
            for b in 0..nb {
                let x = (*r.add(a * nb + b)).max(0.0);
                *sig.add(a * BB + b) = x;
                *tot.add(b) += x;
            }
        }
        let u = 1.0 / an as f32;
        let s = self.sh.s.0.add(base);
        for a in 0..an {
            for b in 0..nb {
                let t = *tot.add(b);
                let q = *sig.add(a * BB + b) / t;
                // sig becomes the reach factor after the action
                let g = *f.add(b) * if t > 0.0 { q } else { u };
                *sig.add(a * BB + b) = g;
                *s.add(a * nb + b) += g * *rb.add(b);
            }
        }
        for a in 0..an {
            if let TableNext::Node(m) = self.sh.game.tree().next(id, a) {
                self.avg_node(m, st, reach, rb, sig.add(a * BB));
            }
        }
        self.top = mark;
    }

    /// An own node when nothing is learned: the seat plays its file, or greedily on the
    /// regrets learned against the fixed file (its strategy where nothing was learned).
    unsafe fn own_value(&mut self, id: u32, an: usize, nb: usize, e: &mut Entry, f: *const f32, out: *mut f32) {
        let mark = self.top;
        let sig = self.alloc(BB * an);
        let fa = self.alloc(BB);
        let va = self.alloc(BB);
        let mut q = [0f32; MAXA];
        let at = self.sh.base[id as usize].load(Ordering::Relaxed);
        for b in 0..nb {
            if self.cnt[e.st][b] == 0.0 {
                continue;
            }
            let mut done = false;
            if self.own.is_none() && at != NONE {
                let r = self.sh.r.0.add(at as usize + b);
                let mut best = 0;
                for a in 0..an {
                    let x = *r.add(a * nb);
                    done |= x != 0.0;
                    if x > *r.add(best * nb) {
                        best = a;
                    }
                }
                if done {
                    q = [0.0; MAXA];
                    q[best] = 1.0;
                }
            }
            if !done {
                self.own.or(self.fixed).unwrap().set(id, b, an, &mut q);
            }
            for a in 0..an {
                *sig.add(a * BB + b) = q[a];
            }
        }
        let out = std::slice::from_raw_parts_mut(out, nb);
        out.fill(0.0);
        for a in 0..an {
            let mut any = 0f32;
            for b in 0..nb {
                let x = if self.cnt[e.st][b] == 0.0 { 0.0 } else { *f.add(b) * *sig.add(a * BB + b) };
                *fa.add(b) = x;
                any += x;
            }
            if any == 0.0 {
                continue;
            }
            self.step2(id, a, e, fa, va);
            for b in 0..nb {
                if self.cnt[e.st][b] != 0.0 {
                    out[b] += *sig.add(a * BB + b) * *va.add(b);
                }
            }
        }
        self.top = mark;
    }

    /// One traversal a seat.
    fn iteration(&mut self) {
        let ones = [1f32; H];
        let mut out = [0f32; H];
        if self.avg == Avg::Walk && self.fixed.is_none() {
            for p in 0..self.sh.game.players() {
                self.deal(p);
                unsafe { self.avg_enter(0, ones.as_ptr()) };
            }
        }
        for p in 0..self.sh.game.players() {
            self.deal(p);
            self.n_thr = 0;
            unsafe { self.enter(0, ones.as_ptr(), out.as_mut_ptr()) };
        }
    }

    /// Mean and standard error (bb/100) of the seat against the fixed file in the others,
    /// each seat in turn on each deal. The value is exact over the seat's hands and actions.
    fn evaluate(&mut self, deals: u64, seed: u64) -> (f64, f64, Vec<f64>) {
        self.eval = true;
        let ones = [1f32; H];
        let np = self.sh.game.players();
        let mut out = [0f32; H];
        let (mut sum, mut sq) = (0f64, 0f64);
        let mut seats = vec![0f64; np];
        for d in 0..deals {
            let mut x = 0f64;
            for p in 0..np {
                self.rng = Rng::new(seed.wrapping_mul(1_000_003).wrapping_add(d * 8 + p as u64));
                self.deal(p);
                self.n_thr = 0;
                unsafe { self.enter(0, ones.as_ptr(), out.as_mut_ptr()) };
                let m = out[..self.n].iter().map(|&v| v as f64).sum::<f64>() / self.n as f64;
                seats[p] += m;
                x += m;
            }
            x /= np as f64;
            sum += x;
            sq += x * x;
        }
        self.eval = false;
        let n = deals as f64;
        let mean = sum / n;
        let var = (sq / n - mean * mean).max(0.0);
        (100.0 * mean, 100.0 * (var / n).sqrt(), seats.iter().map(|s| 100.0 * s / n).collect())
    }
}

/// `n` iterations on the workers, each taking the next one as it finishes.
fn run(ws: &mut [Worker], n: u64) {
    if ws.len() == 1 {
        for _ in 0..n {
            ws[0].iteration();
        }
        return;
    }
    let left = AtomicU64::new(0);
    std::thread::scope(|sc| {
        for w in ws.iter_mut() {
            let left = &left;
            sc.spawn(move || {
                while left.fetch_add(1, Ordering::Relaxed) < n {
                    w.iteration();
                }
            });
        }
    });
}

fn export(sh: &Shared, spec: &TableSpec, iterations: u64, secs: f64, path: &Path) -> u64 {
    let layout = Layout::of_table(&sh.game);
    let mut probs = vec![0u16; layout.slots() as usize];
    let mut visited = 0u64;
    let tree = sh.game.tree();
    let (r, s) = sh.arrays();
    for id in 0..tree.len() as u32 {
        let base = sh.base[id as usize].load(Ordering::Relaxed);
        if base == NONE {
            continue;
        }
        let base = base as usize;
        let node = tree.node(id);
        let nb = sh.nb[node.street.index()];
        let an = node.num_actions();
        for b in 0..nb {
            let mut w = [0f64; MAXA];
            let mut tot = 0.0;
            for a in 0..an {
                w[a] = s[base + a * nb + b] as f64;
                tot += w[a];
            }
            if tot <= 0.0 {
                for a in 0..an {
                    w[a] = (r[base + a * nb + b] as f64).max(0.0);
                }
            }
            if w[..an].iter().all(|&x| x <= 0.0) {
                continue;
            }
            let at = layout.node_start(id, b as u64);
            quantize(&w[..an], &mut probs[at..at + an]);
            visited += 1;
        }
    }
    let info = sh.game.game_info();
    let file = StrategyFile {
        header: Header {
            format: info.format_version(),
            built_by: "vec_lab audit prototype".into(),
            game: info,
            spec: None,
            table: Some(spec.clone()),
            tables: Some(sh.game.bucketer().info().clone()),
            info_sets: layout.info_sets(),
            visited,
            slots: layout.slots(),
            iterations,
            train_seconds: secs,
            post: None,
            snapshots: None,
        },
        probs,
    };
    file.save(path).unwrap();
    if layout.slots() > 500_000_000 {
        // Mostly zeros: give the empty blocks back to the disk.
        let _ = std::process::Command::new("fallocate").arg("-d").arg(path).status();
    }
    visited
}

fn main() {
    let mut a: HashMap<String, String> = HashMap::new();
    let mut it = std::env::args().skip(1);
    let cmd = it.next().unwrap();
    while let Some(k) = it.next() {
        a.insert(k.trim_start_matches("--").into(), it.next().expect("a value"));
    }
    let get = |k: &str, d: &str| a.get(k).cloned().unwrap_or(d.to_string());
    let spec = TableSpec::from_json(&std::fs::read_to_string(&a["spec"]).unwrap()).unwrap();
    let seed: u64 = get("seed", "1").parse().unwrap();
    let linear: Option<(u64, u64)> = a.get("linear").map(|x| {
        let (i, u) = x.split_once(',').unwrap();
        (i.parse().unwrap(), u.parse().unwrap())
    });
    let buckets = Arc::new(Buckets::load(&spec.abstraction).unwrap());
    let game = build_table_game(&spec, buckets.clone()).unwrap();
    let stages: Vec<f64> = get("cpu", "10").split(',').map(|x| x.parse().unwrap()).collect();
    let deals: u64 = get("deals", "20000").parse().unwrap();
    if cmd == "scalar" {
        // The production solver, as a library, for the small games.
        let out = PathBuf::from(&a["out"]);
        std::fs::create_dir_all(&out).unwrap();
        let mut spec = spec.clone();
        spec.training.seed = seed;
        spec.training.threads = 1;
        if let Some((i, u)) = linear {
            spec.training.linear = Some([i, u]);
        }
        let config = spec.training.mccfr_config();
        let layout = game.dense_layout().unwrap();
        let mut solver = Mccfr::dense(game, config, layout);
        let chunk: u64 = get("chunk", "2000").parse().unwrap();
        let (t0, mut paused) = (cpu(), 0.0);
        for &stage in &stages {
            while cpu() - t0 - paused < stage {
                solver.run(chunk);
            }
            let secs = cpu() - t0 - paused;
            let p0 = cpu();
            let its = Solver::iterations(&solver);
            let info = solver.game().bucketer().info().clone();
            let file = StrategyFile::from_table_solver(&solver, Some(spec.clone()), Some(info), secs).file;
            let path = out.join(format!("{}-{stage}.bps", get("name", "scalar")));
            file.save(&path).unwrap();
            println!("{}", serde_json::json!({"mode": "scalar", "stage": stage, "cpu": secs, "iterations": its, "it_per_s": (its as f64 / secs).round(), "visited": file.header.visited, "nodes_per_it": solver.nodes_touched() as f64 / its as f64, "file": path}));
            paused += cpu() - p0;
        }
        return;
    }
    let rows = Rows::load_or_build(a.get("rows").map(Path::new), &buckets);
    let sh = Shared::new(game, rows);
    let avg = match get("avg", "opp").as_str() {
        "own" => Avg::Own,
        "opp" => Avg::Opp,
        "walk" => Avg::Walk,
        x => panic!("{x}"),
    };
    let want: usize = get("hands", "0").parse().unwrap();
    match cmd.as_str() {
        "train" => {
            let out = PathBuf::from(&a["out"]);
            std::fs::create_dir_all(&out).unwrap();
            let threads: usize = get("threads", "1").parse().unwrap();
            let mut ws: Vec<Worker> = (0..threads).map(|t| Worker::new(&sh, seed, t, avg, want)).collect();
            let (t0, mut paused, mut its) = (cpu(), 0.0, 0u64);
            let w0 = std::time::Instant::now();
            // Stages in seconds of wall time (--wall) or of processor time (--cpu), the
            // exports left out of both.
            let by_wall = a.contains_key("wall");
            let stages: Vec<f64> = if by_wall { get("wall", "").split(',').map(|x| x.parse().unwrap()).collect() } else { stages };
            let mut wall_paused = 0.0;
            for &stage in &stages {
                while (if by_wall { w0.elapsed().as_secs_f64() - wall_paused } else { cpu() - t0 - paused }) < stage {
                    // Up to 500 iterations at a time, never past the next discount.
                    let step = linear.map_or(500, |(i, u)| if its < u { (i - its % i).min(500) } else { 500 });
                    run(&mut ws, step);
                    its += step;
                    if let Some((i, u)) = linear {
                        if its <= u && its % i == 0 {
                            let k = (its / i) as f32;
                            let d = k / (k + 1.0);
                            let (r, s) = sh.arrays();
                            r.iter_mut().for_each(|x| *x *= d);
                            s.iter_mut().for_each(|x| *x *= d);
                        }
                    }
                }
                let secs = cpu() - t0 - paused;
                let wall = w0.elapsed().as_secs_f64() - wall_paused;
                let p0 = cpu();
                let path = out.join(format!("{}-{stage}.bps", get("name", "vec")));
                let visited = if get("export", "on") == "on" { export(&sh, &spec, its, secs, &path) } else { 0 };
                let k = ws.iter().fold([0u64; 3], |k, w| [k[0] + w.nodes, k[1] + w.own_nodes, k[2] + w.ends]);
                let i = its as f64;
                println!("{}", serde_json::json!({"mode": "vec", "avg": format!("{avg:?}"), "threads": threads, "hands": want, "stage": stage, "cpu": secs, "wall": wall, "it_per_wall_s": (i / wall).round(), "iterations": its, "it_per_cpu_s": (i / secs).round(), "nodes_per_it": k[0] as f64 / i, "own_nodes_per_it": k[1] as f64 / i, "ends_per_it": k[2] as f64 / i, "visited": visited, "rows_gb": sh.used() as f64 * 8.0 / 1e9, "rss_gb": blueprint::train::resident_bytes().unwrap_or(0) as f64 / 1e9, "file": path}));
                paused += cpu() - p0;
                wall_paused = w0.elapsed().as_secs_f64() - wall;
            }
        }
        "eval" => {
            for pair in a["pairs"].split(',') {
                let (x, y) = pair.split_once(':').unwrap();
                let own = FileStrat::open(x, &sh.game);
                let fixed = FileStrat::open(y, &sh.game);
                let mut w = Worker::new(&sh, 1, 0, Avg::Off, 0);
                w.own = Some(&own);
                w.fixed = Some(&fixed);
                let t = cpu();
                let (m, se, seats) = w.evaluate(deals, seed);
                println!("{}", serde_json::json!({"own": x, "others": y, "bb100": (m * 100.0).round() / 100.0, "se": (se * 100.0).round() / 100.0, "seats": seats.iter().map(|x| x.round()).collect::<Vec<_>>(), "deals": deals, "cpu": cpu() - t}));
            }
        }
        "respond" => {
            for file in a["file"].split(',') {
                let fixed = FileStrat::open(file, &sh.game);
                {
                    let (r, _) = sh.arrays();
                    r.fill(0.0);
                }
                let mut w = Worker::new(&sh, seed, 0, Avg::Off, 0);
                w.fixed = Some(&fixed);
                let (mut used, mut its) = (0.0, 0u64);
                for &stage in &stages {
                    let t = cpu();
                    while used + cpu() - t < stage {
                        run(std::slice::from_mut(&mut w), 50);
                        its += 50;
                    }
                    used += cpu() - t;
                    let keep = w.rng.clone();
                    let (m, se, _) = w.evaluate(deals, 991);
                    w.rng = keep;
                    println!("{}", serde_json::json!({"file": file, "response_cpu": used, "iterations": its, "bb100": (m * 100.0).round() / 100.0, "se": (se * 100.0).round() / 100.0}));
                }
            }
        }
        x => panic!("{x}"),
    }
}
