//! AUDIT (scratch, never merged): simple bots as sampled opponents in training.
//!
//! The bots are those of tools/simulate.py (`bot_decide`), with styles drawn at random from
//! broad ranges, read onto the abstract menu the way play reads them (never-all-in, near-all-in).
//! Settings come from the environment, so specs and files are unchanged:
//!   POP_RHO   share of traversals whose other seats are all bots (0 = off)
//!   POP_SAME  share of those tables where every bot has the same style (default 0.5)
//!   POP_KIND  "wild" (random styles) or "NAME" of one tuning style (an oracle arm)
//!             or "hqa", "hq0".."hq4", "rec0", "rec1": hand-category players (hq*: matched to real hands)
//!   POP_SEED  seed of the random styles
//!   POP_SEAT  1: each other seat is a bot with probability POP_RHO on its own (0: the whole table)
use std::sync::OnceLock;

use cfr::Rng;
use nlhe::{Action as Play, Card};

use crate::mapping::pseudo_harmonic;
use crate::ranker::to_eval;

const BB: f64 = 100.0;

#[derive(Clone, Copy, Debug, Default, PartialEq, Eq)]
pub struct Spot {
    pub current: u16,
    pub bet: u16,
    pub stack: u16,
    pub pot: u16,
    /// the situation as the learned players see it, and the players who limped
    pub cell: u16,
    pub limps: u8,
}

#[derive(Clone, Copy, Debug)]
pub struct Style {
    pub vpip: f64,
    pub pfr: f64,
    pub three: f64,
    pub bet_s: f64,
    pub call_s: f64,
    pub bluff: f64,
    pub aggr: f64,
    pub station: bool,
    pub size: (f64, f64),
    pub rec: Option<Rec>,
}

/// A player who acts on the kind of hand (nothing, weak pair, top pair, two pair or better), not on a score.
#[derive(Clone, Copy, Debug)]
pub struct Rec {
    pub limp: f64,
    pub raise_: f64,
    pub call_raise: f64,
    pub three: f64,
    pub pair_calls: bool,
    pub small: f64,
    pub big: f64,
    pub bluff: f64,
    pub raise_big: f64,
}
const RECS: [(&str, Rec); 8] = [
    ("hqa", Rec { limp: 0.3504, raise_: 0.1860, call_raise: 0.0417, three: 0.0971, pair_calls: false, small: 0.7627, big: 0.9062, bluff: 0.3972, raise_big: 0.4942 }),
    ("hq0", Rec { limp: 0.0860, raise_: 0.3429, call_raise: 0.0479, three: 0.0452, pair_calls: true, small: 0.6056, big: 0.5666, bluff: 0.8715, raise_big: 0.7502 }),
    ("hq1", Rec { limp: 0.5380, raise_: 0.3329, call_raise: 0.1146, three: 0.0424, pair_calls: false, small: 0.6661, big: 0.6535, bluff: 0.1869, raise_big: 0.9003 }),
    ("hq2", Rec { limp: 0.1032, raise_: 0.1838, call_raise: 0.2727, three: 0.0693, pair_calls: false, small: 0.3115, big: 0.7722, bluff: 0.4720, raise_big: 0.2387 }),
    ("hq3", Rec { limp: 0.5502, raise_: 0.1722, call_raise: 0.2595, three: 0.0778, pair_calls: false, small: 0.7135, big: 0.6616, bluff: 0.5298, raise_big: 0.6333 }),
    ("hq4", Rec { limp: 0.1025, raise_: 0.1119, call_raise: 0.0946, three: 0.0757, pair_calls: true, small: 0.3944, big: 0.7250, bluff: 0.8884, raise_big: 0.5268 }),
    ("rec0", Rec { limp: 0.55, raise_: 0.05, call_raise: 0.33, three: 0.015, pair_calls: true, small: 0.35, big: 0.9, bluff: 0.15, raise_big: 0.35 }),
    ("rec1", Rec { limp: 0.33, raise_: 0.14, call_raise: 0.20, three: 0.04, pair_calls: false, small: 0.5, big: 1.0, bluff: 0.30, raise_big: 0.6 }),
];
fn points(a: Card, b: Card) -> f64 {
    let (x, y) = ((a / 4 + 2).max(b / 4 + 2) as f64, (a / 4 + 2).min(b / 4 + 2) as f64);
    let mut p = x + y * 0.8;
    if x == y { p += 12.0 }
    if a % 4 == b % 4 { p += 2.5 }
    if x != y && x - y <= 2.0 { p += 1.5 }
    p
}
fn rec_percentiles() -> Vec<f64> {
    let mut all = Vec::new();
    for a in 0..52u8 { for b in 0..a { all.push(points(a, b)); } }
    assert_eq!(all.len(), 1326);
    let mut out = vec![1.0; 52 * 52];
    for a in 0..52u8 { for b in 0..52u8 { if a != b {
        let p = points(a, b);
        out[a as usize * 52 + b as usize] = all.iter().filter(|q| **q >= p - 1e-9).count() as f64 / 1326.0;
    } } }
    out
}
/// 3 two pair or better, 2 top pair or a pair over the board, 1 another pair, 0 nothing.
fn made(hole: [Card; 2], board: &[Card]) -> u8 {
    let mut h = eval::Hand::new();
    for &c in hole.iter().chain(board) { h = h.add(to_eval(c)); }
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

pub struct Pop {
    pub rho: f64,
    pub same: f64,
    pub seat: bool,
    pub styles: Vec<Style>,
    pct: Vec<f64>,
    rec_pct: Vec<f64>,
    /// players learned from recorded hands (POP_KIND people:FILE[,FILE])
    learned: Option<Learnt>,
    class: Vec<u8>,
}

const NAMED: [(&str, [f64; 7]); 6] = [
    ("station", [0.50, 0.08, 0.02, 0.80, 0.30, 0.02, 0.15]),
    ("nit", [0.14, 0.11, 0.03, 0.80, 0.70, 0.03, 0.50]),
    ("tag", [0.22, 0.18, 0.06, 0.65, 0.55, 0.12, 0.65]),
    ("lag", [0.35, 0.28, 0.10, 0.55, 0.45, 0.30, 0.80]),
    ("maniac", [0.60, 0.45, 0.20, 0.40, 0.35, 0.50, 0.95]),
    ("fish247", [0.40, 0.06, 0.01, 0.85, 0.35, 0.02, 0.20]),
];

const PREFLOP_RANKING: [&str; 169] = [
    "AA", "KK", "QQ", "JJ", "TT", "99", "88", "AKs", "77", "AQs", "AJs", "AKo",
    "AQo", "ATs", "KQs", "AJo", "ATo", "A9s", "KJs", "66", "KQo", "A7s", "55", "A8s",
    "KTs", "A9o", "QJs", "QTs", "A6s", "KJo", "KTo", "K9s", "A4s", "A5s", "A8o", "JTs",
    "A7o", "A3s", "QTo", "K8s", "A5o", "A6o", "K7s", "QJo", "K9o", "A2s", "A4o", "Q9s",
    "44", "J9s", "A3o", "K8o", "K6s", "K7o", "K5s", "K3s", "JTo", "Q8s", "A2o", "Q7s",
    "T9s", "Q9o", "33", "K4s", "K2s", "Q8o", "K6o", "K5o", "Q6s", "Q5s", "J8s", "Q7o",
    "T8s", "J9o", "K3o", "J7s", "T9o", "J8o", "Q6o", "Q5o", "K4o", "K2o", "Q3s", "98s",
    "Q4s", "Q2s", "J6s", "J7o", "T7s", "J5s", "97s", "22", "T8o", "J6o", "Q4o", "Q3o",
    "J4s", "J3s", "T6s", "87s", "Q2o", "98o", "J2s", "J4o", "96s", "97o", "J5o", "T7o",
    "T4s", "86s", "T6o", "T5s", "76s", "J3o", "T3s", "95s", "85s", "J2o", "87o", "94s",
    "T2s", "96o", "T4o", "75s", "T5o", "93s", "65s", "76o", "86o", "84s", "T2o", "T3o",
    "85o", "64s", "95o", "74s", "54s", "92s", "82s", "83s", "75o", "73s", "93o", "65o",
    "92o", "53s", "94o", "84o", "63s", "52s", "43s", "74o", "72s", "62s", "54o", "83o",
    "64o", "32s", "73o", "82o", "53o", "63o", "42s", "43o", "72o", "52o", "62o", "42o",
    "32o",
];
const RANKS: &[u8; 13] = b"23456789TJQKA";

fn class_name(a: Card, b: Card) -> String {
    let (a, b) = if a / 4 >= b / 4 { (a, b) } else { (b, a) };
    let (ra, rb) = (RANKS[(a / 4) as usize] as char, RANKS[(b / 4) as usize] as char);
    if a / 4 == b / 4 {
        format!("{ra}{rb}")
    } else {
        format!("{ra}{rb}{}", if a % 4 == b % 4 { 's' } else { 'o' })
    }
}

fn percentiles() -> Vec<f64> {
    let mut at = std::collections::HashMap::new();
    let mut total = 0usize;
    for c in PREFLOP_RANKING {
        total += match c.len() {
            2 => 6,
            _ if c.ends_with('s') => 4,
            _ => 12,
        };
        at.insert(c.to_string(), total as f64 / 1326.0);
    }
    assert_eq!(total, 1326);
    let mut out = vec![1.0; 52 * 52];
    for a in 0..52u8 {
        for b in 0..52u8 {
            if a != b {
                out[a as usize * 52 + b as usize] = at[&class_name(a, b)];
            }
        }
    }
    out
}

fn env(name: &str, default: f64) -> f64 {
    std::env::var(name).ok().map_or(default, |v| v.parse().expect("a number"))
}

pub fn pop() -> &'static Pop {
    static POP: OnceLock<Pop> = OnceLock::new();
    POP.get_or_init(|| {
        let rho = env("POP_RHO", 0.0);
        let same = env("POP_SAME", 0.5);
        let kind = std::env::var("POP_KIND").unwrap_or_else(|_| "wild".into());
        let mut rng = Rng::new(env("POP_SEED", 777.0) as u64);
        let mut u = |lo: f64, hi: f64| lo + (hi - lo) * rng.next_f64();
        let mut styles = Vec::new();
        let mut learned = None;
        if let Some(files) = kind.strip_prefix("people:") {
            let l = load_learnt(files);
            assert!(l.ks.len() < 1023);
            for _ in 0..l.ks.len() { styles.push(Style { vpip: 0.0, pfr: 0.0, three: 0.0, bet_s: 0.0, call_s: 0.0, bluff: 0.0, aggr: 0.0, station: false, size: (0.5, 0.9), rec: None }); }
            learned = Some(l);
            if env("POP_DUMP", 0.0) > 0.0 { let k = classes(); dump_kinds(&|h, b| sem(h, b), &|h| k[h[0] as usize * 52 + h[1] as usize]); }
        } else if kind == "wild" {
            for _ in 0..1023 {
                let vpip = u(0.10, 0.70);
                let pfr = vpip * u(0.10, 0.85);
                let three = pfr * u(0.10, 0.50);
                let (bet_s, call_s) = (u(0.35, 0.90), u(0.25, 0.75));
                let (bluff, aggr) = (u(0.0, 0.55), u(0.10, 1.0));
                let station = vpip > 0.35 && pfr < 0.4 * vpip && u(0.0, 1.0) < 0.6;
                let lo = u(0.30, 0.90);
                let hi = lo + u(0.05, 0.50);
                styles.push(Style { vpip, pfr, three, bet_s, call_s, bluff, aggr, station, size: (lo, hi), rec: None });
            }
        } else if kind == "wildrec" {
            // hand-category players drawn from broad ranges: another recipe than the simulator's
            for _ in 0..1023 {
                let k = Rec {
                    limp: u(0.05, 0.70), raise_: u(0.02, 0.36), call_raise: u(0.03, 0.45), three: u(0.005, 0.10), pair_calls: u(0.0, 1.0) < 0.5,
                    small: u(0.25, 0.80), big: u(0.50, 1.30), bluff: u(0.02, 0.90), raise_big: u(0.15, 0.95),
                };
                styles.push(Style { vpip: 0.0, pfr: 0.0, three: 0.0, bet_s: 0.0, call_s: 0.0, bluff: 0.0, aggr: 0.0, station: false, size: (0.5, 0.9), rec: Some(k) });
            }
        } else {
            for name in kind.split('+') {
                if let Some((_, k)) = RECS.iter().find(|(n, _)| *n == name) {
                    styles.push(Style { vpip: 0.0, pfr: 0.0, three: 0.0, bet_s: 0.0, call_s: 0.0, bluff: 0.0, aggr: 0.0, station: false, size: (0.5, 0.9), rec: Some(*k) });
                    continue;
                }
                let v = NAMED.iter().find(|(n, _)| *n == name).expect("a tuning style").1;
                styles.push(Style {
                    vpip: v[0], pfr: v[1], three: v[2], bet_s: v[3], call_s: v[4], bluff: v[5], aggr: v[6],
                    station: name == "station", size: (0.5, 0.9), rec: None,
                });
            }
        }
        eprintln!("population: rho {rho}, same {same}, kind {kind}, {} styles", styles.len());
        let seat = env("POP_SEAT", 0.0) > 0.0;
        Pop { rho, same, seat, styles, pct: percentiles(), rec_pct: rec_percentiles(), learned, class: classes() }
    })
}

/// 10 bits a seat: 0 a learner, k the style k - 1.
pub fn draw(players: usize, player: usize, rng: &mut Rng) -> u64 {
    let p = pop();
    if p.rho <= 0.0 || (!p.seat && rng.next_f64() >= p.rho) {
        return 0;
    }
    let n = p.styles.len();
    let same = rng.next_f64() < p.same;
    let pick = |rng: &mut Rng| -> u64 {
        let Some(l) = &p.learned else { return 1 + rng.below(n) as u64 };
        let mut x = rng.next_f64() * l.ks.iter().map(|k| k.w).sum::<f64>();
        for (i, k) in l.ks.iter().enumerate() { if x < k.w { return 1 + i as u64; } x -= k.w; }
        n as u64
    };
    let one = pick(rng);
    let mut out = 0u64;
    for s in 0..players {
        if s != player && (!p.seat || rng.next_f64() < p.rho) {
            let k = if same { one } else { pick(rng) };
            out |= k << (10 * s);
        }
    }
    out
}

fn straight_high(ranks: u16) -> bool {
    let m = (ranks << 1) | ((ranks >> 12) & 1);
    (4..=13u8).any(|top| {
        let five = 0b11111u16 << (top - 4);
        m & five == five
    })
}

fn strength(hole: [Card; 2], board: &[Card]) -> f64 {
    raw(hole, board).0
}

/// The score, and whether the hand holds a draw.
fn raw(hole: [Card; 2], board: &[Card]) -> (f64, bool) {
    let mut h = eval::Hand::new();
    for &c in hole.iter().chain(board) {
        h = h.add(to_eval(c));
    }
    let rank = h.eval();
    let mut draw = false;
    let mut base = ((rank.value() as f64 - 1.0) / 7461.0).powf(2.2);
    if board.len() < 5 {
        let cat = rank.category();
        let mut best = 0.0f64;
        if cat < eval::Category::Flush {
            let mut suits = [0u8; 4];
            for &c in hole.iter().chain(board) {
                suits[(c % 4) as usize] += 1;
            }
            for s in 0..4u8 {
                let in_hole = hole.iter().filter(|&&c| c % 4 == s).count();
                let on_board = board.iter().filter(|&&c| c % 4 == s).count();
                if suits[s as usize] == 4 && in_hole >= 1
                    || suits[s as usize] == 3 && board.len() == 3 && in_hole >= 1 && on_board <= 2
                {
                    best = 0.45;
                }
            }
        }
        if best < 0.45 && cat < eval::Category::Straight {
            let mut mine = 0u16;
            for &c in hole.iter().chain(board) {
                mine |= 1 << (c / 4);
            }
            let mut only = 0u16;
            for &c in board {
                only |= 1 << (c / 4);
            }
            let outs = (0..13u16)
                .filter(|&r| mine & (1 << r) == 0)
                .filter(|&r| straight_high(mine | 1 << r) && !straight_high(only | 1 << r))
                .count();
            if outs >= 2 {
                best = 0.45;
            } else if outs == 1 {
                best = best.max(0.3);
            }
        }
        draw = best > 0.0;
        base = base.max(best);
    }
    (base, draw)
}

enum Want {
    Passive,
    Fold,
    Raise(f64),
}

fn decide(st: &Style, sp: &Spot, hole: [Card; 2], board: &[Card], rng: &mut Rng, pct: &[f64]) -> Want {
    let current = sp.current as f64;
    let to_call = current - sp.bet as f64;
    let total = (sp.stack + sp.bet) as f64;
    let give_up = || if to_call <= 0.0 { Want::Passive } else { Want::Fold };
    if board.is_empty() {
        let pc = pct[hole[0] as usize * 52 + hole[1] as usize];
        if current <= BB {
            if pc <= st.pfr {
                return Want::Raise(total.min((3.0 + rng.next_f64()) * BB));
            }
            return if pc <= st.vpip { Want::Passive } else { give_up() };
        }
        let big = current >= 25.0 * BB;
        if pc <= st.three * if big { 0.5 } else { 1.0 } {
            return Want::Raise(if total <= 20.0 * BB { total } else { total.min(current * 3.0) });
        }
        let mut call = (st.vpip - st.pfr) * 0.6 + st.pfr * 0.5;
        if big {
            call *= 0.4;
        }
        if pc <= call || (st.station && pc <= st.vpip * 0.7 && !big) {
            return Want::Passive;
        }
        return give_up();
    }
    let s = strength(hole, board);
    let pot = sp.pot as f64;
    if to_call <= 0.0 {
        if (s >= st.bet_s || (rng.next_f64() < st.bluff && s < 0.35)) && (rng.next_f64() < st.aggr || s >= 0.9) {
            let frac = st.size.0 + (st.size.1 - st.size.0) * rng.next_f64();
            return Want::Raise(total.min(current + BB.max(frac * pot)));
        }
        return Want::Passive;
    }
    let price = to_call / (pot + to_call);
    if s >= (st.bet_s + 0.15).max(0.85) && rng.next_f64() < st.aggr {
        return Want::Raise(total.min(current * 3.0 + pot * 0.2));
    }
    let need = price * if st.station { 0.6 } else { 1.0 };
    if s >= (st.call_s * (0.6 + price)).max(need + 0.1) || (st.station && s >= 0.3) {
        return Want::Passive;
    }
    Want::Fold
}

fn decide_rec(k: &Rec, sp: &Spot, hole: [Card; 2], board: &[Card], rng: &mut Rng, pct: &[f64]) -> Want {
    let current = sp.current as f64;
    let to_call = current - sp.bet as f64;
    let total = (sp.stack + sp.bet) as f64;
    let pot = sp.pot as f64;
    let out = || if to_call <= 0.0 { Want::Passive } else { Want::Fold };
    let to = |x: f64| Want::Raise(total.min(x));
    if board.is_empty() {
        let p = pct[hole[0] as usize * 52 + hole[1] as usize];
        if current <= BB {
            if p <= k.raise_ && rng.next_f64() < 0.7 {
                return to((2.5 + 2.5 * rng.next_f64()) * BB);
            }
            return if p <= k.limp { Want::Passive } else { out() };
        }
        if p <= k.three {
            return to(current * 3.0);
        }
        return if p <= k.call_raise * if current >= 20.0 * BB { 0.35 } else { 1.0 } { Want::Passive } else { out() };
    }
    let m = made(hole, board);
    if to_call <= 0.0 {
        if m >= 3 && rng.next_f64() < 0.8 {
            return to(current + BB.max(k.big * pot));
        }
        if m == 2 && rng.next_f64() < 0.6 {
            return to(current + BB.max(k.small * pot));
        }
        if m == 0 && rng.next_f64() < if board.len() == 5 { k.bluff } else { k.bluff / 2.0 } {
            return to(current + BB.max(k.small * pot));
        }
        return Want::Passive;
    }
    let price = to_call / (pot + to_call);
    if m >= 3 {
        return if rng.next_f64() < k.raise_big { to(current * 2.8 + pot * 0.3) } else { Want::Passive };
    }
    let draw = board.len() < 5 && raw(hole, board).1;
    if (m == 2 && price <= 0.40) || (m == 1 && price <= if k.pair_calls { 0.34 } else { 0.22 }) || (draw && price <= 0.36) {
        return Want::Passive;
    }
    Want::Fold
}

/// The edge a bot of `kind` takes at a decision point with `edges`.
pub fn choose(
    kind: u64,
    sp: &Spot,
    hole: [Card; 2],
    board: &[Card],
    edges: impl Iterator<Item = Play>,
    rng: &mut Rng,
) -> usize {
    let p = pop();
    let st = &p.styles[kind as usize - 1];
    let (mut fold, mut passive) = (None, None);
    let mut raises = [(0usize, 0f64); 16];
    let mut n = 0;
    for (i, e) in edges.enumerate() {
        match e {
            Play::Fold => fold = Some(i),
            Play::Check | Play::Call => passive = Some(i),
            Play::RaiseTo(x) => {
                raises[n] = (i, x as f64);
                n += 1;
            }
        }
    }
    let raises = &raises[..n];
    let want = if let Some(l) = &p.learned { learned_choose(l, kind as usize - 1, sp, hole, board, fold.is_some(), !raises.is_empty(), p.class[hole[0] as usize * 52 + hole[1] as usize], rng) } else { match &st.rec {
        Some(k) => decide_rec(k, sp, hole, board, rng, &p.rec_pct),
        None => decide(st, sp, hole, board, rng, &p.pct),
    } };
    match want {
        Want::Fold => fold.or(passive).unwrap_or(0),
        Want::Passive => passive.or(raises.first().map(|r| r.0)).or(fold).unwrap_or(0),
        Want::Raise(to) => {
            if raises.is_empty() {
                return passive.unwrap_or(0);
            }
            let (current, total) = (sp.current as f64, (sp.stack + sp.bet) as f64);
            let to = to.max(current + BB).min(total);
            let last = raises[raises.len() - 1];
            let has_all_in = last.1 >= total;
            let share = |x: f64| (x - current) / (sp.pot as f64 + current - sp.bet as f64);
            let commits = {
                let pot = sp.pot as f64 + (to - sp.bet as f64) + (to - current);
                total - to <= 0.25 * pot
            };
            let near = raises.len() > 1 && to > raises[raises.len() - 2].1 && commits;
            if has_all_in && (to >= total || near) {
                return last.0;
            }
            let menu = if has_all_in && raises.len() > 1 { &raises[..raises.len() - 1] } else { raises };
            if to <= menu[0].1 {
                return menu[0].0;
            }
            for w in menu.windows(2) {
                if to < w[1].1 {
                    let low = pseudo_harmonic(share(w[0].1), share(w[1].1), share(to));
                    return if rng.next_f64() < low { w[0].0 } else { w[1].0 };
                }
            }
            menu[menu.len() - 1].0
        }
    }
}

// ---------------------------------------------------------------------------------------------
// AUDIT X19: players learned from recorded hands (the tables of audit_scratch/x18/learned.rs).
use nlhe::{Action, State, Street};
use eval::{Category, Hand};
const PRE: usize = 62;
const POST: usize = 57;
const SEM: usize = 25;
const QN: usize = 64;
struct Learned { w: f64, pre: Vec<[f32; 4]>, post: Vec<[f32; 4]> }
struct Learnt { ks: Vec<Learned>, sizes: Vec<Vec<f32>> }
fn raw_strength(h: [Card; 2], b: &[Card]) -> (f64, u8) { (0.0, draw_class(h, b)) }
/// 0 no draw, 1 a gutshot, 2 a flush draw or an open-ended one.
fn draw_class(hole: [Card; 2], board: &[Card]) -> u8 {
    let mut h = Hand::new();
    for &c in hole.iter().chain(board) { h = h.add(eval::Card::from_index(c).unwrap()); }
    if !(board.len() == 3 || board.len() == 4) { return 0; }
    let cat = h.eval().category();
    let mut best = 0u8;
    if cat < Category::Flush {
        let (mut suits, mut bs) = ([0u8; 4], [0u8; 4]);
        for &c in board { suits[(c % 4) as usize] += 1; bs[(c % 4) as usize] += 1; }
        for &c in &hole { suits[(c % 4) as usize] += 1; }
        for &c in &hole { let s = (c % 4) as usize; if suits[s] == 4 || (suits[s] == 3 && board.len() == 3 && bs[s] <= 2) { best = 2; } }
    }
    if cat < Category::Straight && best < 2 {
        let (mut mine, mut only) = (0u16, 0u16);
        for &c in board { only |= 1 << (c / 4); }
        for &c in &hole { mine |= 1 << (c / 4); }
        mine |= only;
        let mut outs = 0;
        for r in 0..13u16 { if mine & (1 << r) == 0 && straight_high(mine | 1 << r) && !straight_high(only | 1 << r) { outs += 1; } }
        if outs >= 2 { best = 2; } else if outs == 1 { best = best.max(1); }
    }
    best
}
/// Each hand's place in the preflop ranking (0 = AA), by both cards.
fn classes() -> Vec<u8> {
    let mut out = vec![0u8; 52 * 52];
    for a in 0..52u8 { for b in 0..52u8 { if a != b {
        let n = class_name(a, b);
        out[a as usize * 52 + b as usize] = PREFLOP_RANKING.iter().position(|x| *x == n).unwrap() as u8;
    } } }
    out
}
/// Same cards, same kinds of hand as the reader's program: printed for a check.
fn dump_kinds(sem_: &dyn Fn([Card; 2], &[Card]) -> u8, class_: &dyn Fn([Card; 2]) -> u8) {
    let mut z = 12345u64;
    for i in 0..60000 {
        let mut c: Vec<u8> = vec![];
        let n = 5 + i % 3;
        while c.len() < n { z = z.wrapping_mul(6364136223846793005).wrapping_add(1442695040888963407); let x = ((z >> 33) % 52) as u8; if !c.contains(&x) { c.push(x); } }
        println!("{:?} {} {}", c, sem_([c[0], c[1]], &c[2..]), class_([c[0], c[1]]));
    }
}
fn learned_choose(l: &Learnt, k: usize, sp: &Spot, hole: [Card; 2], board: &[Card], can_fold: bool, can_raise: bool, class: u8, rng: &mut Rng) -> Want {
    let c = sp.cell as usize;
    let q = if c < PRE { &l.ks[k].pre[c * 169 + class as usize] } else { &l.ks[k].post[(c - PRE) * SEM + sem(hole, board) as usize] };
    let owed = sp.current > sp.bet;
    let mut o = [0f64; 3]; // fold, along, raise
    if owed && can_fold { o[0] += q[0] as f64 } else { o[1] += q[0] as f64 }
    o[1] += (q[1] + q[2]) as f64;
    if can_raise { o[2] += q[3] as f64 } else { o[1] += q[3] as f64 }
    let x = rng.next_f64() * (o[0] + o[1] + o[2]);
    if x < o[0] { return Want::Fold; }
    if x < o[0] + o[1] { return Want::Passive; }
    let cur = sp.current as f64;
    let kind = if board.is_empty() { (cur > BB) as usize } else if sp.current == 0 { board.len() - 1 } else { 5 };
    let z = l.sizes[kind][rng.below(QN)] as f64;
    Want::Raise(match kind {
        0 => (z + sp.limps as f64) * BB,
        1 | 5 => cur * z,
        _ => (z * sp.pot as f64).max(BB),
    })
}
/// The situation of the player to act.
pub fn cell(s: &State) -> u16 {
    let p = s.current_player().unwrap();
    let n = s.num_players();
    let owed = (s.max_bet() - s.bets()[p]).min(s.stacks()[p]) as f64;
    let price = owed / (s.pot() as f64 + owed).max(1.0);
    let street = s.street();
    if street == Street::Preflop {
        let (mut raises, mut limps, mut callers, mut me_in, mut me_raised) = (0usize, 0usize, 0usize, false, false);
        for m in s.history() {
            let mine = m.seat as usize == p;
            match m.action {
                Action::RaiseTo(_) => { raises += 1; callers = 0; if mine { me_in = true; me_raised = true; } }
                Action::Call => { if raises == 0 { limps += 1 } else { callers += 1 } if mine { me_in = true } }
                _ => {}
            }
        }
        let rel = (p + n - s.button()) % n;
        let c = match raises {
            0 => {
                let pos = match rel { 0 => 0, 1 => 4, 2 => 5, r if r == n - 1 => 1, r if r + 2 == n => 2, _ => 3 };
                pos * 3 + limps.min(2)
            }
            1 => {
                let x = s.max_bet() as f64 / BB as f64;
                let z = if x <= 2.6 { 0 } else if x <= 3.6 { 1 } else if x <= 5.5 { 2 } else { 3 };
                let w = if me_in { 2 } else if rel == 1 { 0 } else if rel == 2 { 1 } else { 3 };
                18 + z * 8 + w * 2 + callers.min(1)
            }
            2 => 50 + me_raised as usize * 3 + if price < 0.28 { 0 } else if price < 0.36 { 1 } else { 2 },
            _ => 56 + me_raised as usize * 3 + if price < 0.25 { 0 } else if price < 0.36 { 1 } else { 2 },
        };
        return c as u16;
    }
    let st = street.index() - 1;
    let (mut bets, mut checks, mut init) = (0usize, 0usize, false);
    for m in s.history() {
        if m.street == street {
            match m.action { Action::RaiseTo(_) => bets += 1, Action::Check => checks += 1, _ => {} }
        } else if matches!(m.action, Action::RaiseTo(_)) { init = m.seat as usize == p; }
    }
    let live = (0..n).filter(|&q| !s.is_folded(q)).count();
    let multi = (live >= 3) as usize;
    let c = match bets {
        0 => (checks + 1 >= live) as usize * 4 + init as usize * 2 + multi,
        1 => 8 + multi + 2 * if price < 0.18 { 0 } else if price < 0.26 { 1 } else if price < 0.32 { 2 } else { 3 },
        _ => 16 + if price < 0.22 { 0 } else if price < 0.32 { 1 } else { 2 },
    };
    (PRE + st * 19 + c) as u16
}
/// The kind of hand, as people see it: 0-8 nothing (high card low, two overcards, ace) with no draw, a gutshot, a strong
/// draw; 9-14 a weak pair; 15-20 top pair or better pair; 21 two pair, 22 trips, 23 straight or flush, 24 full house up.
fn sem(h: [Card; 2], b: &[Card]) -> u8 {
    let mut e = Hand::new();
    for &c in h.iter().chain(b) { e = e.add(eval::Card::from_index(c).unwrap()); }
    let mut only = [0u8; 13];
    for &c in b { only[(c / 4) as usize] += 1; }
    let (x, y) = (h[0] / 4, h[1] / 4);
    let mut ds: [u8; 5] = [0; 5];
    let mut n = 0;
    for r in (0..13u8).rev() { if only[r as usize] > 0 { ds[n] = r; n += 1; } }
    let (top, second) = (ds[0], if n > 1 { ds[1] } else { 0 });
    let d = if b.len() < 5 { raw_strength(h, b).1 } else { 0 };
    let cat = e.eval().category();
    if cat >= Category::FullHouse {
        // a full house on the board alone, or quads, is nobody's
        if n <= 2 && b.len() == 5 && x != y && only[x as usize] == 0 && only[y as usize] == 0 { return 0; }
        return 24;
    }
    if cat >= Category::Straight { return 23; }
    let mine = x == y || only[x as usize] > 0 || only[y as usize] > 0;
    if cat == Category::ThreeOfAKind && mine { return 22; }
    // the best pair that uses a hole card
    let pr = if x == y { Some(x) } else {
        let (a, c) = (only[x as usize] > 0, only[y as usize] > 0);
        if a && c && only[x as usize] == 1 && only[y as usize] == 1 { return 21; }
        if a && (!c || x > y) { Some(x) } else if c { Some(y) } else { None }
    };
    match pr {
        Some(r) if r > top => 18 + d,
        Some(r) if r == top => { let k = if r == x { y } else { x }; (if k >= 8 { 18 } else { 15 }) + d }
        Some(r) if r >= second => 12 + d,
        Some(_) => 9 + d,
        None => { let (hi, lo) = (x.max(y), x.min(y)); (if hi == 12 { 6 } else if lo > top { 3 } else { 0 }) + d }
    }
}
fn load_learnt(paths: &str) -> Learnt {
    let mut all = Learnt { ks: vec![], sizes: vec![] };
    let n = paths.split(',').count() as f64;
    for path in paths.split(',') {
        let b = std::fs::read(path).unwrap_or_else(|e| panic!("{path}: {e}"));
        let mut at = 0usize;
        let mut take = |k: usize| { let x = &b[at..at + k]; at += k; x.to_vec() };
        let k = u32::from_le_bytes(take(4).try_into().unwrap()) as usize;
        for _ in 0..k {
            let w = f32::from_le_bytes(take(4).try_into().unwrap()) as f64 / n;
            let mut tab = |m: usize| -> Vec<[f32; 4]> { (0..m).map(|_| { let v = take(8); let mut o = [0f32; 4]; for a in 0..4 { o[a] = u16::from_le_bytes([v[2 * a], v[2 * a + 1]]) as f32 / 65535.0; } o }).collect() };
            let pre = tab(PRE * 169);
            let post = tab(POST * SEM);
            all.ks.push(Learned { w, pre, post });
        }
        let sizes: Vec<Vec<f32>> = (0..6).map(|_| (0..QN).map(|_| f32::from_le_bytes(take(4).try_into().unwrap())).collect()).collect();
        if all.sizes.is_empty() { all.sizes = sizes; }
    }
    all
}

