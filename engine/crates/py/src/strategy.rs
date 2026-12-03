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

use crate::agents::{check_ante, search6, split_options, trained_ante};
use crate::game::State;

type Shared = Arc<dyn lbr::Strategy + Send + Sync>;

/// The names [`Strategy`] knows besides `blueprint:<file>`: LBR's chumps.
const CHUMPS: [&str; 5] = [
    "lbr-fold",
    "lbr-call",
    "lbr-jam",
    "lbr-call-or-raise",
    "lbr-random",
];

/// The strategy a name asks for, as [`Strategy::new`] describes it, and the ante it was
/// trained with (0 for the chumps). A strategy file trained with a rake is refused: a
/// strategy asked from Python plays without one (Phase 10; `run_match` takes a table's rake).
fn named(name: &str) -> Result<(Shared, nlhe::Chips), String> {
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
        let strategy = if table {
            blueprint::TableBlueprint::open(path, tables, load)
                .map(|b| Arc::new(b.with_read_rules(read)) as Shared)
                .map_err(|e| format!("{name}: {e}"))
        } else {
            blueprint::Blueprint::open(path, tables, load)
                .map(|b| Arc::new(b) as Shared)
                .map_err(|e| format!("{name}: {e}"))
        };
        return strategy.map(|s| (s, ante));
    }
    if let Some(rest) = name.strip_prefix(search::seat6::PREFIX) {
        return search6(name, rest).map(|(agent, ante)| (Arc::new(agent) as Shared, ante));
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
                "unknown strategy {name:?}: use blueprint:<file>, search6:<file> or one of {}",
                CHUMPS.join(", ")
            ))
        }
    };
    Ok((chump, 0))
}

/// A Rust strategy, asked from Python for the chances of each action.
///
/// Strategy(name): "blueprint:<file>" (a heads-up or a table strategy file, with
/// "?tables=<dir>" for the bucket tables as in run_match, "&read=<rules>" for a table file's
/// read rules (ROADMAP 4.1 item 2: never-all-in, last-node), and "?map=1" or "&map=1" to
/// memory-map the file rather than read it: the same play), or one of LBR's chumps
/// ("lbr-fold", "lbr-call", "lbr-jam", "lbr-call-or-raise", "lbr-random"), or
/// "search6:<file>[?options]", Mark 4's six-max searcher on a table strategy file (Phase 8b;
/// its leaf tables "<file>.leaf" must be there; the options as in run_match: tables=, leaf=,
/// read=, map=, iters=F/T/R, work=F/T/R, min=, in any order). A search6 strategy solves a
/// pot of two's streets as it asks them: seconds a decision after the flop.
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
}

#[pymethods]
impl Strategy {
    #[new]
    fn new(py: Python<'_>, name: String) -> PyResult<Strategy> {
        let (inner, ante) = py.detach(|| named(&name)).map_err(PyValueError::new_err)?;
        Ok(Strategy { name, inner, ante })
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

    fn __repr__(&self) -> String {
        format!("Strategy({:?})", self.name)
    }
}
