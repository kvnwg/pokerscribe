//! The two-player attacker (`crates/lbr`) against any agent by its name (`search::agents`), at a table for two (`docs/research/runs/two_players/exam/PLAN.md`).
//! `blueprint --example heads_up_lbr` does the same for a plain file. A whole bot is read as it plays against somebody it doesn't know yet: its council is shut.
//!
//! ```text
//! heads_up_attack NAME SETTING HANDS SEED STACK_BB OUT.deals
//! ```
//! SETTING: `fcpa14` (pot or all in) or `b56_14` (56 sizes). STACK_BB: what both have. HANDS: each deal is two, one from each chair. OUT.deals: each deal's result
//! (`blueprint::Deals`), so that two bots can be held against each other deal by deal. One line of JSON.

use blueprint::{gate, lbr_match};
use lbr::MatchConfig;

fn main() -> Result<(), String> {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let [name, setting, hands, seed, stack_bb, out] = &args[..] else { return Err("NAME SETTING HANDS SEED STACK_BB OUT.deals".into()) };
    let number = |text: &str| text.replace('_', "").parse::<u64>().map_err(|_| format!("{text:?} is not a number"));
    let (hands, seed, stack) = (number(hands)?, number(seed)?, number(stack_bb)? as u32 * 100);
    let (long, config) = gate::lbr_setting(setting).ok_or_else(|| format!("unknown setting {setting:?}"))?;
    let bot = search::agents::strategy(name)?.strategy;
    let start = std::time::Instant::now();
    let deals = lbr_match(&*bot, &config, &MatchConfig { stack, ..MatchConfig::acpc(hands, seed) });
    deals.save(std::path::Path::new(out)).map_err(|e| e.to_string())?;
    let r = deals.result();
    let line = serde_json::json!({"setting": long, "stack_bb": stack / 100, "hands": r.hands, "seed": seed, "bb_per_100": r.bb_per_100, "std_err": r.std_err,
        "button": r.button_bb_per_100, "big_blind": r.big_blind_bb_per_100, "seconds": start.elapsed().as_secs_f64()});
    println!("{line}");
    Ok(())
}
