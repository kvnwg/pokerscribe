//! A record, not compiled (it ran as engine/crates/cfr/tests/ against the probe in mccfr_probe.diff): the stale-average question on Leduc, one thread.
mod common;
use std::collections::HashMap;

use cfr::mccfr::probe;
use cfr::{exploitability, expected_values, Game, Mccfr, MccfrConfig, Node, Policy, Sampling, Solver};
use toygames::Leduc;

#[derive(Clone)]
struct MapPolicy(HashMap<u64, Vec<f64>>);

impl Policy for MapPolicy {
    fn action_probs(&self, key: u64, out: &mut [f64]) {
        match self.0.get(&key) {
            Some(w) => {
                let s: f64 = w.iter().sum();
                if s > 0.0 {
                    for (o, x) in out.iter_mut().zip(w) {
                        *o = x / s;
                    }
                } else {
                    out.fill(1.0 / out.len() as f64);
                }
            }
            None => out.fill(1.0 / out.len() as f64),
        }
    }
}

fn probs(p: &dyn Policy, key: u64, n: usize) -> Vec<f64> {
    let mut v = vec![0.0; n];
    p.action_probs(key, &mut v);
    v
}

type St = <Leduc as Game>::State;

/// Best response for `player` with the per-information-set gap of `player`'s own policy.
struct Br<'a> {
    g: &'a Leduc,
    pol: &'a dyn Policy,
    player: usize,
    hist: HashMap<u64, Vec<(St, f64)>>,
    own: HashMap<u64, f64>,
    memo: HashMap<u64, (usize, Vec<f64>)>,
}

impl<'a> Br<'a> {
    fn new(g: &'a Leduc, pol: &'a dyn Policy, player: usize) -> Self {
        let mut b = Br { g, pol, player, hist: HashMap::new(), own: HashMap::new(), memo: HashMap::new() };
        b.collect(&g.root(), 1.0, 1.0);
        b
    }
    fn acts(&self, s: &St) -> Vec<u32> {
        let mut a = Vec::new();
        self.g.legal_actions(s, &mut a);
        a
    }
    fn collect(&mut self, s: &St, reach: f64, own: f64) {
        match self.g.node(s) {
            Node::Terminal => {}
            Node::Chance => {
                let mut o = Vec::new();
                self.g.chance_outcomes(s, &mut o);
                for (a, p) in o {
                    self.collect(&cfr::child(self.g, s, a), reach * p, own);
                }
            }
            Node::Player(q) => {
                let acts = self.acts(s);
                let key = self.g.info_key(s);
                let pr = probs(self.pol, key, acts.len());
                if q == self.player {
                    self.hist.entry(key).or_default().push((*s, reach));
                    self.own.insert(key, own);
                    for (i, &a) in acts.iter().enumerate() {
                        self.collect(&cfr::child(self.g, s, a), reach, own * pr[i]);
                    }
                } else {
                    for (i, &a) in acts.iter().enumerate() {
                        self.collect(&cfr::child(self.g, s, a), reach * pr[i], own);
                    }
                }
            }
        }
    }
    fn best(&mut self, key: u64) -> (usize, Vec<f64>) {
        if let Some(x) = self.memo.get(&key) {
            return x.clone();
        }
        let hist = self.hist.get(&key).unwrap().clone();
        let acts = self.acts(&hist[0].0);
        let mut q = vec![0.0; acts.len()];
        for (h, w) in &hist {
            for (i, &a) in acts.iter().enumerate() {
                q[i] += w * self.value(&cfr::child(self.g, h, a));
            }
        }
        let mut b = 0;
        for i in 1..q.len() {
            if q[i] > q[b] {
                b = i;
            }
        }
        self.memo.insert(key, (b, q.clone()));
        (b, q)
    }
    fn value(&mut self, s: &St) -> f64 {
        match self.g.node(s) {
            Node::Terminal => self.g.utility(s, self.player),
            Node::Chance => {
                let mut o = Vec::new();
                self.g.chance_outcomes(s, &mut o);
                o.into_iter().map(|(a, p)| p * self.value(&cfr::child(self.g, s, a))).sum()
            }
            Node::Player(q) => {
                let acts = self.acts(s);
                let key = self.g.info_key(s);
                if q == self.player {
                    let (b, _) = self.best(key);
                    self.value(&cfr::child(self.g, s, acts[b]))
                } else {
                    let pr = probs(self.pol, key, acts.len());
                    let mut v = 0.0;
                    for (i, &a) in acts.iter().enumerate() {
                        if pr[i] > 0.0 {
                            v += pr[i] * self.value(&cfr::child(self.g, s, a));
                        }
                    }
                    v
                }
            }
        }
    }
    /// (key, gap, best action, q) for every information set of `player`; gaps sum to
    /// BR value minus the profile's value.
    fn gaps(&mut self) -> Vec<(u64, f64, usize, Vec<f64>)> {
        let keys: Vec<u64> = self.hist.keys().copied().collect();
        let mut out = Vec::new();
        for k in keys {
            let (b, q) = self.best(k);
            let pr = probs(self.pol, k, q.len());
            let mix: f64 = pr.iter().zip(&q).map(|(p, x)| p * x).sum();
            out.push((k, self.own[&k] * (q[b] - mix), b, q));
        }
        out
    }
}

fn describe(key: u64) -> String {
    let p = key & 3;
    let card = ["J", "Q", "K"][((key >> 2) & 15) as usize / 2];
    let pubc = (key >> 6) & 15;
    let board = if pubc == 15 { "-".to_string() } else { ["J", "Q", "K"][pubc as usize / 2].to_string() };
    let mut h = key >> 10;
    let mut digits = Vec::new();
    while h > 1 {
        digits.push(h % 4);
        h /= 4;
    }
    digits.reverse();
    let hs: String = digits.iter().map(|d| ["f", "c", "r", "/"][*d as usize]).collect();
    format!("P{p} {card} board {board} [{hs}]")
}

fn env<T: std::str::FromStr>(k: &str, d: T) -> T {
    std::env::var(k).ok().and_then(|v| v.parse().ok()).unwrap_or(d)
}

#[test]
#[ignore]
fn mech() {
    let seed: u64 = env("SEED", 53);
    let n: u64 = env("N", 4_000_000);
    let th: f64 = env("TH", -10_000.0);
    let warmup = 100_000;
    let prob = 0.95;
    let top: usize = env("TOP", 12);
    let swaps: bool = env("SWAPS", 1) == 1;
    let game = Leduc::new(2);
    let cfg = MccfrConfig::new(Sampling::External, seed)
        .linear(20_000, 400_000)
        .pruning(warmup, th, prob);
    probe::ON.set(true);
    probe::WARMUP.set(warmup);
    probe::P.set(prob);
    probe::LIN.set((20_000, 400_000));
    probe::STATS.with_borrow_mut(|m| m.clear());
    let mut s = Mccfr::new(game, cfg);
    let t0 = std::time::Instant::now();
    s.run(n);
    let secs = t0.elapsed().as_secs_f64();
    let stats = probe::STATS.with_borrow(|m| m.clone());
    let avg = s.average_policy();
    let cur = s.current_policy();
    let e0 = exploitability(&game, &avg);
    let mut regrets: HashMap<u64, Vec<f64>> = HashMap::new();
    s.for_each_set(|k, r, _| {
        regrets.insert(k, r.to_vec());
    });
    let pick = |f: &dyn Fn(&probe::SetStats) -> &Vec<f64>| {
        MapPolicy(stats.iter().map(|(k, e)| (*k, f(e).clone())).collect())
    };
    let v0 = pick(&|e| &e.v0);
    let v1 = pick(&|e| &e.v1);
    let v2 = pick(&|e| &e.v2);
    let v3 = pick(&|e| &e.v3);
    let v4 = pick(&|e| &e.v4);
    println!(
        "seed {seed} n {n} th {th} secs {secs:.1}: expl solver {e0:.4e} probe-v0 {:.4e} | v1 (IW unpruned only) {:.4e} v2 (unpruned only) {:.4e} v3 (post-warmup only) {:.4e} v4 (IW under) {:.4e} | current {:.4e} | value {:.6}",
        exploitability(&game, &v0),
        exploitability(&game, &v1),
        exploitability(&game, &v2),
        exploitability(&game, &v3),
        exploitability(&game, &v4),
        exploitability(&game, &cur),
        expected_values(&game, &avg)[0],
    );
    let ev = expected_values(&game, &avg);
    // Visit structure, by owner.
    for q in 0..2 {
        let sets: Vec<_> = stats.iter().filter(|(_, e)| e.player == q && e.adds > 0).collect();
        let post: u64 = sets.iter().map(|(_, e)| e.adds_post).sum();
        let under: u64 = sets.iter().map(|(_, e)| e.adds_under).sum();
        let mostly_under = sets
            .iter()
            .filter(|(_, e)| {
                let unp = e.adds_post - e.adds_in_pruned;
                unp > 0 && e.adds_under as f64 > 0.5 * unp as f64
            })
            .count();
        println!(
            "  player {q} as averaged: {} sets, post-warmup adds {post}, of which 'under' {under}; sets with over half their unpruned visits under a would-be-pruned action: {mostly_under}",
            sets.len()
        );
    }
    let skipped_actions: usize = stats.values().map(|e| e.skipped.iter().filter(|&&k| k > 0).count()).sum();
    println!("  traverser (I, a) pairs ever pruned after warm-up: {skipped_actions}");
    for p in 0..2 {
        let mut br = Br::new(&game, &avg, p);
        let root = game.root();
        let brv = br.value(&root);
        let mut gaps = br.gaps();
        let total: f64 = gaps.iter().map(|x| x.1).sum();
        gaps.sort_by(|a, b| b.1.partial_cmp(&a.1).unwrap());
        println!(
            "  BR for player {p}: value {brv:.5} profile {:.5} gain {:.4e} (gap sum {total:.4e}); top sets:",
            ev[p],
            brv - ev[p]
        );
        for (k, gap, b, q) in gaps.iter().take(top) {
            let n = q.len();
            let sig = probs(&avg, *k, n);
            let r = regrets.get(k).cloned().unwrap_or_default();
            let e = stats.get(k);
            let skip = e.map(|e| {
                let tot = e.skipped[*b] + e.explored_post[*b];
                if tot > 0 { e.skipped[*b] as f64 / tot as f64 } else { 0.0 }
            });
            println!(
                "    {:<28} gap {gap:.3e} share {:.0}% best a{b} avg {:?} regret[best] {:.0} pruned-share[best] {:.3} regrets {:?}",
                describe(*k),
                100.0 * gap / total,
                sig.iter().map(|x| (x * 1000.0).round() / 1000.0).collect::<Vec<_>>(),
                r.get(*b).copied().unwrap_or(f64::NAN),
                skip.unwrap_or(f64::NAN),
                r.iter().map(|x| x.round()).collect::<Vec<_>>(),
            );
        }
    }
    if !swaps {
        return;
    }
    // Swap test: each set's average replaced by v4's (same run, importance-weighted).
    let mut rows = Vec::new();
    let base = exploitability(&game, &v0);
    for (k, e) in &stats {
        if e.adds == 0 {
            continue;
        }
        let mut alt = v0.clone();
        alt.0.insert(*k, e.v4.clone());
        let d = base - exploitability(&game, &alt);
        let unp = e.adds_post - e.adds_in_pruned;
        let under = if unp > 0 { e.adds_under as f64 / unp as f64 } else { 0.0 };
        rows.push((*k, d, under, e.adds_post, e.w_early / e.w, e.wt / e.w));
    }
    rows.sort_by(|a, b| b.1.partial_cmp(&a.1).unwrap());
    let sum_pos: f64 = rows.iter().filter(|r| r.1 > 0.0).map(|r| r.1).sum();
    let sum_under: f64 = rows.iter().filter(|r| r.2 > 0.5).map(|r| r.1).sum();
    println!(
        "  swap to v4 one set at a time: sum of drops {sum_pos:.4e}; from sets mostly under pruned actions {sum_under:.4e}; top:"
    );
    for (k, d, under, post, early, mt) in rows.iter().take(top) {
        println!(
            "    {:<28} drop {d:.3e} under {under:.2} post-adds {post} early-weight {early:.3} mean-t {mt:.0} v0 {:?} v4 {:?}",
            describe(*k),
            probs(&v0, *k, stats[k].v0.len()).iter().map(|x| (x * 1000.0).round() / 1000.0).collect::<Vec<_>>(),
            probs(&v4, *k, stats[k].v4.len()).iter().map(|x| (x * 1000.0).round() / 1000.0).collect::<Vec<_>>(),
        );
    }
}

/// Regret paths: run in chunks; for every traverser (I, a) record min over chunks (after
/// warm-up) of R/t and R/sqrt(t), the share of chunks below the threshold, and at the end
/// classify by the final average probability. Plus the path of the set named KEYS.
#[test]
#[ignore]
fn paths() {
    let seed: u64 = env("SEED", 53);
    let n: u64 = env("N", 4_000_000);
    let th: f64 = env("TH", -10_000.0);
    let chunk: u64 = env("CHUNK", 50_000);
    let warmup = 100_000;
    let game = Leduc::new(2);
    let cfg = MccfrConfig::new(Sampling::External, seed)
        .linear(20_000, 400_000)
        .pruning(warmup, th, 0.95);
    let mut s = Mccfr::new(game, cfg);
    // (I, a) -> (min R/t, min R/sqrt t, chunks below th, chunks)
    let mut track: HashMap<(u64, usize), (f64, f64, u64, u64)> = HashMap::new();
    let watch = env("WATCH", String::from("P0 J board - [cr]"));
    let mut path = Vec::new();
    while s.iterations() < n {
        s.run(chunk);
        let t = s.iterations() as f64;
        if s.iterations() <= warmup {
            continue;
        }
        let avg = s.average_policy();
        s.for_each_set(|k, r, _| {
            for (a, &x) in r.iter().enumerate() {
                let e = track.entry((k, a)).or_insert((f64::INFINITY, f64::INFINITY, 0, 0));
                e.0 = e.0.min(x / t);
                e.1 = e.1.min(x / t.sqrt());
                e.2 += u64::from(x < th);
                e.3 += 1;
            }
            if describe(k) == watch && s.iterations() % (chunk * 4) == 0 {
                path.push((s.iterations(), r.iter().map(|x| x.round()).collect::<Vec<_>>(), probs(&avg, k, r.len())));
            }
        });
    }
    let avg = s.average_policy();
    let cur = s.current_policy();
    println!("seed {seed} n {n} th {th}: expl {:.4e}", exploitability(&game, &avg));
    // Classify: in support = final average prob >= 1%; dominated = <= 0.1%.
    let mut sup = Vec::new();
    let mut dom = Vec::new();
    let mut nonterminal: HashMap<(u64, usize), bool> = HashMap::new();
    // which (I, a) lead to a non-terminal child: walk the tree.
    fn walk(g: &Leduc, st: &St, out: &mut HashMap<(u64, usize), bool>) {
        match g.node(st) {
            Node::Terminal => {}
            Node::Chance => {
                let mut o = Vec::new();
                g.chance_outcomes(st, &mut o);
                for (a, _) in o {
                    walk(g, &cfr::child(g, st, a), out);
                }
            }
            Node::Player(_) => {
                let mut acts = Vec::new();
                g.legal_actions(st, &mut acts);
                let k = g.info_key(st);
                for (i, &a) in acts.iter().enumerate() {
                    let c = cfr::child(g, st, a);
                    let nt = g.node(&c) != Node::Terminal && !g.prune_exempt(st);
                    out.insert((k, i), nt);
                    walk(g, &c, out);
                }
            }
        }
    }
    walk(&game, &game.root(), &mut nonterminal);
    for (&(k, a), &(mt, ms, below, chunks)) in &track {
        let n = s_len(&avg, k);
        let p = probs(&avg, k, n)[a];
        let prunable = nonterminal.get(&(k, a)).copied().unwrap_or(false);
        if !prunable {
            continue;
        }
        if p >= 0.01 {
            sup.push((k, a, mt, ms, below as f64 / chunks as f64, p));
        } else if p <= 0.001 {
            dom.push((k, a, mt, ms, below as f64 / chunks as f64, p));
        }
    }
    sup.sort_by(|x, y| x.2.partial_cmp(&y.2).unwrap());
    dom.sort_by(|x, y| y.2.partial_cmp(&x.2).unwrap());
    let r_end: HashMap<u64, Vec<f64>> = {
        let mut m = HashMap::new();
        s.for_each_set(|k, r, _| {
            m.insert(k, r.to_vec());
        });
        m
    };
    println!("  prunable (I, a) in support (avg >= 1%): {}; below th at some chunk: {}", sup.len(), sup.iter().filter(|x| x.4 > 0.0).count());
    for x in sup.iter().take(8) {
        println!(
            "    {:<28} a{} min R/t {:.5} min R/sqrt(t) {:.1} chunks below th {:.3} avg {:.3} cur {:.3} R end {:.0}",
            describe(x.0), x.1, x.2, x.3, x.4, x.5, probs(&cur, x.0, s_len(&cur, x.0))[x.1], r_end[&x.0][x.1]
        );
    }
    println!("  prunable (I, a) dominated (avg <= 0.1%): {}; least negative R/t at end shown by min R/t:", dom.len());
    for x in dom.iter().take(8) {
        println!(
            "    {:<28} a{} min R/t {:.5} min R/sqrt(t) {:.1} chunks below th {:.3} avg {:.4} R end {:.0} R/t end {:.4}",
            describe(x.0), x.1, x.2, x.3, x.4, x.5, r_end[&x.0][x.1], r_end[&x.0][x.1] / n as f64
        );
    }
    for (t, r, p) in path {
        println!("  path {watch} t {t}: R {r:?} avg {:?}", p.iter().map(|x| (x * 1000.0).round() / 1000.0).collect::<Vec<_>>());
    }
}

fn s_len(p: &cfr::TabularPolicy, k: u64) -> usize {
    p.get(k).map(|x| x.len()).unwrap_or(3)
}

/// Seeds FROM..=TO with importance-weighted pruning MODE (0 off), T threads.
#[test]
#[ignore]
fn iw() {
    let mode: u8 = env("MODE", 1);
    let from: u64 = env("FROM", 1);
    let to: u64 = env("TO", 10);
    let threads: usize = env("T", 1);
    let n: u64 = env("N", 4_000_000);
    let th: f64 = env("TH", -10_000.0);
    probe::IW.store(mode, std::sync::atomic::Ordering::Relaxed);
    for seed in from..=to {
        let cfg = MccfrConfig::new(Sampling::External, seed)
            .threads(threads)
            .linear(20_000, 400_000)
            .pruning(100_000, th, 0.95);
        let game = Leduc::new(2);
        let t0 = std::time::Instant::now();
        let mut s = Mccfr::new(game, cfg);
        s.run(n);
        let secs = t0.elapsed().as_secs_f64();
        let (e, v) = common::measure(&game, &s);
        println!(
            "mode {mode} th {th} n {n} threads {threads} seed {seed}: exploitability {e:.4e} value {v:.6} pruned_actions {} secs {secs:.1}",
            s.stats().pruned_actions
        );
    }
}
