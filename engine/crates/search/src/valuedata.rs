//! Phase 9's data job (`docs/research/runs/phase9/README.md`, sections 2 and 9): the
//! examples the value networks learn from, in a folder, under the `tools/cloud` trainer
//! contract (`search --config F --checkpoint-dir D [--resume]` with a config that has a
//! `valuedata` key) or from the command line (`search valuedata --config F --work D`).
//!
//! **An example** is a public belief state (PBS, [`Pbs`]) at the end of a flop's betting,
//! a turn card, and the counterfactual values (`crate::netleaf`'s definition) of both
//! players' combos at the root of the turn that follows, solved by `subgame` in the tree
//! the search builds for a turn (the blueprint's turn menu, the agent's river menu).
//!
//! The steps, each skipping what is already in the folder:
//!
//! 1. **leaf**: S's turn leaf tables, built in parts as the plan job builds them
//!    (`crate::plan_job`, `*.leafpart`).
//! 2. **harvest**: S (the searcher, both players choosing at the leaves) against the
//!    blueprint, each harvest run in chunks of deals: chunk `k` (from 0) of the run with seed
//!    `s` plays on seed `1000 s + k` and keeps its flop solves' leaves (`crate::harvest`;
//!    the sink's seed is the chunk's). S's flop is solved on one thread, so the sums are
//!    added in one order and a chunk is the same on any machine with any number of
//!    threads. Its deals are played one a block ([`HARVEST_BLOCK`]), so every thread works.
//!    Files `harvest-SET-SEED-KKK.pbs` and `.json` (the match).
//! 3. **pbs**: each set's harvested states (`pool-SET.pbs`, sorted by key, one of each),
//!    the ones solved (the first `select.SET` of them by a hash of the key, so the choice
//!    needs no seed of its own), and the random ones ([`random_pbs`]: DeepStack's
//!    recursive ranges over a hand-strength order of a random flop, the table and betting
//!    of a harvested state of the same set). The list solved is the test set, then the
//!    training set, harvested and random states taking turns in each; a state's `index`
//!    is its place in it (`pbs-test.pbs`, `pbs-train.pbs`, `pbs.json`). Random runs with
//!    `solve: false` (F's label states) go to `random-SET-SEED-KKK.pbs` in chunks.
//! 4. **tables**: for each harvested test state with an abstract turn start, the leaf
//!    tables' counterfactual values in every lane, read with card removal as the flop
//!    solve reads them (`tables-test.tab`, for O1).
//! 5. **solve**: the examples in shards of `solve.shard` (`shard-NNNNN.vex`, and
//!    `shard-NNNNN.json` with its times): each state's turn card ([`turn_card`]), the turn
//!    solved on one thread to `solve.target` or `solve.iterations` ([`solve_example`]), a
//!    shard's states solved in parallel and written in index order, so a shard is the same
//!    on any number of threads. With `solve.best_response` (on unless set off) the combos
//!    left out of a solve (pruned, or not in the range) that share no card with the board
//!    get their best-response values against the other player's solved strategy, marked
//!    as such ([`Example::best`]).
//! 6. **noise**: the first `noise.count` test examples solved again, same turn card, to
//!    `noise.target` (`noise-NNNNN.vex`), for the label noise.
//! 7. `manifest.json`: every file's checksum and the counts. The job is done.
//!
//! A stop (SIGTERM) gives up the unit being run (a leaf part, a harvest chunk, a shard) and
//! the job returns within a quarter of a second; the next start does that unit again from
//! its start. Nothing finished is done again: a finished file is read and kept. The
//! checkpoint (`valuedata.ckpt`) holds the job's fingerprint (its config and the strategy
//! file's hash): another config is refused on `--resume`.
//!
//! The job's searches and matches are played without a rake or an ante, so a blueprint
//! trained with either is refused before anything is written (Phase 10,
//! [`crate::runs::check_plain_table`]).
//!
//! The config is JSON (`noise`, `random` and `tables` may be left out):
//!
//! ```json
//! {"valuedata": 1,
//!  "strategy": "/opt/pscloud/bundle/files/strategy-512000000.bps",
//!  "tables": "/opt/pscloud/bundle/files/k200",
//!  "leaf": {"deals": 16000000, "seed": 7, "lanes": 16, "part_nodes": 256},
//!  "agent": {"leaf_choice": "both", "play": "average", "flop_iterations": 400,
//!            "turn_iterations": 300, "river_iterations": 1000, "prune": 0.001},
//!  "harvest": [{"set": "train", "seed": 5211, "deals": 2000, "chunk": 250},
//!              {"set": "test", "seed": 5214, "deals": 1000, "chunk": 250}],
//!  "random": [{"set": "train", "seed": 5201, "count": 20000},
//!             {"set": "test", "seed": 5202, "count": 1000}],
//!  "select": {"train": 20000, "test": 1000},
//!  "solve": {"target": 0.005, "iterations": 1000, "prune": 0.001, "shard": 64,
//!            "best_response": true},
//!  "noise": {"count": 100, "target": 0.001, "iterations": 4000}}
//! ```
//!
//! **Files** are fixed-size records with a checksum (`crate::harvest::write_blob`): states
//! ([`Pbs`], `PSPBS01`), examples ([`Example`], `PSVEX02`), table values ([`TableValues`],
//! `PSTAB01`). `search netdata` (`crate::netdata`) turns them into the arrays
//! `tools/valuenet` trains on.

use std::fs;
use std::path::{Path, PathBuf};
use std::sync::Arc;

use abstract_game::{Bucketer, Menus};
use arena::MatchReport;
use blueprint::play::Blueprint;
use eval::Hand;
use lbr::{PublicState, Strategy};
use nlhe::Card;
use rayon::prelude::*;
use serde::{Deserialize, Serialize};
use serde_json::{json, Value};

use crate::cards::{blocked, card_mask, combo_cards, eval_card, mix, NUM_COMBOS};
use crate::harvest::{
    self, read_blob, write_blob, HarvestSink, Pbs, NO_SEARCHER, SET_TEST, SET_TRAIN,
    SOURCE_HARVESTED, SOURCE_RANDOM,
};
use crate::leaf::{self, fnv, LeafTables, FNV_START};
use crate::leaf_job::{self, JobConfig, JobEnd};
use crate::netleaf::counterfactual_values;
use crate::plan_job::{read_json, table_is_built, unit, write_json, AgentPlan, LeafPlan};
use crate::real::rebuild_actions;
use crate::runs::{head_to_head_in_blocks, Side};
use crate::solve::{
    check_lanes, check_storage, leaf_table_key, live_combos, solve_street_values_with, Inputs,
    LeafBlueprint, Settings,
};
use crate::SearchAgent;

/// The job's checkpoint (it matches `tools/cloud`'s `*.ckpt`).
pub const CHECKPOINT: &str = "valuedata.ckpt";
/// The leaf job's record of its parts, inside the job's folder (not a checkpoint).
pub const LEAF_STATE: &str = "leaf.state";

/// Bytes of a mask over the 1,326 combos (bit `h % 8` of byte `h / 8`).
pub const MASK_BYTES: usize = NUM_COMBOS.div_ceil(8);
/// Bytes of one example.
pub const EXAMPLE_BYTES: usize = 4 + 4 + 4 + 4 + 4 * MASK_BYTES + 4 * 2 * NUM_COMBOS;
/// Bytes of one table value record.
pub const TABLE_BYTES: usize = 4 + 4 + 4 * 2 * NUM_COMBOS;

/// Examples' files (format 2: with [`Example::best`]).
pub const EXAMPLE_MAGIC: &[u8; 8] = b"PSVEX02\n";
const TABLE_MAGIC: &[u8; 8] = b"PSTAB01\n";

#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum Set {
    Train,
    Test,
}

impl Set {
    pub fn code(self) -> u8 {
        match self {
            Set::Train => SET_TRAIN,
            Set::Test => SET_TEST,
        }
    }
    pub fn name(self) -> &'static str {
        match self {
            Set::Train => "train",
            Set::Test => "test",
        }
    }
}

const SETS: [Set; 2] = [Set::Test, Set::Train];

#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct DataConfig {
    /// The config's format (1); the key is what tells this job from the trainer's others.
    pub valuedata: u32,
    pub strategy: PathBuf,
    /// The bucket tables (default: the folder the strategy file names).
    #[serde(default)]
    pub tables: Option<PathBuf>,
    /// S's turn leaf tables.
    pub leaf: LeafPlan,
    /// S, whose flop solves are harvested.
    pub agent: AgentPlan,
    pub harvest: Vec<HarvestRun>,
    #[serde(default)]
    pub random: Vec<RandomRun>,
    /// How many harvested states of each set are solved.
    pub select: Select,
    pub solve: SolvePlan,
    #[serde(default)]
    pub noise: Option<NoisePlan>,
}

/// S against the blueprint for `deals` deals, in chunks of `chunk`.
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct HarvestRun {
    pub set: Set,
    pub seed: u64,
    pub deals: u64,
    pub chunk: u64,
}

/// `count` random states; solved (in the list) or, with `solve: false`, only written, in
/// chunks of `chunk`.
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct RandomRun {
    pub set: Set,
    pub seed: u64,
    pub count: u64,
    #[serde(default = "yes")]
    pub solve: bool,
    #[serde(default = "random_chunk")]
    pub chunk: u64,
}

fn yes() -> bool {
    true
}

fn random_chunk() -> u64 {
    10_000
}

#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Select {
    pub train: u64,
    pub test: u64,
}

/// The turn solves: to `target` (a share of the pot) or `iterations`, combos under `prune`
/// of the largest weight at the end of the flop left out; `shard` examples a file. With
/// `best_response` (on unless set off), the combos left out of a solve that share no card
/// with the board are labelled too, with their best-response values against the other
/// player's solved strategy ([`Example::best`]; README, section 2, amendment of
/// 30 Nov 2026).
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct SolvePlan {
    pub target: f64,
    pub iterations: u32,
    pub prune: f64,
    pub shard: u64,
    #[serde(default = "on")]
    pub best_response: bool,
}

fn on() -> bool {
    true
}

#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct NoisePlan {
    pub count: u64,
    pub target: f64,
    pub iterations: u32,
}

impl DataConfig {
    /// The config read from JSON, checked.
    pub fn from_json(text: &str) -> Result<DataConfig, String> {
        let c: DataConfig = serde_json::from_str(text).map_err(|e| e.to_string())?;
        c.check()?;
        Ok(c)
    }

    pub fn check(&self) -> Result<(), String> {
        if self.valuedata != 1 {
            return Err(format!("valuedata: format 1, not {}", self.valuedata));
        }
        if self.leaf.lanes != leaf::MODICUM_LANES && self.leaf.lanes != leaf::BOTH_LANES {
            return Err(format!(
                "leaf.lanes: {} or {}",
                leaf::MODICUM_LANES,
                leaf::BOTH_LANES
            ));
        }
        if self.leaf.deals == 0 || self.leaf.part_nodes == 0 {
            return Err("leaf.deals and leaf.part_nodes: above 0".into());
        }
        let s = self.agent.settings().map_err(|e| format!("agent: {e}"))?;
        check_lanes(self.leaf.lanes, s.leaf_choice).map_err(|e| format!("agent: {e}"))?;
        let mut seeds = Vec::new();
        for h in &self.harvest {
            if h.deals == 0 || h.chunk == 0 || h.deals.div_ceil(h.chunk) > 1000 {
                return Err("harvest: deals and chunk above 0, at most 1,000 chunks".into());
            }
            seeds.push(h.seed);
        }
        for r in &self.random {
            if r.chunk == 0 {
                return Err("random: chunk above 0".into());
            }
            seeds.push(r.seed);
        }
        if seeds.iter().any(|&s| s > u32::MAX as u64 / 1000) {
            return Err("harvest and random seeds: at most 4,294,967".into());
        }
        let mut sorted = seeds.clone();
        sorted.sort_unstable();
        sorted.dedup();
        if sorted.len() != seeds.len() {
            return Err("every harvest and random run has its own seed".into());
        }
        for set in SETS {
            let wanted = self.selected(set) > 0
                || self.random.iter().any(|r| r.set == set && r.count > 0);
            if wanted && !self.harvest.iter().any(|h| h.set == set) {
                return Err(format!(
                    "the {} set needs a harvest run (random states take a harvested state's pot)",
                    set.name()
                ));
            }
        }
        let v = &self.solve;
        if !(v.target > 0.0) || v.iterations == 0 || v.shard == 0 || !(0.0..1.0).contains(&v.prune) {
            return Err("solve: target and iterations above 0, a shard, prune from 0 to 1".into());
        }
        if let Some(n) = &self.noise {
            if !(n.target > 0.0) || n.iterations == 0 {
                return Err("noise: target and iterations above 0".into());
            }
        }
        Ok(())
    }

    fn selected(&self, set: Set) -> u64 {
        match set {
            Set::Train => self.select.train,
            Set::Test => self.select.test,
        }
    }

    fn leaf_job(&self) -> JobConfig {
        JobConfig {
            strategy: self.strategy.clone(),
            tables: self.tables.clone(),
            deals: self.leaf.deals,
            seed: self.leaf.seed,
            lanes: self.leaf.lanes,
            part_nodes: self.leaf.part_nodes,
            out: None,
            start: Default::default(),
            rake: Default::default(),
            cells: None,
        }
    }

    /// S as it harvests: its flop solved on one thread.
    pub fn harvester(&self) -> Result<Settings, String> {
        Ok(Settings {
            flop_parallel: false,
            ..self.agent.settings()?
        })
    }

    /// The settings of the turn solves (the agent's river menu, one thread, no pruning:
    /// the states are pruned at the end of the flop, [`pruned_ranges`]).
    pub fn label_settings(&self, target: f64, iterations: u32) -> Result<Settings, String> {
        let s = self.agent.settings()?;
        Ok(Settings {
            turn_target: target,
            turn_iterations: iterations,
            turn_threads: 1,
            prune: 0.0,
            ..s
        })
    }
}

/// One example: a state's turn card and both players' counterfactual values at the root
/// of the turn: for the combos in the solve (`mask`), and with [`SolvePlan::best_response`]
/// for the combos left out of it that share no card with the board (`best`), the value of
/// each one's best response against the other player's solved strategy; 0 elsewhere.
#[derive(Clone, Debug, PartialEq)]
pub struct Example {
    pub index: u32,
    pub set: u8,
    pub source: u8,
    pub turn: Card,
    pub iterations: u32,
    /// The solve's exploitability, a share of the pot.
    pub exploitability: f32,
    pub mask: [Vec<u8>; 2],
    /// The combos whose value is a best response's (none in `mask`).
    pub best: [Vec<u8>; 2],
    pub values: [Vec<f32>; 2],
}

impl Example {
    /// The combo was in the solve: its value is the solved strategy's.
    pub fn has(&self, player: usize, combo: usize) -> bool {
        self.mask[player][combo / 8] & (1 << (combo % 8)) != 0
    }

    /// The combo was left out of the solve and its value is its best response's.
    pub fn has_best(&self, player: usize, combo: usize) -> bool {
        self.best[player][combo / 8] & (1 << (combo % 8)) != 0
    }

    /// The combo's label code: 1 solved ([`Example::has`]), 2 a best response's
    /// ([`Example::has_best`]), 0 none. The trainer's mask (`crate::netdata`).
    pub fn label(&self, player: usize, combo: usize) -> u8 {
        if self.has(player, combo) {
            1
        } else if self.has_best(player, combo) {
            2
        } else {
            0
        }
    }

    pub fn write(&self, out: &mut Vec<u8>) {
        out.extend_from_slice(&self.index.to_le_bytes());
        out.extend_from_slice(&[self.set, self.source, self.turn, 0]);
        out.extend_from_slice(&self.iterations.to_le_bytes());
        out.extend_from_slice(&self.exploitability.to_le_bytes());
        for m in self.mask.iter().chain(&self.best) {
            out.extend_from_slice(m);
        }
        for v in &self.values {
            for x in v {
                out.extend_from_slice(&x.to_le_bytes());
            }
        }
    }

    pub fn read(b: &[u8]) -> Example {
        assert_eq!(b.len(), EXAMPLE_BYTES);
        let u32_at = |i: usize| u32::from_le_bytes(b[i..i + 4].try_into().unwrap());
        let mut at = 16;
        let mut masks = [0, 1, 2, 3].map(|_| {
            let m = b[at..at + MASK_BYTES].to_vec();
            at += MASK_BYTES;
            m
        });
        let mask = [std::mem::take(&mut masks[0]), std::mem::take(&mut masks[1])];
        let best = [std::mem::take(&mut masks[2]), std::mem::take(&mut masks[3])];
        let values = [0, 1].map(|_| {
            let v: Vec<f32> = b[at..at + 4 * NUM_COMBOS]
                .chunks_exact(4)
                .map(|x| f32::from_le_bytes(x.try_into().unwrap()))
                .collect();
            at += 4 * NUM_COMBOS;
            v
        });
        Example {
            index: u32_at(0),
            set: b[4],
            source: b[5],
            turn: b[6],
            iterations: u32_at(8),
            exploitability: f32::from_le_bytes(b[12..16].try_into().unwrap()),
            mask,
            best,
            values,
        }
    }
}

pub fn write_examples(path: &Path, examples: &[Example]) -> std::io::Result<String> {
    let mut body = Vec::with_capacity(examples.len() * EXAMPLE_BYTES);
    for e in examples {
        e.write(&mut body);
    }
    write_blob(path, EXAMPLE_MAGIC, examples.len(), &body)
}

pub fn read_examples(path: &Path) -> Result<Vec<Example>, String> {
    let (body, _) = read_blob(path, EXAMPLE_MAGIC, EXAMPLE_BYTES)?;
    Ok(body.chunks_exact(EXAMPLE_BYTES).map(Example::read).collect())
}

/// The leaf tables' values at a harvested state, in one lane: both players' counterfactual
/// values (0 for combos not in the state's range).
#[derive(Clone, Debug, PartialEq)]
pub struct TableValues {
    pub index: u32,
    pub lane: u32,
    pub values: [Vec<f32>; 2],
}

pub fn write_table_values(path: &Path, rows: &[TableValues]) -> std::io::Result<String> {
    let mut body = Vec::with_capacity(rows.len() * TABLE_BYTES);
    for r in rows {
        body.extend_from_slice(&r.index.to_le_bytes());
        body.extend_from_slice(&r.lane.to_le_bytes());
        for v in &r.values {
            for x in v {
                body.extend_from_slice(&x.to_le_bytes());
            }
        }
    }
    write_blob(path, TABLE_MAGIC, rows.len(), &body)
}

pub fn read_table_values(path: &Path) -> Result<Vec<TableValues>, String> {
    let (body, _) = read_blob(path, TABLE_MAGIC, TABLE_BYTES)?;
    Ok(body
        .chunks_exact(TABLE_BYTES)
        .map(|b| {
            let f = |i: usize| -> Vec<f32> {
                b[i..i + 4 * NUM_COMBOS]
                    .chunks_exact(4)
                    .map(|x| f32::from_le_bytes(x.try_into().unwrap()))
                    .collect()
            };
            TableValues {
                index: u32::from_le_bytes(b[0..4].try_into().unwrap()),
                lane: u32::from_le_bytes(b[4..8].try_into().unwrap()),
                values: [f(8), f(8 + 4 * NUM_COMBOS)],
            }
        })
        .collect())
}

/// The cards not on the flop, in order.
fn cards_left(flop: &[Card]) -> Vec<Card> {
    let dead = card_mask(flop);
    (0..52).filter(|&c| dead & (1 << c) == 0).collect()
}

/// A state's turn card: uniform over the 49 cards not on its flop, from its run's seed and
/// its number.
pub fn turn_card(p: &Pbs) -> Card {
    let left = cards_left(&p.flop);
    left[(mix(mix(p.origin as u64) ^ p.index as u64) % left.len() as u64) as usize]
}

/// A state's ranges at the end of the flop with the combos under `prune` of each player's
/// largest weight taken out, before any turn card: the turn solves' combos are these less
/// the ones holding the turn card, whichever card it is, so the labels of a combo average
/// to its value at the end of the flop ([`flop_estimate`]).
pub fn pruned_ranges(p: &Pbs, prune: f64) -> [Vec<f64>; 2] {
    let dead = card_mask(&p.flop);
    [0, 1].map(|q| {
        let r = &p.ranges[q];
        let max = (0..NUM_COMBOS)
            .filter(|&c| !blocked(c, dead))
            .map(|c| r[c] as f64)
            .fold(0.0, f64::max);
        (0..NUM_COMBOS)
            .map(|c| {
                let x = r[c] as f64;
                if blocked(c, dead) || x <= 0.0 || x < prune * max {
                    0.0
                } else {
                    x
                }
            })
            .collect()
    })
}

/// The example of state `p`: its turn card, the turn solved ([`solve_example_on`]).
pub fn solve_example(
    menus: &Menus,
    settings: &Settings,
    p: &Pbs,
    prune: f64,
    best_response: bool,
) -> Result<Example, String> {
    solve_example_on(menus, settings, p, prune, turn_card(p), best_response)
}

/// The ranges at the root of example `p`'s turn with card `turn`: [`pruned_ranges`] with
/// `prune`, the combos holding the card left out. The state solved, and the one a turn
/// network is given (`crate::netdata`).
pub fn example_ranges(p: &Pbs, prune: f64, turn: Card) -> [Vec<f64>; 2] {
    let mut ranges = pruned_ranges(p, prune);
    let m = 1u64 << turn;
    for r in ranges.iter_mut() {
        for (h, x) in r.iter_mut().enumerate() {
            if blocked(h, m) {
                *x = 0.0;
            }
        }
    }
    ranges
}

/// State `p` after turn card `turn`: the turn solved from its start in the tree of `menus`
/// (the turn's) and `settings` (the river's menu, the target and iterations), each combo's
/// value at the root as a counterfactual value; with `best_response`, the combos left out
/// of the solve that share no card with the board too, each one's best response against
/// the other player's solved strategy (the counterfactual value a zero-reach hand has at
/// an equilibrium, as in safe re-solving: what the flop search asks for of the combos its
/// leaf's range doesn't reach). A range left empty by the card gives an example with no
/// combos and no iterations.
pub fn solve_example_on(
    menus: &Menus,
    settings: &Settings,
    p: &Pbs,
    prune: f64,
    turn: Card,
    best_response: bool,
) -> Result<Example, String> {
    let ranges = example_ranges(p, prune, turn);
    let board = [p.flop[0], p.flop[1], p.flop[2], turn];
    let start = p.state(&board);
    if start.street() != nlhe::Street::Turn {
        return Err(format!("state {}: not at the start of a turn", p.index));
    }
    let mut out = Example {
        index: p.index,
        set: p.set,
        source: p.source,
        turn,
        iterations: 0,
        exploitability: 0.0,
        mask: [vec![0; MASK_BYTES], vec![0; MASK_BYTES]],
        best: [vec![0; MASK_BYTES], vec![0; MASK_BYTES]],
        values: [vec![0.0; NUM_COMBOS], vec![0.0; NUM_COMBOS]],
    };
    if ranges.iter().any(|r| r.iter().all(|&x| x == 0.0)) {
        return Ok(out);
    }
    let inputs = Inputs {
        start: &start,
        board: &board,
        weights: [&ranges[0], &ranges[1]],
        extras: Vec::new(),
        frozen: Vec::new(),
        searcher: 0,
    };
    let settings = Settings {
        prune: 0.0,
        ..settings.clone()
    };
    let solved = solve_street_values_with(menus, &settings, &inputs, best_response).map_err(|e| e.0)?;
    let rv = solved.root_values.as_ref().expect("values at the root");
    let mask = card_mask(&board);
    let pot = start.pot() as f64;
    for q in 0..2 {
        let (opp, w) = live_combos(&ranges[1 - q], mask, 0.0);
        debug_assert_eq!(opp, solved.combos[1 - q]);
        let cv = counterfactual_values(&rv[q], &solved.combos[q], &opp, &w, pot);
        for (&h, &x) in solved.combos[q].iter().zip(&cv) {
            out.values[q][h] = x as f32;
            out.mask[q][h / 8] |= 1 << (h % 8);
        }
        if let Some(best) = &solved.best_response {
            let left: Vec<usize> = (0..NUM_COMBOS)
                .filter(|&h| !blocked(h, mask) && solved.position(q, h).is_none())
                .collect();
            let v: Vec<f64> = left.iter().map(|&h| best[q][h]).collect();
            let cv = counterfactual_values(&v, &left, &opp, &w, pot);
            for (&h, &x) in left.iter().zip(&cv) {
                out.values[q][h] = x as f32;
                out.best[q][h / 8] |= 1 << (h % 8);
            }
        }
    }
    out.iterations = solved.iterations;
    out.exploitability = solved.exploitability as f32;
    Ok(out)
}

/// One example's unbiased estimate of each combo's counterfactual value at the end of the
/// flop (before the turn card): `(47/45) (R_c / R) cv_c(h)` for each combo `h` with a label,
/// `R` the other player's range at the end of the flop ([`pruned_ranges`]) and `R_c` that
/// range without the combos holding the turn card `c`; 0 for combos without one. Given that
/// `h` doesn't hold it, the card is uniform over the 47 others, each meeting `h` and a combo
/// of the other range that shares no card with it on 45 of them, so the mean over cards is
/// the value (`crate::netleaf::average_over_next_card`'s sum).
pub fn flop_estimate(p: &Pbs, prune: f64, e: &Example) -> [Vec<f64>; 2] {
    let ranges = pruned_ranges(p, prune);
    let m = 1u64 << e.turn;
    let mut out = [vec![0.0; NUM_COMBOS], vec![0.0; NUM_COMBOS]];
    for (q, o) in out.iter_mut().enumerate() {
        let opp = &ranges[1 - q];
        let total: f64 = opp.iter().sum();
        let without: f64 = (0..NUM_COMBOS)
            .filter(|&h| !blocked(h, m))
            .map(|h| opp[h])
            .sum();
        if total <= 0.0 {
            continue;
        }
        let scale = 47.0 / 45.0 * without / total;
        for (h, x) in o.iter_mut().enumerate() {
            if e.has(q, h) {
                *x = scale * e.values[q][h] as f64;
            }
        }
    }
    out
}

/// The combos not on `flop`, weakest first: by how many of the other combos each beats
/// (twice, and ties once) over every turn and river, the combos holding either card left
/// out of each runout's count (every combo is in C(47, 2) = 1,081 of them). Ties by index.
/// Integer counts, so the order is the same on any number of threads.
pub fn strength_order(flop: &[Card]) -> Vec<usize> {
    let dead = card_mask(flop);
    let live: Vec<usize> = (0..NUM_COMBOS).filter(|&c| !blocked(c, dead)).collect();
    let left = cards_left(flop);
    let mut runouts = Vec::with_capacity(left.len() * (left.len() - 1) / 2);
    for (i, &a) in left.iter().enumerate() {
        for &b in &left[i + 1..] {
            runouts.push((a, b));
        }
    }
    let board = Hand::from_cards(&flop.iter().map(|&c| eval_card(c)).collect::<Vec<_>>());
    let cards: Vec<[Card; 2]> = live.iter().map(|&c| combo_cards(c)).collect();
    let score = runouts
        .par_chunks(64)
        .map(|part| {
            let mut acc = vec![0u64; live.len()];
            let mut ranked: Vec<(u16, u32)> = Vec::with_capacity(live.len());
            for &(t, r) in part {
                let full = board.add(eval_card(t)).add(eval_card(r));
                let mask = (1u64 << t) | (1u64 << r);
                ranked.clear();
                for (k, &[a, b]) in cards.iter().enumerate() {
                    if (1u64 << a | 1u64 << b) & mask == 0 {
                        let v = full.add(eval_card(a)).add(eval_card(b)).eval7().value();
                        ranked.push((v, k as u32));
                    }
                }
                let mut values: Vec<u16> = ranked.iter().map(|x| x.0).collect();
                values.sort_unstable();
                for &(v, k) in &ranked {
                    let below = values.partition_point(|&x| x < v) as u64;
                    let upto = values.partition_point(|&x| x <= v) as u64;
                    // Twice the combos it beats, and once each other combo it ties.
                    acc[k as usize] += 2 * below + (upto - below - 1);
                }
            }
            acc
        })
        .reduce(
            || vec![0u64; live.len()],
            |mut a, b| {
                a.iter_mut().zip(&b).for_each(|(x, y)| *x += y);
                a
            },
        );
    let mut order: Vec<(u64, usize)> = score.into_iter().zip(live).collect();
    order.sort_unstable();
    order.into_iter().map(|(_, c)| c).collect()
}

/// DeepStack's random range: the combos of `order` (weakest first) split in halves again
/// and again, the stronger and the weaker half sharing what the whole has at a uniform
/// point, from 1 at the start, so the weights add up to 1 and tend to follow strength.
pub fn recursive_range(order: &[usize], seed: u64) -> Vec<f64> {
    fn split(s: &[usize], p: f64, x: &mut u64, out: &mut [f64]) {
        match s.len() {
            0 => {}
            1 => out[s[0]] = p,
            n => {
                *x = mix(x.wrapping_add(0x9E37_79B9_7F4A_7C15));
                let u = (*x >> 11) as f64 / (1u64 << 53) as f64;
                let weak = u * p;
                split(&s[..n / 2], weak, x, out);
                split(&s[n / 2..], p - weak, x, out);
            }
        }
    }
    let mut out = vec![0.0; NUM_COMBOS];
    let mut x = mix(seed);
    split(order, 1.0, &mut x, &mut out);
    out
}

/// Random state `i` of `run`: a random flop, the table, betting and pot of a state of
/// `pool` (harvested, the same set), and both players' ranges from [`recursive_range`] over
/// the flop's [`strength_order`], scaled to a largest weight of 1.
pub fn random_pbs<B: Bucketer + Sync>(
    bp: &Blueprint<B>,
    pool: &[Pbs],
    run: &RandomRun,
    i: u64,
) -> Pbs {
    assert!(!pool.is_empty(), "random states need harvested ones");
    let base = mix(mix(run.seed) ^ i);
    let mut x = base;
    let mut flop = [0 as Card; 3];
    let mut used = 0u64;
    let mut k = 0;
    while k < 3 {
        x = mix(x.wrapping_add(1));
        let c = (x % 52) as Card;
        if used & (1 << c) == 0 {
            used |= 1 << c;
            flop[k] = c;
            k += 1;
        }
    }
    x = mix(x.wrapping_add(2));
    let t = &pool[(x % pool.len() as u64) as usize];
    let order = strength_order(&flop);
    let ranges = [1u64, 2].map(|p| {
        let r = recursive_range(&order, mix(base ^ p));
        let max = r.iter().cloned().fold(0.0, f64::max);
        r.iter().map(|&w| (w / max) as f32).collect::<Vec<f32>>()
    });
    let mut p = Pbs {
        index: 0,
        origin: run.seed as u32,
        set: run.set.code(),
        source: SOURCE_RANDOM,
        searcher: NO_SEARCHER,
        flop,
        stacks: t.stacks,
        small_blind: t.small_blind,
        big_blind: t.big_blind,
        ante: t.ante,
        button: t.button,
        actions: t.actions.clone(),
        pot: t.pot,
        behind: t.behind,
        node: -1,
        iteration: 0,
        iterations: 0,
        key: fnv(FNV_START, format!("random#{}#{i}", run.seed).as_bytes()),
        ranges,
    };
    let state = rebuild_actions(&p.config(), &p.actions, &flop);
    p.node = bp
        .decision_point(&PublicState::new(&state))
        .map_or(-1, |d| d as i32);
    p
}

/// The leaf tables' values at harvested state `p` in each lane: for each player's combo
/// `h`, `sum over h' of r(h') (s - 1/2)` over the other player's range `r` normalized to 1,
/// the combos that share a card with `h` left out, `s` the combo's share of the pot in the
/// cell of the two combos' flop buckets (the big blind's share, or 1 less it). The ranges
/// are [`pruned_ranges`] with `prune`, the state the examples are solved in and a network is
/// asked about. `None` when the state has no abstract turn start with a table.
///
/// `bp` is the blueprint the tables were built from, read as the flop solve reads it
/// ([`LeafBlueprint`]): `p.node` (its decision point) is looked up by its
/// [`leaf_table_key`] (its storage group's table for a blueprint with shared storage, design
/// B), and a combo's flop bucket is its [`LeafBlueprint::leaf_bucket`] (its cell, through
/// [`crate::cells::WithCells`], for tables built with cells). The tables must agree with the
/// blueprint on storage and cells ([`check_storage`]), which the caller checks before the
/// first lookup, as the data job does.
pub fn table_values<L: LeafBlueprint + ?Sized>(
    bp: &L,
    lt: &LeafTables,
    p: &Pbs,
    prune: f64,
) -> Option<Vec<TableValues>> {
    if p.node < 0 {
        return None;
    }
    let t = lt.node(leaf_table_key(bp, lt, p.node as u32))?;
    let ranges = pruned_ranges(p, prune);
    let live: [Vec<usize>; 2] = [0, 1].map(|q| {
        (0..NUM_COMBOS)
            .filter(|&c| ranges[q][c] > 0.0)
            .collect()
    });
    let buckets: [Vec<usize>; 2] = [0, 1].map(|q| {
        live[q]
            .iter()
            .map(|&c| bp.leaf_bucket(combo_cards(c), &p.flop) as usize)
            .collect()
    });
    let totals = [0, 1].map(|q| live[q].iter().map(|&c| ranges[q][c]).sum::<f64>());
    let masks: [Vec<u64>; 2] = [0, 1].map(|q| {
        live[q]
            .iter()
            .map(|&c| card_mask(&combo_cards(c)))
            .collect()
    });
    let lanes = lt.header.lanes;
    Some(
        (0..lanes)
            .map(|lane| {
                let mut values = [vec![0f32; NUM_COMBOS], vec![0f32; NUM_COMBOS]];
                for q in 0..2 {
                    let o = 1 - q;
                    if totals[o] <= 0.0 {
                        continue;
                    }
                    for (i, &h) in live[q].iter().enumerate() {
                        let mut v = 0.0;
                        for (j, &g) in live[o].iter().enumerate() {
                            if masks[q][i] & masks[o][j] != 0 {
                                continue;
                            }
                            let (bb, sb) = if q == 0 {
                                (buckets[0][i], buckets[1][j])
                            } else {
                                (buckets[0][j], buckets[1][i])
                            };
                            let share = t.get(bb, sb, lane) as f64;
                            let mine = if q == 0 { share } else { 1.0 - share };
                            v += ranges[o][g] * (mine - 0.5);
                        }
                        values[q][h] = (v / totals[o]) as f32;
                    }
                }
                TableValues {
                    index: p.index,
                    lane: lane as u32,
                    values,
                }
            })
            .collect(),
    )
}

#[derive(Clone, Debug, PartialEq)]
pub enum DataEnd {
    /// Every step is done: `manifest.json`.
    Done(Value),
    /// A stop was asked for; what is done is on the disk.
    Stopped,
}

#[derive(Clone, Debug, Serialize, Deserialize)]
struct Checkpoint {
    fingerprint: String,
    step: String,
}

fn fingerprint(config: &DataConfig, strategy_hash: &str) -> String {
    let text = serde_json::to_string(config).expect("a config serializes");
    let h = fnv(fnv(FNV_START, text.as_bytes()), strategy_hash.as_bytes());
    format!("{h:016x}")
}

/// Deals a block in a harvest chunk's match (the arena's `MatchConfig::block`). S searches
/// on one thread while it harvests, and a thread plays one block at a time, so a chunk keeps
/// at most `deals / block` threads busy: with the arena's 32, a chunk of 250 deals used 8 of
/// a machine's 64 (Stage 1, 1 Dec 2026). The states kept are the same whatever the block
/// (`tests/phase9.rs`), so the `.pbs` files are too; only the sums in a chunk's `.json` (the
/// match's report) can differ in their last bits.
pub const HARVEST_BLOCK: u64 = 1;

/// One harvest chunk: S (`settings`, on `tables`) against the blueprint for `deals` deals on
/// `seed`, in blocks of `block` deals ([`HARVEST_BLOCK`] in the job) on every thread of the
/// current pool. Returns the match and the states kept, sorted, each marked with `origin`
/// and `set`. The sink's seed is the chunk's.
#[allow(clippy::too_many_arguments)]
pub fn harvest_chunk<B: Bucketer + Send + Sync + 'static>(
    bp: &Arc<Blueprint<B>>,
    tables: &Arc<LeafTables>,
    settings: &Settings,
    deals: u64,
    seed: u64,
    block: u64,
    origin: u32,
    set: u8,
) -> Result<(MatchReport, Vec<Pbs>), String> {
    let sink = Arc::new(HarvestSink::new(seed));
    let agent = SearchAgent::new(Arc::clone(bp), Some(Arc::clone(tables)), settings.clone())
        .with_harvest(Arc::clone(&sink));
    let a = Side {
        name: "search",
        strategy: Arc::new(agent) as Arc<dyn Strategy + Send + Sync>,
        answers: false,
    };
    let b = Side {
        name: "blueprint",
        strategy: Arc::clone(bp) as Arc<dyn Strategy + Send + Sync>,
        answers: false,
    };
    let stack = bp.game().config().stack;
    let report = head_to_head_in_blocks(a, b, stack, deals, seed, 0, block)?;
    let mut records = sink.take_sorted();
    for r in records.iter_mut() {
        r.origin = origin;
        r.set = set;
    }
    Ok((report, records))
}

fn harvest_name(run: &HarvestRun, k: u64) -> String {
    format!("harvest-{}-{}-{k:03}", run.set.name(), run.seed)
}

fn random_name(run: &RandomRun, k: u64) -> String {
    format!("random-{}-{}-{k:03}.pbs", run.set.name(), run.seed)
}

pub fn shard_name(prefix: &str, j: u64) -> String {
    format!("{prefix}-{j:05}.vex")
}

/// The states of a set solved, in their order: the harvested ones chosen and the random
/// ones taking turns, then the rest of the longer list.
fn interleave(a: Vec<Pbs>, b: Vec<Pbs>) -> Vec<Pbs> {
    let mut out = Vec::with_capacity(a.len() + b.len());
    let (mut a, mut b) = (a.into_iter(), b.into_iter());
    loop {
        match (a.next(), b.next()) {
            (None, None) => return out,
            (x, y) => out.extend(x.into_iter().chain(y)),
        }
    }
}

struct Job<'a, B> {
    bp: Arc<Blueprint<B>>,
    dir: &'a Path,
    stop: &'a dyn Fn() -> bool,
    say: &'a mut dyn FnMut(Value),
    fingerprint: String,
}

impl<B: Bucketer + Send + Sync + 'static> Job<'_, B> {
    fn checkpoint(&self, step: &str) -> Result<(), String> {
        let c = Checkpoint {
            fingerprint: self.fingerprint.clone(),
            step: step.into(),
        };
        write_json(self.dir, CHECKPOINT, &serde_json::to_value(c).unwrap())
    }

    fn stopped(&mut self, step: &str) -> Result<DataEnd, String> {
        (self.say)(json!({"event": "saved on SIGTERM", "step": step}));
        Ok(DataEnd::Stopped)
    }

    /// Runs `f` on its own thread, stoppable ([`unit`]).
    fn unit<T: Send + 'static>(
        &self,
        f: impl FnOnce() -> T + Send + 'static,
    ) -> Result<Option<T>, String> {
        if (self.stop)() {
            return Ok(None);
        }
        unit(self.stop, f)
    }
}

/// Runs the job in `dir` for `bp` (loaded from `config.strategy`). `resume` is the trainer
/// contract's `--resume`: the checkpoint must then be there and be this job's. `stop` is
/// asked while each unit runs. `say` gets one JSON line per event and result.
pub fn run<B: Bucketer + Send + Sync + 'static>(
    bp: Arc<Blueprint<B>>,
    config: &DataConfig,
    dir: &Path,
    resume: bool,
    stop: &dyn Fn() -> bool,
    say: &mut dyn FnMut(Value),
) -> Result<DataEnd, String> {
    config.check()?;
    crate::runs::check_plain_table(&bp)
        .map_err(|e| format!("{}: {e}", config.strategy.display()))?;
    fs::create_dir_all(dir).map_err(|e| format!("{}: {e}", dir.display()))?;
    let hash = leaf::file_hash(&config.strategy)
        .map_err(|e| format!("{}: {e}", config.strategy.display()))?;
    let fp = fingerprint(config, &hash);
    let ckpt = dir.join(CHECKPOINT);
    match (ckpt.exists(), resume) {
        (true, false) => {
            return Err(format!(
                "{} is there: start with --resume to go on from it",
                ckpt.display()
            ))
        }
        (false, true) => return Err(format!("--resume, but {} is not there", ckpt.display())),
        (true, true) => {
            let text = fs::read_to_string(&ckpt).map_err(|e| format!("{CHECKPOINT}: {e}"))?;
            let c: Checkpoint =
                serde_json::from_str(&text).map_err(|e| format!("{CHECKPOINT}: {e}"))?;
            if c.fingerprint != fp {
                return Err(format!(
                    "{CHECKPOINT} is for another job (fingerprint {}, this one {fp}): another \
                     config or strategy file",
                    c.fingerprint
                ));
            }
        }
        (false, false) => {}
    }
    if resume {
        if let Some(m) = read_json(dir, "manifest.json") {
            return Ok(DataEnd::Done(m));
        }
    }
    let mut job = Job {
        bp,
        dir,
        stop,
        say,
        fingerprint: fp.clone(),
    };
    job.checkpoint("leaf")?;
    (job.say)(json!({"event": if resume { "resumed" } else { "started" }, "fingerprint": fp,
                     "threads": rayon::current_num_threads()}));
    let settings = config.harvester()?;
    let menus = job.bp.game().config().menus.clone();

    // 1. S's leaf tables.
    let leaf_job = config.leaf_job();
    let table_path = dir.join(leaf_job.out_name());
    if !table_is_built(&table_path, &leaf_job, &hash, &job.bp) {
        let resume_leaf = dir.join(LEAF_STATE).exists();
        let say = &mut *job.say;
        let mut leaf_say = |mut v: Value| {
            let renamed = match v["event"].as_str() {
                Some("started") => Some("leaf build started"),
                Some("resumed") => Some("leaf build resumed"),
                Some("done") => Some("leaf tables built"),
                _ => None,
            };
            if let Some(name) = renamed {
                v["event"] = json!(name);
            }
            v["step"] = json!("leaf");
            say(v)
        };
        let end = leaf_job::run_with_state(
            &job.bp,
            &leaf_job,
            dir,
            LEAF_STATE,
            resume_leaf,
            job.stop,
            &mut leaf_say,
        )?;
        if end == JobEnd::Stopped {
            return Ok(DataEnd::Stopped);
        }
    }
    let path = table_path.clone();
    let values = settings.leaf_values;
    // The job's blueprint is heads-up: it stores by decision point, and its tables have no
    // cells ([`check_storage`], before they load and before the first lookup).
    LeafTables::read_header(&table_path)
        .map_err(|e| e.to_string())
        .and_then(|h| check_storage(&h, None, None))
        .map_err(|e| format!("{}: {e}", table_path.display()))?;
    let Some(tables) = job.unit(move || LeafTables::load_as(&path, values))? else {
        return job.stopped("leaf");
    };
    let tables = Arc::new(tables.map_err(|e| format!("{}: {e}", table_path.display()))?);

    // 2. The harvest.
    job.checkpoint("harvest")?;
    for run in &config.harvest {
        for k in 0..run.deals.div_ceil(run.chunk) {
            let name = harvest_name(run, k);
            let pbs = dir.join(format!("{name}.pbs"));
            if read_json(dir, &format!("{name}.json")).is_some() && harvest::read_file(&pbs).is_ok() {
                continue;
            }
            let deals = run.chunk.min(run.deals - k * run.chunk);
            let seed = run.seed * 1000 + k;
            let (bp, tables, settings) = (Arc::clone(&job.bp), Arc::clone(&tables), settings.clone());
            let (origin, set) = (run.seed as u32, run.set.code());
            let t0 = std::time::Instant::now();
            let done = job.unit(move || {
                harvest_chunk(
                    &bp,
                    &tables,
                    &settings,
                    deals,
                    seed,
                    HARVEST_BLOCK,
                    origin,
                    set,
                )
            })?;
            let Some(done) = done else {
                return job.stopped("harvest");
            };
            let (report, records) = done?;
            harvest::write_file(&pbs, &records).map_err(|e| format!("{}: {e}", pbs.display()))?;
            let v = json!({"set": run.set.name(), "run_seed": run.seed, "chunk": k, "seed": seed,
                           "deals": deals, "block": HARVEST_BLOCK, "states": records.len(),
                           "seconds": t0.elapsed().as_secs_f64(),
                           "match": serde_json::to_value(&report).map_err(|e| e.to_string())?});
            write_json(dir, &format!("{name}.json"), &v)?;
            (job.say)(json!({"step": "harvest", "file": format!("{name}.pbs"),
                             "states": records.len(), "deals": deals}));
        }
    }

    // 3. The states.
    job.checkpoint("pbs")?;
    let mut pools: Vec<(Set, Vec<Pbs>)> = Vec::new();
    for set in SETS {
        let mut pool = Vec::new();
        for run in config.harvest.iter().filter(|r| r.set == set) {
            for k in 0..run.deals.div_ceil(run.chunk) {
                let f = dir.join(format!("{}.pbs", harvest_name(run, k)));
                pool.extend(harvest::read_file(&f)?);
            }
        }
        pool.sort_by(|a, b| a.key.cmp(&b.key));
        pool.dedup_by(|a, b| a.key == b.key);
        if pool.is_empty() && config.random.iter().any(|r| r.set == set && r.count > 0) {
            return Err(format!(
                "the {} harvest kept no state: random states take a harvested state's pot \
                 (more deals?)",
                set.name()
            ));
        }
        pools.push((set, pool));
    }
    let lists_done = SETS
        .iter()
        .all(|s| harvest::read_file(&dir.join(format!("pbs-{}.pbs", s.name()))).is_ok())
        && read_json(dir, "pbs.json").is_some();
    if !lists_done {
        let bp = Arc::clone(&job.bp);
        let (config2, pools2) = (config.clone(), pools.clone());
        let Some(lists) = job.unit(move || {
            let mut summary = serde_json::Map::new();
            let mut next = 0u32;
            let mut lists = Vec::new();
            for (set, pool) in &pools2 {
                let mut chosen: Vec<&Pbs> = pool.iter().collect();
                chosen.sort_by_key(|p| (mix(p.key), p.key));
                chosen.truncate(config2.selected(*set) as usize);
                let harvested: Vec<Pbs> = chosen.into_iter().cloned().collect();
                let mut random = Vec::new();
                for run in config2.random.iter().filter(|r| r.set == *set && r.solve) {
                    random.extend(
                        (0..run.count)
                            .into_par_iter()
                            .map(|i| random_pbs(&bp, pool, run, i))
                            .collect::<Vec<_>>(),
                    );
                }
                let (h, r) = (harvested.len(), random.len());
                let mut list = interleave(harvested, random);
                for p in list.iter_mut() {
                    p.index = next;
                    next += 1;
                }
                summary.insert(
                    set.name().into(),
                    json!({"pool": pool.len(), "harvested": h, "random": r,
                           "first": list.first().map(|p| p.index), "states": list.len()}),
                );
                lists.push((*set, pool.clone(), list));
            }
            (lists, Value::Object(summary))
        })?
        else {
            return job.stopped("pbs");
        };
        let (lists, summary) = lists;
        for (set, pool, list) in &lists {
            for (name, records) in [(format!("pool-{}.pbs", set.name()), pool), (format!("pbs-{}.pbs", set.name()), list)] {
                let f = dir.join(&name);
                harvest::write_file(&f, records).map_err(|e| format!("{name}: {e}"))?;
            }
        }
        write_json(dir, "pbs.json", &summary)?;
        (job.say)(json!({"step": "pbs", "states": summary}));
    }
    for run in config.random.iter().filter(|r| !r.solve) {
        let pool = pools.iter().find(|(s, _)| *s == run.set).map(|(_, p)| p.clone()).unwrap();
        for k in 0..run.count.div_ceil(run.chunk) {
            let name = random_name(run, k);
            if harvest::read_file(&dir.join(&name)).is_ok() {
                continue;
            }
            let (bp, run2, pool2) = (Arc::clone(&job.bp), run.clone(), pool.clone());
            let Some(records) = job.unit(move || {
                let lo = k * run2.chunk;
                let hi = (lo + run2.chunk).min(run2.count);
                (lo..hi)
                    .into_par_iter()
                    .map(|i| {
                        let mut p = random_pbs(&bp, &pool2, &run2, i);
                        p.index = i as u32;
                        p
                    })
                    .collect::<Vec<_>>()
            })?
            else {
                return job.stopped("pbs");
            };
            harvest::write_file(&dir.join(&name), &records).map_err(|e| format!("{name}: {e}"))?;
            (job.say)(json!({"step": "pbs", "file": name, "states": records.len()}));
        }
    }
    let lists: Vec<Vec<Pbs>> = SETS
        .iter()
        .map(|s| harvest::read_file(&dir.join(format!("pbs-{}.pbs", s.name()))))
        .collect::<Result<_, _>>()?;
    let examples: Vec<Pbs> = lists.concat();

    // 4. The tables' values at the harvested test states.
    job.checkpoint("tables")?;
    if read_table_values(&dir.join("tables-test.tab")).is_err() {
        let tests: Vec<Pbs> = examples
            .iter()
            .filter(|p| p.set == SET_TEST && p.source == SOURCE_HARVESTED)
            .cloned()
            .collect();
        let (bp, lt) = (Arc::clone(&job.bp), Arc::clone(&tables));
        let prune = config.solve.prune;
        let Some(rows) = job.unit(move || {
            tests
                .par_iter()
                .filter_map(|p| table_values(&*bp, &lt, p, prune))
                .collect::<Vec<_>>()
                .concat()
        })?
        else {
            return job.stopped("tables");
        };
        write_table_values(&dir.join("tables-test.tab"), &rows)
            .map_err(|e| format!("tables-test.tab: {e}"))?;
        (job.say)(json!({"step": "tables", "rows": rows.len()}));
    }
    drop(tables);

    // 5 and 6. The solves, and the label noise.
    let mut passes = vec![("solve", "shard", examples.clone(), config.solve.target, config.solve.iterations)];
    if let Some(n) = &config.noise {
        let firsts: Vec<Pbs> = examples
            .iter()
            .filter(|p| p.set == SET_TEST)
            .take(n.count as usize)
            .cloned()
            .collect();
        passes.push(("noise", "noise", firsts, n.target, n.iterations));
    }
    let mut files = serde_json::Map::new();
    let mut counts = serde_json::Map::new();
    for (step, prefix, list, target, iterations) in passes {
        job.checkpoint(step)?;
        let label = config.label_settings(target, iterations)?;
        let shards = (list.len() as u64).div_ceil(config.solve.shard);
        let mut solved = 0usize;
        for j in 0..shards {
            let name = shard_name(prefix, j);
            if let Ok(done) = read_examples(&dir.join(&name)) {
                solved += done.len();
                continue;
            }
            let lo = (j * config.solve.shard) as usize;
            let hi = ((j + 1) * config.solve.shard).min(list.len() as u64) as usize;
            let part: Vec<Pbs> = list[lo..hi].to_vec();
            let (menus, label, prune) = (menus.clone(), label.clone(), config.solve.prune);
            let best = config.solve.best_response;
            let t0 = std::time::Instant::now();
            let Some(out) = job.unit(move || {
                part.par_iter()
                    .map(|p| solve_example(&menus, &label, p, prune, best))
                    .collect::<Result<Vec<_>, String>>()
            })?
            else {
                return job.stopped(step);
            };
            let out = out?;
            write_examples(&dir.join(&name), &out).map_err(|e| format!("{name}: {e}"))?;
            let n = out.len().max(1) as f64;
            let v = json!({"file": name, "examples": out.len(),
                           "seconds": t0.elapsed().as_secs_f64(),
                           "mean_iterations": out.iter().map(|e| e.iterations as f64).sum::<f64>() / n,
                           "max_exploitability": out.iter().map(|e| e.exploitability as f64).fold(0.0, f64::max)});
            write_json(dir, &name.replace(".vex", ".json"), &v)?;
            solved += out.len();
            (job.say)(json!({"step": step, "shard": j, "of": shards, "examples": out.len(),
                             "seconds": v["seconds"]}));
        }
        counts.insert(step.into(), json!({"examples": solved, "shards": shards}));
    }

    // 7. The manifest.
    let mut names: Vec<String> = fs::read_dir(dir)
        .map_err(|e| e.to_string())?
        .filter_map(|e| e.ok())
        .map(|e| e.file_name().to_string_lossy().into_owned())
        .filter(|n| [".pbs", ".vex", ".tab"].iter().any(|x| n.ends_with(x)))
        .collect();
    names.sort();
    for n in names {
        let (body, sum) = match n.rsplit('.').next() {
            Some("pbs") => read_blob(&dir.join(&n), b"PSPBS01\n", harvest::PBS_BYTES),
            Some("vex") => read_blob(&dir.join(&n), EXAMPLE_MAGIC, EXAMPLE_BYTES),
            _ => read_blob(&dir.join(&n), TABLE_MAGIC, TABLE_BYTES),
        }?;
        drop(body);
        files.insert(n, json!(sum));
    }
    let manifest = json!({"fingerprint": fp, "config": config, "states": read_json(dir, "pbs.json"),
                          "counts": counts, "files": files});
    write_json(dir, "manifest.json", &manifest)?;
    (job.say)(json!({"event": "done", "files": manifest["files"].as_object().map(|f| f.len())}));
    Ok(DataEnd::Done(manifest))
}
