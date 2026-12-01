//! The rake: what the house takes from a pot.
//!
//! The rule, in whole chips (Phase 10, `docs/research/runs/phase10/README.md`, section 3.1):
//!
//! - The house takes `min(floor(pot x rate), cap)` from a hand, `pot` being every chip put in
//!   once the hand is over (an uncalled bet has gone back first: the called pot) and `rate`
//!   [`Rake::basis_points`] hundredths of a percent (500 is 5%).
//! - With no flop no drop, a hand that ends before the flop is dealt pays nothing. A hand
//!   whose board runs out after an all-in before the flop saw a flop.
//! - With side pots the rake comes from each pot in proportion to its size, rounded down,
//!   and the chips left over come from the main pot (from the next pot if the main pot has
//!   too few). The pots are the ones [`crate::State::pots`] gives at the end of the hand:
//!   the seats that have not folded are the contenders.
//! - The rest of each pot is paid as without rake: split between its best hands, the odd
//!   chips to the first of them clockwise from the button. A seat pays the rake of the pots
//!   it wins.
//!
//! [`Rake::NONE`] (the default) takes nothing, and every result is then the same as
//! without a rake.

use crate::Chips;

/// Hundredths of a percent in a whole pot.
pub const BASIS_POINTS: u32 = 10_000;

/// A table's rake in chips.
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq, Hash)]
pub struct Rake {
    /// The rate in hundredths of a percent: 500 is 5%. At most [`BASIS_POINTS`].
    pub basis_points: u32,
    /// The most a hand pays, in chips; `None` for no cap.
    pub cap: Option<Chips>,
    /// No flop no drop: a hand that ends before the flop pays nothing.
    pub no_flop_no_drop: bool,
}

impl Rake {
    /// No rake.
    pub const NONE: Rake = Rake {
        basis_points: 0,
        cap: None,
        no_flop_no_drop: false,
    };

    /// A rate of `basis_points` (500 is 5%), capped at `cap` chips, with or without no flop
    /// no drop.
    pub const fn new(basis_points: u32, cap: Option<Chips>, no_flop_no_drop: bool) -> Rake {
        Rake {
            basis_points,
            cap,
            no_flop_no_drop,
        }
    }

    /// True when no hand ever pays anything.
    pub fn is_none(&self) -> bool {
        self.basis_points == 0 || self.cap == Some(0)
    }

    /// Whether the rate is a share of the pot (at most 100%).
    pub fn is_valid(&self) -> bool {
        self.basis_points <= BASIS_POINTS
    }

    /// The rake of a finished hand whose called pot is `pot`, `saw_flop` saying whether the
    /// flop was dealt.
    pub fn amount(&self, pot: Chips, saw_flop: bool) -> Chips {
        if self.is_none() || (self.no_flop_no_drop && !saw_flop) {
            return 0;
        }
        let share = (pot as u64 * self.basis_points as u64 / BASIS_POINTS as u64) as Chips;
        match self.cap {
            Some(cap) => share.min(cap),
            None => share,
        }
    }
}

/// Splits `rake` chips over pots of `amounts` (the main pot first): each pot pays its share
/// rounded down, and the chips left over come from the main pot, then from the next pots,
/// never more than a pot holds. `out[k]` is what pot `k` pays.
///
/// # Panics
///
/// If `out` is shorter than `amounts`, or `rake` is more than all the pots hold.
pub fn split(rake: Chips, amounts: &[Chips], out: &mut [Chips]) {
    let out = &mut out[..amounts.len()];
    let total: u64 = amounts.iter().map(|&a| a as u64).sum();
    assert!(rake as u64 <= total, "a rake of {rake} from pots of {total}");
    if rake == 0 {
        out.fill(0);
        return;
    }
    let mut left = rake;
    for (o, &a) in out.iter_mut().zip(amounts) {
        *o = (rake as u64 * a as u64 / total) as Chips;
        left -= *o;
    }
    for (o, &a) in out.iter_mut().zip(amounts) {
        let more = left.min(a - *o);
        *o += more;
        left -= more;
        if left == 0 {
            break;
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn the_rate_rounds_down_and_the_cap_holds() {
        let k1 = Rake::new(500, Some(300), true);
        assert_eq!(k1.amount(600, true), 30);
        assert_eq!(k1.amount(619, true), 30); // 30.95 rounds down
        assert_eq!(k1.amount(620, true), 31);
        assert_eq!(k1.amount(6_000, true), 300);
        assert_eq!(k1.amount(100_000, true), 300); // capped
        assert_eq!(k1.amount(600, false), 0); // no flop no drop
        assert_eq!(k1.amount(19, true), 0);
        let every_hand = Rake::new(500, Some(300), false);
        assert_eq!(every_hand.amount(600, false), 30);
        let uncapped = Rake::new(250, None, false);
        assert_eq!(uncapped.amount(4_000_000, true), 100_000);
        assert_eq!(Rake::NONE.amount(1_000_000, true), 0);
        assert!(Rake::NONE.is_none() && Rake::default() == Rake::NONE);
        assert!(Rake::new(500, Some(0), false).is_none());
        assert!(!k1.is_none() && k1.is_valid());
        assert!(!Rake::new(10_001, None, false).is_valid());
        // No overflow at the largest pots.
        assert_eq!(
            Rake::new(BASIS_POINTS, None, false).amount(u32::MAX, true),
            u32::MAX
        );
    }

    #[test]
    fn a_split_is_proportional_with_the_odd_chips_from_the_main_pot() {
        let mut out = [0; 7];
        split(30, &[600], &mut out);
        assert_eq!(out[0], 30);
        // 31 over 310 and 300: 15.75 and 15.25 rounded down, the odd chip from the main pot.
        split(31, &[310, 300], &mut out);
        assert_eq!(out[..2], [16, 15]);
        split(31, &[300, 320], &mut out);
        assert_eq!(out[..2], [15, 16]); // exact shares
        // 14.78, 14.78 and 0.44: two chips left over, both from the main pot.
        split(30, &[300, 300, 9], &mut out);
        assert_eq!(out[..3], [16, 14, 0]);
        split(10, &[1, 1, 1, 7], &mut out);
        assert_eq!(out[..4], [1, 1, 1, 7]);
        // A main pot too small for the odd chips: the next pot pays them.
        split(9, &[1, 9, 1], &mut out);
        assert_eq!(out[..3], [1, 8, 0]);
        split(0, &[5, 6], &mut out);
        assert_eq!(out[..2], [0, 0]);
        // Always the whole rake, never more than a pot holds.
        for rake in 0..=40 {
            for amounts in [[13, 7, 20], [1, 2, 37], [40, 0, 0], [3, 3, 34]] {
                split(rake, &amounts, &mut out);
                assert_eq!(out[..3].iter().sum::<Chips>(), rake);
                assert!(out.iter().zip(&amounts).all(|(o, a)| o <= a));
            }
        }
    }

    #[test]
    #[should_panic(expected = "a rake of 11")]
    fn a_rake_larger_than_the_pots_is_refused() {
        split(11, &[5, 5], &mut [0; 2]);
    }
}
