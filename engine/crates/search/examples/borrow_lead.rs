//! Plays the versions of `docs/research/runs/outside_bot/WHERE.md`: one seat among five of a table's file, every version on the same deals.
//! One JSON line a table and version, with a sum for every block of deals.
//!
//! ```text
//! borrow_lead --ours FILE.bps --tables DIR --other plcp:FILE?tables=DIR --versions "none;river;all;all@sizes" \
//!     --at other,ours,sized --deals N [--first 0] [--block 1000] --seed N --threads N
//! ```
//!
//! A version is a kind of `search::borrow`, with `@sizes` for its borrowed bets moved into our menu. A table (`--at`) is five of the
//! other file, five of ours, or five of the other one in our sizes (`all@sizes`;
//! `sized:KIND`: only at decisions of that kind). Our file plays with the rules of its gates.
//!
//! `--also "r4=blueprint:FILE?tables=DIR&read=...;s1=..."` names more files. `r4` as a table is five of it, and `in-r4` one of it
//! among five of the version: then the version's figure is what that one loses.

use std::path::Path;
use std::sync::Arc;
use std::time::Instant;

use arena::{run_match_rows, MatchConfig};
use blueprint::{Load, ReadRules, TableBlueprint};
use search::agents::{agent, shared_agent, strategy};
use search::borrow::{agent as seated, Borrow};
use serde_json::json;

fn main() -> Result<(), String> {
    let flags = blueprint::table_match::parse_flags(&std::env::args().skip(1).collect::<Vec<_>>())?;
    let get = |k: &str| flags.get(k).cloned().ok_or_else(|| format!("--{k} is needed"));
    let num = |k: &str, d: Option<u64>| match flags.get(k) {
        Some(v) => v.parse::<u64>().map_err(|_| format!("--{k} {v}: a number")),
        None => d.ok_or_else(|| format!("--{k} is needed")),
    };
    let (deals, first, block) = (num("deals", None)?, num("first", Some(0))?, num("block", Some(1000))?);
    let (seed, threads) = (num("seed", None)?, num("threads", Some(4))? as usize);
    if deals % block != 0 {
        return Err("--deals isn't a number of whole blocks".into());
    }
    let file = TableBlueprint::open(Path::new(&get("ours")?), Some(Path::new(&get("tables")?)), Load::Map).map_err(|e| e.to_string())?;
    let ours = Arc::new(file.with_read_rules(ReadRules::parse("never-all-in+near-all-in")?));
    let menus = Arc::new(ours.game().menus().clone());
    let other = strategy(&get("other")?)?.strategy;
    let borrow = |version: &str| -> Result<Arc<Borrow>, String> {
        let (kind, sizes) = search::borrow::version(version)?;
        Ok(Arc::new(Borrow::new(ours.clone(), other.clone(), menus.clone(), kind, sizes)))
    };
    let also = flags.get("also").cloned().unwrap_or_default();
    let also = |name: &str| {
        let found = also.split(';').filter_map(|x| x.split_once('=')).find(|x| x.0 == name);
        found.map_or(Err(format!("--at {name}: other, ours, sized or a name of --also")), |x| agent(x.1, 0, &nlhe::Rake::NONE))
    };
    for at in get("at")?.split(',') {
        let alone = at.strip_prefix("in-");
        // The tables are the files as everybody seats them, so that `none` and `all` check the borrower.
        let five = match at {
            "other" => agent(&get("other")?, 0, &nlhe::Rake::NONE)?,
            "ours" => shared_agent("ours", ours.clone(), true),
            sized if sized.split(':').next() == Some("sized") => seated("sized", borrow(&sized.replacen("sized", "all@sizes", 1))?),
            name => also(alone.unwrap_or(name))?,
        };
        for version in get("versions")?.split(';') {
            let (clock, one) = (Instant::now(), borrow(version)?);
            let seat = seated(version, one.clone());
            let (mut sums, mut illegal) = (Vec::new(), 0);
            let (mut from, end) = (first, first + deals);
            while from < end {
                // Enough at a time to keep every thread busy. It changes no figure.
                let n = (end - from).min(block * 50.max(12 * threads as u64));
                let mut config = MatchConfig::new(&[0, 1, 1, 1, 1, 1], n, seed).with_first_deal(from);
                (config.shared_randomness, config.threads) = (true, threads);
                let agents = if alone.is_some() { [five.clone(), seat.clone()] } else { [seat.clone(), five.clone()] };
                let (report, rows) = run_match_rows(&config, &agents, 0).map_err(|e| e.to_string())?;
                illegal += report.results.iter().map(|r| r.illegal_actions).sum::<u64>();
                // bb/100 of the block: 100 chips a big blind, six hands a deal.
                let sign = if alone.is_some() { -1.0 } else { 1.0 };
                let score = |b: &[arena::HandRow]| sign * b.iter().map(|r| r.main).sum::<f64>() / b.len() as f64;
                sums.extend(rows.chunks(6 * block as usize).map(|b| (score(b) * 1e6).round() / 1e6));
                from += n;
            }
            let [asked, borrowed] = one.counts();
            println!(
                "{}",
                json!({"at": at, "version": version, "seed": seed, "first": first, "deals": deals, "block": block, "bb100": sums,
                    "decisions": asked, "borrowed": borrowed, "illegal": illegal, "seconds": clock.elapsed().as_secs_f64().round()})
            );
        }
    }
    Ok(())
}
