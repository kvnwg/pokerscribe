//! The table where a person plays against our bots (engine/crates/play), one move at a time. Used by app/play.

use std::sync::Mutex;

use nlhe::{Action, Chips};
use play::{open, Order, Settings, Table};
use pyo3::exceptions::PyValueError;
use pyo3::prelude::*;
use pyo3::types::PyAny;
use pyo3::IntoPyObjectExt;

use crate::game::parse_action;

/// The app's modules that read a screen or click on one. The bots here remember the players of a session, so this table
/// never runs in a process with any of them (rule 4, docs/research/README.md): the window has a process of its own.
const READER_MODULES: [&str; 5] = ["app.capture", "app.recognition", "app.vision", "app.interact", "app.ui"];

fn no_reader_here(py: Python<'_>) -> PyResult<()> {
    let modules = py.import("sys")?.getattr("modules")?;
    for name in READER_MODULES {
        if modules.contains(name)? {
            return Err(PyValueError::new_err(format!(
                "the play table never runs in a process with the app's {name} loaded (rule 4): python -m app.play"
            )));
        }
    }
    Ok(())
}

/// A table for one person and our bots, with play chips.
///
/// PlayTable(names, seed): each chair's player clockwise, None for the person, and otherwise a name as in run_match
/// ("council:FILE?...", "blueprint:FILE?...", "plcp:FILE?...", "tag") or the exam's name for one of its weak players
/// ("formula:1316601/12#3": kind, seed, table, chair; only the tuning seeds). adviser: the name of the strategy that
/// answers advice(). first_button: the chair with the button in the first hand; after it the button goes clockwise.
/// Everybody has `stack` chips in every hand. The same seed deals the same cards.
///
/// deal() starts a hand. While to_act is a bot's chair, bot_moves(); when it is the person's, person_moves(action,
/// amount). seen() is what the person sees, as a dict: never another player's cards before a showdown.
///
/// Opening a big file and a bot's move can take a while: both let other Python threads run. One thread at a time plays.
#[pyclass(module = "pokerscribe_engine", frozen)]
pub struct PlayTable {
    table: Mutex<Table>,
}

impl PlayTable {
    /// Something that may take a while.
    fn working<T: Send>(&self, py: Python<'_>, work: impl FnOnce(&mut Table) -> Result<T, String> + Send) -> PyResult<T> {
        py.detach(|| work(&mut self.table.lock().unwrap())).map_err(PyValueError::new_err)
    }
}

#[pymethods]
impl PlayTable {
    #[new]
    #[pyo3(signature = (names, seed, *, adviser=None, first_button=0, stack=10_000, small_blind=50, big_blind=100))]
    #[allow(clippy::too_many_arguments)]
    fn new(
        py: Python<'_>,
        names: Vec<Option<String>>,
        seed: u64,
        adviser: Option<String>,
        first_button: usize,
        stack: Chips,
        small_blind: Chips,
        big_blind: Chips,
    ) -> PyResult<PlayTable> {
        no_reader_here(py)?;
        let settings = Settings { stack, small_blind, big_blind, order: Order::Clockwise(first_button), ..Settings::new(seed) };
        let made = py.detach(|| {
            let (seats, adviser) = open(&names, adviser.as_deref())?;
            Table::new(seats, adviser, settings)
        });
        Ok(PlayTable { table: Mutex::new(made.map_err(PyValueError::new_err)?) })
    }

    /// Deals the next hand.
    fn deal(&self, py: Python<'_>) -> PyResult<()> {
        self.working(py, Table::deal)
    }

    /// The chair whose turn it is, or None when the hand is over.
    #[getter]
    fn to_act(&self, py: Python<'_>) -> PyResult<Option<usize>> {
        self.working(py, |t| Ok(t.to_act()))
    }

    /// The bot whose turn it is moves.
    fn bot_moves(&self, py: Python<'_>) -> PyResult<()> {
        self.working(py, Table::bot_moves)
    }

    /// The person's move: "fold", "check", "call" or "raise" with the total bet of the street. ValueError, and nothing
    /// changes, if the rules don't allow it.
    #[pyo3(signature = (action, amount=None))]
    fn person_moves(&self, py: Python<'_>, action: &str, amount: Option<Chips>) -> PyResult<()> {
        let action = parse_action(action, amount)?;
        self.working(py, move |t| t.person_moves(action))
    }

    /// What the adviser would do in the person's chair with the person's cards: a list of (action, amount, chance), the
    /// amount None for anything but a raise.
    fn advice(&self, py: Python<'_>) -> PyResult<Vec<(&'static str, Option<Chips>, f64)>> {
        let chances = self.working(py, |t| t.advice().map(<[_]>::to_vec))?;
        let row = |(action, chance)| match action {
            Action::Fold => ("fold", None, chance),
            Action::Check => ("check", None, chance),
            Action::Call => ("call", None, chance),
            Action::RaiseTo(to) => ("raise", Some(to), chance),
        };
        Ok(chances.into_iter().map(row).collect())
    }

    /// What the person sees (engine/crates/play, Table::seen).
    fn seen<'py>(&self, py: Python<'py>) -> PyResult<Bound<'py, PyAny>> {
        let seen = self.working(py, |t| Ok(t.seen().to_string()))?;
        py.import("json")?.call_method1("loads", (seen,))
    }

    /// Everybody's cards by chair, once the hand is over.
    fn all_cards<'py>(&self, py: Python<'py>) -> PyResult<Bound<'py, PyAny>> {
        self.working(py, |t| t.all_cards())?.into_bound_py_any(py)
    }
}
