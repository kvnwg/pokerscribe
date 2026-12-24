//! Post-processing a strategy for play: thresholding and purification (Ganzfried and
//! Sandholm 2012; Libratus's blueprint was post-processed this way). Phase 8's check A5
//! (`docs/research/runs/phase8/CHECKS.md`) judges them on the six-max blueprint.
//!
//! - **Thresholding** at `at`: every action played with probability under `at` is dropped
//!   and the rest renormalized. The most likely action is always kept.
//! - **Purification**: only the most likely action is kept; actions tied for most likely
//!   share equally (on the stored 16-bit numbers, so ties are exact).
//!
//! Information sets that training never reached (all zeros, played uniformly) are left as
//! they are: the file has nothing to say about them. Each information set is changed on its
//! own, so the result is the same bytes on any number of threads. A file written this way is
//! an ordinary strategy file of the same game, with [`PostProcess`] in its header's `post`;
//! every tool that plays or answers a strategy file (the arena, BR6, the simulator's app
//! seat) takes it as it is.
//!
//! It works on the file's blocks: in a file that shares storage (design B's E4a) a block is a
//! storage group, so a group's information set is rounded once for all its members, and the
//! figures count stored information sets (a group and a bucket), not decision points.

use rayon::prelude::*;
use serde::{Deserialize, Serialize};

use crate::file::{quantize, Layout, StrategyFile, ONE};

/// How a strategy was post-processed. Recorded in the file's header (`post`).
#[derive(Clone, Copy, Debug, PartialEq, Serialize, Deserialize)]
#[serde(tag = "kind", rename_all = "snake_case")]
pub enum PostProcess {
    /// Actions played with probability under `at` dropped, the rest renormalized.
    Threshold { at: f64 },
    /// Only the most likely action (ties share equally).
    Purify,
    /// Not for play: cut down to the play before the flop ([`crate::before_flop`]), number for
    /// number, from the file with the fingerprint `of`.
    BeforeTheFlop { of: u64 },
}

impl PostProcess {
    /// From the command line: `purify`, or `threshold:T` with T a probability in (0, 1).
    pub fn parse(text: &str) -> Result<PostProcess, String> {
        let how = match text.split_once(':') {
            None if text == "purify" => PostProcess::Purify,
            Some(("threshold", at)) => PostProcess::Threshold {
                at: at
                    .parse()
                    .map_err(|_| format!("threshold:{at}: not a number"))?,
            },
            _ => {
                return Err(format!(
                    "{text:?}: purify, or threshold:T with T between 0 and 1"
                ))
            }
        };
        how.check()?;
        Ok(how)
    }

    /// A threshold must be a probability strictly between 0 and 1. A cut makes another file
    /// ([`crate::before_flop::cut`]), so it isn't done in place.
    pub fn check(&self) -> Result<(), String> {
        match *self {
            PostProcess::Threshold { at } if !(at > 0.0 && at < 1.0) => {
                Err(format!("a threshold is between 0 and 1, not {at}"))
            }
            PostProcess::BeforeTheFlop { .. } => Err("a cut makes another file: before_flop::cut".into()),
            _ => Ok(()),
        }
    }

    /// Applies to one information set's stored numbers (summing to [`ONE`], or all 0). Returns
    /// how far it moved them: the total variation distance, 0 when nothing changed.
    pub fn apply(&self, stored: &mut [u16], weights: &mut Vec<f64>, out: &mut Vec<u16>) -> f64 {
        let sum: u64 = stored.iter().map(|&q| q as u64).sum();
        if sum == 0 {
            return 0.0;
        }
        let max = *stored.iter().max().expect("an information set has actions");
        weights.clear();
        match *self {
            PostProcess::Threshold { at } => {
                let floor = at * sum as f64;
                weights.extend(stored.iter().map(|&q| {
                    if q == max || q as f64 >= floor {
                        q as f64
                    } else {
                        0.0
                    }
                }));
                if weights
                    .iter()
                    .zip(stored.iter())
                    .all(|(&w, &q)| w == q as f64)
                {
                    return 0.0;
                }
            }
            PostProcess::Purify => {
                weights.extend(stored.iter().map(|&q| if q == max { 1.0 } else { 0.0 }));
            }
            PostProcess::BeforeTheFlop { .. } => return 0.0,
        }
        out.clear();
        out.resize(stored.len(), 0);
        quantize(weights, out);
        if out.as_slice() == &*stored {
            return 0.0;
        }
        let moved = stored
            .iter()
            .zip(out.iter())
            .map(|(&a, &b)| (a as f64 / sum as f64 - b as f64 / ONE as f64).abs())
            .sum::<f64>()
            / 2.0;
        stored.copy_from_slice(out);
        moved
    }
}

/// What post-processing changed, over the whole file and by street (0 preflop to 3 river).
#[derive(Clone, Debug, Default, PartialEq, Serialize)]
pub struct PostStats {
    /// Information sets reached in training (not all zeros).
    pub visited: u64,
    /// Of those, the ones whose numbers changed.
    pub changed: u64,
    /// The total variation distance moved, summed over the visited information sets.
    pub moved: f64,
}

impl PostStats {
    fn add(&mut self, other: &PostStats) {
        self.visited += other.visited;
        self.changed += other.changed;
        self.moved += other.moved;
    }

    /// The mean distance moved over the visited information sets.
    pub fn mean_moved(&self) -> f64 {
        if self.visited > 0 {
            self.moved / self.visited as f64
        } else {
            0.0
        }
    }
}

impl StrategyFile {
    /// Post-processes every stored information set of the strategy (laid out by `layout`, from
    /// [`StrategyFile::check_game`]; a storage group's once for all its members) and records
    /// `how` in the header. Refused if the file was
    /// post-processed already, or `how` isn't valid. Returns the whole file's figures and each
    /// street's, the same on any number of threads.
    pub fn post_process(
        &mut self,
        layout: &Layout,
        how: PostProcess,
    ) -> Result<(PostStats, [PostStats; 4]), String> {
        how.check()?;
        if let Some(before) = self.header.post {
            return Err(format!(
                "the strategy was post-processed already ({before:?})"
            ));
        }
        if layout.slots() != self.probs.len() as u64 {
            return Err(format!(
                "{} probabilities for a layout of {} slots",
                self.probs.len(),
                layout.slots()
            ));
        }
        // Blocks in fixed spans, each span's figures added in span order: the same figures on
        // any number of threads.
        const SPAN: usize = 1024;
        let blocks = layout.len();
        let spans = blocks.div_ceil(SPAN);
        let mut parts: Vec<(usize, &mut [u16])> = Vec::with_capacity(spans);
        let mut rest: &mut [u16] = &mut self.probs;
        let mut at = 0usize;
        for g in 0..spans {
            let end = if g + 1 < spans {
                layout.block_start(((g + 1) * SPAN) as u32, 0)
            } else {
                layout.slots() as usize
            };
            let (part, tail) = std::mem::take(&mut rest).split_at_mut(end - at);
            parts.push((g, part));
            rest = tail;
            at = end;
        }
        let figures: Vec<[PostStats; 4]> = parts
            .into_par_iter()
            .map_init(
                || (Vec::new(), Vec::new()),
                |(weights, out), (g, part)| {
                    let mut streets: [PostStats; 4] = Default::default();
                    let base = layout.block_start((g * SPAN) as u32, 0);
                    for block in (g * SPAN..((g + 1) * SPAN).min(blocks)).map(|b| b as u32) {
                        let n = layout.block_actions(block);
                        let s = &mut streets[layout.block_street(block)];
                        let start = layout.block_start(block, 0) - base;
                        let len = layout.block_buckets(block) as usize * n;
                        for set in part[start..start + len].chunks_exact_mut(n) {
                            if set.iter().all(|&q| q == 0) {
                                continue;
                            }
                            s.visited += 1;
                            let moved = how.apply(set, weights, out);
                            if moved > 0.0 {
                                s.changed += 1;
                                s.moved += moved;
                            }
                        }
                    }
                    streets
                },
            )
            .collect();
        let mut streets: [PostStats; 4] = Default::default();
        for f in &figures {
            for (s, x) in streets.iter_mut().zip(f.iter()) {
                s.add(x);
            }
        }
        let mut all = PostStats::default();
        for s in &streets {
            all.add(s);
        }
        self.header.post = Some(how);
        Ok((all, streets))
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn set(probs: &[f64]) -> Vec<u16> {
        let mut out = vec![0u16; probs.len()];
        quantize(probs, &mut out);
        out
    }

    fn run(how: PostProcess, stored: &[u16]) -> (Vec<u16>, f64) {
        let mut s = stored.to_vec();
        let moved = how.apply(&mut s, &mut Vec::new(), &mut Vec::new());
        (s, moved)
    }

    #[test]
    fn thresholding_drops_rare_actions_and_renormalizes() {
        let stored = set(&[0.05, 0.60, 0.35]);
        let (out, moved) = run(PostProcess::Threshold { at: 0.10 }, &stored);
        assert_eq!(out[0], 0);
        assert_eq!(out.iter().map(|&q| q as u32).sum::<u32>(), ONE);
        let p1 = out[1] as f64 / ONE as f64;
        assert!((p1 - 0.60 / 0.95).abs() < 1e-4, "{p1}");
        assert!((moved - 0.05).abs() < 1e-4, "{moved}");
        // Nothing under the threshold: the numbers stay exactly as they were.
        let (same, moved) = run(PostProcess::Threshold { at: 0.05 }, &set(&[0.10, 0.90]));
        assert_eq!(same, set(&[0.10, 0.90]));
        assert_eq!(moved, 0.0);
    }

    #[test]
    fn the_most_likely_action_is_always_kept() {
        // Every action under the threshold: the most likely stays, alone.
        let stored = set(&[0.3, 0.3, 0.4]);
        let (out, _) = run(PostProcess::Threshold { at: 0.5 }, &stored);
        assert_eq!(out, vec![0, 0, ONE as u16]);
    }

    #[test]
    fn purification_keeps_the_most_likely_and_splits_ties() {
        let (out, moved) = run(PostProcess::Purify, &set(&[0.2, 0.5, 0.3]));
        assert_eq!(out, vec![0, ONE as u16, 0]);
        assert!((moved - 0.5).abs() < 1e-4);
        let (out, _) = run(PostProcess::Purify, &[100, 32_000, 32_000, 1_435]);
        assert_eq!(out[0], 0);
        assert_eq!(out[3], 0);
        assert!(out[1].abs_diff(out[2]) <= 1, "{out:?}");
        assert_eq!(out.iter().map(|&q| q as u32).sum::<u32>(), ONE);
        // Already pure: unchanged.
        let (out, moved) = run(PostProcess::Purify, &[0, ONE as u16]);
        assert_eq!(out, vec![0, ONE as u16]);
        assert_eq!(moved, 0.0);
    }

    #[test]
    fn unreached_sets_stay_uniform() {
        for how in [PostProcess::Purify, PostProcess::Threshold { at: 0.2 }] {
            let (out, moved) = run(how, &[0, 0, 0]);
            assert_eq!(out, vec![0, 0, 0]);
            assert_eq!(moved, 0.0);
        }
    }

    #[test]
    fn the_command_line_names_parse() {
        assert_eq!(PostProcess::parse("purify"), Ok(PostProcess::Purify));
        assert_eq!(
            PostProcess::parse("threshold:0.15"),
            Ok(PostProcess::Threshold { at: 0.15 })
        );
        for bad in [
            "threshold:0",
            "threshold:1",
            "threshold:x",
            "pure",
            "threshold",
        ] {
            assert!(PostProcess::parse(bad).is_err(), "{bad}");
        }
        let json = serde_json::to_string(&PostProcess::Threshold { at: 0.1 }).unwrap();
        assert_eq!(json, r#"{"kind":"threshold","at":0.1}"#);
        assert_eq!(
            serde_json::to_string(&PostProcess::Purify).unwrap(),
            r#"{"kind":"purify"}"#
        );
    }
}
