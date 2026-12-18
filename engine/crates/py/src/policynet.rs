//! N1's heads-up short-stack environment and networks (`policynet`, docs/research/runs/n1/
//! PREREG.md): `HuEnv` plays a batch of hands in lockstep for training, `PolicyNet` runs a
//! network file's Rust forward pass (checked against PyTorch), `pf_observations` gives the
//! push-or-fold game's observations for each starting hand. Arrays cross as little-endian
//! bytes (`numpy.frombuffer`): observations as float32, masks and players as uint8.

use std::path::PathBuf;

use pyo3::exceptions::PyValueError;
use pyo3::prelude::*;
use pyo3::types::PyBytes;

use policynet::encode::{observe, strength, ActionRow, OBS_LEN};
use policynet::game::{column_actions, HuGame, ALL_IN, COLUMNS};
use policynet::{HuEnv as Env, Net};

fn f32_bytes(v: &[f32]) -> Vec<u8> {
    v.iter().flat_map(|x| x.to_le_bytes()).collect()
}

fn game(name: &str) -> PyResult<HuGame> {
    HuGame::named(name)
        .ok_or_else(|| PyValueError::new_err(format!("no game {name:?} (pf20, pf10, hu20, hu10)")))
}

/// A batch of heads-up hands of one of N1's games (pf20, pf10, hu20, hu10), one hand each
/// between resets, dealt by the environment's own generator (seeded), the button
/// alternating by slot. reset(), then observe() and step() until num_waiting is 0.
#[pyclass(module = "pokerscribe_engine")]
pub struct HuEnv {
    env: Env,
}

#[pymethods]
impl HuEnv {
    #[new]
    fn new(game_name: &str, num_envs: usize, seed: u64) -> PyResult<Self> {
        if num_envs == 0 {
            return Err(PyValueError::new_err("num_envs: at least 1"));
        }
        Ok(HuEnv {
            env: Env::new(game(game_name)?, num_envs, seed),
        })
    }

    #[getter]
    fn num_envs(&self) -> usize {
        self.env.num_envs()
    }

    #[getter]
    fn num_players(&self) -> usize {
        2
    }

    #[getter]
    fn tensor_len(&self) -> usize {
        OBS_LEN
    }

    #[getter]
    fn num_actions(&self) -> usize {
        COLUMNS
    }

    /// The largest payoff in chips (the stack): returns are divided by it.
    #[getter]
    fn max_payoff(&self) -> f64 {
        self.env.game.max_payoff()
    }

    #[getter]
    fn num_waiting(&self) -> usize {
        self.env.num_waiting()
    }

    fn reset(&mut self) {
        self.env.reset()
    }

    /// For the waiting hands, in order: (players as uint8 bytes, observations as float32
    /// bytes, legal masks as uint8 bytes).
    fn observe<'py>(
        &mut self,
        py: Python<'py>,
    ) -> (
        Bound<'py, PyBytes>,
        Bound<'py, PyBytes>,
        Bound<'py, PyBytes>,
    ) {
        let (mut players, mut obs, mut masks) = (Vec::new(), Vec::new(), Vec::new());
        self.env.observe(&mut players, &mut obs, &mut masks);
        (
            PyBytes::new(py, &players),
            PyBytes::new(py, &f32_bytes(&obs)),
            PyBytes::new(py, &masks),
        )
    }

    fn waiting(&self) -> Vec<u32> {
        self.env.waiting()
    }

    /// One column for each waiting hand, in order. Returns the hands that ended: a list of
    /// (slot, [payoff of seat 0, payoff of seat 1]) in chips.
    fn step(&mut self, actions: Vec<u32>) -> PyResult<Vec<(u32, Vec<f64>)>> {
        let ended = self.env.step(&actions).map_err(PyValueError::new_err)?;
        Ok(ended
            .into_iter()
            .map(|e| (e.env, e.payoffs.to_vec()))
            .collect())
    }

    /// The generator's state (one 64-bit word), to save with a checkpoint.
    fn rng_state(&self) -> u64 {
        self.env.rng_state()
    }

    fn set_rng_state(&mut self, state: u64) {
        self.env.set_rng_state(state)
    }
}

/// A policy network file (`tools/n1/nets.py` writes them) with the Rust forward pass.
#[pyclass(module = "pokerscribe_engine", frozen)]
pub struct PolicyNet {
    net: Net,
}

#[pymethods]
impl PolicyNet {
    #[new]
    fn new(path: PathBuf) -> PyResult<Self> {
        Ok(PolicyNet {
            net: Net::load(&path).map_err(PyValueError::new_err)?,
        })
    }

    #[getter]
    fn form(&self) -> &'static str {
        self.net.form()
    }

    /// The logits of `n` observations (float32 bytes, n x 389), as float32 bytes (n x 5).
    fn logits<'py>(&self, py: Python<'py>, obs: &[u8], n: usize) -> PyResult<Bound<'py, PyBytes>> {
        if obs.len() != 4 * n * OBS_LEN {
            return Err(PyValueError::new_err(format!(
                "{} bytes for {n} observations of {OBS_LEN} float32",
                obs.len()
            )));
        }
        let x: Vec<f32> = obs
            .chunks_exact(4)
            .map(|c| f32::from_le_bytes(c.try_into().unwrap()))
            .collect();
        let mut out = vec![0.0f32; n * COLUMNS];
        py.detach(|| self.net.logits(&x, n, &mut out));
        Ok(PyBytes::new(py, &f32_bytes(&out)))
    }
}

/// The push-or-fold game's two decisions for each of the 169 starting hands: (names in
/// chart order as `abstract_game::class_name` writes them, the small blind's observations
/// at the start, the big blind's facing the jam, each 169 x 389 float32 bytes, the legal
/// masks of the two, 5 uint8 each). One hand stands for its class: the observation is
/// the same for every hand of a class (suits are renamed to a standard form).
#[pyfunction]
pub fn pf_observations<'py>(
    py: Python<'py>,
    game_name: &str,
) -> PyResult<(
    Vec<String>,
    Bound<'py, PyBytes>,
    Bound<'py, PyBytes>,
    Bound<'py, PyBytes>,
)> {
    let g = game(game_name)?;
    if !g.name.starts_with("pf") {
        return Err(PyValueError::new_err("pf_observations: pf20 or pf10"));
    }
    let mut names = Vec::with_capacity(169);
    let (mut sb, mut bb) = (Vec::new(), Vec::new());
    let mut masks = Vec::new();
    let button = 0;
    for class in 0..169u8 {
        names.push(abstract_game::class_name(class));
        let (row, col) = (class / 13, class % 13);
        let (hi, lo) = (12 - row.min(col), 12 - row.max(col));
        // Suited above the diagonal, offsuit below, pairs on it.
        let hole = if row < col {
            [nlhe::card(hi, 0), nlhe::card(lo, 0)]
        } else if row > col {
            [nlhe::card(hi, 0), nlhe::card(lo, 1)]
        } else {
            [nlhe::card(hi, 0), nlhe::card(hi, 1)]
        };
        assert_eq!(abstract_game::preflop_class(hole), class);
        // Any deal: the other cards are not seen.
        let mut deal = nlhe::Deal::from_seed(1, 2, button);
        let others: Vec<u8> = (0..52u8).filter(|c| !hole.contains(c)).collect();
        deal.hole[0] = hole;
        deal.hole[1] = [others[0], others[1]];
        deal.board = [others[2], others[3], others[4], others[5], others[6]];
        let mut s = g.new_hand(button, deal);
        let mut x = vec![0.0f32; OBS_LEN];
        observe(&s, hole, &[], strength(hole, &[]), g.stack, &mut x);
        sb.extend_from_slice(&x);
        let cols = column_actions(&g.menus, &s);
        masks.extend(cols.iter().map(|c| c.is_some() as u8));
        // The big blind facing the jam, holding the same hand.
        let jam = cols[ALL_IN].expect("the small blind may jam");
        let before = s.clone();
        let mut deal2 = deal;
        deal2.hole[0] = deal.hole[1];
        deal2.hole[1] = hole;
        s = g.new_hand(button, deal2);
        s.apply(jam).unwrap();
        let rows = [ActionRow::new(&before, jam, s.history()[0].added, g.stack)];
        observe(&s, hole, &rows, strength(hole, &[]), g.stack, &mut x);
        bb.extend_from_slice(&x);
        let cols = column_actions(&g.menus, &s);
        masks.extend(cols.iter().map(|c| c.is_some() as u8));
    }
    // Masks: the small blind's 169 rows, then the big blind's, interleaved per class above;
    // reorder to all small blind rows first.
    let mut ordered = Vec::with_capacity(masks.len());
    for seat in 0..2 {
        for class in 0..169 {
            let at = (class * 2 + seat) * COLUMNS;
            ordered.extend_from_slice(&masks[at..at + COLUMNS]);
        }
    }
    Ok((
        names,
        PyBytes::new(py, &f32_bytes(&sb)),
        PyBytes::new(py, &f32_bytes(&bb)),
        PyBytes::new(py, &ordered),
    ))
}
