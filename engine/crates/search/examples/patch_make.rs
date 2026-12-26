//! Makes a patch: answers to foreign raises before the flop, learned beside a finished file (`search::patch`).
//!
//! ```text
//! patch_make --file NAME --foreign MENU --seed N --out FILE [--ours MENU] [--ranges learned|ours] [--minutes 60] [--rounds N]
//!       [--threads 4] [--least 100] [--report 5] [--foreign-out FILE] [--starts FILE --cards DIR --shares FILE[,FILE...] [--missing LIST]]
//!       [--keep 1] [--lone 0.5]
//! ```
//! `--ours`: the file's own menu, if `--starts` doesn't name the file, whose header says it.
//! A JSON line every `--report` minutes, where it also saves the patch as it stands. A line where the moves were tried fewer than `--least` times isn't in it.
//! `--keep 1`: also as FILE.1, FILE.2, FILE.4, ... at the first, second, fourth, ... report.
//! `--lone`: the share of hands with one foreign player among five of ours. MENU may have several sizes for a raise: each hand has one of them.
//! `--starts`: the strategy file itself, with its card tables and its tables of what a flop is worth (`flop_starts shares`), for flops with two players. `--missing`: the starts that
//! no table has and how often one was asked for since the last report, as `flop_starts shares --list` reads them.

use std::collections::HashMap;
use std::path::Path;
use std::sync::{atomic::Ordering::Relaxed, Arc};
use std::time::{Duration, Instant};

use blueprint::{Load, ReadRules, TableBlueprint};
use search::patch::{Maker, Ranges, Tables};
use search::shares::Shares;
use serde_json::json;

fn main() -> Result<(), String> {
    let words: Vec<String> = std::env::args().skip(1).collect();
    let args: HashMap<&str, &str> = words.chunks(2).map(|x| (x[0].as_str(), x.get(1).map_or("", |v| v.as_str()))).collect();
    let need = |key: &str| args.get(key).copied().ok_or(format!("{key} is missing"));
    let number = |key: &str, usual: Option<f64>| match args.get(key) {
        Some(x) => x.replace('_', "").parse::<f64>().map_err(|_| format!("{key}: a number")),
        None => usual.ok_or(format!("{key} is missing")),
    };
    let ranges = match args.get("--ranges").copied().unwrap_or("learned") {
        "learned" => Ranges::Learned,
        "ours" => Ranges::Ours,
        x => return Err(format!("--ranges {x}: learned or ours")),
    };
    let file = search::agents::strategy(need("--file")?)?.strategy;
    // The file's own menu, as its header says it.
    let own = match args.get("--starts") {
        Some(f) => TableBlueprint::spec_of(Path::new(f)).map_err(|e| format!("{f}: {e}"))?.map(|s| s.menu),
        None => None,
    };
    let ours = args.get("--ours").map(|m| m.to_string()).or(own).ok_or("--ours is missing: the file's own menu, or --starts to read it there")?;
    let mut maker = Maker::new(file, &ours, need("--foreign")?, ranges, number("--seed", None)? as u64)?;
    maker.lone = number("--lone", Some(0.5))?;
    let starts = match args.get("--starts") {
        Some(file) => {
            let read = ReadRules::parse("never-all-in+near-all-in")?;
            let bp = TableBlueprint::open(Path::new(file), Some(Path::new(need("--cards")?)), Load::Map).map_err(|e| e.to_string())?.with_read_rules(read);
            let leaf = need("--shares")?.split(',').filter(|f| !f.is_empty()).map(|f| Shares::load(Path::new(f)).map_err(|e| format!("{f}: {e}")));
            Some(Arc::new(Tables::new(bp, leaf.collect::<Result<Vec<_>, _>>()?).alike()))
        }
        None => None,
    };
    if let Some(s) = &starts {
        eprintln!("{} flops in the file, {} of them stand for all", s.starts()[0], s.starts()[1]);
    }
    let maker = match &starts {
        Some(s) => maker.with_starts(s.clone()),
        None => maker,
    };
    let (rounds, least) = (number("--rounds", Some(1e15))? as u64, number("--least", Some(100.0))? as u32);
    let every = Duration::from_secs_f64(60.0 * number("--report", Some(5.0))?);
    let all = Duration::from_secs_f64(60.0 * number("--minutes", Some(60.0))?);
    let (from, mut done, mut reports) = (Instant::now(), 0, 0u32);
    while done < rounds && from.elapsed() < all {
        done = maker.run(done, rounds - done, every.min(all.saturating_sub(from.elapsed())), number("--threads", Some(4.0))? as usize);
        let patch = maker.patch(least, false);
        patch.save(Path::new(need("--out")?)).map_err(|e| e.to_string())?;
        reports += 1;
        if args.contains_key("--keep") && reports.is_power_of_two() {
            patch.save(Path::new(&format!("{}.{reports}", need("--out")?))).map_err(|e| e.to_string())?;
        }
        if let Some(out) = args.get("--foreign-out") {
            maker.patch(least, true).save(Path::new(out)).map_err(|e| e.to_string())?;
        }
        if let (Some(s), Some(out)) = (&starts, args.get("--missing")) {
            let mut all: Vec<_> = s.missing.lock().unwrap().drain().collect();
            all.sort_unstable_by_key(|x| (std::cmp::Reverse(x.1), x.0));
            std::fs::write(out, all.iter().map(|((n, d), c)| format!("{n} {d} {c}\n")).collect::<String>()).map_err(|e| e.to_string())?;
        }
        let ([ours, foreign], [tables, seen, flops]) = (maker.lines(), maker.ends());
        println!(
            "{}",
            json!({"seconds": from.elapsed().as_secs(), "rounds": done, "tried": maker.tried.load(Relaxed), "played": maker.played.load(Relaxed),
                "lines_ours": ours, "lines_foreign": foreign, "lines_kept": patch.lines.len(),
                "ends_with_a_table": tables, "ends_played_out": seen, "flops": flops, "regret": maker.regret()})
        );
    }
    Ok(())
}
