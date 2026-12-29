//! Cards (rank * 4 + suit), a 7-card evaluator, boards up to suit renaming, a small random generator.

pub struct Rng(pub u64);
impl Rng {
    pub fn new(seed: u64) -> Rng {
        let mut r = Rng(seed ^ 0x9E37_79B9_7F4A_7C15);
        r.next();
        r.next();
        r
    }
    pub fn next(&mut self) -> u64 {
        self.0 = self.0.wrapping_add(0x9E37_79B9_7F4A_7C15);
        let mut z = self.0;
        z = (z ^ (z >> 30)).wrapping_mul(0xBF58_476D_1CE4_E5B9);
        z = (z ^ (z >> 27)).wrapping_mul(0x94D0_49BB_1331_11EB);
        z ^ (z >> 31)
    }
    pub fn below(&mut self, n: usize) -> usize {
        (((self.next() >> 32) * n as u64) >> 32) as usize
    }
    pub fn f(&mut self) -> f32 {
        (self.next() >> 40) as f32 / (1u64 << 24) as f32
    }
}

pub fn parse(s: &str) -> u8 {
    let b = s.as_bytes();
    let r = b"23456789TJQKA".iter().position(|&x| x == b[0].to_ascii_uppercase()).expect("rank");
    let u = b"cdhs".iter().position(|&x| x == b[1].to_ascii_lowercase()).expect("suit");
    (r * 4 + u) as u8
}
pub fn show(c: u8) -> String {
    format!("{}{}", b"23456789TJQKA"[c as usize / 4] as char, b"cdhs"[c as usize % 4] as char)
}

/// Lookup tables on 13-bit rank masks: the five highest ranks, and the top of a straight plus one.
pub struct Eval {
    top5: Vec<u16>,
    straight: Vec<u8>,
}
fn keep(mut m: u32, n: u32) -> u32 {
    while m.count_ones() > n {
        m &= m - 1;
    }
    m
}
impl Eval {
    pub fn new() -> Eval {
        let mut e = Eval { top5: vec![0; 8192], straight: vec![0; 8192] };
        for m in 0..8192u32 {
            e.top5[m as usize] = keep(m, 5) as u16;
            let x = (m << 1) | (m >> 12);
            for t in (4..14).rev() {
                if (x >> (t - 4)) & 31 == 31 {
                    e.straight[m as usize] = t as u8;
                    break;
                }
            }
        }
        e
    }
    /// The strength of the cards in a 52-bit set; larger is better.
    #[inline]
    pub fn rank(&self, cards: u64) -> u32 {
        #[inline(always)]
        fn suit(c: u64, s: u32) -> u32 {
            // gathers every fourth bit
            let mut x = (c >> s) & 0x1_1111_1111_1111;
            x = (x | (x >> 3)) & 0x0303_0303_0303_0303;
            x = (x | (x >> 6)) & 0x000F_000F_000F_000F;
            x = (x | (x >> 12)) & 0x0000_00FF_0000_00FF;
            x = (x | (x >> 24)) & 0xFFFF;
            x as u32
        }
        let (a, b, c, d) = (suit(cards, 0), suit(cards, 1), suit(cards, 2), suit(cards, 3));
        for s in [a, b, c, d] {
            if s.count_ones() >= 5 {
                let st = self.straight[s as usize];
                if st > 0 {
                    return (8 << 26) | st as u32;
                }
                // with seven cards a flush leaves no room for quads or a full house
                return (5 << 26) | self.top5[s as usize] as u32;
            }
        }
        let any = a | b | c | d;
        let two = (a & b) | (a & c) | (a & d) | (b & c) | (b & d) | (c & d);
        if two == 0 {
            let st = self.straight[any as usize];
            if st > 0 {
                return (4 << 26) | st as u32;
            }
            return self.top5[any as usize] as u32;
        }
        let four = a & b & c & d;
        if four != 0 {
            return (7 << 26) | (four << 13) | keep(any & !four, 1);
        }
        let three = (a & b & c) | (a & b & d) | (a & c & d) | (b & c & d);
        if three != 0 {
            let t = 1 << (31 - three.leading_zeros());
            let p = two & !t;
            if p != 0 {
                return (6 << 26) | (t << 13) | (1 << (31 - p.leading_zeros()));
            }
        }
        let st = self.straight[any as usize];
        if st > 0 {
            return (4 << 26) | st as u32;
        }
        if three != 0 {
            return (3 << 26) | (three << 13) | keep(any & !three, 2);
        }
        let p = keep(two, 2);
        if p.count_ones() == 2 {
            return (2 << 26) | (p << 13) | keep(any & !p, 1);
        }
        (1 << 26) | (p << 13) | keep(any & !p, 3)
    }
}

/// The 1326 two-card hands.
pub struct Combos {
    pub cards: Vec<[u8; 2]>,
    pub id: Vec<u16>,
    pub mask: Vec<u64>,
    /// The hand after renaming the suits with permutation p: `perm[p * 1326 + hand]`.
    pub perm: Vec<u16>,
    pub suits: Vec<[u8; 4]>,
    pub class: Vec<u8>,
}
impl Combos {
    pub fn new() -> Combos {
        let (mut cards, mut id, mut mask) = (vec![], vec![0; 52 * 52], vec![]);
        for a in 0..52usize {
            for b in 0..a {
                id[a * 52 + b] = cards.len() as u16;
                id[b * 52 + a] = cards.len() as u16;
                cards.push([a as u8, b as u8]);
                mask.push(1u64 << a | 1u64 << b);
            }
        }
        let mut suits = vec![];
        for n in 0..256usize {
            let p = [n & 3, n >> 2 & 3, n >> 4 & 3, n >> 6 & 3];
            if p.iter().fold(0, |m, &x| m | 1 << x) == 15 {
                suits.push(p.map(|x| x as u8));
            }
        }
        let mut perm = vec![];
        for s in &suits {
            for c in &cards {
                let [a, b] = c.map(|c| (c / 4 * 4 + s[c as usize % 4]) as usize);
                perm.push(id[a * 52 + b]);
            }
        }
        let class = cards.iter().map(|c| class_of(*c)).collect();
        Combos { cards, id, mask, perm, suits, class }
    }
    pub fn of(&self, a: u8, b: u8) -> usize {
        self.id[a as usize * 52 + b as usize] as usize
    }
}
/// 0..169: pairs on the diagonal, suited above it, offsuit below.
pub fn class_of([a, b]: [u8; 2]) -> u8 {
    let (hi, lo) = (a.max(b) / 4, a.min(b) / 4);
    if a % 4 == b % 4 {
        hi * 13 + lo
    } else {
        lo * 13 + hi
    }
}

const fn choose(n: usize, k: usize) -> usize {
    let (mut r, mut i) = (1, 0);
    while i < k {
        if n < k {
            return 0;
        }
        r = r * (n - i) / (i + 1);
        i += 1;
    }
    r
}
/// Boards of three, four or five cards up to renaming suits: for each set of cards the number of
/// its class and the renaming that leads there.
pub struct Boards {
    pub canon: [Vec<u32>; 3],
    pub perm: [Vec<u8>; 3],
    pub list: [Vec<u64>; 3],
    choose: [[u32; 6]; 52],
}
impl Boards {
    pub fn new(c: &Combos) -> Boards {
        let mut ch = [[0; 6]; 52];
        for (n, row) in ch.iter_mut().enumerate() {
            for (k, x) in row.iter_mut().enumerate() {
                *x = choose(n, k) as u32;
            }
        }
        let mut b = Boards { canon: Default::default(), perm: Default::default(), list: Default::default(), choose: ch };
        for s in 0..3 {
            let k = s + 3;
            let total = choose(52, k);
            b.canon[s] = vec![0; total];
            b.perm[s] = vec![0; total];
            let mut set: Vec<u8> = (0..k as u8).collect();
            for i in 0..total {
                debug_assert_eq!(b.index(&set), i);
                // the smallest set any renaming gives
                let (mut best, mut at) = (u64::MAX, 0);
                for (p, su) in c.suits.iter().enumerate() {
                    let m = set.iter().fold(0u64, |m, &x| m | 1 << (x / 4 * 4 + su[x as usize % 4]));
                    if m < best {
                        (best, at) = (m, p);
                    }
                }
                b.perm[s][i] = at as u8;
                let me = set.iter().fold(0u64, |m, &x| m | 1 << x);
                if me == best {
                    b.canon[s][i] = b.list[s].len() as u32;
                    b.list[s].push(me);
                } else {
                    b.canon[s][i] = u32::MAX;
                }
                // next set in colexicographic order
                let mut j = 0;
                while j + 1 < k && set[j] + 1 == set[j + 1] {
                    set[j] = j as u8;
                    j += 1;
                }
                set[j] += 1;
            }
            let mut set: Vec<u8> = (0..k as u8).collect();
            for i in 0..total {
                if b.canon[s][i] == u32::MAX {
                    let su = c.suits[b.perm[s][i] as usize];
                    let mut t: Vec<u8> = set.iter().map(|&x| x / 4 * 4 + su[x as usize % 4]).collect();
                    t.sort();
                    b.canon[s][i] = b.canon[s][b.index(&t)];
                }
                let mut j = 0;
                while j + 1 < k && set[j] + 1 == set[j + 1] {
                    set[j] = j as u8;
                    j += 1;
                }
                set[j] += 1;
            }
        }
        b
    }
    /// `cards` in rising order.
    pub fn index(&self, cards: &[u8]) -> usize {
        cards.iter().enumerate().map(|(i, &c)| self.choose[c as usize][i + 1] as usize).sum()
    }
    /// Number of the board's class and the renaming.
    pub fn find(&self, board: &[u8]) -> (usize, usize) {
        let mut s = [0u8; 5];
        let n = board.len();
        s[..n].copy_from_slice(board);
        s[..n].sort_unstable();
        let i = self.index(&s[..n]);
        (self.canon[n - 3][i] as usize, self.perm[n - 3][i] as usize)
    }
}
