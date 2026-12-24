//! The spot bank's command line (README.md).
//!
//! ```text
//! bank harvest --agent FILE --hands N [--seed S] [--first F] [--bots tag,mixed,tag,mixed,random]
//!              [--tables DIR] [--sample N] [--classes on-tree,...] [--tally TALLY.json]
//!              [--uniform N] [--strata STRATA.json] [--strata-menu six-lean]
//!              --out CANDIDATES.jsonl
//! bank build --candidates FILE[,FILE...] --quotas all-in-read:r2=8,... [--tries N] [--threads T] --out DIR
//! bank solve --spot FILE
//! bank check --agent SPEC [--bank DIR] [--tables DIR] [--load map]
//! bank menu --candidates FILE[,FILE...] --per t2=40,r2=40,r3=40 [--seed S] [--threads T] \
//!           [--shard K/N] --out RESULTS.jsonl [--solved SPOTS.jsonl]
//! bank menu --candidates FILE[,FILE...] --per ... [--seed S] --list SAMPLE.jsonl
//! bank menu --summary RESULTS.jsonl[,...]
//! bank buckets --solved SPOTS.jsonl[,...] --tables DIR [--out RESULTS.jsonl] [--json GROUPS.json]
//! bank errors --candidates FILE[,FILE...] --per r2-raised-on=40,... --tables DIR [--seed S] \
//!             [--threads T] [--menu six-lean] [--only bucket,menu,translation] [--shard K/N] \
//!             [--keep 3] [--turn-max-iterations N] [--multi-stages N,N,...] \
//!             --out RESULTS.jsonl [--solved SPOTS.jsonl]
//! bank errors --candidates FILE[,FILE...] --per ... [--seed S] [--menu six-lean] --list SAMPLE.jsonl
//! bank errors --summary RESULTS.jsonl[,...] [--strata STRATA.json[,...]] [--json SUMMARY.json]
//! ```
//!
//! `harvest` plays a table blueprint (a lab file with its `lab.json`, or a real one with its
//! bucket tables) against bots of the training set (ROADMAP 2.6: the arena's `random`,
//! `minraise`, `raise`, `mixed` and `tag`; never a development or sealed opponent) and writes
//! every candidate spot, one JSON a line. With `raise` or `minraise` in most seats nearly
//! every pot is all in before the flop and no spot is found. `build` solves candidates stratum by stratum and keeps the spots where the play they
//! were found with loses more than the tolerance. `check` scores any agent (`lbr6`'s names:
//! `blueprint:FILE`, `agent:tag`, `call`, ...) on every spot of the bank and exits with 1 when
//! a spot's EV loss is over its tolerance: the bank's regression test for an agent version.
//! A loss within twice the reference's value drift of the tolerance is marked marginal.
//! `menu` solves the on-tree candidates a harvest sampled (`--sample`) and writes each
//! one's menu error (`bank::menu`), appending to its output and skipping spots already in
//! it; with `--shard K/N` only shard K of N of the sample, merged by a run without `--shard`
//! on the shards' outputs put in one file (`bank::sample`); with `--list` it writes the
//! sample's spots in order (stratum, place, id, the hands of each range) and solves nothing;
//! with `--summary` it prints the menu error by group and by the sizes it credits.
//! `buckets` reads the spots `menu` solved (its `--solved` file) and prints the card-bucket
//! error by group (`bank::bucket`), with the blueprint's tables (`--tables`), and the check
//! that the recorded play agrees inside every bucket.
//! `harvest --uniform N` keeps one in N of all the blueprint's turn and river decisions a
//! reference can solve, whatever their class, and `--strata` writes every such decision's
//! count by stratum (`bank::errors::Attributes::stratum`, against `--strata-menu`) with the
//! hands played. `errors` measures ROADMAP S0.3's three abstraction errors
//! (`bank::errors`) on a sample of candidates by stratum, as `menu` walks its sample (the same
//! order, shards, appending and skipping); `--list` writes the sample and solves nothing;
//! `--summary` prints each error by stratum, and in bb/100 with the harvests' strata files.

use std::collections::{BTreeMap, HashMap, HashSet};
use std::io::{BufRead, Write};
use std::path::{Path, PathBuf};
use std::sync::Arc;
use std::time::Instant;

use bank::bank::{build, load, parse_quotas, save, street_letter};
use bank::bucket::{bucket_error, BucketError};
use bank::errors::{measure, totals, Context, SpotErrors};
use bank::harvest::{harvest, Harvest, StratumTally};
use bank::menu::{menu_error, summarize, MenuError};
use bank::reference::value_drift;
use bank::sample::{by_seed, order_key, walk, walk_order, Shard};
use bank::{agent_loss, recorded_loss, reference_loss, Class, Settings, Spot};
use blueprint::{Load, StrategyFile, TableBlueprint};
use lbr::Strategy;

/// The arena's bots in the training set (ROADMAP 2.6).
const TRAINING_BOTS: [&str; 5] = ["random", "minraise", "raise", "mixed", "tag"];

fn args() -> (String, HashMap<String, String>) {
    let mut it = std::env::args().skip(1);
    let command = it.next().unwrap_or_default();
    let mut map = HashMap::new();
    while let Some(k) = it.next() {
        let key = k.trim_start_matches("--").to_string();
        let value = it
            .next()
            .unwrap_or_else(|| fail(&format!("--{key} needs a value")));
        map.insert(key, value);
    }
    (command, map)
}

fn fail(msg: &str) -> ! {
    eprintln!("bank: {msg}");
    std::process::exit(2)
}

fn get<'a>(a: &'a HashMap<String, String>, k: &str) -> &'a str {
    a.get(k)
        .map(|s| s.as_str())
        .unwrap_or_else(|| fail(&format!("--{k} is needed")))
}

fn num<T: std::str::FromStr>(a: &HashMap<String, String>, k: &str, default: T) -> T {
    a.get(k).map_or(default, |s| {
        s.parse()
            .unwrap_or_else(|_| fail(&format!("--{k}: {s:?} is not a number")))
    })
}

fn load_mode(a: &HashMap<String, String>) -> Load {
    match a.get("load").map(|s| s.as_str()) {
        None | Some("read") => Load::Read,
        Some("map") => Load::Map,
        Some(x) => fail(&format!("--load {x}: read or map")),
    }
}

fn main() {
    let (command, a) = args();
    match command.as_str() {
        "harvest" => run_harvest(&a),
        "build" => run_build(&a),
        "solve" => run_solve(&a),
        "check" => run_check(&a),
        "menu" if a.contains_key("summary") => run_menu_summary(&a),
        "menu" => run_menu(&a),
        "buckets" => run_buckets(&a),
        "errors" if a.contains_key("summary") => run_errors_summary(&a),
        "errors" => run_errors(&a),
        _ => fail("a command: harvest, build, solve, check, menu, buckets or errors"),
    }
}

fn run_harvest(a: &HashMap<String, String>) {
    let path = PathBuf::from(get(a, "agent"));
    let config = Harvest {
        hands: num(a, "hands", 1000u64),
        seed: num(a, "seed", 1u64),
        first: num(a, "first", 0u64),
        sample: num(a, "sample", 0u64),
        uniform: num(a, "uniform", 0u64),
        strata_menu: (a.contains_key("uniform") || a.contains_key("strata")).then(|| {
            a.get("strata-menu")
                .map_or("six-lean", |s| s.as_str())
                .to_string()
        }),
        ..Harvest::default()
    };
    let bots: Vec<(String, Arc<dyn Strategy>)> = a
        .get("bots")
        .map_or("tag,mixed,tag,mixed,random", |s| s.as_str())
        .split(',')
        .map(|name| {
            if !TRAINING_BOTS.contains(&name) {
                fail(&format!(
                    "{name:?} is not one of the training set's bots {TRAINING_BOTS:?}"
                ));
            }
            let agent = arena::bots::builtin(name)
                .unwrap_or_else(|| fail(&format!("no arena bot {name:?}")));
            (
                name.to_string(),
                Arc::new(lbr6::AgentStrategy::new(agent)) as Arc<dyn Strategy>,
            )
        })
        .collect();
    if bots.len() != config.players - 1 {
        fail(&format!(
            "{} bots for {} other seats",
            bots.len(),
            config.players - 1
        ));
    }
    let out = std::fs::File::create(get(a, "out")).unwrap_or_else(|e| fail(&e.to_string()));
    let mut out = std::io::BufWriter::new(out);
    let name = path
        .file_name()
        .and_then(|n| n.to_str())
        .unwrap_or("blueprint")
        .to_string();
    let header = StrategyFile::read_header(&path).unwrap_or_else(|e| fail(&e.to_string()));
    let t0 = Instant::now();
    let classes: Option<Vec<Class>> = a.get("classes").map(|list| {
        list.split(',')
            .map(|c| Class::named(c).unwrap_or_else(|| fail(&format!("no class {c:?}"))))
            .collect()
    });
    let mut write = |s: Spot| {
        if classes.as_ref().is_some_and(|cs| !cs.contains(&s.class)) {
            return;
        }
        let line = serde_json::to_string(&s).expect("a spot serializes");
        writeln!(out, "{line}").expect("written");
    };
    let counts = if header.table.is_some() {
        let tables = a.get("tables").map(Path::new);
        let bp = TableBlueprint::open(&path, tables, load_mode(a))
            .unwrap_or_else(|e| fail(&e.to_string()));
        harvest(&bp, &name, &bots, &config, &mut write)
    } else {
        let bp = lbr6::lab::open(&path, load_mode(a)).unwrap_or_else(|e| fail(&e.to_string()));
        harvest(&bp, &format!("lab:{name}"), &bots, &config, &mut write)
    };
    drop(write);
    out.flush().expect("flushed");
    eprintln!(
        "{} hands in {:.0} s: {} decisions on the turn or river; kept {:?} (all-in-read, off-tree, limp-read, on-tree), no reference {:?}, empty range {}",
        counts.hands,
        t0.elapsed().as_secs_f64(),
        counts.late_decisions,
        counts.kept,
        counts.unsolvable,
        counts.empty_range
    );
    if let Some(path) = a.get("tally") {
        let text = serde_json::to_string_pretty(&counts.menu).expect("a tally serializes");
        std::fs::write(path, text + "\n").unwrap_or_else(|e| fail(&e.to_string()));
    }
    if let Some(path) = a.get("strata") {
        let strata = StrataFile {
            agent: name.clone(),
            seed: config.seed,
            first: config.first,
            hands: counts.hands,
            late_decisions: counts.late_decisions,
            menu: config.strata_menu.clone().unwrap_or_default(),
            strata: counts.strata.clone(),
        };
        let text = serde_json::to_string_pretty(&strata).expect("strata serialize");
        std::fs::write(path, text + "\n").unwrap_or_else(|e| fail(&e.to_string()));
    }
}

/// A harvest's decisions by stratum (`harvest --strata`).
#[derive(serde::Serialize, serde::Deserialize)]
struct StrataFile {
    agent: String,
    seed: u64,
    first: u64,
    hands: u64,
    late_decisions: u64,
    menu: String,
    strata: BTreeMap<String, StratumTally>,
}

fn read_candidates(list: &str) -> Vec<Spot> {
    let mut out = Vec::new();
    for path in list.split(',') {
        let f = std::fs::File::open(path).unwrap_or_else(|e| fail(&format!("{path}: {e}")));
        for line in std::io::BufReader::new(f).lines() {
            let line = line.unwrap_or_else(|e| fail(&e.to_string()));
            if line.trim().is_empty() {
                continue;
            }
            out.push(serde_json::from_str(&line).unwrap_or_else(|e| fail(&format!("{path}: {e}"))));
        }
    }
    out
}

fn settings(a: &HashMap<String, String>) -> Settings {
    let mut s = Settings {
        threads: num(a, "threads", 4usize),
        ..Settings::default()
    };
    if let Some(list) = a.get("multi-stages") {
        s.multi_stages = list
            .split(',')
            .map(|x| {
                x.parse()
                    .unwrap_or_else(|_| fail(&format!("--multi-stages: {x:?} is not a number")))
            })
            .collect();
    }
    s
}

fn run_build(a: &HashMap<String, String>) {
    let candidates = read_candidates(get(a, "candidates"));
    let quotas = parse_quotas(get(a, "quotas")).unwrap_or_else(|e| fail(&e));
    let tries = num(a, "tries", 40usize);
    let settings = settings(a);
    let out_dir = PathBuf::from(get(a, "out"));
    std::fs::create_dir_all(&out_dir).unwrap_or_else(|e| fail(&e.to_string()));
    let t0 = Instant::now();
    let (spots, strata) = build(&candidates, &quotas, tries, &settings, |spot, res| {
        let r = spot.reference.as_ref();
        // Each kept spot is written as it is found, so a long build that stops keeps them;
        // the index is written at the end.
        if let (Ok(loss), Some(r)) = (res, r) {
            if loss.over(r) && !loss.marginal(r) {
                let text = serde_json::to_string(spot).expect("a spot serializes");
                std::fs::write(out_dir.join(format!("{}.json", spot.id)), text + "\n")
                    .unwrap_or_else(|e| fail(&e.to_string()));
            }
        }
        match res {
            Ok(loss) => eprintln!(
                "{:>7.1} s  {}  {} {:>5.1} s  teacher {:.3}%  drift {:.3}%  tolerance {:.2}%  recorded loss {:.2}%{}",
                t0.elapsed().as_secs_f64(),
                spot.id,
                r.map_or("", |r| r.solver.as_str()),
                r.map_or(0.0, |r| r.seconds),
                100.0 * r.map_or(0.0, |r| r.teacher_error),
                100.0 * r.map_or(0.0, |r| r.value_drift),
                100.0 * r.map_or(0.0, |r| r.tolerance),
                100.0 * loss.share,
                match r {
                    Some(r) if loss.over(r) && loss.marginal(r) => "  marginal",
                    Some(r) if loss.over(r) => "  KEPT",
                    _ => "",
                }
            ),
            Err(e) => eprintln!("{:>7.1} s  {}  failed: {e}", t0.elapsed().as_secs_f64(), spot.id),
        }
    });
    let made = format!(
        "bank build --candidates {} --quotas {} --tries {tries}",
        get(a, "candidates")
            .split(',')
            .map(|p| Path::new(p)
                .file_name()
                .and_then(|n| n.to_str())
                .unwrap_or(p))
            .collect::<Vec<_>>()
            .join(","),
        get(a, "quotas")
    );
    save(&out_dir, &spots, &strata, &made).unwrap_or_else(|e| fail(&e));
    for st in &strata {
        eprintln!(
            "{}: {} candidates, {} solved, {} failed, {} over tolerance ({} marginal), kept {} of {}",
            st.name, st.candidates, st.solved, st.failed, st.over, st.marginal, st.kept, st.keep
        );
    }
}

fn run_solve(a: &HashMap<String, String>) {
    let path = get(a, "spot");
    let text = std::fs::read_to_string(path).unwrap_or_else(|e| fail(&e.to_string()));
    let mut spot: Spot = serde_json::from_str(&text).unwrap_or_else(|e| fail(&e.to_string()));
    let r = bank::solve(&spot, &settings(a)).unwrap_or_else(|e| fail(&e));
    println!(
        "{}: {} {} iterations, {:.1} s, pot {:.2} bb, NashConv {:.4} bb ({:.3}% of the pot), value drift {:.3}%, tolerance {:.2}%",
        spot.id,
        r.solver,
        r.iterations,
        r.seconds,
        r.pot_bb,
        r.nash_conv_bb,
        100.0 * r.teacher_error,
        100.0 * r.value_drift,
        100.0 * r.tolerance
    );
    println!(
        "  actions {:?}; the reference's own loss {:.3}% of the pot",
        r.actions,
        100.0 * reference_loss(&r) / r.pot_bb
    );
    if let Some(stored) = &spot.reference {
        let moved = value_drift(&r.hands, &stored.hands, stored.pot_bb);
        println!(
            "  against the stored reference: values moved {:.4}% of the pot (twice its drift {:.4}%)",
            100.0 * moved,
            200.0 * stored.value_drift
        );
    }
    spot.reference = Some(r);
    if spot.recorded.is_some() {
        let loss = recorded_loss(&spot).unwrap_or_else(|e| fail(&e));
        println!(
            "  recorded play: loss {:.4} bb, {:.3}% of the pot",
            loss.bb,
            100.0 * loss.share
        );
    }
}

fn run_check(a: &HashMap<String, String>) {
    let dir = a
        .get("bank")
        .map_or_else(bank::bank::bank_dir, PathBuf::from);
    let spots = load(&dir).unwrap_or_else(|e| fail(&e));
    let spec = get(a, "agent");
    let tables = a.get("tables").map(Path::new);
    // LBR6's own names with this command's --tables and --load; any other name of the list (the
    // searchers) with its own options.
    let own = arena::names::entry(arena::names::from_lbr6(spec))
        .is_none_or(|e| e.lbr6.as_deref() == Some("lbr6"));
    let strategy = if own {
        lbr6::opponent(spec, tables, load_mode(a)).map(|o| o.strategy)
    } else {
        search::agents::strategy(spec).map(|o| o.strategy)
    }
    .unwrap_or_else(|e| fail(&e));
    let mut over = 0;
    println!(
        "{:<44} {:>3} {:>9} {:>9} {:>9} {:>9} {:>7}",
        "spot", "", "loss %", "tol. %", "drift %", "loss bb", "mapped"
    );
    for spot in &spots {
        let r = spot
            .reference
            .as_ref()
            .expect("a bank spot has its reference");
        let loss = agent_loss(spot, strategy.as_ref()).unwrap_or_else(|e| fail(&e));
        let bad = loss.over(r);
        over += bad as usize;
        println!(
            "{:<44} {}{} {:>9.3} {:>9.3} {:>9.3} {:>9.4} {:>7.3}{}{}",
            spot.id,
            street_letter(spot.street()),
            spot.players(),
            100.0 * loss.share,
            100.0 * r.tolerance,
            100.0 * r.value_drift,
            loss.bb,
            loss.mapped,
            if bad { "  OVER" } else { "" },
            if loss.marginal(r) { " (marginal)" } else { "" }
        );
    }
    println!(
        "{spec}: {over} of {} spots over their tolerance",
        spots.len()
    );
    if over > 0 {
        std::process::exit(1);
    }
}

/// A stratum's name for the menu error: street letter and players (`t2`, `r2`, `r3`).
fn run_menu(a: &HashMap<String, String>) {
    let candidates = read_candidates(get(a, "candidates"));
    let mut per: BTreeMap<String, usize> = BTreeMap::new();
    for item in get(a, "per").split(',') {
        let (k, v) = item
            .split_once('=')
            .unwrap_or_else(|| fail(&format!("--per: {item:?} is not STRATUM=N")));
        per.insert(
            k.to_string(),
            v.parse()
                .unwrap_or_else(|_| fail(&format!("--per: {v:?} is not a number"))),
        );
    }
    let seed = num(a, "seed", 1u64);
    let shard = a
        .get("shard")
        .map(|s| Shard::parse(s).unwrap_or_else(|e| fail(&e)));
    if let Some(path) = a.get("list") {
        // The sample's spots in order, as a run with no failure would take them, each with
        // its place in its stratum and the hands of each range, written to `path`: nothing
        // solved.
        if shard.is_some() {
            fail("--list takes the whole sample: shard K of N is its places i % N == K");
        }
        let mut text = String::new();
        let mut places: BTreeMap<String, usize> = BTreeMap::new();
        let counts = walk(&candidates, &per, seed, None, &HashSet::new(), |spot| {
            let key = bank::sample::stratum(spot);
            let place = places.entry(key.clone()).or_default();
            let line = serde_json::json!({
                "stratum": key,
                "place": *place,
                "id": spot.id,
                "hands": spot.ranges.iter().map(|r| r.weights.len()).collect::<Vec<_>>(),
            });
            *place += 1;
            text += &format!("{line}\n");
            true
        });
        std::fs::write(path, text).unwrap_or_else(|e| fail(&format!("{path}: {e}")));
        for (stratum, c) in &counts {
            eprintln!("{stratum}: {} of {}", c.have, c.want);
        }
        return;
    }
    let settings = settings(a);
    let out_path = get(a, "out");
    let done: HashSet<String> = std::fs::read_to_string(out_path)
        .unwrap_or_default()
        .lines()
        .filter(|l| !l.trim().is_empty())
        .map(|l| {
            serde_json::from_str::<MenuError>(l)
                .unwrap_or_else(|e| fail(&format!("{out_path}: {e}")))
                .id
        })
        .collect();
    let open = |p: &str| {
        std::fs::OpenOptions::new()
            .create(true)
            .append(true)
            .open(p)
            .unwrap_or_else(|e| fail(&format!("{p}: {e}")))
    };
    let mut out = open(out_path);
    let mut solved_out = a.get("solved").map(|p| open(p));
    let t0 = Instant::now();
    let counts = walk(&candidates, &per, seed, shard, &done, |spot| {
        let mut spot = spot.clone();
        let result = bank::solve(&spot, &settings).and_then(|r| {
            spot.reference = Some(r);
            menu_error(&spot)
        });
        match result {
            Ok(m) => {
                eprintln!(
                    "{:>7.1} s  {}  {:>5.1} s  drift {:.3}%  menu error {:.3}% of the pot ({:.3} bb), the reference off the menu {:.1}%",
                    t0.elapsed().as_secs_f64(),
                    m.id,
                    m.seconds,
                    100.0 * m.value_drift,
                    100.0 * m.gap,
                    m.gap_bb,
                    100.0 * m.off_menu_play
                );
                let line = serde_json::to_string(&m).expect("serializes");
                writeln!(out, "{line}").expect("written");
                out.flush().expect("flushed");
                if let Some(f) = solved_out.as_mut() {
                    let line = serde_json::to_string(&spot).expect("serializes");
                    writeln!(f, "{line}").expect("written");
                    f.flush().expect("flushed");
                }
                true
            }
            Err(e) => {
                eprintln!(
                    "{:>7.1} s  {}  failed: {e}",
                    t0.elapsed().as_secs_f64(),
                    spot.id
                );
                false
            }
        }
    });
    let whose = shard.map_or(String::new(), |s| {
        format!(" (shard {}/{}'s share)", s.index, s.count)
    });
    for (stratum, c) in &counts {
        eprintln!("{stratum}: {} of {}{whose}", c.have, c.want);
    }
}

fn run_menu_summary(a: &HashMap<String, String>) {
    let mut results: Vec<MenuError> = Vec::new();
    for path in get(a, "summary").split(',') {
        let text = std::fs::read_to_string(path).unwrap_or_else(|e| fail(&format!("{path}: {e}")));
        for line in text.lines().filter(|l| !l.trim().is_empty()) {
            results
                .push(serde_json::from_str(line).unwrap_or_else(|e| fail(&format!("{path}: {e}"))));
        }
    }
    println!(
        "{:<38} {:>5} {:>14} {:>9} {:>14} {:>7} {:>9} {:>9}",
        "group", "spots", "gap % pot", "2 drift", "gap bb", ">0.5%", "off menu", "unsettled"
    );
    let groups = summarize(&results);
    for g in &groups {
        println!(
            "{:<38} {:>5} {:>7.3} ± {:<5.3} {:>9.3} {:>7.3} ± {:<5.3} {:>7} {:>8.1}% {:>9}",
            g.name,
            g.spots,
            100.0 * g.mean_gap,
            100.0 * g.se_gap,
            100.0 * g.mean_drift_bar,
            g.mean_gap_bb,
            g.se_gap_bb,
            g.over_half_percent,
            100.0 * g.off_menu_play,
            g.unsettled
        );
    }
    for g in &groups {
        let total: f64 = g.credit_bb.values().sum();
        if total <= 0.0 {
            continue;
        }
        let mut sizes: Vec<(&String, &f64)> = g.credit_bb.iter().collect();
        sizes.sort_by(|x, y| y.1.total_cmp(x.1));
        let list: Vec<String> = sizes
            .iter()
            .map(|(k, v)| format!("{k} {:.0}%", 100.0 * *v / total))
            .collect();
        println!(
            "{}: the gap by the size that closes it: {}",
            g.name,
            list.join(", ")
        );
    }
    if let Some(path) = a.get("json") {
        let text = serde_json::to_string_pretty(&groups).expect("serializes");
        std::fs::write(path, text + "\n").unwrap_or_else(|e| fail(&e.to_string()));
    }
}

fn run_buckets(a: &HashMap<String, String>) {
    use abstract_game::Bucketer;
    let dir = get(a, "tables");
    let tables = blueprint::buckets::Buckets::load(Path::new(dir))
        .unwrap_or_else(|e| fail(&format!("{dir}: {e}")));
    let mut results: Vec<BucketError> = Vec::new();
    let mut seen = std::collections::HashSet::new();
    for path in get(a, "solved").split(',') {
        let text = std::fs::read_to_string(path).unwrap_or_else(|e| fail(&format!("{path}: {e}")));
        for line in text.lines().filter(|l| !l.trim().is_empty()) {
            let spot: Spot =
                serde_json::from_str(line).unwrap_or_else(|e| fail(&format!("{path}: {e}")));
            if !seen.insert(spot.id.clone()) {
                eprintln!("{path}: {} again, counted once", spot.id);
                continue;
            }
            match bucket_error(&spot, |hole, board| tables.bucket(hole, board)) {
                Ok(r) => results.push(r),
                Err(e) => fail(&format!("{path}: {e}")),
            }
        }
    }
    if results.is_empty() {
        fail("no solved spot");
    }
    if let Some(path) = a.get("out") {
        let text: String = results
            .iter()
            .map(|r| serde_json::to_string(r).expect("serializes") + "\n")
            .collect();
        std::fs::write(path, text).unwrap_or_else(|e| fail(&format!("{path}: {e}")));
    }
    let as_menu: Vec<MenuError> = results.iter().map(|r| r.as_menu_error()).collect();
    println!(
        "{:<38} {:>5} {:>14} {:>9} {:>14} {:>7} {:>9}",
        "group", "spots", "gap % pot", "2 drift", "gap bb", ">0.5%", "unsettled"
    );
    let groups = summarize(&as_menu);
    for g in &groups {
        println!(
            "{:<38} {:>5} {:>7.3} ± {:<5.3} {:>9.3} {:>7.3} ± {:<5.3} {:>7} {:>9}",
            g.name,
            g.spots,
            100.0 * g.mean_gap,
            100.0 * g.se_gap,
            100.0 * g.mean_drift_bar,
            g.mean_gap_bb,
            g.se_gap_bb,
            g.over_half_percent,
            g.unsettled
        );
    }
    let hands: usize = results.iter().map(|r| r.hands).sum();
    let buckets: usize = results.iter().map(|r| r.buckets).sum();
    let checked: usize = results.iter().map(|r| r.recorded_buckets).sum();
    let mismatch: usize = results.iter().map(|r| r.recorded_mismatch).sum();
    println!(
        "hands a bucket: {:.2} ({hands} hands in {buckets} buckets over {} spots)",
        hands as f64 / buckets as f64,
        results.len()
    );
    println!(
        "the check: {checked} buckets with two hands or more in the recorded play, {mismatch} \
         of them played unlike (0 when --tables are the blueprint's)"
    );
    if let Some(path) = a.get("json") {
        let text = serde_json::to_string_pretty(&groups).expect("serializes");
        std::fs::write(path, text + "\n").unwrap_or_else(|e| fail(&e.to_string()));
    }
    if mismatch > 0 {
        fail(&format!(
            "{mismatch} buckets where the recorded play differs: these tables are not the blueprint's"
        ));
    }
}

fn parse_per(text: &str) -> BTreeMap<String, usize> {
    let mut per = BTreeMap::new();
    for item in text.split(',') {
        let (k, v) = item
            .split_once('=')
            .unwrap_or_else(|| fail(&format!("--per: {item:?} is not STRATUM=N")));
        per.insert(
            k.to_string(),
            v.parse()
                .unwrap_or_else(|_| fail(&format!("--per: {v:?} is not a number"))),
        );
    }
    per
}

/// The candidates of `list` in the strata of `per`, each stratum's first `keep(want)` in the
/// sample's order only (read a line at a time, so the rest never stay in memory), with their
/// strata. The walk visits a stratum's candidates in that order and stops at its `want`-th
/// success, so it takes the same spots unless more than `keep(want) - want` fail.
fn read_strata(
    list: &str,
    per: &BTreeMap<String, usize>,
    seed: u64,
    menu: &abstract_game::TableMenus,
    keep: impl Fn(usize) -> usize,
) -> (Vec<Spot>, HashMap<String, String>, BTreeMap<String, usize>) {
    let mut kept: BTreeMap<String, Vec<(u64, Spot)>> = BTreeMap::new();
    let mut seen: BTreeMap<String, usize> = BTreeMap::new();
    let trim = |v: &mut Vec<(u64, Spot)>, n: usize| {
        v.sort_by_key(|(k, _)| *k);
        v.truncate(n);
    };
    for path in list.split(',') {
        let f = std::fs::File::open(path).unwrap_or_else(|e| fail(&format!("{path}: {e}")));
        for line in std::io::BufReader::new(f).lines() {
            let line = line.unwrap_or_else(|e| fail(&e.to_string()));
            if line.trim().is_empty() {
                continue;
            }
            let s: Spot =
                serde_json::from_str(&line).unwrap_or_else(|e| fail(&format!("{path}: {e}")));
            let stratum = match s.replay() {
                Ok(r) => bank::errors::attributes(&r, menu).stratum,
                Err(e) => {
                    eprintln!("{}: {e}", s.id);
                    continue;
                }
            };
            let Some(&want) = per.get(&stratum) else {
                continue;
            };
            *seen.entry(stratum.clone()).or_default() += 1;
            let n = keep(want);
            let v = kept.entry(stratum).or_default();
            v.push((order_key(&s.id, seed), s));
            if v.len() >= 2 * n.max(1) {
                trim(v, n);
            }
        }
    }
    let mut spots = Vec::new();
    let mut strata = HashMap::new();
    for (stratum, mut v) in kept {
        trim(&mut v, keep(per[&stratum]));
        for (_, s) in v {
            strata.insert(s.id.clone(), stratum.clone());
            spots.push(s);
        }
    }
    (spots, strata, seen)
}

fn run_errors(a: &HashMap<String, String>) {
    let per = parse_per(get(a, "per"));
    let seed = num(a, "seed", 1u64);
    let menu_name = a.get("menu").map_or("six-lean", |s| s.as_str());
    let menu = abstract_game::TableMenus::by_name(menu_name)
        .unwrap_or_else(|| fail(&format!("--menu: no table menu {menu_name:?}")));
    // Each stratum's first 3 want + 20 candidates in the order (`--keep` sets the factor).
    let factor = num(a, "keep", 3usize);
    let (candidates, strata, seen) =
        read_strata(get(a, "candidates"), &per, seed, &menu, |w| factor * w + 20);
    for (k, n) in &seen {
        eprintln!("{k}: {n} candidates, the first {} in the order kept", factor * per[k] + 20);
    }
    let stratum_of = |s: &Spot| strata.get(&s.id).cloned().unwrap_or_default();
    let order = || by_seed(candidates.iter().collect(), seed);
    let shard = a
        .get("shard")
        .map(|s| Shard::parse(s).unwrap_or_else(|e| fail(&e)));
    if let Some(path) = a.get("list") {
        if shard.is_some() {
            fail("--list takes the whole sample: shard K of N is its places i % N == K");
        }
        let mut text = String::new();
        let mut places: BTreeMap<String, usize> = BTreeMap::new();
        let counts = walk_order(order(), stratum_of, &per, None, &HashSet::new(), |spot| {
            let key = stratum_of(spot);
            let place = places.entry(key.clone()).or_default();
            let line = serde_json::json!({
                "stratum": key,
                "place": *place,
                "id": spot.id,
                "hands": spot.ranges.iter().map(|r| r.weights.len()).collect::<Vec<_>>(),
            });
            *place += 1;
            text += &format!("{line}\n");
            true
        });
        std::fs::write(path, text).unwrap_or_else(|e| fail(&format!("{path}: {e}")));
        for (stratum, c) in &counts {
            eprintln!("{stratum}: {} of {}", c.have, c.want);
        }
        return;
    }
    let tables = PathBuf::from(get(a, "tables"));
    let buckets = blueprint::Buckets::load(&tables)
        .unwrap_or_else(|e| fail(&format!("{}: {e}", tables.display())));
    let ctx = Context {
        settings: settings(a),
        menu,
        buckets: Arc::new(buckets),
        only: a
            .get("only")
            .map(|s| s.split(',').map(String::from).collect())
            .unwrap_or_default(),
        turn_max_iterations: a.get("turn-max-iterations").map(|s| {
            s.parse()
                .unwrap_or_else(|_| fail(&format!("--turn-max-iterations: {s:?}")))
        }),
    };
    let out_path = get(a, "out");
    let done: HashSet<String> = std::fs::read_to_string(out_path)
        .unwrap_or_default()
        .lines()
        .filter(|l| !l.trim().is_empty())
        .map(|l| {
            serde_json::from_str::<SpotErrors>(l)
                .unwrap_or_else(|e| fail(&format!("{out_path}: {e}")))
                .id
        })
        .collect();
    let open = |p: &str| {
        std::fs::OpenOptions::new()
            .create(true)
            .append(true)
            .open(p)
            .unwrap_or_else(|e| fail(&format!("{p}: {e}")))
    };
    let mut out = open(out_path);
    let mut solved_out = a.get("solved").map(|p| open(p));
    let t0 = Instant::now();
    let pct = |s: &Option<bank::errors::Student>| {
        s.as_ref()
            .map_or("-".to_string(), |x| format!("{:.3}%", 100.0 * x.loss))
    };
    let counts = walk_order(
        order(),
        stratum_of,
        &per,
        shard,
        &done,
        |spot| match measure(spot, &ctx) {
            Ok((e, reference)) => {
                let t = e.translation.as_ref().map_or("-".to_string(), |t| {
                    t.rules
                        .iter()
                        .map(|(k, r)| format!("{k} {:.3}%", 100.0 * r.loss))
                        .collect::<Vec<_>>()
                        .join(" ")
                });
                eprintln!(
                    "{:>8.1} s  {}  {}  {:>6.1} s  floor {:.3}%  bucket {}  menu {}  translation {}",
                    t0.elapsed().as_secs_f64(),
                    e.attributes.stratum,
                    e.id,
                    e.seconds,
                    100.0 * e.floor(),
                    pct(&e.bucket),
                    pct(&e.menu),
                    t
                );
                let line = serde_json::to_string(&e).expect("serializes");
                writeln!(out, "{line}").expect("written");
                out.flush().expect("flushed");
                if let Some(f) = solved_out.as_mut() {
                    let mut s = spot.clone();
                    s.reference = Some(reference);
                    let line = serde_json::to_string(&s).expect("serializes");
                    writeln!(f, "{line}").expect("written");
                    f.flush().expect("flushed");
                }
                true
            }
            Err(e) => {
                eprintln!(
                    "{:>8.1} s  {}  failed: {e}",
                    t0.elapsed().as_secs_f64(),
                    spot.id
                );
                false
            }
        },
    );
    let whose = shard.map_or(String::new(), |s| {
        format!(" (shard {}/{}'s share)", s.index, s.count)
    });
    for (stratum, c) in &counts {
        eprintln!("{stratum}: {} of {}{whose}", c.have, c.want);
    }
}

fn run_errors_summary(a: &HashMap<String, String>) {
    let mut results: Vec<SpotErrors> = Vec::new();
    let mut seen = HashSet::new();
    for path in get(a, "summary").split(',') {
        let text = std::fs::read_to_string(path).unwrap_or_else(|e| fail(&format!("{path}: {e}")));
        for l in text.lines().filter(|l| !l.trim().is_empty()) {
            let e: SpotErrors =
                serde_json::from_str(l).unwrap_or_else(|e| fail(&format!("{path}: {e}")));
            if seen.insert(e.id.clone()) {
                results.push(e);
            }
        }
    }
    let per_100 = a.get("strata").map(|list| {
        let mut hands = 0u64;
        let mut decisions: BTreeMap<String, u64> = BTreeMap::new();
        for path in list.split(',') {
            let text =
                std::fs::read_to_string(path).unwrap_or_else(|e| fail(&format!("{path}: {e}")));
            let f: StrataFile =
                serde_json::from_str(&text).unwrap_or_else(|e| fail(&format!("{path}: {e}")));
            hands += f.hands;
            for (k, t) in f.strata {
                *decisions.entry(k).or_default() += t.decisions;
            }
        }
        let per: BTreeMap<String, f64> = decisions
            .into_iter()
            .map(|(k, d)| (k, 100.0 * d as f64 / hands as f64))
            .collect();
        per
    });
    let strata = bank::errors::summarize(&results, per_100.as_ref());
    let pm = |m: &bank::errors::Mean, scale: f64, digits: usize| {
        format!(
            "{:.*} ± {:.*}",
            digits,
            scale * m.mean,
            digits,
            scale * m.se
        )
    };
    println!(
        "{} spots; % of the pot (mean ± SE over spots), resolved spots / spots, the floor's mean",
        results.len()
    );
    for s in &strata {
        println!(
            "\n{}: {} spots, pot {:.1}bb, teacher error {:.3}%, drift {:.3}%, reference's own loss {:.3}%{}",
            s.stratum,
            s.spots,
            s.pot_bb.mean,
            100.0 * s.teacher_error.mean,
            100.0 * s.value_drift.mean,
            100.0 * s.reference_loss.mean,
            s.per_100
                .map_or(String::new(), |f| format!(", {f:.3} decisions a 100 hands"))
        );
        for (name, e) in &s.errors {
            println!(
                "  {name:<20} {}%  {} bb  resolved {}/{}  floor {:.3}%  change {:.3}%{}{}",
                pm(&e.share, 100.0, 3),
                pm(&e.bb, 1.0, 3),
                e.resolved,
                e.share.n,
                100.0 * e.floor.mean,
                100.0 * e.change.mean,
                if e.mean_resolved {
                    "  (mean resolved)"
                } else {
                    ""
                },
                e.bb_per_100
                    .map_or(String::new(), |b| format!("  {} bb/100", pm(&b, 1.0, 4)))
            );
        }
        for (name, d) in &s.pairs {
            println!(
                "  {name:<34} {} bb{}",
                pm(d, 1.0, 3),
                s.pairs_per_100
                    .get(name)
                    .map_or(String::new(), |b| format!("  {} bb/100", pm(b, 1.0, 4)))
            );
        }
        println!(
            "  bounds: bucket {:.3}%, menu {:.3}%",
            100.0 * s.bucket_bound.mean,
            100.0 * s.menu_bound.mean
        );
    }
    let total = totals(&strata);
    if !total.is_empty() {
        println!("\nbb/100 over the strata measured:");
        for (name, t) in &total {
            println!("  {name:<34} {} ({} spots)", pm(t, 1.0, 4), t.n);
        }
    }
    if let Some(path) = a.get("json") {
        let v = serde_json::json!({"spots": results.len(), "strata": strata, "totals": total});
        std::fs::write(
            path,
            serde_json::to_string_pretty(&v).expect("serializes") + "\n",
        )
        .unwrap_or_else(|e| fail(&format!("{path}: {e}")));
    }
}
