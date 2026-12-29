//! The seeds that the measuring programs may deal from.

/// Blocks of `docs/research/seeds.json` that were given out after the council's own code (`council::is_ours`) had got its mark for the exam. They stand here,
/// so that the mark doesn't change for a number: `council-fitting`, `council-bold`, `council-judge`, `bold-fielded`.
fn late(seed: u64) -> bool {
    matches!(seed, 1_318_771..=1_318_800 | 1_320_261..=1_320_340 | 1_320_351..=1_320_360 | 1_320_421..=1_320_480)
}

pub fn ours(seed: u64) -> bool {
    council::is_ours(seed) || late(seed)
}
