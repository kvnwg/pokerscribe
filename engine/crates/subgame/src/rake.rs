//! The rake in a turn or river spot (Phase 10, `docs/research/runs/phase10/README.md`,
//! sections 3.1 and 3.2).
//!
//! A spot starts after the flop, so every hand in it is raked (no flop no drop has nothing
//! to say here). The house takes `min(floor(called x rate), cap)` from the hand, `called`
//! being the pot at the end of the hand once an uncalled bet has gone back: the spot's
//! starting pot plus twice what the player who put in less put in. Heads-up there is one
//! pot, and the player who takes it pays the rake (each pays half of it in a split). This
//! is the rule of `nlhe::rake` for two players, in the spot's chips.
//!
//! With a rake the two players' payoffs no longer add up to the pot: they add up to the pot
//! less the rake of the end the hand reaches, so the game is general-sum. Exploitability
//! then becomes NashConv, the sum of both players' best-response gains ([`crate::exploit`]).
//! [`Rake::NONE`] (the default) takes nothing, and every number is then the same as without
//! a rake, to the bit.

use std::fmt;

/// Hundredths of a percent in a whole pot.
pub const BASIS_POINTS: u32 = 10_000;

/// The rake of a spot, in the spot's chips.
#[derive(Clone, Copy, Debug, Default, PartialEq)]
pub struct Rake {
    /// The rate in hundredths of a percent: 500 is 5%. At most [`BASIS_POINTS`].
    pub basis_points: u32,
    /// The most a hand pays, in the spot's chips; `None` for no cap.
    pub cap: Option<f64>,
}

impl Rake {
    /// No rake.
    pub const NONE: Rake = Rake {
        basis_points: 0,
        cap: None,
    };

    /// A rate of `basis_points` (500 is 5%), capped at `cap` chips.
    pub const fn new(basis_points: u32, cap: Option<f64>) -> Rake {
        Rake { basis_points, cap }
    }

    /// True when no hand ever pays anything.
    pub fn is_none(&self) -> bool {
        self.basis_points == 0 || self.cap == Some(0.0)
    }

    /// What the house takes from a hand whose called pot is `called` chips, in whole chips:
    /// `min(floor(called x rate), cap)`. 0 for [`Rake::NONE`].
    pub fn amount(&self, called: f64) -> f64 {
        if self.is_none() {
            return 0.0;
        }
        let rate = (called * self.basis_points as f64) / BASIS_POINTS as f64;
        // Whole chips; the tiny margin only absorbs the rounding of a pot with decimals.
        let take = (rate + 1e-9).floor().max(0.0);
        match self.cap {
            Some(cap) => take.min(cap),
            None => take,
        }
    }

    /// Reads `PERCENT[,CAP]`: `5,30` is 5% capped at 30 chips, `5` is 5% without a cap.
    /// The cap is in the spot's chips (a spot has no big blind). `0` is no rake.
    pub fn parse(text: &str) -> Result<Rake, String> {
        let parts: Vec<&str> = text.split(',').map(str::trim).collect();
        if parts.is_empty() || parts.len() > 2 {
            return Err(format!("a rake is PERCENT[,CAP], not {text:?}"));
        }
        let percent: f64 = parts[0]
            .parse()
            .map_err(|_| format!("the rake's percent {:?} isn't a number", parts[0]))?;
        if !(0.0..=100.0).contains(&percent) {
            return Err(format!(
                "the rake's percent is from 0 to 100, not {percent}"
            ));
        }
        let basis_points = (percent * 100.0).round();
        if (basis_points - percent * 100.0).abs() > 1e-6 {
            return Err(format!(
                "the rake's percent has at most two decimals, not {percent}"
            ));
        }
        let cap = match parts.get(1) {
            None => None,
            Some(c) => {
                let cap: f64 = c
                    .parse()
                    .map_err(|_| format!("the rake's cap {c:?} isn't a number"))?;
                if !(cap >= 0.0 && cap.is_finite() && cap.fract() == 0.0) {
                    return Err(format!("the rake's cap is whole chips, 0 or more, not {c}"));
                }
                Some(cap)
            }
        };
        Ok(Rake::new(basis_points as u32, cap))
    }
}

impl fmt::Display for Rake {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        if self.is_none() {
            return f.write_str("none");
        }
        write!(f, "{}%", self.basis_points as f64 / 100.0)?;
        match self.cap {
            Some(cap) => write!(f, ", capped at {cap} chips"),
            None => f.write_str(", no cap"),
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn the_amount_is_the_rate_rounded_down_and_capped() {
        let k1 = Rake::new(500, Some(30.0));
        assert_eq!(k1.amount(100.0), 5.0);
        assert_eq!(k1.amount(139.0), 6.0); // 6.95
        assert_eq!(k1.amount(140.0), 7.0);
        assert_eq!(k1.amount(600.0), 30.0);
        assert_eq!(k1.amount(10_000.0), 30.0);
        assert_eq!(k1.amount(19.0), 0.0);
        assert_eq!(k1.amount(33.33), 1.0);
        assert_eq!(Rake::new(500, None).amount(10_000.0), 500.0);
        assert_eq!(Rake::NONE.amount(10_000.0), 0.0);
        assert_eq!(Rake::new(500, Some(0.0)).amount(10_000.0), 0.0);
        assert!(Rake::new(500, Some(0.0)).is_none());
        // Every whole pot up to 2,000 against integer arithmetic.
        for called in 0..2_000u64 {
            for (bp, cap) in [(500u32, Some(30u64)), (1_000, None), (275, Some(7))] {
                let want = (called * bp as u64 / 10_000).min(cap.unwrap_or(u64::MAX));
                let rake = Rake::new(bp, cap.map(|c| c as f64));
                assert_eq!(rake.amount(called as f64), want as f64, "{called} {bp}");
            }
        }
    }

    #[test]
    fn a_rake_is_read_and_written() {
        assert_eq!(Rake::parse("5,30"), Ok(Rake::new(500, Some(30.0))));
        assert_eq!(Rake::parse("5"), Ok(Rake::new(500, None)));
        assert_eq!(Rake::parse("2.75, 7"), Ok(Rake::new(275, Some(7.0))));
        assert!(Rake::parse("0").unwrap().is_none());
        for bad in [
            "", "x", "5,x", "101", "-1", "5,3.5", "5,-2", "5,3,nfnd", "1.234",
        ] {
            assert!(Rake::parse(bad).is_err(), "{bad}");
        }
        assert_eq!(
            Rake::new(500, Some(30.0)).to_string(),
            "5%, capped at 30 chips"
        );
        assert_eq!(Rake::new(500, None).to_string(), "5%, no cap");
        assert_eq!(Rake::NONE.to_string(), "none");
    }
}
