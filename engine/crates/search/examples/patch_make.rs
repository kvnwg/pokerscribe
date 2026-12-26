//! Makes a patch: answers to foreign raises before the flop, learned beside a finished file (`search::patch`).
//!
//! ```text
//! patch_make --file NAME --foreign MENU --seed N --out FILE [--ours six-mwi] [--ranges learned|ours] [--minutes 60] [--rounds N]
//!       [--threads 4] [--least 100] [--report 5] [--foreign-out FILE]
//! ```
//! A JSON line every `--report` minutes, where it also saves the patch as it stands. A hand whose moves were tried fewer than `--least` times at a line isn't in it.

use std::collections::HashMap;
use std::path::Path;
use std::sync::atomic::Ordering::Relaxed;
use std::time::{Duration, Instant};

use search::patch::{Maker, Ranges};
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
    let maker = Maker::new(file, args.get("--ours").copied().unwrap_or("six-mwi"), need("--foreign")?, ranges, number("--seed", None)? as u64)?;
    let (rounds, least) = (number("--rounds", Some(1e15))? as u64, number("--least", Some(100.0))? as u32);
    let every = Duration::from_secs_f64(60.0 * number("--report", Some(5.0))?);
    let all = Duration::from_secs_f64(60.0 * number("--minutes", Some(60.0))?);
    let (from, mut done) = (Instant::now(), 0);
    while done < rounds && from.elapsed() < all {
        done = maker.run(done, rounds - done, every.min(all.saturating_sub(from.elapsed())), number("--threads", Some(4.0))? as usize);
        let patch = maker.patch(least, false);
        patch.save(Path::new(need("--out")?)).map_err(|e| e.to_string())?;
        if let Some(out) = args.get("--foreign-out") {
            maker.patch(least, true).save(Path::new(out)).map_err(|e| e.to_string())?;
        }
        let [ours, foreign] = maker.lines();
        println!(
            "{}",
            json!({"seconds": from.elapsed().as_secs(), "rounds": done, "tried": maker.tried.load(Relaxed), "played": maker.played.load(Relaxed),
                "lines_ours": ours, "lines_foreign": foreign, "lines_kept": patch.lines.len()})
        );
    }
    Ok(())
}
