//! The toy games for N0's reinforcement learning (`toygames::rl`, docs/research/runs/n0/
//! PREREG.md): `ToyGame` lists every information set and scores a policy table exactly;
//! `ToyEnv` plays a batch of games in lockstep. Arrays cross as little-endian bytes
//! (`numpy.frombuffer`): tensors as float32, masks and players as uint8.

use pyo3::exceptions::PyValueError;
use pyo3::prelude::*;
use pyo3::types::{PyBytes, PyDict};

use toygames::rl::{
    info_sets, policy_from_columns, reach_values, score, Ended, InfoSetRow, InfoTensor, VecEnv,
};
use toygames::{Kuhn, Leduc};

#[derive(Clone, Copy, Debug)]
enum Kind {
    Kuhn(Kuhn),
    Leduc(Leduc),
}

fn kind(game: &str, players: usize) -> PyResult<Kind> {
    match (game, players) {
        ("kuhn", 2..=8) => Ok(Kind::Kuhn(Kuhn::new(players))),
        ("leduc", 2 | 3) => Ok(Kind::Leduc(Leduc::new(players))),
        _ => Err(PyValueError::new_err(format!(
            "no toy game {game:?} for {players} players (kuhn: 2 to 8, leduc: 2 or 3)"
        ))),
    }
}

macro_rules! with_game {
    ($kind:expr, $g:ident => $body:expr) => {
        match $kind {
            Kind::Kuhn($g) => $body,
            Kind::Leduc($g) => $body,
        }
    };
}

fn f32_bytes(v: &[f32]) -> Vec<u8> {
    v.iter().flat_map(|x| x.to_le_bytes()).collect()
}

fn f64_bytes(v: &[f64]) -> Vec<u8> {
    v.iter().flat_map(|x| x.to_le_bytes()).collect()
}

/// A toy game (Kuhn for 2 to 8 players, Leduc for 2 or 3), its information sets and the
/// exact score of a policy over them.
#[pyclass(module = "pokerscribe_engine", frozen)]
pub struct ToyGame {
    kind: Kind,
    name: String,
    players: usize,
    rows: Vec<InfoSetRow>,
}

#[pymethods]
impl ToyGame {
    #[new]
    fn new(game: &str, players: usize) -> PyResult<Self> {
        let kind = kind(game, players)?;
        let rows = with_game!(kind, g => info_sets(&g));
        Ok(ToyGame {
            kind,
            name: game.to_string(),
            players,
            rows,
        })
    }

    #[getter]
    fn name(&self) -> &str {
        &self.name
    }

    #[getter]
    fn num_players(&self) -> usize {
        self.players
    }

    #[getter]
    fn tensor_len(&self) -> usize {
        with_game!(self.kind, g => g.tensor_len())
    }

    #[getter]
    fn num_actions(&self) -> usize {
        with_game!(self.kind, g => g.num_actions())
    }

    /// The most a player can win or lose in one game, in chips.
    #[getter]
    fn max_payoff(&self) -> f64 {
        with_game!(self.kind, g => g.max_payoff())
    }

    #[getter]
    fn num_info_sets(&self) -> usize {
        self.rows.len()
    }

    /// Every information set in key order: (keys, players as uint8 bytes, tensors as float32
    /// bytes, legal masks as uint8 bytes, one row of num_actions a set).
    fn info_sets<'py>(
        &self,
        py: Python<'py>,
    ) -> (
        Vec<u64>,
        Bound<'py, PyBytes>,
        Bound<'py, PyBytes>,
        Bound<'py, PyBytes>,
    ) {
        let width = self.num_actions();
        let keys = self.rows.iter().map(|r| r.key).collect();
        let players: Vec<u8> = self.rows.iter().map(|r| r.player as u8).collect();
        let mut tensors = Vec::with_capacity(self.rows.len() * self.tensor_len());
        let mut masks = vec![0u8; self.rows.len() * width];
        for (i, r) in self.rows.iter().enumerate() {
            tensors.extend_from_slice(&r.tensor);
            for &a in &r.legal {
                masks[i * width + a as usize] = 1;
            }
        }
        (
            keys,
            PyBytes::new(py, &players),
            PyBytes::new(py, &f32_bytes(&tensors)),
            PyBytes::new(py, &masks),
        )
    }

    /// The exact score of the policy that plays, at the i-th information set of
    /// `info_sets()`, the float32 probabilities probs[i * num_actions:(i + 1) *
    /// num_actions] (illegal columns ignored, legal ones renormalised). A dict:
    /// exploitability (NashConv / players), nash_conv, gains and values (per player).
    fn score<'py>(&self, py: Python<'py>, probs: &[u8]) -> PyResult<Bound<'py, PyDict>> {
        if probs.len() % 4 != 0 {
            return Err(PyValueError::new_err("probs: float32 bytes"));
        }
        let probs: Vec<f32> = probs
            .chunks_exact(4)
            .map(|c| f32::from_le_bytes([c[0], c[1], c[2], c[3]]))
            .collect();
        let policy = policy_from_columns(&self.rows, self.num_actions(), &probs)
            .map_err(PyValueError::new_err)?;
        let s = with_game!(self.kind, g => score(&g, &policy));
        let d = PyDict::new(py);
        d.set_item("exploitability", s.exploitability)?;
        d.set_item("nash_conv", s.nash_conv)?;
        d.set_item("gains", s.gains)?;
        d.set_item("values", s.values)?;
        Ok(d)
    }

    /// One exact walk of the tree under the policy given as float64 bytes, a row of
    /// num_actions a set in the order of `info_sets()` (illegal columns ignored, legal ones
    /// renormalised): (own reach, counterfactual reach, counterfactual action values), each
    /// as float64 bytes, the values num_actions a row (`toygames::rl::reach_values`).
    fn walk<'py>(
        &self,
        py: Python<'py>,
        probs: &[u8],
    ) -> PyResult<(
        Bound<'py, PyBytes>,
        Bound<'py, PyBytes>,
        Bound<'py, PyBytes>,
    )> {
        if probs.len() % 8 != 0 {
            return Err(PyValueError::new_err("probs: float64 bytes"));
        }
        let probs: Vec<f64> = probs
            .chunks_exact(8)
            .map(|c| f64::from_le_bytes(c.try_into().expect("8 bytes")))
            .collect();
        let width = self.num_actions();
        let rv = with_game!(self.kind, g => reach_values(&g, &self.rows, width, &probs))
            .map_err(PyValueError::new_err)?;
        Ok((
            PyBytes::new(py, &f64_bytes(&rv.own_reach)),
            PyBytes::new(py, &f64_bytes(&rv.cf_reach)),
            PyBytes::new(py, &f64_bytes(&rv.cf_values)),
        ))
    }

    /// The average policy of plain external-sampling MCCFR (`cfr::Mccfr`, one thread, no
    /// linear weighting or pruning: the "ES-MCCFR" rows of the cfr README and N0's tabular
    /// reference) after `iterations` from `seed`, as float64 bytes in the order of
    /// `info_sets()`, num_actions a row, illegal columns 0. A set the solver never indexed is
    /// uniform (`cfr::TabularPolicy`'s rule). ABR6's Leduc check reads it as one of its
    /// fixed strategies (docs/research/runs/s0/abr6/PREREG.md).
    fn es_mccfr<'py>(
        &self,
        py: Python<'py>,
        iterations: u64,
        seed: u64,
    ) -> PyResult<Bound<'py, PyBytes>> {
        use cfr::{Mccfr, MccfrConfig, Policy, Sampling, Solver};
        let width = self.num_actions();
        let policy = with_game!(self.kind, g => {
            let mut es = Mccfr::new(g, MccfrConfig::new(Sampling::External, seed));
            es.run(iterations);
            es.average_policy()
        });
        let mut out = vec![0.0f64; self.rows.len() * width];
        let mut p = Vec::new();
        for (i, r) in self.rows.iter().enumerate() {
            p.clear();
            p.resize(r.legal.len(), 0.0);
            policy.action_probs(r.key, &mut p);
            for (&a, &x) in r.legal.iter().zip(&p) {
                out[i * width + a as usize] = x;
            }
        }
        Ok(PyBytes::new(py, &f64_bytes(&out)))
    }

    fn __repr__(&self) -> String {
        format!(
            "ToyGame({:?}, {}): {} information sets",
            self.name,
            self.players,
            self.rows.len()
        )
    }
}

trait DynEnv: Send + Sync {
    fn reset(&mut self);
    fn num_waiting(&self) -> usize;
    fn observe(&mut self, players: &mut Vec<u8>, tensors: &mut Vec<f32>, masks: &mut Vec<u8>);
    fn keys(&self) -> Vec<u64>;
    fn waiting(&self) -> Vec<u32>;
    fn step(&mut self, actions: &[u32]) -> Result<Vec<Ended>, String>;
    fn rng_state(&self) -> [u64; 4];
    fn set_rng_state(&mut self, state: [u64; 4]);
}

impl<G> DynEnv for VecEnv<G>
where
    G: InfoTensor + Send + Sync,
    G::State: Send + Sync,
{
    fn reset(&mut self) {
        VecEnv::reset(self)
    }
    fn num_waiting(&self) -> usize {
        self.waiting().len()
    }
    fn observe(&mut self, players: &mut Vec<u8>, tensors: &mut Vec<f32>, masks: &mut Vec<u8>) {
        VecEnv::observe(self, players, tensors, masks)
    }
    fn keys(&self) -> Vec<u64> {
        VecEnv::keys(self)
    }
    fn waiting(&self) -> Vec<u32> {
        VecEnv::waiting(self).to_vec()
    }
    fn step(&mut self, actions: &[u32]) -> Result<Vec<Ended>, String> {
        VecEnv::step(self, actions)
    }
    fn rng_state(&self) -> [u64; 4] {
        VecEnv::rng_state(self)
    }
    fn set_rng_state(&mut self, state: [u64; 4]) {
        VecEnv::set_rng_state(self, state)
    }
}

/// A batch of toy games played in lockstep, one episode each between resets; chance is
/// dealt by the environment's own generator (seeded). reset(), then observe() and step()
/// until num_waiting is 0.
#[pyclass(module = "pokerscribe_engine")]
pub struct ToyEnv {
    env: Box<dyn DynEnv>,
    kind: Kind,
    num_envs: usize,
}

#[pymethods]
impl ToyEnv {
    #[new]
    fn new(game: &str, players: usize, num_envs: usize, seed: u64) -> PyResult<Self> {
        let kind = kind(game, players)?;
        if num_envs == 0 {
            return Err(PyValueError::new_err("num_envs: at least 1"));
        }
        let env: Box<dyn DynEnv> = match kind {
            Kind::Kuhn(g) => Box::new(VecEnv::new(g, num_envs, seed)),
            Kind::Leduc(g) => Box::new(VecEnv::new(g, num_envs, seed)),
        };
        Ok(ToyEnv {
            env,
            kind,
            num_envs,
        })
    }

    #[getter]
    fn num_envs(&self) -> usize {
        self.num_envs
    }

    #[getter]
    fn num_players(&self) -> usize {
        with_game!(self.kind, g => cfr::Game::num_players(&g))
    }

    #[getter]
    fn tensor_len(&self) -> usize {
        with_game!(self.kind, g => g.tensor_len())
    }

    #[getter]
    fn num_actions(&self) -> usize {
        with_game!(self.kind, g => g.num_actions())
    }

    /// Games waiting for an action.
    #[getter]
    fn num_waiting(&self) -> usize {
        self.env.num_waiting()
    }

    /// Starts one new episode in every game.
    fn reset(&mut self) {
        self.env.reset()
    }

    /// For the waiting games, in order: (players as uint8 bytes, tensors as float32 bytes,
    /// legal masks as uint8 bytes).
    fn observe<'py>(
        &mut self,
        py: Python<'py>,
    ) -> (
        Bound<'py, PyBytes>,
        Bound<'py, PyBytes>,
        Bound<'py, PyBytes>,
    ) {
        let (mut players, mut tensors, mut masks) = (Vec::new(), Vec::new(), Vec::new());
        self.env.observe(&mut players, &mut tensors, &mut masks);
        (
            PyBytes::new(py, &players),
            PyBytes::new(py, &f32_bytes(&tensors)),
            PyBytes::new(py, &masks),
        )
    }

    /// The waiting games' information set keys, in order.
    fn keys(&self) -> Vec<u64> {
        self.env.keys()
    }

    /// The waiting games' indices, in order.
    fn waiting(&self) -> Vec<u32> {
        self.env.waiting()
    }

    /// One action (its column) for each waiting game, in order. Returns the games that
    /// ended: a list of (game index, every player's payoff).
    fn step(&mut self, actions: Vec<u32>) -> PyResult<Vec<(u32, Vec<f64>)>> {
        let ended = self.env.step(&actions).map_err(PyValueError::new_err)?;
        Ok(ended.into_iter().map(|e| (e.env, e.payoffs)).collect())
    }

    /// The generator's state (four 64-bit words), to save with a checkpoint.
    fn rng_state(&self) -> Vec<u64> {
        self.env.rng_state().to_vec()
    }

    fn set_rng_state(&mut self, state: Vec<u64>) -> PyResult<()> {
        let s: [u64; 4] = state
            .try_into()
            .map_err(|_| PyValueError::new_err("the state is four 64-bit words"))?;
        if s == [0; 4] {
            return Err(PyValueError::new_err("an all-zero state is not one"));
        }
        self.env.set_rng_state(s);
        Ok(())
    }
}
