//! L3's X in the hosts (`docs/research/runs/l3/DESIGN.md`, section 9): an `adapt=on` name
//! opened ([`open_x`]), L3's constants file ([`L3File`]), X seated in the arena
//! ([`x_agent`]: it decides as any strategy, by pure queries, and learns each hand at its end
//! unless its book is frozen), the ids a rotating lineup's players get ([`arena_ids`]), X in
//! the latency harness ([`x_latency_agent`], [`latency_ids`]) and what X reports
//! ([`x_report`]).
//!
//! Rule 4: the host gives its own environment, the simulator or the arena; a name's `env=`
//! must agree with it, and a book opens only in our own environments
//! ([`oppmodel::Environment`]). Without `adapt=on` nothing here runs.

use std::collections::HashMap;
use std::path::{Path, PathBuf};
use std::sync::{Arc, Mutex, OnceLock};
use std::time::SystemTime;

use abstract_game::Bucketer;
use arena::{Agent, Player, View};
use blueprint::{Buckets, Load, TableBlueprint};
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card};
use oppmodel::{Book, Environment, Format, ModelConfig, SigmaStar};
use serde::{Deserialize, Serialize};
use serde_json::json;

use crate::adapt::{Adapt, L3Config};
use blueprint::table_match::{match_spec, OtherSeat, TableMatch};
use crate::real::{rebuild, rebuild_seen};
use crate::seat6::Named;

/// The format of an `l3=` file.
pub const L3_FORMAT: &str = "pokerscribe-l3/1";

/// L3's constants file (`docs/research/runs/l3/l3.json`, DESIGN 4.6 and 5.5): L3's own
/// ([`L3Config`]) and the model's ([`ModelConfig`]), each the code's default where left out,
/// and notes for people (the reasons; never read by code). Unknown keys are errors, at the
/// top and in both blocks.
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct L3File {
    pub format: String,
    #[serde(default)]
    pub l3: L3Config,
    #[serde(default)]
    pub model: ModelConfig,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub notes: Option<serde_json::Value>,
}

impl Default for L3File {
    fn default() -> L3File {
        L3File {
            format: L3_FORMAT.to_string(),
            l3: L3Config::default(),
            model: ModelConfig::default(),
            notes: None,
        }
    }
}

impl L3File {
    /// Reads and checks the file's text.
    pub fn parse(text: &str) -> Result<L3File, String> {
        let raw: serde_json::Value = serde_json::from_str(text).map_err(|e| e.to_string())?;
        // ModelConfig takes defaults for what is left out and would let a misspelt key pass:
        // its keys are checked against the default's.
        if let Some(model) = raw.get("model") {
            let known = serde_json::to_value(ModelConfig::default()).map_err(|e| e.to_string())?;
            let model = model.as_object().ok_or("model: an object")?;
            if let Some(k) = model.keys().find(|k| known.get(k.as_str()).is_none()) {
                return Err(format!("model: unknown key {k:?}"));
            }
        }
        let file: L3File = serde_json::from_value(raw).map_err(|e| e.to_string())?;
        if file.format != L3_FORMAT {
            return Err(format!("format {:?}, not {L3_FORMAT:?}", file.format));
        }
        file.l3.check()?;
        Ok(file)
    }

    pub fn load(path: &Path) -> Result<L3File, String> {
        let text = std::fs::read_to_string(path).map_err(|e| format!("{}: {e}", path.display()))?;
        L3File::parse(&text).map_err(|e| format!("{}: {e}", path.display()))
    }
}

/// The sha256 of a strategy file, hashed once a process for a given path, size and time
/// (several X instances, or a name opened again, read it once).
fn file_sha256(path: &Path) -> Result<String, String> {
    type Key = (PathBuf, u64, Option<SystemTime>);
    static SEEN: OnceLock<Mutex<HashMap<Key, String>>> = OnceLock::new();
    let meta = std::fs::metadata(path).map_err(|e| format!("{}: {e}", path.display()))?;
    let key = (path.to_path_buf(), meta.len(), meta.modified().ok());
    let seen = SEEN.get_or_init(|| Mutex::new(HashMap::new()));
    if let Some(h) = seen.lock().unwrap().get(&key) {
        return Ok(h.clone());
    }
    let h = subgame::sha256::sha256_file(path).map_err(|e| format!("{}: {e}", path.display()))?;
    seen.lock().unwrap().insert(key, h.clone());
    Ok(h)
}

/// σ*'s identity for a name: its file's sha256, its read rules and the name of the bucket
/// tables it plays with after the flop (`tables`, else the file's own).
pub fn sigma_star(named: &Named, tables: Option<&Path>) -> Result<SigmaStar, String> {
    let spec = TableBlueprint::<Arc<Buckets>>::spec_of(&named.strategy)
        .map_err(|e| format!("{}: {e}", named.strategy.display()))?
        .ok_or_else(|| format!("{}: not a table strategy file", named.strategy.display()))?;
    let dir = named
        .tables
        .clone()
        .or_else(|| tables.map(Path::to_path_buf))
        .unwrap_or(spec.abstraction);
    Ok(SigmaStar {
        file_sha256: file_sha256(&named.strategy)?,
        read_rules: named.read.name(),
        tables: dir
            .file_name()
            .map_or_else(|| dir.display().to_string(), |n| n.to_string_lossy().into()),
    })
}

/// The host's environment, checked against the name's `env=`.
fn environment(named: &Named, host: &Environment) -> Result<(), String> {
    let a = named.adapt.as_ref().ok_or("not an adapt=on name")?;
    match &a.env {
        Some(e) if *e != host.name() => Err(format!(
            "env={e}, but this host is the {}: a book is for the environment it plays in",
            host.name()
        )),
        _ => Ok(()),
    }
}

/// X for an `adapt=on` name in the environment `host` (the simulator or the arena), on S's
/// agent `s` for the name (opened by [`open_x`], or a sibling of one already open): the name's
/// book (which must exist) or an empty one, its `l3=` constants or the defaults, frozen and
/// aliased as it says.
pub fn x_on(
    named: &Named,
    s: crate::six::Search6,
    tables: Option<&Path>,
    host: &Environment,
) -> Result<Adapt, String> {
    let a = named.adapt.as_ref().ok_or("not an adapt=on name")?;
    environment(named, host)?;
    if !host.is_ours() {
        return Err(format!(
            "the {} environment: opponent profiles run only in our simulator and arena (rule 4)",
            host.name()
        ));
    }
    let file = match &a.l3 {
        Some(p) => L3File::load(p)?,
        None => L3File::default(),
    };
    let sigma = sigma_star(named, tables)?;
    let book = match &a.book {
        Some(p) => {
            let b = Book::load(p, host, &sigma).map_err(|e| format!("{}: {e}", p.display()))?;
            if *b.store().config() != file.model {
                return Err(format!(
                    "{}: the book was built with other model constants than the l3 file's",
                    p.display()
                ));
            }
            b
        }
        None => Book::new(
            host.clone(),
            Format::SixMax,
            file.model.clone(),
            sigma,
            serde_json::Value::Null,
        ),
    };
    let mut x = Adapt::new(s, book, file.l3, a.frozen)?;
    if let Some((from, to)) = &a.alias {
        x = x.with_alias(from, to)?;
    }
    Ok(x)
}

/// [`x_on`] with S opened for the name (`tables` and `load` the command's, for a name that
/// gives none of its own).
pub fn open_x(
    named: &Named,
    tables: Option<&Path>,
    load: Load,
    host: &Environment,
) -> Result<Adapt, String> {
    environment(named, host)?;
    let s = named.open_s(tables, load)?;
    x_on(named, s, tables, host)
}

/// X for an `adapt=on` name in the simulator: the one entry the Python bindings use
/// (`pokerscribe_engine.Strategy`, for `tools/simulate.py` and `tools/compare.py`; DESIGN
/// 7.1 (4)). The bindings check their own process first (the app's tripwire).
pub fn simulator_x(named: &Named, load: Load) -> Result<Adapt, String> {
    open_x(named, None, load, &Environment::simulator())
}

/// Whether an `adapt=on` name may open in the simulator (its `env=`), checked before any
/// file is read.
pub fn for_simulator(named: &Named) -> Result<(), String> {
    environment(named, &Environment::simulator())
}

/// X's seat in the simulator's ids for a hand (DESIGN 4.3): one id a seat, `None` at X's own
/// seat and only there, every other id in the simulator's namespace (`sim:<bot>`).
pub fn simulator_seat(ids: &[Option<String>]) -> Result<usize, String> {
    let env = Environment::simulator();
    let mut mine = None;
    for (s, id) in ids.iter().enumerate() {
        match id {
            None if mine.is_none() => mine = Some(s),
            None => return Err("ids: None at more than one seat (X's own seat only)".into()),
            Some(id) => env.check_id(id).map_err(|e| format!("ids: {e}"))?,
        }
    }
    mine.ok_or_else(|| "ids: None at X's own seat".to_string())
}

/// Learns the finished hand `state` as X's seat `me` saw it (DESIGN 9): `state` may hold
/// every seat's real cards (the simulator's), but only `me`'s own and those shown at a
/// showdown (as the arena's view shows them: the seats still in when two or more are) reach
/// the book; the others are made up ([`rebuild_seen`]). [`Adapt::observe_hand`] then.
pub fn observe_seen<B: Bucketer + Send + Sync + 'static>(
    x: &Adapt<B>,
    state: &nlhe::State,
    me: usize,
) -> Result<crate::adapt::HandReport, String> {
    x.observe_hand(&seen_by(state, me)?, me)
}

/// [`observe_seen`] into the models alone ([`Adapt::observe_models`]): for FC-M's oracle
/// books, the seat played by another agent (N1-6). Returns the opponents whose model learned
/// the hand.
pub fn observe_seen_models<B: Bucketer + Send + Sync + 'static>(
    x: &Adapt<B>,
    state: &nlhe::State,
    me: usize,
) -> Result<usize, String> {
    x.observe_models(&seen_by(state, me)?, me)
}

/// The finished hand `state` as seat `me` saw it: its own cards and those shown at a
/// showdown, the others made up ([`rebuild_seen`]).
fn seen_by(state: &nlhe::State, me: usize) -> Result<nlhe::State, String> {
    if !state.is_terminal() {
        return Err("observe_hand takes a finished hand".into());
    }
    let n = state.num_players();
    if me >= n {
        return Err(format!("seat {me} at a table of {n}"));
    }
    let showdown = state.active_mask().count_ones() >= 2;
    let known: Vec<Option<[Card; 2]>> = (0..n)
        .map(|s| (s == me || (showdown && !state.is_folded(s))).then(|| state.hole_cards(s)))
        .collect();
    let config = nlhe::Config::new(
        state.starting_stacks(),
        state.small_blind(),
        state.big_blind(),
        state.ante(),
        state.button(),
    )
    .map_err(|e| format!("{e:?}"))?;
    Ok(rebuild_seen(&config, state.history(), state.board(), &known))
}

/// The id of the agent named `name` at `place` of an arena lineup (DESIGN 4.3):
/// `arena:<name without directories>#<place>`.
pub fn arena_id(name: &str, place: usize) -> String {
    let (head, options) = match name.split_once('?') {
        Some((h, o)) => (h, Some(o)),
        None => (name, None),
    };
    // A prefix such as `search6:` is kept, the directories of the file after it dropped.
    let (prefix, file) = match head.split_once(':') {
        Some((p, f)) if !p.contains('/') => (format!("{p}:"), f),
        _ => (String::new(), head),
    };
    let file = Path::new(file)
        .file_name()
        .map_or_else(|| file.to_string(), |n| n.to_string_lossy().into());
    match options {
        Some(o) => format!("arena:{prefix}{file}?{o}#{place}"),
        None => format!("arena:{prefix}{file}#{place}"),
    }
}

/// The ids by place of a lineup (`names[a]` the name of agent `a`, `lineup[q]` the agent at
/// place `q`), X at `place` (its own `None`).
pub fn arena_ids(names: &[String], lineup: &[usize], place: usize) -> Vec<Option<String>> {
    lineup
        .iter()
        .enumerate()
        .map(|(q, &a)| (q != place).then(|| arena_id(&names[a], q)))
        .collect()
}

/// X seated in the arena as `name`: at each decision its action probabilities at the public
/// state the seat sees, the action drawn with `View::pick` (as [`crate::play::strategy_agent`]
/// does), and at the end of each hand the hand as its seat saw it (its own cards, those shown
/// at a showdown) learnt ([`Adapt::observe_hand`]) unless the book is frozen. The same X at
/// every place its name has: a host seats a learning X at one place, in one stream.
pub fn x_agent<B>(name: &str, x: Arc<Adapt<B>>) -> Agent
where
    B: Bucketer + Send + Sync + 'static,
{
    Agent::new(name, move || {
        Box::new(XSeat {
            x: Arc::clone(&x),
            probs: ActionProbs::new(),
            seat_ids: None,
        })
    })
}

/// `--x-ids` of `search table-latency` (FC-S, DESIGN 8): the book id X reads at each seat of
/// the recorded sets, one a seat in seat order (as `record --agents` lists the agents, who
/// keep their seats), `-` for a seat read as no one. Every id is in one of our own
/// environments' namespaces (`arena:`, `sim:`; rule 4); a book recorded in the simulator is
/// read in the arena's harness by its own ids.
pub fn latency_ids(text: &str) -> Result<Vec<Option<String>>, String> {
    let ids: Vec<Option<String>> = text
        .split(',')
        .map(|id| match id.trim() {
            "-" => Ok(None),
            "" => Err("--x-ids: an empty id (use - for a seat read as no one)".to_string()),
            id => {
                let ours = [Environment::arena(), Environment::simulator()];
                if ours.iter().any(|e| e.check_id(id).is_ok()) {
                    Ok(Some(id.to_string()))
                } else {
                    Err(format!(
                        "--x-ids: {id:?} is in none of our environments' namespaces (arena:, \
                         sim:): profiles are of our own bots only (rule 4)"
                    ))
                }
            }
        })
        .collect::<Result<_, _>>()?;
    if !(2..=6).contains(&ids.len()) {
        return Err(format!("--x-ids: one id a seat, 2 to 6, not {}", ids.len()));
    }
    Ok(ids)
}

/// X seated in the latency harness as `name` (FC-S, DESIGN 8): a frozen X (the harness never
/// ends a hand) that, at the start of each recorded decision's hand, reads `ids[s]` at each
/// seat `s` but its own ([`Adapt::set_places`] with X at its seat, off the decision's clock:
/// `Guarded` waits for the start of a hand before the decision), then decides as in the arena
/// ([`x_agent`]).
pub fn x_latency_agent<B>(name: &str, x: Arc<Adapt<B>>, ids: Vec<Option<String>>) -> Agent
where
    B: Bucketer + Send + Sync + 'static,
{
    assert!(x.is_frozen(), "X in the latency harness reads a frozen book");
    Agent::new(name, move || {
        Box::new(XSeat {
            x: Arc::clone(&x),
            probs: ActionProbs::new(),
            seat_ids: Some(ids.clone()),
        })
    })
}

struct XSeat<B: Bucketer + Send + Sync> {
    x: Arc<Adapt<B>>,
    probs: ActionProbs,
    /// The latency harness's ids by seat ([`x_latency_agent`]); `None` in a match, whose
    /// host set the ids by place once.
    seat_ids: Option<Vec<Option<String>>>,
}

impl<B: Bucketer + Send + Sync + 'static> Player for XSeat<B> {
    fn begin_hand(&mut self, view: &View<'_>) {
        let Some(ids) = &self.seat_ids else { return };
        let me = view.seat();
        assert_eq!(
            ids.len(),
            view.num_players(),
            "--x-ids names {} seats for a hand of {}",
            ids.len(),
            view.num_players()
        );
        let mut ids = ids.clone();
        ids[me] = None;
        if let Err(e) = self.x.set_places(me, &ids) {
            panic!("X's ids for the hand: {e}");
        }
    }

    fn act(&mut self, view: &View<'_>) -> Action {
        let state = rebuild(&view.config(), view.history(), view.board());
        self.probs.clear();
        self.x
            .action_probs(&PublicState::new(&state), view.hole(), &mut self.probs);
        let weights: Vec<f64> = self
            .probs
            .as_slice()
            .iter()
            .map(|&(_, p)| p.max(0.0))
            .collect();
        if weights.iter().sum::<f64>() <= 0.0 {
            return Action::RaiseTo(0); // never legal: the arena counts and replaces it
        }
        self.probs.as_slice()[view.pick(&weights)].0
    }

    fn end_hand(&mut self, view: &View<'_>) {
        if self.x.is_frozen() {
            return;
        }
        let known: Vec<Option<[Card; 2]>> =
            (0..view.num_players()).map(|s| view.shown(s)).collect();
        let state = rebuild_seen(&view.config(), view.history(), view.board(), &known);
        if let Err(e) = self.x.observe_hand(&state, view.seat()) {
            panic!("X couldn't learn the hand: {e}");
        }
    }

    fn probabilities(&self) -> Option<&[(Action, f64)]> {
        Some(self.probs.as_slice())
    }
}

/// What X did, for a report: its counts ([`Adapt::take_counts`], which this takes), S's
/// counts for its machinery under `s` ([`crate::seat6::report`]), whether its book is frozen,
/// its L3 constants (`config`: which safety form played, for κ's calibration) and each
/// player's ledger in the book.
pub fn x_report<B: Bucketer + Send + Sync + 'static>(x: &Adapt<B>) -> serde_json::Value {
    json!({
        "l3": x.take_counts(),
        "s": crate::seat6::report(&x.s),
        "frozen": x.is_frozen(),
        "config": x.config(),
        "ledgers": x.ledgers().into_iter().map(|(id, l)| json!({"id": id, "ledger": l})).collect::<Vec<_>>(),
    })
}

/// `search table-match`'s seat for an `adapt=on` name (DESIGN 9, the arena): X in the arena's
/// environment, at its one place of the lineup (a name at two places would pool two seats'
/// views in one book: refused; give each its own name), with the other places' ids by place
/// ([`arena_ids`]). A learning X plays one stream (`--rotation R`); a frozen one plays any
/// match, its answers pure. Its report is [`x_report`].
pub fn table_seat(named: &Named, name: &str, m: &TableMatch) -> Result<OtherSeat, String> {
    let a = named.adapt.as_ref().ok_or("not an adapt=on name")?;
    let spec = match_spec(&named.strategy, m.any_rake, m.any_ante)?;
    let names: Vec<String> = m
        .strategies
        .iter()
        .filter(|s| !s.is_empty())
        .cloned()
        .collect();
    let lineup = m.lineup.clone().unwrap_or_else(|| {
        arena::MatchConfig::one_against_the_rest(spec.players, 1, 1).lineup
    });
    let places: Vec<usize> = lineup
        .iter()
        .enumerate()
        .filter(|&(_, &agent)| names.get(agent).is_some_and(|n| n == name))
        .map(|(q, _)| q)
        .collect();
    if places.len() != 1 {
        return Err(format!(
            "an adapt=on name holds one place of the lineup, not {}: give each X a name of its \
             own",
            places.len()
        ));
    }
    if !a.frozen && m.rotation.is_none() {
        return Err(
            "a learning X plays one stream: --rotation R (or frozen=1 for a book that never \
             learns)"
                .into(),
        );
    }
    let x = open_x(named, m.tables.as_deref(), m.load, &Environment::arena())?;
    x.set_places(places[0], &arena_ids(&names, &lineup, places[0]))?;
    let x = Arc::new(x);
    let seated = Arc::clone(&x);
    Ok(OtherSeat {
        make: Box::new(move |n| x_agent(n, Arc::clone(&seated))),
        label: named.label(),
        spec,
        report: Box::new(move || x_report(&x)),
    })
}

/// `search lbr6`'s X (DESIGN 9): for an `adapt=on` name, one X instance at each place the
/// name is listed at in `--against` (once a place: five times at six), each learning from its
/// own seat with a book of its own, all on one S (the first instance's files, the others
/// [`crate::six::Search6::sibling`]s). Each models LBR6's seat (`arena:lbr6-<settings>`) and
/// the other places' players by their ids ([`arena_id`]). A learning X plays one stream
/// (`--rotation R`); a frozen one plays LBR6's duplicate deals, its answers pure.
#[derive(Default)]
pub struct LbrX {
    prototypes: Mutex<HashMap<String, crate::six::Search6>>,
}

impl LbrX {
    pub fn new() -> LbrX {
        LbrX::default()
    }

    /// The X instance an `adapt=on` `ask` names, with the opponent LBR6 seats; `None` for any
    /// other spec.
    pub fn opponent(
        &self,
        ask: &lbr6::cli::Ask<'_>,
    ) -> Option<Result<(Arc<Adapt>, lbr6::Opponent), String>> {
        let rest = ask.spec.strip_prefix(crate::seat6::PREFIX)?;
        let named = Named::parse(rest).ok()?;
        let a = named.adapt.clone()?;
        Some((|| {
            let place = ask.place.ok_or(
                "an adapt=on name holds one place: list it once a place in --against (five \
                 times at six), never as --play or as one spec for every place",
            )?;
            if !a.frozen && ask.rotation.is_none() {
                return Err("a learning X plays one stream: --rotation R (or frozen=1 for a \
                            book that never learns)"
                    .to_string());
            }
            environment(&named, &Environment::arena())?;
            let s = {
                let mut prototypes = self.prototypes.lock().unwrap();
                match prototypes.get(ask.spec) {
                    Some(p) => p.sibling(),
                    None => {
                        let p = named.open_s(ask.tables, ask.load)?;
                        let s = p.sibling();
                        prototypes.insert(ask.spec.to_string(), p);
                        s
                    }
                }
            };
            let x = x_on(&named, s, ask.tables, &Environment::arena())?;
            let ids: Vec<Option<String>> = (0..ask.players)
                .map(|q| match q {
                    _ if q == place => None,
                    0 => Some(format!("arena:lbr6-{}", ask.settings)),
                    q => ask.against.get(q - 1).map(|n| arena_id(n, q)),
                })
                .collect();
            x.set_places(place, &ids)?;
            let x = Arc::new(x);
            let seated = Arc::clone(&x);
            let opponent = lbr6::Opponent {
                name: format!("{}#{place}", named.label()),
                strategy: Arc::clone(&x) as lbr6::Shared,
                seat: Some(Arc::new(move |n: &str| x_agent(n, Arc::clone(&seated)))),
            };
            Ok((x, opponent))
        })())
    }
}
