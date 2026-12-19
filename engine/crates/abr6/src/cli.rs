//! The `abr6` program: a trained policy's evaluation match, and the grids' columns.

use std::path::{Path, PathBuf};
use std::sync::Arc;

use arena::MatchConfig;
use blueprint::Load;

use crate::agent::Pick;
use crate::eval::{evaluate, Evaluation};
use crate::features::{FEATURES, TENSOR_LEN};
use crate::grid::Grid;
use crate::mlp::Mlp;
use crate::target::target;

pub const USAGE: &str = "\
abr6 eval --policy FILE --against SPEC [--grid NAME] [--players N] [--deals N] [--seed S]
          [--threads T] [--a6 on|off] [--pick sample|greedy] [--stack-bb B]
          [--max-runouts N] [--load read|map] [--tables DIR] [--gate NAME] [--seeds FILE]
          [--out FILE] [--deal-rows FILE]
abr6 columns --grid NAME

eval: the policy (a policy-K.json of tools/abr6/train.py) in one seat, the target SPEC (as
the lbr6 program names opponents: blueprint:FILE, fold, call, ...) in every other, each deal
replayed from every seat; all-in equity and A6 as LBR6's matches. --grid defaults to the one
the policy file names. The wide-h grid (LBR6-wide-H's sizes) is held back for gates
(ROADMAP 2.6): it needs --gate with a gate-... allocation of the seed registry (--seeds,
default docs/research/seeds.json found from the working directory up). --deal-rows saves
every deal's figures as CSV, as the lbr6 program's: deal, hands, actual, all-in equity, A6,
hands averaged, in chips summed over the deal's replays.";

fn flag_value<'a>(args: &'a [String], i: &mut usize, flag: &str) -> Result<&'a str, String> {
    *i += 1;
    args.get(*i)
        .map(String::as_str)
        .ok_or_else(|| format!("{flag} needs a value"))
}

fn parse<T: std::str::FromStr>(s: &str, flag: &str) -> Result<T, String> {
    s.parse().map_err(|_| format!("{flag}: can't read {s:?}"))
}

/// The seed registry: `path`, or docs/research/seeds.json in the working directory or a
/// parent of it.
pub fn find_seeds(path: Option<&Path>) -> Result<PathBuf, String> {
    if let Some(p) = path {
        return Ok(p.to_path_buf());
    }
    let mut dir = std::env::current_dir().map_err(|e| e.to_string())?;
    loop {
        let p = dir.join("docs/research/seeds.json");
        if p.exists() {
            return Ok(p);
        }
        if !dir.pop() {
            return Err("no docs/research/seeds.json found: give --seeds".into());
        }
    }
}

/// Whether `gate` is a gate's allocation (`gate-...`) in the registry at `seeds`.
pub fn gate_registered(gate: &str, seeds: &Path) -> Result<(), String> {
    if !gate.starts_with("gate-") {
        return Err(format!("{gate:?} is not a gate's allocation (gate-...)"));
    }
    let text = std::fs::read_to_string(seeds).map_err(|e| format!("{}: {e}", seeds.display()))?;
    let v: serde_json::Value =
        serde_json::from_str(&text).map_err(|e| format!("{}: {e}", seeds.display()))?;
    let found = v["allocations"]
        .as_array()
        .is_some_and(|a| a.iter().any(|x| x["name"].as_str() == Some(gate)));
    if found {
        Ok(())
    } else {
        Err(format!("{gate}: no such allocation in {}", seeds.display()))
    }
}

/// Runs the program with `args` (without the program's name). Returns what to print.
pub fn main_with(args: &[String]) -> Result<String, String> {
    let Some(cmd) = args.first() else {
        return Err(USAGE.into());
    };
    let mut policy: Option<String> = None;
    let mut against: Option<String> = None;
    let mut grid: Option<String> = None;
    let mut gate: Option<String> = None;
    let mut seeds: Option<PathBuf> = None;
    let mut players = 6usize;
    let mut deals = 10_000u64;
    let mut seed = 1u64;
    let mut threads = 0usize;
    let mut a6 = true;
    let mut pick = Pick::Sample;
    let mut stack_bb = 100u32;
    let mut max_runouts: Option<u32> = None;
    let mut load = Load::Map;
    let mut tables: Option<PathBuf> = None;
    let mut out: Option<PathBuf> = None;
    let mut rows: Option<PathBuf> = None;
    let mut i = 1;
    while i < args.len() {
        let flag = args[i].as_str();
        match flag {
            "--policy" => policy = Some(flag_value(args, &mut i, flag)?.into()),
            "--against" => against = Some(flag_value(args, &mut i, flag)?.into()),
            "--grid" => grid = Some(flag_value(args, &mut i, flag)?.into()),
            "--gate" => gate = Some(flag_value(args, &mut i, flag)?.into()),
            "--seeds" => seeds = Some(flag_value(args, &mut i, flag)?.into()),
            "--players" => players = parse(flag_value(args, &mut i, flag)?, flag)?,
            "--deals" => deals = parse(flag_value(args, &mut i, flag)?, flag)?,
            "--seed" => seed = parse(flag_value(args, &mut i, flag)?, flag)?,
            "--threads" => threads = parse(flag_value(args, &mut i, flag)?, flag)?,
            "--stack-bb" => stack_bb = parse(flag_value(args, &mut i, flag)?, flag)?,
            "--max-runouts" => max_runouts = Some(parse(flag_value(args, &mut i, flag)?, flag)?),
            "--a6" => {
                a6 = match flag_value(args, &mut i, flag)? {
                    "on" => true,
                    "off" => false,
                    v => return Err(format!("--a6: on or off, not {v:?}")),
                }
            }
            "--pick" => {
                pick = match flag_value(args, &mut i, flag)? {
                    "sample" => Pick::Sample,
                    "greedy" => Pick::Greedy,
                    v => return Err(format!("--pick: sample or greedy, not {v:?}")),
                }
            }
            "--load" => {
                let v = flag_value(args, &mut i, flag)?;
                load = Load::named(v).ok_or_else(|| format!("--load: read or map, not {v:?}"))?
            }
            "--tables" => tables = Some(flag_value(args, &mut i, flag)?.into()),
            "--out" => out = Some(flag_value(args, &mut i, flag)?.into()),
            "--deal-rows" => rows = Some(flag_value(args, &mut i, flag)?.into()),
            other => return Err(format!("unknown argument {other:?}\n\n{USAGE}")),
        }
        i += 1;
    }
    let held_out = |name: &str| -> Result<bool, String> {
        if name != "wide-h" {
            return Ok(false);
        }
        let g = gate.as_deref().ok_or(
            "the wide-h grid is LBR6-wide-H's, held back for gates (ROADMAP 2.6): name the \
             gate's registered allocation with --gate gate-...",
        )?;
        gate_registered(g, &find_seeds(seeds.as_deref())?)?;
        Ok(true)
    };
    match cmd.as_str() {
        "columns" => {
            let name = grid.ok_or("--grid is required")?;
            let g = Grid::named(&name, held_out(&name)?)?;
            Ok(g.column_names()
                .iter()
                .enumerate()
                .map(|(k, c)| format!("{k}: {c}"))
                .collect::<Vec<_>>()
                .join("\n"))
        }
        "eval" => {
            let path = policy.ok_or("--policy is required")?;
            let spec = against.ok_or("--against is required")?;
            let mlp = Mlp::load(Path::new(&path))?;
            if let Some(f) = &mlp.features {
                if f != FEATURES {
                    return Err(format!(
                        "{path}: features {f}, this program reads {FEATURES}"
                    ));
                }
            }
            if mlp.inputs() != TENSOR_LEN {
                return Err(format!("{path}: {} inputs, not {TENSOR_LEN}", mlp.inputs()));
            }
            let name = grid
                .or_else(|| mlp.grid.clone())
                .ok_or("--grid is required (the policy file names none)")?;
            let g = Grid::named(&name, held_out(&name)?)?;
            if mlp.outputs() != g.columns() {
                return Err(format!(
                    "{path}: {} columns, the {} grid has {}",
                    mlp.outputs(),
                    g.name,
                    g.columns()
                ));
            }
            let t = target(&spec, tables.as_deref(), load)?;
            let mut config = MatchConfig::new(&vec![0; players], deals, seed);
            config.stack = nlhe::Chips::from(stack_bb) * config.big_blind;
            config.threads = threads;
            if max_runouts.is_some() {
                config.max_runouts = max_runouts;
            }
            let ev = Evaluation {
                policy: Arc::new(mlp),
                policy_name: &path,
                target: t,
                against: &spec,
                grid: g,
                pick,
                a6,
            };
            let report = evaluate(&ev, &config).map_err(|e| e.to_string())?;
            let summary = report.summary();
            if let Some(path) = rows {
                let mut text = String::from("deal,hands,actual,all_in_equity,a6,averaged\n");
                for (k, d) in report.per_deal.iter().enumerate() {
                    text += &format!(
                        "{},{},{},{},{},{}\n",
                        config.first_deal + k as u64,
                        d.hands,
                        d.actual,
                        d.plain,
                        d.a6,
                        d.averaged
                    );
                }
                std::fs::write(&path, text).map_err(|e| format!("{}: {e}", path.display()))?;
            }
            if let Some(o) = out {
                let json = serde_json::to_string_pretty(&report).map_err(|e| e.to_string())?;
                std::fs::write(&o, json + "\n").map_err(|e| format!("{}: {e}", o.display()))?;
            }
            Ok(summary)
        }
        other => Err(format!("unknown command {other:?}\n\n{USAGE}")),
    }
}
