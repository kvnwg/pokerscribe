//! The heads-up attacker (`crates/lbr`) against a table file of two players (docs/research/runs/two_players).
//!
//! `blueprint lbr` takes the old heads-up files alone. This takes either kind, on the same deals, so that both can be
//! compared deal by deal, and with the figures of `docs/research/runs/phase5_100bb/results.md` (seed 778, 100,000 hands).
//!
//! ```text
//! cargo run --release -p blueprint --example heads_up_lbr -- FILE[?read=RULES] SETTINGS HANDS SEED STACK_BB OUT_DIR [TABLES]
//! ```
//! FILE: a table file of two players, or an old heads-up file (then no RULES). SETTINGS: `fcpa14,b56_14,...` (`gate::lbr_setting`).
//! STACK_BB: the blinds that both really have, whatever the file believes. One line of JSON a setting. OUT_DIR gets each
//! deal's result (`Deals`).

use std::path::PathBuf;

use blueprint::{gate, lbr_match, Blueprint, Load, ReadRules, TableBlueprint};
use lbr::{MatchConfig, Strategy};

fn main() -> Result<(), String> {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let [name, settings, hands, seed, stack_bb, out] = args.get(..6).ok_or("FILE SETTINGS HANDS SEED STACK_BB OUT_DIR [TABLES]")? else { unreachable!() };
    let number = |text: &str| text.replace('_', "").parse::<u64>().map_err(|_| format!("{text:?} is not a number"));
    let (hands, seed, stack_bb) = (number(hands)?, number(seed)?, number(stack_bb)? as u32);
    let (out, tables) = (PathBuf::from(out), args.get(6).map(PathBuf::from));
    std::fs::create_dir_all(&out).map_err(|e| e.to_string())?;
    let (path, rules) = ReadRules::split(name)?;
    let path = PathBuf::from(path);

    // Both files stay open until the end, so that the match and the count of moves off the tree can look at the same one.
    let (strategy, off): (&dyn Strategy, Box<dyn Fn() -> f64>) = match TableBlueprint::open(&path, tables.as_deref(), Load::Map) {
        Ok(file) if file.game().players() == 2 => {
            let file = &*Box::leak(Box::new(file.with_read_rules(rules)));
            (file, Box::new(|| file.off_tree_share()))
        }
        Ok(file) => return Err(format!("{}: {} players, and this attacker plays against one", path.display(), file.game().players())),
        Err(why) => {
            let file = Blueprint::open(&path, tables.as_deref(), Load::Map).map_err(|e| format!("no table file ({why}) and no heads-up file ({e})"))?;
            let file = &*Box::leak(Box::new(file));
            (file, Box::new(|| file.off_tree_share()))
        }
    };
    for setting in settings.split(',') {
        let (long, config) = gate::lbr_setting(setting).ok_or_else(|| format!("unknown setting {setting:?}"))?;
        let start = std::time::Instant::now();
        let deals = lbr_match(strategy, &config, &MatchConfig { stack: stack_bb * 100, ..MatchConfig::acpc(hands, seed) });
        let file = out.join(format!("{}.{setting}.{stack_bb}bb.s{seed}.deals", path.file_stem().unwrap_or_default().to_string_lossy()));
        deals.save(&file).map_err(|e| e.to_string())?;
        let r = deals.result();
        println!(
            "{}",
            serde_json::json!({"file": name, "setting": long, "stack_bb": stack_bb, "hands": r.hands, "seed": seed, "bb_per_100": r.bb_per_100, "std_err": r.std_err,
                "button": r.button_bb_per_100, "big_blind": r.big_blind_bb_per_100, "off_tree_share_so_far": off(), "seconds": start.elapsed().as_secs_f64()})
        );
    }
    Ok(())
}
