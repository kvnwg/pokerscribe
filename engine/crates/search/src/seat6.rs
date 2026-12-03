//! Mark 4's agent by name (Phase 8b, S5): `search6:FILE[?OPTION&OPTION...]`, the six-max
//! searcher ([`Search6`]) on the table strategy file FILE, as `search table-match`, `search
//! lbr6`, the Python bindings (`run_match`, `Strategy`) and so `tools/compare.py` name it.
//! It plays at the table its file was trained for, without a rake or an ante.
//!
//! The options, in any order, each at most once (`&` between them, never a comma, which
//! separates the agents of a list):
//!
//! - `tables=DIR`: the file's bucket tables (default: the command's `--tables`, else the
//!   folder the file names);
//! - `leaf=FILE`: the leaf tables of its two-player turn starts (default `FILE.leaf`; they
//!   must be there, [`Search6::open`]);
//! - `read=RULES`: Mark 3's read rules (`blueprint::ReadRules`; R0 is
//!   `read=never-all-in`);
//! - `map=1|0` (or `on|off`): memory-map the files (default: the command's `--map`, else
//!   read them);
//! - `iters=F/T/R`: the iteration caps of a flop, a turn and a river solve (default the
//!   gate's, 400/300/1000; the exploitability targets stay the gate's);
//! - `work=F/T/R`: the limit's work caps by street ([`Limit::work`]), each a number or
//!   `none` (default none);
//! - `min=N`: the limit's minimum iterations ([`Limit::min_iterations`], default 32).
//!
//! Every other setting is [`SixSettings::gate`]'s. The limit's clock guard isn't offered: a
//! match must repeat.

use std::path::{Path, PathBuf};
use std::sync::Arc;

use abstract_game::Bucketer;
use blueprint::table_match::{match_spec, OtherSeat, TableMatch};
use blueprint::{Load, ReadRules, TableSpec};
use serde_json::json;

use crate::play::strategy_agent;
use crate::six::{Search6, SixSettings};

/// The prefix of the names.
pub const PREFIX: &str = "search6:";

/// A `search6:` name read (the module notes).
#[derive(Clone, Debug)]
pub struct Named {
    pub strategy: PathBuf,
    pub tables: Option<PathBuf>,
    pub leaf: Option<PathBuf>,
    pub read: ReadRules,
    /// `None`: the command's.
    pub load: Option<Load>,
    pub settings: SixSettings,
}

impl Named {
    /// A name after its prefix (`FILE[?OPTION&...]`).
    pub fn parse(rest: &str) -> Result<Named, String> {
        let (file, options) = match rest.split_once('?') {
            Some((file, options)) => (file, Some(options)),
            None => (rest, None),
        };
        if file.is_empty() {
            return Err("search6: needs a strategy file".into());
        }
        let mut named = Named {
            strategy: PathBuf::from(file),
            tables: None,
            leaf: None,
            read: ReadRules::default(),
            load: None,
            settings: SixSettings::gate(),
        };
        let mut seen: Vec<&str> = Vec::new();
        for option in options.into_iter().flat_map(|o| o.split('&')) {
            let (key, value) = option
                .split_once('=')
                .ok_or_else(|| format!("{option:?}: an option is KEY=VALUE"))?;
            if seen.contains(&key) {
                return Err(format!("{key}= is given twice"));
            }
            seen.push(key);
            match key {
                "tables" => named.tables = Some(PathBuf::from(value)),
                "leaf" => named.leaf = Some(PathBuf::from(value)),
                "read" => named.read = ReadRules::parse(value)?,
                "map" => {
                    named.load = Some(match value {
                        "1" | "on" => Load::Map,
                        "0" | "off" => Load::Read,
                        _ => return Err(format!("map={value}: map=1 or map=0")),
                    })
                }
                "iters" => {
                    let [f, t, r] = streets(key, value, |s| match number::<u32>(s) {
                        Some(0) | None => None,
                        x => x,
                    })?;
                    let two = &mut named.settings.two;
                    (
                        two.flop_iterations,
                        two.turn_iterations,
                        two.river_iterations,
                    ) = (f, t, r);
                }
                "work" => {
                    named.settings.limit.work = streets(key, value, |s| match s {
                        "none" => Some(None),
                        s => number::<u64>(s).filter(|&w| w > 0).map(Some),
                    })?;
                }
                "min" => {
                    named.settings.limit.min_iterations =
                        number(value).ok_or_else(|| format!("min={value}: a number"))?;
                }
                _ => {
                    return Err(format!(
                        "{key}=: the options are tables, leaf, read, map, iters, work and min"
                    ))
                }
            }
        }
        Ok(named)
    }

    /// The agent: the name's files with its settings. `tables` and `load` are the command's,
    /// for a name that gives none of its own.
    pub fn open(&self, tables: Option<&Path>, load: Load) -> Result<Search6, String> {
        Search6::open(
            &self.strategy,
            self.tables.as_deref().or(tables),
            self.leaf.as_deref(),
            self.read,
            self.settings.clone(),
            self.load.unwrap_or(load),
        )
        .map_err(|e| format!("{}: {e}", self.strategy.display()))
    }

    /// The name for reports: `search6:` and the file's name, then the options that change
    /// the play (`read`, `iters`, `work`, `min`) when they aren't the defaults, in that order;
    /// no directories.
    pub fn label(&self) -> String {
        let file = self.strategy.file_name().map_or_else(
            || self.strategy.display().to_string(),
            |n| n.to_string_lossy().into(),
        );
        let gate = SixSettings::gate();
        let mut options = Vec::new();
        if self.read != ReadRules::default() {
            options.push(format!("read={}", self.read.name()));
        }
        let two = &self.settings.two;
        let iters = [
            two.flop_iterations,
            two.turn_iterations,
            two.river_iterations,
        ];
        if iters
            != [
                gate.two.flop_iterations,
                gate.two.turn_iterations,
                gate.two.river_iterations,
            ]
        {
            options.push(format!("iters={}/{}/{}", iters[0], iters[1], iters[2]));
        }
        let limit = &self.settings.limit;
        if limit.work != gate.limit.work {
            let w: Vec<String> = limit
                .work
                .iter()
                .map(|w| w.map_or_else(|| "none".into(), |w| w.to_string()))
                .collect();
            options.push(format!("work={}", w.join("/")));
        }
        if limit.min_iterations != gate.limit.min_iterations {
            options.push(format!("min={}", limit.min_iterations));
        }
        if options.is_empty() {
            format!("{PREFIX}{file}")
        } else {
            format!("{PREFIX}{file}?{}", options.join("&"))
        }
    }
}

/// A number, `_` allowed between its digits.
fn number<T: std::str::FromStr>(s: &str) -> Option<T> {
    s.replace('_', "").parse().ok()
}

/// `F/T/R`, each read by `one`.
fn streets<T>(key: &str, value: &str, one: impl Fn(&str) -> Option<T>) -> Result<[T; 3], String> {
    let parts: Vec<T> = value
        .split('/')
        .map(&one)
        .collect::<Option<_>>()
        .ok_or_else(|| format!("{key}={value}: three positive numbers, flop/turn/river"))?;
    <[T; 3]>::try_from(parts)
        .map_err(|_| format!("{key}={value}: three positive numbers, flop/turn/river"))
}

/// What the agent did, for a report: its decisions as the limit counts them
/// ([`Search6::take_counts`], which this takes) and Mark 3's decisions and off-tree share.
pub fn report<B: Bucketer + Send + Sync>(agent: &Search6<B>) -> serde_json::Value {
    let c = agent.take_counts();
    json!({
        "decisions": c.decisions,
        "searched": c.searched,
        "work_capped": c.work_capped,
        "clock_stopped": c.clock_stopped,
        "fallback": c.fallback,
        "unsolved": c.unsolved,
        "pruned": c.pruned,
        "heaviest_work": c.heaviest_work,
        "blueprint_decisions": agent.bp.decisions(),
        "blueprint_off_tree_share": agent.bp.off_tree_share(),
    })
}

/// `search table-match`'s seats for `search6:` names ([`blueprint::table_match::SeatHook`]):
/// the name's agent ([`Named::open`], the command's `--tables` and `--map` for a name that
/// gives none), its file checked as the match checks the files (no rake, no ante), seated by
/// [`seat`].
pub fn table_seat(name: &str, m: &TableMatch) -> Option<Result<OtherSeat, String>> {
    let rest = name.strip_prefix(PREFIX)?;
    Some((|| {
        let named = Named::parse(rest)?;
        let spec = match_spec(&named.strategy, m.any_rake, m.any_ante)?;
        let agent = named.open(m.tables.as_deref(), m.load)?;
        Ok(seat(Arc::new(agent), named.label(), spec))
    })())
}

/// A loaded agent as a table-match seat: seated with [`strategy_agent`] (it reports the
/// probabilities it drew from, so AIVAT takes out the luck of its choices, and answers
/// nothing else), the same agent at every place its name has; in the line's `other_seats`,
/// [`report`]. `spec` is its file's table spec.
pub fn seat<B>(agent: Arc<Search6<B>>, label: String, spec: TableSpec) -> OtherSeat
where
    B: Bucketer + Send + Sync + 'static,
{
    let seated = Arc::clone(&agent);
    OtherSeat {
        make: Box::new(move |n| strategy_agent(n, Arc::clone(&seated))),
        label,
        spec,
        report: Box::new(move || report(&agent)),
    }
}

/// `search lbr6`'s opponents for `search6:` names ([`lbr6::cli::OpponentHook`]); the
/// command's `--tables` and `--load` for a name that gives none of its own.
pub fn lbr6_opponent(
    spec: &str,
    tables: Option<&Path>,
    load: Load,
) -> Option<Result<lbr6::Opponent, String>> {
    let rest = spec.strip_prefix(PREFIX)?;
    Some((|| {
        let named = Named::parse(rest)?;
        Ok(lbr6::Opponent {
            name: named.label(),
            strategy: Arc::new(named.open(tables, load)?),
        })
    })())
}
