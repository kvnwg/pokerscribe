//! A Rust strategy that Python asks for the chances of each action at a hand (Phase 8, B8):
//! the blueprint as the app's seat in tools/simulate.py, compared with B0 in that seat.

use std::path::Path;
use std::sync::{Arc, Mutex};

use lbr::{
    ActionProbs, AlwaysCall, AlwaysFold, AlwaysRaise, CallOrRaise, PublicState, RaiseSize,
    UniformRandom,
};
use nlhe::Action;
use pyo3::exceptions::PyValueError;
use pyo3::prelude::*;
use pyo3::IntoPyObjectExt;

use crate::agents::{check_ante, pfsearch, search6, search6_x, split_options, trained_ante};
use crate::game::State;

type Shared = Arc<dyn lbr::Strategy + Send + Sync>;
type Table = Arc<blueprint::TableBlueprint<Arc<blueprint::Buckets>>>;
type X = Arc<search::adapt::Adapt>;

/// The app's modules that read a table or act on one (DESIGN 7.1 (3)): a process that has
/// loaded any of them, or a module inside one, can't open L3's X (the tripwire).
const APP_READER_MODULES: [&str; 5] = [
    "app.capture",
    "app.recognition",
    "app.vision",
    "app.interact",
    "app.ui",
];

/// The parsed name when `name` asks for L3's X (`search6:` with `adapt=on`). A name that
/// doesn't parse isn't one, and [`named`] gives its error.
fn x_name(name: &str) -> Option<search::seat6::Named> {
    name.strip_prefix(search::seat6::PREFIX)
        .and_then(|rest| search::seat6::Named::parse(rest).ok())
        .filter(|n| n.adapt.is_some())
}

fn is_x(name: &str) -> bool {
    x_name(name).is_some()
}

/// The tripwire (rule 4, DESIGN 7.1 (3)): refuses L3's X in a process that has loaded any
/// of the app's reader, capture, vision, recognition, interact or UI modules. Opponent
/// profiles run only in our own simulator and arena, never beside a table reader.
fn tripwire(py: Python<'_>, name: &str) -> PyResult<()> {
    let modules = py.import("sys")?.getattr("modules")?;
    let keys: Vec<String> = py.import("builtins")?.getattr("list")?.call1((modules,))?.extract()?;
    for key in keys {
        if APP_READER_MODULES
            .iter()
            .any(|m| key == *m || key.strip_prefix(m).is_some_and(|r| r.starts_with('.')))
        {
            return Err(PyValueError::new_err(format!(
                "{name}: opponent profiles (adapt=on) never run in a process with the app's \
                 {key} loaded (rule 4: our own simulator and arena only)"
            )));
        }
    }
    Ok(())
}

/// The names [`Strategy`] knows besides `blueprint:<file>`: LBR's chumps.
const CHUMPS: [&str; 5] = [
    "lbr-fold",
    "lbr-call",
    "lbr-jam",
    "lbr-call-or-raise",
    "lbr-random",
];

/// The strategy a name asks for, as [`Strategy::new`] describes it, the ante it was
/// trained with (0 for the chumps), and the table blueprint itself when it is one (for
/// [`Strategy::reading`]). A strategy file trained with a rake is refused: a strategy asked
/// from Python plays without one (Phase 10; `run_match` takes a table's rake).
fn named(name: &str) -> Result<(Shared, nlhe::Chips, Option<Table>, Option<X>), String> {
    if let Some(rest) = name.strip_prefix("route:") {
        let route = blueprint::open_route(rest, blueprint::Load::Read)?;
        let base = rest.split(';').next().unwrap_or("");
        let (base, _) = blueprint::ReadRules::split(base)?;
        let base = base.rsplit_once("?tables=").map_or(base, |(p, _)| p);
        let ante = trained_ante(name, Path::new(base), None)?;
        return Ok((Arc::new(route) as Shared, ante, None, None));
    }
    if let Some(rest) = name.strip_prefix("blueprint:") {
        let (path, tables, load, read) = split_options(rest).map_err(|e| format!("{name}: {e}"))?;
        let path = Path::new(path);
        let table = blueprint::TableBlueprint::spec_of(path)
            .map_err(|e| format!("{name}: {e}"))?
            .is_some();
        let ante = trained_ante(name, path, None)?;
        if !table && read != blueprint::ReadRules::default() {
            return Err(format!("{name}: read= is for table strategy files"));
        }
        if table {
            let b: Table = Arc::new(
                blueprint::TableBlueprint::open(path, tables, load)
                    .map_err(|e| format!("{name}: {e}"))?
                    .with_read_rules(read),
            );
            return Ok((b.clone() as Shared, ante, Some(b), None));
        }
        return blueprint::Blueprint::open(path, tables, load)
            .map(|b| (Arc::new(b) as Shared, ante, None, None))
            .map_err(|e| format!("{name}: {e}"));
    }
    if let Some(rest) = name.strip_prefix(search::seat6::PREFIX) {
        if is_x(name) {
            return search6_x(name, rest).map(|(x, ante)| {
                let x: X = Arc::new(x);
                (x.clone() as Shared, ante, None, Some(x))
            });
        }
        return search6(name, rest)
            .map(|(agent, ante)| (Arc::new(agent) as Shared, ante, None, None));
    }
    if let Some(rest) = name.strip_prefix(search::table_preflop::PREFIX) {
        return pfsearch(name, rest, None)
            .map(|(agent, ante)| (Arc::new(agent) as Shared, ante, None, None));
    }
    let chump: Shared = match name {
        "lbr-fold" => Arc::new(AlwaysFold),
        "lbr-call" => Arc::new(AlwaysCall),
        "lbr-jam" => Arc::new(AlwaysRaise {
            size: RaiseSize::AllIn,
        }),
        "lbr-call-or-raise" => Arc::new(CallOrRaise),
        "lbr-random" => Arc::new(UniformRandom::Kinds),
        _ => {
            return Err(format!(
                "unknown strategy {name:?}: use blueprint:<file>, route:<base>;<patch>, search6:<file>, pfsearch:<file> or one of {}",
                CHUMPS.join(", ")
            ))
        }
    };
    Ok((chump, 0, None, None))
}

/// A Rust strategy, asked from Python for the chances of each action.
///
/// Strategy(name): "blueprint:<file>" (a heads-up or a table strategy file, with
/// "?tables=<dir>" for the bucket tables as in run_match, "&read=<rules>" for a table file's
/// read rules (ROADMAP 4.1 item 2: never-all-in, last-node), and "?map=1" or "&map=1" to
/// memory-map the file rather than read it: the same play), or one of LBR's chumps
/// ("lbr-fold", "lbr-call", "lbr-jam", "lbr-call-or-raise", "lbr-random"), a limp patch
/// beside a table blueprint, "route:<base>;<patch>[;<scope>]" (`blueprint::open_route`: the
/// patch answers in pots where a seat other than the small blind limped, within the scope
/// all, pre, post, one or hupost; each file with its own "?tables=" and "&read="), or
/// "search6:<file>[?options]", Mark 4's six-max searcher on a table strategy file (Phase 8b;
/// its leaf tables "<file>.leaf" must be there; the options as in run_match: tables=, leaf=,
/// read=, map=, iters=F/T/R, work=F/T/R, min=, preflop=two and the others of search::seat6, in
/// any order; preflop=two needs "<file>.pfleaf"). A search6 strategy solves a
/// pot of two's streets as it asks them: seconds a decision after the flop. Or
/// "pfsearch:<file>[?tables=<dir>][&read=<rules>][&map=1]", a table strategy file with the
/// preflop search of pots of two on (search::table_preflop, its default settings unless
/// preflop options follow: &pf-trigger=, &pf-target=, &pf-iters=, &pf-leaf-choice=,
/// &pf-play=, &pf-floor=, &pf-leaf=; its preflop leaf tables "<file>.pfleaf", or pf-leaf's,
/// must be there), as in run_match.
/// A "search6:" name with "adapt=on" is L3's X (docs/research/runs/l3/DESIGN.md): the
/// searcher adapting to its opponents with an opponent book, in the simulator's environment
/// only ("env=simulator" or no env=; "book=", "l3=", "frozen=1", "alias=FROM=TO" as
/// search::seat6 reads them). Off by default; refused in a process that has loaded the app's
/// reader, capture, vision, recognition, interact or UI modules (rule 4), and by run_match.
/// Its methods: set_ids, observe_hand, new_stream, save_book, load_book, ledger, report,
/// generation; for any other strategy they raise ValueError.
/// probabilities(state) gives its chances for the player to act. It sees what that player
/// sees: the public state and the player's own cards, never the other cards in `state`.
/// Play a blueprint at the stacks, blinds and table size it was trained for: a strategy file
/// trained with a rake is refused (Python plays without one for now), and one trained with
/// an ante answers only at that ante (ValueError at another).
#[pyclass(module = "pokerscribe_engine", frozen)]
pub struct Strategy {
    name: String,
    inner: Shared,
    /// The ante it was trained with, in chips.
    ante: nlhe::Chips,
    /// The table blueprint, when it is one.
    table: Option<Table>,
    /// L3's X, for an adapt=on name.
    x: Option<X>,
    /// The ids X's decisions read, as set_ids gave them (None before, and after new_stream).
    ids: Mutex<Option<Vec<Option<String>>>>,
    /// The book an X name starts from (its book=), for new_stream.
    start_book: Option<std::path::PathBuf>,
}

impl Strategy {
    /// X's seat in a finished hand, `ids` the ones set_ids gave (refused otherwise) and one a
    /// seat of the table.
    fn hand_seat(&self, what: &str, state: &State, ids: &[Option<String>]) -> PyResult<usize> {
        if self.ids.lock().unwrap().as_deref() != Some(ids) {
            return Err(PyValueError::new_err(format!(
                "{what}: the hand's ids are not the ones set_ids gave for its decisions"
            )));
        }
        let me = search::adapt_host::simulator_seat(ids).map_err(PyValueError::new_err)?;
        let n = state.engine().num_players();
        if n != ids.len() {
            return Err(PyValueError::new_err(format!(
                "{what}: {} ids at a table of {n}",
                ids.len()
            )));
        }
        Ok(me)
    }

    fn x(&self) -> PyResult<&X> {
        self.x.as_ref().ok_or_else(|| {
            PyValueError::new_err(format!(
                "{}: only L3's X (a search6: name with adapt=on) learns from hands",
                self.name
            ))
        })
    }
}

/// A JSON value as the Python object `json.loads` makes of it.
fn to_python<'py>(py: Python<'py>, value: &serde_json::Value) -> PyResult<Bound<'py, PyAny>> {
    py.import("json")?.call_method1("loads", (value.to_string(),))
}

fn json_error(e: serde_json::Error) -> PyErr {
    PyValueError::new_err(e.to_string())
}

#[pymethods]
impl Strategy {
    #[new]
    fn new(py: Python<'_>, name: String) -> PyResult<Strategy> {
        let start_book = x_name(&name).and_then(|n| n.adapt.and_then(|a| a.book));
        if is_x(&name) {
            tripwire(py, &name)?;
        }
        let (inner, ante, table, x) =
            py.detach(|| named(&name)).map_err(PyValueError::new_err)?;
        Ok(Strategy {
            name,
            inner,
            ante,
            table,
            x,
            ids: Mutex::new(None),
            start_book,
        })
    }

    /// The name it was made with.
    #[getter]
    fn name(&self) -> &str {
        &self.name
    }

    /// The chances of each action for the player to act in `state`, holding that seat's
    /// cards: a list of (action, probability) adding up to 1, the action "fold", "check",
    /// "call" or ("raise", to), every one legal in `state`. ValueError once the hand is over.
    fn probabilities<'py>(
        &self,
        py: Python<'py>,
        state: &State,
    ) -> PyResult<Vec<(Bound<'py, PyAny>, f64)>> {
        let state = state.engine();
        let Some(seat) = state.current_player() else {
            return Err(PyValueError::new_err("the hand is over: nobody is to act"));
        };
        check_ante(&self.name, self.ante, state.ante()).map_err(PyValueError::new_err)?;
        let mut probs = ActionProbs::new();
        self.inner
            .action_probs(&PublicState::new(state), state.hole_cards(seat), &mut probs);
        probs
            .as_slice()
            .iter()
            .map(|&(action, p)| {
                let action = match action {
                    Action::Fold => "fold".into_bound_py_any(py)?,
                    Action::Check => "check".into_bound_py_any(py)?,
                    Action::Call => "call".into_bound_py_any(py)?,
                    Action::RaiseTo(to) => ("raise", to).into_bound_py_any(py)?,
                };
                Ok((action, p))
            })
            .collect()
    }

    /// How a table blueprint reads `state` (diagnostics): the abstract decision point, or None
    /// where the abstract game can't follow the hand, and the abstract line as (abstract
    /// seat, action) for each real action it followed, the button the abstract seat 0, an
    /// action "fold", "check", "call" or ("raise", to) in the abstract game's chips (100 a big
    /// blind). ValueError for a strategy that isn't a table blueprint.
    fn reading<'py>(
        &self,
        py: Python<'py>,
        state: &State,
    ) -> PyResult<(Option<u32>, Vec<(usize, Bound<'py, PyAny>)>)> {
        let Some(table) = &self.table else {
            return Err(PyValueError::new_err(format!(
                "{}: reading() is for table blueprints",
                self.name
            )));
        };
        let (node, line) = table.reading(&PublicState::new(state.engine()));
        let line = line
            .into_iter()
            .map(|(seat, action)| {
                let action = match action {
                    Action::Fold => "fold".into_bound_py_any(py)?,
                    Action::Check => "check".into_bound_py_any(py)?,
                    Action::Call => "call".into_bound_py_any(py)?,
                    Action::RaiseTo(to) => ("raise", to).into_bound_py_any(py)?,
                };
                Ok((seat, action))
            })
            .collect::<PyResult<Vec<_>>>()?;
        Ok((node, line))
    }

    /// L3's X: who the players are for the hand to come, one id a seat in the simulator's
    /// namespace ("sim:<bot>"), None at X's own seat and only there. Set before the hand's
    /// first decision; its decisions and observe_hand read them (DESIGN 4.3 and 9).
    fn set_ids(&self, ids: Vec<Option<String>>) -> PyResult<()> {
        let x = self.x()?;
        search::adapt_host::simulator_seat(&ids).map_err(PyValueError::new_err)?;
        let mut mine = self.ids.lock().unwrap();
        if mine.as_ref() != Some(&ids) {
            x.set_ids(&ids);
            *mine = Some(ids);
        }
        Ok(())
    }

    /// L3's X learns the finished hand `state` (DESIGN 9): once a hand, after all its plays
    /// (the first play's state only), with the ids set_ids gave for it (refused if they
    /// differ). `state` may hold every seat's real cards; only X's own and those shown at a
    /// showdown (the seats still in when two or more are) reach the book. Returns the hand's
    /// report as a dict (X's rounds: their charges and gifts; the opponents updated). A frozen
    /// book learns nothing.
    fn observe_hand<'py>(
        &self,
        py: Python<'py>,
        state: &State,
        ids: Vec<Option<String>>,
    ) -> PyResult<Bound<'py, PyAny>> {
        let x = self.x()?;
        let me = self.hand_seat("observe_hand", state, &ids)?;
        let engine = state.engine();
        let report = py
            .detach(|| search::adapt_host::observe_seen(x, engine, me))
            .map_err(PyValueError::new_err)?;
        to_python(py, &serde_json::to_value(&report).map_err(json_error)?)
    }

    /// L3's X learns the finished hand `state` into its opponents' models alone (FC-M's
    /// oracle books, N1-6): as observe_hand (the same ids, only what X's seat saw), but no
    /// rounds and no ledgers, so X's seat may have been played by another agent (a blueprint).
    /// Returns the number of opponents whose model learned the hand.
    fn observe_models(&self, py: Python<'_>, state: &State, ids: Vec<Option<String>>) -> PyResult<usize> {
        let x = self.x()?;
        let me = self.hand_seat("observe_models", state, &ids)?;
        let engine = state.engine();
        py.detach(|| search::adapt_host::observe_seen_models(x, engine, me))
            .map_err(PyValueError::new_err)
    }

    /// L3's X scores each opponent's decisions in every hand it learns, before learning it
    /// (FC-M's M1-6): on or off. Reads only; the count models start afresh with each stream.
    fn set_scoring(&self, on: bool) -> PyResult<()> {
        self.x()?.set_scoring(on);
        Ok(())
    }

    /// L3's X's scores since the last call: a list of {"id", "model", "sigma", "count",
    /// "count_sizes", "decisions"}, minus the log-likelihoods in nats of each opponent's
    /// actions in a hand under the model, σ*, the B0-like counts and the counts with sizes.
    fn take_scores<'py>(&self, py: Python<'py>) -> PyResult<Bound<'py, PyAny>> {
        let scores = self.x()?.take_scores();
        to_python(py, &serde_json::to_value(&scores).map_err(json_error)?)
    }

    /// L3's X's notes on the player `id` in its book (F2's notes: key, direction, confidence,
    /// p, n_eff, effect, text), or None for an id the book hasn't (N1-6).
    fn notes<'py>(&self, py: Python<'py>, id: &str) -> PyResult<Option<Bound<'py, PyAny>>> {
        match self.x()?.notes(id) {
            None => Ok(None),
            Some(n) => Ok(Some(to_python(py, &serde_json::to_value(&n).map_err(json_error)?)?)),
        }
    }

    /// L3's X's posterior means for the player `id`: {"dense": a row of six features per class
    /// node, "image": two such rows}, or None for an id the book hasn't (N1-6's oracle).
    fn posterior_means<'py>(&self, py: Python<'py>, id: &str) -> PyResult<Option<Bound<'py, PyAny>>> {
        match self.x()?.posterior_means(id) {
            None => Ok(None),
            Some((dense, image)) => {
                Ok(Some(to_python(py, &serde_json::json!({"dense": dense, "image": image}))?))
            }
        }
    }

    /// L3's X starts a new stream (DESIGN 9): the book at `book`, else the name's book= (a
    /// warm start), else an empty one; no ids, its counts at 0, its caches cleared. The
    /// generation keeps growing.
    #[pyo3(signature = (book=None))]
    fn new_stream(&self, book: Option<std::path::PathBuf>) -> PyResult<()> {
        let x = self.x()?;
        x.new_stream(None).map_err(PyValueError::new_err)?;
        *self.ids.lock().unwrap() = None;
        if let Some(path) = book.or_else(|| self.start_book.clone()) {
            x.load_book(&path)
                .map_err(|e| PyValueError::new_err(format!("{}: {e}", path.display())))?;
        }
        Ok(())
    }

    /// L3's X writes its book to `path` (a .psbook file; never in the repository).
    fn save_book(&self, path: std::path::PathBuf) -> PyResult<()> {
        self.x()?
            .save_book(&path)
            .map_err(|e| PyValueError::new_err(format!("{}: {e}", path.display())))
    }

    /// L3's X replaces its book with the one at `path` (built in our simulator or arena, on
    /// the same strategy file and constants).
    fn load_book(&self, path: std::path::PathBuf) -> PyResult<()> {
        self.x()?
            .load_book(&path)
            .map_err(|e| PyValueError::new_err(format!("{}: {e}", path.display())))
    }

    /// L3's X: each opponent's ledger in the book, {id: ledger as a dict}.
    fn ledger<'py>(&self, py: Python<'py>) -> PyResult<Bound<'py, PyAny>> {
        let mut ledgers = serde_json::Map::new();
        for (id, l) in self.x()?.ledgers() {
            ledgers.insert(id, serde_json::to_value(&l).map_err(json_error)?);
        }
        to_python(py, &serde_json::Value::Object(ledgers))
    }

    /// L3's X's report, as `search table-match` gives it: its counts since the last report
    /// (taken), S's counts, whether its book is frozen and the ledgers.
    fn report<'py>(&self, py: Python<'py>) -> PyResult<Bound<'py, PyAny>> {
        to_python(py, &search::adapt_host::x_report(self.x()?))
    }

    /// L3's X's view generation: it grows whenever the book or the ids change, and never
    /// goes back (new_stream included).
    #[getter]
    fn generation(&self) -> PyResult<u64> {
        Ok(self.x()?.generation())
    }

    fn __repr__(&self) -> String {
        format!("Strategy({:?})", self.name)
    }
}
