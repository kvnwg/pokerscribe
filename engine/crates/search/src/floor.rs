//! Range floors (ROADMAP 4.1 item 3, `docs/research/IDEAS.md` B1; off by default).
//!
//! Ranges follow the blueprint's probabilities (or the last solve's). An opponent off that
//! model (B0, Slumbot, LBR, the simulator's bots) can reach a line where its real hand has
//! weight 0, and a search then answers a range that can't hold it. A floor `f` mixes `f` of
//! the range at the start of a street back into the range after that street's actions, by
//! mass, over the combos the board doesn't block:
//!
//! ```text
//! w <- (1 - f) w + f (|w| / |w0|) w0
//! ```
//!
//! `w0` is the opponent's range at the start of the street whose actions were just applied:
//! every combo at weight 1 before the flop, and on later streets the range at that street's
//! start, itself floored. So every combo the board doesn't block keeps at least `f` times its
//! share at the street's start, and no real hand reaches weight 0. The total mass `|w|` is
//! unchanged. Only opponents' ranges are floored: the searcher's own range follows what it
//! played and always holds its hand.
//!
//! **The prune.** A solve after the flop leaves out combos under `prune` of a range's largest
//! weight (`Settings::prune`, 0.1% by default). A floor of 0.5% falls under that line wherever
//! the range is concentrated, so the opponent's range is pruned first, by the solve's own rule
//! ([`prune`]), then floored, and the solve then takes it whole: every combo off the board
//! with weight, the floored ones included (`solve::live_combos` with no prune for the
//! opponent; Manager Fred, 2 Dec 2026). The searcher's own range is pruned as before. The
//! preflop solve has no prune (it sums combos into the 169 classes).
//!
//! With no floor (`None`, the default) nothing here runs, so every range, solve and answer is
//! what it was, bit for bit.

use crate::cards::{blocked, NUM_COMBOS};

/// Whether `floor` is a floor: a share of the range strictly between 0 and 1.
pub fn check(floor: f64) -> Result<(), String> {
    if floor.is_finite() && floor > 0.0 && floor < 1.0 {
        Ok(())
    } else {
        Err(format!(
            "a range floor is a share strictly between 0 and 1 (0.005 for 0.5%), not {floor}"
        ))
    }
}

/// Mixes `floor` of `start` back into `w` by mass over the combos the card mask `board`
/// doesn't block: each such combo becomes `(1 - floor) w + floor (|w| / |start|) start`,
/// with `|.|` the sums over those combos. Combos the board blocks are left as they are.
/// Nothing changes when either range has no mass there (or a mass that isn't finite).
pub fn apply(w: &mut [f64], start: &[f64], board: u64, floor: f64) {
    debug_assert!(check(floor).is_ok(), "{floor}");
    debug_assert_eq!(w.len(), NUM_COMBOS);
    debug_assert_eq!(start.len(), NUM_COMBOS);
    let live = |c: &usize| !blocked(*c, board);
    let mass: f64 = (0..NUM_COMBOS).filter(live).map(|c| w[c]).sum();
    let mass0: f64 = (0..NUM_COMBOS).filter(live).map(|c| start[c]).sum();
    if !(mass.is_finite() && mass0.is_finite() && mass > 0.0 && mass0 > 0.0) {
        return;
    }
    let scale = floor * mass / mass0;
    for c in (0..NUM_COMBOS).filter(live) {
        w[c] = (1.0 - floor) * w[c] + scale * start[c];
    }
}

/// Prunes `w` as a solve would: every combo the card mask `board` doesn't block and under
/// `prune` of the largest such weight goes to 0 (`solve::live_combos`' rule), the others are
/// left as they are. A solve with no prune then takes the same combos, at the same weights,
/// as one with `prune` on `w` before.
pub fn prune(w: &mut [f64], board: u64, prune: f64) {
    debug_assert_eq!(w.len(), NUM_COMBOS);
    let max = (0..NUM_COMBOS)
        .filter(|&c| !blocked(c, board))
        .map(|c| w[c])
        .fold(0.0, f64::max);
    for (c, x) in w.iter_mut().enumerate() {
        if !blocked(c, board) && *x < prune * max {
            *x = 0.0;
        }
    }
}

/// Every combo at weight 1: the range at the start of the preflop.
pub fn uniform() -> Vec<f64> {
    vec![1.0; NUM_COMBOS]
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::cards::{card_mask, combo_index};

    fn sum(w: &[f64], board: u64) -> f64 {
        (0..NUM_COMBOS)
            .filter(|&c| !blocked(c, board))
            .map(|c| w[c])
            .sum()
    }

    #[test]
    fn the_floor_keeps_the_mass_and_lifts_every_live_combo() {
        let board = card_mask(&[0, 13, 26]);
        // A range on 40 combos, the rest at 0; a start range that is not uniform.
        let mut w = vec![0.0; NUM_COMBOS];
        for c in (0..NUM_COMBOS).step_by(33) {
            w[c] = 0.25 + (c % 7) as f64;
        }
        let start: Vec<f64> = (0..NUM_COMBOS).map(|c| 0.5 + (c % 5) as f64).collect();
        let before = w.clone();
        let f = 0.02;
        apply(&mut w, &start, board, f);
        let (m, m0) = (sum(&before, board), sum(&start, board));
        assert!((sum(&w, board) - m).abs() <= 1e-9 * m, "the mass is kept");
        for c in 0..NUM_COMBOS {
            if blocked(c, board) {
                assert_eq!(w[c], before[c], "a blocked combo is left as it was");
            } else {
                let want = (1.0 - f) * before[c] + f * m / m0 * start[c];
                assert_eq!(w[c], want, "combo {c}");
                assert!(w[c] >= f * m / m0 * start[c] && w[c] > 0.0);
            }
        }
    }

    #[test]
    fn a_hand_the_model_dropped_is_back_at_its_share() {
        // The model kept only one combo; a floor of 5% gives every other live combo 5% of
        // its share of the start range.
        let start = uniform();
        let mut w = vec![0.0; NUM_COMBOS];
        let kept = combo_index(51, 50);
        w[kept] = 0.3;
        apply(&mut w, &start, 0, 0.05);
        let other = combo_index(1, 0);
        assert!((w[other] - 0.05 * 0.3 / NUM_COMBOS as f64).abs() < 1e-18);
        assert!((w[kept] - (0.95 * 0.3 + 0.05 * 0.3 / NUM_COMBOS as f64)).abs() < 1e-15);
    }

    #[test]
    fn pruned_first_a_range_solves_whole_as_it_solved_pruned() {
        use crate::solve::live_combos;
        let board = card_mask(&[3, 17, 30, 44]);
        let w: Vec<f64> = (0..NUM_COMBOS)
            .map(|c| match c % 9 {
                0 => 0.0,
                1 => 1e-6,
                2 => 4e-4,
                _ => 0.25 + (c % 13) as f64,
            })
            .collect();
        let mut pruned = w.clone();
        prune(&mut pruned, board, 1e-3);
        assert_eq!(
            live_combos(&pruned, board, 0.0),
            live_combos(&w, board, 1e-3)
        );
        assert!(
            pruned.iter().filter(|&&x| x > 0.0).count() < w.iter().filter(|&&x| x > 0.0).count()
        );
        // Floored after the prune, every combo off the board enters a solve with no prune.
        apply(&mut pruned, &uniform(), board, 0.005);
        let (combos, _) = live_combos(&pruned, board, 0.0);
        assert_eq!(
            combos.len(),
            (0..NUM_COMBOS).filter(|&c| !blocked(c, board)).count()
        );
    }

    #[test]
    fn an_empty_range_is_left_alone_and_bad_floors_are_refused() {
        let mut w = vec![0.0; NUM_COMBOS];
        apply(&mut w, &uniform(), 0, 0.02);
        assert!(w.iter().all(|&x| x == 0.0));
        for bad in [0.0, 1.0, -0.1, 1.5, f64::NAN, f64::INFINITY] {
            assert!(check(bad).is_err(), "{bad}");
        }
        for good in [0.005, 0.02, 0.05, 0.999] {
            assert!(check(good).is_ok(), "{good}");
        }
    }
}
