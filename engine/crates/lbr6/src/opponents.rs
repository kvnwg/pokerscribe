//! Opponents by name, for the command line: table blueprints, the chumps and the overfolder.
//!
//! - `blueprint:<file>`: a table strategy file. A file whose header records a table spec
//!   (Phase 8's real blueprints, Mark 3) is opened with its bucket tables (`tables`
//!   overrides the directory the file names); a lab file (no spec) with the `lab.json` next
//!   to it. `load` reads it whole or memory-maps it (A4: the same play either way).
//!   `blueprint:<file>?read=<rules>` plays it with `blueprint::ReadRules` (ROADMAP 4.1 item 2,
//!   e.g. `never-all-in`); without it, the default reading. The arena's own name for a file works
//!   too, `blueprint:<file>?tables=<dir>&read=<rules>&map=1`: its tables come before `tables`, so
//!   two files with different card groups can meet (`--against` and `--play`); `load` still
//!   decides how the file is read.
//! - `lbr-fold`, `lbr-call`, `lbr-jam` (all in whenever it may), `lbr-min-raise`,
//!   `lbr-call-or-raise`, `lbr-random`: `lbr`'s chumps, by the names of the one list
//!   (`arena::names`). This command line's first names for them (`fold`, `random`, ...) keep
//!   their meaning ([`arena::names::from_lbr6`]).
//! - `overfold:<fold>[:<threshold>]`: [`crate::Overfold`] (threshold 0.75 by default).
//! - `agent:<name>`: one of the arena's built-in agents (`tag`, `tag-loose`, `mixed`, ...)
//!   read through its agent interface ([`crate::AgentStrategy`]).
//! - `no-own-limp:<spec>`: the opponent `<spec>` names, never limping itself
//!   ([`crate::no_own_limp`]: the limp remedies' play-time switch).
//! - `cut:<share>:<spec>`: the strategy `<spec>` names without its moves under that share
//!   ([`crate::cut`]: the exam's known bad file, from what a file says at the table).
//! - `force:<line>:<spec>`: the strategy `<spec>` names, taking one preflop line wherever its
//!   spot comes ([`crate::force`]: the limp review's line-forced exploiter, for `--play`).
//!
//! B0 (`tools/b0_arena.py`) is an arena agent in Python: the same adapter reads it once it is
//! handed over from the bindings, at a cost that rules out a full reading for now (README.md,
//! "Any agent"). The six-max search agent (Phase 8b) will be read through its own
//! `lbr::Strategy` implementation, as the heads-up `search::SearchAgent` is.

use std::path::Path;
use std::sync::Arc;

use arena::names;
use blueprint::{before_flop, Load, ReadRules, TableBlueprint};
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
    named(spec, tables, load, false)
}

/// The strategy `spec` names for LBR6 to play itself before the flop, and nowhere else: as
/// [`opponent`], and a file cut down to that play will do ([`blueprint::before_flop`]).
pub fn play_before_the_flop(spec: &str, tables: Option<&Path>, load: Load) -> Result<Opponent, String> {
    named(spec, tables, load, true)
}

fn named(spec: &str, tables: Option<&Path>, load: Load, cut_will_do: bool) -> Result<Opponent, String> {
    if let Some(rest) = spec.strip_prefix(crate::no_own_limp::PREFIX) {
        let inner = named(rest, tables, load, cut_will_do)?;
        if inner.seat.is_some() {
            return Err(format!(
                "{spec}: an opponent with a seat of its own can't be switched"
            ));
        }
        let strategy: Shared = Arc::new(crate::NoOwnLimp::new(inner.strategy));
        return Ok(Opponent::new(spec, strategy));
    }
    if let Some(rest) = spec.strip_prefix(crate::cut::PREFIX) {
        let (under, inner) = crate::Cut::split(rest).map_err(|e| format!("{spec}: {e}"))?;
        let inner = named(inner, tables, load, cut_will_do)?;
        if inner.seat.is_some() {
            return Err(format!("{spec}: an opponent with a seat of its own can't be cut"));
        }
        return Ok(Opponent::new(spec, Arc::new(crate::Cut { file: inner.strategy, under })));
    }
    if let Some(rest) = spec.strip_prefix(crate::force::PREFIX) {
        let (line, inner) = rest
            .split_once(':')
            .ok_or_else(|| format!("{spec}: force:LINE:SPEC"))?;
        let line = crate::force::Line::parse(line)?;
        let inner = named(inner, tables, load, cut_will_do)?;
        if inner.seat.is_some() {
            return Err(format!(
                "{spec}: an opponent with a seat of its own can't be forced"
            ));
        }
        let strategy: Shared = Arc::new(crate::force::Force::new(line, inner.strategy));
        return Ok(Opponent::new(spec, strategy));
    }
    let strategy: Shared = if let Some(rest) = spec.strip_prefix("blueprint:") {
        let rest = ["?map=1", "&map=1"].iter().find_map(|m| rest.strip_suffix(m)).unwrap_or(rest);
        let (path, rules) = ReadRules::split(rest)?;
        let (path, tables) = match path.rsplit_once("?tables=") {
            Some((path, own)) => (path, Some(Path::new(own))),
            None => (path, tables),
        };
        let path = Path::new(path);
        let header = blueprint::StrategyFile::read_header(path)
            .map_err(|e| format!("{}: {e}", path.display()))?;
        if cut_will_do && before_flop::is_cut(&header) {
            let cut = before_flop::open(path, load).map_err(|e| format!("{}: {e}", path.display()))?;
            Arc::new(cut.with_read_rules(rules))
        } else if header.table.is_some() {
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
        match names::from_lbr6(spec) {
            "lbr-fold" => Arc::new(AlwaysFold),
            "lbr-call" => Arc::new(AlwaysCall),
            "lbr-jam" => Arc::new(AlwaysRaise {
                size: RaiseSize::AllIn,
            }),
            "lbr-min-raise" => Arc::new(AlwaysRaise {
                size: RaiseSize::Min,
            }),
            "lbr-call-or-raise" => Arc::new(CallOrRaise),
            "lbr-random" => Arc::new(UniformRandom::Kinds),
            name => match arena::bots::builtin(name) {
                Some(agent) => Arc::new(crate::AgentStrategy::new(agent)),
                None => return Err(refusal(name)),
            },
        }
    };
    Ok(Opponent::new(spec, strategy))
}

/// Why this command can't read `name`: it isn't on the list, another command reads it, or none can.
fn refusal(name: &str) -> String {
    match names::known(name) {
        Err(e) => e,
        Ok(e) => match (&e.lbr6, &e.lbr6_why) {
            (Some(other), _) => format!("{name}: `{other}` reads it"),
            (None, why) => format!("{name}: {}", why.as_deref().unwrap_or("no attacker can read it")),
        },
    }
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
    fn it_opens_every_name_the_list_says_it_reads() {
        for e in names::all() {
            let spec = match e.name.as_str() {
                "route:" => "route:/no/base;/no/patch".to_string(),
                "force:" => "force:limp-utg:call".into(),
                "no-own-limp:" => "no-own-limp:call".into(),
                "cut:" => "cut:0.1:call".into(),
                "overfold:" => "overfold:0.5".into(),
                // An arena bot, by the way this command line has written it since the start.
                n if arena::bots::builtin(n).is_some() => format!("agent:{n}"),
                n if e.is_prefix() => format!("{n}/no/such/file"),
                n => n.to_string(),
            };
            let made = opponent(&spec, None, Load::Read);
            if e.lbr6.as_deref() == Some("lbr6") {
                // A file's name gets as far as the file.
                let file = ["route:", "blueprint:"].contains(&e.name.as_str());
                assert_eq!(made.is_err(), file, "{spec}: {:?}", made.err());
            } else {
                let why = made.err().unwrap();
                let said = e.lbr6.as_ref().or(e.lbr6_why.as_ref()).unwrap();
                assert!(why.contains(said), "{spec}: {why}");
            }
        }
        // The first short names are LBR's test players, not the arena's bots.
        assert_eq!(names::from_lbr6("random"), "lbr-random");
        assert_eq!(names::from_lbr6("agent:random"), "random");
        assert!(opponent("nobody", None, Load::Read).err().unwrap().contains("no agent is called"));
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
    fn cut_wraps_the_strategy_it_names() {
        let o = opponent("cut:0.1:call", None, Load::Read).unwrap();
        assert_eq!(o.name, "cut:0.1:call");
        assert!(o.seat.is_none());
        for wrong in ["cut:0.1", "cut:0:call", "cut:1:call", "cut:tenth:call", "cut:0.1:nobody"] {
            assert!(opponent(wrong, None, Load::Read).is_err(), "{wrong}");
        }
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
