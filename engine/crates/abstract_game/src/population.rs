//! AUDIT (scratch, never merged): simple bots as sampled opponents in training.
//!
//! The bots are those of tools/simulate.py (`bot_decide`), with styles drawn at random from
//! broad ranges, read onto the abstract menu the way play reads them (never-all-in, near-all-in).
//! Settings come from the environment, so specs and files are unchanged:
//!   POP_RHO   share of traversals whose other seats are all bots (0 = off)
//!   POP_SAME  share of those tables where every bot has the same style (default 0.5)
//!   POP_KIND  "wild" (random styles) or "NAME" of one tuning style (an oracle arm)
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
}

pub struct Pop {
    pub rho: f64,
    pub same: f64,
    pub seat: bool,
    pub styles: Vec<Style>,
    pct: Vec<f64>,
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
        if kind == "wild" {
            for _ in 0..1023 {
                let vpip = u(0.10, 0.70);
                let pfr = vpip * u(0.10, 0.85);
                let three = pfr * u(0.10, 0.50);
                let (bet_s, call_s) = (u(0.35, 0.90), u(0.25, 0.75));
                let (bluff, aggr) = (u(0.0, 0.55), u(0.10, 1.0));
                let station = vpip > 0.35 && pfr < 0.4 * vpip && u(0.0, 1.0) < 0.6;
                let lo = u(0.30, 0.90);
                let hi = lo + u(0.05, 0.50);
                styles.push(Style { vpip, pfr, three, bet_s, call_s, bluff, aggr, station, size: (lo, hi) });
            }
        } else {
            for name in kind.split('+') {
                let v = NAMED.iter().find(|(n, _)| *n == name).expect("a tuning style").1;
                styles.push(Style {
                    vpip: v[0], pfr: v[1], three: v[2], bet_s: v[3], call_s: v[4], bluff: v[5], aggr: v[6],
                    station: name == "station", size: (0.5, 0.9),
                });
            }
        }
        eprintln!("population: rho {rho}, same {same}, kind {kind}, {} styles", styles.len());
        let seat = env("POP_SEAT", 0.0) > 0.0;
        Pop { rho, same, seat, styles, pct: percentiles() }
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
    let one = 1 + rng.below(n) as u64;
    let mut out = 0u64;
    for s in 0..players {
        if s != player && (!p.seat || rng.next_f64() < p.rho) {
            let k = if same { one } else { 1 + rng.below(n) as u64 };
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
    let mut h = eval::Hand::new();
    for &c in hole.iter().chain(board) {
        h = h.add(to_eval(c));
    }
    let rank = h.eval();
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
        base = base.max(best);
    }
    base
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
    match decide(st, sp, hole, board, rng, &p.pct) {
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
