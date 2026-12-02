//! The spot bank's command line (README.md).
//!
//! ```text
//! bank harvest --agent FILE --hands N [--seed S] [--first F] [--bots tag,mixed,tag,mixed,random]
//!              [--tables DIR] --out CANDIDATES.jsonl
//! bank build --candidates FILE[,FILE...] --quotas all-in-read:r2=8,... [--tries N] [--threads T] --out DIR
//! bank solve --spot FILE
//! bank check --agent SPEC [--bank DIR] [--tables DIR] [--load map]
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

use std::collections::HashMap;
use std::io::{BufRead, Write};
use std::path::{Path, PathBuf};
use std::sync::Arc;
use std::time::Instant;

use bank::bank::{build, load, parse_quotas, save, street_letter};
use bank::harvest::{harvest, Harvest};
use bank::reference::value_drift;
use bank::{agent_loss, recorded_loss, reference_loss, Settings, Spot};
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
        _ => fail("a command: harvest, build, solve or check"),
    }
}

fn run_harvest(a: &HashMap<String, String>) {
    let path = PathBuf::from(get(a, "agent"));
    let config = Harvest {
        hands: num(a, "hands", 1000u64),
        seed: num(a, "seed", 1u64),
        first: num(a, "first", 0u64),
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
    let mut write = |s: Spot| {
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
        "{} hands in {:.0} s: {} decisions on the turn or river; kept {:?} (all-in-read, off-tree, limp-read), no reference {:?}, empty range {}",
        counts.hands,
        t0.elapsed().as_secs_f64(),
        counts.late_decisions,
        counts.kept,
        counts.unsolvable,
        counts.empty_range
    );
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
    Settings {
        threads: num(a, "threads", 4usize),
        ..Settings::default()
    }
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
    let agent = lbr6::opponent(spec, tables, load_mode(a)).unwrap_or_else(|e| fail(&e));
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
        let loss = agent_loss(spot, agent.strategy.as_ref()).unwrap_or_else(|e| fail(&e));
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
