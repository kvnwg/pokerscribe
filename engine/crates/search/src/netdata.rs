//! Phase 9's arrays for `tools/valuenet` (`docs/research/runs/phase9/README.md`, sections 2
//! and 5): what the trainer reads and what the offline check O1 compares, from a finished
//! data job's folder (`crate::valuedata`).
//!
//! **Training rows** are in the network's standard naming of the suits
//! ([`valuenet::standard_row`]), so the trainer needs no renaming of its own and sees exactly
//! the inputs [`valuenet::Net::evaluate`] gives a network in play. Each set is four `.npy`
//! files with one row per example: `PREFIX-x.npy` (float32, the 2,705 inputs),
//! `PREFIX-y.npy` (float32, the 2,652 values), `PREFIX-m.npy` (uint8: 1 where a value is a
//! solved label, 2 where it is a best response's, [`Example::label`], 0 where there is none)
//! and `PREFIX-meta.npy` (int64, the columns of [`META`]).
//!
//! - [`turn_rows`]: T's examples, the solved turns (`shard-*.vex`) by set, and the label
//!   noise's second solves (`noise-*.vex`). The input is the turn's root as it was solved:
//!   the board with the turn card, the state's ranges pruned as the solve pruned them less
//!   the combos holding the card ([`valuedata::example_ranges`]).
//! - [`net_rows`]: a network's values at flop-end states, as the flop search asks for them
//!   ([`NetLeaves`]): an F network directly, a T network averaged over the turn card, which
//!   is how F's labels come from T. Labelled 1 where a player's pruned range has weight,
//!   and with `best_response` 2 on the other combos that share no card with the flop (T's
//!   values there are what it learned from the best-response labels).
//! - [`o1`]: the offline check O1, each solved harvested test state's errors.

use std::collections::HashMap;
use std::path::Path;
use std::sync::Arc;

use rayon::prelude::*;
use serde_json::{json, Value};
use valuenet::{npy, standard_row, State, INPUTS, OUTPUTS};

use crate::cards::NUM_COMBOS;
use crate::harvest::{self, read_blob, Pbs, SET_TEST, SOURCE_HARVESTED};
use crate::netleaf::{LeafNet, LeafQuery, NetLeaves};
use crate::valuedata::{self, example_ranges, flop_estimate, pruned_ranges, Example};

/// The columns of a `-meta.npy` file. `turn` is 255 for a flop-end state; the
/// exploitability of a solve is in millionths of the pot; `key` is the state's key (a u64
/// held as an i64), unique to it, which the trainer splits on (a state not solved has index
/// 0).
pub const META: [&str; 8] = [
    "index",
    "set",
    "source",
    "turn",
    "iterations",
    "exploitability_ppm",
    "origin",
    "key",
];

/// Rows of training data in the standard naming.
#[derive(Clone, Debug, Default, PartialEq)]
pub struct Rows {
    pub n: usize,
    pub x: Vec<f32>,
    pub y: Vec<f32>,
    pub m: Vec<u8>,
    pub meta: Vec<i64>,
}

impl Rows {
    fn push(&mut self, (x, y, m): (Vec<f32>, Vec<f32>, Vec<u8>), meta: [i64; 8]) {
        self.n += 1;
        self.x.extend_from_slice(&x);
        self.y.extend_from_slice(&y);
        self.m.extend_from_slice(&m);
        self.meta.extend_from_slice(&meta);
    }

    /// Writes `DIR/PREFIX-{x,y,m,meta}.npy`.
    pub fn write(&self, dir: &Path, prefix: &str) -> Result<(), String> {
        let at = |s: &str| dir.join(format!("{prefix}-{s}.npy"));
        let e = |e: std::io::Error| format!("{prefix}: {e}");
        npy::write(&at("x"), self.n, INPUTS, &self.x).map_err(e)?;
        npy::write(&at("y"), self.n, OUTPUTS, &self.y).map_err(e)?;
        npy::write(&at("m"), self.n, OUTPUTS, &self.m).map_err(e)?;
        npy::write(&at("meta"), self.n, META.len(), &self.meta).map_err(e)?;
        Ok(())
    }
}

/// A finished data job: its manifest, every file checked against it, the states by index.
pub struct Work {
    pub manifest: Value,
    /// The sha256 of `manifest.json` as it is on the disk (a network's `data_sha256`).
    pub manifest_sha256: String,
    pub prune: f64,
    pub states: HashMap<u32, Pbs>,
    files: Vec<String>,
    dir: std::path::PathBuf,
}

impl Work {
    pub fn open(dir: &Path) -> Result<Work, String> {
        let path = dir.join("manifest.json");
        let bytes = std::fs::read(&path)
            .map_err(|e| format!("{}: {e} (is the data job done?)", path.display()))?;
        let manifest: Value =
            serde_json::from_slice(&bytes).map_err(|e| format!("{}: {e}", path.display()))?;
        let prune = manifest["config"]["solve"]["prune"]
            .as_f64()
            .ok_or("the manifest has no config.solve.prune")?;
        let listed = manifest["files"]
            .as_object()
            .ok_or("the manifest lists no files")?;
        let mut files: Vec<String> = listed.keys().cloned().collect();
        files.sort();
        // Every file is the one the manifest lists, and whole.
        files.par_iter().try_for_each(|n| -> Result<(), String> {
            let (magic, record): (&[u8; 8], usize) = match n.rsplit('.').next() {
                Some("pbs") => (b"PSPBS01\n", harvest::PBS_BYTES),
                Some("vex") => (valuedata::EXAMPLE_MAGIC, valuedata::EXAMPLE_BYTES),
                Some("tab") => (b"PSTAB01\n", valuedata::TABLE_BYTES),
                _ => return Err(format!("{n}: an unknown kind of file")),
            };
            let (_, sum) = read_blob(&dir.join(n), magic, record)?;
            if listed[n].as_str() != Some(sum.as_str()) {
                return Err(format!("{n}: not the file the manifest lists"));
            }
            Ok(())
        })?;
        let mut states = HashMap::new();
        for set in ["test", "train"] {
            for p in harvest::read_file(&dir.join(format!("pbs-{set}.pbs")))? {
                states.insert(p.index, p);
            }
        }
        Ok(Work {
            manifest,
            manifest_sha256: subgame::sha256::sha256_hex(&bytes),
            prune,
            states,
            files,
            dir: dir.to_path_buf(),
        })
    }

    /// The examples of the files whose names start with `prefix` (`shard-`, `noise-`), in
    /// the files' order.
    pub fn examples(&self, prefix: &str) -> Result<Vec<Example>, String> {
        let mut out = Vec::new();
        for n in self.files.iter().filter(|n| n.starts_with(prefix) && n.ends_with(".vex")) {
            out.extend(valuedata::read_examples(&self.dir.join(n))?);
        }
        Ok(out)
    }

    pub fn state(&self, index: u32) -> Result<&Pbs, String> {
        self.states
            .get(&index)
            .ok_or_else(|| format!("example {index}: no state with that index"))
    }
}

fn meta(p: &Pbs, turn: u8, iterations: u32, exploitability: f32) -> [i64; 8] {
    [
        p.index as i64,
        p.set as i64,
        p.source as i64,
        turn as i64,
        iterations as i64,
        (exploitability as f64 * 1e6).round() as i64,
        p.origin as i64,
        p.key as i64,
    ]
}

/// The training row of example `e` of state `p` ([`example_ranges`] with `prune`): `None`
/// when the solve gave no labels (a range was empty).
pub fn example_row(p: &Pbs, e: &Example, prune: f64) -> Option<(Vec<f32>, Vec<f32>, Vec<u8>)> {
    let mask: [Vec<u8>; 2] = [0, 1].map(|q| (0..NUM_COMBOS).map(|h| e.label(q, h)).collect());
    if mask.iter().all(|m| m.iter().all(|&b| b == 0)) {
        return None;
    }
    let ranges = example_ranges(p, prune, e.turn).map(|r| r.into_iter().map(|x| x as f32).collect::<Vec<f32>>());
    let board = [p.flop[0], p.flop[1], p.flop[2], e.turn];
    let state = State {
        board: &board,
        pot_share: p.pot_share() as f32,
        ranges: [&ranges[0], &ranges[1]],
    };
    Some(standard_row(&state, [&e.values[0], &e.values[1]], [&mask[0], &mask[1]]))
}

/// T's rows: `[train, test, noise]` (the noise's second solves of test examples), each in
/// the order of the files, and how many examples had no labels.
pub fn turn_rows(work: &Work) -> Result<([Rows; 3], usize), String> {
    let mut out: [Rows; 3] = Default::default();
    let mut empty = 0;
    for (k, prefix) in [(0usize, "shard-"), (2, "noise-")] {
        let examples = work.examples(prefix)?;
        let rows: Vec<Option<_>> = examples
            .par_iter()
            .map(|e| -> Result<_, String> {
                let p = work.state(e.index)?;
                Ok(example_row(p, e, work.prune).map(|r| (r, meta(p, e.turn, e.iterations, e.exploitability))))
            })
            .collect::<Result<_, _>>()?;
        for (e, r) in examples.iter().zip(rows) {
            match r {
                Some((row, m)) => {
                    let to = if k == 2 { 2 } else if e.set == SET_TEST { 1 } else { 0 };
                    out[to].push(row, m)
                }
                None => empty += 1,
            }
        }
    }
    Ok((out, empty))
}

/// The query the flop search makes at state `p`'s leaf: its ranges pruned with `prune`.
fn query_ranges(p: &Pbs, prune: f64) -> [Vec<f64>; 2] {
    pruned_ranges(p, prune)
}

/// A network's values at flop-end states (in their own naming of the suits, 1,326 a player)
/// and the same as training rows, labelled 1 where the player's pruned range has weight and,
/// with `best_response`, 2 on the player's other combos that share no card with the flop.
/// `chunk` states go to the network at once (with a T network, 49 rows each).
pub fn net_rows(
    net: Arc<valuenet::Net>,
    states: &[Pbs],
    prune: f64,
    chunk: usize,
    best_response: bool,
) -> Result<(Vec<[Vec<f32>; 2]>, Rows), String> {
    let leaves = NetLeaves::new(net, 3)?;
    let values: Vec<[Vec<f32>; 2]> = states
        .par_chunks(chunk.max(1))
        .flat_map_iter(|ps| {
            let ranges: Vec<[Vec<f64>; 2]> = ps.iter().map(|p| query_ranges(p, prune)).collect();
            let queries: Vec<LeafQuery<'_>> = ps
                .iter()
                .zip(&ranges)
                .map(|(p, r)| LeafQuery {
                    board: &p.flop,
                    pot: p.pot as f64,
                    behind: p.behind as f64,
                    ranges: [&r[0], &r[1]],
                })
                .collect();
            leaves
                .values(&queries)
                .into_iter()
                .map(|v| v.map(|p| p.into_iter().map(|x| x as f32).collect::<Vec<f32>>()))
                .collect::<Vec<_>>()
        })
        .collect();
    let rows: Vec<_> = states
        .par_iter()
        .zip(&values)
        .map(|(p, v)| {
            let ranges = query_ranges(p, prune).map(|r| r.into_iter().map(|x| x as f32).collect::<Vec<f32>>());
            // standard_row leaves out the combos on the flop.
            let code = |x: f32| match (x > 0.0, best_response) {
                (true, _) => 1,
                (false, true) => 2,
                (false, false) => 0,
            };
            let mask = ranges.clone().map(|r| r.into_iter().map(code).collect::<Vec<u8>>());
            let state = State {
                board: &p.flop,
                pot_share: p.pot_share() as f32,
                ranges: [&ranges[0], &ranges[1]],
            };
            standard_row(&state, [&v[0], &v[1]], [&mask[0], &mask[1]])
        })
        .collect();
    let mut out = Rows::default();
    for (p, r) in states.iter().zip(rows) {
        out.push(r, meta(p, 255, 0, 0.0));
    }
    Ok((values, out))
}

/// One state's error of `values` against an example's estimate `target`: the mean squared
/// error over each player's labelled combos weighted by the player's pruned range there
/// (normalized to 1 over them), averaged over the two players.
pub fn weighted_error(ranges: &[Vec<f64>; 2], e: &Example, values: &[Vec<f32>; 2], target: &[Vec<f64>; 2]) -> f64 {
    let mut err = 0.0;
    for q in 0..2 {
        let (mut s, mut w) = (0.0, 0.0);
        for h in 0..NUM_COMBOS {
            if e.has(q, h) && ranges[q][h] > 0.0 {
                let d = values[q][h] as f64 - target[q][h];
                s += ranges[q][h] * d * d;
                w += ranges[q][h];
            }
        }
        if w > 0.0 {
            err += s / w / 2.0;
        }
    }
    err
}

/// The offline check O1 (section 5): for each solved harvested test state with the tables'
/// values, F's error and every lane's against the example's estimate of the flop-end values
/// ([`flop_estimate`]), one line each; and the summary, F against lane 0 (the blueprint for
/// both), paired: it passes at `z <= -2.5`.
pub fn o1(work: &Work, net: Arc<valuenet::Net>) -> Result<(Vec<Value>, Value), String> {
    if net.header.kind != valuenet::Kind::FlopEnd {
        return Err(format!("O1 checks an F network (flop_end), not a {} one", net.header.kind.name()));
    }
    let mut tables: HashMap<u32, Vec<valuedata::TableValues>> = HashMap::new();
    for t in valuedata::read_table_values(&work.dir.join("tables-test.tab"))? {
        tables.entry(t.index).or_default().push(t);
    }
    let examples: Vec<Example> = work
        .examples("shard-")?
        .into_iter()
        .filter(|e| e.set == SET_TEST && e.source == SOURCE_HARVESTED && tables.contains_key(&e.index))
        .filter(|e| (0..2).all(|q| (0..NUM_COMBOS).any(|h| e.has(q, h))))
        .collect();
    let states: Vec<Pbs> = examples
        .iter()
        .map(|e| work.state(e.index).cloned())
        .collect::<Result<_, _>>()?;
    let (f, _) = net_rows(net, &states, work.prune, 16, false)?;
    let lines: Vec<Value> = examples
        .par_iter()
        .zip(&states)
        .zip(&f)
        .map(|((e, p), fv)| {
            let ranges = pruned_ranges(p, work.prune);
            let target = flop_estimate(p, work.prune, e);
            let mut lanes = tables[&e.index].clone();
            lanes.sort_by_key(|t| t.lane);
            let lane_err: Vec<f64> = lanes
                .iter()
                .map(|t| weighted_error(&ranges, e, &t.values, &target))
                .collect();
            let best = lane_err.iter().cloned().fold(f64::INFINITY, f64::min);
            json!({"index": e.index, "turn": e.turn, "f": weighted_error(&ranges, e, fv, &target),
                   "lanes": lane_err, "best_lane": best})
        })
        .collect();
    Ok((lines.clone(), o1_summary(&lines)))
}

/// O1's reading of the per-state lines: F's error less lane 0's, paired.
pub fn o1_summary(lines: &[Value]) -> Value {
    let n = lines.len();
    let get = |v: &Value, k: &str| v[k].as_f64().unwrap_or(f64::NAN);
    let d: Vec<f64> = lines.iter().map(|v| get(v, "f") - v["lanes"][0].as_f64().unwrap_or(f64::NAN)).collect();
    let mean = |xs: &[f64]| xs.iter().sum::<f64>() / xs.len().max(1) as f64;
    let md = mean(&d);
    let sd = if n > 1 {
        (d.iter().map(|x| (x - md) * (x - md)).sum::<f64>() / (n - 1) as f64).sqrt()
    } else {
        f64::NAN
    };
    let se = sd / (n as f64).sqrt();
    let z = md / se;
    let lanes = lines.first().and_then(|v| v["lanes"].as_array()).map_or(0, |a| a.len());
    let lane_means: Vec<f64> = (0..lanes)
        .map(|k| mean(&lines.iter().map(|v| v["lanes"][k].as_f64().unwrap_or(f64::NAN)).collect::<Vec<_>>()))
        .collect();
    json!({
        "states": n,
        "f_error": mean(&lines.iter().map(|v| get(v, "f")).collect::<Vec<_>>()),
        "lane_errors": lane_means,
        "best_lane_error": mean(&lines.iter().map(|v| get(v, "best_lane")).collect::<Vec<_>>()),
        "difference": md, "sd": sd, "se": se, "z": z,
        "passes": n > 1 && z <= -2.5,
        "reading": "F's error less lane 0's, paired over the states; passes at z <= -2.5",
    })
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn o1_reads_the_paired_difference_of_f_and_lane_0() {
        let lines: Vec<Value> = [(1.0, 2.0), (2.0, 2.0), (3.0, 5.0)]
            .iter()
            .map(|&(f, l): &(f64, f64)| json!({"f": f, "lanes": [l, 9.0], "best_lane": l.min(9.0)}))
            .collect();
        let s = o1_summary(&lines);
        // Differences -1, 0, -2: mean -1, sd 1, se 1 / sqrt(3).
        assert_eq!(s["difference"], -1.0);
        assert!((s["sd"].as_f64().unwrap() - 1.0).abs() < 1e-12);
        assert!((s["z"].as_f64().unwrap() + 3f64.sqrt()).abs() < 1e-12);
        assert_eq!(s["passes"], false);
        assert_eq!(s["f_error"], 2.0);
        assert_eq!(s["lane_errors"], json!([3.0, 9.0]));
        assert_eq!(s["best_lane_error"], 3.0);
        // Far apart on many states, it passes.
        let many: Vec<Value> = (0..40)
            .map(|i| json!({"f": 1.0 + (i % 3) as f64 * 0.01, "lanes": [2.0], "best_lane": 2.0}))
            .collect();
        assert_eq!(o1_summary(&many)["passes"], true);
    }
}
