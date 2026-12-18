//! N1's policy networks in Rust (PREREG section 5): the file `tools/n1/nets.py` writes and a
//! batched forward pass for each form, checked against PyTorch to 1e-5 in CI
//! (`app/tests/test_n1.py`).
//!
//! The file: 8 bytes `PSNET1\n\0`, the header's length (u64, little-endian), the header (JSON:
//! `form` "ff" or "tf", `obs_len`, `columns`, `heads` for "tf", `tensors` as a list of
//! [name, shape], `sha256` of the data), then every tensor's numbers as little-endian f32 in
//! the header's order, each row-major as PyTorch stores it.

use std::collections::HashMap;
use std::path::Path;

use serde::Deserialize;

use crate::encode::{
    ACTIONS_AT, ACTION_FEATURES, ACTION_SLOTS, CARDS_AT, CARD_FEATURES, CARD_SLOTS, HAND_AT,
    HAND_FEATURES, OBS_LEN, STATE_AT, STATE_FEATURES,
};
use crate::game::COLUMNS;

pub const MAGIC: &[u8; 8] = b"PSNET1\n\0";

#[derive(Deserialize)]
struct Header {
    form: String,
    obs_len: usize,
    columns: usize,
    #[serde(default)]
    heads: usize,
    tensors: Vec<(String, Vec<usize>)>,
    sha256: String,
}

struct Tensors {
    map: HashMap<String, (Vec<usize>, Vec<f32>)>,
}

impl Tensors {
    fn take(&mut self, name: &str, shape: &[usize]) -> Result<Vec<f32>, String> {
        let (s, v) = self
            .map
            .remove(name)
            .ok_or_else(|| format!("the file has no tensor {name}"))?;
        if s != shape {
            return Err(format!("{name}: shape {s:?}, expected {shape:?}"));
        }
        Ok(v)
    }

    fn shape(&self, name: &str) -> Result<&[usize], String> {
        self.map
            .get(name)
            .map(|(s, _)| s.as_slice())
            .ok_or_else(|| format!("the file has no tensor {name}"))
    }
}

/// `c[m x n] = a[m x k] . w^T + bias`, w being `[n x k]` row-major (PyTorch's Linear).
fn linear(a: &[f32], m: usize, k: usize, w: &[f32], bias: &[f32], n: usize, c: &mut [f32]) {
    debug_assert_eq!(a.len(), m * k);
    debug_assert_eq!(w.len(), n * k);
    debug_assert_eq!(c.len(), m * n);
    for row in c.chunks_exact_mut(n) {
        row.copy_from_slice(bias);
    }
    if m == 0 {
        return;
    }
    unsafe {
        matrixmultiply::sgemm(
            m,
            k,
            n,
            1.0,
            a.as_ptr(),
            k as isize,
            1,
            w.as_ptr(),
            1,
            k as isize,
            1.0,
            c.as_mut_ptr(),
            n as isize,
            1,
        );
    }
}

/// The feed-forward form: two hidden layers, tanh.
pub struct Ff {
    w1: Vec<f32>,
    b1: Vec<f32>,
    w2: Vec<f32>,
    b2: Vec<f32>,
    w3: Vec<f32>,
    b3: Vec<f32>,
    hidden: usize,
    /// The first layer's weights split by input: the hand's part (the first
    /// `ACTIONS_AT` inputs) and the public part, each `[hidden x k]`.
    w1_private: Vec<f32>,
    w1_public: Vec<f32>,
}

impl Ff {
    fn from(mut t: Tensors) -> Result<Ff, String> {
        let hidden = t.shape("l1.weight")?[0];
        let w1 = t.take("l1.weight", &[hidden, OBS_LEN])?;
        let (mut w1_private, mut w1_public) = (Vec::new(), Vec::new());
        for r in 0..hidden {
            w1_private.extend_from_slice(&w1[r * OBS_LEN..r * OBS_LEN + ACTIONS_AT]);
            w1_public.extend_from_slice(&w1[r * OBS_LEN + ACTIONS_AT..(r + 1) * OBS_LEN]);
        }
        Ok(Ff {
            w1,
            b1: t.take("l1.bias", &[hidden])?,
            w2: t.take("l2.weight", &[hidden, hidden])?,
            b2: t.take("l2.bias", &[hidden])?,
            w3: t.take("out.weight", &[COLUMNS, hidden])?,
            b3: t.take("out.bias", &[COLUMNS])?,
            hidden,
            w1_private,
            w1_public,
        })
    }

    fn logits(&self, obs: &[f32], n: usize, out: &mut [f32]) {
        let h = self.hidden;
        let mut a = vec![0.0f32; n * h];
        linear(obs, n, OBS_LEN, &self.w1, &self.b1, h, &mut a);
        a.iter_mut().for_each(|x| *x = x.tanh());
        let mut b = vec![0.0f32; n * h];
        linear(&a, n, h, &self.w2, &self.b2, h, &mut b);
        b.iter_mut().for_each(|x| *x = x.tanh());
        linear(&b, n, h, &self.w3, &self.b3, COLUMNS, out);
    }

    /// The first layer's hand part for `n` hands: `private` holds each hand's first
    /// `ACTIONS_AT` numbers (the cards and the hand features). Used by the range queries
    /// ([`crate::mixture`]): it is the same at every public state of a street.
    pub fn private_part(&self, private: &[f32], n: usize) -> Vec<f32> {
        let h = self.hidden;
        let mut a = vec![0.0f32; n * h];
        linear(
            private,
            n,
            ACTIONS_AT,
            &self.w1_private,
            &vec![0.0; h],
            h,
            &mut a,
        );
        a
    }

    /// The first layer's public part (bias included) for the numbers after the hand's.
    pub fn public_part(&self, public: &[f32]) -> Vec<f32> {
        let h = self.hidden;
        let mut b = vec![0.0f32; h];
        linear(
            public,
            1,
            OBS_LEN - ACTIONS_AT,
            &self.w1_public,
            &self.b1,
            h,
            &mut b,
        );
        b
    }

    /// Logits from the first layer's two parts: hand `i`'s pre-activation is
    /// `private[i] + public`.
    pub fn logits_from_parts(&self, private: &[f32], public: &[f32], n: usize, out: &mut [f32]) {
        let h = self.hidden;
        let mut a = private.to_vec();
        for row in a.chunks_exact_mut(h) {
            for (x, p) in row.iter_mut().zip(public) {
                *x = (*x + p).tanh();
            }
        }
        let mut b = vec![0.0f32; n * h];
        linear(&a, n, h, &self.w2, &self.b2, h, &mut b);
        b.iter_mut().for_each(|x| *x = x.tanh());
        linear(&b, n, h, &self.w3, &self.b3, COLUMNS, out);
    }
}

struct Block {
    ln1_w: Vec<f32>,
    ln1_b: Vec<f32>,
    qkv_w: Vec<f32>,
    qkv_b: Vec<f32>,
    proj_w: Vec<f32>,
    proj_b: Vec<f32>,
    ln2_w: Vec<f32>,
    ln2_b: Vec<f32>,
    ff1_w: Vec<f32>,
    ff1_b: Vec<f32>,
    ff2_w: Vec<f32>,
    ff2_b: Vec<f32>,
}

/// The transformer form: a summary token, a state token, a token per present card and per
/// present action; pre-LayerNorm blocks; the head reads the summary token.
pub struct Tf {
    d: usize,
    ff: usize,
    heads: usize,
    card_w: Vec<f32>,
    card_b: Vec<f32>,
    card_slot: Vec<f32>,
    action_w: Vec<f32>,
    action_b: Vec<f32>,
    action_slot: Vec<f32>,
    state_w: Vec<f32>,
    state_b: Vec<f32>,
    summary: Vec<f32>,
    blocks: Vec<Block>,
    lnf_w: Vec<f32>,
    lnf_b: Vec<f32>,
    out_w: Vec<f32>,
    out_b: Vec<f32>,
}

const LN_EPS: f32 = 1e-5;
/// The state token's input: the state numbers, then the hand features.
pub const STATE_TOKEN_IN: usize = STATE_FEATURES + HAND_FEATURES;

fn layer_norm(x: &[f32], w: &[f32], b: &[f32], out: &mut [f32]) {
    let d = w.len();
    for (row, o) in x.chunks_exact(d).zip(out.chunks_exact_mut(d)) {
        let mean = row.iter().sum::<f32>() / d as f32;
        let var = row.iter().map(|v| (v - mean) * (v - mean)).sum::<f32>() / d as f32;
        let inv = 1.0 / (var + LN_EPS).sqrt();
        for i in 0..d {
            o[i] = (row[i] - mean) * inv * w[i] + b[i];
        }
    }
}

/// GELU, the tanh form (PyTorch's `approximate="tanh"`).
#[inline]
fn gelu(x: f32) -> f32 {
    const C: f32 = 0.797_884_6; // sqrt(2 / pi)
    0.5 * x * (1.0 + (C * (x + 0.044715 * x * x * x)).tanh())
}

impl Tf {
    fn from(mut t: Tensors, heads: usize) -> Result<Tf, String> {
        let d = t.shape("summary")?[0];
        let ff = t.shape("b0.ff1.weight")?[0];
        if heads == 0 || d % heads != 0 {
            return Err(format!("{heads} heads for width {d}"));
        }
        let mut blocks = Vec::new();
        let mut b = 0;
        while t.map.contains_key(&format!("b{b}.ln1.weight")) {
            let p = |s: &str| format!("b{b}.{s}");
            blocks.push(Block {
                ln1_w: t.take(&p("ln1.weight"), &[d])?,
                ln1_b: t.take(&p("ln1.bias"), &[d])?,
                qkv_w: t.take(&p("qkv.weight"), &[3 * d, d])?,
                qkv_b: t.take(&p("qkv.bias"), &[3 * d])?,
                proj_w: t.take(&p("proj.weight"), &[d, d])?,
                proj_b: t.take(&p("proj.bias"), &[d])?,
                ln2_w: t.take(&p("ln2.weight"), &[d])?,
                ln2_b: t.take(&p("ln2.bias"), &[d])?,
                ff1_w: t.take(&p("ff1.weight"), &[ff, d])?,
                ff1_b: t.take(&p("ff1.bias"), &[ff])?,
                ff2_w: t.take(&p("ff2.weight"), &[d, ff])?,
                ff2_b: t.take(&p("ff2.bias"), &[d])?,
            });
            b += 1;
        }
        Ok(Tf {
            d,
            ff,
            heads,
            card_w: t.take("card.weight", &[d, CARD_FEATURES])?,
            card_b: t.take("card.bias", &[d])?,
            card_slot: t.take("card_slot", &[CARD_SLOTS, d])?,
            action_w: t.take("action.weight", &[d, ACTION_FEATURES])?,
            action_b: t.take("action.bias", &[d])?,
            action_slot: t.take("action_slot", &[ACTION_SLOTS, d])?,
            state_w: t.take("state.weight", &[d, STATE_TOKEN_IN])?,
            state_b: t.take("state.bias", &[d])?,
            summary: t.take("summary", &[d])?,
            blocks,
            lnf_w: t.take("ln_f.weight", &[d])?,
            lnf_b: t.take("ln_f.bias", &[d])?,
            out_w: t.take("out.weight", &[COLUMNS, d])?,
            out_b: t.take("out.bias", &[COLUMNS])?,
        })
    }

    fn embed(w: &[f32], b: &[f32], slot: Option<&[f32]>, x: &[f32], out: &mut [f32]) {
        let k = x.len();
        for (j, o) in out.iter_mut().enumerate() {
            let mut s = b[j];
            for (p, &v) in x.iter().enumerate() {
                s += w[j * k + p] * v;
            }
            if let Some(e) = slot {
                s += e[j];
            }
            *o = s;
        }
    }

    fn logits(&self, obs: &[f32], n: usize, out: &mut [f32]) {
        let d = self.d;
        // The tokens of every row, stacked: summary, state, cards, actions.
        let mut starts = Vec::with_capacity(n + 1);
        let mut x: Vec<f32> = Vec::new();
        let mut state_in = [0.0f32; STATE_TOKEN_IN];
        for r in 0..n {
            starts.push(x.len() / d);
            let o = &obs[r * OBS_LEN..(r + 1) * OBS_LEN];
            x.extend_from_slice(&self.summary);
            state_in[..STATE_FEATURES].copy_from_slice(&o[STATE_AT..OBS_LEN]);
            state_in[STATE_FEATURES..].copy_from_slice(&o[HAND_AT..ACTIONS_AT]);
            let at = x.len();
            x.resize(at + d, 0.0);
            Tf::embed(&self.state_w, &self.state_b, None, &state_in, &mut x[at..]);
            for c in 0..CARD_SLOTS {
                let f = &o[CARDS_AT + c * CARD_FEATURES..CARDS_AT + (c + 1) * CARD_FEATURES];
                if f[CARD_FEATURES - 1] == 0.0 {
                    continue;
                }
                let at = x.len();
                x.resize(at + d, 0.0);
                let slot = &self.card_slot[c * d..(c + 1) * d];
                Tf::embed(&self.card_w, &self.card_b, Some(slot), f, &mut x[at..]);
            }
            for a in 0..ACTION_SLOTS {
                let f =
                    &o[ACTIONS_AT + a * ACTION_FEATURES..ACTIONS_AT + (a + 1) * ACTION_FEATURES];
                if f[0] == 0.0 {
                    continue;
                }
                let at = x.len();
                x.resize(at + d, 0.0);
                let slot = &self.action_slot[a * d..(a + 1) * d];
                Tf::embed(&self.action_w, &self.action_b, Some(slot), f, &mut x[at..]);
            }
        }
        let total = x.len() / d;
        starts.push(total);
        let hd = d / self.heads;
        let scale = 1.0 / (hd as f32).sqrt();
        let mut h = vec![0.0f32; total * d];
        let mut qkv = vec![0.0f32; total * 3 * d];
        let mut att = vec![0.0f32; total * d];
        let mut proj = vec![0.0f32; total * d];
        let mut mid = vec![0.0f32; total * self.ff];
        let mut scores = Vec::new();
        // The summary token of each row after the blocks. In the last block only the summary
        // token's output is computed: the head reads it alone, and no other token's output
        // after the last block is used (the same function, less work).
        let mut summ = vec![0.0f32; n * d];
        let last = self.blocks.len().saturating_sub(1);
        if self.blocks.is_empty() {
            for r in 0..n {
                summ[r * d..(r + 1) * d].copy_from_slice(&x[starts[r] * d..(starts[r] + 1) * d]);
            }
        }
        for (bi, blk) in self.blocks.iter().enumerate() {
            let first_only = bi == last;
            layer_norm(&x, &blk.ln1_w, &blk.ln1_b, &mut h);
            linear(&h, total, d, &blk.qkv_w, &blk.qkv_b, 3 * d, &mut qkv);
            for r in 0..n {
                let (s, e) = (starts[r], starts[r + 1]);
                let t = e - s;
                let queries = if first_only { 1 } else { t };
                for head in 0..self.heads {
                    let off = head * hd;
                    scores.clear();
                    scores.resize(queries * t, 0.0f32);
                    for i in 0..queries {
                        let q = &qkv[(s + i) * 3 * d + off..(s + i) * 3 * d + off + hd];
                        let mut max = f32::NEG_INFINITY;
                        for j in 0..t {
                            let k = &qkv[(s + j) * 3 * d + d + off..(s + j) * 3 * d + d + off + hd];
                            let v: f32 = q.iter().zip(k).map(|(a, b)| a * b).sum::<f32>() * scale;
                            scores[i * t + j] = v;
                            max = max.max(v);
                        }
                        let mut sum = 0.0;
                        for j in 0..t {
                            let e = (scores[i * t + j] - max).exp();
                            scores[i * t + j] = e;
                            sum += e;
                        }
                        let o = &mut att[(s + i) * d + off..(s + i) * d + off + hd];
                        o.fill(0.0);
                        for j in 0..t {
                            let w = scores[i * t + j] / sum;
                            let v = &qkv
                                [(s + j) * 3 * d + 2 * d + off..(s + j) * 3 * d + 2 * d + off + hd];
                            for (a, b) in o.iter_mut().zip(v) {
                                *a += w * b;
                            }
                        }
                    }
                }
            }
            if first_only {
                // The summary rows alone: attention output, projection, feed-forward.
                let mut a0 = vec![0.0f32; n * d];
                for r in 0..n {
                    a0[r * d..(r + 1) * d]
                        .copy_from_slice(&att[starts[r] * d..(starts[r] + 1) * d]);
                    summ[r * d..(r + 1) * d]
                        .copy_from_slice(&x[starts[r] * d..(starts[r] + 1) * d]);
                }
                let mut p0 = vec![0.0f32; n * d];
                linear(&a0, n, d, &blk.proj_w, &blk.proj_b, d, &mut p0);
                summ.iter_mut().zip(&p0).for_each(|(a, b)| *a += b);
                let mut h0 = vec![0.0f32; n * d];
                layer_norm(&summ, &blk.ln2_w, &blk.ln2_b, &mut h0);
                let mut mid0 = vec![0.0f32; n * self.ff];
                linear(&h0, n, d, &blk.ff1_w, &blk.ff1_b, self.ff, &mut mid0);
                mid0.iter_mut().for_each(|v| *v = gelu(*v));
                linear(&mid0, n, self.ff, &blk.ff2_w, &blk.ff2_b, d, &mut p0);
                summ.iter_mut().zip(&p0).for_each(|(a, b)| *a += b);
                break;
            }
            linear(&att, total, d, &blk.proj_w, &blk.proj_b, d, &mut proj);
            x.iter_mut().zip(&proj).for_each(|(a, b)| *a += b);
            layer_norm(&x, &blk.ln2_w, &blk.ln2_b, &mut h);
            linear(&h, total, d, &blk.ff1_w, &blk.ff1_b, self.ff, &mut mid);
            mid.iter_mut().for_each(|v| *v = gelu(*v));
            linear(&mid, total, self.ff, &blk.ff2_w, &blk.ff2_b, d, &mut proj);
            x.iter_mut().zip(&proj).for_each(|(a, b)| *a += b);
        }
        let mut normed = vec![0.0f32; n * d];
        layer_norm(&summ, &self.lnf_w, &self.lnf_b, &mut normed);
        linear(&normed, n, d, &self.out_w, &self.out_b, COLUMNS, out);
    }
}

/// A policy network of either form.
pub enum Net {
    Ff(Ff),
    Tf(Tf),
}

impl Net {
    pub fn load(path: &Path) -> Result<Net, String> {
        let bytes = std::fs::read(path).map_err(|e| format!("{}: {e}", path.display()))?;
        Net::from_bytes(&bytes).map_err(|e| format!("{}: {e}", path.display()))
    }

    pub fn from_bytes(bytes: &[u8]) -> Result<Net, String> {
        if bytes.len() < 16 || &bytes[..8] != MAGIC {
            return Err("not a PSNET1 network file".into());
        }
        let hl = u64::from_le_bytes(bytes[8..16].try_into().unwrap()) as usize;
        let header_end = 16 + hl;
        if bytes.len() < header_end {
            return Err("the file is cut short".into());
        }
        let header: Header = serde_json::from_slice(&bytes[16..header_end])
            .map_err(|e| format!("the header: {e}"))?;
        if header.obs_len != OBS_LEN || header.columns != COLUMNS {
            return Err(format!(
                "a network for {} inputs and {} columns; this build has {OBS_LEN} and {COLUMNS}",
                header.obs_len, header.columns
            ));
        }
        let data = &bytes[header_end..];
        let sha = subgame::sha256::sha256_hex(data);
        if sha != header.sha256 {
            return Err(format!(
                "the data's sha256 is {sha}, the header says {}",
                header.sha256
            ));
        }
        let mut map = HashMap::new();
        let mut at = 0;
        for (name, shape) in header.tensors {
            let len: usize = shape.iter().product();
            let end = at + 4 * len;
            if end > data.len() {
                return Err(format!("{name}: the data is cut short"));
            }
            let v: Vec<f32> = data[at..end]
                .chunks_exact(4)
                .map(|c| f32::from_le_bytes(c.try_into().unwrap()))
                .collect();
            map.insert(name, (shape, v));
            at = end;
        }
        if at != data.len() {
            return Err("data beyond the listed tensors".into());
        }
        let t = Tensors { map };
        let net = match header.form.as_str() {
            "ff" => Net::Ff(Ff::from(t)?),
            "tf" => Net::Tf(Tf::from(t, header.heads)?),
            other => return Err(format!("unknown form {other:?}")),
        };
        Ok(net)
    }

    /// The logits (before the legal mask) of `n` observations, `obs` holding `n x OBS_LEN`
    /// numbers; `out` gets `n x COLUMNS`.
    pub fn logits(&self, obs: &[f32], n: usize, out: &mut [f32]) {
        assert_eq!(obs.len(), n * OBS_LEN);
        assert_eq!(out.len(), n * COLUMNS);
        match self {
            Net::Ff(f) => f.logits(obs, n, out),
            Net::Tf(t) => t.logits(obs, n, out),
        }
    }

    /// The policy (softmax over the legal columns) of `n` observations.
    pub fn probs(&self, obs: &[f32], masks: &[bool], n: usize, out: &mut [f32]) {
        self.logits(obs, n, out);
        for (row, m) in out
            .chunks_exact_mut(COLUMNS)
            .zip(masks.chunks_exact(COLUMNS))
        {
            masked_softmax(row, m);
        }
    }

    pub fn form(&self) -> &'static str {
        match self {
            Net::Ff(_) => "ff",
            Net::Tf(_) => "tf",
        }
    }
}

/// Softmax over the entries `mask` allows, in place; the others become 0.
pub fn masked_softmax(row: &mut [f32], mask: &[bool]) {
    let max = row
        .iter()
        .zip(mask)
        .filter(|(_, &m)| m)
        .map(|(&x, _)| x)
        .fold(f32::NEG_INFINITY, f32::max);
    let mut sum = 0.0;
    for (x, &m) in row.iter_mut().zip(mask) {
        if m {
            *x = (*x - max).exp();
            sum += *x;
        } else {
            *x = 0.0;
        }
    }
    for x in row.iter_mut() {
        *x /= sum;
    }
}

/// Writes a network file (tests, and tools that make networks in Rust).
pub fn write_file(
    path: &Path,
    form: &str,
    heads: usize,
    tensors: &[(&str, Vec<usize>, Vec<f32>)],
) -> std::io::Result<()> {
    let mut data = Vec::new();
    for (_, _, v) in tensors {
        for x in v {
            data.extend_from_slice(&x.to_le_bytes());
        }
    }
    let header = serde_json::json!({
        "form": form,
        "obs_len": OBS_LEN,
        "columns": COLUMNS,
        "heads": heads,
        "tensors": tensors.iter().map(|(n, s, _)| (n.to_string(), s.clone())).collect::<Vec<_>>(),
        "sha256": subgame::sha256::sha256_hex(&data),
    });
    let h = serde_json::to_vec(&header).expect("json");
    let mut out = Vec::with_capacity(16 + h.len() + data.len());
    out.extend_from_slice(MAGIC);
    out.extend_from_slice(&(h.len() as u64).to_le_bytes());
    out.extend_from_slice(&h);
    out.extend_from_slice(&data);
    std::fs::write(path, out)
}

#[cfg(test)]
pub(crate) mod tests {
    use super::*;
    use crate::env::Generator;

    fn noise(g: &mut Generator, n: usize, scale: f32) -> Vec<f32> {
        (0..n)
            .map(|_| ((g.next_u64() >> 40) as f32 / (1u64 << 24) as f32 - 0.5) * 2.0 * scale)
            .collect()
    }

    /// A random feed-forward network file.
    pub fn random_ff(path: &Path, seed: u64, hidden: usize) {
        let mut g = Generator(seed);
        let t = vec![
            (
                "l1.weight",
                vec![hidden, OBS_LEN],
                noise(&mut g, hidden * OBS_LEN, 0.1),
            ),
            ("l1.bias", vec![hidden], noise(&mut g, hidden, 0.1)),
            (
                "l2.weight",
                vec![hidden, hidden],
                noise(&mut g, hidden * hidden, 0.1),
            ),
            ("l2.bias", vec![hidden], noise(&mut g, hidden, 0.1)),
            (
                "out.weight",
                vec![COLUMNS, hidden],
                noise(&mut g, COLUMNS * hidden, 0.5),
            ),
            ("out.bias", vec![COLUMNS], noise(&mut g, COLUMNS, 0.1)),
        ];
        write_file(path, "ff", 0, &t).unwrap();
    }

    /// A random transformer file.
    pub fn random_tf(path: &Path, seed: u64) {
        let (d, ff) = (16, 32);
        let mut g = Generator(seed);
        let mut t: Vec<(String, Vec<usize>, Vec<f32>)> = vec![
            (
                "card.weight".into(),
                vec![d, CARD_FEATURES],
                noise(&mut g, d * CARD_FEATURES, 0.3),
            ),
            ("card.bias".into(), vec![d], noise(&mut g, d, 0.1)),
            (
                "card_slot".into(),
                vec![CARD_SLOTS, d],
                noise(&mut g, CARD_SLOTS * d, 0.3),
            ),
            (
                "action.weight".into(),
                vec![d, ACTION_FEATURES],
                noise(&mut g, d * ACTION_FEATURES, 0.3),
            ),
            ("action.bias".into(), vec![d], noise(&mut g, d, 0.1)),
            (
                "action_slot".into(),
                vec![ACTION_SLOTS, d],
                noise(&mut g, ACTION_SLOTS * d, 0.3),
            ),
            (
                "state.weight".into(),
                vec![d, STATE_TOKEN_IN],
                noise(&mut g, d * STATE_TOKEN_IN, 0.3),
            ),
            ("state.bias".into(), vec![d], noise(&mut g, d, 0.1)),
            ("summary".into(), vec![d], noise(&mut g, d, 0.3)),
        ];
        for b in 0..2 {
            for (n, s) in [
                ("ln1.weight", vec![d]),
                ("ln1.bias", vec![d]),
                ("qkv.weight", vec![3 * d, d]),
                ("qkv.bias", vec![3 * d]),
                ("proj.weight", vec![d, d]),
                ("proj.bias", vec![d]),
                ("ln2.weight", vec![d]),
                ("ln2.bias", vec![d]),
                ("ff1.weight", vec![ff, d]),
                ("ff1.bias", vec![ff]),
                ("ff2.weight", vec![d, ff]),
                ("ff2.bias", vec![d]),
            ] {
                let len = s.iter().product();
                let mut v = noise(&mut g, len, 0.3);
                if n.ends_with("ln1.weight") || n.ends_with("ln2.weight") {
                    v.iter_mut().for_each(|x| *x += 1.0);
                }
                t.push((format!("b{b}.{n}"), s, v));
            }
        }
        let mut w = noise(&mut g, d, 0.1);
        w.iter_mut().for_each(|x| *x += 1.0);
        t.push(("ln_f.weight".into(), vec![d], w));
        t.push(("ln_f.bias".into(), vec![d], noise(&mut g, d, 0.1)));
        t.push((
            "out.weight".into(),
            vec![COLUMNS, d],
            noise(&mut g, COLUMNS * d, 0.5),
        ));
        t.push((
            "out.bias".into(),
            vec![COLUMNS],
            noise(&mut g, COLUMNS, 0.1),
        ));
        let refs: Vec<(&str, Vec<usize>, Vec<f32>)> = t
            .iter()
            .map(|(n, s, v)| (n.as_str(), s.clone(), v.clone()))
            .collect();
        write_file(path, "tf", 4, &refs).unwrap();
    }

    fn observations(n: usize) -> Vec<f32> {
        use crate::env::HuEnv;
        use crate::game::HuGame;
        let mut env = HuEnv::new(HuGame::named("hu20").unwrap(), n, 3);
        env.reset();
        let mut all = Vec::new();
        let mut g = Generator(4);
        while env.num_waiting() > 0 {
            let (mut p, mut o, mut m) = (Vec::new(), Vec::new(), Vec::new());
            env.observe(&mut p, &mut o, &mut m);
            all.extend_from_slice(&o);
            let acts: Vec<u32> = m
                .chunks(COLUMNS)
                .map(|row| {
                    let legal: Vec<u32> = (0..COLUMNS as u32)
                        .filter(|&c| row[c as usize] == 1)
                        .collect();
                    legal[(g.next_u64() % legal.len() as u64) as usize]
                })
                .collect();
            env.step(&acts).unwrap();
        }
        all
    }

    /// A batch gives each row what the row alone gives (the transformer's rows have
    /// different numbers of tokens), and the split first layer gives the whole one.
    #[test]
    fn batches_and_split_layers_agree_with_single_rows() {
        let dir = std::env::temp_dir().join(format!("policynet-net-{}", std::process::id()));
        std::fs::create_dir_all(&dir).unwrap();
        let ff = dir.join("ff.psnet");
        let tf = dir.join("tf.psnet");
        random_ff(&ff, 1, 32);
        random_tf(&tf, 2);
        let obs = observations(16);
        let n = obs.len() / OBS_LEN;
        assert!(n > 40);
        for path in [&ff, &tf] {
            let net = Net::load(path).unwrap();
            let mut all = vec![0.0; n * COLUMNS];
            net.logits(&obs, n, &mut all);
            for r in 0..n {
                let mut one = vec![0.0; COLUMNS];
                net.logits(&obs[r * OBS_LEN..(r + 1) * OBS_LEN], 1, &mut one);
                for c in 0..COLUMNS {
                    assert!((one[c] - all[r * COLUMNS + c]).abs() < 1e-5);
                }
            }
            if let Net::Ff(f) = &net {
                for r in 0..n {
                    let o = &obs[r * OBS_LEN..(r + 1) * OBS_LEN];
                    let (a, b) = (
                        f.private_part(&o[..ACTIONS_AT], 1),
                        f.public_part(&o[ACTIONS_AT..]),
                    );
                    let mut split = vec![0.0; COLUMNS];
                    f.logits_from_parts(&a, &b, 1, &mut split);
                    for c in 0..COLUMNS {
                        assert!((split[c] - all[r * COLUMNS + c]).abs() < 1e-5);
                    }
                }
            }
        }
        // A changed byte is caught.
        let mut bytes = std::fs::read(&ff).unwrap();
        let last = bytes.len() - 1;
        bytes[last] ^= 1;
        match Net::from_bytes(&bytes) {
            Err(e) => assert!(e.contains("sha256"), "{e}"),
            Ok(_) => panic!("a changed byte was not caught"),
        }
        std::fs::remove_dir_all(&dir).ok();
    }
}
