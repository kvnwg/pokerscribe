//! The seeds that the measuring programs may deal from.

/// Blocks of `docs/research/seeds.json` that were given out after the council's own code (`council::is_ours`) had got its mark for the exam. They stand here,
/// so that the mark doesn't change for a number: `council-fitting`, `council-bold`, `council-judge`, `bold-safety`, `bold-fielded`, `mixed-pots`, `worth-their-price`,
/// `unshown-gifts`, `strong-stranger`, `among-strangers`, `false-draws`, `fifth-plan-strikes`, `planning-strikes`, `how-much-to-bring`, `smooth-d`, `two-gears`,
/// `drawn-types`.
fn late(seed: u64) -> bool {
    matches!(seed, 1_318_771..=1_318_800 | 1_320_261..=1_320_340 | 1_320_351..=1_320_480 | 1_320_561..=1_320_740 | 1_320_801..=1_320_880 | 1_320_921..=1_320_960 | 1_321_421..=1_321_500 | 1_321_581..=1_321_620 | 1_321_821..=1_321_860 | 1_321_941..=1_321_980 | 1_322_101..=1_322_120)
}

pub fn ours(seed: u64) -> bool {
    council::is_ours(seed) || late(seed)
}
