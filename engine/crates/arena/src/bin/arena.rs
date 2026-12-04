//! Runs a match between the built-in test agents and prints or saves the report.

use std::path::PathBuf;
use std::process::ExitCode;

use arena::{bots, run_match, run_match_rows, save_rows, Aivat, Facing, MatchConfig, Stacks};

const USAGE: &str = "\
arena --agents A,B[,C...] [--players N | --lineup I,J,...] [--deals N] [--seed N] [--first-deal K]
      [--plain] [--no-equity] [--max-runouts N | --exact-equity] [--shared-randomness]
      [--stack-bb N] [--stacks KIND] [--blinds SB/BB] [--ante N] [--rake PCT,CAP[,nfnd]]
      [--threads N] [--out FILE] [--no-aivat | --aivat-facing NAME --aivat-boards N]
      [--rows FILE [--rows-agent I]]

  --agents A,B       Agents by name. Built in: fold call raise minraise jam random tag tag-loose
                     mixed mixed-loose.
  --players N        Table size, 2 to 6 (default 2). The second agent sits in each seat
                     in turn, the first agent in all the others.
  --lineup I,J,...   The agent (a number, 0 for the first) at each place of the table,
                     for any other mix. Its length is the table size.
  --deals N          Deals (default 10000). With duplicate play each is played once per
                     rotation of the lineup.
  --seed N           The match seed (default 1). The same seed gives the same result.
  --first-deal K     Play deals K to K+N-1 of the seed's match (default 0): a shard of a
                     longer match, each deal the hand that match plays. The rows carry the
                     deal's number.
  --plain            No duplicate play: each deal once, the lineup rotating by one seat a deal.
  --no-equity        Score the real chips when players are all in before the river.
  --max-runouts N    Average the all-in equity over at most N boards (default 10000: exact
                     on the flop and turn, 10000 random boards before the flop).
  --exact-equity     Average over every board, also before the flop (10 to 15 ms a hand).
  --shared-randomness  A seat gets the same random numbers in every replay of a deal.
  --stack-bb N       Starting stacks in big blinds (default 100).
  --stacks KIND      Each seat's stack: equal (default, --stack-bb), seats:A,B,... (one per
                     seat, the button first), drawn:A,B,... (each seat's drawn per deal from
                     these, the same in every replay), uneven (drawn:15,25,40,60,100,150,250)
                     or tourney (drawn:8,12,15,20,25,35,50,70); in big blinds.
  --blinds SB/BB     Blinds in chips (default 50/100).
  --ante N           Ante in chips (default 0).
  --rake PCT,CAP[,nfnd]  The house takes PCT percent of each pot, at most CAP big blinds
                     (\"none\" for no cap), only from hands that see a flop with nfnd: 5,3,nfnd
                     is the registered K1. Every figure is then net of the rake. Default none.
  --threads N        Worker threads (default: every core).
  --out FILE         Save the report as JSON.
  --no-aivat         Don't score the match with AIVAT as well (it costs 20 to 50 microseconds a
                     hand heads-up, more at six-max).
  --aivat-facing NAME  How AIVAT values a bet still to be answered: minimum-defense (default),
                     called or taken-back.
  --aivat-boards N   Boards AIVAT draws for its values before the flop (default 2000).
  --rows FILE        Also save every hand of one agent (by default the second) for
                     tools/variance.py: its real chips, the main score, AIVAT and AIVAT's
                     corrections by kind.
  --rows-agent I     The agent (a number, 0 for the first) whose hands --rows saves.";

fn usage(problem: &str) -> ExitCode {
    eprintln!("{problem}\n\n{USAGE}");
    ExitCode::from(2)
}

fn main() -> ExitCode {
    let mut names: Vec<String> = Vec::new();
    let mut players = 2usize;
    let mut lineup: Option<Vec<usize>> = None;
    let mut config = MatchConfig::heads_up(10_000, 1).with_aivat();
    let mut aivat = Aivat::default();
    let mut use_aivat = true;
    let mut stack_bb = 100u32;
    let mut stacks: Option<String> = None;
    let mut out: Option<PathBuf> = None;
    let mut rows_path: Option<PathBuf> = None;
    let mut rows_agent: Option<usize> = None;

    let mut args = std::env::args().skip(1);
    while let Some(arg) = args.next() {
        macro_rules! value {
            () => {
                match args.next() {
                    Some(v) => v,
                    None => return usage(&format!("{arg} needs a value")),
                }
            };
        }
        macro_rules! number {
            () => {{
                let v = value!();
                match v.parse() {
                    Ok(x) => x,
                    Err(_) => return usage(&format!("{arg}: {v:?} is not a number")),
                }
            }};
        }
        match arg.as_str() {
            "--agents" => names = value!().split(',').map(str::to_string).collect(),
            "--players" => players = number!(),
            "--lineup" => {
                let v = value!();
                match v.split(',').map(str::parse).collect() {
                    Ok(places) => lineup = Some(places),
                    Err(_) => return usage(&format!("--lineup: {v:?} is not a list of numbers")),
                }
            }
            "--deals" => config.deals = number!(),
            "--seed" => config.seed = number!(),
            "--first-deal" => config.first_deal = number!(),
            "--plain" => config.duplicate = false,
            "--no-equity" => config.all_in_equity = false,
            "--max-runouts" => config.max_runouts = Some(number!()),
            "--exact-equity" => config.max_runouts = None,
            "--shared-randomness" => config.shared_randomness = true,
            "--stack-bb" => stack_bb = number!(),
            "--stacks" => stacks = Some(value!()),
            "--rake" => {
                let v = value!();
                match format::Rake::parse(&v) {
                    Ok(rake) => config.rake = rake,
                    Err(e) => return usage(&format!("--rake: {e}")),
                }
            }
            "--blinds" => {
                let v = value!();
                let parts: Vec<&str> = v.split('/').collect();
                match (
                    parts.len(),
                    parts[0].parse(),
                    parts.get(1).map(|p| p.parse()),
                ) {
                    (2, Ok(sb), Some(Ok(bb))) => {
                        config.small_blind = sb;
                        config.big_blind = bb;
                    }
                    _ => return usage(&format!("--blinds: {v:?} is not SB/BB")),
                }
            }
            "--ante" => config.ante = number!(),
            "--threads" => config.threads = number!(),
            "--out" => out = Some(PathBuf::from(value!())),
            "--rows" => rows_path = Some(PathBuf::from(value!())),
            "--rows-agent" => rows_agent = Some(number!()),
            "--no-aivat" => use_aivat = false,
            "--aivat-facing" => {
                let v = value!();
                match Facing::parse(&v) {
                    Some(f) => aivat.facing = f,
                    None => {
                        return usage(&format!(
                            "--aivat-facing: {v:?} is not one of {}",
                            Facing::NAMES.join(", ")
                        ))
                    }
                }
            }
            "--aivat-boards" => aivat.boards = number!(),
            "-h" | "--help" => {
                println!("{USAGE}");
                return ExitCode::SUCCESS;
            }
            other => return usage(&format!("unknown option {other}")),
        }
    }

    if names.is_empty() {
        return usage("--agents is needed");
    }
    config.aivat = use_aivat.then_some(aivat);
    let mut agents = Vec::new();
    for name in &names {
        match bots::builtin(name) {
            Some(agent) => agents.push(agent),
            None => {
                return usage(&format!(
                    "unknown agent {name:?}; built in: {}",
                    bots::BUILTIN.join(" ")
                ))
            }
        }
    }
    config.lineup = match lineup {
        Some(places) => places,
        None if agents.len() == 2 && (2..=6).contains(&players) => {
            MatchConfig::one_against_the_rest(players, 1, 1).lineup
        }
        None => return usage("give 2 agents and --players 2 to 6, or a --lineup"),
    };
    config.stack = match stack_bb.checked_mul(config.big_blind) {
        Some(stack) => stack,
        None => return usage("--stack-bb: the stack is too large"),
    };
    if let Some(kind) = stacks {
        config.stacks = match Stacks::parse(&kind, config.big_blind) {
            Ok(s) => s,
            Err(e) => return usage(&format!("--stacks: {e}")),
        };
    }

    let rows_agent = rows_agent.unwrap_or(1.min(agents.len() - 1));
    let result = match &rows_path {
        None => run_match(&config, &agents).map(|r| (r, Vec::new())),
        Some(_) => run_match_rows(&config, &agents, rows_agent),
    };
    let (report, rows) = match result {
        Ok(x) => x,
        Err(e) => {
            eprintln!("{e}");
            return ExitCode::FAILURE;
        }
    };
    if let Some(path) = &rows_path {
        let header = serde_json::json!({
            "agent": rows_agent,
            "agents": names,
            "config": config,
        });
        if let Err(e) = save_rows(path, header, &rows) {
            eprintln!("{}: {e}", path.display());
            return ExitCode::FAILURE;
        }
        println!("saved {} rows to {}", rows.len(), path.display());
    }
    println!("{}", report.summary());
    if let Some(path) = out {
        if let Err(e) = report.save(&path) {
            eprintln!("{}: {e}", path.display());
            return ExitCode::FAILURE;
        }
        println!("saved {}", path.display());
    }
    ExitCode::SUCCESS
}
