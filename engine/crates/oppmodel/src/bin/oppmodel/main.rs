//! The F2 checks (plan, `docs/research/runs/phase10/README.md`, sections 1.7 and 7): M1
//! (the model predicts the bots' actions better than σ* and than counts), N1 (confident
//! notes agree with the oracle's) and M2(a) (micro-benches and memory). All local, on our
//! own bots in our own simulator (rule 4). Results: `docs/research/runs/phase10/f2/`.
//!
//! ```text
//! oppmodel m1    --bp <strategy.bps> --tables <dir> --out m1.json [--sessions 50]
//! oppmodel n1    --bp <strategy.bps> --tables <dir> --out n1.json [--sessions 40] [--oracle-hands 200000]
//! oppmodel bench --bp <strategy.bps> --tables <dir> --out m2a.json [--hands 100000]
//! ```
//!
//! `bench` checks M2(a)'s bounds and exits with code 1 when one is exceeded.

mod session;

use std::collections::HashMap;
use std::path::PathBuf;
use std::sync::Arc;
use std::time::Instant;

use arena::mix;
use rayon::prelude::*;
use serde::Serialize;

use oppmodel::class::Format;
use oppmodel::tilt::strength_from_weights;
use oppmodel::{notes, ClassPath, CountModel, Confidence, HandObs, ModelConfig, Note, NoteConfig, NoteKey, PlayerModel, Scratch, Spot, Store};

use session::{play_session, Bp};
use arena::simbots::HELD_OUT;

struct Args {
    cmd: String,
    bp: PathBuf,
    tables: Option<PathBuf>,
    out: PathBuf,
    sessions: Option<usize>,
    hands: Option<usize>,
    oracle_hands: Option<usize>,
    bots: Option<Vec<String>>,
}

/// The simulator's tuning bots by name.
const TUNING: [&str; 6] = ["station", "nit", "tag", "lag", "maniac", "fish247"];

fn args() -> Args {
    let mut it = std::env::args().skip(1);
    let cmd = it.next().unwrap_or_default();
    let mut a = Args {
        cmd,
        bp: PathBuf::new(),
        tables: None,
        out: PathBuf::from("out.json"),
        sessions: None,
        hands: None,
        oracle_hands: None,
        bots: None,
    };
    while let Some(flag) = it.next() {
        let v = it.next().unwrap_or_else(|| panic!("{flag} needs a value"));
        match flag.as_str() {
            "--bp" => a.bp = v.into(),
            "--tables" => a.tables = Some(v.into()),
            "--out" => a.out = v.into(),
            "--sessions" => a.sessions = Some(v.parse().unwrap()),
            "--hands" => a.hands = Some(v.parse().unwrap()),
            "--oracle-hands" => a.oracle_hands = Some(v.parse().unwrap()),
            "--bots" => a.bots = Some(v.split(',').map(String::from).collect()),
            _ => panic!("unknown flag {flag}"),
        }
    }
    a
}

fn load(a: &Args) -> Arc<Bp> {
    let t = Instant::now();
    let bp = Bp::load(&a.bp, a.tables.as_deref()).expect("the blueprint loads");
    eprintln!("blueprint loaded in {:.1} s", t.elapsed().as_secs_f64());
    Arc::new(bp)
}

fn write(path: &PathBuf, value: &impl Serialize) {
    std::fs::write(path, serde_json::to_string_pretty(value).unwrap()).expect("the results are written");
    eprintln!("wrote {}", path.display());
}

fn mean_se(x: &[f64]) -> (f64, f64) {
    let n = x.len() as f64;
    let m = x.iter().sum::<f64>() / n;
    let v = x.iter().map(|v| (v - m) * (v - m)).sum::<f64>() / (n - 1.0).max(1.0);
    (m, (v / n).sqrt())
}

fn bot_index(bot: &str) -> u64 {
    TUNING.iter().chain(HELD_OUT.iter()).position(|b| *b == bot).expect("a known bot") as u64
}

fn set_of(bot: &str) -> &'static str {
    if TUNING.contains(&bot) {
        "tuning"
    } else {
        "held-out"
    }
}

// ---------------------------------------------------------------------------- M1

#[derive(Serialize, Clone)]
struct M1Session {
    bot: String,
    set: String,
    session: usize,
    /// Minus the log-likelihood (nats) of the bot's actions in the scored hands.
    model: f64,
    solid: f64,
    /// The plan's count model (B0-like: fold, call, raise by street and facing).
    count: f64,
    /// The stronger count model, with three bins of bet size.
    count_sizes: f64,
    decisions: usize,
    off_tree: usize,
    changes: usize,
    /// By street and what is faced (street * 4 + facing): model, σ*, counts, counts with
    /// sizes (each predictor's loss on the decisions there, given the hand's earlier
    /// decisions), and the decisions. Summed over sessions in the file, not kept a session.
    #[serde(skip)]
    by_context: Vec<[f64; 5]>,
}

#[derive(Serialize)]
struct M1Summary {
    group: String,
    sessions: usize,
    decisions: usize,
    model: f64,
    solid: f64,
    count: f64,
    count_sizes: f64,
    /// 1 - model / baseline (pooled sums).
    gain_vs_solid: f64,
    gain_vs_count: f64,
    gain_vs_count_sizes: f64,
    /// z of the paired per-session differences 0.95 baseline - model (the 5% margin in).
    z_vs_solid: f64,
    z_vs_count: f64,
    z_vs_count_sizes: f64,
    /// The plan's gate: z at least 2.5 against σ* and against the (B0-like) counts.
    pass: bool,
}

fn summarize_m1(group: &str, rows: &[&M1Session]) -> M1Summary {
    let sum = |f: &dyn Fn(&M1Session) -> f64| rows.iter().map(|r| f(r)).sum::<f64>();
    let (model, solid, count, count_sizes) = (sum(&|r| r.model), sum(&|r| r.solid), sum(&|r| r.count), sum(&|r| r.count_sizes));
    let z = |f: &dyn Fn(&M1Session) -> f64| {
        let d: Vec<f64> = rows.iter().map(|r| 0.95 * f(r) - r.model).collect();
        let (m, se) = mean_se(&d);
        m / se
    };
    let (zs, zc, zz) = (z(&|r| r.solid), z(&|r| r.count), z(&|r| r.count_sizes));
    M1Summary {
        group: group.to_string(),
        sessions: rows.len(),
        decisions: rows.iter().map(|r| r.decisions).sum(),
        model,
        solid,
        count,
        count_sizes,
        gain_vs_solid: 1.0 - model / solid,
        gain_vs_count: 1.0 - model / count,
        gain_vs_count_sizes: 1.0 - model / count_sizes,
        z_vs_solid: zs,
        z_vs_count: zc,
        z_vs_count_sizes: zz,
        pass: zs >= 2.5 && zc >= 2.5,
    }
}

fn m1(a: &Args) {
    let bp = load(a);
    let cfg = ModelConfig::default();
    let sessions = a.sessions.unwrap_or(50);
    let hands = a.hands.unwrap_or(500);
    let scored_from = hands.saturating_sub(100);
    let mut tasks = Vec::new();
    for (bots, seed) in [(&TUNING[..], 10461u64), (&HELD_OUT[..], 10462u64)] {
        for bot in bots {
            if a.bots.as_ref().is_some_and(|b| !b.iter().any(|x| x == bot)) {
                continue;
            }
            for s in 0..sessions {
                tasks.push((bot.to_string(), s, mix(mix(seed, bot_index(bot)), s as u64)));
            }
        }
    }
    let t = Instant::now();
    let rows: Vec<M1Session> = tasks
        .par_iter()
        .map(|(bot, s, seed)| {
            let mut store = Store::new(Format::HeadsUp, cfg.clone());
            let p = store.add_player();
            let mut sc = Scratch::new();
            let mut counts = CountModel::new(cfg.n0, cfg.floor, false);
            let mut counts_sizes = CountModel::new(cfg.n0, cfg.floor, true);
            let mut row = M1Session {
                bot: bot.clone(),
                set: set_of(bot).to_string(),
                session: *s,
                model: 0.0,
                solid: 0.0,
                count: 0.0,
                count_sizes: 0.0,
                decisions: 0,
                off_tree: 0,
                changes: 0,
                by_context: vec![[0.0; 5]; 16],
            };
            let mut prefix = HandObs::default();
            play_session(&bp, bot, *s as u64, hands, *seed, |h| {
                row.off_tree += h.info.off_tree;
                if h.obs.decisions.is_empty() {
                    return;
                }
                if h.index >= scored_from {
                    let m = store.snapshot(p);
                    row.model -= m.predictive_log_lik(h.obs, store.config(), false, &mut sc);
                    row.solid -= m.predictive_log_lik(h.obs, store.config(), true, &mut sc);
                    row.count -= counts.log_lik(h.obs);
                    row.count_sizes -= counts_sizes.log_lik(h.obs);
                    row.decisions += h.obs.decisions.len();
                    // Each decision's share, given the earlier ones.
                    prefix.clone_from(h.obs);
                    let (mut pm, mut ps, mut pc, mut pz) = (0.0, 0.0, 0.0, 0.0);
                    for t in 1..=h.obs.decisions.len() {
                        prefix.decisions.truncate(0);
                        prefix.decisions.extend_from_slice(&h.obs.decisions[..t]);
                        let lm = m.predictive_log_lik(&prefix, store.config(), false, &mut sc);
                        let ls = m.predictive_log_lik(&prefix, store.config(), true, &mut sc);
                        let lc = counts.log_lik(&prefix);
                        let lz = counts_sizes.log_lik(&prefix);
                        let s = &h.obs.decisions[t - 1].situation;
                        let c = &mut row.by_context[s.street as usize * 4 + s.facing.index()];
                        c[0] -= lm - pm;
                        c[1] -= ls - ps;
                        c[2] -= lc - pc;
                        c[3] -= lz - pz;
                        c[4] += 1.0;
                        (pm, ps, pc, pz) = (lm, ls, lc, lz);
                    }
                }
                let info = store.update(p, h.obs, &mut sc);
                row.changes += info.change as usize;
                counts.update(h.obs);
                counts_sizes.update(h.obs);
            });
            row
        })
        .collect();
    eprintln!("M1: {} sessions in {:.0} s", rows.len(), t.elapsed().as_secs_f64());
    let mut summaries = Vec::new();
    for set in ["held-out", "tuning"] {
        let r: Vec<&M1Session> = rows.iter().filter(|r| r.set == set).collect();
        if !r.is_empty() {
            summaries.push(summarize_m1(set, &r));
        }
    }
    for bot in TUNING.iter().chain(HELD_OUT.iter()) {
        let r: Vec<&M1Session> = rows.iter().filter(|r| r.bot == *bot).collect();
        if !r.is_empty() {
            summaries.push(summarize_m1(bot, &r));
        }
    }
    println!("| group | sessions | decisions | model | σ* | counts | counts with sizes | vs σ*: gain, z | vs counts: gain, z | vs counts with sizes: gain, z |");
    println!("| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |");
    for s in &summaries {
        println!(
            "| {} | {} | {} | {:.0} | {:.0} | {:.0} | {:.0} | {:+.1}%, {:.1} | {:+.1}%, {:.1} | {:+.1}%, {:.1} |",
            s.group,
            s.sessions,
            s.decisions,
            s.model,
            s.solid,
            s.count,
            s.count_sizes,
            100.0 * s.gain_vs_solid,
            s.z_vs_solid,
            100.0 * s.gain_vs_count,
            s.z_vs_count,
            100.0 * s.gain_vs_count_sizes,
            s.z_vs_count_sizes
        );
    }
    let mut ctx = vec![[0.0f64; 5]; 16];
    for r in &rows {
        for (c, v) in ctx.iter_mut().zip(&r.by_context) {
            for k in 0..5 {
                c[k] += v[k];
            }
        }
    }
    println!();
    println!("| street, facing | decisions | model | σ* | counts | counts with sizes |");
    println!("| --- | ---: | ---: | ---: | ---: | ---: |");
    for (i, c) in ctx.iter().enumerate() {
        if c[4] > 0.0 {
            let street = ["pre-flop", "flop", "turn", "river"][i / 4];
            let facing = ["first", "checked to", "a bet", "a raise"][i % 4];
            println!("| {street}, {facing} | {:.0} | {:.0} | {:.0} | {:.0} | {:.0} |", c[4], c[0], c[1], c[2], c[3]);
        }
    }
    write(&a.out, &serde_json::json!({"config": cfg, "sessions": sessions, "hands": hands, "scored_from": scored_from, "summaries": summaries, "by_context": ctx, "rows": rows}));
}

// ---------------------------------------------------------------------------- N1

/// What the oracle says at a note's key: its posterior mean, and whether it has a note
/// there in that direction.
struct Oracle {
    dense: Vec<[f64; 6]>,
    image: [[f64; 6]; 2],
    notes: HashMap<NoteKey, i8>,
    confident: Vec<(NoteKey, i8)>,
}

impl Oracle {
    fn mean(&self, key: NoteKey) -> Option<f64> {
        match key {
            NoteKey::Class { node, feature } => Some(self.dense[node as usize][feature as usize]),
            NoteKey::Image { image, feature } => Some(self.image[image as usize][feature as usize]),
            NoteKey::Change { .. } => None,
        }
    }
}

fn oracle_config() -> ModelConfig {
    // Stationary bots: no forgetting and no change detection, so the oracle is the
    // model's long-run answer for the bot (the switcher's, its average).
    ModelConfig {
        half_life: f64::INFINITY,
        hazard_hands: 1e12,
        ..ModelConfig::default()
    }
}

fn snapshot_notes(m: &PlayerModel, cfg: &ModelConfig) -> Vec<Note> {
    notes(m, cfg, &NoteConfig::default())
}

#[derive(Serialize, Default, Clone)]
struct N1Bot {
    bot: String,
    set: String,
    sessions: usize,
    oracle_notes: usize,
    oracle_confident: usize,
    /// Confident notes in the sessions (class and image notes), and how many agree with
    /// the oracle: in sign (the oracle's θ there has the note's sign) and strictly (the
    /// oracle has a note there in that direction).
    confident: usize,
    agree_sign: usize,
    agree_strict: usize,
    some_evidence: usize,
    /// Mean share of the oracle's confident notes that a session also has, confident and in
    /// the same direction.
    recall: f64,
    /// Switcher only: switches, switches followed by a declared change within 40 hands,
    /// declared changes, and those within 40 hands after a switch.
    switches: usize,
    switches_caught: usize,
    changes: usize,
    changes_near_switch: usize,
    off_tree: usize,
    example_notes: Vec<String>,
}

fn n1(a: &Args) {
    let bp = load(a);
    let cfg = ModelConfig::default();
    let ocfg = oracle_config();
    let sessions = a.sessions.unwrap_or(40);
    let hands = a.hands.unwrap_or(300);
    let oracle_hands = a.oracle_hands.unwrap_or(200_000);
    let bots: Vec<&str> = TUNING
        .iter()
        .chain(HELD_OUT.iter())
        .copied()
        .filter(|b| a.bots.as_ref().is_none_or(|x| x.iter().any(|y| y == b)))
        .collect();
    let t = Instant::now();
    // The oracles, one long run a bot (bot number 0: the wildcard's first style).
    let oracles: Vec<(String, Oracle, Vec<Note>)> = bots
        .par_iter()
        .map(|bot| {
            let mut store = Store::new(Format::HeadsUp, ocfg.clone());
            let p = store.add_player();
            let mut sc = Scratch::new();
            play_session(&bp, bot, 0, oracle_hands, mix(mix(10471, bot_index(bot)), 999_999), |h| {
                if !h.obs.decisions.is_empty() {
                    store.update(p, h.obs, &mut sc);
                }
            });
            let m = store.snapshot(p);
            let all = snapshot_notes(&m, &ocfg);
            let dense = m.dense_posteriors().into_iter().map(|(mean, _)| mean).collect();
            let image = [0, 1].map(|j| m.image.nodes[j].mean.map(|x| x as f64));
            let notes_map = all.iter().filter(|n| !matches!(n.key, NoteKey::Change { .. })).map(|n| (n.key, n.direction)).collect();
            let confident = all
                .iter()
                .filter(|n| n.confidence == Confidence::Confident && !matches!(n.key, NoteKey::Change { .. }))
                .map(|n| (n.key, n.direction))
                .collect();
            eprintln!("oracle {bot}: {} notes, {:.0} s", all.len(), t.elapsed().as_secs_f64());
            (bot.to_string(), Oracle { dense, image, notes: notes_map, confident }, all)
        })
        .collect();
    // The sessions.
    let mut tasks = Vec::new();
    for (i, bot) in bots.iter().enumerate() {
        for s in 0..sessions {
            tasks.push((i, *bot, s));
        }
    }
    struct SessionOut {
        bot: usize,
        notes: Vec<Note>,
        changes: Vec<usize>,
        switches: Vec<usize>,
        off_tree: usize,
    }
    let outs: Vec<SessionOut> = tasks
        .par_iter()
        .map(|&(i, bot, s)| {
            let mut store = Store::new(Format::HeadsUp, cfg.clone());
            let p = store.add_player();
            let mut sc = Scratch::new();
            let number = if bot == "wildcard" { 0 } else { s as u64 };
            let (mut changes, mut switches, mut off_tree) = (Vec::new(), Vec::new(), 0);
            let mut last_phase = None;
            play_session(&bp, bot, number, hands, mix(mix(10471, bot_index(bot)), s as u64), |h| {
                off_tree += h.info.off_tree;
                if last_phase.is_some_and(|x| x != h.phase) {
                    switches.push(h.index);
                }
                last_phase = Some(h.phase);
                let info = store.update(p, h.obs, &mut sc);
                if info.change {
                    changes.push(h.index);
                }
            });
            let m = store.snapshot(p);
            SessionOut {
                bot: i,
                notes: snapshot_notes(&m, &cfg),
                changes,
                switches,
                off_tree,
            }
        })
        .collect();
    eprintln!("N1: {} sessions done at {:.0} s", outs.len(), t.elapsed().as_secs_f64());
    let mut per_bot: Vec<N1Bot> = bots
        .iter()
        .enumerate()
        .map(|(i, b)| N1Bot {
            bot: b.to_string(),
            set: set_of(b).to_string(),
            oracle_notes: oracles[i].2.iter().filter(|n| !matches!(n.key, NoteKey::Change { .. })).count(),
            oracle_confident: oracles[i].1.confident.len(),
            ..N1Bot::default()
        })
        .collect();
    for o in &outs {
        let oracle = &oracles[o.bot].1;
        let r = &mut per_bot[o.bot];
        r.sessions += 1;
        r.off_tree += o.off_tree;
        let mut found = 0;
        for n in &o.notes {
            if matches!(n.key, NoteKey::Change { .. }) {
                continue;
            }
            match n.confidence {
                Confidence::Confident => {
                    r.confident += 1;
                    let m = oracle.mean(n.key).unwrap_or(0.0);
                    if m * n.direction as f64 > 0.0 {
                        r.agree_sign += 1;
                    }
                    if oracle.notes.get(&n.key) == Some(&n.direction) {
                        r.agree_strict += 1;
                    }
                    if oracle.confident.contains(&(n.key, n.direction)) {
                        found += 1;
                    }
                    if r.example_notes.len() < 6 {
                        r.example_notes.push(n.text.clone());
                    }
                }
                Confidence::SomeEvidence => r.some_evidence += 1,
            }
        }
        if !oracle.confident.is_empty() {
            r.recall += found as f64 / oracle.confident.len() as f64;
        }
        r.switches += o.switches.len();
        r.switches_caught += o.switches.iter().filter(|&&sw| o.changes.iter().any(|&c| c >= sw && c < sw + 40)).count();
        r.changes += o.changes.len();
        r.changes_near_switch += o.changes.iter().filter(|&&c| o.switches.iter().any(|&sw| c >= sw && c < sw + 40)).count();
    }
    for r in per_bot.iter_mut() {
        r.recall /= r.sessions.max(1) as f64;
    }
    let pooled = |f: &dyn Fn(&N1Bot) -> bool| {
        let rows: Vec<&N1Bot> = per_bot.iter().filter(|r| f(r)).collect();
        let c: usize = rows.iter().map(|r| r.confident).sum();
        let s: usize = rows.iter().map(|r| r.agree_sign).sum();
        let st: usize = rows.iter().map(|r| r.agree_strict).sum();
        (c, s as f64 / c.max(1) as f64, st as f64 / c.max(1) as f64)
    };
    let (c_all, p_all, ps_all) = pooled(&|_| true);
    let (c_ho, p_ho, ps_ho) = pooled(&|r| r.set == "held-out");
    let (c_tu, p_tu, ps_tu) = pooled(&|r| r.set == "tuning");
    println!("| bot | sessions | oracle notes (confident) | confident | agree (sign) | agree (strict) | some evidence | recall |");
    println!("| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |");
    for r in &per_bot {
        println!(
            "| {} | {} | {} ({}) | {} | {:.3} | {:.3} | {} | {:.2} |",
            r.bot,
            r.sessions,
            r.oracle_notes,
            r.oracle_confident,
            r.confident,
            r.agree_sign as f64 / r.confident.max(1) as f64,
            r.agree_strict as f64 / r.confident.max(1) as f64,
            r.some_evidence,
            r.recall
        );
    }
    println!("pooled: {c_all} confident notes, precision {p_all:.3} (sign), {ps_all:.3} (strict); held-out {c_ho}: {p_ho:.3} / {ps_ho:.3}; tuning {c_tu}: {p_tu:.3} / {ps_tu:.3}");
    if let Some(sw) = per_bot.iter().find(|r| r.bot == "switcher") {
        println!(
            "switcher: {} of {} switches followed by a change note within 40 hands; {} of {} change notes within 40 hands after a switch",
            sw.switches_caught, sw.switches, sw.changes_near_switch, sw.changes
        );
    }
    let oracle_pages: Vec<serde_json::Value> = oracles
        .iter()
        .map(|(b, _, all)| serde_json::json!({"bot": b, "notes": all.iter().map(|n| (&n.text, n.direction, n.confidence.word(), n.p, n.effect)).collect::<Vec<_>>()}))
        .collect();
    write(
        &a.out,
        &serde_json::json!({
            "config": cfg, "oracle_config": ocfg, "sessions": sessions, "hands": hands, "oracle_hands": oracle_hands,
            "pooled": {"confident": c_all, "precision_sign": p_all, "precision_strict": ps_all,
                       "held_out": {"confident": c_ho, "precision_sign": p_ho, "precision_strict": ps_ho},
                       "tuning": {"confident": c_tu, "precision_sign": p_tu, "precision_strict": ps_tu}},
            "bots": per_bot, "oracles": oracle_pages,
        }),
    );
}

// ---------------------------------------------------------------------------- M2(a)

#[derive(Serialize)]
struct Quantiles {
    n: usize,
    mean_ns: f64,
    p50_ns: f64,
    p99_ns: f64,
    max_ns: f64,
}

fn quantiles(mut x: Vec<f64>) -> Quantiles {
    x.sort_by(f64::total_cmp);
    let n = x.len();
    let q = |p: f64| x[((p * n as f64) as usize).min(n - 1)];
    Quantiles {
        n,
        mean_ns: x.iter().sum::<f64>() / n as f64,
        p50_ns: q(0.5),
        p99_ns: q(0.99),
        max_ns: x[n - 1],
    }
}

#[derive(Serialize)]
struct BenchPoint {
    bot: String,
    hands: usize,
    /// One read a sample (each sample includes the clock's own cost, about 20 ns), and the
    /// mean of 200,000 reads timed together.
    read: Quantiles,
    read_batched_mean_ns: f64,
    adjust: Quantiles,
    update: Quantiles,
    model_bytes: usize,
    /// The model and the spare copy the double buffer keeps.
    player_bytes: usize,
    l5_nodes: usize,
    six_max_bytes: Option<usize>,
    six_max_player_bytes: Option<usize>,
    six_max_l5_nodes: Option<usize>,
}

/// M2(a)'s bounds (plan, section 1.8): p99 of a read, of a range adjustment and of the update
/// after a hand, and the memory a player (heads-up and six-max), the spare copy included. The
/// bench fails (exit code 1) when a point exceeds one, so a later build (F5) sees it at once.
const BOUND_READ_P99_NS: f64 = 1_000.0;
const BOUND_ADJUST_P99_NS: f64 = 100_000.0;
const BOUND_UPDATE_P99_NS: f64 = 5_000_000.0;
const BOUND_HEADS_UP_BYTES: f64 = 3.8e6;
const BOUND_SIX_MAX_BYTES: f64 = 7.4e6;

/// The bounds a point exceeds, as text.
fn exceeded(p: &BenchPoint) -> Vec<String> {
    let mut out = Vec::new();
    let mut check = |what: &str, value: f64, bound: f64| {
        if value > bound {
            out.push(format!("{} {} hands: {what} {value:.0} > {bound:.0}", p.bot, p.hands));
        }
    };
    check("read p99 (ns)", p.read.p99_ns, BOUND_READ_P99_NS);
    check("range adjustment p99 (ns)", p.adjust.p99_ns, BOUND_ADJUST_P99_NS);
    check("update p99 (ns)", p.update.p99_ns, BOUND_UPDATE_P99_NS);
    check("heads-up bytes a player", p.player_bytes as f64, BOUND_HEADS_UP_BYTES);
    if let Some(b) = p.six_max_player_bytes {
        check("six-max bytes a player", b as f64, BOUND_SIX_MAX_BYTES);
    }
    out
}

/// Timing of `f` per call, `n` calls.
fn time_calls(n: usize, mut f: impl FnMut(usize)) -> Vec<f64> {
    let mut out = Vec::with_capacity(n);
    for i in 0..n {
        let t = Instant::now();
        f(i);
        out.push(t.elapsed().as_nanos() as f64);
    }
    out
}

fn bench(a: &Args) {
    let bp = load(a);
    let cfg = ModelConfig::default();
    let total = a.hands.unwrap_or(100_000);
    let marks = [500usize, 10_000, 100_000];
    let mut points = Vec::new();
    for bot in TUNING.iter().filter(|b| a.bots.as_ref().is_none_or(|x| x.iter().any(|y| y == *b))) {
        let mut store = Store::new(Format::HeadsUp, cfg.clone());
        let p = store.add_player();
        let mut six = Store::new(Format::SixMax, cfg.clone());
        let q = six.add_player();
        let mut sc = Scratch::new();
        let mut sc6 = Scratch::new();
        let mut updates: Vec<f64> = Vec::new();
        let mut recent: Vec<HandObs> = Vec::new();
        let mut paths: Vec<ClassPath> = Vec::new();
        let t = Instant::now();
        let mut done = 0usize;
        // Updates made by the last mark: each point's update times are those since it.
        let mut since = 0usize;
        play_session(&bp, bot, 0, total, mix(10473, bot_index(bot)), |h| {
            done = h.index + 1;
            if !h.obs.decisions.is_empty() {
                let t0 = Instant::now();
                store.update(p, h.obs, &mut sc);
                updates.push(t0.elapsed().as_nanos() as f64);
                // Six-max memory: the same hands, spread over the four six-max positions
                // and both player counts (an estimate until six-max σ* exists).
                let mut o6 = h.obs.clone();
                for d in o6.decisions.iter_mut() {
                    d.situation.position = (h.index % 4) as u8;
                    d.situation.multiway = h.index % 3 == 0;
                }
                six.update(q, &o6, &mut sc6);
                for d in &h.obs.decisions {
                    if paths.len() < 4096 {
                        paths.push(d.situation.path(Format::HeadsUp));
                    } else {
                        let k = (h.index * 7919) % 4096;
                        paths[k] = d.situation.path(Format::HeadsUp);
                    }
                }
                if recent.len() < 256 {
                    recent.push(h.obs.clone());
                } else {
                    recent[h.index % 256] = h.obs.clone();
                }
            }
            if marks.contains(&done) || done == total {
                let m = store.snapshot(p);
                let reads = time_calls(200_000, |i| {
                    std::hint::black_box(m.read(std::hint::black_box(&paths[i % paths.len()])));
                });
                let t1 = Instant::now();
                for i in 0..200_000 {
                    std::hint::black_box(m.read(std::hint::black_box(&paths[i % paths.len()])));
                }
                let read_batched_mean_ns = t1.elapsed().as_nanos() as f64 / 200_000.0;
                // Range adjustments: the last decision of recent hands, a full range.
                let mut factors = Vec::new();
                let mut range: Vec<f32> = Vec::new();
                let mut hand_buckets: Vec<u16> = Vec::new();
                let mut strength = Vec::new();
                let spots: Vec<(usize, usize)> = recent
                    .iter()
                    .enumerate()
                    .filter_map(|(i, o)| o.decisions.len().checked_sub(1).map(|t| (i, t)))
                    .collect();
                let adjust = time_calls(50_000, |i| {
                    let (oi, t) = spots[i % spots.len()];
                    let o = &recent[oi];
                    let d = &o.decisions[t];
                    let street = d.situation.street as usize;
                    if i < spots.len() || strength.len() != d.buckets as usize {
                        strength.clear();
                        strength.resize(d.buckets as usize, 0.0);
                        let mut w = vec![0.0; d.buckets as usize];
                        for c in &o.combos {
                            w[c.bucket[street] as usize] += 1.0;
                        }
                        let mut s = vec![0.0; d.buckets as usize];
                        strength_from_weights(&w, &mut s);
                        strength.iter_mut().zip(&s).for_each(|(x, y)| *x = *y as f32);
                        hand_buckets.clear();
                        hand_buckets.extend(o.combos.iter().map(|c| c.bucket[street]));
                        range.clear();
                        range.resize(hand_buckets.len(), 1.0);
                    }
                    let read = m.read(&d.situation.path(Format::HeadsUp));
                    let spot = Spot {
                        actions: o.actions_of(d),
                        sigma: o.sigma_of(d),
                        strength: &strength,
                    };
                    m.adjust_range(&read, &spot, d.taken as usize, &hand_buckets, &mut range, &mut factors);
                    std::hint::black_box(&range);
                });
                let window: Vec<f64> = updates[since..].to_vec();
                since = updates.len();
                let m6 = six.snapshot(q);
                let point = BenchPoint {
                    bot: bot.to_string(),
                    hands: done,
                    read: quantiles(reads),
                    read_batched_mean_ns,
                    adjust: quantiles(adjust),
                    update: quantiles(window),
                    model_bytes: m.bytes(),
                    player_bytes: 2 * m.bytes(),
                    l5_nodes: m.l5.len(),
                    six_max_bytes: Some(m6.bytes()),
                    six_max_player_bytes: Some(2 * m6.bytes()),
                    six_max_l5_nodes: Some(m6.l5.len()),
                };
                eprintln!(
                    "{bot} {done}: read p99 {:.0} ns, adjust p99 {:.1} µs, update p99 {:.2} ms, {:.2} MB a player ({} L5), six-max {:.2} MB ({} L5); {:.0} s",
                    point.read.p99_ns,
                    point.adjust.p99_ns / 1e3,
                    point.update.p99_ns / 1e6,
                    point.player_bytes as f64 / 1e6,
                    point.l5_nodes,
                    point.six_max_player_bytes.unwrap() as f64 / 1e6,
                    point.six_max_l5_nodes.unwrap(),
                    t.elapsed().as_secs_f64()
                );
                points.push(point);
            }
        });
    }
    println!("| bot | hands | read p50 / p99 (ns) | read, batched mean (ns) | adjust p50 / p99 (µs) | update p50 / p99 (ms) | heads-up MB a player | six-max MB a player (estimate) |");
    println!("| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |");
    for p in &points {
        println!(
            "| {} | {} | {:.0} / {:.0} | {:.0} | {:.1} / {:.1} | {:.2} / {:.2} | {:.2} | {:.2} |",
            p.bot,
            p.hands,
            p.read.p50_ns,
            p.read.p99_ns,
            p.read_batched_mean_ns,
            p.adjust.p50_ns / 1e3,
            p.adjust.p99_ns / 1e3,
            p.update.p50_ns / 1e6,
            p.update.p99_ns / 1e6,
            p.player_bytes as f64 / 1e6,
            p.six_max_player_bytes.unwrap_or(0) as f64 / 1e6
        );
    }
    let failures: Vec<String> = points.iter().flat_map(exceeded).collect();
    let bounds = serde_json::json!({
        "read_p99_ns": BOUND_READ_P99_NS, "adjust_p99_ns": BOUND_ADJUST_P99_NS, "update_p99_ns": BOUND_UPDATE_P99_NS,
        "heads_up_bytes": BOUND_HEADS_UP_BYTES, "six_max_bytes": BOUND_SIX_MAX_BYTES,
    });
    write(
        &a.out,
        &serde_json::json!({"config": cfg, "points": points, "bounds": bounds, "pass": failures.is_empty(), "exceeded": failures}),
    );
    if failures.is_empty() {
        println!("M2(a): every bound holds");
    } else {
        println!("M2(a): FAIL, bounds exceeded:");
        for f in &failures {
            println!("  {f}");
        }
        std::process::exit(1);
    }
}

fn main() {
    let a = args();
    match a.cmd.as_str() {
        "m1" => m1(&a),
        "n1" => n1(&a),
        "bench" => bench(&a),
        _ => {
            eprintln!("usage: oppmodel m1|n1|bench --bp <strategy.bps> --tables <dir> --out <file.json> [--sessions N] [--hands N] [--oracle-hands N] [--bots a,b]");
            std::process::exit(2);
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn q(p99_ns: f64) -> Quantiles {
        Quantiles { n: 1, mean_ns: p99_ns, p50_ns: p99_ns, p99_ns, max_ns: p99_ns }
    }

    #[test]
    fn the_bench_names_every_bound_a_point_exceeds() {
        let mut p = BenchPoint {
            bot: "tag".into(),
            hands: 500,
            read: q(150.0),
            read_batched_mean_ns: 60.0,
            adjust: q(40_000.0),
            update: q(4_400_000.0),
            model_bytes: 370_000,
            player_bytes: 740_000,
            l5_nodes: 300,
            six_max_bytes: Some(800_000),
            six_max_player_bytes: Some(1_600_000),
            six_max_l5_nodes: Some(1_000),
        };
        assert!(exceeded(&p).is_empty());
        p.update = q(5_100_000.0);
        p.six_max_player_bytes = Some(8_000_000);
        let e = exceeded(&p);
        assert_eq!(e.len(), 2, "{e:?}");
        assert!(e[0].contains("update p99") && e[1].contains("six-max bytes"), "{e:?}");
    }
}
