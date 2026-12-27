//! ABR6's training table (`abr6::TableEnv`, docs/research/runs/s0/abr6/PREREG.md): a batch of
//! No-Limit Hold'em hands in lockstep, the learner in one seat and the frozen target in the
//! others, played inside the engine. Arrays cross as little-endian bytes, as `ToyEnv`'s:
//! tensors as float32, masks as uint8. `tools/abr6/table.py` wraps it for the trainer.

use std::path::Path;
use std::sync::Arc;

use pyo3::exceptions::PyValueError;
use pyo3::prelude::*;
use pyo3::types::PyBytes;

use blueprint::Load;

fn f32_bytes(v: &[f32]) -> Vec<u8> {
    v.iter().flat_map(|x| x.to_le_bytes()).collect()
}

fn err(e: impl std::fmt::Display) -> PyErr {
    PyValueError::new_err(e.to_string())
}

/// The learner's table: `episodes` hands of `players` at a time, every stack `stack_bb` big
/// blinds at 50/100, against the target `against` (as the lbr6 program names opponents:
/// `blueprint:FILE`, `call`, ...), the learner choosing among `grid`'s columns (`wide-t`,
/// `fcpa`, `menu`; `wide-h` only with `gate`, a gate's allocation in the seed registry
/// `seeds`, default docs/research/seeds.json from the working directory up). reset(), then
/// observe() and step() until num_waiting is 0.
#[pyclass(module = "pokerscribe_engine")]
pub struct TableEnv {
    env: abr6::TableEnv,
    stack_bb: u32,
}

#[pymethods]
impl TableEnv {
    #[new]
    #[pyo3(signature = (against, grid, players, stack_bb, episodes, seed, gate = "", seeds = None, tables = None, threads = 1))]
    #[allow(clippy::too_many_arguments)]
    fn new(
        against: &str,
        grid: &str,
        players: usize,
        stack_bb: u32,
        episodes: usize,
        seed: u64,
        gate: &str,
        seeds: Option<&str>,
        tables: Option<&str>,
        threads: usize,
    ) -> PyResult<Self> {
        let held_out = grid == "wide-h";
        if held_out {
            if gate.is_empty() {
                return Err(err(
                    "the wide-h grid is LBR6-wide-H's, held back for gates (ROADMAP 2.6): name \
                     the gate's registered allocation (gate-...)",
                ));
            }
            let path = abr6::cli::find_seeds(seeds.map(Path::new)).map_err(err)?;
            abr6::cli::gate_registered(gate, &path).map_err(err)?;
        }
        let g = abr6::Grid::named(grid, held_out).map_err(err)?;
        // `any:NAME`: any agent of `search::agents`.
        let t = match against.strip_prefix("any:") {
            Some(name) => abr6::agent_target(
                search::agents::agent(name, 0, &nlhe::Rake::NONE).map_err(err)?,
            ),
            None => abr6::target(against, tables.map(Path::new), Load::Map).map_err(err)?,
        };
        let mut env = abr6::TableEnv::new(t, g, players, stack_bb, episodes, seed).map_err(err)?;
        env.set_threads(threads);
        Ok(TableEnv { env, stack_bb })
    }

    #[getter]
    fn players(&self) -> usize {
        self.env.players()
    }

    #[getter]
    fn episodes(&self) -> usize {
        self.env.episodes()
    }

    #[getter]
    fn stack_bb(&self) -> u32 {
        self.stack_bb
    }

    #[getter]
    fn big_blind(&self) -> u32 {
        abr6::env::BIG_BLIND as u32
    }

    /// The starting stack in chips: what a reward is divided by for training.
    #[getter]
    fn scale(&self) -> f64 {
        self.env.starting_stack() as f64
    }

    #[getter]
    fn tensor_len(&self) -> usize {
        abr6::TENSOR_LEN
    }

    #[getter]
    fn feature_version(&self) -> &'static str {
        abr6::FEATURES
    }

    #[getter]
    fn grid(&self) -> String {
        self.env.grid().name.clone()
    }

    /// The columns: the policy's outputs.
    #[getter]
    fn num_columns(&self) -> usize {
        self.env.grid().columns()
    }

    fn column_names(&self) -> Vec<String> {
        self.env.grid().column_names()
    }

    /// Games waiting for the learner.
    #[getter]
    fn num_waiting(&self) -> usize {
        self.env.num_waiting()
    }

    /// The target's actions that were not legal so far (0 for a sound strategy).
    #[getter]
    fn illegal_target(&self) -> u64 {
        self.env.illegal_target()
    }

    /// Starts one hand in every game; returns the hands that ended before the learner acted:
    /// a list of (game index, the learner's payoff in chips).
    fn reset(&mut self) -> Vec<(u32, f64)> {
        self.env
            .reset()
            .into_iter()
            .map(|e| (e.game as u32, e.payoff))
            .collect()
    }

    /// For the waiting games, in order: (game indices, tensors as float32 bytes, legal
    /// masks as uint8 bytes).
    fn observe<'py>(
        &self,
        py: Python<'py>,
    ) -> (Vec<u32>, Bound<'py, PyBytes>, Bound<'py, PyBytes>) {
        let (mut games, mut tensors, mut masks) = (Vec::new(), Vec::new(), Vec::new());
        self.env.observe(&mut games, &mut tensors, &mut masks);
        (
            games,
            PyBytes::new(py, &f32_bytes(&tensors)),
            PyBytes::new(py, &masks),
        )
    }

    /// The waiting games' columns as actions, in order: a list of lists, each column's action
    /// ("fold", "check", "call", "raise N") or None where masked.
    fn options(&self) -> Vec<Vec<Option<String>>> {
        self.env
            .options()
            .map(|(_, opts)| {
                opts.iter()
                    .map(|o| {
                        o.map(|a| match a {
                            nlhe::Action::Fold => "fold".to_string(),
                            nlhe::Action::Check => "check".to_string(),
                            nlhe::Action::Call => "call".to_string(),
                            nlhe::Action::RaiseTo(x) => format!("raise {x}"),
                        })
                    })
                    .collect()
            })
            .collect()
    }

    /// One column for each waiting game, in order. Returns the hands that ended: a list of
    /// (game index, the learner's payoff in chips).
    fn step(&mut self, actions: Vec<u32>) -> PyResult<Vec<(u32, f64)>> {
        let ended = self.env.step(&actions).map_err(err)?;
        Ok(ended
            .into_iter()
            .map(|e| (e.game as u32, e.payoff))
            .collect())
    }

    /// The generator's state (four 64-bit words) and the resets so far.
    fn rng_state(&self) -> (Vec<u64>, u64) {
        let (s, r) = self.env.rng_state();
        (s.to_vec(), r)
    }

    fn set_rng_state(&mut self, state: Vec<u64>, resets: u64) -> PyResult<()> {
        let s: [u64; 4] = state
            .try_into()
            .map_err(|_| err("the state is four 64-bit words"))?;
        self.env.set_rng_state(s, resets).map_err(err)
    }
}

/// The probabilities the policy file at `path` gives each column (float64 bytes, a row a
/// decision) for decisions given as float32 tensors and uint8 masks (`TableEnv.observe`'s
/// bytes): the engine's own forward pass, the one the `abr6` program's evaluation plays.
#[pyfunction]
pub fn abr6_policy_probs<'py>(
    py: Python<'py>,
    path: &str,
    tensors: &[u8],
    masks: &[u8],
) -> PyResult<Bound<'py, PyBytes>> {
    let mlp = Arc::new(abr6::Mlp::load(Path::new(path)).map_err(err)?);
    let (dim, width) = (mlp.inputs(), mlp.outputs());
    if tensors.len() % (4 * dim) != 0 || masks.len() % width != 0 {
        return Err(err("tensors or masks of the wrong length"));
    }
    let n = tensors.len() / (4 * dim);
    if masks.len() / width != n {
        return Err(err("tensors and masks disagree on the decisions"));
    }
    let x: Vec<f32> = tensors
        .chunks_exact(4)
        .map(|c| f32::from_le_bytes([c[0], c[1], c[2], c[3]]))
        .collect();
    let mut out = Vec::with_capacity(n * width * 8);
    for k in 0..n {
        let legal: Vec<bool> = masks[k * width..(k + 1) * width]
            .iter()
            .map(|&m| m == 1)
            .collect();
        for p in mlp.probs(&x[k * dim..(k + 1) * dim], &legal) {
            out.extend_from_slice(&p.to_le_bytes());
        }
    }
    Ok(PyBytes::new(py, &out))
}
