//! The card-bucket error at a decision (ROADMAP S0.3; candidate (d)(i) of section 4.2,
//! `docs/research/runs/s1b/menu_mark3/MAC.md`): what the blueprint's card abstraction costs at
//! its turn and river decisions, read from the same reference solves as the menu error
//! ([`crate::menu`]), with no solve of its own.
//!
//! The blueprint plays every hand of a bucket alike. At a spot with a reference, for the
//! hero's hands `h` (chance `p_h`, action values `q_h`) grouped by their bucket `b` on the
//! decision's board (the blueprint's own tables), over the actions of the blueprint's menu
//! there only:
//!
//! ```text
//! exact = sum over h of p_h max over the menu's actions of q_h
//! tied  = sum over b of max over the menu's actions of (sum over h in b of p_h q_h)
//! bucket error = exact - tied          (in big blinds, and over the pot)
//! ```
//!
//! What it measures: how much the hero loses at this decision, against the reference's play
//! everywhere else (its own later decisions included), when the hands sharing a bucket must
//! share one action of the menu. A shared mixed action can do no better than the best pure
//! one, so `tied` is the best the tie allows. The reading is the menu error's: at a two-player
//! zero-sum spot the hero's value with the tie here (the opponent adapting) is at most its
//! value with the tie against the reference's unadapted play, so the bucket error is at most
//! the equilibrium loss of tying the hands at this decision alone. It is one decision of one
//! player: the card abstraction's whole cost (every decision, every player, every street) is
//! more. The menu's actions only, so the menu error isn't counted twice; the two add up to
//! what the hero would gain with exact hands and the reference's sizes. Its error bar is
//! twice the reference's value drift, as the menu error's.
//!
//! A check comes with it: on its tree the blueprint plays every hand of a bucket with the
//! same chances, so the recorded play (the harvest's, `Spot::recorded`) must agree inside
//! every bucket the tables give. A bucket where it doesn't says the tables aren't the ones
//! the blueprint was trained with.

use std::collections::{BTreeMap, HashMap};

use lbr::combo_cards;
use nlhe::Card;
use serde::{Deserialize, Serialize};

use crate::menu::{menu_mask, MenuError};
use crate::spot::{parse_board, parse_hand, Spot};

/// Recorded chances further apart than this inside one bucket count as a disagreement (the
/// strategy files store chances in 8 or 16 bits; the harvest writes them as read).
pub const RECORDED_TOLERANCE: f64 = 1e-6;

/// The bucket error at one spot.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
pub struct BucketError {
    pub id: String,
    /// `turn` or `river`.
    pub street: String,
    /// Players in the hand at the decision.
    pub players: usize,
    /// Whether the hero faces a bet.
    pub facing: bool,
    pub pot_bb: f64,
    pub teacher_error: f64,
    pub value_drift: f64,
    /// The hero's hands the reference dealt, and the buckets they fall in.
    pub hands: usize,
    pub buckets: usize,
    /// The bucket error, in big blinds and over the pot.
    pub gap_bb: f64,
    pub gap: f64,
    /// The check: buckets with two hands or more in the recorded play, and those among them
    /// whose hands the recorded play doesn't play alike (0 when the tables are the
    /// blueprint's). Both 0 without a recorded play.
    pub recorded_buckets: usize,
    pub recorded_mismatch: usize,
}

impl BucketError {
    /// As a menu error, for [`crate::menu::summarize`]'s groups and statistics (no credit, no
    /// off-menu play).
    pub fn as_menu_error(&self) -> MenuError {
        MenuError {
            id: self.id.clone(),
            street: self.street.clone(),
            players: self.players,
            facing: self.facing,
            pot_bb: self.pot_bb,
            teacher_error: self.teacher_error,
            value_drift: self.value_drift,
            gap_bb: self.gap_bb,
            gap: self.gap,
            ..MenuError::default()
        }
    }
}

/// The two hole cards of a hand name ("AhKd").
fn hole(name: &str) -> Result<[Card; 2], String> {
    Ok(combo_cards(parse_hand(name)?))
}

/// The bucket error at `spot` (it needs its reference and the menu it was found with), with
/// `bucket(hole, board)` the blueprint's bucket of a hand on the decision's board.
pub fn bucket_error(
    spot: &Spot,
    bucket: impl Fn([Card; 2], &[Card]) -> u64,
) -> Result<BucketError, String> {
    let mask = menu_mask(spot)?;
    let reference = spot.reference.as_ref().expect("menu_mask checked it");
    let board = parse_board(&spot.board)?;
    let menu: Vec<usize> = (0..mask.actions.len())
        .filter(|&a| mask.on_menu[a])
        .collect();
    // Each bucket's summed p q over the menu's actions.
    let mut sums: BTreeMap<u64, Vec<f64>> = BTreeMap::new();
    let mut exact = 0.0;
    for h in &reference.hands {
        if h.q.len() != mask.actions.len() {
            return Err(format!(
                "{}: {} has {} values for {} actions",
                spot.id,
                h.hand,
                h.q.len(),
                mask.actions.len()
            ));
        }
        exact += h.p
            * menu
                .iter()
                .map(|&a| h.q[a])
                .fold(f64::NEG_INFINITY, f64::max);
        let row = sums
            .entry(bucket(hole(&h.hand)?, &board))
            .or_insert_with(|| vec![0.0; menu.len()]);
        for (k, &a) in menu.iter().enumerate() {
            row[k] += h.p * h.q[a];
        }
    }
    let tied: f64 = sums
        .values()
        .map(|row| row.iter().copied().fold(f64::NEG_INFINITY, f64::max))
        .sum();
    // Rounding can leave a tie that costs nothing a hair under zero.
    let gap_bb = (exact - tied).max(0.0);
    let (mut recorded_buckets, mut recorded_mismatch) = (0, 0);
    if let Some(recorded) = &spot.recorded {
        let mut by_bucket: HashMap<u64, Vec<&Vec<(String, f64)>>> = HashMap::new();
        for (hand, play) in &recorded.play {
            by_bucket
                .entry(bucket(hole(hand)?, &board))
                .or_default()
                .push(play);
        }
        for plays in by_bucket.values().filter(|p| p.len() > 1) {
            recorded_buckets += 1;
            let first = plays[0];
            let alike = plays.iter().all(|p| {
                p.len() == first.len()
                    && p.iter()
                        .zip(first.iter())
                        .all(|((a, x), (b, y))| a == b && (x - y).abs() <= RECORDED_TOLERANCE)
            });
            if !alike {
                recorded_mismatch += 1;
            }
        }
    }
    let at = &mask.at;
    let seat = at.current_player().expect("someone acts");
    Ok(BucketError {
        id: spot.id.clone(),
        street: match spot.street() {
            nlhe::Street::Turn => "turn".into(),
            _ => "river".into(),
        },
        players: spot.players(),
        facing: at.max_bet() > at.bets()[seat],
        pot_bb: reference.pot_bb,
        teacher_error: reference.teacher_error,
        value_drift: reference.value_drift,
        hands: reference.hands.len(),
        buckets: sums.len(),
        gap_bb,
        gap: gap_bb / reference.pot_bb,
        recorded_buckets,
        recorded_mismatch,
    })
}
