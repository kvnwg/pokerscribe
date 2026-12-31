//! The folk's tables (engine/crates/folk), and those of `gut` (engine/crates/gut), with Python agents at them.

use std::sync::{Arc, Mutex};

use ::arena::{mix, play_sessions, SessionConfig};
use folk::Range;
use pyo3::exceptions::PyValueError;
use pyo3::prelude::*;

use crate::arena::{agent, Failure};

/// Plays tables of five invented people (engine/crates/folk) and returns every agent's bb/100 in every
/// session, [agent][session]: the same seat, cards and people for all of them, and the same sessions as
/// `folk play --seed`.
///
/// agents: as in run_match, a Rust agent's name or a Python object with act(view). seed: one of the folk's
/// (a sealed one is refused). sessions, first, hands: sessions first to first + sessions - 1, of so many
/// hands each. One thread: Python agents take turns anyway. gut: the people are those of engine/crates/gut, who go by feeling, and seed may be any.
#[pyfunction]
#[pyo3(signature = (seed, agents, sessions, *, first=0, hands=300, gut=false))]
pub fn folk_play(py: Python<'_>, seed: u64, agents: Vec<Bound<'_, PyAny>>, sessions: u64, first: u64, hands: u32, gut: bool) -> PyResult<Vec<Vec<f64>>> {
    if !gut && Range::of(seed).map_err(PyValueError::new_err)? == Range::Sealed {
        return Err(PyValueError::new_err("sealed seeds wait for the manager's word"));
    }
    let failure: Failure = Arc::new(Mutex::new(None));
    let arms = agents.iter().map(|a| Ok(agent(a, &failure, 0, &nlhe::Rake::NONE)?.0)).collect::<PyResult<Vec<_>>>()?;
    let config = SessionConfig { first, hands, threads: 1, ..SessionConfig::new(mix(seed, 7), sessions) };
    let table = |s: u64| if gut { ::gut::tables::table(seed, s) } else { folk::table(seed, s).expect("the seed was checked") };
    let rows = py.detach(|| play_sessions(&config, &arms, &table, &|_| {}));
    if let Some(error) = failure.lock().unwrap().take() {
        return Err(error);
    }
    let rows = rows.map_err(|e| PyValueError::new_err(e.to_string()))?;
    Ok((0..arms.len()).map(|a| rows.iter().map(|r| r.bb_per_100[a]).collect()).collect())
}
