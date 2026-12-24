//! Audit prototype (search lane): what the multiway search's river budget costs on REAL three-way
//! rivers (lab play, the blueprint's ranges, the search's own menu ladder), against a converged
//! vector solve. See vec_river.rs for the solver.
use std::path::Path;
use std::sync::Arc;
use std::time::Instant;

use blueprint::TableBlueprint;
use eval::{Category, Hand};
use lbr::{card_mask, combo_cards, ActionProbs, PublicState, NUM_COMBOS};
use nlhe::{Action, Card, Config, State, Street};
use search::multi::tree::Kind;
use search::multi::{exact_on, DepthRule, ExactHands, LaterHands, MultiFix, MultiSettings, MultiSolve, MultiSpot, RootKeys};

struct Board {
    rank: Vec<u32>,
}

/// One seat's hands: combo numbers, weights, cards, and the hands' order by rank.
struct Side {
    combos: Vec<u16>,
    cards: Vec<[u8; 2]>,
    w: Vec<f32>,
    /// Indices into `combos`, weakest first, with group starts by equal rank over ALL seats:
    order: Vec<u16>,
    /// rank class number (dense over every live combo of the board) of each hand
    class: Vec<u16>,
}

struct Vecs<'a> {
    game: &'a search::multi::MultiGame<ExactHands>,
    sides: Vec<Side>,
    seats: Vec<usize>,
    /// per node: regrets and strategy sums [a * n + h]
    regret: Vec<Vec<f32>>,
    sum: Vec<Vec<f32>>,
    t: f64,
    ends: u64,
}

/// Mass of a seat's hands below, equal and above each of `mine`'s hands, without the hands
/// that share a card with it.
fn masses(me: &Side, him: &Side, r: &[f32], out: &mut [Vec<f32>; 3]) {
    let mut tot = 0f32;
    let mut card = [0f32; 52];
    for (h, &x) in r.iter().enumerate() {
        if x != 0.0 {
            tot += x;
            card[him.cards[h][0] as usize] += x;
            card[him.cards[h][1] as usize] += x;
        }
    }
    let mut below = 0f32;
    let mut bcard = [0f32; 52];
    let mut j = 0;
    let mut i = 0;
    let (n, m) = (me.order.len(), him.order.len());
    while i < n {
        let c = me.class[me.order[i] as usize];
        // his hands of a lower class
        while j < m && him.class[him.order[j] as usize] < c {
            let h = him.order[j] as usize;
            let x = r[h];
            if x != 0.0 {
                below += x;
                bcard[him.cards[h][0] as usize] += x;
                bcard[him.cards[h][1] as usize] += x;
            }
            j += 1;
        }
        // his hands of my class
        let mut e = 0f32;
        let start = j;
        let mut k = j;
        while k < m && him.class[him.order[k] as usize] == c {
            e += r[him.order[k] as usize];
            k += 1;
        }
        while i < n && me.class[me.order[i] as usize] == c {
            let h = me.order[i] as usize;
            let [a, b] = me.cards[h];
            let mut eq = 0f32;
            if e != 0.0 {
                for q in start..k {
                    let g = him.order[q] as usize;
                    let [x, y] = him.cards[g];
                    if x != a && x != b && y != a && y != b {
                        eq += r[g];
                    }
                }
            }
            let lo = below - bcard[a as usize] - bcard[b as usize];
            // the same two cards held by both would be subtracted twice; same class, so not in `below`
            let all = tot - card[a as usize] - card[b as usize] + same(him, r, me.combos[h]);
            out[0][h] = lo;
            out[1][h] = eq;
            out[2][h] = all - lo - eq;
            i += 1;
        }
    }
}
fn same(him: &Side, r: &[f32], combo: u16) -> f32 {
    match him.combos.binary_search(&combo) {
        Ok(i) => r[i],
        Err(_) => 0.0,
    }
}

impl Vecs<'_> {
    fn new<'g>(game: &'g search::multi::MultiGame<ExactHands>, b: &Board) -> Vecs<'g> {
        let mut ranks: Vec<u32> = vec![];
        for r in game.ranges() {
            for &c in &r.combos {
                ranks.push(b.rank[c as usize]);
            }
        }
        ranks.sort();
        ranks.dedup();
        let sides = game
            .ranges()
            .iter()
            .map(|r| {
                let class: Vec<u16> = r.combos.iter().map(|&c| ranks.binary_search(&b.rank[c as usize]).unwrap() as u16).collect();
                let mut order: Vec<u16> = (0..r.combos.len() as u16).collect();
                order.sort_by_key(|&i| class[i as usize]);
                assert!(r.combos.windows(2).all(|x| x[0] < x[1]));
                Side {
                    combos: r.combos.clone(),
                    cards: r.combos.iter().map(|&c| combo_cards(c as usize)).collect(),
                    w: r.weights.iter().map(|&x| x as f32).collect(),
                    order,
                    class,
                }
            })
            .collect::<Vec<_>>();
        let seats: Vec<usize> = game.ranges().iter().map(|r| r.seat).collect();
        let tree = game.tree();
        let size = |id: u32| {
            let n = tree.node(id);
            if n.kind != Kind::Decision {
                return 0;
            }
            let k = seats.iter().position(|&s| s == n.seat as usize).unwrap();
            tree.num_actions(id) * sides[k].combos.len()
        };
        let regret: Vec<Vec<f32>> = (0..tree.len() as u32).map(|i| vec![0.0; size(i)]).collect();
        let sum = regret.clone();
        Vecs { game, sides, seats, regret, sum, t: 0.0, ends: 0 }
    }
    fn strategy(&self, node: u32, m: usize, n: usize, out: &mut [f32]) {
        let r = &self.regret[node as usize];
        let mut tot = vec![0f32; n];
        for a in 0..m {
            for h in 0..n {
                let x = r[a * n + h].max(0.0);
                out[a * n + h] = x;
                tot[h] += x;
            }
        }
        let u = 1.0 / m as f32;
        for a in 0..m {
            for h in 0..n {
                out[a * n + h] = if tot[h] > 0.0 { out[a * n + h] / tot[h] } else { u };
            }
        }
    }
    fn iterate(&mut self) {
        self.t += 1.0;
        for k in 0..self.sides.len() {
            let reach: Vec<Vec<f32>> = self.sides.iter().map(|s| s.w.clone()).collect();
            self.walk(0, k, &reach);
        }
    }
    fn walk(&mut self, node: u32, k: usize, reach: &[Vec<f32>]) -> Vec<f32> {
        let game = self.game;
        let tree = game.tree();
        let nd = tree.node(node);
        let n = self.sides[k].combos.len();
        match nd.kind {
            Kind::Terminal => self.terminal(node, k, reach),
            Kind::Decision => {
                let j = self.seats.iter().position(|&s| s == nd.seat as usize).unwrap();
                let m = tree.num_actions(node);
                let nj = self.sides[j].combos.len();
                let mut s = vec![0f32; m * nj];
                self.strategy(node, m, nj, &mut s);
                let mut next = reach.to_vec();
                if j == k {
                    let mut vals = Vec::with_capacity(m);
                    for a in 0..m {
                        for h in 0..n {
                            next[k][h] = reach[k][h] * s[a * n + h];
                        }
                        vals.push(self.walk(tree.child(node, a), k, &next));
                    }
                    let mut v = vec![0f32; n];
                    for a in 0..m {
                        for h in 0..n {
                            v[h] += s[a * n + h] * vals[a][h];
                        }
                    }
                    let t = self.t;
                    let pos = (t.powf(1.5) / (t.powf(1.5) + 1.0)) as f32;
                    let neg = 0.5f32;
                    let g = ((t / (t + 1.0)).powi(2)) as f32;
                    let r = &mut self.regret[node as usize];
                    let q = &mut self.sum[node as usize];
                    for a in 0..m {
                        for h in 0..n {
                            let x = &mut r[a * n + h];
                            *x += vals[a][h] - v[h];
                            *x *= if *x > 0.0 { pos } else { neg };
                            let y = &mut q[a * n + h];
                            *y = (*y + reach[k][h] * s[a * n + h]) * g;
                        }
                    }
                    v
                } else {
                    let mut v = vec![0f32; n];
                    for a in 0..m {
                        let mut any = false;
                        for h in 0..nj {
                            let x = reach[j][h] * s[a * nj + h];
                            next[j][h] = x;
                            any |= x != 0.0;
                        }
                        if !any {
                            continue;
                        }
                        let c = self.walk(tree.child(node, a), k, &next);
                        for h in 0..n {
                            v[h] += c[h];
                        }
                    }
                    v
                }
            }
            _ => unreachable!("a river subgame"),
        }
    }
    fn terminal(&mut self, node: u32, k: usize, reach: &[Vec<f32>]) -> Vec<f32> {
        self.ends += 1;
        let tree = self.game.tree();
        let n = self.sides[k].combos.len();
        let others: Vec<usize> = (0..self.sides.len()).filter(|&j| j != k).collect();
        let ms: Vec<[Vec<f32>; 3]> = others
            .iter()
            .map(|&j| {
                let mut o = [vec![0f32; n], vec![0f32; n], vec![0f32; n]];
                masses(&self.sides[k], &self.sides[j], &reach[j], &mut o);
                o
            })
            .collect();
        let mut out = vec![0f32; n];
        let p = others.len();
        let all = 3usize.pow(p as u32);
        for code in 0..all {
            let mut ranks = [0u32; nlhe::MAX_PLAYERS];
            ranks[self.seats[k]] = 1;
            let mut c = code;
            let mut cl = [0usize; 6];
            for i in 0..p {
                cl[i] = c % 3;
                ranks[self.seats[others[i]]] = cl[i] as u32;
                c /= 3;
            }
            let f = tree.payoff(node, &ranks, self.seats[k]) as f32;
            if f == 0.0 {
                continue;
            }
            if p == 2 {
                let (x, y) = (&ms[0][cl[0]], &ms[1][cl[1]]);
                for h in 0..n {
                    out[h] += f * x[h] * y[h];
                }
            } else {
                for h in 0..n {
                    let mut x = f;
                    for i in 0..p {
                        x *= ms[i][cl[i]][h];
                    }
                    out[h] += x;
                }
            }
        }
        out
    }
    /// The average strategy of every hand at `node`, [a * n + h].
    fn avg_all(&self, node: u32) -> Vec<f32> {
        let seat = self.game.tree().node(node).seat as usize;
        let k = self.seats.iter().position(|&s| s == seat).unwrap();
        let n = self.sides[k].combos.len();
        let q = &self.sum[node as usize];
        let m = q.len() / n;
        let mut o = vec![0f32; m * n];
        for h in 0..n {
            let t: f32 = (0..m).map(|a| q[a * n + h]).sum();
            for a in 0..m {
                o[a * n + h] = if t > 0.0 { q[a * n + h] / t } else { 1.0 / m as f32 };
            }
        }
        o
    }
    /// `k`'s values below `node`, everyone (k too) playing the average.
    fn follow(&mut self, node: u32, k: usize, reach: &[Vec<f32>], avg: &[Vec<f32>]) -> Vec<f32> {
        let tree = self.game.tree();
        let nd = tree.node(node);
        if nd.kind == Kind::Terminal {
            return self.terminal(node, k, reach);
        }
        let n = self.sides[k].combos.len();
        let j = self.seats.iter().position(|&s| s == nd.seat as usize).unwrap();
        let nj = self.sides[j].combos.len();
        let m = tree.num_actions(node);
        let s = &avg[node as usize];
        let mut v = vec![0f32; n];
        for a in 0..m {
            let child = tree.child(node, a);
            if j == k {
                let c = self.follow(child, k, reach, avg);
                for h in 0..n {
                    v[h] += s[a * n + h] * c[h];
                }
            } else {
                let mut next = reach.to_vec();
                for h in 0..nj {
                    next[j][h] *= s[a * nj + h];
                }
                let c = self.follow(child, k, &next, avg);
                for h in 0..n {
                    v[h] += c[h];
                }
            }
        }
        v
    }
    fn average(&self, node: u32, combo: usize, out: &mut [f64]) {
        let seat = self.game.tree().node(node).seat as usize;
        let k = self.seats.iter().position(|&s| s == seat).unwrap();
        let n = self.sides[k].combos.len();
        let h = self.sides[k].combos.binary_search(&(combo as u16)).unwrap();
        let m = out.len();
        let q = &self.sum[node as usize];
        let t: f64 = (0..m).map(|a| q[a * n + h] as f64).sum();
        for a in 0..m {
            out[a] = if t > 0.0 { q[a * n + h] as f64 / t } else { 1.0 / m as f64 };
        }
    }
}

fn ranks_of(board: &[Card]) -> Vec<u32> {
    let mut rank = vec![0u32; NUM_COMBOS];
    let mask = card_mask(board);
    for c in 0..NUM_COMBOS {
        let [a, b] = combo_cards(c);
        if mask & ((1 << a) | (1 << b)) == 0 {
            let mut h = eval::Hand::new();
            for x in board.iter().chain(&[a, b]) {
                h = h.add(eval::Card::from_index(*x).unwrap());
            }
            rank[c] = h.eval().value() as u32;
        }
    }
    rank
}

const BB: u32 = 100;
const N: usize = 6;

#[derive(Clone, Copy, Debug)]
struct Style {
    p: [f64; 7], // vpip pfr 3bet bet_s call_s bluff aggr
    station: bool,
    size: (f64, f64),
    /// strength exponent and draw lifts (2.2, .45, .3 are the simulator's)
    shape: (f64, f64, f64),
}
const SHAPE: (f64, f64, f64) = (2.2, 0.45, 0.3);
const fn st(p: [f64; 7], station: bool) -> Style {
    Style { p, station, size: (0.5, 0.9), shape: SHAPE }
}
const STATION: Style = st([0.50, 0.08, 0.02, 0.80, 0.30, 0.02, 0.15], true);
const NIT: Style = st([0.14, 0.11, 0.03, 0.80, 0.70, 0.03, 0.50], false);
const TAG: Style = st([0.22, 0.18, 0.06, 0.65, 0.55, 0.12, 0.65], false);
const LAG: Style = st([0.35, 0.28, 0.10, 0.55, 0.45, 0.30, 0.80], false);
const MANIAC: Style = st([0.60, 0.45, 0.20, 0.40, 0.35, 0.50, 0.95], false);
const FISH: Style = st([0.40, 0.06, 0.01, 0.85, 0.35, 0.02, 0.20], false);

/// The hero's continuation styles in rollouts.
const CONT: [Style; 4] = [
    TAG,
    Style { p: [0.25, 0.20, 0.06, 0.45, 0.50, 0.0, 1.0], station: false, size: (0.8, 1.1), shape: SHAPE }, // value, big
    Style { p: [0.20, 0.10, 0.03, 0.80, 0.40, 0.0, 0.5], station: false, size: (0.5, 0.9), shape: SHAPE }, // passive, calls
    Style { p: [0.35, 0.28, 0.10, 0.55, 0.45, 0.40, 0.90], station: false, size: (0.5, 0.9), shape: SHAPE }, // aggressive
];

#[derive(Clone, Copy)]
struct Rg(u64);
impl Rg {
    fn next(&mut self) -> u64 {
        self.0 = self.0.wrapping_add(0x9E37_79B9_7F4A_7C15);
        let mut z = self.0;
        z = (z ^ (z >> 30)).wrapping_mul(0xBF58_476D_1CE4_E5B9);
        z = (z ^ (z >> 27)).wrapping_mul(0x94D0_49BB_1331_11EB);
        z ^ (z >> 31)
    }
    fn f(&mut self) -> f64 {
        (self.next() >> 11) as f64 / (1u64 << 53) as f64
    }
    fn below(&mut self, n: usize) -> usize {
        ((self.next() as u128 * n as u128) >> 64) as usize
    }
}
fn mix(a: u64, b: u64) -> u64 {
    Rg(a ^ b.wrapping_mul(0xD6E8_FEB8_6659_FD93)).next()
}

const RANKING: &str = "AA KK QQ JJ TT 99 88 AKs 77 AQs AJs AKo AQo ATs KQs AJo ATo A9s KJs 66 KQo A7s 55 A8s KTs A9o QJs QTs A6s KJo KTo K9s A4s A5s A8o JTs A7o A3s QTo K8s A5o A6o K7s QJo K9o A2s A4o Q9s 44 J9s A3o K8o K6s K7o K5s K3s JTo Q8s A2o Q7s T9s Q9o 33 K4s K2s Q8o K6o K5o Q6s Q5s J8s Q7o T8s J9o K3o J7s T9o J8o Q6o Q5o K4o K2o Q3s 98s Q4s Q2s J6s J7o T7s J5s 97s 22 T8o J6o Q4o Q3o J4s J3s T6s 87s Q2o 98o J2s J4o 96s 97o J5o T7o T4s 86s T6o T5s 76s J3o T3s 95s 85s J2o 87o 94s T2s 96o T4o 75s T5o 93s 65s 76o 86o 84s T2o T3o 85o 64s 95o 74s 54s 92s 82s 83s 75o 73s 93o 65o 92o 53s 94o 84o 63s 52s 43s 74o 72s 62s 54o 83o 64o 32s 73o 82o 53o 63o 42s 43o 72o 52o 62o 42o 32o";

struct Tables {
    combos: Vec<[Card; 2]>,
    pct: Vec<f64>, // by combo index
    index: Vec<u16>, // [a*52+b]
}
impl Tables {
    fn new() -> Tables {
        let ranks = b"23456789TJQKA";
        let mut place = std::collections::HashMap::new();
        let mut total = 0;
        for c in RANKING.split(' ') {
            total += match c.len() {
                2 => 6,
                _ if c.ends_with('s') => 4,
                _ => 12,
            };
            place.insert(c.to_string(), total as f64 / 1326.0);
        }
        assert_eq!(total, 1326);
        let mut combos = vec![];
        let mut pct = vec![];
        let mut index = vec![0u16; 52 * 52];
        for a in 0..52u8 {
            for b in 0..a {
                let (ra, rb) = (ranks[(a / 4) as usize] as char, ranks[(b / 4) as usize] as char);
                let name = if a / 4 == b / 4 {
                    format!("{ra}{rb}")
                } else {
                    format!("{ra}{rb}{}", if a % 4 == b % 4 { 's' } else { 'o' })
                };
                index[a as usize * 52 + b as usize] = combos.len() as u16;
                index[b as usize * 52 + a as usize] = combos.len() as u16;
                combos.push([a, b]);
                pct.push(place[&name]);
            }
        }
        Tables { combos, pct, index }
    }
    fn at(&self, h: [Card; 2]) -> usize {
        self.index[h[0] as usize * 52 + h[1] as usize] as usize
    }
}

fn straight_high(ranks: u16) -> bool_high {
    let m = (ranks << 1) | ((ranks >> 12) & 1);
    let mut top = 0;
    let mut t = 13;
    while t >= 4 {
        let five = 0b11111u16 << (t - 4);
        if m & five == five {
            top = t;
            break;
        }
        t -= 1;
    }
    top
}
#[allow(non_camel_case_types)]
type bool_high = u16;

/// (base share of hands beaten before the power, draw kind: 0 none, 1 gutshot, 2 strong)
fn raw_strength(hole: [Card; 2], board: &[Card]) -> (f64, u8) {
    let mut h = Hand::new();
    for &c in hole.iter().chain(board) {
        h = h.add(eval::Card::from_index(c).unwrap());
    }
    let rank = h.eval();
    let base = (rank.value() as f64 - 1.0) / 7461.0;
    if !(board.len() == 3 || board.len() == 4) {
        return (base, 0);
    }
    let cat = rank.category();
    let mut best = 0u8;
    if cat < Category::Flush {
        let mut suits = [0u8; 4];
        let mut bs = [0u8; 4];
        for &c in board {
            suits[(c % 4) as usize] += 1;
            bs[(c % 4) as usize] += 1;
        }
        for &c in &hole {
            suits[(c % 4) as usize] += 1;
        }
        for &c in &hole {
            let s = (c % 4) as usize;
            if suits[s] == 4 || (suits[s] == 3 && board.len() == 3 && bs[s] <= 2) {
                best = 2;
            }
        }
    }
    if cat < Category::Straight && best < 2 {
        let mut mine = 0u16;
        let mut only = 0u16;
        for &c in board {
            only |= 1 << (c / 4);
        }
        for &c in &hole {
            mine |= 1 << (c / 4);
        }
        mine |= only;
        let mut outs = 0;
        for r in 0..13u16 {
            if mine & (1 << r) == 0 && straight_high(mine | 1 << r) != 0 && straight_high(only | 1 << r) == 0 {
                outs += 1;
            }
        }
        if outs >= 2 {
            best = 2;
        } else if outs == 1 {
            best = best.max(1);
        }
    }
    (base, best)
}
fn shaped((base, draw): (f64, u8), shape: (f64, f64, f64)) -> f64 {
    let b = base.powf(shape.0);
    match draw {
        2 => b.max(shape.1),
        1 => b.max(shape.2),
        _ => b,
    }
}

/// What a bot reads of the table at its decision.
#[derive(Clone, Copy, Debug)]
struct Ctx {
    preflop: bool,
    current: f64,
    to_call: f64,
    pot: f64,
    total: f64,
    can_raise: bool,
}
fn ctx(s: &State, seat: usize) -> Ctx {
    let owed = (s.max_bet() - s.bets()[seat]).min(s.stacks()[seat]);
    Ctx {
        preflop: s.street() == Street::Preflop,
        current: s.max_bet() as f64,
        to_call: owed as f64,
        pot: s.pot() as f64,
        total: (s.stacks()[seat] + s.bets()[seat]) as f64,
        can_raise: s.legal_actions().raise.is_some(),
    }
}
#[derive(Clone, Copy, PartialEq, Debug)]
enum Cat {
    Fold,
    Check,
    Call,
    Raise,
}
fn cat_of(a: Action) -> Cat {
    match a {
        Action::Fold => Cat::Fold,
        Action::Check => Cat::Check,
        Action::Call => Cat::Call,
        Action::RaiseTo(_) => Cat::Raise,
    }
}

/// The probability of each category, [fold, check, call, raise], for a hand of percentile
/// `pct` (before the flop) or strength `sv` (after it).
#[inline]
fn chances(y: &Style, c: &Ctx, v: f64) -> [f64; 4] {
    let [vpip, pfr, three, bet_s, call_s, bluff, aggr] = y.p;
    let free = c.to_call <= 0.0;
    let bb = BB as f64;
    let mut o = [0.0; 4]; // fold check call raise
    let passive = if free { 1 } else { 0 };
    let along = if free { 1 } else { 2 };
    let raise = if c.can_raise { 3 } else { along };
    if c.preflop {
        if c.current <= bb {
            if v <= pfr {
                o[raise] = 1.0;
            } else if v <= vpip {
                o[along] = 1.0;
            } else {
                o[passive] = 1.0;
            }
            return o;
        }
        let big = c.current >= 25.0 * bb;
        if v <= three * if big { 0.5 } else { 1.0 } {
            o[raise] = 1.0;
            return o;
        }
        let mut cp = (vpip - pfr) * 0.6 + pfr * 0.5;
        if big {
            cp *= 0.4;
        }
        if v <= cp || (y.station && v <= vpip * 0.7 && !big) {
            o[along] = 1.0;
        } else {
            o[passive] = 1.0;
        }
        return o;
    }
    if free {
        let want = if v >= bet_s {
            1.0
        } else if v < 0.35 {
            bluff
        } else {
            0.0
        };
        let p = want * if v >= 0.9 { 1.0 } else { aggr };
        o[raise] += p;
        o[1] += 1.0 - p;
        return o;
    }
    let price = c.to_call / (c.pot + c.to_call);
    let mut left = 1.0;
    if v >= (bet_s + 0.15).max(0.85) {
        o[raise] += aggr;
        left -= aggr;
    }
    let need = price * if y.station { 0.6 } else { 1.0 };
    if v >= (call_s * (0.6 + price)).max(need + 0.1) || (y.station && v >= 0.3) {
        o[2] += left;
    } else {
        o[0] += left;
    }
    o
}

/// The bot's move. `u` one number for the category, `z` one for the size.
#[inline]
fn play(y: &Style, s: &State, c: &Ctx, v: f64, u: f64, z: f64) -> Action {
    let o = chances(y, c, v);
    let mut x = u;
    let mut k = 0;
    for i in 0..4 {
        if o[i] > 0.0 {
            k = i;
            if x < o[i] {
                break;
            }
            x -= o[i];
        }
    }
    match k {
        0 => Action::Fold,
        1 => Action::Check,
        2 => Action::Call,
        _ => {
            let bb = BB as f64;
            let to = if c.preflop {
                if c.current <= bb {
                    c.total.min((3.0 + z) * bb)
                } else if c.total <= 20.0 * bb {
                    c.total
                } else {
                    c.total.min(c.current * 3.0)
                }
            } else if c.to_call <= 0.0 {
                let f = y.size.0 + (y.size.1 - y.size.0) * z;
                c.total.min(c.current + bb.max(f * c.pot))
            } else {
                c.total.min(c.current * 3.0 + c.pot * 0.2)
            };
            raise_to(s, to.round() as u32)
        }
    }
}
fn raise_to(s: &State, to: u32) -> Action {
    let l = s.legal_actions();
    match l.raise {
        Some(r) => Action::RaiseTo(to.clamp(r.min_to, r.max_to)),
        None if l.check => Action::Check,
        None => Action::Call,
    }
}


type Bp = TableBlueprint<Arc<blueprint::Buckets>>;

/// The blueprint read as an action model (six.rs reads the opponents the same way).
struct Reader<'a>(&'a Bp);
impl search::table::ActionModel for Reader<'_> {
    fn probs(&self, before: &PublicState<'_>, action: Action, hands: &[[Card; 2]], out: &mut [f64]) {
        self.0.mapped_action_prob_for_range(before, action, hands, out);
    }
}

struct Buck(Arc<Bp>);
impl LaterHands for Buck {
    fn hand_id(&self, hole: [Card; 2], board: &[Card]) -> u32 {
        use abstract_game::Bucketer;
        self.0.game().bucketer().bucket(hole, board) as u32
    }
}

/// The value of one hand's play over the round: `row(node, out)` gives its strategy.
fn value_of(tree: &search::multi::MultiTree, term: &[Vec<f32>], seat: usize, node: u32, h: usize, row: &mut dyn FnMut(u32, &mut [f64])) -> f64 {
    let nd = tree.node(node);
    if nd.kind == Kind::Terminal {
        return term[node as usize][h] as f64;
    }
    let m = tree.num_actions(node);
    let vals: Vec<f64> = (0..m).map(|a| value_of(tree, term, seat, tree.child(node, a), h, row)).collect();
    if nd.seat as usize == seat {
        let mut o = vec![0.0; m];
        row(node, &mut o);
        (0..m).map(|a| o[a] * vals[a]).sum()
    } else {
        vals.iter().sum()
    }
}
fn best_of(tree: &search::multi::MultiTree, term: &[Vec<f32>], seat: usize, node: u32, h: usize) -> f64 {
    let nd = tree.node(node);
    if nd.kind == Kind::Terminal {
        return term[node as usize][h] as f64;
    }
    let vals = (0..tree.num_actions(node)).map(|a| best_of(tree, term, seat, tree.child(node, a), h));
    if nd.seat as usize == seat {
        vals.fold(f64::MIN, f64::max)
    } else {
        vals.sum()
    }
}
/// The hero's value at every ending, the others playing the average strategies.
fn endings(v: &mut Vecs, k: usize, node: u32, reach: &[Vec<f32>], avg: &[Vec<f32>], out: &mut Vec<Vec<f32>>) {
    let game = v.game;
    let tree = game.tree();
    let nd = tree.node(node);
    if nd.kind == Kind::Terminal {
        out[node as usize] = v.terminal(node, k, reach);
        return;
    }
    let j = v.seats.iter().position(|&s| s == nd.seat as usize).unwrap();
    let n = v.sides[j].combos.len();
    for a in 0..tree.num_actions(node) {
        if j == k {
            endings(v, k, tree.child(node, a), reach, avg, out);
        } else {
            let mut next = reach.to_vec();
            for h in 0..n {
                next[j][h] *= avg[node as usize][a * n + h];
            }
            endings(v, k, tree.child(node, a), &next, avg, out);
        }
    }
}

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let get = |k: &str, d: &str| -> String { args.iter().position(|a| a == k).and_then(|i| args.get(i + 1).cloned()).unwrap_or(d.to_string()) };
    let t = Tables::new();
    let seats = get("--seats", "bp,bp,bp,bp,bp");
    let seed: u64 = get("--seed", "1").parse().unwrap();
    let secs: f64 = get("--secs", "200").parse().unwrap();
    let iters: usize = get("--iters", "192").parse().unwrap();
    let cap: usize = get("--cap", "700").parse().unwrap();
    let per: usize = get("--per", "4").parse().unwrap();
    let budgets: Vec<u64> = get("--budgets", "4096,16384,65536").split(',').map(|x| x.parse().unwrap()).collect();
    let k10 = get("--tables", "");
    let rules = blueprint::ReadRules::parse("never-all-in+near-all-in").unwrap();
    let bp: Arc<Bp> = Arc::new(TableBlueprint::open(Path::new(&get("--bp", "")), Some(Path::new(&k10)), blueprint::Load::Map).unwrap().with_read_rules(rules));
    let names: Vec<String> = seats.split(',').map(|s| s.to_string()).collect();
    let style = |n: &str| match n {
        "station" => Some(STATION), "nit" => Some(NIT), "tag" => Some(TAG), "lag" => Some(LAG), "maniac" => Some(MANIAC), "fish247" => Some(FISH),
        "bp" => None,
        x => panic!("seat {x}"),
    };
    let start_t = Instant::now();
    let mut deals = 0u64;
    let mut met = 0u64; // rivers of three or more with the hero in and a decision to come
    let mut big = 0u64;
    // sums: per arm loss in % of pot and in bb
    let arms = 3 + budgets.len(); // blueprint, S exact 4096, reference, S_fix budgets
    let mut pct: Vec<Vec<f64>> = vec![vec![]; arms];
    let mut bbs: Vec<Vec<f64>> = vec![vec![]; arms];
    let mut time = vec![0.0; arms];
    let (mut sizes, mut hands_n, mut pots, mut ncs) = (vec![], vec![], vec![], vec![]);
    let mut rows = (0u64, 0u64);
    let mut out_of_range = (0u64, 0u64, 0u64); // looks at an opponent's real hand: all, weight 0, pruned
    let mut h = 0usize;
    while start_t.elapsed().as_secs_f64() < secs {
        h += 1;
        deals += 1;
        let deal_seed = mix(seed * 13 + 5, h as u64);
        let cfg = Config::new(&[100 * BB; N], BB / 2, BB, 0, h % N).unwrap();
        let mut s = State::from_seed(&cfg, deal_seed);
        let mut rg = Rg(mix(deal_seed, 77));
        let mut moves: Vec<(State, Action)> = vec![];
        let mut found = None;
        while let Some(p) = s.current_player() {
            if s.street() == Street::River && found.is_none() {
                let live = s.active_mask().count_ones();
                if live >= 3 && !s.is_folded(0) && s.stacks()[0] > 0 {
                    found = Some(s.clone());
                }
                break;
            }
            let hole = s.hole_cards(p);
            let (u, z) = (rg.f(), rg.f());
            let a = match if p == 0 { None } else { style(&names[p - 1]) } {
                Some(y) => {
                    let c = ctx(&s, p);
                    let k = s.street().index();
                    let v = if k == 0 { t.pct[t.at(hole)] } else { shaped(raw_strength(hole, s.board()), y.shape) };
                    play(&y, &s, &c, v, u, z)
                }
                None => {
                    let mut o = ActionProbs::new();
                    bp.action_probs_uncounted(&PublicState::new(&s), hole, &mut o);
                    o.sample(u).unwrap()
                }
            };
            moves.push((s.clone(), a));
            s.apply(a).unwrap();
        }
        let Some(start) = found else { continue };
        met += 1;
        if start.active_mask().count_ones() != 3 {
            continue;
        }
        let mut r = search::table::TableRanges::uniform(N);
        for (st, a) in &moves {
            r.update(&PublicState::new(st), *a, &Reader(&bp));
        }
        let board: Vec<Card> = start.board().to_vec();
        r.remove_cards(&board);
        for q in 1..N {
            if !start.is_folded(q) {
                let hh = start.hole_cards(q);
                let w = r.weight(q, hh);
                let mx = r.seat(q).iter().cloned().fold(0.0, f64::max);
                out_of_range.0 += 1;
                out_of_range.1 += (w <= 0.0) as u64;
                out_of_range.2 += (w < 0.001 * mx) as u64;
            }
        }
        let choice = search::multi::choose(&start, &[], DepthRule::END);
        if choice.tree.decisions() > cap {
            big += 1;
            continue;
        }
        let ranges: Vec<Option<&[f64]>> = (0..N).map(|q| if start.is_folded(q) { None } else { Some(r.seat(q)) }).collect();
        let spot = MultiSpot { start: &start, board: &board, ranges, extras: &[], depth: DepthRule::END, rollout: None, frozen: &[] };
        let set = MultiSettings { threads: 1, batch: 64, seed: deal_seed, prune: 0.001, linear_until: Some(u64::MAX), ..MultiSettings::default() };
        let Ok(holder) = MultiSolve::new(&spot, &choice.rung.menus, ExactHands, &set) else { continue };
        let game = holder.game();
        let tree = game.tree();
        let b = Board { rank: ranks_of(&board) };
        let mut v = Vecs::new(game, &b);
        if !v.seats.contains(&0) || !game.players().contains(&0) {
            continue;
        }
        let k = v.seats.iter().position(|&x| x == 0).unwrap();
        let t0 = Instant::now();
        for _ in 0..iters {
            v.iterate();
        }
        time[2] += t0.elapsed().as_secs_f64();
        let nc = exact_on(game, &|n: u32, c: usize, o: &mut [f64]| v.average(n, c, o), 1);
        ncs.push(100.0 * nc.nash_conv_share());
        let avg: Vec<Vec<f32>> = (0..tree.len() as u32).map(|i| if tree.node(i).kind == Kind::Decision { v.avg_all(i) } else { vec![] }).collect();
        let reach: Vec<Vec<f32>> = v.sides.iter().map(|x| x.w.clone()).collect();
        let mut term: Vec<Vec<f32>> = vec![vec![]; tree.len()];
        endings(&mut v, k, 0, &reach, &avg, &mut term);
        let n = v.sides[k].combos.len();
        let mut mass = vec![1f64; n];
        for j in 0..v.sides.len() {
            if j != k {
                let mut o = [vec![0f32; n], vec![0f32; n], vec![0f32; n]];
                masses(&v.sides[k], &v.sides[j], &reach[j], &mut o);
                for q in 0..n {
                    mass[q] *= (o[0][q] + o[1][q] + o[2][q]).max(0.0) as f64;
                }
            }
        }
        let pot = start.pot() as f64;
        sizes.push(tree.decisions() as f64);
        hands_n.push(v.sides.iter().map(|x| x.combos.len() as f64).sum::<f64>() / 3.0);
        pots.push(pot / BB as f64);
        // S's solve (every hand), then S_fix's, a hand at a time: hands drawn by weight.
        let t0 = Instant::now();
        let mut s_old = MultiSolve::new(&spot, &choice.rung.menus, ExactHands, &set).unwrap();
        s_old.run(4096);
        time[1] += t0.elapsed().as_secs_f64();
        let wt: Vec<f64> = (0..n).map(|q| v.sides[k].w[q] as f64 * mass[q]).collect();
        let tot: f64 = wt.iter().sum();
        let mut acc = vec![vec![]; arms];
        for q in 0..per {
            let mut x = rg.f() * tot;
            let mut hd = 0;
            for i in 0..n {
                hd = i;
                x -= wt[i];
                if x <= 0.0 {
                    break;
                }
            }
            let combo = v.sides[k].combos[hd] as usize;
            let hole = combo_cards(combo);
            let best = best_of(tree, &term, 0, 0, hd);
            let mut add = |arm: usize, val: f64| acc[arm].push((best - val) / mass[hd] / pot);
            // the blueprint's own play, read on this tree by the nearest size
            let bp_row = |node: u32, o: &mut [f64]| {
                let st = tree.state(node);
                let mut pr = ActionProbs::new();
                bp.action_probs_uncounted(&PublicState::new(st), hole, &mut pr);
                for &(a, p) in pr.as_slice() {
                    let m = o.len();
                    let i = match a {
                        Action::RaiseTo(to) => (0..m).filter_map(|i| match tree.action(node, i) { Action::RaiseTo(x) => Some((i, (x as f64 / to as f64).ln().abs())), _ => None }).min_by(|a, b| a.1.partial_cmp(&b.1).unwrap()).map(|x| x.0),
                        _ => (0..m).find(|&i| tree.action(node, i) == a),
                    };
                    let i = i.unwrap_or_else(|| (0..m).find(|&i| matches!(tree.action(node, i), Action::Check | Action::Call)).unwrap());
                    o[i] += p;
                }
            };
            let mut row = |node: u32, o: &mut [f64]| bp_row(node, o);
            add(0, value_of(tree, &term, 0, 0, hd, &mut row));
            // a row never met is the blueprint's, as in play (six.rs, `Unplayed::Unmet`)
            let mut row = |node: u32, o: &mut [f64]| {
                rows.0 += 1;
                if s_old.solver().table().get(s_old.game().decision_key(node, combo)).is_none() {
                    rows.1 += 1;
                    bp_row(node, o)
                } else {
                    s_old.strategy(node, combo, o)
                }
            };
            add(1, value_of(tree, &term, 0, 0, hd, &mut row));
            let mut row = |node: u32, o: &mut [f64]| for a in 0..o.len() { o[a] = avg[node as usize][a * n + hd] as f64 };
            add(2, value_of(tree, &term, 0, 0, hd, &mut row));
            for (i, &bud) in budgets.iter().enumerate() {
                let set = MultiSettings { seed: deal_seed ^ (q as u64 + 1), ..set.clone() };
                let fix = MultiFix { focus: Some((0, combo)), keys: RootKeys::Bucket, count: false };
                let t0 = Instant::now();
                let mut f = MultiSolve::new_with(&spot, &choice.rung.menus, Buck(bp.clone()), &set, &fix).unwrap();
                f.run(bud);
                time[3 + i] += t0.elapsed().as_secs_f64() / per as f64;
                let mut row = |node: u32, o: &mut [f64]| {
                    if f.solver().table().get(f.game().decision_key(node, combo)).is_none() {
                        bp_row(node, o)
                    } else {
                        f.strategy(node, combo, o)
                    }
                };
                add(3 + i, value_of(tree, &term, 0, 0, hd, &mut row));
            }
        }
        for (i, a) in acc.iter().enumerate() {
            let m = a.iter().sum::<f64>() / a.len() as f64;
            pct[i].push(100.0 * m);
            bbs[i].push(m * pot / BB as f64);
        }
    }
    let mean = |x: &[f64]| x.iter().sum::<f64>() / x.len().max(1) as f64;
    let se = |x: &[f64]| { let m = mean(x); (x.iter().map(|y| (y - m).powi(2)).sum::<f64>() / (x.len().max(2) - 1) as f64 / x.len().max(1) as f64).sqrt() };
    let mut st = sizes.clone();
    st.sort_by(|a, b| a.partial_cmp(b).unwrap());
    let spots = sizes.len();
    println!("{seats}: {deals} deals, {met} rivers of three or more with the hero in ({:.2} per 100 hands); {spots} solved (three players), {big} trees over {cap} decision points left out; median {} decision points, mean {:.0} hands a seat, mean pot {:.1} bb; reference NashConv mean {:.2}% of the pot", 100.0 * met as f64 / deals as f64, if spots > 0 { st[spots / 2] } else { 0.0 }, mean(&hands_n), mean(&pots), mean(&ncs));
    println!("  opponents' real hands at the river: {} looks, {:.1}% at weight 0, {:.1}% under the prune", out_of_range.0, 100.0 * out_of_range.1 as f64 / out_of_range.0.max(1) as f64, 100.0 * out_of_range.2 as f64 / out_of_range.0.max(1) as f64);
    println!("  S's rows never met: {:.1}% of the tree's (played by the blueprint)", 100.0 * rows.1 as f64 / rows.0.max(1) as f64);
    let mut label = vec!["the blueprint's own play".to_string(), "S (exact hands), 4096".into(), format!("reference ({iters} vector iterations)")];
    for b in &budgets {
        label.push(format!("S_fix (focus, buckets), {b}"));
    }
    for i in 0..arms {
        println!("  {:<38} loss {:>6.2} ± {:.2} % of the pot, {:.3} ± {:.3} bb a round; {:.3} s a solve", label[i], mean(&pct[i]), se(&pct[i]), mean(&bbs[i]), se(&bbs[i]), time[i] / spots.max(1) as f64);
    }
}
