//! `table-match` as a library: table strategy files against each other in the arena, as
//! Phase 8's gate plays them (duplicate, all-in equity, AIVAT beside the main figure), each
//! file seated with [`crate::seat::answering_agent`]. `blueprint table-match` runs it with
//! the files alone; another crate can seat agents of its own beside them (the search crate's
//! `search6:` names, `search table-match`, Phase 8b's S5) through a [`SeatHook`], since this
//! crate can't depend on theirs. With no other seat the command's line is what it was.

use std::collections::HashMap;
use std::io::Write;
use std::path::{Path, PathBuf};
use std::sync::Arc;
use std::time::Instant;

use arena::Agent;
use serde_json::json;

use crate::buckets::Buckets;
use crate::file::{check_ante, check_rake};
use crate::probs::{resident_split, Load};
use crate::spec::{rake_chips, TableSpec};
use crate::table_play::{ReadRules, TableBlueprint};
use crate::train::peak_resident_bytes;

/// What a `table-match` plays (the command's options, `blueprint table-match`'s usage).
#[derive(Clone, Debug)]
pub struct TableMatch {
    /// The agents, as `--strategies` lists them: `FILE[?read=RULES]`, or a name a
    /// [`SeatHook`] knows.
    pub strategies: Vec<String>,
    /// `--tables`: the files' bucket tables (default: each file's own).
    pub tables: Option<PathBuf>,
    pub deals: u64,
    pub seed: u64,
    /// `--first-deal`: play deals `first_deal` to `first_deal + deals - 1` of the seed's match,
    /// a shard of a longer run (`arena::MatchConfig::first_deal`; `--rows` carries each
    /// hand's deal number).
    pub first_deal: u64,
    /// `--map`: read the strategy files or map them.
    pub load: Load,
    /// `--lineup`: the agent at each place (default: the second at one place, the first at
    /// the others).
    pub lineup: Option<Vec<usize>>,
    /// `--threads` (0: every core).
    pub threads: usize,
    pub shared_randomness: bool,
    pub aivat: bool,
    /// `--rows`: every hand of the agent at the first place, for tools/variance.py.
    pub rows: Option<PathBuf>,
    /// `--out`: the arena's report.
    pub out: Option<PathBuf>,
    /// `--any-rake 1`, `--any-ante 1`: play a file trained with a rake or an ante anyway.
    pub any_rake: bool,
    pub any_ante: bool,
    /// `--rotation R`: every deal once at rotation R, on one thread in deal order
    /// (`arena::MatchConfig::fixed_rotation`; L3's learning runs). `None`: duplicate.
    pub rotation: Option<usize>,
}

impl TableMatch {
    /// The defaults of `blueprint table-match`: 10,000 deals on seed 1, files read into
    /// memory, AIVAT on.
    pub fn new(strategies: Vec<String>) -> TableMatch {
        TableMatch {
            strategies,
            tables: None,
            deals: 10_000,
            seed: 1,
            first_deal: 0,
            load: Load::Read,
            lineup: None,
            threads: 0,
            shared_randomness: false,
            aivat: true,
            rows: None,
            out: None,
            any_rake: false,
            any_ante: false,
            rotation: None,
        }
    }
}

/// An agent another crate seats for a name it knows.
pub struct OtherSeat {
    /// The agent, given its name in the match (`I:LABEL`, I its place in `--strategies`).
    pub make: Box<dyn Fn(&str) -> Agent>,
    /// The name without its directories, for the agent's name.
    pub label: String,
    /// The table spec of the strategy file it plays (players and stack are checked against
    /// the others').
    pub spec: TableSpec,
    /// Its entry in the line's `other_seats`, read after the match (what it did: counts).
    pub report: Box<dyn Fn() -> serde_json::Value>,
}

/// Seats for names this crate doesn't know: `Some` for a name the hook knows, `None` for any
/// other (a strategy file). Called once for each distinct name.
pub type SeatHook<'a> = &'a dyn Fn(&str, &TableMatch) -> Option<Result<OtherSeat, String>>;

/// No other seats: `blueprint table-match`'s files alone.
pub fn files_only(_: &str, _: &TableMatch) -> Option<Result<OtherSeat, String>> {
    None
}

/// `table-match` on the command line: `flags` are the options after the command word
/// (`--strategies A,B --deals N ...`, each with a value), as `blueprint table-match` and
/// `search table-match` take them. Prints the JSON line and appends it to `--log FILE`.
///
/// `--strategies` lists the agents, files of one table game; the same file twice plays it
/// against itself (it is loaded once, and every seat shares a file). `--lineup` is the agent
/// at each place, by default the second at one place and the first at the others, so the
/// second's result is the one to read. A file written `FILE?read=RULES` plays with those read
/// rules (`ReadRules`, ROADMAP 4.1 item 2; loaded apart from the same file without them).
/// `--aivat off` leaves AIVAT out; `--map on` maps the files; `--tables DIR`, `--threads`,
/// `--shared-randomness on`, `--rows FILE`, `--out FILE`, `--any-rake 1`, `--any-ante 1`,
/// `--first-deal K` (a shard: deals K to K + `--deals` - 1 of the seed's match), `--rotation
/// R` (every deal once at rotation R, on one thread in deal order: one stream, whose rows are
/// the duplicate match's at R; `--threads` is then 1).
pub fn command(flags: &[String], other: SeatHook<'_>) -> Result<(), String> {
    let opts = parse_flags(flags)?;
    let m = from_flags(&opts)?;
    let line = run(&m, other)?;
    println!("{line}");
    if let Some(p) = opts.get("log") {
        let mut f = std::fs::OpenOptions::new()
            .create(true)
            .append(true)
            .open(p)
            .map_err(|e| e.to_string())?;
        writeln!(f, "{line}").map_err(|e| e.to_string())?;
    }
    Ok(())
}

/// `--name value` pairs, every flag with a value.
pub fn parse_flags(items: &[String]) -> Result<HashMap<String, String>, String> {
    let mut map = HashMap::new();
    let mut it = items.iter();
    while let Some(key) = it.next() {
        let Some(name) = key.strip_prefix("--") else {
            return Err(format!("expected an option, got {key:?}"));
        };
        let value = it.next().ok_or_else(|| format!("--{name} needs a value"))?;
        map.insert(name.to_string(), value.clone());
    }
    Ok(map)
}

/// The match the flags describe.
pub fn from_flags(opts: &HashMap<String, String>) -> Result<TableMatch, String> {
    let get = |name: &str| opts.get(name).map(String::as_str);
    fn num<T: std::str::FromStr>(v: Option<&str>, name: &str, default: T) -> Result<T, String> {
        match v {
            None => Ok(default),
            Some(v) => v
                .replace('_', "")
                .parse()
                .map_err(|_| format!("--{name}: {v:?} is not a number")),
        }
    }
    let on_off = |name: &str, default: bool| -> Result<bool, String> {
        match get(name) {
            None => Ok(default),
            Some("on") => Ok(true),
            Some("off") => Ok(false),
            Some(other) => Err(format!("--{name}: on or off, not {other:?}")),
        }
    };
    let zero_one = |name: &str| -> Result<bool, String> {
        match num(get(name), name, 0u32)? {
            0 => Ok(false),
            1 => Ok(true),
            x => Err(format!("--{name}: 0 or 1, not {x}")),
        }
    };
    let list = get("strategies").ok_or("--strategies is required")?;
    let mut m = TableMatch::new(
        list.split(',')
            .filter(|s| !s.is_empty())
            .map(String::from)
            .collect(),
    );
    m.tables = get("tables").map(PathBuf::from);
    m.deals = num(get("deals"), "deals", 10_000)?;
    m.seed = num(get("seed"), "seed", 1)?;
    m.first_deal = num(get("first-deal"), "first-deal", 0)?;
    m.load = if on_off("map", false)? {
        Load::Map
    } else {
        Load::Read
    };
    m.lineup = match get("lineup") {
        Some(l) => Some(
            l.split(',')
                .map(|x| x.parse().map_err(|_| format!("--lineup: {l:?}")))
                .collect::<Result<_, _>>()?,
        ),
        None => None,
    };
    m.threads = num(get("threads"), "threads", 0)?;
    m.shared_randomness = on_off("shared-randomness", false)?;
    m.aivat = on_off("aivat", true)?;
    m.rows = get("rows").map(PathBuf::from);
    m.out = get("out").map(PathBuf::from);
    m.any_rake = zero_one("any-rake")?;
    m.any_ante = zero_one("any-ante")?;
    m.rotation = match get("rotation") {
        None => None,
        Some(v) => Some(num(Some(v), "rotation", 0usize)?),
    };
    if m.rotation.is_some() && m.threads > 1 {
        return Err("--rotation plays one stream on one thread: --threads 1 or none".into());
    }
    Ok(m)
}

enum Loaded {
    File {
        path: PathBuf,
        rule: ReadRules,
        bp: Arc<TableBlueprint<Arc<Buckets>>>,
        spec: TableSpec,
    },
    Other {
        name: String,
        seat: OtherSeat,
    },
}

impl Loaded {
    fn spec(&self) -> &TableSpec {
        match self {
            Loaded::File { spec, .. } => spec,
            Loaded::Other { seat, .. } => &seat.spec,
        }
    }

    fn where_from(&self) -> String {
        match self {
            Loaded::File { path, .. } => path.display().to_string(),
            Loaded::Other { name, .. } => name.clone(),
        }
    }
}

/// A table strategy file's spec, refused when it has a rake or an ante the match doesn't
/// (`--any-rake 1`, `--any-ante 1` to play it anyway).
pub fn match_spec(path: &Path, any_rake: bool, any_ante: bool) -> Result<TableSpec, String> {
    let spec = TableBlueprint::spec_of(path)
        .map_err(|e| format!("{}: {e}", path.display()))?
        .ok_or_else(|| format!("{}: not a table strategy file", path.display()))?;
    // The match has no rake.
    check_rake(&rake_chips(&spec.rake)?, &nlhe::Rake::NONE, any_rake)
        .map_err(|e| format!("{}: {e} (--any-rake 1)", path.display()))?;
    // Nor an ante.
    check_ante(spec.ante, 0, any_ante)
        .map_err(|e| format!("{}: {e} (--any-ante 1)", path.display()))?;
    Ok(spec)
}

/// Plays the match and returns the command's JSON line: the arena's report, the time the
/// agents took to load, the peak memory, each file's decisions and off-tree share, and, when
/// a hook seated any, each other seat's report (`other_seats`).
pub fn run(m: &TableMatch, other: SeatHook<'_>) -> Result<serde_json::Value, String> {
    run_scored(m, other, None)
}

/// [`run`] with a scorer of the caller's for the main figure (`None`: all-in equity, as
/// always). `--rows` keeps the arena's own.
pub fn run_scored(
    m: &TableMatch,
    other: SeatHook<'_>,
    scorer: Option<&dyn arena::Scorer>,
) -> Result<serde_json::Value, String> {
    let names: Vec<&str> = m
        .strategies
        .iter()
        .map(String::as_str)
        .filter(|s| !s.is_empty())
        .collect();
    if names.len() < 2 {
        return Err(
            "--strategies: two files or more (the same file twice plays it against itself)".into(),
        );
    }
    let started = Instant::now();
    let mut loaded: Vec<Loaded> = Vec::new();
    let mut agents = Vec::new();
    for (i, name) in names.iter().enumerate() {
        // A name another crate knows is loaded once, however many places name it.
        let known = loaded
            .iter()
            .position(|l| matches!(l, Loaded::Other { name: n, .. } if n == name));
        let k = match known {
            Some(k) => Some(k),
            None => match other(name, m) {
                Some(seat) => {
                    let seat = seat.map_err(|e| format!("--strategies: {name}: {e}"))?;
                    loaded.push(Loaded::Other {
                        name: name.to_string(),
                        seat,
                    });
                    Some(loaded.len() - 1)
                }
                None => None,
            },
        };
        if let Some(k) = k {
            let Loaded::Other { seat, .. } = &loaded[k] else {
                unreachable!("an other seat");
            };
            agents.push((seat.make)(&format!("{i}:{}", seat.label)));
            continue;
        }
        let (path, rule) = ReadRules::split(name).map_err(|e| format!("--strategies: {e}"))?;
        let path = PathBuf::from(path);
        let k = match loaded.iter().position(
            |l| matches!(l, Loaded::File { path: p, rule: r, .. } if *p == path && *r == rule),
        ) {
            Some(k) => k,
            None => {
                let spec = match_spec(&path, m.any_rake, m.any_ante)?;
                let bp = TableBlueprint::open(&path, m.tables.as_deref(), m.load)
                    .map_err(|e| format!("{}: {e}", path.display()))?
                    .with_read_rules(rule);
                loaded.push(Loaded::File {
                    path: path.clone(),
                    rule,
                    bp: Arc::new(bp),
                    spec,
                });
                loaded.len() - 1
            }
        };
        let Loaded::File { bp, .. } = &loaded[k] else {
            unreachable!("a file");
        };
        let mut file = path.file_name().map_or_else(
            || path.display().to_string(),
            |n| n.to_string_lossy().into(),
        );
        if rule != ReadRules::default() {
            file = format!("{file}?read={}", rule.name());
        }
        agents.push(crate::seat::answering_agent(
            &format!("{i}:{file}"),
            Arc::clone(bp),
        ));
    }
    let first = loaded[0].spec().clone();
    for l in &loaded[1..] {
        let spec = l.spec();
        if (spec.players, spec.stack_bb) != (first.players, first.stack_bb) {
            return Err(format!(
                "{}: {} players at {} bb, the first file {} at {} bb",
                l.where_from(),
                spec.players,
                spec.stack_bb,
                first.players,
                first.stack_bb
            ));
        }
    }
    let load_seconds = started.elapsed().as_secs_f64();
    let lineup: Vec<usize> = match &m.lineup {
        Some(l) => l.clone(),
        None => arena::MatchConfig::one_against_the_rest(first.players, 1, 1).lineup,
    };
    if lineup.len() != first.players {
        return Err(format!(
            "--lineup: {} places, the files are for {} players",
            lineup.len(),
            first.players
        ));
    }
    if let Some(&i) = lineup.iter().find(|&&i| i >= agents.len()) {
        return Err(format!(
            "--lineup: agent {i}, but {} are given",
            agents.len()
        ));
    }
    let mut config =
        arena::MatchConfig::new(&lineup, m.deals, m.seed).with_first_deal(m.first_deal);
    config.stack = first
        .stack_bb
        .checked_mul(config.big_blind)
        .ok_or("the files' stack is too large")?;
    config.threads = m.threads;
    config.shared_randomness = m.shared_randomness;
    if let Some(r) = m.rotation {
        config = config.fixed_rotation(r);
    }
    if m.aivat {
        config.aivat = Some(arena::Aivat::default());
    }
    // --rows: every hand of the agent at the first place of the lineup (the one being
    // measured), for tools/variance.py. The report is the same either way.
    let report = match &m.rows {
        None => match scorer {
            None => arena::run_match(&config, &agents),
            Some(s) => arena::run_match_scored(&config, &agents, s),
        }
        .map_err(|e| e.to_string())?,
        Some(rows_path) => {
            let (report, rows) =
                arena::run_match_rows(&config, &agents, lineup[0]).map_err(|e| e.to_string())?;
            let header = json!({
                "agent": lineup[0],
                "agents": names,
                "config": config,
            });
            arena::save_rows(rows_path, header, &rows)
                .map_err(|e| format!("{}: {e}", rows_path.display()))?;
            report
        }
    };
    if let Some(out) = &m.out {
        report
            .save(out)
            .map_err(|e| format!("{}: {e}", out.display()))?;
    }
    let mut line = json!({
        "command": "table-match",
        "strategies": names,
        "lineup": lineup,
        "deals": m.deals,
        "seed": m.seed,
        "load_seconds": load_seconds,
        "seconds": started.elapsed().as_secs_f64(),
        "peak_resident_bytes": peak_resident_bytes(),
        "report": report,
    });
    // A shard says where it starts; a whole match's line is as before.
    if m.first_deal > 0 {
        line["first_deal"] = json!(m.first_deal);
    }
    if let Some(r) = m.rotation {
        line["rotation"] = json!(r);
    }
    // Each file and rule set opened (one entry however many seats play it): the decisions it
    // answered and the share of them off the abstract tree (safeguard 2's free checks report
    // it). AIVAT's questions to the agents count too, so read it as a share.
    line["off_tree"] = json!(loaded
        .iter()
        .filter_map(|l| match l {
            Loaded::File { path, rule, bp, .. } => Some(json!({
                "file": path.file_name().map(|n| n.to_string_lossy().to_string()),
                "read": (*rule != ReadRules::default()).then(|| rule.name()),
                "decisions": bp.decisions(),
                "off_tree_share": bp.off_tree_share(),
            })),
            Loaded::Other { .. } => None,
        })
        .collect::<Vec<_>>());
    let others: Vec<serde_json::Value> = loaded
        .iter()
        .filter_map(|l| match l {
            Loaded::Other { name, seat } => {
                let mut r = (seat.report)();
                r["name"] = json!(name);
                Some(r)
            }
            Loaded::File { .. } => None,
        })
        .collect();
    if !others.is_empty() {
        line["other_seats"] = json!(others);
    }
    if m.load.is_map() {
        // Mapped files: say so, with the memory now split into private and mapped pages.
        line["load"] = json!(m.load.name());
        line["resident_now"] = json!(resident_split());
    }
    Ok(line)
}
