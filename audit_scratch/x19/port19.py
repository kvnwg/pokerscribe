# Adds players learned from recorded hands to the practice kit.  python3 port19.py POPULATION.rs TABLE_GAME.rs LEARNED.rs  (edits the first two)
import sys, re
pp, tp, lp = sys.argv[1:4]
s, t, l = open(pp).read(), open(tp).read(), open(lp).read()
if "fn learned_choose" in s: print("already there"); sys.exit(0)
def sub(x, a, b, n=1):
    assert x.count(a) == n, (x.count(a), a[:80]); return x.replace(a, b)
def body(name, until):
    i = l.index(name); j = l.index(until, i); return l[i:j]
cell = body("/// The situation of the player to act.\nfn cell", "/// The kind of hand, as people see it")
sem = body("/// The kind of hand, as people see it", "#[inline]\nfn learned_p")
load = body("fn load_learnt", "struct Row")
s = sub(s, "    pub stack: u16,\n    pub pot: u16,\n}", "    pub stack: u16,\n    pub pot: u16,\n    /// the situation as the learned players see it, and the players who limped\n    pub cell: u16,\n    pub limps: u8,\n}")
s = sub(s, "    rec_pct: Vec<f64>,\n}", "    rec_pct: Vec<f64>,\n    /// players learned from recorded hands (POP_KIND people:FILE[,FILE])\n    learned: Option<Learnt>,\n    class: Vec<u8>,\n}")
s = sub(s, "        if kind == \"wild\" {", """        let mut learned = None;
        if let Some(files) = kind.strip_prefix("people:") {
            let l = load_learnt(files);
            assert!(l.ks.len() < 1023);
            for _ in 0..l.ks.len() { styles.push(Style { vpip: 0.0, pfr: 0.0, three: 0.0, bet_s: 0.0, call_s: 0.0, bluff: 0.0, aggr: 0.0, station: false, size: (0.5, 0.9), rec: None }); }
            learned = Some(l);
            if env("POP_DUMP", 0.0) > 0.0 { let k = classes(); dump_kinds(&|h, b| sem(h, b), &|h| k[h[0] as usize * 52 + h[1] as usize]); }
        } else if kind == "wild" {""")
s = sub(s, "        Pop { rho, same, seat, styles, pct: percentiles(), rec_pct: rec_percentiles() }", "        Pop { rho, same, seat, styles, pct: percentiles(), rec_pct: rec_percentiles(), learned, class: classes() }")
s = sub(s, "    let one = 1 + rng.below(n) as u64;", """    let pick = |rng: &mut Rng| -> u64 {
        let Some(l) = &p.learned else { return 1 + rng.below(n) as u64 };
        let mut x = rng.next_f64() * l.ks.iter().map(|k| k.w).sum::<f64>();
        for (i, k) in l.ks.iter().enumerate() { if x < k.w { return 1 + i as u64; } x -= k.w; }
        n as u64
    };
    let one = pick(rng);""")
s = sub(s, "let k = if same { one } else { 1 + rng.below(n) as u64 };", "let k = if same { one } else { pick(rng) };")
s = sub(s, "    let want = match &st.rec {", "    let want = if let Some(l) = &p.learned { learned_choose(l, kind as usize - 1, sp, hole, board, fold.is_some(), !raises.is_empty(), p.class[hole[0] as usize * 52 + hole[1] as usize], rng) } else { match &st.rec {")
s = sub(s, "        None => decide(st, sp, hole, board, rng, &p.pct),\n    };", "        None => decide(st, sp, hole, board, rng, &p.pct),\n    } };")
s += """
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
""" + cell.replace("fn cell(s: &State)", "pub fn cell(s: &State)") + sem + load
t = sub(t, "            pot: state.pot() as u16,\n        });", "            pot: state.pot() as u16,\n            cell: crate::population::cell(state),\n            limps: state.history().iter().filter(|m| matches!(m.action, Play::Call)).count() as u8,\n        });")
open(pp, "w").write(s); open(tp, "w").write(t); print("ported")
