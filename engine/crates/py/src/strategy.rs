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

use crate::agents::split_tables;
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

/// The strategy a name asks for, as [`Strategy::new`] describes it, and the table blueprint
/// itself when it is one (for [`Strategy::reading`]).
fn named(name: &str) -> Result<(Shared, Option<Table>), String> {
    if let Some(rest) = name.strip_prefix("blueprint:") {
        let (path, tables) = split_tables(rest);
        let path = Path::new(path);
        let table = blueprint::TableBlueprint::spec_of(path)
            .map_err(|e| format!("{name}: {e}"))?
            .is_some();
        return if table {
            let b: Table = Arc::new(
                blueprint::TableBlueprint::load(path, tables)
                    .map_err(|e| format!("{name}: {e}"))?,
            );
            Ok((b.clone() as Shared, Some(b)))
        } else {
            blueprint::Blueprint::load(path, tables)
                .map(|b| (Arc::new(b) as Shared, None))
                .map_err(|e| format!("{name}: {e}"))
        };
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
                "unknown strategy {name:?}: use blueprint:<file> or one of {}",
                CHUMPS.join(", ")
            ))
        }
    };
    Ok((chump, None))
}

/// A Rust strategy, asked from Python for the chances of each action.
///
/// Strategy(name): "blueprint:<file>" (a heads-up or a table strategy file, with
/// "?tables=<dir>" for the bucket tables as in run_match), or one of LBR's chumps
/// ("lbr-fold", "lbr-call", "lbr-jam", "lbr-call-or-raise", "lbr-random").
/// probabilities(state) gives its chances for the player to act. It sees what that player
/// sees: the public state and the player's own cards, never the other cards in `state`.
/// Play a blueprint at the stacks, blinds and table size it was trained for.
#[pyclass(module = "pokerscribe_engine", frozen)]
pub struct Strategy {
    name: String,
    inner: Shared,
    table: Option<Table>,
}

#[pymethods]
impl Strategy {
    #[new]
    fn new(py: Python<'_>, name: String) -> PyResult<Strategy> {
        let (inner, table) = py.detach(|| named(&name)).map_err(PyValueError::new_err)?;
        Ok(Strategy { name, inner, table })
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

    /// How a table blueprint reads `state` (for diagnostics): (node, line), node the
    /// decision point of its abstract game or None where that game can't follow the hand
    /// (the blueprint then checks or calls), line the abstract action taken for each real
    /// one, as (seat counted from the button, action), shorter than the real history once
    /// the abstract game stopped following. None for any other strategy.
    fn reading<'py>(
        &self,
        py: Python<'py>,
        state: &State,
    ) -> PyResult<Option<(Option<u32>, Vec<(usize, Bound<'py, PyAny>)>)>> {
        let Some(table) = &self.table else {
            return Ok(None);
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
        Ok(Some((node, line)))
    }

    fn __repr__(&self) -> String {
        format!("Strategy({:?})", self.name)
    }
}
