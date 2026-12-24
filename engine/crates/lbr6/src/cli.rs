//! The `lbr6` command line (`src/bin/lbr6.rs`), as a library so another crate can add
//! opponents of its own ([`OpponentHook`]): the search crate's `search lbr6` plays LBR6
//! against its six-max searcher, `search6:` (Phase 8b, S5), which this crate can't depend on.
//! The flags, the report and the deal rows are the same.

use std::path::{Path, PathBuf};
use std::process::ExitCode;

use arena::MatchConfig;
use blueprint::Load;

use crate::{opponent, opponents, run, Lbr6Config, Lbr6Match, Lbr6Setup, Opponent};

/// What an [`OpponentHook`] is asked for: a spec, with the command's `--tables` and
/// `--load`, and where it plays.
#[derive(Clone, Copy)]
pub struct Ask<'a> {
    pub spec: &'a str,
    pub tables: Option<&'a Path>,
    pub load: Load,
    /// Its place clockwise from LBR6 (1 to `players - 1`) when `--against` lists one spec a
    /// place; `None` for a spec that stands for every place, and for `--play`.
    pub place: Option<usize>,
    /// `--against`'s specs as given (one, or one a place from place 1).
    pub against: &'a [String],
    pub players: usize,
    /// LBR6's settings (`--settings`, as given).
    pub settings: &'a str,
    /// `--rotation`: the run is one stream at this rotation.
    pub rotation: Option<usize>,
}

/// Opponents for names [`opponent`] doesn't know: `Some` for a name the hook knows, `None`
/// for any other.
pub type OpponentHook<'a> = &'a dyn Fn(&Ask<'_>) -> Option<Result<Opponent, String>>;

/// No other opponents: the `lbr6` binary's.
pub fn opponents_only(_: &Ask<'_>) -> Option<Result<Opponent, String>> {
    None
}

fn opponent_or(hook: OpponentHook<'_>, ask: &Ask<'_>) -> Result<Opponent, String> {
    hook(ask).unwrap_or_else(|| opponent(ask.spec, ask.tables, ask.load))
}

pub const USAGE: &str = "\
lbr6 --against SPEC[,SPEC...] [--settings NAME] [--play SPEC] [--players N] [--deals N]
     [--first-deal K] [--rotation R] [--seed N] [--threads N] [--stack-bb N] [--a6 on|off]
     [--max-runouts N]
     [--preflop-boards N] [--flop-boards N] [--rake PCT,CAP[,nfnd]] [--load read|map]
     [--tables DIR] [--block N] [--out FILE] [--deal-rows FILE] [--by-line on|off]
     [--line-rows FILE [--row-detail on|off]] [--decision-rows FILE]

  --against SPEC     The opponents: one for every seat, or one per place clockwise from LBR6.
                     blueprint:FILE[?read=RULES] (a table strategy file; a lab file needs
                     lab.json beside it; RULES the blueprint's play-time rules, ROADMAP 4.1
                     item 2: never-all-in, last-node, or both joined by +), fold, call, jam,
                     min-raise, call-or-raise, random,
                     overfold:FOLD[:THRESHOLD], agent:NAME (an arena bot read through its
                     agent interface: tag, tag-loose, mixed, mixed-loose, ...),
                     route:BASE;PATCH[;SCOPE] (two table files: PATCH answers where a seat
                     other than the small blind limped, within SCOPE: all, pre, post, one,
                     hupost).
  --settings NAME    fcpa6 (default: --play before the flop, then fold, call, pot or all in),
                     wide-t (LBR6-wide-T: every street, 0.2/0.5/1/1.1/2 pots, min-raises, all
                     in, limps, opens of 2, 3.5 and 5 bb; also \"wide\"), wide-h (LBR6-wide-H,
                     the held-out grid: never run it before a gate, ROADMAP 2.6), fcpa-all,
                     fcpa-flop, fcpa-river (check or call until then), fc-all, fc6 (fcpa6
                     that never bets or raises after the flop: a diagnostic, in no gate),
                     off6 (fcpa6 with 0.5 and 2 pots in place of one: also a diagnostic).
  --play SPEC        LBR6's own strategy on the streets it plays (fcpa6: before the flop).
                     Default: the first opponent's. With fcpa6 it can be a file cut down to
                     the play before the flop (blueprint post-process --how before-the-flop).
  --players N        Table size, 2 to 6 (default 6).
  --deals N          Deals (default 1000), each played once from every seat.
  --first-deal K     Play deals K to K+N-1 of the seed's match (default 0): a shard of a
                     longer run, each deal the hand the whole run plays. The deal rows
                     carry the deal's number.
  --rotation R       Play each deal once, at rotation R of the duplicate set, on one thread
                     in deal order: one stream (L3's learning runs; the six streams R = 0 to 5
                     of a shard make its duplicate set, deal by deal).
  --seed N           Match seed (default 1).
  --threads N        Worker threads (default: every core).
  --stack-bb N       Starting stacks in big blinds (default 100; blinds 50/100).
  --a6 on|off        Score LBR6's showdowns with A6 as well (default on).
  --max-runouts N    Boards for all-in equity and A6's run-outs (default 10000).
  --preflop-boards N Boards LBR6 values a local preflop decision with (default 300).
  --flop-boards N    On the flop with two or more opponents, value with N of the 1,081
                     run-outs (default: all).
  --rake PCT,CAP[,nfnd]  The house's rake, as the arena takes it. Default none.
  --load read|map    Read strategy files into memory or memory-map them (default map).
  --tables DIR       Bucket tables for real table blueprints (default: the file's own).
  --block N          Deals a thread plays in a row (default 32).
  --out FILE         Save the report as JSON.
  --deal-rows FILE   Save every deal's figures as CSV (deal, hands, actual, all-in equity,
                     A6, hands averaged), in chips summed over the deal's replays.
  --by-line on|off   Break LBR6's result down by the line the hand took before the flop
                     (no-flop, sb-limped, limped, limp-raised, raised), alone, with the
                     players at the flop and with LBR6's position: the report's by_line
                     (default off: the report is then as without the flag).
  --line-rows FILE   Save every hand of LBR6's as CSV (deal, replay, position, line, players
                     at the flop, all-in equity, A6), in chips. Turns --by-line on.
  --row-detail on|off  With --line-rows, add LBR6's cards and the moves before the flop
                     (hole,preflop: lines::preflop_moves). Default off.
  --decision-rows FILE
                     Save every local decision of LBR6's as CSV: its street, opponents in,
                     the hand's line, the values of the action taken, of check or call and
                     of the best option, the chips in at the decision, and what it realized
                     (the final net plus those chips, real and all-in equity), in chips.
                     A diagnostic (src/decisions.rs); every other output is unchanged.";

pub fn usage(problem: &str) -> ExitCode {
    eprintln!("{problem}\n\n{USAGE}");
    ExitCode::from(2)
}

/// Runs the command on `args` (the flags, without the program's name).
pub fn main_with(args: impl IntoIterator<Item = String>, hook: OpponentHook<'_>) -> ExitCode {
    let mut against: Option<String> = None;
    let mut settings = "fcpa6".to_string();
    let mut play: Option<String> = None;
    let mut players = 6usize;
    let mut deals = 1000u64;
    let mut first_deal = 0u64;
    let mut rotation: Option<usize> = None;
    let mut seed = 1u64;
    let mut threads = 0usize;
    let mut stack_bb = 100u32;
    let mut a6 = true;
    let mut max_runouts: Option<u32> = Some(arena::DEFAULT_MAX_RUNOUTS);
    let mut preflop_boards: Option<u32> = None;
    let mut flop_boards: Option<u32> = None;
    let mut rake = format::Rake::NONE;
    let mut load = Load::Map;
    let mut tables: Option<PathBuf> = None;
    let mut block = arena::DEFAULT_BLOCK;
    let mut out: Option<PathBuf> = None;
    let mut rows: Option<PathBuf> = None;
    let mut by_line = false;
    let mut row_detail = false;
    let mut line_rows: Option<PathBuf> = None;
    let mut decision_rows: Option<PathBuf> = None;

    let mut args = args.into_iter();
    while let Some(flag) = args.next() {
        if flag == "--help" || flag == "-h" {
            println!("{USAGE}");
            return ExitCode::SUCCESS;
        }
        let Some(value) = args.next() else {
            return usage(&format!("{flag} needs a value"));
        };
        macro_rules! number {
            ($t:ty) => {
                match value.parse::<$t>() {
                    Ok(v) => v,
                    Err(_) => return usage(&format!("{flag}: {value:?} is not a number")),
                }
            };
        }
        match flag.as_str() {
            "--against" => against = Some(value),
            "--settings" => settings = value,
            "--play" => play = Some(value),
            "--players" => players = number!(usize),
            "--deals" => deals = number!(u64),
            "--first-deal" => first_deal = number!(u64),
            "--rotation" => rotation = Some(number!(usize)),
            "--seed" => seed = number!(u64),
            "--threads" => threads = number!(usize),
            "--stack-bb" => stack_bb = number!(u32),
            "--a6" => {
                a6 = match value.as_str() {
                    "on" => true,
                    "off" => false,
                    _ => return usage("--a6 on or off"),
                }
            }
            "--max-runouts" => max_runouts = Some(number!(u32)),
            "--preflop-boards" => preflop_boards = Some(number!(u32)),
            "--flop-boards" => flop_boards = Some(number!(u32)),
            "--rake" => match format::Rake::parse(&value) {
                Ok(r) => rake = r,
                Err(e) => return usage(&format!("--rake: {e}")),
            },
            "--load" => match Load::named(&value) {
                Some(l) => load = l,
                None => return usage("--load read or map"),
            },
            "--tables" => tables = Some(PathBuf::from(value)),
            "--block" => block = number!(u64),
            "--out" => out = Some(PathBuf::from(value)),
            "--deal-rows" => rows = Some(PathBuf::from(value)),
            "--row-detail" => {
                row_detail = match value.as_str() {
                    "on" => true,
                    "off" => false,
                    _ => return usage("--row-detail on or off"),
                }
            }
            "--by-line" => {
                by_line = match value.as_str() {
                    "on" => true,
                    "off" => false,
                    _ => return usage("--by-line on or off"),
                }
            }
            "--line-rows" => line_rows = Some(PathBuf::from(value)),
            "--decision-rows" => decision_rows = Some(PathBuf::from(value)),
            _ => return usage(&format!("unknown flag {flag}")),
        }
    }
    let Some(against) = against else {
        return usage("--against is required");
    };
    if !(2..=6).contains(&players) {
        return usage("--players: 2 to 6");
    }
    let Some(mut config) = Lbr6Config::named(&settings) else {
        return usage(&format!("unknown settings {settings:?}"));
    };
    if let Some(k) = preflop_boards {
        config.equity.preflop_boards = k.max(1);
    }
    config.equity.flop_boards = flop_boards;

    if rotation.is_some_and(|r| r >= players) {
        return usage(&format!("--rotation: 0 to {}", players - 1));
    }
    if rotation.is_some() && threads > 1 {
        return usage("--rotation plays one stream on one thread: --threads 1 or none");
    }
    let specs: Vec<String> = against.split(',').map(str::to_string).collect();
    let per_place = specs.len() > 1;
    let asked = Ask {
        spec: "",
        tables: tables.as_deref(),
        load,
        place: None,
        against: &specs,
        players,
        settings: &settings,
        rotation,
    };
    let ask = |spec: &str, place| opponent_or(hook, &Ask { spec, place, ..asked });
    let mut opponents = Vec::new();
    for (k, spec) in specs.iter().enumerate() {
        match ask(spec, per_place.then_some(k + 1)) {
            Ok(o) => opponents.push(o),
            Err(e) => {
                eprintln!("{e}");
                return ExitCode::FAILURE;
            }
        }
    }
    // Only LBR6 itself may use a file cut down to the play before the flop.
    let own_play = |spec: &str| {
        let read = if config.plays_only_before_the_flop() { opponents::play_before_the_flop } else { opponent };
        hook(&Ask { spec, ..asked }).unwrap_or_else(|| read(spec, tables.as_deref(), load))
    };
    let play_strategy = if config.plays() {
        match &play {
            Some(spec) => match own_play(spec) {
                Ok(o) => Some(o.strategy),
                Err(e) => {
                    eprintln!("{e}");
                    return ExitCode::FAILURE;
                }
            },
            None => Some(opponents[0].strategy.clone()),
        }
    } else {
        None
    };
    let plays_name = config
        .plays()
        .then(|| play.clone().unwrap_or_else(|| opponents[0].name.clone()));
    let mut setup = Lbr6Setup::new(
        config,
        opponents.iter().map(|o| o.strategy.clone()).collect(),
        play_strategy,
    );
    if decision_rows.is_some() {
        setup = setup.with_decision_rows();
    }
    let mut arena_config = MatchConfig::new(&vec![0; players], deals, seed)
        .with_block(block)
        .with_first_deal(first_deal);
    arena_config.stack = stack_bb * arena_config.big_blind;
    arena_config.threads = threads;
    if let Some(r) = rotation {
        arena_config = arena_config.fixed_rotation(r);
    }
    arena_config.max_runouts = max_runouts;
    arena_config.rake = rake;
    let m = Lbr6Match {
        arena: arena_config,
        a6,
        by_line: by_line || line_rows.is_some(),
    };
    let (report, per_deal, _) = match run(&setup, &opponents, plays_name.as_deref(), &m) {
        Ok(r) => r,
        Err(e) => {
            eprintln!("{e}");
            return ExitCode::FAILURE;
        }
    };
    println!("{}", report.summary());
    let json = serde_json::to_string_pretty(&report).expect("a report");
    match &out {
        Some(path) => {
            if let Err(e) = std::fs::write(path, json + "\n") {
                eprintln!("{}: {e}", path.display());
                return ExitCode::FAILURE;
            }
        }
        None => println!("{json}"),
    }
    if let Some(path) = rows {
        let mut text = String::from("deal,hands,actual,all_in_equity,a6,averaged\n");
        for (k, d) in per_deal.iter().enumerate() {
            text += &format!(
                "{},{},{},{},{},{}\n",
                first_deal + k as u64,
                d.hands,
                d.actual,
                d.plain,
                d.a6,
                d.averaged
            );
        }
        if let Err(e) = std::fs::write(&path, text) {
            eprintln!("{}: {e}", path.display());
            return ExitCode::FAILURE;
        }
    }
    if let Some(path) = decision_rows {
        let mut text = String::from(crate::DecisionRow::HEADER);
        text.push('\n');
        for r in &report.decision_rows {
            text += &r.row(players);
            text.push('\n');
        }
        if let Err(e) = std::fs::write(&path, text) {
            eprintln!("{}: {e}", path.display());
            return ExitCode::FAILURE;
        }
    }
    if let Some(path) = line_rows {
        let mut text = String::from(crate::LineHand::HEADER);
        if row_detail {
            text.push(',');
            text += crate::LineHand::HEADER_DETAIL;
        }
        text.push('\n');
        for h in &report.line_hands {
            text += &h.row(players);
            if row_detail {
                text.push(',');
                text += &h.detail();
            }
            text.push('\n');
        }
        if let Err(e) = std::fs::write(&path, text) {
            eprintln!("{}: {e}", path.display());
            return ExitCode::FAILURE;
        }
    }
    ExitCode::SUCCESS
}
