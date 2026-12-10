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
//! - `min=N`: the limit's minimum iterations ([`Limit::min_iterations`], default 32);
//! - `leaf-choice=both|opponent`: who picks a continuation strategy at the flop's leaves of a
//!   pot of two ([`LeafChoice`]): both players (the gate's, as Pluribus; 16-lane tables) or
//!   the searcher's opponent only (as Modicum; 7 lanes are enough, and 16-lane tables hold
//!   those 7 bit for bit);
//! - `leaf-values=f32|f16`: how the leaf tables hold their values ([`LeafValues`]): as the
//!   file holds them (the gate's) or rounded to 16-bit floats when read, half the memory;
//! - `multi=off|average|final`: the pots of three or more ([`Multiway`]): Mark 3 plays them
//!   (`off`, the default: V1), or the multiway solver searches them ([`MultiSix::plan`]),
//!   playing its average (`average`, the plan's) or its final iteration (`final`, V2);
//! - `preflop=off|two`: before the flop Mark 3 plays (`off`, the default), or the table's
//!   preflop search of pots of two does (`two`: [`Search6::with_preflop`] with
//!   [`TablePreflopSettings::default`], as `pfsearch:` plays it; S1b's S_pf). Its preflop
//!   leaf tables, `FILE.pfleaf` (`search leaf --start flop`), must be there.
//!
//! With `preflop=two`, the preflop search's own options
//! ([`crate::table_preflop::OPTION_KEYS`], [`TablePreflopSettings::set`]), each the default's
//! when not given:
//!
//! - `pf-trigger=BB`: how far from every size on the menu another seat's action must be to
//!   start the search (default 1 big blind);
//! - `pf-target=SHARE` and `pf-iters=N`: each solve's exploitability target and iteration cap
//!   (default the heads-up search's, 0.01 and 400);
//! - `pf-leaf-choice=opponent|both`: who picks a continuation strategy at the flop's starts
//!   (default the opponent; `both` needs 16-lane preflop leaf tables);
//! - `pf-play=average|final`: the strategy a solve plays (default its average);
//! - `pf-floor=SHARE`: a floor on the other seat's range at the root ([`crate::floor`]; default
//!   none);
//! - `pf-leaf=FILE`: the preflop leaf tables (default `FILE.pfleaf`).
//!
//! With `multi=average` or `multi=final`, the multiway search's own options:
//!
//! - `miters=F/T/R`: the iterations of a flop, a turn and a river solve (default
//!   [`MultiSix::plan`]'s placeholders, 262,144 each, until C1 sets the budgets);
//! - `mwork=F/T/R`: their work caps, each a number or `none` (default none);
//! - `mmin=N`: the fewest iterations a capped solve must reach to be played (default 4,096);
//! - `mturn=end|river`: where a turn with three or four players ends (`end`, the plan's;
//!   `river`: at the river's card, trade-off T5);
//! - `mthreads=N`: threads a solve (default 1; the same answer on any number).
//! - `mcache=N`: the multiway rounds the agent's cache keeps (default 1,024, at least 8;
//!   `Search6::with_multi_cache`). A round's solve is kept for its re-solves, about 7 MB at
//!   k10, so the default can reach about 7 GB a process over a long run; a smaller cache
//!   solves a dropped round again, the same play bit for bit, and only takes longer. Like
//!   `map` and `mthreads` it is not in the label.
//!
//! Every other setting is [`SixSettings::gate`]'s. The limit's clock guard isn't offered: a
//! match must repeat. The latency harness ([`latency_seat`], `search table-latency run`)
//! sets it for a run with `--clock-ms`.

use std::path::{Path, PathBuf};
use std::sync::Arc;
use std::time::Duration;

use abstract_game::Bucketer;
use blueprint::latency::{Latency, LatencySeat};
use blueprint::table_match::{match_spec, OtherSeat, TableMatch};
use blueprint::{Load, ReadRules, TableSpec};
use serde_json::json;

use crate::leaf::LeafValues;
use crate::play::strategy_agent;
use crate::six::{MultiPlay, MultiSix, Multiway, Search6, SixSettings, MIN_MULTI_CACHE};
use crate::solve::LeafChoice;
use crate::table_preflop::TablePreflopSettings;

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
    /// The table's preflop search (`preflop=two`); `None`: Mark 3 before the flop.
    pub preflop: Option<TablePreflopSettings>,
    /// The multiway rounds the cache keeps (`mcache=N`); `None`: the default.
    pub multi_cache: Option<usize>,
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
            preflop: None,
            multi_cache: None,
        };
        let mut seen: Vec<&str> = Vec::new();
        // The multiway search's own options, read once `multi=` is known.
        let mut multi: Vec<(&str, &str)> = Vec::new();
        // The preflop search's own options, read once `preflop=` is known.
        let mut pf: Vec<(&str, &str)> = Vec::new();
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
                "leaf-choice" => {
                    named.settings.two.leaf_choice = LeafChoice::named(value)
                        .ok_or_else(|| format!("leaf-choice={value}: both or opponent"))?;
                }
                "leaf-values" => {
                    named.settings.two.leaf_values = LeafValues::named(value)
                        .ok_or_else(|| format!("leaf-values={value}: f32 or f16"))?;
                }
                "multi" => {
                    named.settings.multiway = match value {
                        "off" => Multiway::Blueprint,
                        "average" => Multiway::Search(MultiSix::plan()),
                        "final" => Multiway::Search(MultiSix {
                            play: MultiPlay::Final,
                            ..MultiSix::plan()
                        }),
                        _ => return Err(format!("multi={value}: off, average or final")),
                    }
                }
                "preflop" => {
                    named.preflop = match value {
                        "off" => None,
                        "two" => Some(TablePreflopSettings::default()),
                        _ => return Err(format!("preflop={value}: off or two")),
                    }
                }
                "miters" | "mwork" | "mmin" | "mturn" | "mthreads" | "mcache" => {
                    multi.push((key, value))
                }
                k if crate::table_preflop::OPTION_KEYS.contains(&k) => pf.push((key, value)),
                _ => {
                    return Err(format!(
                        "{key}=: the options are tables, leaf, read, map, iters, work, min, \
                         leaf-choice, leaf-values, multi, preflop, miters, mwork, mmin, mturn, \
                         mthreads, mcache and the preflop search's {}",
                        crate::table_preflop::OPTION_KEYS.join(", ")
                    ))
                }
            }
        }
        for (key, value) in pf {
            let Some(p) = &mut named.preflop else {
                return Err(format!("{key}= needs preflop=two"));
            };
            p.set(key, value)?;
        }
        for (key, value) in multi {
            let Multiway::Search(m) = &mut named.settings.multiway else {
                return Err(format!("{key}= needs multi=average or multi=final"));
            };
            match key {
                "miters" => {
                    m.iterations = streets(key, value, |s| number::<u64>(s).filter(|&n| n > 0))?
                }
                "mwork" => {
                    m.work = streets(key, value, |s| match s {
                        "none" => Some(None),
                        s => number::<u64>(s).filter(|&w| w > 0).map(Some),
                    })?
                }
                "mmin" => {
                    m.min_iterations =
                        number(value).ok_or_else(|| format!("mmin={value}: a number"))?
                }
                "mturn" => {
                    m.turn_leaf = match value {
                        "end" => false,
                        "river" => true,
                        _ => return Err(format!("mturn={value}: end or river")),
                    }
                }
                "mcache" => {
                    named.multi_cache = Some(
                        number(value)
                            .filter(|&n| n >= MIN_MULTI_CACHE)
                            .ok_or_else(|| {
                                format!("mcache={value}: a number, {MIN_MULTI_CACHE} or more")
                            })?,
                    )
                }
                _ => {
                    m.threads = number(value)
                        .filter(|&t| t > 0)
                        .ok_or_else(|| format!("mthreads={value}: a positive number"))?
                }
            }
        }
        Ok(named)
    }

    /// The agent: the name's files with its settings. `tables` and `load` are the command's,
    /// for a name that gives none of its own.
    pub fn open(&self, tables: Option<&Path>, load: Load) -> Result<Search6, String> {
        let load = self.load.unwrap_or(load);
        let agent = Search6::open(
            &self.strategy,
            self.tables.as_deref().or(tables),
            self.leaf.as_deref(),
            self.read,
            self.settings.clone(),
            load,
        );
        let agent = match &self.preflop {
            None => agent,
            Some(s) => agent.and_then(|a| a.open_preflop(&self.strategy, s.clone(), load)),
        }
        .map_err(|e| format!("{}: {e}", self.strategy.display()))?;
        match self.multi_cache {
            None => Ok(agent),
            Some(n) => agent.with_multi_cache(n),
        }
    }

    /// The name for reports: `search6:` and the file's name, then the options that change
    /// the play (`read`, `iters`, `work`, `min`, `leaf-choice`, `leaf-values`, `multi`,
    /// `miters`, `mwork`, `mmin`, `mturn`, `preflop`, then the preflop search's own,
    /// [`TablePreflopSettings::options`]) when they aren't the defaults, in that order; no
    /// directories.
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
            options.push(format!("work={}", works(&limit.work)));
        }
        if limit.min_iterations != gate.limit.min_iterations {
            options.push(format!("min={}", limit.min_iterations));
        }
        if two.leaf_choice != gate.two.leaf_choice {
            options.push(format!("leaf-choice={}", two.leaf_choice.name()));
        }
        if two.leaf_values != gate.two.leaf_values {
            options.push(format!("leaf-values={}", two.leaf_values.name()));
        }
        if let Multiway::Search(m) = &self.settings.multiway {
            let plan = MultiSix::plan();
            options.push(match m.play {
                MultiPlay::Average => "multi=average".into(),
                MultiPlay::Final => "multi=final".into(),
            });
            if m.iterations != plan.iterations {
                let [f, t, r] = m.iterations;
                options.push(format!("miters={f}/{t}/{r}"));
            }
            if m.work != plan.work {
                options.push(format!("mwork={}", works(&m.work)));
            }
            if m.min_iterations != plan.min_iterations {
                options.push(format!("mmin={}", m.min_iterations));
            }
            if m.turn_leaf {
                options.push("mturn=river".into());
            }
        }
        if let Some(p) = &self.preflop {
            options.push("preflop=two".into());
            options.extend(p.options());
        }
        if options.is_empty() {
            format!("{PREFIX}{file}")
        } else {
            format!("{PREFIX}{file}?{}", options.join("&"))
        }
    }
}

/// Work caps by street, `F/T/R`, `none` for no cap.
fn works(work: &[Option<u64>; 3]) -> String {
    let w: Vec<String> = work
        .iter()
        .map(|w| w.map_or_else(|| "none".into(), |w| w.to_string()))
        .collect();
    w.join("/")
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
/// ([`Search6::take_counts`], which this takes) and Mark 3's decisions and off-tree share
/// (the rollouts' draws not counted). With the preflop search on, its counts too
/// ([`crate::table_preflop::PreflopCounts`], which this takes), as `preflop_` and their
/// names (`preflop_decisions` its `preflop`), flat so that `tools/shards.py` adds them;
/// without it, no more keys.
pub fn report<B: Bucketer + Send + Sync + 'static>(agent: &Search6<B>) -> serde_json::Value {
    let c = agent.take_counts();
    let mut r = json!({
        "decisions": c.decisions,
        "searched": c.searched,
        "multiway": c.multiway,
        "work_capped": c.work_capped,
        "clock_stopped": c.clock_stopped,
        "fallback": c.fallback,
        "unsolved": c.unsolved,
        "pruned": c.pruned,
        "unmet": c.unmet,
        "past_leaf": c.past_leaf,
        "heaviest_work": c.heaviest_work,
        "solves": c.solves,
        "blueprint_decisions": agent.bp.decisions(),
        "blueprint_off_tree_share": agent.bp.off_tree_share(),
    });
    if let Some(pre) = &agent.preflop {
        let p = pre.take_counts();
        for (k, v) in [
            ("preflop_decisions", p.preflop),
            ("preflop_off_menu", p.off_menu),
            ("preflop_two", p.two),
            ("preflop_searched", p.searched),
            ("preflop_fallback", p.fallback),
            ("preflop_solves", p.solves),
        ] {
            r[k] = json!(v);
        }
    }
    r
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
    lbr6_searcher(spec, tables, load).map(|r| {
        r.map(|(name, agent)| lbr6::Opponent {
            name,
            strategy: agent,
        })
    })
}

/// [`lbr6_opponent`]'s name and agent, kept by the caller to read its counts ([`report`])
/// after the run. With the preflop search on, it keeps a record of each of its solves, for
/// their times ([`take_preflop_solve_ms`]).
pub fn lbr6_searcher(
    spec: &str,
    tables: Option<&Path>,
    load: Load,
) -> Option<Result<(String, Arc<Search6>), String>> {
    let rest = spec.strip_prefix(PREFIX)?;
    Some((|| {
        let named = Named::parse(rest)?;
        let mut agent = named.open(tables, load)?;
        if let Some(pre) = &mut agent.preflop {
            pre.keep_records = true;
        }
        Ok((named.label(), Arc::new(agent)))
    })())
}

/// The preflop search's solve times in ms, in the order they ran, since they were last taken
/// (its records, which this takes; empty unless it keeps them, as [`lbr6_searcher`]'s does);
/// `None` with the search off. `search lbr6` adds them to its report as `preflop_solve_ms`:
/// S_pf's speed before the flop (p50, p95, p99, worst and count, `PREREG_PF.md`), clock
/// times, so never compared between runs.
pub fn take_preflop_solve_ms<B: Bucketer + Send + Sync + 'static>(
    agent: &Search6<B>,
) -> Option<Vec<f64>> {
    let pre = agent.preflop.as_ref()?;
    Some(pre.take_records().iter().map(|r| r.ms).collect())
}

/// `search table-latency`'s agents for `search6:` names ([`blueprint::latency::LatencyHook`]):
/// the name's agent (the command's `--tables` and `--map` for a name that gives none), its
/// file checked as the harness's table is (no rake, no ante), seated by [`strategy_agent`];
/// in `run`'s report its counts ([`report`]) under its label, with the threads and the clock.
///
/// The command's `--threads` (1 by default, as the harness counts them) are its solves'
/// threads, a pot of two's turn solves and the multiway solves (a name's `mthreads=` is
/// refused here); the caller sizes rayon's pool, which a pot of two's flop solves use, to
/// match. `--clock-ms N` turns the limit's clock guard on at N ms in `run` (off by default,
/// as in a match; refused in `record`, whose set must repeat).
pub fn latency_seat(name: &str, l: &Latency<'_>) -> Option<Result<LatencySeat, String>> {
    let rest = name.strip_prefix(PREFIX)?;
    Some((|| {
        let mut named = Named::parse(rest)?;
        let threads: usize = match l.opts.get("threads") {
            None => 1,
            Some(v) => v
                .parse()
                .ok()
                .filter(|&t| t > 0)
                .ok_or_else(|| format!("--threads: a positive number, not {v:?}"))?,
        };
        let clock_ms: Option<f64> = match l.opts.get("clock-ms") {
            None => None,
            Some(_) if l.command == "record" => {
                return Err("--clock-ms is for run: a recorded set must repeat".into())
            }
            Some(v) => Some(
                v.parse()
                    .ok()
                    .filter(|&ms: &f64| ms > 0.0)
                    .ok_or_else(|| format!("--clock-ms: a positive number, not {v:?}"))?,
            ),
        };
        let s = &mut named.settings;
        s.two.turn_threads = threads;
        if let Multiway::Search(m) = &mut s.multiway {
            if m.threads != MultiSix::plan().threads {
                return Err(format!(
                    "{name}: mthreads= is the command's --threads in table-latency"
                ));
            }
            m.threads = threads;
        }
        s.limit.clock = clock_ms.map(|ms| Duration::from_secs_f64(ms / 1000.0));
        match_spec(&named.strategy, false, false)?;
        let label = named.label();
        let agent = Arc::new(named.open(l.tables, l.load)?);
        let counted = Arc::clone(&agent);
        Ok(LatencySeat {
            agent: strategy_agent(&label, agent),
            label,
            report: Box::new(move || {
                let mut r = report(&counted);
                r["threads"] = json!(threads);
                r["clock_ms"] = json!(clock_ms);
                r
            }),
        })
    })())
}
