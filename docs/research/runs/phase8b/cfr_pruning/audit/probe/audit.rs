//! Scratch probe for the pruning audit (docs/research/runs/phase8b/cfr_pruning/audit), never
//! committed as code. Needs the probe hooks of `audit_probe.diff` (mccfr.rs, store.rs).
//!
//! ```text
//! audit check                          chunked runs reproduce single runs bit for bit
//! audit frozen DRAWS [JOBS]            the frozen-policy estimator test
//! audit tail ARM FIRST LAST OUT [JOBS] Leduc tail runs, one JSON line per seed (resumable)
//! ```

use std::collections::{HashMap, HashSet};
use std::fs::OpenOptions;
use std::io::{BufRead, BufReader, Write};
use std::sync::atomic::{AtomicUsize, Ordering};
use std::sync::Mutex;
use std::time::Instant;

use cfr::mccfr::PROBE_MODE3;
use cfr::{
    child, expected_values, exploitability, Cfr, Game, Mccfr, MccfrConfig, Node, Rng, Sampling,
    Solver, TabularPolicy, Variant,
};
use toygames::Leduc;

const ITERATIONS: u64 = 4_000_000;
const C: f64 = -10_000.0;
const WARMUP: u64 = 100_000;
const CHUNK: u64 = 10_000;
const CHECKS: [u64; 5] = [500_000, 1_000_000, 2_000_000, 3_000_000, 4_000_000];

fn base(seed: u64) -> MccfrConfig {
    MccfrConfig::new(Sampling::External, seed).linear(20_000, 400_000)
}

/// The arms of the tail runs: settings, and whether mode 3 (averages weighted) is on.
fn arm(name: &str, seed: u64) -> (MccfrConfig, bool) {
    let b = base(seed);
    let floor = 1.033 * C;
    match name {
        "A" => (b, false),
        "B" => (b.pruning(WARMUP, C, 0.95), false),
        "C" => (b.pruning(WARMUP, C, 0.95).importance_weighted(), false),
        "D" => (b.pruning(WARMUP, C, 0.95).regret_floor(floor), false),
        "E" => (
            b.pruning(WARMUP, C, 0.95)
                .importance_weighted()
                .regret_floor(floor),
            false,
        ),
        "F" => (b.pruning(WARMUP, C, 0.90).importance_weighted(), false),
        "C3" => (b.pruning(WARMUP, C, 0.95).importance_weighted(), true),
        other => panic!("no arm {other}"),
    }
}

fn thread_cpu() -> f64 {
    let s = std::fs::read_to_string("/proc/thread-self/stat").unwrap_or_default();
    let rest = &s[s.rfind(')').map_or(0, |i| i + 2)..];
    let f: Vec<&str> = rest.split_whitespace().collect();
    let ut: f64 = f.get(11).and_then(|x| x.parse().ok()).unwrap_or(0.0);
    let st: f64 = f.get(12).and_then(|x| x.parse().ok()).unwrap_or(0.0);
    (ut + st) / 100.0
}

/// One information set of Leduc as the solver stores it.
#[derive(Clone, Debug)]
struct SetInfo {
    key: u64,
    player: usize,
    n: usize,
    offset: usize,
    sum: Option<usize>,
    exempt: bool,
    terminal: Vec<bool>,
}

/// Every information set, with its slots (the solver must have met all 936).
fn sets_of(solver: &Mccfr<Leduc>) -> Vec<SetInfo> {
    assert_eq!(solver.info_sets(), 936, "warm the solver first");
    let game = *solver.game();
    let mut seen = HashSet::new();
    let mut out = Vec::new();
    let mut stack = vec![game.root()];
    let mut buf = Vec::new();
    while let Some(s) = stack.pop() {
        match game.node(&s) {
            Node::Terminal => {}
            Node::Chance => {
                buf.clear();
                game.chance_outcomes(&s, &mut buf);
                for &(a, _) in &buf {
                    stack.push(child(&game, &s, a));
                }
            }
            Node::Player(p) => {
                let mut acts = Vec::new();
                game.legal_actions(&s, &mut acts);
                let key = game.info_key(&s);
                if seen.insert(key) {
                    let (offset, sum) = solver.probe_slots(&s, acts.len(), p);
                    out.push(SetInfo {
                        key,
                        player: p,
                        n: acts.len(),
                        offset,
                        sum,
                        exempt: game.prune_exempt(&s),
                        terminal: acts
                            .iter()
                            .map(|&a| game.node(&child(&game, &s, a)) == Node::Terminal)
                            .collect(),
                    });
                }
                for &a in &acts {
                    stack.push(child(&game, &s, a));
                }
            }
        }
    }
    assert_eq!(solver.info_sets(), 936);
    out.sort_by_key(|x| x.key);
    out
}

/// The reference equilibrium (CFR+), and each set's reach under it.
struct Reference {
    policy: TabularPolicy,
    reach: HashMap<u64, f64>,
    expl: f64,
}

fn reference() -> Reference {
    let game = Leduc::new(2);
    let mut cfr = Cfr::new(game, Variant::CfrPlus);
    cfr.run(20_000);
    let policy = cfr.average_policy();
    let expl = exploitability(&game, &policy);
    let mut reach = HashMap::new();
    fn walk(
        game: &Leduc,
        pol: &TabularPolicy,
        s: &<Leduc as Game>::State,
        r: f64,
        reach: &mut HashMap<u64, f64>,
    ) {
        if r == 0.0 {
            return;
        }
        match game.node(s) {
            Node::Terminal => {}
            Node::Chance => {
                let mut buf = Vec::new();
                game.chance_outcomes(s, &mut buf);
                for (a, p) in buf {
                    walk(game, pol, &child(game, s, a), r * p, reach);
                }
            }
            Node::Player(_) => {
                let mut acts = Vec::new();
                game.legal_actions(s, &mut acts);
                let key = game.info_key(s);
                *reach.entry(key).or_insert(0.0) += r;
                let probs = pol.get(key).expect("policy covers every set").to_vec();
                for (i, &a) in acts.iter().enumerate() {
                    walk(game, pol, &child(game, s, a), r * probs[i], reach);
                }
            }
        }
    }
    walk(&game, &policy, &game.root(), 1.0, &mut reach);
    Reference {
        policy,
        reach,
        expl,
    }
}

// ---------------------------------------------------------------------------------------------
// check: chunked runs are the single runs bit for bit

fn check() {
    for name in ["A", "B", "C"] {
        for seed in [53u64, 110] {
            let (cfg, _) = arm(name, seed);
            let game = Leduc::new(2);
            let mut one = Mccfr::new(game, cfg);
            one.run(ITERATIONS);
            let mut chunked = Mccfr::new(game, cfg);
            chunked.run(WARMUP);
            let _ = sets_of(&chunked);
            while chunked.iterations() < ITERATIONS {
                chunked.run(CHUNK);
                let (mut r, mut s) = (Vec::new(), Vec::new());
                chunked.probe_save(&mut r, &mut s);
            }
            let a = exploitability(&game, &one.average_policy());
            let b = exploitability(&game, &chunked.average_policy());
            println!(
                "check {name} seed {seed}: single {a:.6e}, chunked {b:.6e}, same bits {}",
                a.to_bits() == b.to_bits() && one.regrets() == chunked.regrets()
            );
            assert_eq!(a.to_bits(), b.to_bits());
        }
    }
}

// ---------------------------------------------------------------------------------------------
// tail runs

struct Pair {
    slot: usize,
    set: usize,
    action: usize,
    insup: bool,
}

#[derive(Default)]
struct PairTrack {
    below: bool,
    start: u64,
    ever: bool,
    returned: bool,
}

fn tail_run(name: &str, seed: u64, re: &Reference) -> String {
    let (cfg, _) = arm(name, seed);
    let threshold = cfg.pruning.map_or(C, |p| p.threshold);
    let game = Leduc::new(2);
    let t0 = Instant::now();
    let c0 = thread_cpu();
    let mut s = Mccfr::new(game, cfg);
    s.run(WARMUP);
    let sets = sets_of(&s);
    let mut pairs = Vec::new();
    for (k, set) in sets.iter().enumerate() {
        if set.exempt {
            continue;
        }
        let star = re.policy.get(set.key).unwrap();
        let reach = re.reach.get(&set.key).copied().unwrap_or(0.0);
        for i in 0..set.n {
            if !set.terminal[i] {
                pairs.push(Pair {
                    slot: set.offset + i,
                    set: k,
                    action: i,
                    insup: star[i] >= 0.01 && reach >= 1e-3,
                });
            }
        }
    }
    let mut track: Vec<PairTrack> = pairs.iter().map(|_| PairTrack::default()).collect();
    // (pair, start, end, recovered) for every episode below the line.
    let mut episodes: Vec<(usize, u64, u64, bool)> = Vec::new();
    let mut expl = Vec::new();
    let mut fallback_snapshots = 0u64;
    let mut below_share_sum = 0.0;
    let mut snapshots = 0u64;
    let mut probs = vec![0.0; 3];
    let mut snapshot = |s: &Mccfr<Leduc>, t: u64, track: &mut Vec<PairTrack>| {
        let mut below_now = 0usize;
        for (p, tr) in pairs.iter().zip(track.iter_mut()) {
            let r = s.probe_regret(p.slot);
            let b = r < threshold;
            if b {
                below_now += 1;
            }
            if b && !tr.below {
                tr.below = true;
                tr.start = t;
                tr.ever = true;
            } else if !b && tr.below {
                tr.below = false;
                episodes.push((p.slot, tr.start, t, true));
            }
            if tr.ever && !tr.below && !tr.returned {
                let set = &sets[p.set];
                s.probe_matching(set.offset, &mut probs[..set.n]);
                if probs[p.action] >= 0.05 {
                    tr.returned = true;
                }
            }
        }
        // Sets with an action below the line and no positive regret: regret matching's
        // uniform fallback.
        for set in &sets {
            if set.exempt {
                continue;
            }
            let regs: Vec<f64> = (0..set.n).map(|i| s.probe_regret(set.offset + i)).collect();
            if regs.iter().all(|&r| r <= 0.0)
                && regs
                    .iter()
                    .zip(&set.terminal)
                    .any(|(&r, &term)| r < threshold && !term)
            {
                fallback_snapshots += 1;
            }
        }
        below_share_sum += below_now as f64 / pairs.len() as f64;
        snapshots += 1;
    };
    snapshot(&s, WARMUP, &mut track);
    while s.iterations() < ITERATIONS {
        s.run(CHUNK);
        let t = s.iterations();
        snapshot(&s, t, &mut track);
        if CHECKS.contains(&t) {
            expl.push(exploitability(&game, &s.average_policy()));
        }
    }
    let cpu = thread_cpu() - c0;
    let wall = t0.elapsed().as_secs_f64();
    for (p, tr) in pairs.iter().zip(&track) {
        if tr.below {
            episodes.push((p.slot, tr.start, ITERATIONS, false));
        }
    }
    let pol = s.average_policy();
    let value = expected_values(&game, &pol)[0];
    let stats = s.stats();
    let insup_slots: HashSet<usize> = pairs.iter().filter(|p| p.insup).map(|p| p.slot).collect();
    let final_avg: HashMap<usize, f64> = pairs
        .iter()
        .map(|p| {
            let set = &sets[p.set];
            (p.slot, pol.get(set.key).unwrap()[p.action])
        })
        .collect();
    let ins: Vec<&(usize, u64, u64, bool)> = episodes
        .iter()
        .filter(|e| insup_slots.contains(&e.0))
        .collect();
    let insup_ever = pairs
        .iter()
        .zip(&track)
        .filter(|(p, t)| p.insup && t.ever)
        .count();
    let ever = track.iter().filter(|t| t.ever).count();
    let returned = pairs
        .iter()
        .zip(&track)
        .filter(|(p, t)| p.insup && t.returned)
        .count();
    let eps_json: Vec<String> = ins
        .iter()
        .map(|e| {
            format!(
                "[{},{},{},{},{:.4}]",
                e.0, e.1, e.2, e.3 as u8, final_avg[&e.0]
            )
        })
        .collect();
    let all_json: Vec<String> = episodes
        .iter()
        .map(|e| format!("[{},{},{},{}]", e.0, e.1, e.2, e.3 as u8))
        .collect();
    format!(
        "{{\"arm\":\"{name}\",\"seed\":{seed},\"expl\":[{}],\"value\":{value:.6},\"pruned_actions\":{},\"pruned_traversals\":{},\"cpu_s\":{cpu:.2},\"wall_s\":{wall:.2},\"pairs\":{},\"insup_pairs\":{},\"pairs_below_ever\":{ever},\"insup_below_ever\":{insup_ever},\"insup_returned\":{returned},\"below_share\":{:.5},\"fallback_snapshots\":{fallback_snapshots},\"insup_episodes\":[{}],\"episodes\":[{}]}}",
        expl.iter().map(|x| format!("{x:.6e}")).collect::<Vec<_>>().join(","),
        stats.pruned_actions,
        stats.pruned_traversals,
        pairs.len(),
        insup_slots.len(),
        below_share_sum / snapshots as f64,
        eps_json.join(","),
        all_json.join(","),
    )
}

fn tail(name: &str, first: u64, last: u64, out: &str, jobs: usize) {
    let (_, mode3) = arm(name, 1);
    PROBE_MODE3.store(mode3, Ordering::Relaxed);
    let mut done = HashSet::new();
    if let Ok(f) = std::fs::File::open(out) {
        for line in BufReader::new(f).lines().map_while(Result::ok) {
            if let Some(i) = line.find("\"seed\":") {
                let rest = &line[i + 7..];
                let end = rest.find(',').unwrap();
                done.insert(rest[..end].parse::<u64>().unwrap());
            }
        }
    }
    let todo: Vec<u64> = (first..=last).filter(|s| !done.contains(s)).collect();
    eprintln!(
        "arm {name}: {} seeds to run, {} already done",
        todo.len(),
        done.len()
    );
    let re = reference();
    eprintln!(
        "reference: CFR+ 20,000 iterations, exploitability {:.3e}",
        re.expl
    );
    let file = Mutex::new(
        OpenOptions::new()
            .create(true)
            .append(true)
            .open(out)
            .unwrap(),
    );
    let next = AtomicUsize::new(0);
    std::thread::scope(|scope| {
        for _ in 0..jobs {
            scope.spawn(|| loop {
                let i = next.fetch_add(1, Ordering::Relaxed);
                if i >= todo.len() {
                    break;
                }
                let line = tail_run(name, todo[i], &re);
                let mut f = file.lock().unwrap();
                writeln!(f, "{line}").unwrap();
                f.flush().unwrap();
            });
        }
    });
}

// ---------------------------------------------------------------------------------------------
// the frozen-policy estimator test

/// Exact expectations of one external sampling traversal from the frozen tables, mirroring
/// `Core::external` with the coin given.
struct Exact<'a> {
    s: &'a Mccfr<Leduc>,
    game: Leduc,
    threshold: f64,
    player: usize,
    prune: bool,
    boost: f64,
    mode3: bool,
    reg: Vec<f64>,
    sum: Vec<f64>,
    /// Per regret slot: 1 below the line (prunable), 2 under a boosted action, 4 at a set
    /// with a below-line action, 8 at the fallback set, 16 an ancestor of it.
    tag: Vec<u8>,
    /// Per sum slot: expected add reached under a boosted traverser action.
    sum_under: Vec<f64>,
    /// Probability that a traversal reaches each traverser set (by first slot).
    visit: Vec<f64>,
    fallback: Option<u64>,
    path: Vec<(usize, usize)>,
}

impl Exact<'_> {
    fn walk(&mut self, st: &<Leduc as Game>::State, q: f64, boosted: bool) -> f64 {
        let game = self.game;
        match game.node(st) {
            Node::Terminal => game.utility(st, self.player),
            Node::Chance => {
                let mut buf = Vec::new();
                game.chance_outcomes(st, &mut buf);
                let mut v = 0.0;
                for (a, p) in buf {
                    v += p * self.walk(&child(&game, st, a), q * p, boosted);
                }
                v
            }
            Node::Player(qp) => {
                let mut acts = Vec::new();
                game.legal_actions(st, &mut acts);
                let n = acts.len();
                let (off, sum) = self.s.probe_slots(st, n, qp);
                let mut sigma = vec![0.0; n];
                self.s.probe_matching(off, &mut sigma);
                if qp == self.player {
                    let exempt = (self.prune || self.boost != 1.0) && game.prune_exempt(st);
                    let may_prune = self.prune && !exempt;
                    let may_boost = self.boost != 1.0 && !exempt;
                    let key = game.info_key(st);
                    self.visit[off] += q;
                    if self.fallback == Some(key) {
                        for &(a, m) in &self.path {
                            for j in 0..m {
                                self.tag[a + j] |= 16;
                            }
                        }
                        for i in 0..n {
                            self.tag[off + i] |= 8;
                        }
                    }
                    let mut u = vec![0.0; n];
                    let mut explored = vec![true; n];
                    let mut w = vec![1.0; n];
                    let mut any_below = false;
                    for i in 0..n {
                        let c = child(&game, st, acts[i]);
                        let below_line = !game.prune_exempt(st)
                            && self.s.probe_regret(off + i) < self.threshold
                            && game.node(&c) != Node::Terminal;
                        if below_line {
                            self.tag[off + i] |= 1;
                            any_below = true;
                        }
                        if boosted {
                            self.tag[off + i] |= 2;
                        }
                        let below = (may_prune || may_boost) && below_line;
                        if may_prune && below {
                            explored[i] = false;
                            continue;
                        }
                        let bi = boosted || (may_boost && below);
                        if bi {
                            w[i] = self.boost;
                        }
                        self.path.push((off, n));
                        u[i] = self.walk(&c, q, bi);
                        self.path.pop();
                    }
                    if any_below {
                        for i in 0..n {
                            self.tag[off + i] |= 4;
                        }
                    }
                    let v: f64 = (0..n).filter(|&i| explored[i]).map(|i| sigma[i] * u[i]).sum();
                    for i in 0..n {
                        if explored[i] {
                            self.reg[off + i] += q * w[i] * (u[i] - v);
                        }
                    }
                    v
                } else {
                    if let Some(sum) = sum {
                        let k = if boosted && self.mode3 { self.boost } else { 1.0 };
                        for j in 0..n {
                            self.sum[sum + j] += q * sigma[j] * k;
                            if boosted {
                                self.sum_under[sum + j] += q * sigma[j];
                            }
                        }
                    }
                    let mut v = 0.0;
                    for j in 0..n {
                        if sigma[j] > 0.0 {
                            v += sigma[j]
                                * self.walk(&child(&game, st, acts[j]), q * sigma[j], boosted);
                        }
                    }
                    v
                }
            }
        }
    }
}

struct ExactOut {
    reg: Vec<f64>,
    sum: Vec<f64>,
    tag: Vec<u8>,
    sum_under: Vec<f64>,
    visit: Vec<f64>,
}

#[allow(clippy::too_many_arguments)]
fn exact(
    s: &Mccfr<Leduc>,
    threshold: f64,
    player: usize,
    prune: bool,
    boost: f64,
    mode3: bool,
    fallback: Option<u64>,
) -> ExactOut {
    let (nr, ns) = s.probe_used();
    let mut e = Exact {
        s,
        game: *s.game(),
        threshold,
        player,
        prune,
        boost,
        mode3,
        reg: vec![0.0; nr],
        sum: vec![0.0; ns],
        tag: vec![0; nr],
        sum_under: vec![0.0; ns],
        visit: vec![0.0; nr],
        fallback,
        path: Vec::new(),
    };
    let root = e.game.root();
    e.walk(&root, 1.0, false);
    ExactOut {
        reg: e.reg,
        sum: e.sum,
        tag: e.tag,
        sum_under: e.sum_under,
        visit: e.visit,
    }
}

/// A frozen state: how it is warmed, the threshold the test uses, and the edit for the
/// uniform fallback.
#[derive(Clone)]
struct StateSpec {
    name: &'static str,
    seed: u64,
    warm: u64,
    threshold: f64,
    compact: bool,
    floor: bool,
    fallback: bool,
}

fn build(spec: &StateSpec) -> (Mccfr<Leduc>, Option<u64>) {
    let mut cfg = base(spec.seed).pruning(WARMUP, spec.threshold, 0.95);
    if spec.compact {
        cfg = cfg.compact(1_000.0);
    }
    if spec.floor {
        cfg = cfg.regret_floor(1.033 * spec.threshold);
    }
    let mut s = Mccfr::new(Leduc::new(2), cfg);
    s.run(spec.warm);
    let mut fb = None;
    if spec.fallback {
        // The most visited round-1 set (player 0) with a prunable action below the line and
        // a positive regret: every positive regret set to -1, so regret matching falls back to
        // uniform there.
        let sets = sets_of(&s);
        let none = exact(&s, spec.threshold, 0, false, 1.0, false, None);
        let mut best: Option<(f64, &SetInfo)> = None;
        for set in sets.iter().filter(|x| x.player == 0 && !x.exempt) {
            let regs: Vec<f64> = (0..set.n).map(|i| s.probe_regret(set.offset + i)).collect();
            let below = regs
                .iter()
                .zip(&set.terminal)
                .any(|(&r, &t)| r < spec.threshold && !t);
            if below && regs.iter().any(|&r| r > 0.0) {
                let v = none.visit[set.offset];
                if best.map_or(true, |b| v > b.0) {
                    best = Some((v, set));
                }
            }
        }
        let (v, set) = best.expect("a set to edit");
        for i in 0..set.n {
            if s.probe_regret(set.offset + i) > 0.0 {
                s.probe_set_regret(set.offset + i, -1.0);
            }
        }
        eprintln!(
            "{}: fallback set {:#x} ({} actions, visited with probability {v:.4})",
            spec.name, set.key, set.n
        );
        fb = Some(set.key);
    }
    (s, fb)
}

const CATS: [&str; 9] = [
    "pruned",
    "nested",
    "descendant",
    "sibling",
    "fallback set",
    "fallback ancestor",
    "other",
    "sums under (all)",
    "sums under (mixed)",
];
const SUM_CLEAR: &str = "sums clear";

fn reg_cat(tag: u8) -> usize {
    if tag & 8 != 0 {
        4
    } else if tag & 16 != 0 {
        5
    } else if tag & 1 != 0 && tag & 2 != 0 {
        1
    } else if tag & 1 != 0 {
        0
    } else if tag & 2 != 0 {
        2
    } else if tag & 4 != 0 {
        3
    } else {
        6
    }
}

/// Per slot moments of the per-draw quantities.
#[derive(Clone, Default)]
struct Mom {
    s: f64,
    ss: f64,
    /// Draws where the slot moved.
    k: u64,
}

impl Mom {
    fn add(&mut self, x: f64) {
        self.s += x;
        self.ss += x * x;
        self.k += 1;
    }
    fn mean(&self, n: f64) -> f64 {
        self.s / n
    }
    fn var(&self, n: f64) -> f64 {
        ((self.ss - self.s * self.s / n) / (n - 1.0)).max(0.0)
    }
}

/// Sparse deltas of one traversal: (index, delta) for regrets, then for sums.
fn traverse_delta(
    s: &mut Mccfr<Leduc>,
    player: usize,
    prune: bool,
    boost: f64,
    rng: Rng,
    r0: &[f64],
    s0: &[f64],
    scratch: &mut (Vec<f64>, Vec<f64>),
    out_r: &mut Vec<(usize, f64)>,
    out_s: &mut Vec<(usize, f64)>,
) {
    s.probe_traverse(player, prune, boost, rng);
    s.probe_save(&mut scratch.0, &mut scratch.1);
    out_r.clear();
    out_s.clear();
    for (i, (&a, &b)) in scratch.0.iter().zip(r0).enumerate() {
        if a.to_bits() != b.to_bits() {
            out_r.push((i, a - b));
            s.probe_set_regret(i, b);
        }
    }
    for (i, (&a, &b)) in scratch.1.iter().zip(s0).enumerate() {
        if a.to_bits() != b.to_bits() {
            out_s.push((i, a - b));
            s.probe_set_sum(i, b);
        }
    }
}

/// One mode's independent draws: per slot moments of the update, and per category the
/// moments of the signed category total over the category's norm.
struct Stream {
    reg: Vec<Mom>,
    sum: Vec<Mom>,
    cat: Vec<Mom>,
}

#[allow(clippy::too_many_arguments)]
fn run_stream(
    s: &mut Mccfr<Leduc>,
    player: usize,
    p_prune: f64,
    boost: f64,
    mode3: bool,
    draws: u64,
    seed: u64,
    r0: &[f64],
    s0: &[f64],
    reg_cat_of: &[usize],
    reg_sign: &[f64],
    sum_cat_of: &[usize],
    norm: &[f64; 10],
) -> Stream {
    PROBE_MODE3.store(mode3, Ordering::Relaxed);
    let mut coin = Rng::new(seed ^ 0x5EED_C014);
    let mut st = Stream {
        reg: vec![Mom::default(); r0.len()],
        sum: vec![Mom::default(); s0.len()],
        cat: vec![Mom::default(); 10],
    };
    let mut scratch = (Vec::new(), Vec::new());
    let (mut dr, mut ds) = (Vec::new(), Vec::new());
    for k in 0..draws {
        // One coin per traversal, as `Core::traverse` draws it.
        let prune = p_prune > 0.0 && coin.next_f64() < p_prune;
        let b = if prune { 1.0 } else { boost };
        traverse_delta(
            s,
            player,
            prune,
            b,
            Rng::new((seed << 34) + k),
            r0,
            s0,
            &mut scratch,
            &mut dr,
            &mut ds,
        );
        let mut c = [0.0f64; 10];
        for &(i, d) in &dr {
            st.reg[i].add(d);
            c[reg_cat_of[i]] += reg_sign[i] * d;
        }
        for &(i, d) in &ds {
            st.sum[i].add(d);
            c[sum_cat_of[i]] += d;
        }
        for j in 0..10 {
            if norm[j] > 0.0 {
                st.cat[j].add(c[j] / norm[j]);
            }
        }
    }
    PROBE_MODE3.store(false, Ordering::Relaxed);
    st
}

fn frozen_job(spec: &StateSpec, p: f64, player: usize, draws: u64, seed_base: u64) -> String {
    let (mut s, fb) = build(spec);
    let th = spec.threshold;
    let boost = 1.0 / (1.0 - p);
    let e_none = exact(&s, th, player, false, 1.0, false, fb);
    let e_ub2 = exact(&s, th, player, false, boost, false, fb);
    let e_ub3 = exact(&s, th, player, false, boost, true, fb);
    let e_p = exact(&s, th, player, true, 1.0, false, fb);
    let (nr, ns) = s.probe_used();
    let tags = e_ub2.tag.clone();
    let mix = |a: f64, b: f64| (1.0 - p) * a + p * b;
    let ex_plain_r: Vec<f64> = (0..nr).map(|i| mix(e_none.reg[i], e_p.reg[i])).collect();
    let ex_iw_r: Vec<f64> = (0..nr).map(|i| mix(e_ub2.reg[i], e_p.reg[i])).collect();
    let ex_plain_s: Vec<f64> = (0..ns).map(|i| mix(e_none.sum[i], e_p.sum[i])).collect();
    let ex_iw3_s: Vec<f64> = (0..ns).map(|i| mix(e_ub3.sum[i], e_p.sum[i])).collect();
    let reg_cat_of: Vec<usize> = (0..nr).map(|i| reg_cat(tags[i])).collect();
    let reg_sign: Vec<f64> = (0..nr)
        .map(|i| if e_none.reg[i] < 0.0 { -1.0 } else { 1.0 })
        .collect();
    let sum_cat_of: Vec<usize> = (0..ns)
        .map(|i| {
            let tot = e_none.sum[i];
            let under = e_ub2.sum_under[i];
            if tot <= 0.0 || under <= 1e-3 * tot {
                9
            } else if under >= 0.999 * tot {
                7
            } else {
                8
            }
        })
        .collect();
    let mut norm = [0.0f64; 10];
    for i in 0..nr {
        norm[reg_cat_of[i]] += e_none.reg[i].abs();
    }
    for i in 0..ns {
        norm[sum_cat_of[i]] += e_none.sum[i].abs();
    }
    let (mut r0, mut s0) = (Vec::new(), Vec::new());
    s.probe_save(&mut r0, &mut s0);
    let start = Instant::now();
    let base = seed_base * 3;
    let none = run_stream(
        &mut s, player, 0.0, 1.0, false, draws, base, &r0, &s0, &reg_cat_of, &reg_sign,
        &sum_cat_of, &norm,
    );
    let plain = run_stream(
        &mut s, player, p, 1.0, false, draws, base + 1, &r0, &s0, &reg_cat_of, &reg_sign,
        &sum_cat_of, &norm,
    );
    let iw = run_stream(
        &mut s, player, p, boost, true, draws, base + 2, &r0, &s0, &reg_cat_of, &reg_sign,
        &sum_cat_of, &norm,
    );
    let secs = start.elapsed().as_secs_f64();
    // The tables must be the frozen ones again.
    let (mut r1, mut s1) = (Vec::new(), Vec::new());
    s.probe_save(&mut r1, &mut s1);
    assert!(r0.iter().zip(&r1).all(|(a, b)| a.to_bits() == b.to_bits()));
    assert!(s0.iter().zip(&s1).all(|(a, b)| a.to_bits() == b.to_bits()));

    let n = draws as f64;
    let below = (0..nr).filter(|&i| tags[i] & 1 != 0).count();
    let nested = (0..nr).filter(|&i| tags[i] & 3 == 3).count();
    let mut rep = format!(
        "\n## {} | p {p} | player {player}\n\n{draws} draws per mode ({secs:.0} s). This player's prunable pairs below the line: {below}, nested {nested}.\n\n\
         | Category | Slots | Sum abs E_none | none R | plain R (exact) | IW R (exact) | IW chi2/df vs none (df) | IW max abs z | walker chi2/df plain, IW | Var plain / none | Var IW / none |\n\
         |---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|\n",
        spec.name
    );
    let names: Vec<&str> = CATS.iter().copied().chain([SUM_CLEAR]).collect();
    for (c, name) in names.iter().enumerate() {
        let is_sum = c >= 7;
        let idx: Vec<usize> = if is_sum {
            (0..ns).filter(|&i| sum_cat_of[i] == c).collect()
        } else {
            (0..nr).filter(|&i| reg_cat_of[i] == c).collect()
        };
        if idx.is_empty() || norm[c] == 0.0 {
            continue;
        }
        let (en, ep, ei, mn, mp, mi): (&[f64], &[f64], &[f64], &[Mom], &[Mom], &[Mom]) = if is_sum
        {
            (&e_none.sum, &ex_plain_s, &ex_iw3_s, &none.sum, &plain.sum, &iw.sum)
        } else {
            (&e_none.reg, &ex_plain_r, &ex_iw_r, &none.reg, &plain.reg, &iw.reg)
        };
        let sign = |i: usize| if is_sum { 1.0 } else { reg_sign[i] };
        let ratio = |ex: &[f64]| idx.iter().map(|&i| sign(i) * ex[i]).sum::<f64>() / norm[c];
        let z = |m: &Mom, target: f64| -> Option<f64> {
            // Slots that moved in fewer than 200 draws are left out of the z-scores (too few
            // for the normal approximation).
            let v = m.var(n);
            (v > 0.0 && m.k >= 200).then(|| (m.mean(n) - target) / (v / n).sqrt())
        };
        let (mut chi, mut df, mut maxz) = (0.0f64, 0.0f64, 0.0f64);
        let (mut wp, mut wpd, mut wi, mut wid) = (0.0f64, 0.0f64, 0.0f64, 0.0f64);
        let (mut vn, mut vp, mut vi) = (0.0, 0.0, 0.0);
        for &i in &idx {
            if let Some(x) = z(&mi[i], en[i]) {
                chi += x * x;
                df += 1.0;
                maxz = maxz.max(x.abs());
            }
            if let Some(x) = z(&mp[i], ep[i]) {
                wp += x * x;
                wpd += 1.0;
            }
            if let Some(x) = z(&mi[i], ei[i]) {
                wi += x * x;
                wid += 1.0;
            }
            vn += mn[i].var(n);
            vp += mp[i].var(n);
            vi += mi[i].var(n);
        }
        let cm = |st: &Stream| (st.cat[c].mean(n), (st.cat[c].var(n) / n).sqrt());
        let (rn, rn_se) = cm(&none);
        let (rp, rp_se) = cm(&plain);
        let (ri, ri_se) = cm(&iw);
        rep += &format!(
            "| {name}{} | {} | {:.3e} | {rn:.4} ± {rn_se:.4} | {rp:.4} ± {rp_se:.4} ({:.4}) | {ri:.4} ± {ri_se:.4} ({:.6}) | {:.3} ({}) | {maxz:.2} | {:.3}, {:.3} | {:.2} | {:.2} |\n",
            if is_sum { ", IW = mode 3" } else { "" },
            idx.len(),
            norm[c],
            ratio(ep),
            ratio(ei),
            chi / df.max(1.0),
            df,
            wp / wpd.max(1.0),
            wi / wid.max(1.0),
            vp / vn,
            vi / vn,
        );
        // The exact IW bias, largest per slot relative to the category's mean |E_none|.
        let worst = idx
            .iter()
            .map(|&i| (ei[i] - en[i]).abs())
            .fold(0.0f64, f64::max);
        println!(
            "ROW\t{}\t{p}\t{player}\t{name}\t{}\t{:e}\t{rn}\t{rn_se}\t{rp}\t{rp_se}\t{}\t{ri}\t{ri_se}\t{}\t{}\t{df}\t{maxz}\t{}\t{}\t{}\t{}\t{worst:e}",
            spec.name,
            idx.len(),
            norm[c],
            ratio(ep),
            ratio(ei),
            chi / df.max(1.0),
            wp / wpd.max(1.0),
            wi / wid.max(1.0),
            vp / vn,
            vi / vn,
        );
    }
    rep
}

fn frozen(draws: u64, jobs: usize) {
    let specs = [
        StateSpec {
            name: "S53 (seed 53, 2M, -10,000)",
            seed: 53,
            warm: 2_000_000,
            threshold: C,
            compact: false,
            floor: false,
            fallback: false,
        },
        StateSpec {
            name: "S110 (seed 110, 3M, -10,000)",
            seed: 110,
            warm: 3_000_000,
            threshold: C,
            compact: false,
            floor: false,
            fallback: false,
        },
        StateSpec {
            name: "S1dense (seed 1, 1M, -2,000)",
            seed: 1,
            warm: 1_000_000,
            threshold: -2_000.0,
            compact: false,
            floor: false,
            fallback: false,
        },
        StateSpec {
            name: "S1dense+fallback (seed 1, 1M, -2,000, one set edited)",
            seed: 1,
            warm: 1_000_000,
            threshold: -2_000.0,
            compact: false,
            floor: false,
            fallback: true,
        },
        StateSpec {
            name: "S53i32floor (seed 53, 2M, -10,000, integers at 1,000, floor -10,330)",
            seed: 53,
            warm: 2_000_000,
            threshold: C,
            compact: true,
            floor: true,
            fallback: false,
        },
    ];
    let mut work = Vec::new();
    for (si, spec) in specs.iter().enumerate() {
        for &p in &[0.95, 0.90] {
            for player in 0..2 {
                work.push((si, spec.clone(), p, player));
            }
        }
    }
    let results = Mutex::new(Vec::new());
    let next = AtomicUsize::new(0);
    std::thread::scope(|scope| {
        for _ in 0..jobs {
            scope.spawn(|| loop {
                let i = next.fetch_add(1, Ordering::Relaxed);
                if i >= work.len() {
                    break;
                }
                let (si, spec, p, player) = &work[i];
                let r = frozen_job(spec, *p, *player, draws, 1_000 + i as u64);
                eprintln!("done {} p {p} player {player}", spec.name);
                results.lock().unwrap().push((*si, (*p * 100.0) as u32, *player, r));
            });
        }
    });
    let mut results = results.into_inner().unwrap();
    results.sort_by_key(|r| (r.0, std::cmp::Reverse(r.1), r.2));
    println!("# Frozen-policy estimator test: {draws} draws per stratum per job");
    for r in &results {
        print!("{}", r.3);
    }
}

fn main() {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let cores = std::thread::available_parallelism().map_or(1, |c| c.get());
    match args.first().map(String::as_str) {
        Some("check") => check(),
        Some("frozen") => {
            let draws = args.get(1).map_or(200_000, |s| s.parse().unwrap());
            let jobs = args.get(2).map_or(cores, |s| s.parse().unwrap());
            frozen(draws, jobs);
        }
        Some("tail") => {
            let jobs = args.get(5).map_or(cores, |s| s.parse().unwrap());
            tail(
                &args[1],
                args[2].parse().unwrap(),
                args[3].parse().unwrap(),
                &args[4],
                jobs,
            );
        }
        _ => panic!("check, frozen or tail"),
    }
}
