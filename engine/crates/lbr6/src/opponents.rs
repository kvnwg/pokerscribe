//! Opponents by name, for the command line: table blueprints, the chumps and the overfolder.
//!
//! - `blueprint:<file>`: a table strategy file. A file whose header records a table spec
//!   (Phase 8's real blueprints, Mark 3) is opened with its bucket tables (`tables`
//!   overrides the directory the file names); a lab file (no spec) with the `lab.json` next
//!   to it. `load` reads it whole or memory-maps it (A4: the same play either way).
//! - `fold`, `call`, `jam` (all in whenever it may), `min-raise`, `call-or-raise`,
//!   `random`: `lbr`'s chumps.
//! - `overfold:<fold>[:<threshold>]`: [`crate::Overfold`] (threshold 0.75 by default).
//! - `agent:<name>`: one of the arena's built-in agents (`tag`, `tag-loose`, `mixed`, ...)
//!   read through its agent interface ([`crate::AgentStrategy`]).
//!
//! B0 (`tools/b0_arena.py`) is an arena agent in Python: the same adapter reads it once it is
//! handed over from the bindings, at a cost that rules out a full reading for now (README.md,
//! "Any agent"). The six-max search agent (Phase 8b) will be read through its own
//! `lbr::Strategy` implementation, as the heads-up `search::SearchAgent` is.

use std::path::Path;
use std::sync::Arc;

use blueprint::{Load, TableBlueprint};
use lbr::{AlwaysCall, AlwaysFold, AlwaysRaise, CallOrRaise, RaiseSize, UniformRandom};

use crate::bots::Overfold;
use crate::lab;
use crate::player::Shared;

/// An opponent: its strategy and a name for reports.
#[derive(Clone)]
pub struct Opponent {
    pub name: String,
    pub strategy: Shared,
}

/// The opponent `spec` names (module docs).
pub fn opponent(spec: &str, tables: Option<&Path>, load: Load) -> Result<Opponent, String> {
    let strategy: Shared = if let Some(path) = spec.strip_prefix("blueprint:") {
        let path = Path::new(path);
        let header = blueprint::StrategyFile::read_header(path)
            .map_err(|e| format!("{}: {e}", path.display()))?;
        if header.table.is_some() {
            Arc::new(
                TableBlueprint::open(path, tables, load)
                    .map_err(|e| format!("{}: {e}", path.display()))?,
            )
        } else {
            Arc::new(lab::open(path, load).map_err(|e| format!("{}: {e}", path.display()))?)
        }
    } else if let Some(name) = spec.strip_prefix("agent:") {
        let agent = arena::bots::builtin(name).ok_or_else(|| format!("no arena agent {name:?}"))?;
        Arc::new(crate::AgentStrategy::new(agent))
    } else if let Some(rest) = spec.strip_prefix("overfold:") {
        let mut parts = rest.split(':');
        let number = |s: Option<&str>, default: f64| -> Result<f64, String> {
            s.map_or(Ok(default), |s| {
                s.parse()
                    .map_err(|_| format!("overfold: {s:?} is not a number"))
            })
        };
        let fold = number(parts.next(), 1.0)?;
        let threshold = number(parts.next(), 0.75)?;
        if !(0.0..=1.0).contains(&fold) {
            return Err(format!("overfold: a fold chance of {fold}"));
        }
        Arc::new(Overfold { threshold, fold })
    } else {
        match spec {
            "fold" => Arc::new(AlwaysFold),
            "call" => Arc::new(AlwaysCall),
            "jam" => Arc::new(AlwaysRaise {
                size: RaiseSize::AllIn,
            }),
            "min-raise" => Arc::new(AlwaysRaise {
                size: RaiseSize::Min,
            }),
            "call-or-raise" => Arc::new(CallOrRaise),
            "random" => Arc::new(UniformRandom::Kinds),
            _ => return Err(format!("unknown opponent {spec:?}")),
        }
    };
    Ok(Opponent {
        name: spec.to_string(),
        strategy,
    })
}
