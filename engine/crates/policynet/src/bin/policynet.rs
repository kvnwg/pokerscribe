//! N1's matches (docs/research/runs/n1/PREREG.md, sections 9, 11, 12):
//!
//! ```text
//! policynet h2h --candidate MIX --opponent BP.bps|builtin:NAME --deals N --seed S [--threads T]
//!               [--game hu20] [--tables DIR] [--latency] [--out FILE]
//! policynet lbr --strategy MIX|blueprint:BP.bps --settings fcpa14,b56_14 --hands N --seed S
//!               [--game hu20] [--tables DIR] [--threads T] [--deals DIR] [--label L] [--out FILE]
//! policynet minus A.deals B.deals
//! ```
//!
//! `MIX` is a mixture spec (`.json`: game and networks with weights) or one network file
//! (`--game` then names its game). `h2h` plays the candidate against the tabular blueprint,
//! duplicate, all-in equity as the arena scores it, no AIVAT; with `--latency` it times every
//! decision the candidate makes (p50, p95, p99, worst). `lbr` is `blueprint lbr`'s
//! measurement (`blueprint::lbr_match`, the same deals for any strategy) against a mixture or
//! a blueprint, saving each deal's result for the paired difference `minus` reads. Each
//! command prints one JSON line (and appends it to `--out`).

use std::collections::HashMap;
use std::fs;
use std::path::{Path, PathBuf};
use std::sync::atomic::{AtomicU64, Ordering};
use std::sync::{Arc, Mutex};
use std::time::Instant;

use arena::{Agent, MatchConfig, Player, View};
use blueprint::gate::lbr_setting;
use blueprint::{lbr_match, Blueprint, Deals, Load};
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card};
use policynet::Mixture;
use serde_json::json;

struct Args(HashMap<String, String>, Vec<String>);

impl Args {
    fn parse(argv: &[String]) -> Result<Args, String> {
        let mut map = HashMap::new();
        let mut rest = Vec::new();
        let mut i = 0;
        while i < argv.len() {
            if let Some(k) = argv[i].strip_prefix("--") {
                if k == "latency" {
                    map.insert(k.to_string(), "1".to_string());
                    i += 1;
                    continue;
                }
                let v = argv
                    .get(i + 1)
                    .ok_or_else(|| format!("--{k} needs a value"))?;
                map.insert(k.to_string(), v.clone());
                i += 2;
            } else {
                rest.push(argv[i].clone());
                i += 1;
            }
        }
        Ok(Args(map, rest))
    }

    fn get(&self, k: &str) -> Option<&str> {
        self.0.get(k).map(String::as_str)
    }

    fn need(&self, k: &str) -> Result<&str, String> {
        self.get(k).ok_or_else(|| format!("--{k} is needed"))
    }

    fn num<T: std::str::FromStr>(&self, k: &str, default: T) -> Result<T, String> {
        match self.get(k) {
            None => Ok(default),
            Some(v) => v.parse().map_err(|_| format!("--{k}: not a number: {v:?}")),
        }
    }
}

fn emit(out: Option<&str>, line: &serde_json::Value) -> Result<(), String> {
    println!("{line}");
    if let Some(p) = out {
        use std::io::Write;
        let mut f = fs::OpenOptions::new()
            .create(true)
            .append(true)
            .open(p)
            .map_err(|e| format!("{p}: {e}"))?;
        writeln!(f, "{line}").map_err(|e| e.to_string())?;
    }
    Ok(())
}

fn blueprint(
    path: &str,
    tables: Option<&Path>,
) -> Result<Arc<Blueprint<Arc<blueprint::Buckets>>>, String> {
    Blueprint::open(Path::new(path), tables, Load::Read)
        .map(Arc::new)
        .map_err(|e| format!("{path}: {e}"))
}

/// A player that times each decision of the one it wraps (microseconds).
struct Timed {
    inner: Box<dyn Player>,
    times: Arc<Mutex<Vec<f64>>>,
}

impl Player for Timed {
    fn begin_hand(&mut self, view: &View<'_>) {
        self.inner.begin_hand(view)
    }

    fn act(&mut self, view: &View<'_>) -> Action {
        let t = Instant::now();
        let a = self.inner.act(view);
        let us = t.elapsed().as_secs_f64() * 1e6;
        self.times.lock().unwrap().push(us);
        a
    }

    fn end_hand(&mut self, view: &View<'_>) {
        self.inner.end_hand(view)
    }
}

/// The process's CPU time so far (user and system, seconds), from /proc on Linux; None
/// elsewhere. Clock ticks of 1/100 s, Linux's USER_HZ.
fn cpu_seconds() -> Option<f64> {
    let stat = fs::read_to_string("/proc/self/stat").ok()?;
    // Fields after the command name (which may hold spaces) start after the last ')'.
    let rest = &stat[stat.rfind(')')? + 2..];
    let f: Vec<&str> = rest.split_whitespace().collect();
    let utime: f64 = f.get(11)?.parse().ok()?;
    let stime: f64 = f.get(12)?.parse().ok()?;
    Some((utime + stime) / 100.0)
}

fn percentile(sorted: &[f64], q: f64) -> f64 {
    if sorted.is_empty() {
        return f64::NAN;
    }
    let i = ((q * sorted.len() as f64).ceil() as usize).clamp(1, sorted.len()) - 1;
    sorted[i]
}

fn h2h(a: &Args) -> Result<(), String> {
    let mix = Arc::new(Mixture::load(
        Path::new(a.need("candidate")?),
        a.get("game"),
    )?);
    let tables = a.get("tables").map(PathBuf::from);
    let spec = a.need("opponent")?;
    // `builtin:<name>`: one of the arena's test agents (the harness's tests; never a result).
    let opponent = if let Some(name) = spec.strip_prefix("builtin:") {
        arena::bots::builtin(name).ok_or_else(|| format!("no arena test agent {name:?}"))?
    } else {
        let bp = blueprint(spec, tables.as_deref())?;
        if bp.game().config().stack != mix.game.stack || bp.game().config().big_blind != 100 {
            return Err(format!(
                "the blueprint plays {} chips at big blind {}, the candidate {} chips at 100",
                bp.game().config().stack,
                bp.game().config().big_blind,
                mix.game.stack
            ));
        }
        blueprint::seat::answering_agent("blueprint", bp)
    };
    let stack_bb = mix.game.stack / 100;
    let times = Arc::new(Mutex::new(Vec::new()));
    let candidate = if a.get("latency").is_some() {
        let inner = mix.agent("candidate");
        let t = Arc::clone(&times);
        Agent::new("candidate", move || {
            Box::new(Timed {
                inner: inner.player(),
                times: Arc::clone(&t),
            })
        })
    } else {
        mix.agent("candidate")
    };
    let mut config = MatchConfig::new(&[0, 1], a.num("deals", 20_000)?, a.num("seed", 1)?);
    config.stack = mix.game.stack;
    config.threads = a.num("threads", 1)?;
    config.first_deal = a.num("first-deal", 0)?;
    let start = Instant::now();
    let cpu0 = cpu_seconds();
    let report = arena::run_match(&config, &[candidate, opponent]).map_err(|e| e.to_string())?;
    let seconds = start.elapsed().as_secs_f64();
    let cpu = cpu_seconds().zip(cpu0).map(|(b, a)| b - a);
    let me = &report.results[0];
    let mut line = json!({
        "command": "h2h",
        "candidate": a.need("candidate")?,
        "networks": mix.len(),
        "opponent": a.need("opponent")?,
        "stack_bb": stack_bb,
        "deals": config.deals,
        "first_deal": config.first_deal,
        "hands": report.hands,
        "seed": config.seed,
        "bb_per_100": me.bb_per_100,
        "se": me.se,
        "actual_bb_per_100": me.actual_bb_per_100,
        "illegal_actions": me.illegal_actions,
        "opponent_illegal_actions": report.results[1].illegal_actions,
        "threads": config.threads,
        "seconds": seconds,
        "cpu_seconds": cpu,
    });
    if a.get("latency").is_some() {
        let mut t = times.lock().unwrap().clone();
        t.sort_by(|x, y| x.partial_cmp(y).unwrap());
        line["latency_us"] = json!({
            "decisions": t.len(),
            "p50": percentile(&t, 0.50),
            "p95": percentile(&t, 0.95),
            "p99": percentile(&t, 0.99),
            "worst": t.last().copied(),
            "mean": t.iter().sum::<f64>() / t.len().max(1) as f64,
            "fallbacks": 0,
            "deadline_violations": null,
            "guard": "none: no time limit (research phase)",
        });
    }
    emit(a.get("out"), &line)
}

/// A strategy that counts its decisions and those after a bet off the candidate's menu.
struct Counted<'a> {
    inner: &'a dyn Strategy,
    menus: &'a abstract_game::Menus,
    decisions: AtomicU64,
    off_menu: AtomicU64,
}

impl Strategy for Counted<'_> {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        self.decisions.fetch_add(1, Ordering::Relaxed);
        if off_menu_before(public, self.menus) {
            self.off_menu.fetch_add(1, Ordering::Relaxed);
        }
        self.inner.action_probs(public, hole, out)
    }

    fn action_prob_for_range(
        &self,
        public: &PublicState<'_>,
        action: Action,
        hands: &[[Card; 2]],
        out: &mut [f64],
    ) {
        self.inner.action_prob_for_range(public, action, hands, out)
    }
}

/// Whether some earlier action of the hand was not one the menu offers where it was taken.
fn off_menu_before(public: &PublicState<'_>, menus: &abstract_game::Menus) -> bool {
    let config = nlhe::Config::new(
        public.starting_stacks(),
        public.small_blind(),
        public.big_blind(),
        public.ante(),
        public.button(),
    )
    .expect("a table");
    let mut s = nlhe::State::from_seed(&config, 1);
    let mut acts = Vec::new();
    for m in public.history() {
        acts.clear();
        menus.actions(&s, &mut acts);
        if !acts.contains(&m.action) {
            return true;
        }
        s.apply(m.action).expect("legal");
    }
    false
}

fn lbr(a: &Args) -> Result<(), String> {
    let spec = a.need("strategy")?;
    let tables = a.get("tables").map(PathBuf::from);
    let hands: u64 = a.num("hands", 20_000)?;
    let seed: u64 = a.num("seed", 1)?;
    let threads: usize = a.num("threads", 1)?;
    let label = a.get("label").unwrap_or(spec).to_string();
    let pool = rayon::ThreadPoolBuilder::new()
        .num_threads(threads)
        .build()
        .map_err(|e| e.to_string())?;
    let (strategy, stack, extra): (Box<dyn Strategy>, u32, serde_json::Value) =
        if let Some(path) = spec.strip_prefix("blueprint:") {
            let bp = blueprint(path, tables.as_deref())?;
            let stack = bp.game().config().stack;
            (
                Box::new(ArcStrategy(bp)),
                stack,
                json!({"kind": "blueprint"}),
            )
        } else {
            let m = Mixture::load(Path::new(spec), a.get("game"))?;
            let stack = m.game.stack;
            let extra = json!({"kind": "mixture", "networks": m.len(), "weights": m.weights()});
            (Box::new(m), stack, extra)
        };
    let menus = match a.get("game") {
        Some(g) => {
            policynet::HuGame::named(g)
                .ok_or("--game: pf20, pf10, hu20, hu10")?
                .menus
        }
        None => abstract_game::Menus::small(),
    };
    for short in a.get("settings").unwrap_or("fcpa14").split(',') {
        let (name, config) =
            lbr_setting(short).ok_or_else(|| format!("unknown LBR setting {short:?}"))?;
        let counted = Counted {
            inner: strategy.as_ref(),
            menus: &menus,
            decisions: AtomicU64::new(0),
            off_menu: AtomicU64::new(0),
        };
        let table = lbr::MatchConfig {
            stack,
            ..lbr::MatchConfig::acpc(hands, seed)
        };
        let start = Instant::now();
        let cpu0 = cpu_seconds();
        let deals = pool.install(|| lbr_match(&counted, &config, &table));
        let seconds = start.elapsed().as_secs_f64();
        let cpu = cpu_seconds().zip(cpu0).map(|(b, a)| b - a);
        let r = deals.result();
        let saved = match a.get("deals") {
            Some(dir) => {
                fs::create_dir_all(dir).map_err(|e| e.to_string())?;
                let file: String = label
                    .chars()
                    .map(|c| {
                        if c.is_ascii_alphanumeric() || c == '-' {
                            c
                        } else {
                            '_'
                        }
                    })
                    .collect();
                let path = Path::new(dir).join(format!("{file}.{short}.s{seed}.deals"));
                deals.save(&path).map_err(|e| e.to_string())?;
                Some(path)
            }
            None => None,
        };
        let decisions = counted.decisions.load(Ordering::Relaxed);
        let line = json!({
            "command": "lbr",
            "strategy": label,
            "setting": short,
            "setting_name": name,
            "stack_bb": stack / 100,
            "hands": r.hands,
            "seed": seed,
            "bb_per_100": r.bb_per_100,
            "std_err": r.std_err,
            "button_bb_per_100": r.button_bb_per_100,
            "big_blind_bb_per_100": r.big_blind_bb_per_100,
            "seconds": seconds,
            "cpu_seconds": cpu,
            "threads": threads,
            "hands_per_second": r.hands as f64 / seconds,
            "decisions": decisions,
            "off_menu_share": if decisions > 0 { counted.off_menu.load(Ordering::Relaxed) as f64 / decisions as f64 } else { 0.0 },
            "deals_file": saved,
            "extra": extra,
        });
        emit(a.get("out"), &line)?;
    }
    Ok(())
}

struct ArcStrategy(Arc<Blueprint<Arc<blueprint::Buckets>>>);

impl Strategy for ArcStrategy {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        self.0.action_probs(public, hole, out)
    }

    fn action_prob_for_range(
        &self,
        public: &PublicState<'_>,
        action: Action,
        hands: &[[Card; 2]],
        out: &mut [f64],
    ) {
        self.0.action_prob_for_range(public, action, hands, out)
    }
}

fn minus(a: &Args) -> Result<(), String> {
    let [x, y] =
        a.1.get(1..3)
            .and_then(|s| <[String; 2]>::try_from(s.to_vec()).ok())
            .ok_or("minus A.deals B.deals")?;
    let da = Deals::load(Path::new(&x)).map_err(|e| format!("{x}: {e}"))?;
    let db = Deals::load(Path::new(&y)).map_err(|e| format!("{y}: {e}"))?;
    let (d, se) = da.minus(&db)?;
    emit(
        a.get("out"),
        &json!({"command": "minus", "a": x, "b": y, "a_bb_per_100": da.result().bb_per_100,
                "b_bb_per_100": db.result().bb_per_100, "difference": d, "se": se,
                "deals": da.won.len(), "seed": da.seed}),
    )
}

fn main() {
    let argv: Vec<String> = std::env::args().skip(1).collect();
    let result = Args::parse(&argv).and_then(|a| match a.1.first().map(String::as_str) {
        Some("h2h") => h2h(&a),
        Some("lbr") => lbr(&a),
        Some("minus") => minus(&a),
        _ => Err("policynet h2h | lbr | minus (see the file's header)".into()),
    });
    if let Err(e) = result {
        eprintln!("policynet: {e}");
        std::process::exit(1);
    }
}
