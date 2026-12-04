//! `blueprint latency record|run|hardest`: the arena's latency harness
//! (`arena::latency::cli`, the arena's README, "Latency") with table strategy files as agents,
//! and a hook for agents another crate builds (`search table-latency`'s `search6:` names,
//! `search::seat6`), as [`crate::table_match::command`] has for seats.
//!
//! `blueprint:FILE[?read=RULES]` is the file seated as the arena seats it
//! ([`crate::seat::answering_agent`]), with its play-time read rules ([`ReadRules`]);
//! `--tables DIR` gives its bucket tables (default: the file's own) and `--map off` reads it
//! into memory instead of mapping it (mapped by default, as Mark 3 is played). Each file and
//! rule set is opened once, however many seats name it, and its opening is timed as the
//! agent's initialization, off the decision clock. A name the hook knows is its agent, opened
//! once a name and timed the same way. Every other name is one of the arena's bots or the
//! harness's test bots. The harness plays without a rake or an ante, so a file trained with
//! either is refused.

use std::cell::RefCell;
use std::collections::HashMap;
use std::path::{Path, PathBuf};
use std::sync::Arc;
use std::time::Instant;

use arena::Agent;
use serde_json::{Map, Value};

use crate::{Buckets, Load, ReadRules, TableBlueprint};

/// What a hook is given: the command, its `--tables` and `--map`, and all its options (for
/// options of the hook's own).
pub struct Latency<'a> {
    /// `record`, `run` or `hardest`.
    pub command: &'a str,
    pub tables: Option<&'a Path>,
    pub load: Load,
    pub opts: &'a HashMap<String, String>,
}

/// An agent a hook opened: the agent, the name its report goes under, and what it did
/// (read after a `run`, into the report's `seats`).
pub struct LatencySeat {
    pub agent: Agent,
    pub label: String,
    pub report: Box<dyn Fn() -> Value>,
}

/// Agents for names this crate doesn't know: `Some` for a name the hook knows, `None` for
/// any other.
pub type LatencyHook<'a> = &'a dyn Fn(&str, &Latency<'_>) -> Option<Result<LatencySeat, String>>;

/// No other agents: `blueprint latency`'s files and bots alone.
pub fn files_only(_: &str, _: &Latency<'_>) -> Option<Result<LatencySeat, String>> {
    None
}

type Opened = Arc<TableBlueprint<Arc<Buckets>>>;

/// The latency command on the command line: `args` are the command word and its options
/// (`run --agent A --fallback F ...`), as `blueprint latency` and `search table-latency` take
/// them.
pub fn command(args: &[String], hook: LatencyHook<'_>) -> Result<(), String> {
    let Some(cmd) = args.first() else {
        return Err(
            "latency record|run|hardest --option value ... (the arena's README, \"Latency\")"
                .into(),
        );
    };
    let opts = arena::latency::cli::parse(&args[1..])?;
    let tables = opts.get("tables").map(PathBuf::from);
    let load = match opts.get("map").map(String::as_str) {
        None | Some("on") => Load::Map,
        Some("off") => Load::Read,
        Some(other) => return Err(format!("--map: on or off, not {other:?}")),
    };
    let context = Latency {
        command: cmd,
        tables: tables.as_deref(),
        load,
        opts: &opts,
    };
    let files: RefCell<Vec<(PathBuf, ReadRules, Opened)>> = RefCell::new(Vec::new());
    // The hook's agents, once a name: (name, agent, label, report).
    type Hooked = (String, Agent, String, Box<dyn Fn() -> Value>);
    let hooked: RefCell<Vec<Hooked>> = RefCell::new(Vec::new());
    let resolve = |name: &str| -> Result<(Agent, f64), String> {
        let t0 = Instant::now();
        if let Some(rest) = name.strip_prefix("blueprint:") {
            let bp = open_file(rest, tables.as_deref(), load, &files)
                .map_err(|e| format!("{name}: {e}"))?;
            let agent = crate::seat::answering_agent(name, bp);
            return Ok((agent, t0.elapsed().as_secs_f64() * 1000.0));
        }
        let known = hooked
            .borrow()
            .iter()
            .find(|h| h.0 == name)
            .map(|h| h.1.clone());
        if let Some(agent) = known {
            return Ok((agent, 0.0));
        }
        match hook(name, &context) {
            Some(seat) => {
                let seat = seat?;
                hooked.borrow_mut().push((
                    name.to_string(),
                    seat.agent.clone(),
                    seat.label,
                    seat.report,
                ));
                Ok((seat.agent, t0.elapsed().as_secs_f64() * 1000.0))
            }
            None => arena::bots::builtin(name)
                .or_else(|| arena::latency::testbots::by_name(name))
                .map(|a| (a, 0.0))
                .ok_or_else(|| format!("unknown agent {name:?}")),
        }
    };
    let seats = || -> Value {
        let h = hooked.borrow();
        if h.is_empty() {
            return Value::Null;
        }
        Value::Object(
            h.iter()
                .map(|(_, _, label, report)| (label.clone(), report()))
                .collect::<Map<String, Value>>(),
        )
    };
    arena::latency::cli::main_with(cmd, &opts, &resolve, &seats)
}

/// `FILE[?read=RULES]` opened (once for each file and rule set): its spec checked for the
/// harness's table (no rake, no ante).
fn open_file(
    rest: &str,
    tables: Option<&Path>,
    load: Load,
    files: &RefCell<Vec<(PathBuf, ReadRules, Opened)>>,
) -> Result<Opened, String> {
    let (path, rules) = ReadRules::split(rest)?;
    let path = PathBuf::from(path);
    let known = files
        .borrow()
        .iter()
        .find(|(p, r, _)| *p == path && *r == rules)
        .map(|(_, _, b)| Arc::clone(b));
    if let Some(b) = known {
        return Ok(b);
    }
    let shown = |e: String| format!("{}: {e}", path.display());
    let spec = TableBlueprint::spec_of(&path)
        .map_err(|e| shown(e.to_string()))?
        .ok_or_else(|| shown("not a table strategy file".into()))?;
    crate::check_rake(&crate::rake_chips(&spec.rake)?, &nlhe::Rake::NONE, false).map_err(shown)?;
    crate::check_ante(spec.ante, 0, false).map_err(shown)?;
    let b: Opened = Arc::new(
        TableBlueprint::open(&path, tables, load)
            .map_err(|e| shown(e.to_string()))?
            .with_read_rules(rules),
    );
    files.borrow_mut().push((path, rules, Arc::clone(&b)));
    Ok(b)
}
