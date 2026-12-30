//! Makes the quick bot's files.
//!
//! ```text
//! quick groups OUT [--groups 200]                                     1.5 minutes on 4 cores
//! quick train GROUPS OUT [--rounds 795.7] [--seed 7] [--loose 0.07] [--stretch on] [--cells 210] [--snaps 10,20] [--keep MINUTES]
//! quick export GROUPS SUMS OUT [--seen 200] [--few 30] [--river on]   the bot's file from the sums
//! ```
//!
//! Rounds and cells in millions.
use std::collections::HashMap;

use quick::train::{export, train, Recipe};

fn main() -> Result<(), String> {
    let words: Vec<String> = std::env::args().skip(1).collect();
    let at = words.iter().position(|w| w.starts_with("--")).unwrap_or(words.len());
    let args: HashMap<&str, &str> = words[at..].chunks(2).map(|x| (x[0].as_str(), x.get(1).map_or("", |v| v.as_str()))).collect();
    let number = |key: &str, usual: f64| args.get(key).map_or(Ok(usual), |x| x.parse::<f64>().map_err(|_| format!("{key}: a number")));
    let on = |key: &str| match args.get(key) {
        None | Some(&"on") => Ok(true),
        Some(&"off") => Ok(false),
        _ => Err(format!("{key}: on or off")),
    };
    match words[..at].iter().map(|w| w.as_str()).collect::<Vec<_>>()[..] {
        ["groups", out] => quick::groups::build(out, number("--groups", 200.0)? as usize),
        ["train", groups, out] => {
            let usual = Recipe::default();
            let snaps = args.get("--snaps").map_or(Ok(vec![]), |x| x.split(',').map(|s| s.parse().map_err(|_| "--snaps: sixtieths".to_string())).collect())?;
            let recipe = Recipe {
                rounds: (number("--rounds", usual.rounds as f64 / 1e6)? * 1e6) as u64,
                seed: number("--seed", usual.seed as f64)? as u64,
                loose: number("--loose", usual.loose as f64)? as f32,
                stretch: on("--stretch")?,
                cells: (number("--cells", usual.cells as f64 / 1e6)? * 1e6) as usize,
                snaps,
                keep: number("--keep", usual.keep)?,
            };
            eprintln!("{recipe:?}");
            train(groups, out, &recipe)?;
        }
        ["export", groups, from, to] => export(groups, from, to, number("--seen", 200.0)? as f32, number("--few", 30.0)? as f32, on("--river")?)?,
        _ => return Err("quick groups OUT | train GROUPS OUT | export GROUPS SUMS OUT, with options (src/bin/quick.rs)".into()),
    }
    Ok(())
}
