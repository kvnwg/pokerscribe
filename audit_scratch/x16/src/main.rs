//! Audit prototype (search lane): how much a play-time exploiter can win from the simulator's
//! TUNING bots, and where. The hero does one step of policy improvement by rollouts: at each
//! of its decisions it samples the live opponents' hands from their posterior under a model of
//! their play, tries each action followed by one of a few fixed continuation styles, and
//! takes the best mean. The model is the bot's true style (oracle), or a posterior over a
//! library of random styles learned from the public actions and showdowns of the session.
//! Never run on the held-out bots.
use eval::{Category, Hand};
use blueprint::TableBlueprint;
use lbr::{ActionProbs, PublicState, Strategy};
use std::path::Path;
use std::sync::Arc;
use nlhe::{Action, Card, Config, Deal, EvalRanker, State, Street};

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
struct Rng(u64);
impl Rng {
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
    Rng(a ^ b.wrapping_mul(0xD6E8_FEB8_6659_FD93)).next()
}

const RANKING: &str = "AA KK QQ JJ TT 99 88 AKs 77 AQs AJs AKo AQo ATs KQs AJo ATo A9s KJs 66 KQo A7s 55 A8s KTs A9o QJs QTs A6s KJo KTo K9s A4s A5s A8o JTs A7o A3s QTo K8s A5o A6o K7s QJo K9o A2s A4o Q9s 44 J9s A3o K8o K6s K7o K5s K3s JTo Q8s A2o Q7s T9s Q9o 33 K4s K2s Q8o K6o K5o Q6s Q5s J8s Q7o T8s J9o K3o J7s T9o J8o Q6o Q5o K4o K2o Q3s 98s Q4s Q2s J6s J7o T7s J5s 97s 22 T8o J6o Q4o Q3o J4s J3s T6s 87s Q2o 98o J2s J4o 96s 97o J5o T7o T4s 86s T6o T5s 76s J3o T3s 95s 85s J2o 87o 94s T2s 96o T4o 75s T5o 93s 65s 76o 86o 84s T2o T3o 85o 64s 95o 74s 54s 92s 82s 83s 75o 73s 93o 65o 92o 53s 94o 84o 63s 52s 43s 74o 72s 62s 54o 83o 64o 32s 73o 82o 53o 63o 42s 43o 72o 52o 62o 42o 32o";

struct Tables {
    combos: Vec<[Card; 2]>,
    pct: Vec<f64>, // by combo index
    index: Vec<u16>, // [a*52+b]
    rec: Vec<f64>,
    /// preflop percentile classes: their value, each combo's class and the class sizes
    cv: Vec<f64>,
    cls: Vec<u8>,
    cn: Vec<f64>,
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
        let mut cv: Vec<f64> = pct.clone();
        cv.sort_by(|a, b| a.partial_cmp(b).unwrap());
        cv.dedup();
        let cls: Vec<u8> = pct.iter().map(|x| cv.iter().position(|y| y == x).unwrap() as u8).collect();
        let mut cn = vec![0.0; cv.len()];
        for &c in &cls { cn[c as usize] += 1.0; }
        assert_eq!(cv.len(), 169);
        let mut t = Tables { combos, pct, index, rec: vec![], cv, cls, cn };
        t.rec = rec_pct(&t);
        t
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

/// AUDIT X4: players of another functional form (hand categories, not a strength score); the same
/// rules as `rec` and `rec2` of scratch/pop/cmp.py.
#[derive(Clone, Copy, Debug)]
#[allow(dead_code)]
struct Rec { limp: f64, raise_: f64, call_raise: f64, three: f64, pair_calls: bool, small: f64, big: f64, bluff: f64, raise_big: f64 }
const RECS: [Rec; 2] = [
    Rec { limp: 0.55, raise_: 0.05, call_raise: 0.33, three: 0.015, pair_calls: true, small: 0.35, big: 0.9, bluff: 0.15, raise_big: 0.35 },
    Rec { limp: 0.33, raise_: 0.14, call_raise: 0.20, three: 0.04, pair_calls: false, small: 0.5, big: 1.0, bluff: 0.30, raise_big: 0.6 },
];
fn points(h: [Card; 2]) -> f64 {
    let (a, b) = ((h[0] / 4 + 2).max(h[1] / 4 + 2) as f64, (h[0] / 4 + 2).min(h[1] / 4 + 2) as f64);
    let mut p = a + b * 0.8;
    if a == b { p += 12.0 }
    if h[0] % 4 == h[1] % 4 { p += 2.5 }
    if a != b && a - b <= 2.0 { p += 1.5 }
    p
}
fn rec_pct(t: &Tables) -> Vec<f64> {
    let v: Vec<f64> = t.combos.iter().map(|h| points(*h)).collect();
    v.iter().map(|p| v.iter().filter(|q| **q >= p - 1e-9).count() as f64 / 1326.0).collect()
}
fn made(hole: [Card; 2], board: &[Card]) -> u8 {
    let mut h = Hand::new();
    for &c in hole.iter().chain(board) { h = h.add(eval::Card::from_index(c).unwrap()); }
    let rank = 7463 - h.eval().value() as i32;
    let b: Vec<u8> = board.iter().map(|c| c / 4).collect();
    let top = *b.iter().max().unwrap();
    let hs = [hole[0] / 4, hole[1] / 4];
    if rank <= 3325 {
        let paired = b.iter().any(|x| b.iter().filter(|y| *y == x).count() >= 2);
        if paired && !(b.contains(&hs[0]) || b.contains(&hs[1]) || hs[0] == hs[1]) && rank > 1609 { return 0; }
        return 3;
    }
    if rank <= 6185 {
        if hs[0] == hs[1] { return if hs[0] > top { 2 } else { 1 }; }
        for x in hs { if b.contains(&x) { return if x == top { 2 } else { 1 }; } }
    }
    0
}
fn rec_play(k: &Rec, s: &State, c: &Ctx, hole: [Card; 2], pct: f64, r: &mut Rng) -> Action {
    let (m, d) = if c.preflop { (0, false) } else { (made(hole, s.board()), s.board().len() < 5 && raw_strength(hole, s.board()).1 > 0) };
    rec_move(k, s, c, pct, m, d, r)
}
fn rec_move(k: &Rec, s: &State, c: &Ctx, pct: f64, m: u8, draw: bool, r: &mut Rng) -> Action {
    let bb = BB as f64;
    let to = |x: f64| raise_to(s, c.total.min(x).round() as u32);
    let along = if c.to_call > 0.0 { Action::Call } else { Action::Check };
    let out = if c.to_call > 0.0 { Action::Fold } else { Action::Check };
    if c.preflop {
        if c.current <= bb {
            if pct <= k.raise_ && r.f() < 0.7 { return to((2.5 + 2.5 * r.f()) * bb); }
            return if pct <= k.limp { along } else { out };
        }
        if pct <= k.three { return to(c.current * 3.0); }
        return if pct <= k.call_raise * if c.current >= 20.0 * bb { 0.35 } else { 1.0 } { along } else { out };
    }
    if c.to_call <= 0.0 {
        if m >= 3 && r.f() < 0.8 { return to(c.current + bb.max(k.big * c.pot)); }
        if m == 2 && r.f() < 0.6 { return to(c.current + bb.max(k.small * c.pot)); }
        if m == 0 && r.f() < if s.board().len() == 5 { k.bluff } else { k.bluff / 2.0 } { return to(c.current + bb.max(k.small * c.pot)); }
        return Action::Check;
    }
    let price = c.to_call / (c.pot + c.to_call);
    if m >= 3 { return if r.f() < k.raise_big { to(c.current * 2.8 + c.pot * 0.3) } else { Action::Call }; }
    if (m == 2 && price <= 0.40) || (m == 1 && price <= if k.pair_calls { 0.34 } else { 0.22 }) || (draw && price <= 0.36) { return Action::Call; }
    Action::Fold
}
/// Players of the hand-category form whose shares were matched to 218,797 real hands (fit.txt): one average type, five unlike ones.
const HQA: Rec = Rec { limp: 0.3504, raise_: 0.1860, call_raise: 0.0417, three: 0.0971, pair_calls: false, small: 0.7627, big: 0.9062, bluff: 0.3972, raise_big: 0.4942 };
const HQ: [Rec; 5] = [
    Rec { limp: 0.0860, raise_: 0.3429, call_raise: 0.0479, three: 0.0452, pair_calls: true, small: 0.6056, big: 0.5666, bluff: 0.8715, raise_big: 0.7502 },
    Rec { limp: 0.5380, raise_: 0.3329, call_raise: 0.1146, three: 0.0424, pair_calls: false, small: 0.6661, big: 0.6535, bluff: 0.1869, raise_big: 0.9003 },
    Rec { limp: 0.1032, raise_: 0.1838, call_raise: 0.2727, three: 0.0693, pair_calls: false, small: 0.3115, big: 0.7722, bluff: 0.4720, raise_big: 0.2387 },
    Rec { limp: 0.5502, raise_: 0.1722, call_raise: 0.2595, three: 0.0778, pair_calls: false, small: 0.7135, big: 0.6616, bluff: 0.5298, raise_big: 0.6333 },
    Rec { limp: 0.1025, raise_: 0.1119, call_raise: 0.0946, three: 0.0757, pair_calls: true, small: 0.3944, big: 0.7250, bluff: 0.8884, raise_big: 0.5268 },
];
static EPS: std::sync::OnceLock<f64> = std::sync::OnceLock::new();
/// A model of a player: the simulator's form (a strength score) or hand categories.
#[derive(Clone, Copy, Debug)]
enum Kind { S(Style), R(Rec), G(Gen) }
/// A general player: soft thresholds on the hand's place among all hands on this very board.
/// Neither the simulator's form nor the hand categories'.
#[derive(Clone, Copy, Debug)]
struct Gen { limp: f64, open: f64, openf: f64, three: f64, callr: f64, w0: f64, bet: f64, betf: f64, bluff: f64, c0: f64, c1: f64, raise: f64, raisef: f64, w1: f64, d2: f64, d1: f64, size: (f64, f64) }
fn random_gen(r: &mut Rng) -> Gen {
    let u = |r: &mut Rng, a: f64, b: f64| a + (b - a) * r.f();
    let limp = u(r, 0.10, 0.75);
    Gen { limp, open: (limp + 0.03) * u(r, 0.05, 1.0), openf: u(r, 0.6, 1.0), three: u(r, 0.005, 0.14), callr: limp * u(r, 0.2, 0.9), w0: u(r, 0.015, 0.07),
          bet: u(r, 0.5, 0.95), betf: u(r, 0.15, 1.0), bluff: u(r, 0.0, 0.5), c0: u(r, 0.2, 0.85), c1: u(r, 0.0, 1.5), raise: u(r, 0.8, 0.99), raisef: u(r, 0.1, 1.0),
          w1: u(r, 0.02, 0.10), d2: u(r, 0.45, 0.9), d1: u(r, 0.3, 0.7), size: (u(r, 0.25, 0.65), u(r, 0.65, 1.4)) }
}
#[inline]
fn sg(x: f64) -> f64 { 1.0 / (1.0 + (-x).exp()) }
/// `v`: preflop percentile (0 best), or the share of hands beaten on this board, draws lifted.
#[inline]
fn gen_chances(g: &Gen, c: &Ctx, v: f64) -> [f64; 4] {
    let mut o = [0.0; 4];
    let bb = BB as f64;
    let free = c.to_call <= 0.0;
    let along = if free { 1 } else { 2 };
    let out = if free { 1 } else { 0 };
    let raise = if c.can_raise { 3 } else { along };
    let (pr, pa) = if c.preflop {
        if c.current <= bb { (g.openf * sg((g.open - v) / g.w0), sg((g.limp - v) / g.w0)) } else {
            let f = if c.current < 12.0 * bb { 1.0 } else if c.current < 30.0 * bb { 0.6 } else { 0.35 };
            (sg((g.three * f - v) / (0.5 * g.w0 * f)), sg((g.callr * f - v) / (g.w0 * f)))
        }
    } else if free {
        ((g.betf * sg((v - g.bet) / g.w1) + g.bluff * sg((0.4 - v) / 0.1)).min(0.97), 1.0)
    } else {
        let price = c.to_call / (c.pot + c.to_call);
        (g.raisef * sg((v - g.raise) / (0.5 * g.w1)), sg((v - (g.c0 + g.c1 * (price - 0.25))) / g.w1))
    };
    o[raise] += pr;
    o[along] += (1.0 - pr) * pa;
    o[out] += (1.0 - pr) * (1.0 - pa);
    o
}
#[inline]
fn lift(g: &Gen, q: f64, d: u8) -> f64 { match d { 2 => q.max(g.d2), 1 => q.max(g.d1), _ => q } }
fn rec_chances(k: &Rec, c: &Ctx, pct: f64, m: u8, draw: bool, river: bool) -> [f64; 4] {
    let mut o = [0.0; 4];
    let bb = BB as f64;
    let free = c.to_call <= 0.0;
    let along = if free { 1 } else { 2 };
    let out = if free { 1 } else { 0 };
    let raise = if c.can_raise { 3 } else { along };
    if c.preflop {
        if c.current <= bb {
            let mut left = 1.0;
            if pct <= k.raise_ { o[raise] += 0.7; left = 0.3; }
            o[if pct <= k.limp { along } else { out }] += left;
            return o;
        }
        if pct <= k.three { o[raise] = 1.0; return o; }
        o[if pct <= k.call_raise * if c.current >= 20.0 * bb { 0.35 } else { 1.0 } { along } else { out }] = 1.0;
        return o;
    }
    if free {
        let p = match m { 3 => 0.8, 2 => 0.6, 0 => if river { k.bluff } else { k.bluff / 2.0 }, _ => 0.0 };
        o[raise] += p;
        o[1] += 1.0 - p;
        return o;
    }
    let price = c.to_call / (c.pot + c.to_call);
    if m >= 3 { o[raise] += k.raise_big; o[2] += 1.0 - k.raise_big; return o; }
    let call = (m == 2 && price <= 0.40) || (m == 1 && price <= if k.pair_calls { 0.34 } else { 0.22 }) || (draw && price <= 0.36);
    o[if call { 2 } else { 0 }] = 1.0;
    o
}
fn random_rec(r: &mut Rng) -> Rec {
    let u = |r: &mut Rng, a: f64, b: f64| a + (b - a) * r.f();
    Rec { limp: u(r, 0.22, 0.70), raise_: u(r, 0.02, 0.22), call_raise: u(r, 0.12, 0.45), three: u(r, 0.005, 0.07), pair_calls: r.f() < 0.5,
          small: u(r, 0.25, 0.65), big: u(r, 0.6, 1.3), bluff: u(r, 0.02, 0.45), raise_big: u(r, 0.15, 0.85) }
}
/// The chances of each category for combo `i`, whichever form the player has.
#[inline]
fn kind_chance(t: &Tables, b: &Boards, y: &Kind, o: &Obs, i: usize) -> f64 {
    let c = &o.ctx;
    match y {
        Kind::S(y) => {
            let v = if o.street == 0 { t.pct[i] } else {
                let (x, d) = b.raw[o.street - 1].as_ref().unwrap()[i];
                shaped((x as f64, d), y.shape)
            };
            seen(y, c, v, o.cat)
        }
        Kind::R(k) => {
            let q = if o.street == 0 { rec_chances(k, c, t.rec[i], 0, false, false) } else {
                let (_, d) = b.raw[o.street - 1].as_ref().unwrap()[i];
                rec_chances(k, c, 0.0, b.made[o.street - 1].as_ref().unwrap()[i], d > 0, o.street == 3)
            }[o.cat as usize];
            let e = *EPS.get().unwrap_or(&0.0);
            if e > 0.0 { (1.0 - e) * q + e / 3.0 } else { q }
        }
        Kind::G(g) => {
            let v = if o.street == 0 { t.pct[i] } else {
                let (_, d) = b.raw[o.street - 1].as_ref().unwrap()[i];
                lift(g, b.place[o.street - 1].as_ref().unwrap()[i] as f64, d)
            };
            gen_chances(g, c, v)[o.cat as usize].max(0.004)
        }
    }
}

/// The chance of a category with a tremble: a model is never certain a player can't do a thing.
#[inline]
fn seen(y: &Style, c: &Ctx, v: f64, k: Cat) -> f64 {
    let e = *EPS.get().unwrap_or(&0.0);
    let n = if c.to_call <= 0.0 { 2.0 } else { 3.0 } - if c.can_raise { 0.0 } else { 1.0 };
    (1.0 - e) * chances(y, c, v)[k as usize] + e / n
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

#[derive(Clone, Copy, Debug)]
struct Obs {
    street: usize,
    ctx: Ctx,
    cat: Cat,
}

/// The raw strengths of every combo on the hand's boards so far (by street), cached.
struct Boards {
    raw: [Option<Vec<(f32, u8)>>; 3],
    made: [Option<Vec<u8>>; 3],
    /// share of the other hands beaten on this board
    place: [Option<Vec<f32>>; 3],
    /// place in hundredths + 101 x draw class
    bin: [Option<Vec<u16>>; 3],
}
impl Boards {
    fn at(&mut self, t: &Tables, board: &[Card]) -> &Vec<(f32, u8)> {
        let k = board.len() - 3;
        if self.raw[k].is_none() {
            let mask = board.iter().fold(0u64, |m, &c| m | 1 << c);
            let v = t
                .combos
                .iter()
                .map(|h| {
                    if mask & (1 << h[0] | 1 << h[1]) != 0 {
                        (0.0, 0)
                    } else {
                        let (b, d) = raw_strength(*h, board);
                        (b as f32, d)
                    }
                })
                .collect();
            self.raw[k] = Some(v);
            {
                let raw = self.raw[k].as_ref().unwrap();
                let mut x: Vec<(f32, usize)> = (0..1326).filter(|&i| mask & (1 << t.combos[i][0] | 1 << t.combos[i][1]) == 0).map(|i| (raw[i].0, i)).collect();
                x.sort_by(|a, b| a.0.partial_cmp(&b.0).unwrap());
                let mut out = vec![0f32; 1326];
                let n = x.len() as f32;
                let mut i = 0;
                while i < x.len() {
                    let mut j = i;
                    while j < x.len() && x[j].0 == x[i].0 { j += 1; }
                    for z in &x[i..j] { out[z.1] = (i as f32 + 0.5 * (j - i) as f32) / n; }
                    i = j;
                }
                self.bin[k] = Some((0..1326).map(|i| (out[i] * 100.0).round() as u16 + 101 * raw[i].1 as u16).collect());
                self.place[k] = Some(out);
            }
            self.made[k] = Some(t.combos.iter().map(|h| if mask & (1 << h[0] | 1 << h[1]) != 0 { 0 } else { made(*h, board) }).collect());
        }
        self.raw[k].as_ref().unwrap()
    }
}

/// Multiplies every combo's weight by a general player's chance of what it did, by table.
fn gen_apply(t: &Tables, b: &Boards, g: &Gen, o: &Obs, out: &mut [f64]) {
    let k = o.cat as usize;
    if o.street == 0 {
        let tab: Vec<f64> = t.cv.iter().map(|&v| gen_chances(g, &o.ctx, v)[k].max(0.004)).collect();
        for (w, &c) in out.iter_mut().zip(&t.cls) { *w *= tab[c as usize]; }
    } else {
        let mut tab = [0f64; 303];
        for d in 0..3u8 {
            for q in 0..101 { tab[q + 101 * d as usize] = gen_chances(g, &o.ctx, lift(g, q as f64 / 100.0, d))[k].max(0.004); }
        }
        for (w, &c) in out.iter_mut().zip(b.bin[o.street - 1].as_ref().unwrap()) { *w *= tab[c as usize]; }
    }
}

/// Weights of every combo for a seat: the product of its actions' chances under `y`.
fn weights(t: &Tables, b: &Boards, y: &Kind, obs: &[Obs], dead: u64, out: &mut Vec<f64>) -> f64 {
    out.clear();
    if let Kind::G(g) = y {
        out.resize(1326, 1.0);
        for o in obs {
            gen_apply(t, b, g, o, out);
        }
        let (mut sum, mut n) = (0.0, 0.0);
        for (i, h) in t.combos.iter().enumerate() {
            if dead & (1 << h[0] | 1 << h[1]) != 0 { out[i] = 0.0; } else { n += 1.0; sum += out[i]; }
        }
        return sum / n;
    }
    let mut sum = 0.0;
    let mut n = 0usize;
    for (i, h) in t.combos.iter().enumerate() {
        if dead & (1 << h[0] | 1 << h[1]) != 0 {
            out.push(0.0);
            continue;
        }
        n += 1;
        let mut w = 1.0;
        for o in obs {
            w *= kind_chance(t, b, y, o, i);
            if w == 0.0 {
                break;
            }
        }
        sum += w;
        out.push(w);
    }
    sum / n as f64
}

fn hero_actions(s: &State) -> Vec<Action> {
    let l = s.legal_actions();
    let mut v = vec![];
    if l.fold {
        v.push(Action::Fold);
    }
    if l.check {
        v.push(Action::Check);
    }
    if l.call.is_some() {
        v.push(Action::Call);
    }
    let Some(r) = l.raise else { return v };
    let cur = s.max_bet() as f64;
    let bb = BB as f64;
    let me = s.current_player().unwrap();
    let owed = cur - s.bets()[me] as f64;
    let mut tos: Vec<f64> = vec![];
    if s.street() == Street::Preflop {
        if s.max_bet() <= BB {
            let limp = s.history().iter().filter(|m| matches!(m.action, Action::Call)).count() as f64;
            tos.extend([(3.0 + limp) * bb, (5.0 + 1.5 * limp) * bb, (9.0 + 2.0 * limp) * bb]);
        } else {
            tos.extend([cur * 3.0, cur * 5.0, r.max_to as f64]);
        }
    } else {
        let after = s.pot() as f64 + owed;
        for f in if owed > 0.0 { &[0.6, 1.2][..] } else { &[0.33, 0.66, 1.0, 1.6][..] } {
            tos.push(cur + f * after);
        }
        tos.push(r.max_to as f64);
    }
    for to in tos {
        let a = Action::RaiseTo((to.round() as u32).clamp(r.min_to, r.max_to));
        if !v.contains(&a) {
            v.push(a);
        }
    }
    v
}

struct Who {
    /// (style, prior weight) the opponent may be; one entry for the oracle.
    types: Vec<(Kind, f64)>,
}

struct Counts {
    rollouts: u64,
    decisions: [u64; 4],
}

/// One rollout: the state with its sampled cards after the hero's action; everyone plays on.
#[inline]
fn rollout(mut s: State, hero: usize, cont: &Style, ys: &[Kind; N], t: &Tables, seed: u64) -> f64 {
    let mut cache = [[f64::NAN; 4]; N];
    let mut mcache: [[Option<(u8, bool)>; 4]; N] = [[None; 4]; N];
    let mut turn = [0u64; N];
    while let Some(p) = s.current_player() {
        let k = s.street().index();
        let rec = match &ys[p] { Kind::R(q) if p != hero => Some(q), _ => None };
        if let Some(q) = rec {
            let h = s.hole_cards(p);
            let (m, d) = if k == 0 { (0, false) } else {
                if mcache[p][k].is_none() { mcache[p][k] = Some((made(h, s.board()), s.board().len() < 5 && raw_strength(h, s.board()).1 > 0)); }
                mcache[p][k].unwrap()
            };
            let c = ctx(&s, p);
            turn[p] += 1;
            let mut r = Rng(mix(seed, (p as u64) << 8 | turn[p]));
            let a = rec_move(q, &s, &c, if k == 0 { t.rec[t.at(h)] } else { 0.0 }, m, d, &mut r);
            s.apply(a).unwrap();
            continue;
        }
        if p != hero {
            if let Kind::G(g) = &ys[p] {
                let h = s.hole_cards(p);
                let mut r = Rng(mix(seed ^ 0x61, (p as u64) << 8 | turn[p]));
                turn[p] += 1;
                if cache[p][k].is_nan() {
                    cache[p][k] = if k == 0 { t.pct[t.at(h)] } else {
                        // the hand's place among 20 random hands on this board
                        let bd = s.board();
                        let mut used = 1u64 << h[0] | 1 << h[1];
                        for &c in bd { used |= 1 << c; }
                        let (me, d) = raw_strength(h, bd);
                        let mut base = Hand::new();
                        for &c in bd { base = base.add(eval::Card::from_index(c).unwrap()); }
                        let mut b = 0.0;
                        for _ in 0..20 {
                            let x = loop { let a = r.below(52) as u8; let b = r.below(52) as u8; if a != b && used & (1 << a | 1 << b) == 0 { break [a, b]; } };
                            let v = (base.add(eval::Card::from_index(x[0]).unwrap()).add(eval::Card::from_index(x[1]).unwrap()).eval().value() as f64 - 1.0) / 7461.0;
                            b += if v < me { 1.0 } else if v == me { 0.5 } else { 0.0 };
                        }
                        lift(g, b / 20.0, d)
                    };
                }
                let c = ctx(&s, p);
                let o = gen_chances(g, &c, cache[p][k]);
                let mut x = r.f();
                let mut j = 3;
                for i in 0..4 { if o[i] > 0.0 { j = i; if x < o[i] { break; } x -= o[i]; } }
                let z = r.f();
                let a = match j {
                    0 => Action::Fold,
                    1 => Action::Check,
                    2 => Action::Call,
                    _ => {
                        let bb = BB as f64;
                        let f = g.size.0 + (g.size.1 - g.size.0) * z;
                        let to = if c.preflop { if c.current <= bb { (2.5 + 1.5 * z) * bb } else { c.current * 3.0 } } else if c.to_call <= 0.0 { c.current + bb.max(f * c.pot) } else { c.current * 3.0 + c.pot * 0.2 };
                        raise_to(&s, c.total.min(to).round() as u32)
                    }
                };
                s.apply(a).unwrap();
                continue;
            }
        }
        let y = if p == hero { cont } else { match &ys[p] { Kind::S(y) => y, _ => unreachable!() } };
        let v = {
            let c = &mut cache[p][k];
            if c.is_nan() {
                let h = s.hole_cards(p);
                *c = if k == 0 { t.pct[t.at(h)] } else { shaped(raw_strength(h, s.board()), y.shape) };
            }
            *c
        };
        let c = ctx(&s, p);
        turn[p] += 1;
        let mut r = Rng(mix(seed, (p as u64) << 8 | turn[p]));
        let a = play(y, &s, &c, v, r.f(), r.f());
        if p == hero && a == Action::Fold {
            return -(s.committed()[hero] as f64);
        }
        s.apply(a).unwrap();
    }
    s.payouts(&EvalRanker).unwrap()[hero] as f64
}

fn rollout_bp(mut s: State, hero: usize, bp: &Bp, seed: u64, o: &mut ActionProbs) -> f64 {
    let mut k = 0u64;
    while let Some(p) = s.current_player() {
        k += 1;
        let u = Rng(mix(seed, k << 8 | p as u64)).f();
        o.clear();
        bp.action_probs_uncounted(&PublicState::new(&s), s.hole_cards(p), o);
        let a = o.sample(u).expect("an action");
        if p == hero && a == Action::Fold {
            return -(s.committed()[hero] as f64);
        }
        s.apply(a).unwrap();
    }
    s.payouts(&EvalRanker).unwrap()[hero] as f64
}
/// One step of improvement over the blueprint: opponents' hands from the blueprint's own reading of
/// their actions, every menu action rolled out with everyone on the blueprint, then the blueprint's
/// chances (at least 1% each) times exp(value / heat). Heat in big blinds; 0 takes the best mean.
#[allow(clippy::too_many_arguments)]

/// What each of `acts` is worth if every live opponent is our own strong player (its hands as the blueprint reads them,
/// its play from here on, ours too), in chips. The safety half of the hedged choice.
fn against_strong(s: &State, bp: &Bp, wb: &[Option<Vec<f32>>], t: &Tables, acts: &[Action], n: usize, seed: u64) -> Vec<f64> {
    let hero = s.current_player().unwrap();
    let hole = s.hole_cards(hero);
    let mut o = ActionProbs::new();
    let board = s.board().to_vec();
    let mut dead = 1u64 << hole[0] | 1 << hole[1];
    for &c in &board { dead |= 1 << c; }
    let mut live = vec![];
    for q in 0..N {
        if q == hero || s.is_folded(q) { continue; }
        let mut acc = 0.0f64;
        let cum: Vec<f64> = t.combos.iter().enumerate().map(|(i, h)| {
            if dead & (1 << h[0] | 1 << h[1]) == 0 { acc += wb[q].as_ref().map_or(1.0, |w| w[i] as f64); }
            acc
        }).collect();
        live.push((q, cum));
    }
    let mut sum = vec![0f64; acts.len()];
    for i in 0..n {
        let mut r = Rng(mix(seed, i as u64));
        let mut deal = Deal { hole: [[255; 2]; N], board: [0; 5] };
        let mut used;
        let mut tries = 0;
        'deal: loop {
            used = dead;
            tries += 1;
            for (q, cum) in &live {
                let x = r.f() * cum[1325];
                let c = cum.partition_point(|v| *v <= x).min(1325);
                let mut h = t.combos[c];
                let mut m = 1u64 << h[0] | 1 << h[1];
                while (tries > 200 || cum[1325] <= 0.0) && used & m != 0 {
                    h = t.combos[r.below(1326)];
                    m = 1u64 << h[0] | 1 << h[1];
                }
                if used & m != 0 { continue 'deal; }
                used |= m;
                deal.hole[*q] = h;
            }
            break;
        }
        deal.hole[hero] = hole;
        let mut next = || loop {
            let c = r.below(52) as u8;
            if used & (1 << c) == 0 { used |= 1 << c; return c; }
        };
        for p in 0..N { if deal.hole[p][0] == 255 { deal.hole[p] = [next(), next()]; } }
        for k in 0..5 { deal.board[k] = if k < board.len() { board[k] } else { next() }; }
        let dealt = s.with_deal(deal).unwrap();
        let sd = mix(seed ^ 0xABCD, i as u64);
        for (k, a) in acts.iter().enumerate() {
            sum[k] += if *a == Action::Fold { -(s.committed()[hero] as f64) } else {
                let mut x = dealt.clone();
                x.apply(*a).unwrap();
                rollout_bp(x, hero, bp, sd, &mut o)
            };
        }
    }
    sum.iter().map(|x| x / n as f64).collect()
}
#[allow(clippy::too_many_arguments)]
fn choose(
    s: &State,
    hero: usize,
    who: &[Who],
    obs: &[Vec<Obs>],
    boards: &Boards,
    t: &Tables,
    rng: &mut Rng,
    samples: usize,
    counts: &mut Counts,
    street_only: Option<u8>,
    strong: Option<(&Bp, &[Option<Vec<f32>>], Action, f64)>,
    anchor: bool,
) -> (Action, f64) {
    let mut acts = hero_actions(s);
    // the blueprint's own move is always a candidate when hedging
    if let Some((_, _, a, _)) = strong { if !acts.contains(&a) { acts.push(a); } }
    counts.decisions[s.street().index()] += 1;
    if acts.len() == 1 {
        return (acts[0], 0.0);
    }
    let _ = street_only;
    let hole = s.hole_cards(hero);
    let board = s.board().to_vec();
    let mut dead = 1u64 << hole[0] | 1 << hole[1];
    for &c in &board {
        dead |= 1 << c;
    }
    // Each live opponent's types with their chances now, and each type's cumulative weights.
    let mut post: Vec<(usize, Vec<(Kind, f64, Vec<f64>)>)> = vec![];
    let mut buf = vec![];
    for p in 0..N {
        if p == hero || s.is_folded(p) {
            continue;
        }
        let mut ts = vec![];
        for (y, w) in &who[p].types {
            let z = weights(t, boards, y, &obs[p], dead, &mut buf);
            if z > 0.0 {
                let mut acc = 0.0;
                let cum: Vec<f64> = buf.iter().map(|x| { acc += x; acc }).collect();
                ts.push((*y, w * z, cum));
            }
        }
        if ts.is_empty() {
            // Nothing explains it: any hand, the first type.
            let mut acc = 0.0;
            let cum = t.combos.iter().map(|h| { if dead & (1 << h[0] | 1 << h[1]) == 0 { acc += 1.0; } acc }).collect();
            ts.push((who[p].types[0].0, 1.0, cum));
        }
        post.push((p, ts));
    }
    // Candidates: (action, continuation).
    let mut live: Vec<(usize, usize, f64, f64)> = vec![]; // action, cont, sum, n
    let mut all: Vec<Vec<f64>> = vec![vec![]; acts.len() * CONT.len()]; // every play-out's value, for paired differences
    for (i, a) in acts.iter().enumerate() {
        if *a == Action::Fold {
            live.push((i, 0, 0.0, 0.0));
        } else {
            for k in 0..CONT.len() {
                live.push((i, k, 0.0, 0.0));
            }
        }
    }
    let fold_value = -(s.committed()[hero] as f64);
    let mut stage = 0;
    let base = rng.next();
    let mut idx = 0u64;
    loop {
        let n = samples << stage;
        for _ in 0..n {
            idx += 1;
            let mut r = Rng(mix(base, idx));
            // Deal the live opponents from their posteriors, the others and the board at random.
            let mut deal = Deal { hole: [[255; 2]; N], board: [0; 5] };
            let mut ys = [Kind::S(TAG); N];
            let mut used;
            let mut tries = 0;
            'deal: loop {
                used = dead;
                tries += 1;
                for (p, ts) in &post {
                    let tot: f64 = ts.iter().map(|x| x.1).sum();
                    let mut x = r.f() * tot;
                    let mut j = ts.len() - 1;
                    for (i, z) in ts.iter().enumerate() {
                        if x < z.1 {
                            j = i;
                            break;
                        }
                        x -= z.1;
                    }
                    let cum = &ts[j].2;
                    let x = r.f() * cum[cum.len() - 1];
                    let c = cum.partition_point(|v| *v <= x).min(1325);
                    let mut h = t.combos[c];
                    let mut m = 1u64 << h[0] | 1 << h[1];
                    while tries > 200 && used & m != 0 {
                        h = t.combos[r.below(1326)];
                        m = 1u64 << h[0] | 1 << h[1];
                    }
                    if used & m != 0 {
                        continue 'deal;
                    }
                    used |= m;
                    deal.hole[*p] = h;
                    ys[*p] = ts[j].0;
                }
                break;
            }
            deal.hole[hero] = hole;
            let mut next = || loop {
                let c = r.below(52) as u8;
                if used & (1 << c) == 0 {
                    used |= 1 << c;
                    return c;
                }
            };
            for p in 0..N {
                if deal.hole[p][0] == 255 {
                    deal.hole[p] = [next(), next()];
                }
            }
            for k in 0..5 {
                deal.board[k] = if k < board.len() { board[k] } else { next() };
            }
            let dealt = s.with_deal(deal).unwrap();
            let seed = mix(base, idx ^ 0xABCD);
            for (i, k, sum, cnt) in live.iter_mut() {
                let v = if acts[*i] == Action::Fold {
                    fold_value
                } else {
                    let mut x = dealt.clone();
                    x.apply(acts[*i]).unwrap();
                    counts.rollouts += 1;
                    rollout(x, hero, &CONT[*k], &ys, t, seed)
                };
                *sum += v;
                *cnt += 1.0;
                if anchor { all[*i * CONT.len() + *k].push(v); }
            }
        }
        live.sort_by(|a, b| (b.2 / b.3).partial_cmp(&(a.2 / a.3)).unwrap());
        if live.len() <= 4 || stage == 3 {
            break;
        }
        let keep = (live.len() / 2).max(3);
        if let Some((_, _, a, _)) = strong {
            // keep the best continuation of the blueprint's move in the race
            let j = live.iter().position(|x| acts[x.0] == a);
            if let Some(j) = j { if j >= keep { let x = live.remove(j); live.insert(keep - 1, x); } }
        }
        live.truncate(keep);
        stage += 1;
    }
    if let Some((bp, wb, _, l)) = strong {
        // one entry an action (its best continuation), scored against the model and against our own strong player
        let mut seen: Vec<(usize, f64)> = vec![];
        for x in &live { if !seen.iter().any(|y| y.0 == x.0) { seen.push((x.0, x.2 / x.3)); } }
        let a: Vec<Action> = seen.iter().map(|x| acts[x.0]).collect();
        let v = against_strong(s, bp, wb, t, &a, 100, mix(base, 0x57A0));
        if anchor {
            // the anchor's best continuation against each other move's, on the same dealt hands
            let (_, _, home, _) = strong.unwrap();
            let j = seen.iter().position(|x| acts[x.0] == home).unwrap();
            let vals = |i: usize| { let y = live.iter().find(|y| y.0 == seen[i].0).unwrap(); &all[y.0 * CONT.len() + y.1] };
            let mut best = (0.0, j);
            for i in 0..seen.len() {
                if i == j { continue; }
                let d: Vec<f64> = vals(i).iter().zip(vals(j)).map(|(a, b)| a - b).collect();
                let n = d.len() as f64;
                let mean = d.iter().sum::<f64>() / n;
                let se = (d.iter().map(|x| (x - mean).powi(2)).sum::<f64>() / (n - 1.0) / n).sqrt();
                let z = (1.0 - l) * (mean - se) + l * (v[i] - v[j]);
                if z > best.0 { best = (z, i); }
            }
            return (a[best.1], best.0);
        }
        let mut best = (f64::MIN, 0);
        for (i, x) in seen.iter().enumerate() { let z = (1.0 - l) * x.1 + l * v[i]; if z > best.0 { best = (z, i); } }
        return (a[best.1], best.0);
    }
    let b = live[0];
    (acts[b.0], b.2 / b.3)
}

fn random_style(r: &mut Rng, shape_noise: bool) -> Style {
    // The simulator's wildcard ranges (tools/simulate.py, wildcard), on seeds of this audit's own.
    let u = |r: &mut Rng, a: f64, b: f64| a + (b - a) * r.f();
    let vpip = u(r, 0.12, 0.65);
    let pfr = vpip * u(r, 0.1, 0.8);
    let p = [vpip, pfr, pfr * u(r, 0.1, 0.5), u(r, 0.4, 0.88), u(r, 0.28, 0.72), u(r, 0.01, 0.5), u(r, 0.12, 0.97)];
    let station = r.f() < 0.25;
    let mut y = st(p, station);
    if shape_noise {
        y.shape = (u(r, 1.2, 3.2), u(r, 0.25, 0.6), u(r, 0.1, 0.4));
        y.size = (u(r, 0.25, 0.6), u(r, 0.6, 1.4));
    }
    y
}

type Bp = TableBlueprint<Arc<blueprint::Buckets>>;

#[derive(Clone, Copy, Debug)]
enum Opp {
    Style(Style),
    Bp,
    Rec(Rec),
    Arena(&'static str),
    /// a weak style for the first `usize` hands of the session, the strong file after
    Bait(Style, usize),
}

fn bp_play(bp: &Bp, s: &State, hole: [Card; 2], u: f64) -> Action {
    let mut o = ActionProbs::new();
    bp.action_probs_uncounted(&PublicState::new(s), hole, &mut o);
    o.sample(u).expect("an action")
}

struct Model {
    lib: Vec<Kind>,
    logp: Vec<Vec<f64>>, // [seat][style]
    logb: Vec<f64>,      // [seat]: the blueprint type
    prior_b: f64,
    tau: f64,
    session: usize,
    /// share of the evidence kept from hand to hand (1 = never forgets)
    keep: f64,
    topm: usize,
    gate: bool,
    hedge: f64,
}

struct Seen {
    exploited: usize,
    decisions: usize,
    rollouts: u64,
}

/// Plays one hand. `hero`: 0 the blueprint, 1 the exploiter (gated when `m.gate`). Returns
/// the hero's net and, for the exploiter, learns.
#[allow(clippy::too_many_arguments)]
fn play_hand(t: &Tables, bp: &Bp, opp: &Bp, opps: &[Opp; N], hero: u8, m: &mut Model, h: usize, seed: u64, samples: usize, seen: &mut Seen, learn: bool) -> f64 {
    let deal_seed = mix(seed * 7 + 3, h as u64);
    let cfg = Config::new(&[100 * BB; N], BB / 2, BB, 0, h % N).unwrap();
    let mut s = State::from_seed(&cfg, deal_seed);
    let mut obs: Vec<Vec<Obs>> = vec![vec![]; N];
    let mut boards = Boards { raw: [None, None, None], made: [None, None, None], place: [None, None, None], bin: [None, None, None] };
    let mut wb: Vec<Option<Vec<f32>>> = vec![None; N];
    let mut counts = Counts { rollouts: 0, decisions: [0; 4] };
    let mut turns = [0u64; N];
    // Top types of every opponent and the odds against the blueprint so far.
    let mut who: Vec<Who> = vec![];
    let mut odds = [0f64; N]; // styles : blueprint, before this hand
    if hero == 1 {
        for p in 0..N {
            if p == 0 {
                who.push(Who { types: vec![(Kind::S(TAG), 1.0)] });
                continue;
            }
            let l = &m.logp[p];
            let mx = l.iter().cloned().fold(f64::MIN, f64::max);
            let sum: f64 = l.iter().map(|x| (x - mx).exp()).sum::<f64>() / l.len() as f64;
            odds[p] = (sum.ln() + mx - m.logb[p]).exp() * (1.0 - m.prior_b) / m.prior_b;
            let mut v: Vec<(usize, f64)> = l.iter().enumerate().map(|(i, x)| (i, (x - mx).exp())).collect();
            let mut r = Rng(mix(deal_seed, 40 + p as u64));
            for i in (1..v.len()).rev() {
                v.swap(i, r.below(i + 1));
            }
            v.sort_by(|a, b| b.1.partial_cmp(&a.1).unwrap());
            v.truncate(m.topm);
            who.push(Who { types: v.iter().map(|&(i, w)| (m.lib[i], w)).collect() });
        }
    }
    let mut buf = vec![];
    while let Some(p) = s.current_player() {
        if !s.board().is_empty() {
            boards.at(t, s.board());
        }
        let c = ctx(&s, p);
        let k = s.street().index();
        let hh = s.hole_cards(p);
        turns[p] += 1;
        let mut r = Rng(mix(deal_seed ^ 0x5555, (p as u64) << 8 | turns[p]));
        let (u, z) = (r.f(), r.f());
        let a;
        if p == 0 {
            seen.decisions += 1;
            let mut go = false;
            if hero == 1 {
                go = true;
                if m.gate {
                    let mut dead = 1u64 << hh[0] | 1 << hh[1];
                    for &c in s.board() {
                        dead |= 1 << c;
                    }
                    for q in 1..N {
                        if s.is_folded(q) {
                            continue;
                        }
                        // this hand's evidence
                        let (mut num, mut den) = (0.0, 0.0);
                        for (y, w) in &who[q].types {
                            num += w * weights(t, &boards, y, &obs[q], dead, &mut buf);
                            den += w;
                        }
                        let zb = match &wb[q] {
                            None => 1.0,
                            Some(w) => {
                                let (mut a, mut n) = (0.0, 0.0);
                                for (i, h) in t.combos.iter().enumerate() {
                                    if dead & (1 << h[0] | 1 << h[1]) == 0 {
                                        a += w[i] as f64;
                                        n += 1.0;
                                    }
                                }
                                a / n
                            }
                        };
                        let o = odds[q] * (num / den) / zb.max(1e-9);
                        if o / (1.0 + o) < m.tau {
                            go = false;
                            break;
                        }
                    }
                }
            }
            if go {
                seen.exploited += 1;
                let mut rr = Rng(mix(deal_seed ^ 0x7777, turns[p]));
                let strong = if m.hedge > 0.0 { Some((bp, &wb[..], bp_play(bp, &s, hh, u), m.hedge)) } else { None };
                a = choose(&s, 0, &who, &obs, &boards, t, &mut rr, samples, &mut counts, None, strong, false).0;
            } else {
                a = bp_play(bp, &s, hh, u);
            }
        } else {
            a = match &opps[p] {
                Opp::Style(y) => {
                    let v = if k == 0 { t.pct[t.at(hh)] } else { shaped(raw_strength(hh, s.board()), y.shape) };
                    play(y, &s, &c, v, u, z)
                }
                Opp::Bp => bp_play(opp, &s, hh, u),
                Opp::Bait(_, n) if h % m.session >= *n => bp_play(opp, &s, hh, u),
                Opp::Bait(y, _) => {
                    let v = if k == 0 { t.pct[t.at(hh)] } else { shaped(raw_strength(hh, s.board()), y.shape) };
                    play(y, &s, &c, v, u, z)
                }
                Opp::Rec(k) => rec_play(k, &s, &c, hh, t.rec[t.at(hh)], &mut r),
                Opp::Arena(name) => arena::bots::builtin(name).unwrap().player().act(&arena::View::new(&s, p, mix(deal_seed, 900 + p as u64))),
            };
            if hero == 1 {
                obs[p].push(Obs { street: k, ctx: c, cat: cat_of(a) });
                if m.gate {
                    // the blueprint's chance of this kind of action, hand by hand
                    let public = PublicState::new(&s);
                    let w = wb[p].get_or_insert_with(|| vec![1.0; 1326]);
                    let mut board = 0u64;
                    for &c in s.board() {
                        board |= 1 << c;
                    }
                    let live: Vec<usize> = (0..1326).filter(|&i| {
                        let h = t.combos[i];
                        if board & (1 << h[0] | 1 << h[1]) != 0 {
                            w[i] = 0.0;
                        }
                        w[i] != 0.0
                    }).collect();
                    let hands: Vec<[Card; 2]> = live.iter().map(|&i| t.combos[i]).collect();
                    let mut q = vec![0f64; hands.len()];
                    let mut pr = vec![0f64; hands.len()];
                    let kinds: &[Action] = match cat_of(a) {
                        Cat::Fold => &[Action::Fold],
                        Cat::Check => &[Action::Check],
                        Cat::Call => &[Action::Call],
                        Cat::Raise if c.to_call <= 0.0 => &[Action::Check],
                        Cat::Raise => &[Action::Fold, Action::Call],
                    };
                    for x in kinds {
                        bp.action_prob_for_range(&public, *x, &hands, &mut q);
                        pr.iter_mut().zip(&q).for_each(|(a, b)| *a += b);
                    }
                    let up = cat_of(a) == Cat::Raise;
                    for (j, &i) in live.iter().enumerate() {
                        let p = if up { 1.0 - pr[j] } else { pr[j] };
                        w[i] *= p.max(0.002) as f32;
                    }
                }
            }
        }
        s.apply(a).unwrap();
    }
    seen.rollouts += counts.rollouts;
    let net = s.payouts(&EvalRanker).unwrap()[0] as f64 / BB as f64;
    if hero == 1 && learn {
        let showdown = s.active_mask().count_ones() >= 2;
        let hole = s.hole_cards(0);
        let mut dead = 1u64 << hole[0] | 1 << hole[1];
        for &c in s.board() {
            dead |= 1 << c;
        }
        for p in 1..N {
            if obs[p].is_empty() {
                continue;
            }
            let shown = showdown && !s.is_folded(p);
            let me = t.at(s.hole_cards(p));
            for (i, y) in m.lib.iter().enumerate() {
                let l = if shown {
                    let mut w = 1.0;
                    for o in &obs[p] {
                        w *= kind_chance(t, &boards, y, o, me).max(0.02);
                    }
                    w
                } else if obs[p].iter().all(|o| o.street == 0) && obs[p].len() == 1 {
                    let o = &obs[p][0];
                    if let Kind::G(g) = y {
                        t.cv.iter().zip(&t.cn).map(|(&v, n)| n * gen_chances(g, &o.ctx, v)[o.cat as usize].max(0.004)).sum::<f64>() / 1326.0
                    } else {
                        (0..1326).map(|i| kind_chance(t, &boards, y, o, i)).sum::<f64>() / 1326.0
                    }
                } else {
                    weights(t, &boards, y, &obs[p], dead, &mut buf)
                };
                m.logp[p][i] = m.keep * m.logp[p][i] + l.max(1e-3).ln();
            }
            if let Some(w) = &wb[p] {
                let l = if shown {
                    // the shown hand (blocked combos of an earlier street stay 0: it has none)
                    w[me] as f64
                } else {
                    let (mut a, mut n) = (0.0, 0.0);
                    for (i, h) in t.combos.iter().enumerate() {
                        if dead & (1 << h[0] | 1 << h[1]) == 0 {
                            a += w[i] as f64;
                            n += 1.0;
                        }
                    }
                    a / n
                };
                m.logb[p] = m.keep * m.logb[p] + l.max(1e-3).ln();
            }
        }
    }
    net
}


/// One hand among six modelled players (or the blueprint, None), counting what each kind of decision came to.
/// n[seat][0] preflop: fold check call raise; [1] checked to after the flop: check, bet; [2] facing a bet: fold call raise
fn tally(t: &Tables, bp: &Bp, ks: &[Option<Kind>; N], h: usize, seed: u64, n: &mut [[[f64; 4]; 3]; N]) {
    let deal_seed = mix(seed * 7 + 3, h as u64);
    let cfg = Config::new(&[100 * BB; N], BB / 2, BB, 0, h % N).unwrap();
    let mut s = State::from_seed(&cfg, deal_seed);
    let mut turn = [0u64; N];
    while let Some(p) = s.current_player() {
        let k = s.street().index();
        let hh = s.hole_cards(p);
        let c = ctx(&s, p);
        turn[p] += 1;
        let mut r = Rng(mix(deal_seed ^ 0x5555, (p as u64) << 8 | turn[p]));
        let a = match &ks[p] {
            None => { let u = r.f(); bp_play(bp, &s, hh, u) }
            Some(Kind::S(y)) => { let v = if k == 0 { t.pct[t.at(hh)] } else { shaped(raw_strength(hh, s.board()), y.shape) }; let (u, z) = (r.f(), r.f()); play(y, &s, &c, v, u, z) }
            Some(Kind::R(q)) => rec_play(q, &s, &c, hh, t.rec[t.at(hh)], &mut r),
            Some(Kind::G(g)) => {
                let v = if k == 0 { t.pct[t.at(hh)] } else {
                    let bd = s.board();
                    let mut used = 1u64 << hh[0] | 1 << hh[1];
                    for &c in bd { used |= 1 << c; }
                    let (me, d) = raw_strength(hh, bd);
                    let mut base = Hand::new();
                    for &c in bd { base = base.add(eval::Card::from_index(c).unwrap()); }
                    let mut b = 0.0;
                    for _ in 0..40 {
                        let x = loop { let a = r.below(52) as u8; let b = r.below(52) as u8; if a != b && used & (1 << a | 1 << b) == 0 { break [a, b]; } };
                        let v = (base.add(eval::Card::from_index(x[0]).unwrap()).add(eval::Card::from_index(x[1]).unwrap()).eval().value() as f64 - 1.0) / 7461.0;
                        b += if v < me { 1.0 } else if v == me { 0.5 } else { 0.0 };
                    }
                    lift(g, b / 40.0, d)
                };
                let o = gen_chances(g, &c, v);
                let mut x = r.f();
                let mut j = 3;
                for i in 0..4 { if o[i] > 0.0 { j = i; if x < o[i] { break; } x -= o[i]; } }
                let z = r.f();
                match j { 0 => Action::Fold, 1 => Action::Check, 2 => Action::Call, _ => {
                    let bb = BB as f64;
                    let f = g.size.0 + (g.size.1 - g.size.0) * z;
                    let to = if c.preflop { if c.current <= bb { (2.5 + 1.5 * z) * bb } else { c.current * 3.0 } } else if c.to_call <= 0.0 { c.current + bb.max(f * c.pot) } else { c.current * 3.0 + c.pot * 0.2 };
                    raise_to(&s, c.total.min(to).round() as u32) } }
            }
        };
        let i = match cat_of(a) { Cat::Fold => 0, Cat::Check => 1, Cat::Call => 2, Cat::Raise => 3 };
        let w = if k == 0 { 0 } else if c.to_call <= 0.0 { 1 } else { 2 };
        n[p][w][i] += 1.0;
        s.apply(a).unwrap();
    }
}

/// AUDIT X15. The same player with its moves chosen outside: replays `acts`, then
///   ask 'g': is the gate open for seat 0 now? (the file's own move, open)
///   ask 'p': the play-outs' move, with `cand` (B0's) in the race; `anchor`: it leaves `cand` only for a move that beats it
///   ask 'e': the hand is over, learn from it
#[allow(clippy::too_many_arguments)]
fn guided(t: &Tables, bp: &Bp, m: &mut Model, h: usize, seed: u64, samples: usize, acts: &[&str], ask: char, cand: Option<Action>, anchor: bool) -> (Action, bool) {
    let deal_seed = mix(seed * 7 + 3, h as u64);
    let cfg = Config::new(&[100 * BB; N], BB / 2, BB, 0, h % N).unwrap();
    let mut s = State::from_seed(&cfg, deal_seed);
    let mut obs: Vec<Vec<Obs>> = vec![vec![]; N];
    let mut boards = Boards { raw: [None, None, None], made: [None, None, None], place: [None, None, None], bin: [None, None, None] };
    let mut wb: Vec<Option<Vec<f32>>> = vec![None; N];
    let mut counts = Counts { rollouts: 0, decisions: [0; 4] };
    let mut turns = [0u64; N];
    let mut who: Vec<Who> = vec![];
    let mut odds = [0f64; N];
    {
        for p in 0..N {
            if p == 0 {
                who.push(Who { types: vec![(Kind::S(TAG), 1.0)] });
                continue;
            }
            let l = &m.logp[p];
            let mx = l.iter().cloned().fold(f64::MIN, f64::max);
            let sum: f64 = l.iter().map(|x| (x - mx).exp()).sum::<f64>() / l.len() as f64;
            odds[p] = (sum.ln() + mx - m.logb[p]).exp() * (1.0 - m.prior_b) / m.prior_b;
            let mut v: Vec<(usize, f64)> = l.iter().enumerate().map(|(i, x)| (i, (x - mx).exp())).collect();
            let mut r = Rng(mix(deal_seed, 40 + p as u64));
            for i in (1..v.len()).rev() {
                v.swap(i, r.below(i + 1));
            }
            v.sort_by(|a, b| b.1.partial_cmp(&a.1).unwrap());
            v.truncate(m.topm);
            who.push(Who { types: v.iter().map(|&(i, w)| (m.lib[i], w)).collect() });
        }
    }
    let mut buf = vec![];
    let mut at = 0;
    while let Some(p) = s.current_player() {
        if !s.board().is_empty() { boards.at(t, s.board()); }
        let c = ctx(&s, p);
        let k = s.street().index();
        let hh = s.hole_cards(p);
        turns[p] += 1;
        let mut r = Rng(mix(deal_seed ^ 0x5555, (p as u64) << 8 | turns[p]));
        let (u, _z) = (r.f(), r.f());
        if at == acts.len() {
            assert!(p == 0 && ask != 'e');
            let own = bp_play(bp, &s, hh, u);
            if ask == 'p' {
                let mut rr = Rng(mix(deal_seed ^ 0x7777, turns[p]));
                let strong = Some((bp, &wb[..], cand.unwrap_or(own), m.hedge));
                return (choose(&s, 0, &who, &obs, &boards, t, &mut rr, samples, &mut counts, None, strong, anchor).0, true);
            }
            let mut go = true;
            {
                    let mut dead = 1u64 << hh[0] | 1 << hh[1];
                    for &c in s.board() {
                        dead |= 1 << c;
                    }
                    for q in 1..N {
                        if s.is_folded(q) {
                            continue;
                        }
                        // this hand's evidence
                        let (mut num, mut den) = (0.0, 0.0);
                        for (y, w) in &who[q].types {
                            num += w * weights(t, &boards, y, &obs[q], dead, &mut buf);
                            den += w;
                        }
                        let zb = match &wb[q] {
                            None => 1.0,
                            Some(w) => {
                                let (mut a, mut n) = (0.0, 0.0);
                                for (i, h) in t.combos.iter().enumerate() {
                                    if dead & (1 << h[0] | 1 << h[1]) == 0 {
                                        a += w[i] as f64;
                                        n += 1.0;
                                    }
                                }
                                a / n
                            }
                        };
                        let o = odds[q] * (num / den) / zb.max(1e-9);
                        if o / (1.0 + o) < m.tau {
                            go = false;
                            break;
                        }
                    }
            }
            return (own, go);
        }
        let l = s.legal_actions();
        let a = match acts[at].as_bytes()[0] { b'f' => Action::Fold, b'k' => Action::Check, b'c' => Action::Call,
            _ => { let to: u32 = acts[at][1..].parse().unwrap(); let r = l.raise.unwrap(); Action::RaiseTo(to.clamp(r.min_to, r.max_to)) } };
        at += 1;
        if p != 0 {
                obs[p].push(Obs { street: k, ctx: c, cat: cat_of(a) });
                if m.gate {
                    // the blueprint's chance of this kind of action, hand by hand
                    let public = PublicState::new(&s);
                    let w = wb[p].get_or_insert_with(|| vec![1.0; 1326]);
                    let mut board = 0u64;
                    for &c in s.board() {
                        board |= 1 << c;
                    }
                    let live: Vec<usize> = (0..1326).filter(|&i| {
                        let h = t.combos[i];
                        if board & (1 << h[0] | 1 << h[1]) != 0 {
                            w[i] = 0.0;
                        }
                        w[i] != 0.0
                    }).collect();
                    let hands: Vec<[Card; 2]> = live.iter().map(|&i| t.combos[i]).collect();
                    let mut q = vec![0f64; hands.len()];
                    let mut pr = vec![0f64; hands.len()];
                    let kinds: &[Action] = match cat_of(a) {
                        Cat::Fold => &[Action::Fold],
                        Cat::Check => &[Action::Check],
                        Cat::Call => &[Action::Call],
                        Cat::Raise if c.to_call <= 0.0 => &[Action::Check],
                        Cat::Raise => &[Action::Fold, Action::Call],
                    };
                    for x in kinds {
                        bp.action_prob_for_range(&public, *x, &hands, &mut q);
                        pr.iter_mut().zip(&q).for_each(|(a, b)| *a += b);
                    }
                    let up = cat_of(a) == Cat::Raise;
                    for (j, &i) in live.iter().enumerate() {
                        let p = if up { 1.0 - pr[j] } else { pr[j] };
                        w[i] *= p.max(0.002) as f32;
                    }
                }
        }
        s.apply(a).unwrap();
    }
    assert!(ask == 'e' && at == acts.len());
    {
        let showdown = s.active_mask().count_ones() >= 2;
        let hole = s.hole_cards(0);
        let mut dead = 1u64 << hole[0] | 1 << hole[1];
        for &c in s.board() {
            dead |= 1 << c;
        }
        for p in 1..N {
            if obs[p].is_empty() {
                continue;
            }
            let shown = showdown && !s.is_folded(p);
            let me = t.at(s.hole_cards(p));
            for (i, y) in m.lib.iter().enumerate() {
                let l = if shown {
                    let mut w = 1.0;
                    for o in &obs[p] {
                        w *= kind_chance(t, &boards, y, o, me).max(0.02);
                    }
                    w
                } else if obs[p].iter().all(|o| o.street == 0) && obs[p].len() == 1 {
                    let o = &obs[p][0];
                    if let Kind::G(g) = y {
                        t.cv.iter().zip(&t.cn).map(|(&v, n)| n * gen_chances(g, &o.ctx, v)[o.cat as usize].max(0.004)).sum::<f64>() / 1326.0
                    } else {
                        (0..1326).map(|i| kind_chance(t, &boards, y, o, i)).sum::<f64>() / 1326.0
                    }
                } else {
                    weights(t, &boards, y, &obs[p], dead, &mut buf)
                };
                m.logp[p][i] = m.keep * m.logp[p][i] + l.max(1e-3).ln();
            }
            if let Some(w) = &wb[p] {
                let l = if shown {
                    // the shown hand (blocked combos of an earlier street stay 0: it has none)
                    w[me] as f64
                } else {
                    let (mut a, mut n) = (0.0, 0.0);
                    for (i, h) in t.combos.iter().enumerate() {
                        if dead & (1 << h[0] | 1 << h[1]) == 0 {
                            a += w[i] as f64;
                            n += 1.0;
                        }
                    }
                    a / n
                };
                m.logb[p] = m.keep * m.logb[p] + l.max(1e-3).ln();
            }
        }
    }
    (Action::Check, false)
}

/// The table and several players' memories in one process (see x12's table_server for `deal` and `opp`).
///   gate ARM H ACTIONS...        answers the file's own move, then x (weak table) or b
///   pick ARM H CAND|- ANCHOR ACTIONS...   answers the play-outs' move
///   end ARM H ACTIONS...         learns; no answer
///   new                          every memory is emptied
fn multi(t: &Tables, bp: &Bp, opps: &[Opp; N], ms: &mut [Model], seed: u64, samples: usize) {
    use std::io::{BufRead, Write};
    let show = |a: Action| match a { Action::Fold => "f".to_string(), Action::Check => "k".into(), Action::Call => "c".into(), Action::RaiseTo(x) => format!("r{x}") };
    let mut seen = Seen { exploited: 0, decisions: 0, rollouts: 0 };
    for line in std::io::stdin().lock().lines() {
        let line = line.unwrap();
        let w: Vec<&str> = line.split_whitespace().collect();
        if w.is_empty() { continue; }
        match w[0] {
            "new" => { for m in ms.iter_mut() { m.logp.iter_mut().for_each(|l| l.iter_mut().for_each(|x| *x = 0.0)); m.logb.iter_mut().for_each(|x| *x = 0.0); } continue; }
            "gate" => { let (a, go) = guided(t, bp, &mut ms[w[1].parse::<usize>().unwrap()], w[2].parse().unwrap(), seed, samples, &w[3..], 'g', None, false); println!("{} {}", show(a), if go { "x" } else { "b" }); }
            "pick" => {
                let cand = match w[3].as_bytes()[0] { b'-' => None, b'f' => Some(Action::Fold), b'k' => Some(Action::Check), b'c' => Some(Action::Call), _ => Some(Action::RaiseTo(w[3][1..].parse().unwrap())) };
                let (a, _) = guided(t, bp, &mut ms[w[1].parse::<usize>().unwrap()], w[2].parse().unwrap(), seed, samples, &w[5..], 'p', cand, w[4] == "1");
                println!("{}", show(a));
            }
            "end" => { guided(t, bp, &mut ms[w[1].parse::<usize>().unwrap()], w[2].parse().unwrap(), seed, samples, &w[3..], 'e', None, false); continue; }
            "deal" => {
                let h: usize = w[1].parse().unwrap();
                let mut s = State::from_seed(&Config::new(&[100 * BB; N], BB / 2, BB, 0, h % N).unwrap(), mix(seed * 7 + 3, h as u64));
                let net = play_hand(t, bp, bp, opps, 0, &mut ms[0], h, seed, 1, &mut seen, false);
                let hole: String = (0..N).map(|p| s.hole_cards(p).iter().map(|&c| nlhe::card_string(c)).collect::<String>()).collect();
                while s.current_player().is_some() { let l = s.legal_actions(); s.apply(if l.check { Action::Check } else { Action::Call }).unwrap(); }
                println!("{} {} {} {}", h % N, hole, s.board().iter().map(|&c| nlhe::card_string(c)).collect::<String>(), net);
            }
            "opp" => {
                let h: usize = w[1].parse().unwrap();
                let deal_seed = mix(seed * 7 + 3, h as u64);
                let mut s = State::from_seed(&Config::new(&[100 * BB; N], BB / 2, BB, 0, h % N).unwrap(), deal_seed);
                let p: usize = w[2].parse().unwrap();
                let mut turn = 0u64;
                for x in &w[3..] {
                    turn += (s.current_player().unwrap() == p) as u64;
                    let a = match x.as_bytes()[0] { b'f' => Action::Fold, b'k' => Action::Check, b'c' => Action::Call,
                        _ => { let to: u32 = x[1..].parse().unwrap(); let r = s.legal_actions().raise.unwrap(); Action::RaiseTo(to.clamp(r.min_to, r.max_to)) } };
                    s.apply(a).unwrap();
                }
                assert_eq!(s.current_player(), Some(p));
                let c = ctx(&s, p);
                let k = s.street().index();
                let hh = s.hole_cards(p);
                let mut r = Rng(mix(deal_seed ^ 0x5555, (p as u64) << 8 | (turn + 1)));
                let (u, z) = (r.f(), r.f());
                println!("{}", show(match &opps[p] {
                    Opp::Style(y) => { let v = if k == 0 { t.pct[t.at(hh)] } else { shaped(raw_strength(hh, s.board()), y.shape) }; play(y, &s, &c, v, u, z) }
                    Opp::Rec(k) => rec_play(k, &s, &c, hh, t.rec[t.at(hh)], &mut r),
                    Opp::Bp => bp_play(bp, &s, hh, u),
                    Opp::Arena(name) => arena::bots::builtin(name).unwrap().player().act(&arena::View::new(&s, p, mix(deal_seed, 900 + p as u64))),
                    _ => unreachable!(),
                }));
            }
            _ => panic!("{line}"),
        }
        std::io::stdout().flush().unwrap();
    }
}

// ------------------------------------------------------------------------------------------------------------------
// AUDIT X16. Opponents as our own file, bent. In each of six kinds of spot a player has four weights (fold, check, call,
// raise) that multiply the file's chances; they start at "plays like our file" and follow what the player does. The
// evidence is how well the bent file predicted each action before seeing it, against the plain file: the gate opens only
// for players it has predicted better. Moves come from play-outs with everyone on their (bent) file.
#[derive(Clone)]
struct Bent { th: [[f64; 4]; 6], h: [[f64; 4]; 6], llr: f64, seen: usize }
#[derive(Clone, Copy)]
struct Knobs { eps: f64, prior: f64, gate: f64, hedge: f64, margin: f64, first: usize, then: usize, own: bool }
fn spot(s: &State, to_call: f64) -> usize {
    match s.street() {
        Street::Preflop => (s.max_bet() > BB) as usize,
        Street::Flop => 2 + (to_call > 0.0) as usize,
        _ => 4 + (to_call > 0.0) as usize,
    }
}
#[inline]
fn bend(p: &[f64; 4], legal: &[bool; 4], th: &[f64; 4], eps: f64) -> [f64; 4] {
    let n = legal.iter().filter(|x| **x).count() as f64;
    let mut q = [0f64; 4];
    let mut z = 0.0;
    for a in 0..4 { if legal[a] { q[a] = ((1.0 - eps) * p[a] + eps / n) * th[a].exp(); z += q[a]; } }
    for x in q.iter_mut() { *x /= z; }
    q
}
fn legal_kinds(s: &State) -> [bool; 4] {
    let l = s.legal_actions();
    [l.fold && !l.check, l.check, l.call.is_some(), l.raise.is_some()]
}
/// A move of player `p` on the bent file.
fn bent_move(s: &State, p: usize, bp: &Bp, th: &[[f64; 4]; 6], eps: f64, r: &mut Rng, o: &mut ActionProbs) -> Action {
    o.clear();
    bp.action_probs_uncounted(&PublicState::new(s), s.hole_cards(p), o);
    let mut k = [0f64; 4];
    for (a, x) in o.as_slice() { k[cat_of(*a) as usize] += x; }
    let legal = legal_kinds(s);
    let owed = (s.max_bet() - s.bets()[p]).min(s.stacks()[p]) as f64;
    let q = bend(&k, &legal, &th[spot(s, owed)], eps);
    let mut u = r.f();
    let mut c = 0;
    for a in 0..4 { if q[a] > 0.0 { c = a; if u < q[a] { break; } u -= q[a]; } }
    match c {
        0 => Action::Fold, 1 => Action::Check, 2 => Action::Call,
        _ => {
            if k[3] > 0.0 {
                let mut u = r.f() * k[3];
                let mut last = Action::Check;
                for (a, x) in o.as_slice() { if let Action::RaiseTo(_) = a { last = *a; if u < *x { break; } u -= x; } }
                last
            } else {
                let cur = s.max_bet() as f64;
                let to = if s.street() == Street::Preflop { if s.max_bet() <= BB { 3.0 * BB as f64 } else { cur * 3.0 } } else if owed <= 0.0 { (0.6 * s.pot() as f64).max(BB as f64) } else { cur * 3.0 };
                raise_to(s, to.round() as u32)
            }
        }
    }
}
/// The hands and the board a play-out is dealt: live opponents from their weights, the rest at random.
fn deal_from(s: &State, hero: usize, live: &[(usize, Vec<f64>)], t: &Tables, r: &mut Rng) -> State {
    let hole = s.hole_cards(hero);
    let board = s.board().to_vec();
    let mut dead = 1u64 << hole[0] | 1 << hole[1];
    for &c in &board { dead |= 1 << c; }
    let mut deal = Deal { hole: [[255; 2]; N], board: [0; 5] };
    let mut used;
    let mut tries = 0;
    'deal: loop {
        used = dead;
        tries += 1;
        for (q, cum) in live {
            let x = r.f() * cum[1325];
            let c = cum.partition_point(|v| *v <= x).min(1325);
            let mut h = t.combos[c];
            let mut m = 1u64 << h[0] | 1 << h[1];
            while (tries > 200 || cum[1325] <= 0.0) && used & m != 0 { h = t.combos[r.below(1326)]; m = 1u64 << h[0] | 1 << h[1]; }
            if used & m != 0 { continue 'deal; }
            used |= m;
            deal.hole[*q] = h;
        }
        break;
    }
    deal.hole[hero] = hole;
    let mut next = || loop { let c = r.below(52) as u8; if used & (1 << c) == 0 { used |= 1 << c; return c; } };
    for p in 0..N { if deal.hole[p][0] == 255 { deal.hole[p] = [next(), next()]; } }
    for k in 0..5 { deal.board[k] = if k < board.len() { board[k] } else { next() }; }
    s.with_deal(deal).unwrap()
}
/// Each act's play-out values on the same dealt hands, everyone on their bent file, the hero on the plain one.
#[allow(clippy::too_many_arguments)]
fn bent_values(s: &State, hero: usize, bp: &Bp, w: &[Option<Vec<f64>>], th: &[Bent], t: &Tables, acts: &[Action], n: usize, seed: u64, eps: f64, out: &mut [Vec<f64>]) {
    let hole = s.hole_cards(hero);
    let mut dead = 1u64 << hole[0] | 1 << hole[1];
    for &c in s.board() { dead |= 1 << c; }
    let mut live = vec![];
    for q in 0..N {
        if q == hero || s.is_folded(q) { continue; }
        let mut acc = 0.0f64;
        live.push((q, t.combos.iter().enumerate().map(|(i, h)| { if dead & (1 << h[0] | 1 << h[1]) == 0 { acc += w[q].as_ref().map_or(1.0, |w| w[i]); } acc }).collect::<Vec<f64>>()));
    }
    let mut o = ActionProbs::new();
    for i in 0..n {
        let dealt = deal_from(s, hero, &live, t, &mut Rng(mix(seed, i as u64)));
        let sd = mix(seed ^ 0xABCD, i as u64);
        for (k, a) in acts.iter().enumerate() {
            let v = if *a == Action::Fold { -(s.committed()[hero] as f64) } else {
                let mut x = dealt.clone();
                x.apply(*a).unwrap();
                let mut j = 0u64;
                let mut lost = false;
                while let Some(p) = x.current_player() {
                    j += 1;
                    let mut r = Rng(mix(sd, j << 8 | p as u64));
                    let a = if p == hero { let u = r.f(); bp_play(bp, &x, x.hole_cards(p), u) } else { bent_move(&x, p, bp, &th[p].th, eps, &mut r, &mut o) };
                    if p == hero && a == Action::Fold { lost = true; break; }
                    x.apply(a).unwrap();
                }
                if lost { -(x.committed()[hero] as f64) } else { x.payouts(&EvalRanker).unwrap()[hero] as f64 }
            };
            out[k].push(v);
        }
    }
}
/// One hand with the bent-file reader in seat 0. `ms` is its memory of the six seats.
#[allow(clippy::too_many_arguments)]
fn play_bent(t: &Tables, bp: &Bp, opp: &Bp, opps: &[Opp; N], ms: &mut Vec<Bent>, h: usize, session: usize, seed: u64, kn: &Knobs, seen: &mut Seen) -> f64 {
    let deal_seed = mix(seed * 7 + 3, h as u64);
    let cfg = Config::new(&[100 * BB; N], BB / 2, BB, 0, h % N).unwrap();
    let mut s = State::from_seed(&cfg, deal_seed);
    let mut wt: Vec<Option<Vec<f64>>> = vec![None; N]; // hands as the bent file reads them
    let mut wb: Vec<Option<Vec<f32>>> = vec![None; N]; // hands as the plain file reads them
    let mut turns = [0u64; N];
    while let Some(p) = s.current_player() {
        let c = ctx(&s, p);
        let k = s.street().index();
        let hh = s.hole_cards(p);
        turns[p] += 1;
        let mut r = Rng(mix(deal_seed ^ 0x5555, (p as u64) << 8 | turns[p]));
        let (u, z) = (r.f(), r.f());
        let a;
        if p == 0 {
            seen.decisions += 1;
            let own = bp_play(bp, &s, hh, u);
            let go = (1..N).filter(|&q| !s.is_folded(q)).all(|q| ms[q].llr >= kn.gate);
            if go {
                seen.exploited += 1;
                let mut acts = hero_actions(&s);
                if !acts.contains(&own) { acts.push(own); }
                acts.retain(|x| *x != Action::Fold || !acts_has_check(&s));
                let sd = mix(deal_seed ^ 0x7777, turns[0]);
                let mut v: Vec<Vec<f64>> = vec![vec![]; acts.len()];
                bent_values(&s, 0, bp, &wt, ms, t, &acts, kn.first, sd, kn.eps, &mut v);
                seen.rollouts += (kn.first * acts.len()) as u64;
                // the best three and our own move go on
                let mean = |x: &Vec<f64>| x.iter().sum::<f64>() / x.len() as f64;
                let mut order: Vec<usize> = (0..acts.len()).collect();
                order.sort_by(|a, b| mean(&v[*b]).partial_cmp(&mean(&v[*a])).unwrap());
                let j = acts.iter().position(|x| *x == own).unwrap();
                let mut keep: Vec<usize> = order.into_iter().take(3).collect();
                if !keep.contains(&j) { keep.push(j); }
                let fin: Vec<Action> = keep.iter().map(|i| acts[*i]).collect();
                let mut w: Vec<Vec<f64>> = keep.iter().map(|i| v[*i].clone()).collect();
                bent_values(&s, 0, bp, &wt, ms, t, &fin, kn.then, mix(sd, 99), kn.eps, &mut w);
                seen.rollouts += (kn.then * fin.len()) as u64;
                let strong = if kn.hedge > 0.0 { against_strong(&s, bp, &wb, t, &fin, 100, mix(sd, 0x57A0)) } else { vec![0.0; fin.len()] };
                let me = fin.iter().position(|x| *x == own).unwrap();
                let mut best = (0.0, me);
                for i in 0..fin.len() {
                    if i == me { continue; }
                    let d: Vec<f64> = w[i].iter().zip(&w[me]).map(|(a, b)| a - b).collect();
                    let n = d.len() as f64;
                    let m = d.iter().sum::<f64>() / n;
                    let se = (d.iter().map(|x| (x - m).powi(2)).sum::<f64>() / (n - 1.0) / n).sqrt();
                    let e = (1.0 - kn.hedge) * (m - kn.margin * se) + kn.hedge * (strong[i] - strong[me]);
                    if e > best.0 { best = (e, i); }
                }
                a = fin[best.1];
            } else { a = own; }
        } else {
            a = match &opps[p] {
                Opp::Style(y) => { let v = if k == 0 { t.pct[t.at(hh)] } else { shaped(raw_strength(hh, s.board()), y.shape) }; play(y, &s, &c, v, u, z) }
                Opp::Bp => bp_play(opp, &s, hh, u),
                Opp::Bait(_, n) if h % session >= *n => bp_play(opp, &s, hh, u),
                Opp::Bait(y, _) => { let v = if k == 0 { t.pct[t.at(hh)] } else { shaped(raw_strength(hh, s.board()), y.shape) }; play(y, &s, &c, v, u, z) }
                Opp::Rec(k) => rec_play(k, &s, &c, hh, t.rec[t.at(hh)], &mut r),
                Opp::Arena(name) => arena::bots::builtin(name).unwrap().player().act(&arena::View::new(&s, p, mix(deal_seed, 900 + p as u64))),
            };
            learn_bent(&s, p, a, bp, t, &mut ms[p], &mut wt[p], &mut wb[p], kn);
        }
        s.apply(a).unwrap();
    }
    let net = s.payouts(&EvalRanker).unwrap()[0] as f64 / BB as f64;
    // a shown hand is evidence too: which reading gave it more weight?
    if s.active_mask().count_ones() >= 2 {
        for p in 1..N {
            if s.is_folded(p) { continue; }
            if let (Some(x), Some(y)) = (&wt[p], &wb[p]) {
                let me = t.at(s.hole_cards(p));
                let (sx, sy): (f64, f64) = (x.iter().sum(), y.iter().map(|v| *v as f64).sum());
                ms[p].llr += (x[me] / sx).max(1e-5).ln() - (y[me] as f64 / sy).max(1e-5).ln();
            }
        }
    }
    net
}
fn acts_has_check(s: &State) -> bool { s.legal_actions().check }
/// What player `p` did, seen by its reader: the evidence first (predicted before learning), then hands, then the weights.
#[allow(clippy::too_many_arguments)]
fn learn_bent(s: &State, p: usize, a: Action, bp: &Bp, t: &Tables, m: &mut Bent, wt: &mut Option<Vec<f64>>, wb: &mut Option<Vec<f32>>, kn: &Knobs) {
    let public = PublicState::new(s);
    let owed = (s.max_bet() - s.bets()[p]).min(s.stacks()[p]) as f64;
    let c = spot(s, owed);
    let legal = legal_kinds(s);
    let x = wt.get_or_insert_with(|| vec![1.0; 1326]);
    let y = wb.get_or_insert_with(|| vec![1.0; 1326]);
    let mut board = 0u64;
    for &c in s.board() { board |= 1 << c; }
    let live: Vec<usize> = (0..1326).filter(|&i| {
        let h = t.combos[i];
        if board & (1 << h[0] | 1 << h[1]) != 0 { x[i] = 0.0; y[i] = 0.0; }
        x[i] != 0.0 || y[i] != 0.0
    }).collect();
    let hands: Vec<[Card; 2]> = live.iter().map(|&i| t.combos[i]).collect();
    let mut one = vec![0f64; hands.len()];
    let mut pr = vec![[0f64; 4]; hands.len()];
    for (k, act) in [(0, Action::Fold), (1, Action::Check), (2, Action::Call)] {
        if !legal[k] { continue; }
        bp.action_prob_for_range(&public, act, &hands, &mut one);
        for (z, v) in pr.iter_mut().zip(&one) { z[k] = *v; }
    }
    if legal[3] { for z in pr.iter_mut() { z[3] = (1.0 - z[0] - z[1] - z[2]).max(0.0); } }
    let o = cat_of(a) as usize;
    let (mut sx, mut sy, mut qo, mut po) = (0.0, 0.0, 0.0, 0.0);
    let mut avg = [0f64; 4]; // the bent file's chance of each kind before the action
    let mut after = [0f64; 4]; // and among the hands that explain it
    for (j, &i) in live.iter().enumerate() {
        let q = bend(&pr[j], &legal, &m.th[c], kn.eps);
        let f = pr[j][o].max(0.002);
        sx += x[i];
        sy += y[i] as f64;
        qo += x[i] * q[o];
        po += y[i] as f64 * f;
        for k in 0..4 { avg[k] += x[i] * q[k]; after[k] += x[i] * q[o] * q[k]; }
        x[i] *= q[o];
        y[i] *= f as f32;
    }
    m.llr += (qo / sx).max(1e-6).ln() - (po / sy).max(1e-6).ln();
    m.seen += 1;
    // one step of the online fit: the gradient of the log chance of what we saw, with a pull to 0
    for k in 0..4 {
        if !legal[k] { continue; }
        let mean = avg[k] / sx;
        m.h[c][k] += (mean * (1.0 - mean)).max(0.02);
        let g = (k == o) as usize as f64 - after[k] / qo;
        m.th[c][k] = (m.th[c][k] + g / (kn.prior + m.h[c][k])).clamp(-6.0, 6.0);
    }
}

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let get = |k: &str, d: &str| -> String {
        args.iter().position(|a| a == k).and_then(|i| args.get(i + 1).cloned()).unwrap_or(d.to_string())
    };
    let t = Tables::new();
    let seats = get("--seats", "station,station,station,station,station");
    let hands: usize = get("--hands", "1000").parse().unwrap();
    let session: usize = get("--session", "300").parse().unwrap();
    let seed: u64 = get("--seed", "1").parse().unwrap();
    let samples: usize = get("--samples", "24").parse().unwrap();
    let libn: usize = get("--lib", "0").parse().unwrap();
    let librn: usize = get("--libr", "0").parse().unwrap();
    let libg: usize = get("--libg", "300").parse().unwrap();
    let secs: f64 = get("--secs", "50").parse().unwrap();
    let k10 = get("--tables", "");
    let rules = blueprint::ReadRules::parse("never-all-in+near-all-in").unwrap();
    let load = |f: &str| -> Bp { TableBlueprint::open(Path::new(f), Some(Path::new(&k10)), blueprint::Load::Map).unwrap().with_read_rules(rules) };
    let bp = load(&get("--bp", ""));
    let opp = load(&get("--opp", &get("--bp", "")));
    if get("--shares", "no") == "yes" {
        let hands: usize = get("--hands", "20000").parse().unwrap();
        let show = |name: &str, n: &[[f64; 4]; 3]| {
            let p: f64 = n[0].iter().sum(); let q: f64 = n[1].iter().sum(); let f: f64 = n[2].iter().sum();
            println!("{name:10} preflop raise/call/fold {:3.0}/{:3.0}/{:3.0}%   checked to: bets {:3.0}%   facing a bet: fold/call/raise {:3.0}/{:3.0}/{:4.1}%", 100.0 * n[0][3] / p, 100.0 * n[0][2] / p, 100.0 * n[0][0] / p, 100.0 * n[1][3] / q, 100.0 * n[2][0] / f, 100.0 * n[2][2] / f, 100.0 * n[2][3] / f);
        };
        let table = |ks: [Option<Kind>; N], sd: u64| { let mut n = [[[0.0; 4]; 3]; N]; for h in 0..hands { tally(&t, &bp, &ks, h, sd, &mut n); } let mut x = [[0.0; 4]; 3]; for p in 0..N { for w in 0..3 { for i in 0..4 { x[w][i] += n[p][w][i]; } } } x };
        println!("{:10} preflop raise/call/fold  14/ 14/ 69%   checked to: bets  36%   facing a bet: fold/call/raise  53/ 37/ 10%  (218,797 real hands, 2009, all table sizes)", "HandHQ");
        for (name, y) in [("station", STATION), ("nit", NIT), ("tag", TAG), ("lag", LAG), ("maniac", MANIAC), ("fish247", FISH)] { show(name, &table([Some(Kind::S(y)); N], 1)); }
        show("mixed", &table([Some(Kind::S(TAG)), Some(Kind::S(STATION)), Some(Kind::S(NIT)), Some(Kind::S(TAG)), Some(Kind::S(LAG)), Some(Kind::S(MANIAC))], 1));
        show("recs", &table([Some(Kind::R(RECS[0])); N], 1));
        show("recmix", &table([Some(Kind::R(RECS[0])), Some(Kind::R(RECS[1])), Some(Kind::R(RECS[0])), Some(Kind::R(RECS[1])), Some(Kind::R(RECS[0])), Some(Kind::R(RECS[1]))], 1));
        show("hq average", &table([Some(Kind::R(HQA)); N], 1));
        show("hq five", &table([Some(Kind::R(HQ[0])), Some(Kind::R(HQ[1])), Some(Kind::R(HQ[2])), Some(Kind::R(HQ[3])), Some(Kind::R(HQ[4])), None], 1));
        show("blueprint", &table([None; N], 1));
        // every type of the general library at a table of six of its own kind, and the spread over types
        for (name, gen) in [("general", true), ("simulator", false)] {
            let mut lr = Rng(mix(5, 777_001));
            let mut v: Vec<[f64; 7]> = vec![];
            let mut all = [[0.0; 4]; 3];
            for j in 0..300u64 {
                let y = if gen { Kind::G(random_gen(&mut lr)) } else { Kind::S(random_style(&mut lr, false)) };
                let mut n = [[[0.0; 4]; 3]; N];
                for h in 0..(hands / 40) { tally(&t, &bp, &[Some(y); N], h, 100 + j, &mut n); }
                let mut x = [[0.0; 4]; 3];
                for p in 0..N { for w in 0..3 { for i in 0..4 { x[w][i] += n[p][w][i]; all[w][i] += n[p][w][i]; } } }
                let (p, q, f): (f64, f64, f64) = (x[0].iter().sum(), x[1].iter().sum(), x[2].iter().sum::<f64>().max(1.0));
                v.push([x[0][3] / p, x[0][2] / p, x[0][0] / p, x[1][3] / q, x[2][0] / f, x[2][2] / f, x[2][3] / f]);
            }
            show(name, &all);
            let q = |c: usize, z: f64| { let mut w: Vec<f64> = v.iter().map(|r| r[c]).collect(); w.sort_by(|a, b| a.partial_cmp(b).unwrap()); 100.0 * w[((w.len() - 1) as f64 * z) as usize] };
            println!("           over 300 random types, 5% to 95%: preflop raise {:.0} to {:.0}, call {:.0} to {:.0}, fold {:.0} to {:.0}; bets when checked to {:.0} to {:.0}; facing a bet fold {:.0} to {:.0}, call {:.0} to {:.0}, raise {:.1} to {:.1} (max {:.1})", q(0, 0.05), q(0, 0.95), q(1, 0.05), q(1, 0.95), q(2, 0.05), q(2, 0.95), q(3, 0.05), q(3, 0.95), q(4, 0.05), q(4, 0.95), q(5, 0.05), q(5, 0.95), q(6, 0.05), q(6, 0.95), q(6, 1.0));
            let near = v.iter().filter(|r| (r[4] - 0.53).abs() < 0.08 && (r[6] - 0.105).abs() < 0.03).count();
            println!("           types within 8 points of the real fold share and 3 of the real raise share when facing a bet: {near} of 300");
        }
        return;
    }
    if get("--fit", "no") == "yes" {
        // Hand-category players whose shares match the 218,797 real hands: one average type, and a mixed five.
        const REAL: [f64; 7] = [0.142, 0.139, 0.685, 0.361, 0.530, 0.365, 0.105];
        const TOL: [f64; 7] = [0.015, 0.015, 0.02, 0.03, 0.04, 0.04, 0.015];
        let sh = |x: &[[f64; 4]; 3]| -> [f64; 7] { let (p, q, f): (f64, f64, f64) = (x[0].iter().sum(), x[1].iter().sum::<f64>().max(1.0), x[2].iter().sum::<f64>().max(1.0)); [x[0][3] / p, x[0][2] / p, x[0][0] / p, x[1][3] / q, x[2][0] / f, x[2][2] / f, x[2][3] / f] };
        let off = |v: &[f64; 7]| -> f64 { (0..7).map(|i| ((v[i] - REAL[i]) / TOL[i]).powi(2)).sum() };
        let table = |ks: [Option<Kind>; N], sd: u64, hands: usize| { let mut n = [[[0.0; 4]; 3]; N]; for h in 0..hands { tally(&t, &bp, &ks, h, sd, &mut n); } n };
        let add = |n: &[[[f64; 4]; 3]; N]| { let mut x = [[0.0; 4]; 3]; for p in 0..N { for w in 0..3 { for i in 0..4 { x[w][i] += n[p][w][i]; } } } x };
        let mut r = Rng(mix(9, 31));
        let u = |r: &mut Rng, a: f64, b: f64| a + (b - a) * r.f();
        let mut c: Vec<(f64, Rec, [[f64; 4]; 3])> = vec![];
        let tries: usize = get("--tries", "1500").parse().unwrap();
        for j in 0..tries {
            let k = Rec { limp: u(&mut r, 0.05, 0.60), raise_: u(&mut r, 0.05, 0.35), call_raise: u(&mut r, 0.04, 0.35), three: u(&mut r, 0.005, 0.10), pair_calls: r.f() < 0.5, small: u(&mut r, 0.3, 0.8), big: u(&mut r, 0.5, 1.1), bluff: u(&mut r, 0.0, 1.0), raise_big: u(&mut r, 0.1, 1.0) };
            let x = add(&table([Some(Kind::R(k)); N], 1000 + j as u64, 300));
            c.push((off(&sh(&x)), k, x));
        }
        c.sort_by(|a, b| a.0.partial_cmp(&b.0).unwrap());
        let mut top: Vec<(f64, Rec, [f64; 7])> = c.iter().take(12).map(|(_, k, _)| { let v = sh(&add(&table([Some(Kind::R(*k)); N], 7, 4000))); (off(&v), *k, v) }).collect();
        top.sort_by(|a, b| a.0.partial_cmp(&b.0).unwrap());
        let pr = |v: &[f64; 7]| v.iter().map(|x| format!("{:.1}", 100.0 * x)).collect::<Vec<_>>().join(" ");
        println!("real      {}", pr(&REAL));
        for (o, k, v) in top.iter().take(3) { println!("average   {}  off {o:.1}  {k:?}", pr(v)); }
        // five unlike players whose pooled shares match
        let mut best = (f64::MAX, [0usize; 5]);
        for _ in 0..400_000 {
            let id: [usize; 5] = std::array::from_fn(|_| r.below(c.len()));
            let mut x = [[0.0; 4]; 3];
            let mut vp = [0.0; 5];
            for (a, &i) in id.iter().enumerate() { for w in 0..3 { for q in 0..4 { x[w][q] += c[i].2[w][q]; } } let p: f64 = c[i].2[0].iter().sum(); vp[a] = (c[i].2[0][2] + c[i].2[0][3]) / p; }
            let m = vp.iter().sum::<f64>() / 5.0;
            let sd = (vp.iter().map(|z| (z - m).powi(2)).sum::<f64>() / 5.0).sqrt();
            if sd < 0.10 { continue; }
            let o = off(&sh(&x));
            if o < best.0 { best = (o, id); }
        }
        let ks: Vec<Rec> = best.1.iter().map(|&i| c[i].1).collect();
        let six: [Option<Kind>; N] = std::array::from_fn(|p| Some(Kind::R(ks[p % 5])));
        let n = table(six, 11, 6000);
        println!("five mixed, pooled {}  off {:.1}", pr(&sh(&add(&n))), off(&sh(&add(&n))));
        for p in 0..5 { println!("  seat {p}  {}  {:?}", pr(&sh(&n[p])), ks[p]); }
        return;
    }
    if get("--bent", "no") == "yes" {
        // The bent-file reader against the file alone on the same deals, table by table.
        let threads: usize = get("--threads", "4").parse().unwrap();
        let f = |k: &str, d: &str| -> f64 { get(k, d).parse().unwrap() };
        let kn = Knobs { eps: f("--eps", "0.05"), prior: f("--prior", "1"), gate: f("--gate", "3"), hedge: f("--hedge", "0.3"), margin: f("--margin", "1"), first: f("--first", "60") as usize, then: f("--then", "140") as usize, own: true };
        let r = |k: Rec| Opp::Rec(k);
        let all: Vec<(&str, [Opp; 5])> = vec![
            ("real-average", [r(HQA); 5]), ("real-five", [r(HQ[0]), r(HQ[1]), r(HQ[2]), r(HQ[3]), r(HQ[4])]),
            ("mixed", [Opp::Style(STATION), Opp::Style(NIT), Opp::Style(TAG), Opp::Style(LAG), Opp::Style(MANIAC)]),
            ("stations", [Opp::Style(STATION); 5]), ("sensible-tag", [Opp::Arena("tag"); 5]), ("copies", [Opp::Bp; 5]),
            ("nits", [Opp::Style(NIT); 5]), ("tags", [Opp::Style(TAG); 5]), ("lags", [Opp::Style(LAG); 5]), ("maniacs", [Opp::Style(MANIAC); 5]), ("fish247", [Opp::Style(FISH); 5]),
            ("recs", [r(RECS[0]); 5]), ("recmix", [r(RECS[0]), r(RECS[1]), r(RECS[0]), r(RECS[1]), r(RECS[0])]),
        ];
        for name in get("--only", "real-average,real-five,recs,mixed,stations,sensible-tag,copies").split(',') {
            let i = all.iter().position(|x| x.0 == name).unwrap();
            let mut opps = [Opp::Bp; N];
            for p in 1..N { opps[p] = all[i].1[p - 1]; }
            let sd = seed + i as u64;
            let start = std::time::Instant::now();
            let next = std::sync::atomic::AtomicUsize::new(0);
            let (t, bp, opp, opps, kn, next) = (&t, &bp, &opp, &opps, &kn, &next);
            // each thread takes whole sessions, so memory never crosses threads
            let res: Vec<(Vec<(f64, f64)>, Seen, Vec<Bent>)> = std::thread::scope(|sc| {
                let hs: Vec<_> = (0..threads).map(|_| sc.spawn(move || {
                    let mut rows = vec![];
                    let mut z = Seen { exploited: 0, decisions: 0, rollouts: 0 };
                    let mut z0 = Seen { exploited: 0, decisions: 0, rollouts: 0 };
                    let mut m0 = Model { logp: vec![vec![0.0; 1]; N], logb: vec![0.0; N], lib: vec![Kind::S(TAG)], prior_b: 0.5, tau: 0.95, session, keep: 1.0, topm: 6, gate: true, hedge: 0.0 };
                    let mut last = vec![];
                    while start.elapsed().as_secs_f64() < secs {
                        let q = next.fetch_add(1, std::sync::atomic::Ordering::SeqCst);
                        if q * session >= hands { break; }
                        let mut ms = vec![Bent { th: [[0.0; 4]; 6], h: [[0.0; 4]; 6], llr: 0.0, seen: 0 }; N];
                        for h in q * session..(q + 1) * session {
                            if start.elapsed().as_secs_f64() >= secs { break; }
                            let x = play_hand(t, bp, opp, opps, 0, &mut m0, h, sd, 1, &mut z0, false);
                            let y = play_bent(t, bp, opp, opps, &mut ms, h, session, sd, kn, &mut z);
                            rows.push((x, y));
                        }
                        last = ms;
                    }
                    (rows, z, last)
                })).collect();
                hs.into_iter().map(|h| h.join().unwrap()).collect()
            });
            let rows: Vec<(f64, f64)> = res.iter().flat_map(|x| x.0.clone()).collect();
            let st = |v: Vec<f64>| { let n = v.len() as f64; let m = v.iter().sum::<f64>() / n; (100.0 * m, 100.0 * (v.iter().map(|x| (x - m) * (x - m)).sum::<f64>() / (n - 1.0) / n).sqrt()) };
            let (a, b, d) = (st(rows.iter().map(|x| x.0).collect()), st(rows.iter().map(|x| x.1).collect()), st(rows.iter().map(|x| x.1 - x.0).collect()));
            let (e, k): (usize, usize) = (res.iter().map(|x| x.1.exploited).sum(), res.iter().map(|x| x.1.decisions).sum());
            println!("{{\"table\": \"{name}\", \"reader\": \"bent\", \"gate\": {}, \"hedge\": {}, \"margin\": {}, \"seed\": {sd}, \"hands\": {}, \"base\": [{:.2}, {:.2}], \"with\": [{:.2}, {:.2}], \"gain\": [{:.2}, {:.2}], \"on\": {:.4}, \"decisions\": {k}, \"seconds\": {:.0}}}", kn.gate, kn.hedge, kn.margin, rows.len(), a.0, a.1, b.0, b.1, d.0, d.1, e as f64 / k.max(1) as f64, start.elapsed().as_secs_f64());
            if get("--show", "no") == "yes" {
                for p in 1..N { let m = &res[0].2[p]; eprintln!("  seat {p} llr {:+.1} over {} actions; weights {}", m.llr, m.seen, (0..6).map(|c| format!("[{}]", m.th[c].iter().map(|x| format!("{x:+.1}")).collect::<Vec<_>>().join(" "))).collect::<Vec<_>>().join(" ")); }
            }
        }
        return;
    }
    if get("--multi", "no") == "yes" {
        let mut opps = [Opp::Bp; N];
        for (p, n) in seats.split(',').enumerate() {
            opps[p + 1] = match n {
                "station" => Opp::Style(STATION), "nit" => Opp::Style(NIT), "tag" => Opp::Style(TAG), "lag" => Opp::Style(LAG), "maniac" => Opp::Style(MANIAC), "fish247" => Opp::Style(FISH),
                "bp" => Opp::Bp, "hqa" => Opp::Rec(HQA), "sensible" => Opp::Arena("tag"),
                x if x.starts_with("hq") => Opp::Rec(HQ[x[2..].parse::<usize>().unwrap()]),
                x if x.starts_with("rec") => Opp::Rec(RECS[x[3..].parse::<usize>().unwrap()]),
                x => panic!("{x}"),
            };
        }
        let mut lr = Rng(mix(seed, 777_001));
        let lib: Vec<Kind> = (0..libg).map(|_| Kind::G(random_gen(&mut lr))).collect();
        let hedge: f64 = get("--hedge", "0.3").parse().unwrap();
        let mut ms: Vec<Model> = (0..3).map(|_| Model { logp: vec![vec![0.0; lib.len()]; N], logb: vec![0.0; N], lib: lib.clone(), prior_b: 0.5, tau: 0.95, session, keep: 1.0, topm: 6, gate: true, hedge }).collect();
        return multi(&t, &bp, &opps, &mut ms, seed, samples);
    }
    if get("--pair", "no") == "yes" {
        // Two strategy files, --bp and --opp, each in one seat on the same deals and random numbers, at tables neither
        // was trained on (hand-category players; hq* are matched to the shares of 218,797 real hands) and at the simulator's.
        let threads: usize = get("--threads", "4").parse().unwrap();
        let r = |k: Rec| Opp::Rec(k);
        let all: Vec<(&str, [Opp; 5])> = vec![
            ("real-average", [r(HQA); 5]), ("real-five", [r(HQ[0]), r(HQ[1]), r(HQ[2]), r(HQ[3]), r(HQ[4])]),
            ("recs", [r(RECS[0]); 5]), ("recmix", [r(RECS[0]), r(RECS[1]), r(RECS[0]), r(RECS[1]), r(RECS[0])]),
            ("stations", [Opp::Style(STATION); 5]), ("mixed", [Opp::Style(STATION), Opp::Style(NIT), Opp::Style(TAG), Opp::Style(LAG), Opp::Style(MANIAC)]),
        ];
        for (name, o) in all {
            let mut opps = [Opp::Bp; N];
            for p in 1..N { opps[p] = o[p - 1]; }
            let (t, bp, opp, opps) = (&t, &bp, &opp, &opps);
            let rows: Vec<(f64, f64)> = std::thread::scope(|sc| {
                let hs: Vec<_> = (0..threads).map(|w| sc.spawn(move || {
                    let mut m = Model { logp: vec![vec![0.0; 1]; N], logb: vec![0.0; N], lib: vec![Kind::S(TAG)], prior_b: 0.5, tau: 0.95, session: 300, keep: 1.0, topm: 6, gate: true, hedge: 0.0 };
                    let mut z = Seen { exploited: 0, decisions: 0, rollouts: 0 };
                    (w..hands).step_by(threads).map(|h| (play_hand(t, bp, opp, opps, 0, &mut m, h, seed, 1, &mut z, false), play_hand(t, opp, bp, opps, 0, &mut m, h, seed, 1, &mut z, false))).collect::<Vec<_>>()
                })).collect();
                hs.into_iter().flat_map(|h| h.join().unwrap()).collect()
            });
            let st = |v: Vec<f64>| { let n = v.len() as f64; let m = v.iter().sum::<f64>() / n; (100.0 * m, 100.0 * (v.iter().map(|x| (x - m) * (x - m)).sum::<f64>() / (n - 1.0) / n).sqrt()) };
            let (a, b, d) = (st(rows.iter().map(|x| x.0).collect()), st(rows.iter().map(|x| x.1).collect()), st(rows.iter().map(|x| x.0 - x.1).collect()));
            println!("{{\"table\": \"{name}\", \"hands\": {}, \"first\": [{:.2}, {:.2}], \"second\": [{:.2}, {:.2}], \"first_minus_second\": [{:.2}, {:.2}]}}", rows.len(), a.0, a.1, b.0, b.1, d.0, d.1);
        }
        return;
    }
    if get("--suite", "no") == "yes" {
        // The add-on against the base file alone, on the same deals: every table with each safety weight, one thread a task.
        let threads: usize = get("--threads", "4").parse().unwrap();
        let r = |k: Rec| Opp::Rec(k);
        let all: Vec<(&str, [Opp; 5])> = vec![
            ("real-average", [r(HQA); 5]), ("real-five", [r(HQ[0]), r(HQ[1]), r(HQ[2]), r(HQ[3]), r(HQ[4])]),
            ("mixed", [Opp::Style(STATION), Opp::Style(NIT), Opp::Style(TAG), Opp::Style(LAG), Opp::Style(MANIAC)]),
            ("stations", [Opp::Style(STATION); 5]), ("sensible-tag", [Opp::Arena("tag"); 5]), ("copies", [Opp::Bp; 5]),
            ("nits", [Opp::Style(NIT); 5]), ("tags", [Opp::Style(TAG); 5]), ("lags", [Opp::Style(LAG); 5]), ("maniacs", [Opp::Style(MANIAC); 5]), ("fish247", [Opp::Style(FISH); 5]),
            ("recs", [r(RECS[0]); 5]), ("recmix", [r(RECS[0]), r(RECS[1]), r(RECS[0]), r(RECS[1]), r(RECS[0])]),
        ];
        let want = get("--only", "real-average,real-five,mixed,stations,sensible-tag,copies");
        let hedges: Vec<f64> = get("--hedges", "0,0.3").split(',').map(|x| x.parse().unwrap()).collect();
        let mut tasks: Vec<(usize, f64)> = vec![];
        for n in want.split(',') { let i = all.iter().position(|x| x.0 == n).unwrap(); for h in &hedges { tasks.push((i, *h)); } }
        let mut lr = Rng(mix(seed, 777_001));
        let lib: Vec<Kind> = (0..libg).map(|_| Kind::G(random_gen(&mut lr))).collect();
        let next = std::sync::atomic::AtomicUsize::new(0);
        let (t, bp, opp, all, tasks, lib, next) = (&t, &bp, &opp, &all, &tasks, &lib, &next);
        std::thread::scope(|sc| for _ in 0..threads { sc.spawn(move || loop {
            let k = next.fetch_add(1, std::sync::atomic::Ordering::SeqCst);
            if k >= tasks.len() { return; }
            let (i, hedge) = tasks[k];
            let mut opps = [Opp::Bp; N];
            for p in 1..N { opps[p] = all[i].1[p - 1]; }
            let mut m = Model { logp: vec![vec![0.0; lib.len()]; N], logb: vec![0.0; N], lib: lib.clone(), prior_b: 0.5, tau: 0.95, session, keep: 1.0, topm: 6, gate: true, hedge };
            let (mut z0, mut z1) = (Seen { exploited: 0, decisions: 0, rollouts: 0 }, Seen { exploited: 0, decisions: 0, rollouts: 0 });
            let start = std::time::Instant::now();
            let sd = seed + i as u64; // the same deals for every safety weight
            let mut rows: Vec<(f64, f64)> = vec![];
            let mut h = 0;
            while start.elapsed().as_secs_f64() < secs && h < hands {
                if h % session == 0 { m.logp.iter_mut().for_each(|l| l.iter_mut().for_each(|x| *x = 0.0)); m.logb.iter_mut().for_each(|x| *x = 0.0); }
                let x = play_hand(t, bp, opp, &opps, 0, &mut m, h, sd, samples, &mut z0, false);
                let y = play_hand(t, bp, opp, &opps, 1, &mut m, h, sd, samples, &mut z1, true);
                rows.push((x, y));
                h += 1;
            }
            let st = |v: Vec<f64>| { let n = v.len() as f64; let m = v.iter().sum::<f64>() / n; (100.0 * m, 100.0 * (v.iter().map(|x| (x - m) * (x - m)).sum::<f64>() / (n - 1.0) / n).sqrt()) };
            let (a, b, d) = (st(rows.iter().map(|x| x.0).collect()), st(rows.iter().map(|x| x.1).collect()), st(rows.iter().map(|x| x.1 - x.0).collect()));
            println!("{{\"table\": \"{}\", \"hedge\": {hedge}, \"seed\": {sd}, \"hands\": {}, \"base\": [{:.2}, {:.2}], \"with_addon\": [{:.2}, {:.2}], \"gain\": [{:.2}, {:.2}], \"on\": {:.4}, \"decisions\": {}, \"seconds\": {:.0}}}", all[i].0, rows.len(), a.0, a.1, b.0, b.1, d.0, d.1, z1.exploited as f64 / z1.decisions.max(1) as f64, z1.decisions, start.elapsed().as_secs_f64());
        }); });
        return;
    }
    let mut lib = vec![];
    let mut lr = Rng(mix(seed, 777_001));
    for _ in 0..libn {
        lib.push(Kind::S(random_style(&mut lr, false)));
    }
    for _ in 0..librn { lib.push(Kind::R(random_rec(&mut lr))); }
    for _ in 0..libg { lib.push(Kind::G(random_gen(&mut lr))); }
    let libn = lib.len();
    let mut m = Model {
        logp: vec![vec![0.0; libn]; N],
        logb: vec![0.0; N],
        lib,
        prior_b: get("--prior", "0.5").parse().unwrap(),
        tau: get("--tau", "0.95").parse().unwrap(),
        session,
        keep: get("--keep", "1").parse().unwrap(),
        topm: 6,
        gate: get("--gate", "on") == "on",
        hedge: get("--hedge", "0").parse().unwrap(),
    };
    let start = std::time::Instant::now();
    let (mut a, mut b) = (vec![], vec![]);
    let mut place = vec![];
    let mut s0 = Seen { exploited: 0, decisions: 0, rollouts: 0 };
    let mut s1 = Seen { exploited: 0, decisions: 0, rollouts: 0 };
    let names: Vec<&str> = seats.split(',').collect();
    assert_eq!(names.len(), 5);
    let mut opps = [Opp::Bp; N];
    let mut differ = 0;
    for h in 0..hands {
        if start.elapsed().as_secs_f64() > secs {
            break;
        }
        if h % session == 0 {
            let mut sr = Rng(mix(seed * 1000 + 50_000, (h / session) as u64));
            for p in 1..N {
                opps[p] = match names[p - 1] {
                    "station" => Opp::Style(STATION),
                    "nit" => Opp::Style(NIT),
                    "tag" => Opp::Style(TAG),
                    "lag" => Opp::Style(LAG),
                    "maniac" => Opp::Style(MANIAC),
                    "fish247" => Opp::Style(FISH),
                    "own" => Opp::Style(random_style(&mut sr, false)),
                    "ownx" => Opp::Style(random_style(&mut sr, true)),
                    "bp" => Opp::Bp,
                    "bait" => Opp::Bait(STATION, 150),
                    "baitlag" => Opp::Bait(LAG, 150),
                    "rec0" => Opp::Rec(RECS[0]),
                    "rec1" => Opp::Rec(RECS[1]),
                    "ownr" => Opp::Rec(random_rec(&mut sr)),
                    "hqa" => Opp::Rec(HQA),
                    "hq0" => Opp::Rec(HQ[0]), "hq1" => Opp::Rec(HQ[1]), "hq2" => Opp::Rec(HQ[2]), "hq3" => Opp::Rec(HQ[3]), "hq4" => Opp::Rec(HQ[4]),
                    "atag" => Opp::Arena("tag"),
                    "amixed" => Opp::Arena("mixed"),
                    "arandom" => Opp::Arena("random"),
                    "acall" => Opp::Arena("call"),
                    x => panic!("seat {x}: tuning styles, own random styles or a lab blueprint only"),
                };
            }
            m.logp.iter_mut().for_each(|l| l.iter_mut().for_each(|x| *x = 0.0));
            m.logb.iter_mut().for_each(|x| *x = 0.0);
        }
        let x = play_hand(&t, &bp, &opp, &opps, 0, &mut m, h, seed, samples, &mut s0, false);
        let y = play_hand(&t, &bp, &opp, &opps, 1, &mut m, h, seed, samples, &mut s1, true);
        differ += (x != y) as usize;
        a.push(x);
        b.push(y);
        place.push(h % session);
    }
    let stat = |v: &[f64]| {
        let n = v.len() as f64;
        let mean = v.iter().sum::<f64>() / n;
        let sd = (v.iter().map(|x| (x - mean).powi(2)).sum::<f64>() / (n - 1.0)).sqrt();
        (100.0 * mean, 100.0 * sd / n.sqrt())
    };
    let d: Vec<f64> = a.iter().zip(&b).map(|(x, y)| y - x).collect();
    let (x, y, z) = (stat(&a), stat(&b), stat(&d));
    println!(
        "{seats}: {} hands; blueprint {:+.1} ± {:.1}; exploiter {:+.1} ± {:.1}; difference {:+.1} ± {:.1} bb/100; exploited {:.0}% of {} decisions; hands differing {:.1}%; {:.0} s",
        a.len(), x.0, x.1, y.0, y.1, z.0, z.1, 100.0 * s1.exploited as f64 / s1.decisions as f64, s1.decisions, 100.0 * differ as f64 / a.len() as f64, start.elapsed().as_secs_f64()
    );
    let mut line = String::from("   exploiter by hands into the session:");
    for q in 0..6 {
        let v: Vec<f64> = b.iter().zip(&place).filter(|(_, &p)| p * 6 / session == q).map(|(x, _)| *x).collect();
        if v.len() > 1 {
            let s = stat(&v);
            line += &format!(" [{}..] {:+.0}±{:.0}", q * session / 6, s.0, s.1);
        }
    }
    println!("{line}");
    let mut line = String::from("   difference by hands into the session:");
    for q in 0..6 {
        let v: Vec<f64> = d.iter().zip(&place).filter(|(_, &p)| p * 6 / session == q).map(|(x, _)| *x).collect();
        if v.len() > 1 {
            let s = stat(&v);
            line += &format!(" [{}..] {:+.0}±{:.0}", q * session / 6, s.0, s.1);
        }
    }
    println!("{line}");
}
