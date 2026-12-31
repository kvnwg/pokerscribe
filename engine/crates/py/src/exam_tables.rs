//! The exam's weak tables (engine/crates/exam) with Python agents at them, and the fast copy of B0's card
//! simulation. Used by tools/exam/b0.py.

use std::sync::{Arc, Mutex};
use std::time::Instant;

use ::arena::SessionConfig;
use eval::Card;
use exam::b0::{answer, Question};
use exam::open_book::Open;
use exam::play::{kept, play, report, Others};
use exam::tables::Range;
use pyo3::exceptions::PyValueError;
use pyo3::prelude::*;
use pyo3::types::PyBytes;

use crate::arena::{agent, Failure};

/// Plays a weak table of the exam ("formula", "amateur", "learned", or "old:NAME"), or one of copies of a Rust agent ("strong:NAME"), and returns the line
/// `exam play` prints, as JSON: every agent in the same seat, on the same cards, against the same players.
///
/// agents: as in run_match, a Rust agent's name or a Python object with act(view). seed: one of the
/// exam's (a sealed one is refused). stream: the table's number in its test. sessions, first, hands:
/// sessions first to first + sessions - 1, of so many hands each. keep: also give each agent's bb/100
/// in the first so many sessions ("kept"). One thread: Python agents take turns anyway.
/// chairs: how many sit there, the agent's own chair among them; 2 is a table for two (`docs/research/runs/two_players/exam`). No exam at a full table says it.
/// "loose" is a table for a measurement, not one of the exam's: seed a tuning seed for the players, stream the cards' seed.
#[pyfunction]
#[pyo3(signature = (table, seed, agents, sessions, *, stream=0, first=0, hands=300, keep=0, chairs=6))]
#[allow(clippy::too_many_arguments)]
pub fn exam_play(
    py: Python<'_>,
    table: &str,
    seed: u64,
    agents: Vec<Bound<'_, PyAny>>,
    sessions: u64,
    stream: u64,
    first: u64,
    hands: u32,
    keep: usize,
    chairs: usize,
) -> PyResult<String> {
    let started = Instant::now();
    if Range::of(seed).map_err(PyValueError::new_err)? == Range::Sealed {
        return Err(PyValueError::new_err("sealed seeds wait for the final validation"));
    }
    let failure: Failure = Arc::new(Mutex::new(None));
    let arms = agents.iter().map(|a| Ok(agent(a, &failure, 0, &nlhe::Rake::NONE)?.0)).collect::<PyResult<Vec<_>>>()?;
    let config = SessionConfig { first, hands, threads: 1, ..SessionConfig::new(seed, sessions) };
    let rows = if table == "loose" {
        // No table of the exam: its loosest amateurs, for docs/research/runs/council/room. A tuning seed only.
        Open::loose_table(seed, first).map_err(PyValueError::new_err)?;
        let five = |s| Open::loose_table(seed, s).expect("a tuning seed").into_iter().map(|x| x.agent("loose")).collect();
        let config = SessionConfig { seed: stream, ..config };
        py.detach(|| ::arena::play_sessions(&config, &arms, &five, &|_| {}).map_err(|e| e.to_string()))
    } else {
        let others = match table.strip_prefix("strong:") {
            Some(name) => search::agents::agent(name, 0, &nlhe::Rake::NONE).map(Others::Strong),
            None => Others::weak(table),
        };
        let others = others.and_then(|x| x.at(chairs)).map_err(PyValueError::new_err)?;
        py.detach(|| play(&config, stream, &others, &arms))
    };
    if let Some(error) = failure.lock().unwrap().take() {
        return Err(error);
    }
    let rows = rows.map_err(PyValueError::new_err)?;
    let mut line = report(&rows, arms.len(), started);
    line["hands"] = hands.into();
    line["first"] = first.into();
    if chairs != exam::tables::OTHERS + 1 {
        line["chairs"] = chairs.into();
    }
    if keep > 0 {
        line["kept"] = kept(&rows, arms.len(), keep);
    }
    Ok(line.to_string())
}

fn cards(numbers: &[u8]) -> PyResult<Vec<Card>> {
    let one = |&i: &u8| Card::from_index(i).ok_or_else(|| PyValueError::new_err(format!("card {i} is not in 0..52")));
    numbers.iter().map(one).collect()
}

/// The hands of `range` (card numbers, two a hand) without a card of `seen`, in order.
#[pyfunction]
pub fn b0_range<'py>(py: Python<'py>, range: &[u8], seen: &[u8]) -> Bound<'py, PyBytes> {
    let open = range.chunks_exact(2).filter(|two| !two.iter().any(|c| seen.contains(c)));
    PyBytes::new(py, &open.flatten().copied().collect::<Vec<u8>>())
}

/// B0's card simulation (app/poker/equity.py, _equity_cached), number for number: (total, squares,
/// count, exact). hero, board, deck and range are card numbers as bytes, the deck in Python's order,
/// range (None: any two cards) already without the seen cards.
#[pyfunction]
#[pyo3(signature = (hero, board, opponents, range, deck, seed, iterations))]
pub fn b0_equity(
    py: Python<'_>,
    hero: &[u8],
    board: &[u8],
    opponents: usize,
    range: Option<&[u8]>,
    deck: &[u8],
    seed: u64,
    iterations: u64,
) -> PyResult<(f64, f64, u64, bool)> {
    let (hero, board, deck) = (cards(hero)?, cards(board)?, cards(deck)?);
    let range = range.map(cards).transpose()?.map(|r| r.chunks_exact(2).map(|x| [x[0], x[1]]).collect::<Vec<_>>());
    let cards_fit = hero.len() == 2 && board.len() <= 5 && (1..=9).contains(&opponents);
    if !cards_fit || range.as_ref().is_some_and(Vec::is_empty) || deck.len() < 5 + 2 * opponents {
        return Err(PyValueError::new_err("two hole cards, at most five on the board, 1 to 9 opponents, a range with a hand in it"));
    }
    let hero = [hero[0], hero[1]];
    let question = Question { hero, board: &board, opponents, range: range.as_deref(), deck: &deck, seed, iterations };
    let a = py.detach(|| answer(&question));
    Ok((a.total, a.squares, a.count, a.exact))
}
