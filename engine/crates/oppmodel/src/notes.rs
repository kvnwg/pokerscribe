//! Notes a person can read (plan, section 1.3), generated from the model's state by fixed
//! templates: no language model, so nothing about a player leaves the machine. Decisions
//! never read them.
//!
//! A note is about one dense class node (L0 to L4) and one feature: the direction of θ for
//! that node's situations (the node's `y`, its posterior from the tree), with the posterior
//! probability of that direction and the node's effective sample. **Confident**: probability at least
//! 0.95 and an effective sample of at least 30; **some evidence**: 0.80 and 10; else no
//! note. A deviation smaller than `min_effect` gets no note. The fold and aggression notes
//! quote the player's frequency beside what solid play would do with the same hands in the
//! same spots (from the counts kept beside each node), and are written only when the two
//! agree with θ's direction; so are the bluffing and trapping notes, from the hands shown at
//! showdowns, once any were shown (a note never quotes evidence that reads the other way). Image notes are about the image coefficients, change notes about
//! the change detector's declared changes.

use serde::Serialize;

use crate::changes::SIGNAL_NAMES;
use crate::class::{dense_parent, node_label, Facing, Format, NodeLabel, DENSE_LEVELS, FEATURES};
use crate::config::{ModelConfig, NoteConfig};
use crate::model::{tally, ImageNode, Node, PlayerModel};

#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash, PartialOrd, Ord, Serialize)]
pub enum NoteKey {
    /// A dense class node and a feature.
    Class { node: u32, feature: u8 },
    /// An image coefficient (0 bluffs seen, 1 aggression seen) and a feature.
    Image { image: u8, feature: u8 },
    /// A declared change, by the hand it was estimated to happen.
    Change { at: u32 },
}

#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize)]
pub enum Confidence {
    Confident,
    SomeEvidence,
}

impl Confidence {
    pub fn word(self) -> &'static str {
        match self {
            Confidence::Confident => "confident",
            Confidence::SomeEvidence => "some evidence",
        }
    }
}

#[derive(Clone, Debug, Serialize)]
pub struct Note {
    pub key: NoteKey,
    /// +1 or -1: the sign of the number (for a change note, +1).
    pub direction: i8,
    pub confidence: Confidence,
    /// The posterior probability of the direction.
    pub p: f64,
    /// The effective sample behind it.
    pub n_eff: f64,
    /// θ, the size of the deviation.
    pub effect: f64,
    pub text: String,
}

pub const FEATURE_NAMES: [&str; FEATURES] = ["aggression", "folding", "bluffing", "trapping", "size", "size tell"];

/// The standard normal distribution function (Abramowitz and Stegun 7.1.26, error under
/// 1.5e-7).
pub fn normal_cdf(x: f64) -> f64 {
    let z = x.abs() / std::f64::consts::SQRT_2;
    let t = 1.0 / (1.0 + 0.327_591_1 * z);
    let poly = t * (0.254_829_592 + t * (-0.284_496_736 + t * (1.421_413_741 + t * (-1.453_152_027 + t * 1.061_405_429))));
    let erf = 1.0 - poly * (-z * z).exp();
    if x >= 0.0 {
        0.5 * (1.0 + erf)
    } else {
        0.5 * (1.0 - erf)
    }
}

/// The share of a dense node's counts still in force now (forgetting since its last update).
fn kept_share(model: &PlayerModel, node: &Node) -> f32 {
    let dt = model.hands.saturating_sub(node.last_hand);
    (model.ln_rho * dt as f32).exp()
}

/// An image node brought to now on a copy.
fn image_now(model: &PlayerModel, cfg: &ModelConfig, node: &ImageNode) -> ImageNode {
    let mut n = *node;
    let dt = model.hands.saturating_sub(n.last_hand);
    if dt > 0 {
        n.scale((model.ln_rho as f64 * dt as f64).exp(), cfg.tau_image, false);
    }
    n
}

fn where_phrase(format: Format, label: &NodeLabel) -> String {
    let mut parts: Vec<String> = Vec::new();
    if let Some(s) = label.street {
        parts.push(["before the flop", "on the flop", "on the turn", "on the river"][s as usize].to_string());
    }
    if let Some(f) = label.facing {
        parts.push(
            match f {
                Facing::First => "first to act",
                Facing::CheckedTo => "when checked to",
                Facing::Bet => "facing a bet",
                Facing::Raise => "facing a raise",
            }
            .to_string(),
        );
    }
    if let Some(p) = label.pot_type {
        let pot = ["in limped pots", "in single-raised pots", "in 3-bet pots", "in 4-bet pots"][p as usize];
        let players = match label.multiway {
            Some(true) => " with three or more players",
            _ => "",
        };
        parts.push(format!("{pot}{players}"));
    }
    if let Some(p) = label.position {
        parts.push(
            match format {
                Format::HeadsUp => ["out of position", "in position"][p as usize],
                Format::SixMax => ["in early position", "in middle position", "in late position", "in the blinds"][p as usize],
            }
            .to_string(),
        );
    }
    if let Some(d) = label.depth {
        parts.push(
            ["under 25 big blinds deep", "25 to 60 big blinds deep", "60 to 150 big blinds deep", "over 150 big blinds deep"]
                [d as usize]
                .to_string(),
        );
    }
    if parts.is_empty() {
        "overall".to_string()
    } else {
        parts.join(", ")
    }
}

fn pct(x: f64) -> String {
    format!("{:.0}%", 100.0 * x)
}

/// Every note the model supports now, in no particular order (see [`page`] for the page).
pub fn notes(model: &PlayerModel, cfg: &ModelConfig, nc: &NoteConfig) -> Vec<Note> {
    let format = model.format;
    let mut out = Vec::new();
    let start = format.level_start();
    // Every dense node's posterior.
    let total = model.dense.len();
    let post = model.dense_posteriors();
    let mut theta = vec![[0.0f64; FEATURES]; total];
    let mut var = vec![[0.0f64; FEATURES]; total];
    let mut n_eff = vec![0.0f64; total];
    let mut factor = vec![1.0f32; total];
    for i in 0..total {
        theta[i] = post[i].0;
        var[i] = std::array::from_fn(|k| post[i].1[k][k]);
        factor[i] = kept_share(model, &model.dense[i]);
        n_eff[i] = (model.dense[i].n_eff * factor[i]) as f64;
    }
    let _ = start;
    for i in 0..total {
        if n_eff[i] < nc.some_n {
            continue;
        }
        let label = node_label(format, i);
        let t = &model.tallies[i].v;
        let tl = |k: usize| (t[k] * factor[i]) as f64;
        for f in 0..FEATURES {
            if f == 1 && label.facing.is_some_and(|x| !x.facing_bet()) {
                continue; // no fold on offer there
            }
            if f == 1 && tl(tally::FACED) < nc.some_n {
                continue;
            }
            if f != 1 && tl(tally::RAISE_OFFERED) < nc.some_n {
                continue;
            }
            let th = theta[i][f];
            let sd = var[i][f].sqrt();
            if th.abs() < nc.min_effect || !sd.is_finite() {
                continue;
            }
            let p = normal_cdf(th.abs() / sd.max(1e-12));
            let confidence = if p >= nc.confident_p && n_eff[i] >= nc.confident_n {
                Confidence::Confident
            } else if p >= nc.some_p && n_eff[i] >= nc.some_n {
                Confidence::SomeEvidence
            } else {
                continue;
            };
            let dir: i8 = if th > 0.0 { 1 } else { -1 };
            let where_ = where_phrase(format, &label);
            let text = match f {
                0 => {
                    let (n, obs, solid) = (tl(tally::RAISE_OFFERED), tl(tally::RAISES), tl(tally::RAISES_SOLID));
                    if (obs - solid) * th <= 0.0 {
                        continue;
                    }
                    format!(
                        "Bets and raises {} than solid play {where_}: {} where solid play would {} ({:.0} times; {})",
                        if dir > 0 { "more" } else { "less" },
                        pct(obs / n),
                        pct(solid / n),
                        n,
                        confidence.word()
                    )
                }
                1 => {
                    let (n, obs, solid) = (tl(tally::FACED), tl(tally::FOLDS), tl(tally::FOLDS_SOLID));
                    if (obs - solid) * th <= 0.0 {
                        continue;
                    }
                    format!(
                        "Folds {} {where_}: folds {} where solid play folds {} ({:.0} times; {})",
                        if dir > 0 { "too much" } else { "too little" },
                        pct(obs / n),
                        pct(solid / n),
                        n,
                        confidence.word()
                    )
                }
                2 => {
                    let shown = tl(tally::SHOWN_RAISES);
                    let (weak, solid) = (tl(tally::SHOWN_RAISES_WEAK), tl(tally::SHOWN_RAISES_WEAK_SOLID));
                    if shown >= 1.0 && (weak - solid) * th <= 0.0 {
                        continue; // the hands shown read the other way
                    }
                    let extra = if shown >= 1.0 {
                        format!(
                            ": of {:.0} bets shown, {:.0} were weak hands, where solid play would show about {:.0}",
                            shown, weak, solid
                        )
                    } else {
                        String::new()
                    };
                    format!(
                        "Bluffs {} than solid play {where_}{extra} ({})",
                        if dir > 0 { "more" } else { "less" },
                        confidence.word()
                    )
                }
                3 => {
                    let shown = tl(tally::SHOWN_STRONG);
                    let (raised, solid) = (tl(tally::SHOWN_STRONG_RAISED), tl(tally::SHOWN_STRONG_RAISED_SOLID));
                    if shown >= 1.0 && (solid - raised) * th <= 0.0 {
                        continue; // the hands shown read the other way
                    }
                    let extra = if shown >= 1.0 {
                        format!(
                            ": of {:.0} strong hands shown, bet or raised {:.0}, where solid play would about {:.0}",
                            shown, raised, solid
                        )
                    } else {
                        String::new()
                    };
                    if dir > 0 {
                        format!("Checks or calls its strongest hands more than solid play {where_}{extra} ({})", confidence.word())
                    } else {
                        format!("Bets its strongest hands more than solid play {where_}{extra} ({})", confidence.word())
                    }
                }
                4 => format!(
                    "Chooses {} bet sizes than solid play {where_} ({})",
                    if dir > 0 { "bigger" } else { "smaller" },
                    confidence.word()
                ),
                _ => {
                    let big = tl(tally::SHOWN_BIG);
                    let extra = if big >= 1.0 {
                        format!(": {:.0} of {:.0} big bets shown were strong hands", tl(tally::SHOWN_BIG_STRONG), big)
                    } else {
                        String::new()
                    };
                    format!(
                        "Big bets mean {} {where_}{extra} ({})",
                        if dir > 0 { "strength" } else { "weakness" },
                        confidence.word()
                    )
                }
            };
            out.push(Note {
                key: NoteKey::Class {
                    node: i as u32,
                    feature: f as u8,
                },
                direction: dir,
                confidence,
                p,
                n_eff: n_eff[i],
                effect: th,
                text,
            });
        }
    }
    // Image notes: how they react to what they saw of us.
    for (j, node) in model.image.nodes.iter().enumerate() {
        let node = image_now(model, cfg, node);
        let v = node.variances();
        let n = node.n_eff as f64;
        for f in [0usize, 1] {
            let th = node.mean[f] as f64;
            // The coefficient multiplies a feature of size up to about 1.
            if th.abs() < nc.min_effect || n < nc.some_n {
                continue;
            }
            let p = normal_cdf(th.abs() / v[f].sqrt().max(1e-12));
            let confidence = if p >= nc.confident_p && n >= nc.confident_n {
                Confidence::Confident
            } else if p >= nc.some_p {
                Confidence::SomeEvidence
            } else {
                continue;
            };
            let dir: i8 = if th > 0.0 { 1 } else { -1 };
            let seen = ["seeing us bluff", "seeing us bet and raise more than usual"][j];
            let what = match (f, dir > 0) {
                (0, true) => "bets and raises more",
                (0, false) => "bets and raises less",
                (_, true) => "folds more to our bets",
                (_, false) => "calls our bets more",
            };
            out.push(Note {
                key: NoteKey::Image {
                    image: j as u8,
                    feature: f as u8,
                },
                direction: dir,
                confidence,
                p,
                n_eff: n,
                effect: th,
                text: format!("After {seen}, {what} ({})", confidence.word()),
            });
        }
    }
    // Change notes.
    for c in &model.detector.changes {
        let ago = model.hands.saturating_sub(c.at);
        let mut best = None;
        for s in 0..SIGNAL_NAMES.len() {
            let (a, b) = (c.after[s] as f64, c.before[s] as f64);
            if a.is_finite() && b.is_finite() {
                let d = (a - b).abs();
                if best.is_none_or(|(_, x)| d > x) {
                    best = Some((s, d));
                }
            }
        }
        let detail = match best {
            Some((s, _)) => format!(
                ": {} {} (about {}, was {})",
                if c.after[s] > c.before[s] { "more often" } else { "less often" },
                SIGNAL_NAMES[s],
                pct(c.after[s] as f64),
                pct(c.before[s] as f64)
            ),
            None => String::new(),
        };
        out.push(Note {
            key: NoteKey::Change { at: c.at },
            direction: 1,
            confidence: Confidence::SomeEvidence,
            p: 0.0,
            n_eff: 0.0,
            effect: 0.0,
            text: format!("Changed about {ago} hands ago{detail}"),
        });
    }
    out
}

/// The note page for a player: a header, the notes (confident first, then by evidence; a
/// note repeating a shown note of an ancestor in the same direction is left out) and the
/// situations with too few hands yet.
pub fn page(model: &PlayerModel, cfg: &ModelConfig, nc: &NoteConfig, title: &str) -> String {
    let format = model.format;
    let mut all = notes(model, cfg, nc);
    all.sort_by(|a, b| {
        (a.confidence != Confidence::Confident)
            .cmp(&(b.confidence != Confidence::Confident))
            .then(b.n_eff.total_cmp(&a.n_eff))
    });
    let shown = model.dense[0].showdowns;
    let mut text = format!(
        "{title}: {} hands seen, {} shown down. Recent hands count most.\n",
        model.hands, shown
    );
    let mut kept: Vec<(u32, u8, i8)> = Vec::new();
    for note in all.iter().filter(|n| matches!(n.key, NoteKey::Change { .. })) {
        text.push_str(&format!("- {}.\n", note.text));
    }
    for note in &all {
        match note.key {
            NoteKey::Class { node, feature } => {
                let mut up = dense_parent(format, node as usize);
                let mut repeated = false;
                while let Some(p) = up {
                    if kept.contains(&(p as u32, feature, note.direction)) {
                        repeated = true;
                        break;
                    }
                    up = dense_parent(format, p);
                }
                if repeated {
                    continue;
                }
                kept.push((node, feature, note.direction));
                text.push_str(&format!("- {}.\n", note.text));
            }
            NoteKey::Image { .. } => text.push_str(&format!("- {}.\n", note.text)),
            NoteKey::Change { .. } => {}
        }
    }
    // Too few hands yet: streets and what is faced, below "some evidence".
    let start = format.level_start();
    let mut thin = Vec::new();
    for i in start[1]..start[3] {
        let node = &model.dense[i];
        if node.n_eff * kept_share(model, node) < nc.some_n as f32 {
            thin.push(where_phrase(format, &node_label(format, i)));
        }
    }
    if !thin.is_empty() {
        let shown: Vec<String> = thin.into_iter().take(8).collect();
        text.push_str(&format!("- Too few hands yet: {}.\n", shown.join("; ")));
    }
    let _ = DENSE_LEVELS;
    text
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::linalg::sym_index;

    /// A player whose L0 number for `feature` is `value`, known well (posterior sd 0.1), seen
    /// raising 100 times, and whose L0 counts are `counts` (index, value).
    fn player(feature: usize, value: f32, counts: &[(usize, f32)]) -> PlayerModel {
        let cfg = ModelConfig::default();
        let mut m = PlayerModel::new(Format::HeadsUp, &cfg, [0.0; FEATURES]);
        m.hands = 500;
        let node = &mut m.dense[0];
        node.last_hand = 500;
        node.decisions = 200;
        node.n_eff = 200.0;
        node.a = [0.0; crate::linalg::SYM];
        for f in 0..FEATURES {
            node.a[sym_index(f, f)] = 0.01;
        }
        node.b[feature] = value;
        let t = &mut m.tallies[0].v;
        t[tally::RAISE_OFFERED] = 100.0;
        for &(k, v) in counts {
            t[k] = v;
        }
        m
    }

    fn note_on(m: &PlayerModel, feature: u8) -> Option<Note> {
        let cfg = ModelConfig::default();
        notes(m, &cfg, &NoteConfig::default())
            .into_iter()
            .find(|n| n.key == NoteKey::Class { node: 0, feature })
    }

    #[test]
    fn a_bluffing_or_trapping_note_never_quotes_hands_shown_that_read_the_other_way() {
        // θ says "bluffs more"; the bets shown had fewer weak hands than solid play's would.
        let against = [(tally::SHOWN_RAISES, 40.0), (tally::SHOWN_RAISES_WEAK, 2.0), (tally::SHOWN_RAISES_WEAK_SOLID, 10.0)];
        assert!(note_on(&player(2, 1.0, &against), 2).is_none());
        // The same hands with more weak ones: the note, with them.
        let with = [(tally::SHOWN_RAISES, 40.0), (tally::SHOWN_RAISES_WEAK, 18.0), (tally::SHOWN_RAISES_WEAK_SOLID, 10.0)];
        let n = note_on(&player(2, 1.0, &with), 2).expect("a bluffing note");
        assert!(n.text.starts_with("Bluffs more") && n.text.contains("18 were weak"), "{}", n.text);
        // No hands shown: the note from θ alone.
        assert!(note_on(&player(2, 1.0, &[]), 2).is_some());
        // θ says "bets its strongest hands more" (trapping negative); the strong hands shown
        // were bet less often than solid play would.
        let against = [(tally::SHOWN_STRONG, 30.0), (tally::SHOWN_STRONG_RAISED, 5.0), (tally::SHOWN_STRONG_RAISED_SOLID, 20.0)];
        assert!(note_on(&player(3, -1.0, &against), 3).is_none());
        let with = [(tally::SHOWN_STRONG, 30.0), (tally::SHOWN_STRONG_RAISED, 27.0), (tally::SHOWN_STRONG_RAISED_SOLID, 20.0)];
        let n = note_on(&player(3, -1.0, &with), 3).expect("a trapping note");
        assert!(n.text.starts_with("Bets its strongest hands more"), "{}", n.text);
    }
}
