//! A Rust strategy that Python asks for the chances of each action at a hand (Phase 8, B8):
//! the blueprint as the app's seat in tools/simulate.py, compared with B0 in that seat.

use std::path::Path;
use std::sync::Arc;

use lbr::{
    ActionProbs, AlwaysCall, AlwaysFold, AlwaysRaise, CallOrRaise, PublicState, RaiseSize,
    UniformRandom,
};
use nlhe::Action;
use pyo3::exceptions::PyValueError;
use pyo3::prelude::*;
use pyo3::IntoPyObjectExt;

use crate::agents::{check_ante, pfsearch, search6, split_options, trained_ante};
use crate::game::State;

type Shared = Arc<dyn lbr::Strategy + Send + Sync>;
type Table = Arc<blueprint::TableBlueprint<Arc<blueprint::Buckets>>>;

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
fn named(name: &str) -> Result<(Shared, nlhe::Chips, Option<Table>), String> {
    if let Some(rest) = name.strip_prefix("route:") {
        let route = blueprint::open_route(rest, blueprint::Load::Read)?;
        let base = rest.split(';').next().unwrap_or("");
        let (base, _) = blueprint::ReadRules::split(base)?;
        let base = base.rsplit_once("?tables=").map_or(base, |(p, _)| p);
        let ante = trained_ante(name, Path::new(base), None)?;
        return Ok((Arc::new(route) as Shared, ante, None));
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
            return Ok((b.clone() as Shared, ante, Some(b)));
        }
        return blueprint::Blueprint::open(path, tables, load)
            .map(|b| (Arc::new(b) as Shared, ante, None))
            .map_err(|e| format!("{name}: {e}"));
    }
    if let Some(rest) = name.strip_prefix(search::seat6::PREFIX) {
        return search6(name, rest).map(|(agent, ante)| (Arc::new(agent) as Shared, ante, None));
    }
    if let Some(rest) = name.strip_prefix(search::table_preflop::PREFIX) {
        return pfsearch(name, rest, None)
            .map(|(agent, ante)| (Arc::new(agent) as Shared, ante, None));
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
    Ok((chump, 0, None))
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
}

#[pymethods]
impl Strategy {
    #[new]
    fn new(py: Python<'_>, name: String) -> PyResult<Strategy> {
        let (inner, ante, table) = py.detach(|| named(&name)).map_err(PyValueError::new_err)?;
        Ok(Strategy {
            name,
            inner,
            ante,
            table,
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

    fn __repr__(&self) -> String {
        format!("Strategy({:?})", self.name)
    }
}
