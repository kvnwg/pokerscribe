//! Counterfactual value networks for the search's depth limit (Phase 9,
//! `docs/research/runs/phase9/README.md`).
//!
//! A network takes a public belief state at a round boundary (the board, the pot as a share
//! of all the chips, and both players' ranges over the 1,326 combos) and gives, for each
//! player and each combo, its **counterfactual value**: what the combo wins over the rest of
//! the hand when both play well, as a share of the pot at the boundary less one half,
//! summed over the other player's range normalized to 1 (combos that share a card with it
//! left out of the sum, not of the normalization). With shares less one half the two
//! players' values weighted by their own ranges add up to exactly 0: the zero-sum layer
//! ([`zero_sum`]) makes the network's do.
//!
//! - [`Net`]: the file (`load`, `save`, the [`Header`] with its sizes, the version of the
//!   suit renaming, the training data's hash and a checksum of the weights), the forward
//!   pass ([`Net::forward`]: batched, in Rust with the `matrixmultiply` crate's `sgemm` on
//!   fixed blocks of outputs, no outside model runtime; the same on any number of threads,
//!   and on machines of one kind, while a machine with other vector instructions can differ
//!   in the last bits), and [`Net::evaluate`], which renames suits to the standard naming
//!   ([`suits`]), runs the network and names the values back.
//! - The input of one state, [`INPUTS`] numbers: player 0's range (1,326, adding up to 1,
//!   combos that share a board card 0), player 1's, the board as 52 one-hot numbers (1 for
//!   each board card), the pot over all the chips (the pot plus both stacks behind).
//! - The output, [`OUTPUTS`] numbers: player 0's 1,326 values, then player 1's.
//!
//! The file, little-endian: the 8 bytes `PSVNET1\n`, the header's length (u32) and the header
//! (JSON), then each layer's weights (`[out][in]`, as PyTorch's `nn.Linear` holds them) and
//! biases, as f32. `tools/valuenet` writes it.

pub mod npy;
pub mod suits;

use std::io::{Read, Write};
use std::path::Path;

use rayon::prelude::*;
use serde::{Deserialize, Serialize};

pub use suits::{combo_cards, combo_index, NUM_COMBOS, SUIT_RENAMING};

/// Inputs of one state: both ranges, the board, the pot's share of the chips.
pub const INPUTS: usize = 2 * NUM_COMBOS + 52 + 1;
/// Outputs of one state: both players' values.
pub const OUTPUTS: usize = 2 * NUM_COMBOS;
/// Where the board and the pot start in an input row.
pub const BOARD_AT: usize = 2 * NUM_COMBOS;
pub const POT_AT: usize = 2 * NUM_COMBOS + 52;

const MAGIC: &[u8; 8] = b"PSVNET1\n";

/// Which boundary a network sits at.
#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum Kind {
    /// F: the end of the flop's betting, before the turn card (3 board cards).
    FlopEnd,
    /// T: the start of the turn, after the turn card (4).
    Turn,
    /// R: the start of the river, after the river card (5).
    River,
}

impl Kind {
    pub fn board_cards(self) -> usize {
        match self {
            Kind::FlopEnd => 3,
            Kind::Turn => 4,
            Kind::River => 5,
        }
    }

    pub fn named(name: &str) -> Option<Kind> {
        match name {
            "flop_end" => Some(Kind::FlopEnd),
            "turn" => Some(Kind::Turn),
            "river" => Some(Kind::River),
            _ => None,
        }
    }

    pub fn name(self) -> &'static str {
        match self {
            Kind::FlopEnd => "flop_end",
            Kind::Turn => "turn",
            Kind::River => "river",
        }
    }
}

/// A network file's header.
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Header {
    pub format: u32,
    pub kind: Kind,
    pub inputs: usize,
    pub outputs: usize,
    /// The hidden layers' widths (ReLU after each).
    pub hidden: Vec<usize>,
    pub activation: String,
    pub suit_renaming: u32,
    /// The sha256 of the description of the arrays it was trained on (`t.json` from `search
    /// netdata`, which holds the data job's manifest's sha256, or the `.json` of `search
    /// netvalues`); "" for an untrained network.
    pub data_sha256: String,
    /// The sha256 of the weights as they follow the header.
    pub weights_sha256: String,
    /// Free text: how it was made.
    #[serde(default)]
    pub note: String,
}

/// One layer: `w[o * inputs + i]` and `b[o]`.
#[derive(Clone, Debug, PartialEq)]
pub struct Layer {
    pub inputs: usize,
    pub outputs: usize,
    pub w: Vec<f32>,
    pub b: Vec<f32>,
}

/// A loaded network.
#[derive(Clone, Debug, PartialEq)]
pub struct Net {
    pub header: Header,
    pub layers: Vec<Layer>,
}

fn bad(msg: String) -> std::io::Error {
    std::io::Error::new(std::io::ErrorKind::InvalidData, msg)
}

/// SplitMix64, for made-up weights.
fn mix(mut z: u64) -> u64 {
    z = z.wrapping_add(0x9E37_79B9_7F4A_7C15);
    z = (z ^ (z >> 30)).wrapping_mul(0xBF58_476D_1CE4_E5B9);
    z = (z ^ (z >> 27)).wrapping_mul(0x94D0_49BB_1331_11EB);
    z ^ (z >> 31)
}

fn weights_bytes(layers: &[Layer]) -> Vec<u8> {
    let mut out = Vec::new();
    for l in layers {
        for x in l.w.iter().chain(&l.b) {
            out.extend_from_slice(&x.to_le_bytes());
        }
    }
    out
}

impl Net {
    /// The widths of every layer's input, then the output.
    pub fn dims(hidden: &[usize]) -> Vec<usize> {
        std::iter::once(INPUTS)
            .chain(hidden.iter().copied())
            .chain(std::iter::once(OUTPUTS))
            .collect()
    }

    /// A network of `kind` with made-up weights (He-uniform, the last layer small), for
    /// timing: its speed doesn't depend on its weights.
    pub fn random(kind: Kind, hidden: &[usize], seed: u64) -> Net {
        let dims = Net::dims(hidden);
        let mut k = seed;
        let mut next = || {
            k = mix(k);
            (k >> 40) as f32 / (1u64 << 24) as f32 * 2.0 - 1.0
        };
        let layers: Vec<Layer> = dims
            .windows(2)
            .enumerate()
            .map(|(i, d)| {
                let last = i + 2 == dims.len();
                let a = if last {
                    0.01
                } else {
                    (6.0 / d[0] as f32).sqrt()
                };
                Layer {
                    inputs: d[0],
                    outputs: d[1],
                    w: (0..d[0] * d[1]).map(|_| a * next()).collect(),
                    b: vec![0.0; d[1]],
                }
            })
            .collect();
        Net::from_layers(kind, hidden, layers, String::new(), "made-up weights".into())
    }

    /// A network from its layers (the header is filled in, the checksum computed).
    pub fn from_layers(
        kind: Kind,
        hidden: &[usize],
        layers: Vec<Layer>,
        data_sha256: String,
        note: String,
    ) -> Net {
        let header = Header {
            format: 1,
            kind,
            inputs: INPUTS,
            outputs: OUTPUTS,
            hidden: hidden.to_vec(),
            activation: "relu".into(),
            suit_renaming: SUIT_RENAMING,
            data_sha256,
            weights_sha256: subgame::sha256::sha256_hex(&weights_bytes(&layers)),
            note,
        };
        Net { header, layers }
    }

    pub fn parameters(&self) -> usize {
        self.layers.iter().map(|l| l.w.len() + l.b.len()).sum()
    }

    pub fn save(&self, path: &Path) -> std::io::Result<()> {
        let header = serde_json::to_vec(&self.header).expect("a header writes");
        let mut f = std::io::BufWriter::new(std::fs::File::create(path)?);
        f.write_all(MAGIC)?;
        f.write_all(&(header.len() as u32).to_le_bytes())?;
        f.write_all(&header)?;
        f.write_all(&weights_bytes(&self.layers))?;
        f.flush()
    }

    /// Reads and checks a network file: the format, the sizes, the suit renaming's version,
    /// the length and the weights' checksum.
    pub fn load(path: &Path) -> std::io::Result<Net> {
        let mut bytes = Vec::new();
        std::fs::File::open(path)?.read_to_end(&mut bytes)?;
        let name = path.display();
        if bytes.len() < 12 || &bytes[..8] != MAGIC {
            return Err(bad(format!("{name}: not a value network file")));
        }
        let n = u32::from_le_bytes(bytes[8..12].try_into().unwrap()) as usize;
        let rest = &bytes[12..];
        if rest.len() < n {
            return Err(bad(format!("{name}: the header is cut short")));
        }
        let header: Header = serde_json::from_slice(&rest[..n])
            .map_err(|e| bad(format!("{name}: header: {e}")))?;
        if header.format != 1 || header.activation != "relu" {
            return Err(bad(format!("{name}: format {} with {}: only format 1 with relu", header.format, header.activation)));
        }
        if header.inputs != INPUTS || header.outputs != OUTPUTS || header.hidden.is_empty() {
            return Err(bad(format!(
                "{name}: {} inputs, {} outputs, {} hidden layers; expected {INPUTS}, {OUTPUTS} and at least one",
                header.inputs,
                header.outputs,
                header.hidden.len()
            )));
        }
        if header.suit_renaming != SUIT_RENAMING {
            return Err(bad(format!(
                "{name}: suit renaming version {}, this build has {SUIT_RENAMING}",
                header.suit_renaming
            )));
        }
        let dims = Net::dims(&header.hidden);
        let floats: usize = dims.windows(2).map(|d| d[0] * d[1] + d[1]).sum();
        let data = &rest[n..];
        if data.len() != floats * 4 {
            return Err(bad(format!(
                "{name}: {} bytes of weights, the sizes need {}",
                data.len(),
                floats * 4
            )));
        }
        if subgame::sha256::sha256_hex(data) != header.weights_sha256 {
            return Err(bad(format!("{name}: the weights' checksum does not match")));
        }
        let mut at = 0;
        let mut take = |len: usize| -> Vec<f32> {
            let v = data[at..at + 4 * len]
                .chunks_exact(4)
                .map(|b| f32::from_le_bytes(b.try_into().unwrap()))
                .collect();
            at += 4 * len;
            v
        };
        let layers: Vec<Layer> = dims
            .windows(2)
            .map(|d| {
                let w = take(d[0] * d[1]);
                let b = take(d[1]);
                Layer {
                    inputs: d[0],
                    outputs: d[1],
                    w,
                    b,
                }
            })
            .collect();
        if layers.iter().any(|l| l.w.iter().chain(&l.b).any(|x| !x.is_finite())) {
            return Err(bad(format!("{name}: a weight is not finite")));
        }
        Ok(Net { header, layers })
    }

    /// The network on `rows` input rows (`x`, `rows * INPUTS`), with the zero-sum layer:
    /// `rows * OUTPUTS` values. The same on any number of threads.
    pub fn forward(&self, x: &[f32], rows: usize) -> Vec<f32> {
        assert_eq!(x.len(), rows * INPUTS, "rows of {INPUTS} inputs");
        let mut h = x.to_vec();
        let last = self.layers.len() - 1;
        for (i, l) in self.layers.iter().enumerate() {
            h = linear(&h, rows, l, i < last);
        }
        for (out, input) in h.chunks_exact_mut(OUTPUTS).zip(x.chunks_exact(INPUTS)) {
            zero_sum(input, out);
        }
        h
    }

    /// Both players' values for each state, in the states' own naming of the suits (1,326 a
    /// player, 0 for combos that share a board card).
    pub fn evaluate(&self, states: &[State<'_>]) -> Vec<[Vec<f32>; 2]> {
        let want = self.header.kind.board_cards();
        let prepared: Vec<Prepared> = states
            .iter()
            .map(|s| {
                assert_eq!(s.board.len(), want, "a {} network takes {want} board cards", self.header.kind.name());
                prepare(s)
            })
            .collect();
        let mut x = Vec::with_capacity(prepared.len() * INPUTS);
        for p in &prepared {
            x.extend_from_slice(&p.input);
        }
        let y = self.forward(&x, prepared.len());
        prepared
            .iter()
            .zip(y.chunks_exact(OUTPUTS))
            .zip(states)
            .map(|((p, out), s)| finish(p, out, s.board))
            .collect()
    }
}

/// One public belief state: the board, the pot over all the chips, and both players' ranges
/// over the 1,326 combos (any scale; combos that share a board card are ignored).
#[derive(Clone, Debug)]
pub struct State<'a> {
    pub board: &'a [u8],
    pub pot_share: f32,
    pub ranges: [&'a [f32]; 2],
}

/// A training row: the state's input in the standard naming (what [`Net::evaluate`] gives the
/// network), and the values of both players' combos (`values`, in the state's own naming)
/// named the same way, with a mask that is `mask`'s code where a combo has a value (`mask`
/// not 0 and the combo sharing no board card: the data job's 1 for a solved label, 2 for a
/// best response's) and 0 elsewhere (its value 0). A network whose outputs on the input are
/// the row's values gives back `values` from [`Net::evaluate`] where the mask is not 0 (up
/// to the average over a symmetric state's renamings).
pub fn standard_row(s: &State<'_>, values: [&[f32]; 2], mask: [&[u8]; 2]) -> (Vec<f32>, Vec<f32>, Vec<u8>) {
    let p = prepare(s);
    let to_std = &suits::maps()[p.perm];
    let board = board_mask(s.board);
    let mut y = vec![0f32; OUTPUTS];
    let mut m = vec![0u8; OUTPUTS];
    for q in 0..2 {
        assert_eq!(values[q].len(), NUM_COMBOS, "values over the 1,326 combos");
        assert_eq!(mask[q].len(), NUM_COMBOS, "a mask over the 1,326 combos");
        for h in 0..NUM_COMBOS {
            if mask[q][h] != 0 && !blocked(h, board) {
                let g = q * NUM_COMBOS + to_std[h] as usize;
                y[g] = values[q][h];
                m[g] = mask[q][h];
            }
        }
    }
    (p.input, y, m)
}

/// A state in the standard naming, ready for the network.
struct Prepared {
    perm: usize,
    stab: Vec<usize>,
    input: Vec<f32>,
}

fn board_mask(board: &[u8]) -> u64 {
    board.iter().fold(0u64, |m, &c| m | 1 << c)
}

fn blocked(h: usize, mask: u64) -> bool {
    let [a, b] = combo_cards(h);
    (mask >> a) & 1 == 1 || (mask >> b) & 1 == 1
}

fn prepare(s: &State<'_>) -> Prepared {
    let mask = board_mask(s.board);
    let clean: [Vec<f32>; 2] = s.ranges.map(|r| {
        assert_eq!(r.len(), NUM_COMBOS, "a range over the 1,326 combos");
        (0..NUM_COMBOS)
            .map(|h| if blocked(h, mask) { 0.0 } else { r[h] })
            .collect()
    });
    let std = suits::standard(s.board, [&clean[0], &clean[1]]);
    let stab = suits::stabilizer(&std);
    let mut input = vec![0f32; INPUTS];
    for q in 0..2 {
        let total: f64 = std.ranges[q].iter().map(|&v| v as f64).sum();
        if total > 0.0 {
            for (slot, &v) in input[q * NUM_COMBOS..(q + 1) * NUM_COMBOS]
                .iter_mut()
                .zip(&std.ranges[q])
            {
                *slot = (v as f64 / total) as f32;
            }
        }
    }
    for &c in &std.board {
        input[BOARD_AT + c as usize] = 1.0;
    }
    input[POT_AT] = s.pot_share;
    Prepared {
        perm: std.perm,
        stab,
        input,
    }
}

/// The values in the state's own naming: averaged over the renamings that keep the state,
/// named back, 0 where a combo shares a board card.
fn finish(p: &Prepared, out: &[f32], board: &[u8]) -> [Vec<f32>; 2] {
    let maps = suits::maps();
    let mask = board_mask(board);
    let to_std = &maps[p.perm];
    [0, 1].map(|q| {
        let v = &out[q * NUM_COMBOS..(q + 1) * NUM_COMBOS];
        let sym: Vec<f32> = if p.stab.len() == 1 {
            v.to_vec()
        } else {
            (0..NUM_COMBOS)
                .map(|g| {
                    let mut xs: Vec<f32> = p.stab.iter().map(|&t| v[maps[t][g] as usize]).collect();
                    xs.sort_by(f32::total_cmp);
                    (xs.iter().map(|&x| x as f64).sum::<f64>() / xs.len() as f64) as f32
                })
                .collect()
        };
        (0..NUM_COMBOS)
            .map(|h| {
                if blocked(h, mask) {
                    0.0
                } else {
                    sym[to_std[h] as usize]
                }
            })
            .collect()
    })
}

/// DeepStack's zero-sum layer: takes half of `sum r0 v0 + sum r1 v1` off every value of
/// both players (`r` the input's ranges), so the weighted values add up to 0.
pub fn zero_sum(input: &[f32], out: &mut [f32]) {
    let e: f64 = (0..OUTPUTS)
        .map(|i| input[i] as f64 * out[i] as f64)
        .sum::<f64>();
    let half = (e / 2.0) as f32;
    for v in out.iter_mut() {
        *v -= half;
    }
}

/// `y = x W^T + b` on `rows` rows, then ReLU when `relu`. The outputs are cut into fixed
/// blocks of [`BLOCK`], each a single-threaded `sgemm` of the `matrixmultiply` crate (no
/// threads of its own), so how the threads share the blocks changes nothing: the result is
/// the same on any number of threads.
fn linear(x: &[f32], rows: usize, l: &Layer, relu: bool) -> Vec<f32> {
    let (n_in, n_out) = (l.inputs, l.outputs);
    let parts: Vec<Vec<f32>> = (0..n_out.div_ceil(BLOCK))
        .into_par_iter()
        .map(|c| {
            let (lo, hi) = (c * BLOCK, ((c + 1) * BLOCK).min(n_out));
            let n = hi - lo;
            // `part[r * n + (o - lo)]`.
            let mut part = vec![0f32; rows * n];
            if rows > 0 {
                // SAFETY: the strides describe `x` (rows x n_in, row-major), the weights of
                // outputs lo..hi read as an n_in x n matrix (W transposed), and `part`.
                unsafe {
                    matrixmultiply::sgemm(
                        rows,
                        n_in,
                        n,
                        1.0,
                        x.as_ptr(),
                        n_in as isize,
                        1,
                        l.w[lo * n_in..].as_ptr(),
                        1,
                        n_in as isize,
                        0.0,
                        part.as_mut_ptr(),
                        n as isize,
                        1,
                    );
                }
            }
            for row in part.chunks_exact_mut(n) {
                for (v, b) in row.iter_mut().zip(&l.b[lo..hi]) {
                    *v += b;
                    if relu && *v < 0.0 {
                        *v = 0.0;
                    }
                }
            }
            part
        })
        .collect();
    let mut y = vec![0f32; rows * n_out];
    for (c, part) in parts.iter().enumerate() {
        let lo = c * BLOCK;
        let n = part.len() / rows.max(1);
        for (r, row) in part.chunks_exact(n.max(1)).enumerate().take(rows) {
            y[r * n_out + lo..r * n_out + lo + n].copy_from_slice(row);
        }
    }
    y
}

/// Outputs per block of [`linear`].
const BLOCK: usize = 64;

#[cfg(test)]
mod tests {
    use super::*;

    fn tiny() -> Net {
        Net::random(Kind::Turn, &[24, 16], 5)
    }

    fn state_ranges(seed: u64, board: &[u8]) -> [Vec<f32>; 2] {
        let mask = board_mask(board);
        let mut k = seed;
        [0, 1].map(|_| {
            (0..NUM_COMBOS)
                .map(|h| {
                    k = mix(k);
                    if blocked(h, mask) || k % 3 == 0 {
                        0.0
                    } else {
                        (k >> 40) as f32 / (1u64 << 24) as f32
                    }
                })
                .collect()
        })
    }

    #[test]
    fn a_saved_network_loads_as_it_was_and_a_damaged_one_is_refused() {
        let net = tiny();
        let dir = std::env::temp_dir().join(format!("valuenet-{}", std::process::id()));
        std::fs::create_dir_all(&dir).unwrap();
        let path = dir.join("t.vnet");
        net.save(&path).unwrap();
        assert_eq!(Net::load(&path).unwrap(), net);
        let mut bytes = std::fs::read(&path).unwrap();
        let n = bytes.len();
        bytes[n - 3] ^= 1;
        std::fs::write(&path, &bytes).unwrap();
        assert!(Net::load(&path).unwrap_err().to_string().contains("checksum"));
        bytes.truncate(n - 4);
        std::fs::write(&path, &bytes).unwrap();
        assert!(Net::load(&path).unwrap_err().to_string().contains("bytes of weights"));
        std::fs::remove_dir_all(&dir).ok();
    }

    #[test]
    fn the_forward_pass_is_the_plain_sum_on_any_threads() {
        let net = tiny();
        let rows = 7;
        let mut k = 3u64;
        let x: Vec<f32> = (0..rows * INPUTS)
            .map(|_| {
                k = mix(k);
                (k >> 40) as f32 / (1u64 << 24) as f32
            })
            .collect();
        let one = rayon::ThreadPoolBuilder::new().num_threads(1).build().unwrap();
        let three = rayon::ThreadPoolBuilder::new().num_threads(3).build().unwrap();
        let a = one.install(|| net.forward(&x, rows));
        let b = three.install(|| net.forward(&x, rows));
        assert_eq!(a, b);
        // Against a plain f64 forward pass.
        for r in 0..rows {
            let mut h: Vec<f64> = x[r * INPUTS..(r + 1) * INPUTS].iter().map(|&v| v as f64).collect();
            for (i, l) in net.layers.iter().enumerate() {
                h = (0..l.outputs)
                    .map(|o| {
                        let s: f64 = (0..l.inputs).map(|j| l.w[o * l.inputs + j] as f64 * h[j]).sum::<f64>() + l.b[o] as f64;
                        if i + 1 < net.layers.len() { s.max(0.0) } else { s }
                    })
                    .collect();
            }
            let e: f64 = (0..OUTPUTS).map(|i| x[r * INPUTS + i] as f64 * h[i]).sum();
            for i in 0..OUTPUTS {
                let want = h[i] - e / 2.0;
                assert!((a[r * OUTPUTS + i] as f64 - want).abs() < 1e-4, "row {r} output {i}");
            }
        }
    }

    #[test]
    fn the_two_players_weighted_values_add_up_to_zero() {
        let net = tiny();
        let board = [0u8, 17, 33, 50];
        let r = state_ranges(11, &board);
        let v = net.evaluate(&[State { board: &board, pot_share: 0.1, ranges: [&r[0], &r[1]] }]);
        let mut e = 0.0f64;
        for q in 0..2 {
            let t: f64 = r[q].iter().map(|&x| x as f64).sum();
            e += r[q].iter().zip(&v[0][q]).map(|(&a, &b)| a as f64 / t * b as f64).sum::<f64>();
        }
        assert!(e.abs() < 1e-5, "{e}");
    }

    #[test]
    fn all_24_renamings_of_a_state_give_the_same_values() {
        let net = tiny();
        // A rainbow turn, a two-tone one and a monotone flop-sized board on a turn network
        // would be refused, so turn boards: suits the board can't tell apart included.
        for (board, seed, symmetric) in [
            ([0u8, 17, 34, 51], 1u64, false),
            ([4u8, 8, 21, 25], 2, false),
            ([1u8, 5, 9, 13], 3, true),
        ] {
            let mut r = state_ranges(seed, &board);
            if symmetric {
                // Ranges that don't tell the three suits off the board apart: the values
                // are then averaged over the renamings that keep the state.
                let mask = board_mask(&board);
                for q in 0..2 {
                    let base = r[q].clone();
                    for k in 0..24 {
                        let p = &suits::perms()[k];
                        if p[1] != 1 {
                            continue;
                        }
                        let moved = suits::rename_range(k, &base);
                        for h in 0..NUM_COMBOS {
                            if !blocked(h, mask) {
                                r[q][h] = r[q][h].max(moved[h]);
                            }
                        }
                    }
                }
            }
            let ours = net.evaluate(&[State { board: &board, pot_share: 0.05, ranges: [&r[0], &r[1]] }]);
            let std = suits::standard(&board, [&r[0], &r[1]]);
            assert_eq!(suits::stabilizer(&std).len() > 1, symmetric);
            for k in 0..24 {
                let p = &suits::perms()[k];
                let b: Vec<u8> = board.iter().map(|&c| suits::rename_card(p, c)).collect();
                let rr = [suits::rename_range(k, &r[0]), suits::rename_range(k, &r[1])];
                let theirs = net.evaluate(&[State { board: &b, pot_share: 0.05, ranges: [&rr[0], &rr[1]] }]);
                for q in 0..2 {
                    assert_eq!(suits::rename_range(k, &ours[0][q]), theirs[0][q], "renaming {k}");
                }
            }
        }
    }

    #[test]
    fn every_renaming_of_an_example_gives_the_same_training_row() {
        let board = [0u8, 17, 34, 51];
        let r = state_ranges(5, &board);
        let mask_board = board_mask(&board);
        let mut k = 77u64;
        let mut values = [vec![0f32; NUM_COMBOS], vec![0f32; NUM_COMBOS]];
        let mut mask = [vec![0u8; NUM_COMBOS], vec![0u8; NUM_COMBOS]];
        for q in 0..2 {
            for h in 0..NUM_COMBOS {
                k = mix(k);
                values[q][h] = (k >> 40) as f32 / (1u64 << 24) as f32 - 0.5;
                // Some combos without a label, and every combo on the board marked: the
                // board's are left out all the same.
                mask[q][h] = u8::from(k % 7 != 0);
            }
        }
        let row = |b: &[u8], r: &[Vec<f32>; 2], v: &[Vec<f32>; 2], m: &[Vec<u8>; 2]| {
            standard_row(
                &State { board: b, pot_share: 0.2, ranges: [&r[0], &r[1]] },
                [&v[0], &v[1]],
                [&m[0], &m[1]],
            )
        };
        let (x, y, m) = row(&board, &r, &values, &mask);
        // The input is what the network is given.
        let state = State { board: &board, pot_share: 0.2, ranges: [&r[0], &r[1]] };
        assert_eq!(x, prepare(&state).input);
        // A combo is labelled when its mask is and it shares no board card.
        let want: usize = (0..2)
            .map(|q| (0..NUM_COMBOS).filter(|&h| mask[q][h] != 0 && !blocked(h, mask_board)).count())
            .sum();
        assert_eq!(m.iter().map(|&b| b as usize).sum::<usize>(), want);
        assert!(y.iter().zip(&m).all(|(&v, &b)| b == 1 || v == 0.0));
        for kk in 0..24 {
            let p = &suits::perms()[kk];
            let b: Vec<u8> = board.iter().map(|&c| suits::rename_card(p, c)).collect();
            let rr = [suits::rename_range(kk, &r[0]), suits::rename_range(kk, &r[1])];
            let vv = [suits::rename_range(kk, &values[0]), suits::rename_range(kk, &values[1])];
            let to = |m: &Vec<u8>| -> Vec<u8> {
                let f: Vec<f32> = m.iter().map(|&b| b as f32).collect();
                suits::rename_range(kk, &f).iter().map(|&v| v as u8).collect()
            };
            let mm = [to(&mask[0]), to(&mask[1])];
            assert_eq!(row(&b, &rr, &vv, &mm), (x.clone(), y.clone(), m.clone()), "renaming {kk}");
        }
        // A network that answers the row's values gives the example's values back.
        let mut net = tiny();
        let last = net.layers.last_mut().unwrap();
        last.w.iter_mut().for_each(|w| *w = 0.0);
        last.b = y.clone();
        // The zero-sum layer moves every value by the same amount: take it off again.
        let e: f64 = (0..OUTPUTS).map(|i| x[i] as f64 * y[i] as f64).sum();
        let back = net.evaluate(&[state]);
        for q in 0..2 {
            for h in 0..NUM_COMBOS {
                if mask[q][h] != 0 && !blocked(h, mask_board) {
                    let got = back[0][q][h] as f64 + e / 2.0;
                    assert!((got - values[q][h] as f64).abs() < 1e-6, "player {q} combo {h}");
                }
            }
        }
    }
}
