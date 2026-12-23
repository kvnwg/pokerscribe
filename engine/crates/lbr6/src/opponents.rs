//! Opponents by name, for the command line: table blueprints, the chumps and the overfolder.
//!
//! - `blueprint:<file>`: a table strategy file. A file whose header records a table spec
//!   (Phase 8's real blueprints, Mark 3) is opened with its bucket tables (`tables`
//!   overrides the directory the file names); a lab file (no spec) with the `lab.json` next
//!   to it. `load` reads it whole or memory-maps it (A4: the same play either way).
//!   `blueprint:<file>?read=<rules>` plays it with `blueprint::ReadRules` (ROADMAP 4.1 item 2,
//!   e.g. `never-all-in`); without it, the default reading.
//! - `fold`, `call`, `jam` (all in whenever it may), `min-raise`, `call-or-raise`,
//!   `random`: `lbr`'s chumps.
//! - `overfold:<fold>[:<threshold>]`: [`crate::Overfold`] (threshold 0.75 by default).
//! - `agent:<name>`: one of the arena's built-in agents (`tag`, `tag-loose`, `mixed`, ...)
//!   read through its agent interface ([`crate::AgentStrategy`]).
//! - `no-own-limp:<spec>`: the opponent `<spec>` names, never limping itself
//!   ([`crate::no_own_limp`]: the limp remedies' play-time switch).
//! - `force:<line>:<spec>`: the strategy `<spec>` names, taking one preflop line wherever its
//!   spot comes ([`crate::force`]: the limp review's line-forced exploiter, for `--play`).
//!
//! B0 (`tools/b0_arena.py`) is an arena agent in Python: the same adapter reads it once it is
//! handed over from the bindings, at a cost that rules out a full reading for now (README.md,
//! "Any agent"). The six-max search agent (Phase 8b) will be read through its own
//! `lbr::Strategy` implementation, as the heads-up `search::SearchAgent` is.

use std::path::Path;
use std::sync::Arc;

use blueprint::{Load, ReadRules, TableBlueprint};
use lbr::{AlwaysCall, AlwaysFold, AlwaysRaise, CallOrRaise, RaiseSize, UniformRandom};

use crate::bots::Overfold;
use crate::lab;
use crate::player::Shared;

/// How an opponent with a seat of its own is seated: its agent, given its name in the match.
pub type SeatMaker = Arc<dyn Fn(&str) -> arena::Agent + Send + Sync>;

/// An opponent: its strategy and a name for reports, and optionally a seat of its own.
#[derive(Clone)]
pub struct Opponent {
    pub name: String,
    pub strategy: Shared,
    /// `None` (most): seated as its strategy ([`crate::strategy_agent`]). `Some`: seated by
    /// this, as an agent that also hears the end of each hand (L3's X learning from its
    /// hands); LBR6 still reads its strategy.
    pub seat: Option<SeatMaker>,
}

impl Opponent {
    /// An opponent seated as its strategy.
    pub fn new(name: impl Into<String>, strategy: Shared) -> Opponent {
        Opponent {
            name: name.into(),
            strategy,
            seat: None,
        }
    }
}

/// The opponent `spec` names (module docs).
pub fn opponent(spec: &str, tables: Option<&Path>, load: Load) -> Result<Opponent, String> {
    if let Some(rest) = spec.strip_prefix(crate::no_own_limp::PREFIX) {
        let inner = opponent(rest, tables, load)?;
        if inner.seat.is_some() {
            return Err(format!(
                "{spec}: an opponent with a seat of its own can't be switched"
            ));
        }
        let strategy: Shared = Arc::new(crate::NoOwnLimp::new(inner.strategy));
        return Ok(Opponent::new(spec, strategy));
    }
    if let Some(rest) = spec.strip_prefix(crate::force::PREFIX) {
        let (line, inner) = rest
            .split_once(':')
            .ok_or_else(|| format!("{spec}: force:LINE:SPEC"))?;
        let line = crate::force::Line::parse(line)?;
        let inner = opponent(inner, tables, load)?;
        if inner.seat.is_some() {
            return Err(format!(
                "{spec}: an opponent with a seat of its own can't be forced"
            ));
        }
        let strategy: Shared = Arc::new(crate::force::Force::new(line, inner.strategy));
        return Ok(Opponent::new(spec, strategy));
    }
    let strategy: Shared = if let Some(rest) = spec.strip_prefix("blueprint:") {
        let (path, rules) = ReadRules::split(rest)?;
        let path = Path::new(path);
        let header = blueprint::StrategyFile::read_header(path)
            .map_err(|e| format!("{}: {e}", path.display()))?;
        if header.table.is_some() {
            Arc::new(
                TableBlueprint::open(path, tables, load)
                    .map_err(|e| format!("{}: {e}", path.display()))?
                    .with_read_rules(rules),
            )
        } else {
            Arc::new(
                lab::open(path, load)
                    .map_err(|e| format!("{}: {e}", path.display()))?
                    .with_read_rules(rules),
            )
        }
    } else if let Some(rest) = spec.strip_prefix("route:") {
        Arc::new(blueprint::open_route(rest, load)?)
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
    Ok(Opponent::new(spec, strategy))
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn a_blueprint_opponent_takes_read_rules_and_refuses_unknown_ones() {
        let err = |spec: &str| opponent(spec, None, Load::Read).err().unwrap();
        // An unknown rule is refused before the file is looked at.
        let e = err("blueprint:/no/such/dir/six.bps?read=sometimes");
        assert!(e.contains("never-all-in"), "{e}");
        // A known rule, or none, gets as far as the file.
        for spec in [
            "blueprint:/no/such/dir/six.bps?read=never-all-in",
            "blueprint:/no/such/dir/six.bps?read=none",
            "blueprint:/no/such/dir/six.bps",
        ] {
            let e = err(spec);
            assert!(e.starts_with("/no/such/dir/six.bps: "), "{e}");
        }
    }

    #[test]
    fn force_wraps_the_strategy_it_names() {
        let o = opponent("force:limp-utg+call:call", None, Load::Read).unwrap();
        assert_eq!(o.name, "force:limp-utg+call:call");
        assert!(opponent("force:limp-sb:call", None, Load::Read).is_err());
        assert!(opponent("force:limp-utg", None, Load::Read).is_err());
        assert!(opponent("force:limp-utg:nobody", None, Load::Read).is_err());
    }

    #[test]
    fn no_own_limp_wraps_the_opponent_it_names() {
        let o = opponent("no-own-limp:call", None, Load::Read).unwrap();
        assert_eq!(o.name, "no-own-limp:call");
        assert!(o.seat.is_none());
        // The name inside is read as any other, errors included.
        let e = opponent(
            "no-own-limp:blueprint:/no/such/dir/six.bps?read=never-all-in",
            None,
            Load::Read,
        )
        .err()
        .unwrap();
        assert!(e.starts_with("/no/such/dir/six.bps: "), "{e}");
        assert!(opponent("no-own-limp:nobody", None, Load::Read).is_err());
    }
}
