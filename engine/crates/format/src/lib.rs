//! The table's format (Phase 10, `docs/research/runs/phase10/README.md`, section 4.1): cash
//! with its rake, or a tournament with its payouts, blind structure and field.
//!
//! - [`Rake`] is the rake as a setting, in big blinds: `percent` of the pot, at most `cap_bb`
//!   big blinds a hand, with or without no flop no drop. [`Rake::at`] turns it into chips at
//!   a table's blinds ([`nlhe::Rake`], whose module states the rule: rounding, side pots).
//!   [`Rake::K1`] is the structure Phase 10 registered: 5%, at most 3 big blinds, no flop
//!   no drop. [`Rake::NONE`] (the default) is today's game.
//! - [`Format`] is `Cash { rake }` or `Tournament` (payouts, blind structure, the field).
//!   The default is cash without rake.
//!
//! ```
//! use format::{Format, Rake};
//!
//! let k1 = Rake::parse("5,3,nfnd").unwrap();
//! assert_eq!(k1, Rake::K1);
//! let chips = k1.at(100).unwrap(); // blinds 50/100
//! assert_eq!((chips.basis_points, chips.cap), (500, Some(300)));
//! assert_eq!(Format::cash(k1).rake(), Rake::K1);
//! assert_eq!(Format::default().rake(), Rake::NONE);
//! ```

use std::fmt;

use nlhe::Chips;
use serde::{Deserialize, Serialize};

/// Tolerance for numbers that must be whole once scaled (basis points, chips).
const WHOLE: f64 = 1e-9;

/// The rake as a table setting.
#[derive(Clone, Copy, Debug, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Rake {
    /// The share of the pot taken, in percent (5.0 is 5%), in hundredths of a percent.
    pub percent: f64,
    /// The most a hand pays, in big blinds; `None` for no cap.
    pub cap_bb: Option<f64>,
    /// No flop no drop: a hand that ends before the flop pays nothing.
    pub no_flop_no_drop: bool,
}

impl Default for Rake {
    fn default() -> Rake {
        Rake::NONE
    }
}

impl Rake {
    /// No rake: today's game.
    pub const NONE: Rake = Rake {
        percent: 0.0,
        cap_bb: None,
        no_flop_no_drop: false,
    };

    /// The registered structure K1: 5%, at most 3 big blinds, no flop no drop.
    pub const K1: Rake = Rake {
        percent: 5.0,
        cap_bb: Some(3.0),
        no_flop_no_drop: true,
    };

    /// True when no hand ever pays anything.
    pub fn is_none(&self) -> bool {
        self.percent == 0.0 || self.cap_bb == Some(0.0)
    }

    /// Checks the numbers: a percent from 0 to 100 in hundredths of a percent, a cap of 0 or
    /// more.
    pub fn validate(&self) -> Result<(), String> {
        let p = self.percent;
        if !p.is_finite() || !(0.0..=100.0).contains(&p) {
            return Err(format!("a rake of {p}%: it must be from 0 to 100"));
        }
        if ((p * 100.0).round() - p * 100.0).abs() > WHOLE {
            return Err(format!(
                "a rake of {p}%: it must be in hundredths of a percent"
            ));
        }
        if let Some(cap) = self.cap_bb {
            if !cap.is_finite() || cap < 0.0 {
                return Err(format!("a rake cap of {cap} big blinds: it must be 0 or more"));
            }
        }
        Ok(())
    }

    /// The rate in hundredths of a percent (500 is 5%).
    pub fn basis_points(&self) -> u32 {
        (self.percent * 100.0).round() as u32
    }

    /// The rake in chips at a table whose big blind is `big_blind` chips: the cap is
    /// rounded down to a whole chip. Any setting that takes nothing is [`nlhe::Rake::NONE`].
    pub fn at(&self, big_blind: Chips) -> Result<nlhe::Rake, String> {
        self.validate()?;
        if self.is_none() {
            return Ok(nlhe::Rake::NONE);
        }
        let cap = match self.cap_bb {
            None => None,
            Some(cap) => {
                let chips = (cap * big_blind as f64 + WHOLE).floor();
                if chips > Chips::MAX as f64 {
                    return Err(format!(
                        "a rake cap of {cap} big blinds of {big_blind} chips is too many chips"
                    ));
                }
                Some(chips as Chips)
            }
        };
        Ok(nlhe::Rake::new(
            self.basis_points(),
            cap,
            self.no_flop_no_drop,
        ))
    }

    /// Reads `none`, or `PERCENT,CAP` with an optional `,nfnd` (no flop no drop): `5,3,nfnd`
    /// is K1. `CAP` is in big blinds, or `none` for no cap.
    pub fn parse(text: &str) -> Result<Rake, String> {
        let text = text.trim();
        if text == "none" {
            return Ok(Rake::NONE);
        }
        let parts: Vec<&str> = text.split(',').map(str::trim).collect();
        let usage = || {
            format!("a rake of {text:?}: write none, or PERCENT,CAP_BB with ,nfnd for no flop no drop (5,3,nfnd)")
        };
        let (percent, cap, nfnd) = match parts[..] {
            [p, c] => (p, c, false),
            [p, c, "nfnd"] => (p, c, true),
            _ => return Err(usage()),
        };
        let percent: f64 = percent.parse().map_err(|_| usage())?;
        let cap_bb = match cap {
            "none" => None,
            c => Some(c.parse::<f64>().map_err(|_| usage())?),
        };
        let rake = Rake {
            percent,
            cap_bb,
            no_flop_no_drop: nfnd,
        };
        rake.validate()?;
        Ok(rake)
    }
}

impl fmt::Display for Rake {
    /// The text [`Rake::parse`] reads: `none` or `5,3,nfnd`.
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        if *self == Rake::NONE {
            return write!(f, "none");
        }
        write!(f, "{},", self.percent)?;
        match self.cap_bb {
            Some(cap) => write!(f, "{cap}")?,
            None => write!(f, "none")?,
        }
        if self.no_flop_no_drop {
            write!(f, ",nfnd")?;
        }
        Ok(())
    }
}

/// The prizes of a tournament.
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Payouts {
    /// Each paid place's share of the pool, first place first. They add up to 1.
    pub shares: Vec<f64>,
    /// The prize pool in buy-ins (6 for six players with no fee).
    pub pool: f64,
}

impl Payouts {
    /// Shares written as percents separated by slashes, `50/30/20`, of a pool of `pool`
    /// buy-ins.
    pub fn parse(text: &str, pool: f64) -> Result<Payouts, String> {
        let shares = text
            .split('/')
            .map(|s| {
                s.trim()
                    .parse::<f64>()
                    .map(|p| p / 100.0)
                    .map_err(|_| format!("payouts {text:?}: write percents as 50/30/20"))
            })
            .collect::<Result<Vec<f64>, String>>()?;
        let payouts = Payouts { shares, pool };
        payouts.validate()?;
        Ok(payouts)
    }

    /// Checks that at least one place is paid, every share is 0 to 1, no place pays more
    /// than the one before it, the shares add up to 1, and the pool is above 0.
    pub fn validate(&self) -> Result<(), String> {
        if self.shares.is_empty() {
            return Err("payouts with no paid place".to_string());
        }
        if self
            .shares
            .iter()
            .any(|s| !s.is_finite() || !(0.0..=1.0).contains(s))
        {
            return Err(format!("payout shares {:?}: each from 0 to 1", self.shares));
        }
        if self.shares.windows(2).any(|w| w[1] > w[0]) {
            return Err(format!(
                "payout shares {:?}: a place pays more than the one before it",
                self.shares
            ));
        }
        let total: f64 = self.shares.iter().sum();
        if (total - 1.0).abs() > 1e-9 {
            return Err(format!(
                "payout shares {:?} add up to {total}, not 1",
                self.shares
            ));
        }
        if !self.pool.is_finite() || self.pool <= 0.0 {
            return Err(format!("a prize pool of {} buy-ins", self.pool));
        }
        Ok(())
    }

    /// The prize for finishing in `place` (0 is first), in buy-ins: 0 past the paid places.
    pub fn prize(&self, place: usize) -> f64 {
        self.shares.get(place).map_or(0.0, |s| s * self.pool)
    }
}

/// One level of a blind structure, in chips.
#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Level {
    pub small_blind: Chips,
    pub big_blind: Chips,
    /// Posted by every player (0 for none).
    pub ante: Chips,
}

/// The blinds and antes over a tournament: each level lasts `hands_per_level` hands, and
/// the last level listed stays once it is reached.
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Structure {
    pub levels: Vec<Level>,
    pub hands_per_level: u32,
}

impl Structure {
    /// Checks that there is a level, levels last at least a hand, every big blind is at
    /// least 1 chip and at least its small blind, and the big blinds never fall.
    pub fn validate(&self) -> Result<(), String> {
        if self.levels.is_empty() {
            return Err("a blind structure with no level".to_string());
        }
        if self.hands_per_level == 0 {
            return Err("levels of 0 hands".to_string());
        }
        for (k, l) in self.levels.iter().enumerate() {
            if l.big_blind == 0 || l.small_blind > l.big_blind {
                return Err(format!("level {k}: blinds {}/{}", l.small_blind, l.big_blind));
            }
        }
        if self
            .levels
            .windows(2)
            .any(|w| w[1].big_blind < w[0].big_blind)
        {
            return Err("a level's big blind is below the one before it".to_string());
        }
        Ok(())
    }

    /// The level of hand `hand` (0 is the first hand): its number and its blinds.
    pub fn level_at(&self, hand: u64) -> (usize, Level) {
        let k = ((hand / self.hands_per_level as u64) as usize).min(self.levels.len() - 1);
        (k, self.levels[k])
    }

    /// Hands left in the level of hand `hand`, that one included; `None` in the last level,
    /// which never ends.
    pub fn hands_to_next(&self, hand: u64) -> Option<u64> {
        let per = self.hands_per_level as u64;
        let k = hand / per;
        ((k as usize) < self.levels.len() - 1).then(|| (k + 1) * per - hand)
    }
}

/// The players still in a tournament.
#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Field {
    /// Players left in the whole event, this table's included.
    pub players_left: u32,
    /// Chips of the players left who are not at this table (0 for a single table).
    pub off_table_chips: u64,
}

/// A tournament: who is paid what, the blinds, the field.
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Tournament {
    pub payouts: Payouts,
    pub structure: Structure,
    pub field: Field,
}

impl Tournament {
    pub fn validate(&self) -> Result<(), String> {
        self.payouts.validate()?;
        self.structure.validate()?;
        if self.field.players_left < 2 {
            return Err(format!(
                "a tournament with {} players left",
                self.field.players_left
            ));
        }
        Ok(())
    }
}

/// Cash with its rake, or a tournament.
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
#[serde(tag = "format", rename_all = "snake_case")]
pub enum Format {
    Cash { rake: Rake },
    Tournament(Tournament),
}

impl Default for Format {
    /// Cash without rake: today's game.
    fn default() -> Format {
        Format::cash(Rake::NONE)
    }
}

impl Format {
    pub fn cash(rake: Rake) -> Format {
        Format::Cash { rake }
    }

    pub fn is_cash(&self) -> bool {
        matches!(self, Format::Cash { .. })
    }

    /// The rake of the hands: a cash game's, none in a tournament (its fee is not in the
    /// pots).
    pub fn rake(&self) -> Rake {
        match self {
            Format::Cash { rake } => *rake,
            Format::Tournament(_) => Rake::NONE,
        }
    }

    /// True for today's game: cash without rake.
    pub fn is_plain_cash(&self) -> bool {
        matches!(self, Format::Cash { rake } if rake.is_none())
    }

    pub fn validate(&self) -> Result<(), String> {
        match self {
            Format::Cash { rake } => rake.validate(),
            Format::Tournament(t) => t.validate(),
        }
    }

    /// The format's name in words: `cash`, `cash, rake 5,3,nfnd` or `tournament`.
    pub fn describe(&self) -> String {
        match self {
            Format::Cash { rake } if rake.is_none() => "cash".to_string(),
            Format::Cash { rake } => format!("cash, rake {rake}"),
            Format::Tournament(t) => format!(
                "tournament, {} places paid, {} players left",
                t.payouts.shares.len(),
                t.field.players_left
            ),
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn k1_in_chips_at_any_blinds() {
        let k1 = Rake::K1.at(100).unwrap();
        assert_eq!(k1, nlhe::Rake::new(500, Some(300), true));
        assert_eq!(k1.amount(600, true), 30);
        assert_eq!(k1.amount(600, false), 0);
        assert_eq!(Rake::K1.at(10).unwrap().cap, Some(30));
        assert_eq!(Rake::K1.at(2).unwrap().cap, Some(6));
        // A cap that is not a whole number of chips rounds down.
        let r = Rake {
            cap_bb: Some(1.5),
            ..Rake::K1
        };
        assert_eq!(r.at(5).unwrap().cap, Some(7));
        assert_eq!(r.at(100).unwrap().cap, Some(150));
        // Any rake that takes nothing is nlhe's none.
        assert_eq!(Rake::NONE.at(100).unwrap(), nlhe::Rake::NONE);
        let zero_cap = Rake {
            cap_bb: Some(0.0),
            ..Rake::K1
        };
        assert!(zero_cap.is_none());
        assert_eq!(zero_cap.at(100).unwrap(), nlhe::Rake::NONE);
        let uncapped = Rake {
            percent: 4.25,
            cap_bb: None,
            no_flop_no_drop: false,
        };
        assert_eq!(
            uncapped.at(100).unwrap(),
            nlhe::Rake::new(425, None, false)
        );
        // Rates whose hundredths of a percent are inexact in binary still come out whole.
        for (percent, bp) in [(0.29, 29), (0.07, 7), (4.35, 435), (100.0, 10_000)] {
            let r = Rake {
                percent,
                ..Rake::NONE
            };
            assert_eq!(r.basis_points(), bp);
            assert_eq!(r.at(100).unwrap().basis_points, bp);
        }
    }

    #[test]
    fn a_rake_reads_and_writes_as_text() {
        assert_eq!(Rake::parse("5,3,nfnd"), Ok(Rake::K1));
        assert_eq!(Rake::K1.to_string(), "5,3,nfnd");
        assert_eq!(Rake::parse("none"), Ok(Rake::NONE));
        assert_eq!(Rake::NONE.to_string(), "none");
        let r = Rake::parse(" 4.5 , none ").unwrap();
        assert_eq!(
            r,
            Rake {
                percent: 4.5,
                cap_bb: None,
                no_flop_no_drop: false
            }
        );
        assert_eq!(r.to_string(), "4.5,none");
        assert_eq!(Rake::parse(&r.to_string()), Ok(r));
        for bad in ["", "5", "5,3,nf", "x,3", "5,y", "101,3", "-1,3", "5,-2", "5.001,3"] {
            assert!(Rake::parse(bad).is_err(), "{bad:?}");
        }
        assert!(Rake {
            percent: f64::NAN,
            ..Rake::K1
        }
        .validate()
        .is_err());
        assert!(Rake {
            percent: 5.0,
            cap_bb: Some(f64::INFINITY),
            no_flop_no_drop: true
        }
        .at(100)
        .is_err());
    }

    #[test]
    fn formats_survive_json() {
        let cash = Format::cash(Rake::K1);
        let text = serde_json::to_string(&cash).unwrap();
        assert_eq!(
            text,
            r#"{"format":"cash","rake":{"percent":5.0,"cap_bb":3.0,"no_flop_no_drop":true}}"#
        );
        assert_eq!(serde_json::from_str::<Format>(&text).unwrap(), cash);
        let t = Format::Tournament(Tournament {
            payouts: Payouts::parse("50/30/20", 6.0).unwrap(),
            structure: Structure {
                levels: vec![
                    Level {
                        small_blind: 50,
                        big_blind: 100,
                        ante: 0,
                    },
                    Level {
                        small_blind: 100,
                        big_blind: 200,
                        ante: 25,
                    },
                ],
                hands_per_level: 10,
            },
            field: Field {
                players_left: 6,
                off_table_chips: 0,
            },
        });
        t.validate().unwrap();
        let text = serde_json::to_string(&t).unwrap();
        assert!(text.starts_with(r#"{"format":"tournament","payouts":"#), "{text}");
        assert_eq!(serde_json::from_str::<Format>(&text).unwrap(), t);
        assert_eq!(t.rake(), Rake::NONE);
        assert!(!t.is_cash() && !t.is_plain_cash());
        assert_eq!(t.describe(), "tournament, 3 places paid, 6 players left");
        assert!(Format::default().is_plain_cash());
        assert!(!cash.is_plain_cash());
        assert_eq!(cash.describe(), "cash, rake 5,3,nfnd");
        assert_eq!(Format::default().describe(), "cash");
        // Unknown fields are refused.
        assert!(serde_json::from_str::<Format>(
            r#"{"format":"cash","rake":{"percent":5.0,"cap_bb":3.0,"no_flop_no_drop":true,"x":1}}"#
        )
        .is_err());
    }

    #[test]
    fn payouts_and_levels() {
        let p = Payouts::parse("50/30/20", 6.0).unwrap();
        assert_eq!(p.shares, [0.5, 0.3, 0.2]);
        assert!((p.prize(0) - 3.0).abs() < 1e-12);
        assert!((p.prize(2) - 1.2).abs() < 1e-12);
        assert_eq!(p.prize(3), 0.0);
        assert!(Payouts::parse("65/35", 6.0).is_ok());
        for bad in ["50/30", "30/50/20", "50/x/20", "", "120/-20"] {
            assert!(Payouts::parse(bad, 6.0).is_err(), "{bad:?}");
        }
        assert!(Payouts::parse("100", 0.0).is_err());

        let s = Structure {
            levels: vec![
                Level {
                    small_blind: 50,
                    big_blind: 100,
                    ante: 0,
                },
                Level {
                    small_blind: 75,
                    big_blind: 150,
                    ante: 0,
                },
                Level {
                    small_blind: 100,
                    big_blind: 200,
                    ante: 25,
                },
            ],
            hands_per_level: 10,
        };
        s.validate().unwrap();
        assert_eq!(s.level_at(0).0, 0);
        assert_eq!(s.level_at(9).0, 0);
        assert_eq!(s.level_at(10), (1, s.levels[1]));
        assert_eq!(s.level_at(25).1.ante, 25);
        assert_eq!(s.level_at(1_000).0, 2); // the last level stays
        assert_eq!(s.hands_to_next(0), Some(10));
        assert_eq!(s.hands_to_next(17), Some(3));
        assert_eq!(s.hands_to_next(20), None);
        let mut bad = s.clone();
        bad.levels.swap(0, 2);
        assert!(bad.validate().is_err());
        bad = s.clone();
        bad.hands_per_level = 0;
        assert!(bad.validate().is_err());
        bad = s.clone();
        bad.levels[1].small_blind = 300;
        assert!(bad.validate().is_err());
        assert!(Structure {
            levels: vec![],
            hands_per_level: 10
        }
        .validate()
        .is_err());
    }
}
