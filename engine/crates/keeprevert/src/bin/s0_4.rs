//! S0.4's run (`docs/research/runs/s0/s0_4/PREREG.md`).
//!
//! ```text
//! s0_4 count                       # roots of every game (no blueprint, no result)
//! s0_4 agent --game leduc3 --out DIR [--threads 4]   # the exploratory search agent
//! s0_4 run --game leduc3 --out DIR [--threads 4] [--blueprints cfr10,cfr100] [--smoke] [--resume]
//! ```
//!
//! `run` trains the game's blueprints, then re-solves every registered root of each, writing
//! `DIR/<game>.jsonl` (a line a root and a line an update) and `DIR/<game>_blueprints.jsonl`.
//! `--smoke` uses one blueprint outside the registered ones (vanilla CFR, 50 iterations), for
//! completion and timing only (section 9, step 3).

use std::collections::{HashMap, HashSet};
use std::fs::File;
use std::io::{BufWriter, Write};
use std::path::{Path, PathBuf};
use std::sync::atomic::{AtomicUsize, Ordering};
use std::sync::mpsc;
use std::time::Instant;

use cfr::{Cfr, InfoKey, Solver, Variant};
use keeprevert::agent::run_agent;
use keeprevert::blueprint::{kuhn_abstraction, leduc_abstraction, train, Blueprint};
use keeprevert::roots::{kuhn_roots, leduc_roots, RootKind};
use keeprevert::run::{root_task, DlSpec, Prepared, Setup};
use keeprevert::sub::LeafRule;
use keeprevert::toy::{PubSeq, Toy};
use serde_json::{json, Value};
use toygames::{Kuhn, Leduc};

struct Args {
    cmd: String,
    game: String,
    out: PathBuf,
    threads: usize,
    blueprints: Option<Vec<String>>,
    smoke: bool,
    resume: bool,
}

fn args() -> Args {
    let mut it = std::env::args().skip(1);
    let mut a = Args {
        cmd: it.next().unwrap_or_default(),
        game: String::new(),
        out: PathBuf::from("."),
        threads: std::thread::available_parallelism().map_or(1, |n| n.get()),
        blueprints: None,
        smoke: false,
        resume: false,
    };
    while let Some(flag) = it.next() {
        match flag.as_str() {
            "--game" => a.game = it.next().expect("--game NAME"),
            "--out" => a.out = PathBuf::from(it.next().expect("--out DIR")),
            "--threads" => a.threads = it.next().expect("--threads N").parse().unwrap(),
            "--blueprints" => {
                a.blueprints = Some(
                    it.next()
                        .expect("--blueprints a,b")
                        .split(',')
                        .map(String::from)
                        .collect(),
                )
            }
            "--smoke" => a.smoke = true,
            "--resume" => a.resume = true,
            f => panic!("unknown flag {f}"),
        }
    }
    a
}

/// A game's registered settings: its roots, re-solve iterations, depth limit, abstraction and
/// MCCFR seeds (`seeds.json`, `s0-4-keep-or-revert`).
struct Spec {
    label: &'static str,
    iterations: u64,
    dl: Option<DlSpec>,
    seeds: [u64; 2],
}

fn spec(name: &str) -> Spec {
    let leduc_dl = |raises, all_pick| {
        Some(DlSpec {
            rule: LeafRule {
                next_card: true,
                raises,
            },
            all_pick,
        })
    };
    match name {
        "kuhn3" => Spec {
            label: "kuhn3",
            iterations: 1000,
            dl: None,
            seeds: [1_300_831, 1_300_832],
        },
        "leduc3" => Spec {
            label: "leduc3",
            iterations: 500,
            dl: leduc_dl(Some(2), true),
            seeds: [1_300_833, 1_300_834],
        },
        "kuhn2" => Spec {
            label: "kuhn2",
            iterations: 1000,
            dl: None,
            seeds: [1_300_835, 1_300_836],
        },
        "leduc2" => Spec {
            label: "leduc2",
            iterations: 500,
            dl: leduc_dl(None, false),
            seeds: [1_300_837, 1_300_838],
        },
        g => panic!("unknown game {g}"),
    }
}

fn count() {
    for (name, roots) in [
        ("kuhn2", kuhn_roots(&Kuhn::new(2))),
        ("kuhn3", kuhn_roots(&Kuhn::new(3))),
        ("leduc2", leduc_roots(&Leduc::new(2), None)),
        ("leduc3", leduc_roots(&Leduc::new(3), Some(2))),
    ] {
        let by = |k| roots.iter().filter(|(_, x)| *x == k).count();
        println!(
            "{name}: {} roots (kuhn {}, r1 {}, r2 {})",
            roots.len(),
            by(RootKind::Kuhn),
            by(RootKind::R1),
            by(RootKind::R2)
        );
    }
}

fn blueprints<G, F>(
    make: F,
    map: Box<dyn Fn(InfoKey) -> InfoKey + Send + Sync>,
    a: &Args,
    s: &Spec,
) -> Vec<Blueprint>
where
    G: Toy,
    G::State: Copy + Send + Sync,
    F: Fn() -> G,
{
    if a.smoke {
        let mut cfr = Cfr::new(make(), Variant::Vanilla);
        cfr.run(50);
        return vec![Blueprint {
            name: "smoke_cfr50",
            policy: cfr.average_policy(),
        }];
    }
    let only: Option<Vec<&str>> = a
        .blueprints
        .as_ref()
        .map(|v| v.iter().map(|x| x.as_str()).collect());
    train(make, map, s.seeds, only.as_deref())
}

fn run_game<G: Toy>(
    game: &G,
    roots: Vec<(PubSeq, RootKind)>,
    bps: Vec<Blueprint>,
    s: &Spec,
    a: &Args,
    train_s: f64,
) where
    G::State: Copy + Send + Sync,
{
    std::fs::create_dir_all(&a.out).unwrap();
    let setup = Setup {
        label: s.label,
        iterations: s.iterations,
        dl: s.dl,
    };
    // Blueprints' baselines and leaf tables, in parallel.
    let t = Instant::now();
    let prepared: Vec<Prepared> = std::thread::scope(|sc| {
        let hs: Vec<_> = bps
            .into_iter()
            .map(|b| sc.spawn(move || Prepared::new(game, b.name, b.policy, s.dl)))
            .collect();
        hs.into_iter().map(|h| h.join().unwrap()).collect()
    });
    eprintln!(
        "{}: prepared {} blueprints in {:.1}s",
        s.label,
        prepared.len(),
        t.elapsed().as_secs_f64()
    );
    let mut meta =
        BufWriter::new(File::create(a.out.join(format!("{}_blueprints.jsonl", s.label))).unwrap());
    for p in &prepared {
        let line = json!({
            "game": s.label, "blueprint": p.name, "info_sets": p.policy.len(),
            "nash_conv": p.base.nash_conv(), "gap": p.base.gap(), "a": p.base.a, "ev": p.base.ev,
            "train_s": train_s,
        });
        writeln!(meta, "{line}").unwrap();
    }
    drop(meta);

    // Round 1 roots first (the largest), then the rest.
    let mut tasks: Vec<(usize, PubSeq, RootKind)> = Vec::new();
    for k in [RootKind::R1, RootKind::R2, RootKind::Kuhn] {
        for b in 0..prepared.len() {
            for (r, kind) in &roots {
                if *kind == k {
                    tasks.push((b, *r, *kind));
                }
            }
        }
    }
    let path = a.out.join(format!("{}.jsonl", s.label));
    // With --resume, the roots a cut-off run completed are kept and not run again (every
    // quantity is deterministic, so they would come out the same). Kept as written, so the
    // file comes out byte for byte as one uninterrupted run's.
    let mut all: Vec<(Value, String)> = if a.resume {
        completed(&path)
    } else {
        Vec::new()
    };
    let done: HashSet<(String, String)> = all
        .iter()
        .map(|(v, _)| v)
        .filter(|v| v["type"] == "root")
        .map(|v| {
            (
                v["blueprint"].as_str().unwrap().to_string(),
                v["root"].as_str().unwrap().to_string(),
            )
        })
        .collect();
    tasks.retain(|(b, r, _)| !done.contains(&(prepared[*b].name.to_string(), game.name(r))));
    if a.resume {
        eprintln!(
            "{}: resuming, {} roots done, {} to run",
            s.label,
            done.len(),
            tasks.len()
        );
    }
    let total = tasks.len();
    let next = AtomicUsize::new(0);
    let (tx, rx) = mpsc::channel::<(Value, Vec<Value>)>();
    let t = Instant::now();
    std::thread::scope(|sc| {
        for _ in 0..a.threads {
            let tx = tx.clone();
            let (tasks, prepared, next, setup) = (&tasks, &prepared, &next, &setup);
            sc.spawn(move || loop {
                let i = next.fetch_add(1, Ordering::Relaxed);
                if i >= tasks.len() {
                    break;
                }
                let (b, r, kind) = tasks[i];
                tx.send(root_task(game, setup, &prepared[b], r, kind))
                    .unwrap();
            });
        }
        drop(tx);
        let mut f = BufWriter::new(File::create(&path).unwrap());
        for (_, l) in &all {
            writeln!(f, "{l}").unwrap();
        }
        f.flush().unwrap();
        let mut done = 0;
        for (summary, lines) in rx {
            writeln!(f, "{summary}").unwrap();
            for l in &lines {
                writeln!(f, "{l}").unwrap();
            }
            f.flush().unwrap();
            let text = summary.to_string();
            all.push((summary, text));
            all.extend(lines.into_iter().map(|l| {
                let text = l.to_string();
                (l, text)
            }));
            done += 1;
            if done % 50 == 0 || done == total {
                eprintln!(
                    "{}: {done}/{total} roots, {:.0}s",
                    s.label,
                    t.elapsed().as_secs_f64()
                );
            }
        }
    });
    // Rewritten in a fixed order (the threads finish in any order).
    let key = |v: &Value| {
        (
            v["blueprint"].as_str().unwrap_or("").to_string(),
            v["kind"].as_str().unwrap_or("").to_string(),
            v["root"].as_str().unwrap_or("").to_string(),
            v["type"].as_str().unwrap_or("") != "root",
            v["resolver"].as_u64().unwrap_or(0),
            v["arm"].as_str().unwrap_or("").to_string(),
        )
    };
    all.sort_by_key(|(v, _)| key(v));
    let mut f = BufWriter::new(File::create(&path).unwrap());
    for (_, l) in &all {
        writeln!(f, "{l}").unwrap();
    }
    eprintln!("{}: done in {:.0}s", s.label, t.elapsed().as_secs_f64());
}

/// The lines of every root a cut-off run wrote in full (its summary and as many update lines
/// as the summary counts); a root cut off mid-write is dropped and runs again.
fn completed(path: &Path) -> Vec<(Value, String)> {
    let Ok(text) = std::fs::read_to_string(path) else {
        return Vec::new();
    };
    let lines: Vec<(Value, String)> = text
        .lines()
        .filter_map(|l| serde_json::from_str(l).ok().map(|v| (v, l.to_string())))
        .collect();
    let key = |v: &Value| (v["blueprint"].to_string(), v["root"].to_string());
    let mut counts: HashMap<(String, String), u64> = HashMap::new();
    for (v, _) in lines.iter().filter(|(v, _)| v["type"] == "update") {
        *counts.entry(key(v)).or_default() += 1;
    }
    let whole: HashSet<(String, String)> = lines
        .iter()
        .map(|(v, _)| v)
        .filter(|v| v["type"] == "root")
        .filter(|v| v["updates"].as_u64() == Some(counts.get(&key(v)).copied().unwrap_or(0)))
        .map(key)
        .collect();
    lines
        .into_iter()
        .filter(|(v, _)| whole.contains(&key(v)))
        .collect()
}

fn agent<G: Toy>(game: &G, bps: Vec<Blueprint>, s: &Spec, a: &Args)
where
    G::State: Copy + Send + Sync,
{
    std::fs::create_dir_all(&a.out).unwrap();
    let setup = Setup {
        label: s.label,
        iterations: s.iterations,
        dl: s.dl,
    };
    let r2: Vec<PubSeq> = leduc_roots(game, None)
        .into_iter()
        .filter(|(_, k)| *k == RootKind::R2)
        .map(|(p, _)| p)
        .collect();
    let prepared: Vec<Prepared> = std::thread::scope(|sc| {
        let hs: Vec<_> = bps
            .into_iter()
            .map(|b| sc.spawn(move || Prepared::new(game, b.name, b.policy, s.dl)))
            .collect();
        hs.into_iter().map(|h| h.join().unwrap()).collect()
    });
    let tasks: Vec<(usize, usize)> = (0..prepared.len())
        .flat_map(|b| (0..game.num_players()).map(move |seat| (b, seat)))
        .collect();
    let next = AtomicUsize::new(0);
    let t = Instant::now();
    let mut lines: Vec<(usize, usize, Value)> = Vec::new();
    std::thread::scope(|sc| {
        let (tx, rx) = mpsc::channel();
        for _ in 0..a.threads {
            let tx = tx.clone();
            let (tasks, prepared, next, setup, r2) = (&tasks, &prepared, &next, &setup, &r2);
            sc.spawn(move || loop {
                let i = next.fetch_add(1, Ordering::Relaxed);
                if i >= tasks.len() {
                    break;
                }
                let (b, seat) = tasks[i];
                let v = run_agent(game, setup, &prepared[b], seat, r2);
                tx.send((b, seat, v)).unwrap();
            });
        }
        drop(tx);
        for (b, seat, v) in rx {
            eprintln!(
                "{} agent: {} seat {seat} done, {:.0}s",
                s.label,
                prepared[b].name,
                t.elapsed().as_secs_f64()
            );
            lines.push((b, seat, v));
        }
    });
    lines.sort_by_key(|(b, seat, _)| (*b, *seat));
    let mut f =
        BufWriter::new(File::create(a.out.join(format!("agent_{}.jsonl", s.label))).unwrap());
    for (_, _, v) in &lines {
        writeln!(f, "{v}").unwrap();
    }
}

fn main() {
    let a = args();
    match a.cmd.as_str() {
        "count" => count(),
        "run" => {
            let s = spec(&a.game);
            let t = Instant::now();
            match a.game.as_str() {
                "kuhn2" | "kuhn3" => {
                    let n = if a.game == "kuhn2" { 2 } else { 3 };
                    let bps = blueprints(|| Kuhn::new(n), Box::new(kuhn_abstraction), &a, &s);
                    let train_s = t.elapsed().as_secs_f64();
                    eprintln!("{}: trained in {train_s:.1}s", s.label);
                    run_game(
                        &Kuhn::new(n),
                        kuhn_roots(&Kuhn::new(n)),
                        bps,
                        &s,
                        &a,
                        train_s,
                    );
                }
                _ => {
                    let n = if a.game == "leduc2" { 2 } else { 3 };
                    let map = Box::new(leduc_abstraction(n as u64 + 1));
                    let bps = blueprints(|| Leduc::new(n), map, &a, &s);
                    let train_s = t.elapsed().as_secs_f64();
                    eprintln!("{}: trained in {train_s:.1}s", s.label);
                    let max_raises = if n == 3 { Some(2) } else { None };
                    run_game(
                        &Leduc::new(n),
                        leduc_roots(&Leduc::new(n), max_raises),
                        bps,
                        &s,
                        &a,
                        train_s,
                    );
                }
            }
        }
        "agent" => {
            // The exploratory search agent (section 10): Leduc only, every blueprint, every seat.
            let s = spec(&a.game);
            let n = match a.game.as_str() {
                "leduc2" => 2,
                "leduc3" => 3,
                g => panic!("the agent runs on leduc2 and leduc3, not {g}"),
            };
            let map = Box::new(leduc_abstraction(n as u64 + 1));
            let bps = blueprints(|| Leduc::new(n), map, &a, &s);
            agent(&Leduc::new(n), bps, &s, &a);
        }
        c => panic!("unknown command {c:?}: count, run, agent"),
    }
}
