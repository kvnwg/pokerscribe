//! The table: six seats, seat 0 is the button. Also what the bot looks at when it decides
//! ([`Hand::situation`]) and the moves it considers ([`Hand::menu`]).
pub const N: usize = 6;
pub const SB: i32 = 50;
pub const BB: i32 = 100;
pub const STACK: i32 = 10_000;
/// fold, check or call, three sizes, all in
pub const MOVES: usize = 6;
pub const NOBODY: u8 = 7;

#[derive(Clone, Copy, Debug, PartialEq)]
pub enum Act {
    Fold,
    Call,
    To(i32),
}

#[derive(Clone, Copy, Debug)]
pub struct Hand {
    pub stacks: [i32; N],
    pub bets: [i32; N],
    /// chips of the streets before this one
    pub old_pot: i32,
    pub max_bet: i32,
    pub full_raise: i32,
    pub folded: u8,
    pub acted: u8,
    pub pending: u8,
    pub actor: u8,
    pub street: u8,
    pub over: bool,
    // what the situation is made of
    pub raises: u8,     // before the flop
    pub raiser: u8,     // the last one before the flop
    pub limpers: u8,    // calls before the first raise
    pub callers: u8,    // calls since the last raise, any street
    pub mine: [u8; N],  // before the flop: 0 nothing, 1 limped, 2 called, 3 raised
    pub bumps: u8,      // bets and raises on this street after the flop
    pub better: u8,     // who made the last one
    pub checked: u8,    // who checked on this street
    pub facing: u8,     // size class of the last bet or raise
    pub past: [u8; 2],  // flop, turn: who bet last (NOBODY), plus 8 if there was a raise
    pub deep: u8,       // stack to pot class at the start of the street
}

fn bit(i: usize) -> u8 {
    1 << i
}

impl Hand {
    pub fn new(stacks: [i32; N]) -> Hand {
        let mut h = Hand {
            stacks,
            bets: [0; N],
            old_pot: 0,
            max_bet: BB,
            full_raise: BB,
            folded: 0,
            acted: 0,
            pending: 63,
            actor: 3,
            street: 0,
            over: false,
            raises: 0,
            raiser: NOBODY,
            limpers: 0,
            callers: 0,
            mine: [0; N],
            bumps: 0,
            better: NOBODY,
            checked: 0,
            facing: 0,
            past: [NOBODY; 2],
            deep: 0,
        };
        h.stacks[1] -= SB;
        h.bets[1] = SB;
        h.stacks[2] -= BB;
        h.bets[2] = BB;
        h
    }
    pub fn live(&self) -> u8 {
        63 & !self.folded
    }
    pub fn pot(&self) -> i32 {
        self.old_pot + self.bets.iter().sum::<i32>()
    }
    pub fn to_call(&self) -> i32 {
        let i = self.actor as usize;
        (self.max_bet - self.bets[i]).min(self.stacks[i])
    }
    /// Smallest and largest raise, as the street's total.
    pub fn raise_range(&self) -> Option<(i32, i32)> {
        let i = self.actor as usize;
        let to_call = self.max_bet - self.bets[i];
        if self.stacks[i] <= to_call {
            return None;
        }
        if !(0..N).any(|j| j != i && self.folded & bit(j) == 0 && self.stacks[j] + self.bets[j] > self.max_bet) {
            return None;
        }
        if self.acted & bit(i) != 0 && to_call < self.full_raise {
            return None;
        }
        let all = self.stacks[i] + self.bets[i];
        Some((all.min(self.max_bet + self.full_raise), all))
    }
    fn next_from(&self, from: usize) -> u8 {
        (0..N).map(|k| (from + k) % N).find(|&s| self.pending & bit(s) != 0).unwrap() as u8
    }
    fn size_class(&self, to: i32) -> u8 {
        let i = self.actor as usize;
        let call = self.max_bet - self.bets[i];
        let f = (to - self.max_bet) as f32 / (self.pot() + call) as f32;
        match f {
            f if f < 0.22 => 0,
            f if f < 0.48 => 1,
            f if f < 0.70 => 2,
            f if f < 1.05 => 3,
            f if f < 1.8 => 4,
            _ => 5,
        }
    }
    pub fn apply(&mut self, a: Act) {
        let i = self.actor as usize;
        let b = bit(i);
        match a {
            Act::Fold => self.folded |= b,
            Act::Call => {
                let c = self.to_call();
                if c == 0 {
                    self.checked |= b;
                } else {
                    self.stacks[i] -= c;
                    self.bets[i] += c;
                    self.callers = (self.callers + 1).min(3);
                    if self.street == 0 {
                        if self.raises == 0 {
                            self.limpers = (self.limpers + 1).min(3);
                        }
                        self.mine[i] = if self.raises == 0 { 1 } else { 2 };
                    }
                }
                self.acted |= b;
            }
            Act::To(to) => {
                self.facing = self.size_class(to);
                let inc = to - self.max_bet;
                self.stacks[i] -= to - self.bets[i];
                self.bets[i] = to;
                self.max_bet = to;
                if inc >= self.full_raise {
                    self.full_raise = inc;
                    self.acted = b;
                } else {
                    self.acted |= b;
                }
                self.callers = 0;
                if self.street == 0 {
                    self.raises = (self.raises + 1).min(4);
                    self.raiser = i as u8;
                    self.mine[i] = 3;
                } else {
                    self.bumps = (self.bumps + 1).min(3);
                    self.better = i as u8;
                }
                self.pending = 0;
                for j in 0..N {
                    if self.folded & bit(j) == 0 && self.stacks[j] > 0 {
                        self.pending |= bit(j);
                    }
                }
            }
        }
        self.pending &= !b;
        if self.live().count_ones() <= 1 {
            self.collect();
            self.over = true;
        } else if self.pending == 0 {
            self.end_street();
        } else {
            self.actor = self.next_from(i + 1);
        }
    }
    fn collect(&mut self) {
        // the part of the largest bet that nobody matched goes back
        let (mut top, mut second, mut who) = (0, 0, 0);
        for j in 0..N {
            if self.bets[j] > top {
                second = top;
                top = self.bets[j];
                who = j;
            } else if self.bets[j] > second {
                second = self.bets[j];
            }
        }
        self.stacks[who] += top - second;
        self.bets[who] -= top - second;
        self.old_pot += self.bets.iter().sum::<i32>();
        self.bets = [0; N];
        self.max_bet = 0;
    }
    fn end_street(&mut self) {
        self.collect();
        if self.street == 1 || self.street == 2 {
            self.past[self.street as usize - 1] = self.better + if self.bumps > 1 { 8 } else { 0 };
        }
        let with_chips = (0..N).filter(|&j| self.folded & bit(j) == 0 && self.stacks[j] > 0).count();
        if self.street == 3 || with_chips <= 1 {
            self.over = true;
            return;
        }
        self.street += 1;
        self.full_raise = BB;
        (self.acted, self.checked, self.bumps, self.callers, self.facing) = (0, 0, 0, 0, 0);
        self.better = NOBODY;
        self.pending = 0;
        for j in 0..N {
            if self.folded & bit(j) == 0 && self.stacks[j] > 0 {
                self.pending |= bit(j);
            }
        }
        self.actor = self.next_from(1);
        let s = self.behind() as f32 / self.old_pot as f32;
        self.deep = [0.4, 0.8, 1.4, 2.3, 3.7, 6.0, 10.0].iter().filter(|&&x| s > x).count() as u8;
    }
    /// The largest stack behind that can still be played for by two.
    fn behind(&self) -> i32 {
        let (mut top, mut second) = (0, 0);
        for j in 0..N {
            if self.folded & bit(j) == 0 {
                let s = self.stacks[j] + self.bets[j];
                if s > top {
                    second = top;
                    top = s;
                } else if s > second {
                    second = s;
                }
            }
        }
        second
    }
    /// Chips won or lost by `who`, given everyone's strength on the full board (side pots included).
    pub fn result(&self, who: usize, strength: &[u32; N], start: &[i32; N]) -> f32 {
        let put: [i32; N] = std::array::from_fn(|j| start[j] - self.stacks[j]);
        if self.folded & bit(who) != 0 {
            return -put[who] as f32;
        }
        if self.live().count_ones() == 1 {
            return self.old_pot as f32 - put[who] as f32;
        }
        let mut won = 0.0;
        let mut done = 0;
        while done < put[who] {
            // the next level of contributions that `who` has a share in
            let level = (0..N).filter(|&j| self.folded & bit(j) == 0 && put[j] > done).map(|j| put[j]).min().unwrap();
            let pot: i32 = (0..N).map(|j| (put[j].min(level) - done).max(0)).sum();
            let best = (0..N).filter(|&j| self.folded & bit(j) == 0 && put[j] >= level).map(|j| strength[j]).max().unwrap();
            if strength[who] == best {
                let k = (0..N).filter(|&j| self.folded & bit(j) == 0 && put[j] >= level && strength[j] == best).count();
                won += pot as f32 / k as f32;
            }
            done = level;
        }
        won - put[who] as f32
    }

    /// The moves considered, one for each slot (None: not here). `stretch` changes a size a little
    /// (1.0 = none): in training every bet gets a random stretch, so odd sizes are nothing new.
    pub fn menu(&self, stretch: f32) -> [Option<Act>; MOVES] {
        let mut m = [None; MOVES];
        if self.to_call() > 0 {
            m[0] = Some(Act::Fold);
        }
        // never the first to limp, but for the small blind
        if !(self.street == 0 && self.raises == 0 && self.limpers == 0 && self.actor != 1 && self.actor != 2) {
            m[1] = Some(Act::Call);
        }
        let Some((min, max)) = self.raise_range() else { return m };
        let i = self.actor as usize;
        let call = self.max_bet - self.bets[i];
        let pot = (self.pot() + call) as f32;
        let left = (self.behind().min(max) - self.max_bet).max(0) as f32 / pot;
        let heads_up = self.live().count_ones() == 2;
        let (sizes, jam): ([f32; 3], f32) = if self.street == 0 {
            match self.raises {
                0 => ([0.6, 0.0, 0.0], 0.0),
                1 => ([if i == 1 || i == 2 { 1.1 } else { 0.78 }, 0.0, 0.0], 0.0),
                2 => ([0.55, 0.0, 0.0], 3.5),
                _ => ([0.45, 0.0, 0.0], 9.0),
            }
        } else if self.bumps == 0 {
            match (heads_up, self.street) {
                (true, 1) => ([0.33, 0.75, 0.0], 2.0),
                (true, _) => ([0.4, 0.8, 1.4], 2.6),
                _ => ([0.4, 0.85, 0.0], 1.8),
            }
        } else if self.bumps < 3 {
            if heads_up { ([0.5, 1.0, 0.0], 2.6) } else { ([0.8, 0.0, 0.0], 2.0) }
        } else {
            ([0.0; 3], 99.0)
        };
        for (k, &f) in sizes.iter().enumerate() {
            if f == 0.0 {
                continue;
            }
            let to = (self.max_bet as f32 + f * stretch * pot).round() as i32;
            let to = to.max(min);
            // a raise that leaves little behind is all in
            if (to as f32) < 0.75 * max as f32 && !(k > 0 && m[1 + k] == Some(Act::To(to))) {
                m[2 + k] = Some(Act::To(to));
            }
        }
        if left <= jam || m[2..5].iter().all(|x| x.is_none()) {
            m[5] = Some(Act::To(max));
        }
        m
    }

    /// Everything the bot looks at besides its cards, as one number. Not the whole story of the hand:
    /// situations that differ little share a number.
    pub fn situation(&self) -> u64 {
        let i = self.actor as usize;
        let mut k = Key(1);
        // counted from the first to act after the flop: 0 small blind ... 5 button
        let place = |s: usize| ((s + 5) % 6) as u64;
        // four kinds of place: small blind, big blind, early or middle, late
        let kind = |s: usize| [0u64, 1, 2, 2, 3, 4][place(s) as usize];
        if self.street == 0 {
            k.add(place(i), 6);
            k.add(self.raises as u64, 5);
            k.add(self.mine[i] as u64, 4);
            let after = |m: u8| (0..N).filter(|&j| m & bit(j) != 0 && j != i).count() as u64;
            if self.raises == 0 {
                k.add(self.limpers as u64, 4);
            } else {
                k.add(place(self.raiser as usize), 6);
                k.add(self.callers.min(2) as u64, 3);
                k.add(self.limpers.min(1) as u64, 2);
                let bb = self.max_bet as f32 / BB as f32;
                let size = [2.3, 3.0, 4.2, 6.5, 9.0, 12.0, 17.0, 24.0, 34.0, 60.0].iter().filter(|&&x| bb > x).count();
                k.add(size as u64, 11);
                // those still to act behind who are not yet in with money of their own will
                let fresh = (0..N).fold(0, |m, j| if self.mine[j] == 0 { m | bit(j) } else { m });
                k.add(after(self.pending & fresh).min(2), 3);
                k.add(after(self.pending & !fresh & !bit(self.raiser as usize)).min(2), 3);
            }
            return k.0;
        }
        let mut top = (self.street as u64) << 62;
        let others = self.live() & !bit(i);
        let heads_up = others.count_ones() == 1;
        if heads_up {
            top |= 1 << 61;
        }
        let of = |who: u8| match who & 7 {
            w if w == NOBODY => 0u64,
            w if w as usize == i => 1,
            w if others & bit(w as usize) != 0 => 2,
            _ => 3,
        };
        k.add(self.deep as u64, 8);
        k.add(self.raises.min(3) as u64, 4);
        k.add(of(self.raiser), 4);
        k.add(self.bumps as u64, 4);
        k.add(u64::from(self.checked & bit(i) != 0), 2);
        k.add(if self.bumps > 0 { self.facing as u64 } else { 0 }, 6);
        let past = |p: u8| match (of(p), p >= 8) {
            (3, _) => 0u64,
            (1, true) => 3,
            (2, true) => 4,
            (x, _) => x,
        };
        if heads_up {
            let j = others.trailing_zeros() as usize;
            match self.street {
                1 | 2 => {
                    k.add(kind(i), 5);
                    k.add(kind(j), 5);
                }
                _ => {
                    k.add(u64::from(place(i) > place(j)), 2);
                    k.add(kind(i).min(kind(j)).min(2), 3);
                }
            }
            if self.street >= 2 {
                k.add(past(self.past[0]), 5);
            }
            if self.street == 3 {
                k.add(past(self.past[1]), 5);
            }
        } else {
            k.add(others.count_ones().min(4) as u64, 5);
            // my own bet on this street
            k.add(u64::from(self.bets[i] > 0), 2);
            let behind = (0..N).filter(|&j| j != i && self.pending & bit(j) != 0).count();
            k.add(behind.min(2) as u64, 3);
            let before = (0..N).filter(|&j| others & bit(j) != 0 && place(j) < place(i)).count();
            k.add(before.min(2) as u64, 3);
            k.add(self.callers.min(1) as u64, 2);
            if self.street >= 2 {
                k.add(of(self.past[self.street as usize - 2]).min(2), 3);
            }
        }
        debug_assert!(k.0 >> 61 == 0);
        k.0 | top
    }
}

impl Hand {
    /// Situations much like this one, the closest first, for when this one was never met in training.
    pub fn alike(&self) -> Vec<u64> {
        let mut v = vec![];
        let mut add = |f: &dyn Fn(&mut Hand)| {
            let mut h = *self;
            f(&mut h);
            let k = h.situation();
            if !v.contains(&k) {
                v.push(k);
            }
        };
        add(&|_| ());
        if self.street == 0 {
            if self.raises > 0 {
                for x in [0.77, 1.3, 0.6, 1.7] {
                    add(&|h| h.max_bet = (h.max_bet as f32 * x) as i32);
                    add(&|h| (h.max_bet, h.limpers, h.callers) = ((h.max_bet as f32 * x) as i32, 0, h.callers.min(1)));
                }
            }
            add(&|h| h.limpers = h.limpers.min(1));
            add(&|h| h.callers = 0);
            add(&|h| (h.limpers, h.callers) = (0, 0));
        } else {
            let up = |x: u8, d: i32, top: i32| (x as i32 + d).clamp(0, top) as u8;
            for d in [-1, 1, -2, 2] {
                add(&|h| h.facing = up(h.facing, d, 5));
                add(&|h| h.deep = up(h.deep, d, 7));
                add(&|h| (h.facing, h.deep) = (up(h.facing, d, 5), up(h.deep, d, 7)));
                add(&|h| (h.facing, h.deep) = (up(h.facing, d, 5), up(h.deep, -d, 7)));
            }
            for past in [self.past.map(|x| x & 7), [NOBODY; 2]] {
                for d in [0, -1, 1] {
                    add(&|h| (h.past, h.deep) = (past, up(h.deep, d, 7)));
                    add(&|h| (h.past, h.deep, h.raises) = (past, up(h.deep, d, 7), h.raises.clamp(1, 2)));
                    add(&|h| (h.past, h.deep, h.raises, h.raiser) = (past, up(h.deep, d, 7), 1, NOBODY));
                }
            }
        }
        v
    }
}

struct Key(u64);
impl Key {
    fn add(&mut self, x: u64, n: u64) {
        debug_assert!(x < n);
        self.0 = self.0 * n + x;
    }
}
