//! ABR6's policy network, read from the file the trainer writes (`tools/abr6/train.py`,
//! `policy_json`): dense layers with tanh between them and none after the last, giving one
//! logit a column. The forward pass is in float64 from the network's float32 weights; it
//! agrees with PyTorch's to about 1e-6 in the probabilities (tested from Python,
//! `tools/abr6/tests/test_abr6.py`).

use std::path::Path;

use serde::Deserialize;

/// The policy file's format name.
pub const FORMAT: &str = "pokerscribe-abr6-policy/1";

#[derive(Clone, Debug, Deserialize)]
struct LayerFile {
    rows: usize,
    cols: usize,
    weights: Vec<f64>,
    bias: Vec<f64>,
}

#[derive(Clone, Debug, Deserialize)]
struct PolicyFile {
    format: String,
    activation: String,
    layers: Vec<LayerFile>,
    #[serde(default)]
    features: Option<String>,
    #[serde(default)]
    tensor_len: Option<usize>,
    #[serde(default)]
    grid: Option<String>,
    #[serde(default)]
    against: Option<String>,
}

/// One dense layer: `rows` outputs, `cols` inputs, row-major weights.
#[derive(Clone, Debug)]
pub struct Layer {
    pub rows: usize,
    pub cols: usize,
    pub weights: Vec<f64>,
    pub bias: Vec<f64>,
}

/// A policy network and what its file says it was trained on.
#[derive(Clone, Debug)]
pub struct Mlp {
    pub layers: Vec<Layer>,
    /// The features' version it reads (`crate::features::FEATURES`), when written.
    pub features: Option<String>,
    /// The grid it was trained on, when written.
    pub grid: Option<String>,
    /// The target it was trained against, when written.
    pub against: Option<String>,
}

impl Mlp {
    pub fn from_json(text: &str) -> Result<Mlp, String> {
        let f: PolicyFile = serde_json::from_str(text).map_err(|e| e.to_string())?;
        if f.format != FORMAT {
            return Err(format!(
                "a policy file of format {:?}, not {FORMAT:?}",
                f.format
            ));
        }
        if f.activation != "tanh" {
            return Err(format!("activation {:?}: only tanh is read", f.activation));
        }
        if f.layers.is_empty() {
            return Err("no layers".into());
        }
        let mut layers = Vec::new();
        for (i, l) in f.layers.into_iter().enumerate() {
            if l.weights.len() != l.rows * l.cols || l.bias.len() != l.rows {
                return Err(format!("layer {i}: sizes don't match"));
            }
            if let Some(prev) = layers.last() {
                let prev: &Layer = prev;
                if prev.rows != l.cols {
                    return Err(format!(
                        "layer {i}: {} inputs after {} outputs",
                        l.cols, prev.rows
                    ));
                }
            }
            layers.push(Layer {
                rows: l.rows,
                cols: l.cols,
                weights: l.weights,
                bias: l.bias,
            });
        }
        if let Some(t) = f.tensor_len {
            if t != layers[0].cols {
                return Err(format!(
                    "tensor_len {t} but the first layer reads {}",
                    layers[0].cols
                ));
            }
        }
        Ok(Mlp {
            layers,
            features: f.features,
            grid: f.grid,
            against: f.against,
        })
    }

    pub fn load(path: &Path) -> Result<Mlp, String> {
        let text = std::fs::read_to_string(path).map_err(|e| format!("{}: {e}", path.display()))?;
        Mlp::from_json(&text).map_err(|e| format!("{}: {e}", path.display()))
    }

    /// Inputs read.
    pub fn inputs(&self) -> usize {
        self.layers[0].cols
    }

    /// Outputs (columns).
    pub fn outputs(&self) -> usize {
        self.layers.last().unwrap().rows
    }

    /// The logits for `x`.
    pub fn logits(&self, x: &[f32]) -> Vec<f64> {
        assert_eq!(x.len(), self.inputs());
        let mut h: Vec<f64> = x.iter().map(|&v| v as f64).collect();
        let last = self.layers.len() - 1;
        for (i, l) in self.layers.iter().enumerate() {
            let mut y = l.bias.clone();
            for (r, yr) in y.iter_mut().enumerate() {
                let w = &l.weights[r * l.cols..(r + 1) * l.cols];
                let mut acc = 0.0;
                for (a, b) in w.iter().zip(&h) {
                    acc += a * b;
                }
                *yr += acc;
            }
            if i < last {
                y.iter_mut().for_each(|v| *v = v.tanh());
            }
            h = y;
        }
        h
    }

    /// The policy's probabilities over the columns, `legal[c]` false masked to 0.
    pub fn probs(&self, x: &[f32], legal: &[bool]) -> Vec<f64> {
        let z = self.logits(x);
        assert_eq!(legal.len(), z.len());
        let max = z
            .iter()
            .zip(legal)
            .filter(|(_, &l)| l)
            .map(|(v, _)| *v)
            .fold(f64::NEG_INFINITY, f64::max);
        let mut p: Vec<f64> = z
            .iter()
            .zip(legal)
            .map(|(v, &l)| if l { (v - max).exp() } else { 0.0 })
            .collect();
        let sum: f64 = p.iter().sum();
        p.iter_mut().for_each(|v| *v /= sum);
        p
    }
}
