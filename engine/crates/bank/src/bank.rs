//! Building the bank from candidate spots, and reading it back.
//!
//! The bank keeps, for each stratum (the mistake's class, the street, the players in the
//! hand), up to its quota of spots where the play the spot was found with loses more than
//! the spot's tolerance, and by more than twice the reference's value drift (so a longer
//! solve would still call it a mistake): a known mistake, as the bank's regression tests
//! need. Candidates are
//! solved in the order they were found, and at most `tries` of each stratum's, so the bank is
//! the same for the same candidates. What every solve gave, kept or not, is reported: the
//! share of each kind of decision that is a mistake is a finding in itself.

use std::path::{Path, PathBuf};

use nlhe::Street;

use crate::evloss::{recorded_loss, reference_loss, Loss};
use crate::reference::{self, Settings};
use crate::spot::{round_to, Class, Spot};

/// Where the bank's files are (`data/spot_bank/` at the repository's root).
pub fn bank_dir() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join("../../../data/spot_bank")
}

/// A stratum and how many of its spots to keep.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct Quota {
    pub class: Class,
    pub street: Street,
    pub players: usize,
    pub keep: usize,
}

impl Quota {
    pub fn matches(&self, spot: &Spot) -> bool {
        spot.class == self.class && spot.street() == self.street && spot.players() == self.players
    }

    pub fn name(&self) -> String {
        format!(
            "{}:{}{}",
            self.class.name(),
            street_letter(self.street),
            self.players
        )
    }
}

pub fn street_letter(s: Street) -> char {
    match s {
        Street::Turn => 't',
        Street::River => 'r',
        Street::Flop => 'f',
        Street::Preflop => 'p',
    }
}

/// Quotas as `class:street players=keep`, comma separated: `all-in-read:r2=8,off-tree:t2=6`.
pub fn parse_quotas(text: &str) -> Result<Vec<Quota>, String> {
    text.split(',')
        .map(|item| {
            let bad = || format!("not a quota: {item:?} (class:r2=8)");
            let (name, keep) = item.trim().split_once('=').ok_or_else(bad)?;
            let (class, stratum) = name.split_once(':').ok_or_else(bad)?;
            let class = Class::named(class).ok_or_else(bad)?;
            let street = match stratum.chars().next() {
                Some('t') => Street::Turn,
                Some('r') => Street::River,
                _ => return Err(bad()),
            };
            let players = stratum[1..].parse().map_err(|_| bad())?;
            let keep = keep.parse().map_err(|_| bad())?;
            Ok(Quota {
                class,
                street,
                players,
                keep,
            })
        })
        .collect()
}

/// What a stratum's solves gave.
#[derive(Clone, Debug, Default)]
pub struct Stratum {
    pub name: String,
    pub keep: usize,
    pub candidates: usize,
    pub solved: usize,
    pub failed: usize,
    /// Solved spots whose recorded play lost more than the tolerance.
    pub over: usize,
    /// Of those, the ones within twice the value drift of it (not kept).
    pub marginal: usize,
    pub kept: usize,
    /// Each solved spot's recorded EV loss (share of the pot) and tolerance.
    pub losses: Vec<(f64, f64)>,
}

/// The bank built from `candidates`: each quota's stratum solved in order until it keeps
/// its quota or has solved `tries` candidates. `log` hears of every solve.
pub fn build(
    candidates: &[Spot],
    quotas: &[Quota],
    tries: usize,
    settings: &Settings,
    mut log: impl FnMut(&Spot, Result<&Loss, &str>),
) -> (Vec<Spot>, Vec<Stratum>) {
    let mut kept = Vec::new();
    let mut strata = Vec::new();
    for q in quotas {
        let mut st = Stratum {
            name: q.name(),
            keep: q.keep,
            ..Stratum::default()
        };
        let pool: Vec<&Spot> = candidates.iter().filter(|s| q.matches(s)).collect();
        st.candidates = pool.len();
        for spot in pool {
            if st.kept >= q.keep || st.solved + st.failed >= tries {
                break;
            }
            let mut spot = spot.clone();
            match reference::solve(&spot, settings) {
                Err(e) => {
                    st.failed += 1;
                    log(&spot, Err(&e));
                }
                Ok(r) => {
                    st.solved += 1;
                    spot.reference = Some(r);
                    trim_recorded(&mut spot);
                    match recorded_loss(&spot) {
                        Ok(loss) => {
                            let reference = spot.reference.as_ref().expect("set above");
                            st.losses.push((loss.share, reference.tolerance));
                            log(&spot, Ok(&loss));
                            if loss.over(reference) {
                                st.over += 1;
                                if loss.marginal(reference) {
                                    st.marginal += 1;
                                } else {
                                    st.kept += 1;
                                    kept.push(spot);
                                }
                            }
                        }
                        Err(e) => {
                            st.failed += 1;
                            log(&spot, Err(&e));
                        }
                    }
                }
            }
        }
        strata.push(st);
    }
    (kept, strata)
}

/// Keeps the recorded play of the hands the reference values only.
fn trim_recorded(spot: &mut Spot) {
    let (Some(r), Some(rec)) = (&spot.reference, &mut spot.recorded) else {
        return;
    };
    let wanted: std::collections::HashSet<&str> = r.hands.iter().map(|h| h.hand.as_str()).collect();
    rec.play.retain(|(h, _)| wanted.contains(h.as_str()));
}

/// Every spot in `dir` (each `*.json` but `index.json`), by id.
pub fn load(dir: &Path) -> Result<Vec<Spot>, String> {
    let mut spots = Vec::new();
    let entries = std::fs::read_dir(dir).map_err(|e| format!("{}: {e}", dir.display()))?;
    for entry in entries {
        let path = entry.map_err(|e| e.to_string())?.path();
        let name = path.file_name().and_then(|n| n.to_str()).unwrap_or("");
        if !name.ends_with(".json") || name == "index.json" {
            continue;
        }
        let text =
            std::fs::read_to_string(&path).map_err(|e| format!("{}: {e}", path.display()))?;
        let spot: Spot =
            serde_json::from_str(&text).map_err(|e| format!("{}: {e}", path.display()))?;
        spots.push(spot);
    }
    spots.sort_by(|a, b| a.id.cmp(&b.id));
    Ok(spots)
}

/// One spot's line of the index.
pub fn summary(spot: &Spot) -> serde_json::Value {
    let r = spot.reference.as_ref().expect("a solved spot");
    let recorded = recorded_loss(spot).expect("a solved spot with its play");
    serde_json::json!({
        "id": spot.id,
        "class": spot.class.name(),
        "street": street_letter(spot.street()).to_string(),
        "players": spot.players(),
        "solver": r.solver,
        "iterations": r.iterations,
        "seconds": r.seconds,
        "pot_bb": r.pot_bb,
        "teacher_error": r.teacher_error,
        "tolerance": r.tolerance,
        "value_drift": r.value_drift,
        "recorded_loss": round_to(recorded.share, 6),
        "recorded_loss_bb": round_to(recorded.bb, 4),
        "reference_loss": round_to(reference_loss(r) / r.pot_bb, 6),
        "hands": r.hands.len(),
        "pruned": r.pruned,
    })
}

/// Writes `spots` to `dir` (one file each, pretty enough to read) and the index.
pub fn save(dir: &Path, spots: &[Spot], strata: &[Stratum], made: &str) -> Result<(), String> {
    std::fs::create_dir_all(dir).map_err(|e| e.to_string())?;
    for s in spots {
        let text = serde_json::to_string(s).map_err(|e| e.to_string())?;
        std::fs::write(dir.join(format!("{}.json", s.id)), text + "\n")
            .map_err(|e| e.to_string())?;
    }
    let strata: Vec<serde_json::Value> = strata
        .iter()
        .map(|st| {
            let losses: Vec<f64> = st.losses.iter().map(|x| round_to(x.0, 6)).collect();
            serde_json::json!({
                "stratum": st.name,
                "quota": st.keep,
                "candidates": st.candidates,
                "solved": st.solved,
                "failed": st.failed,
                "over_tolerance": st.over,
                "marginal": st.marginal,
                "kept": st.kept,
                "recorded_losses": losses,
            })
        })
        .collect();
    let index = serde_json::json!({
        "made": made,
        "strata": strata,
        "spots": spots.iter().map(summary).collect::<Vec<_>>(),
    });
    let text = serde_json::to_string_pretty(&index).map_err(|e| e.to_string())?;
    std::fs::write(dir.join("index.json"), text + "\n").map_err(|e| e.to_string())
}
