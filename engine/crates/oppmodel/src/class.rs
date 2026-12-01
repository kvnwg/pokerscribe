//! Situation classes: the fixed tree a decision's class is a path in (plan, section 1.2).
//!
//! | Level | Splits by |
//! | --- | --- |
//! | L0 | the player |
//! | L1 | street (4) |
//! | L2 | what they face (4): first to act, checked to, facing a bet, facing a raise |
//! | L3 | pot type (4: limped, single-raised, 3-bet, 4-bet or more) and players in the pot (2, 3 or more) |
//! | L4 | position (heads-up 2: out of or in position; six-max 4: early, middle, late, blinds) and depth band (4) |
//! | L5 | board texture (6) and the size faced (4); only after the flop |
//!
//! L0 to L4 are dense arrays indexed directly by the path: heads-up 1 + 4 + 16 + 128 + 1,024
//! = 1,173 nodes, six-max 1 + 4 + 16 + 128 + 2,048 = 2,197. L5 holds only the classes met,
//! keyed by a 32-bit code `l4 * 24 + texture * 4 + size`.

use serde::{Deserialize, Serialize};

/// Numbers per class node: the six features of the tilt.
pub const FEATURES: usize = 6;
/// Levels L0 to L5.
pub const LEVELS: usize = 6;
/// Levels held in dense arrays (L0 to L4).
pub const DENSE_LEVELS: usize = 5;
pub const STREETS: usize = 4;
pub const FACINGS: usize = 4;
pub const POT_TYPES: usize = 4;
pub const PLAYER_COUNTS: usize = 2;
pub const DEPTH_BANDS: usize = 4;
pub const TEXTURES: usize = 6;
pub const SIZE_BINS: usize = 4;
/// L5 classes under one L4 node.
pub const L5_PER_L4: usize = TEXTURES * SIZE_BINS;

/// Heads-up or six-max: the number of position classes at L4.
#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize, Deserialize)]
pub enum Format {
    HeadsUp,
    SixMax,
}

impl Format {
    pub fn positions(self) -> usize {
        match self {
            Format::HeadsUp => 2,
            Format::SixMax => 4,
        }
    }

    pub fn code(self) -> u8 {
        match self {
            Format::HeadsUp => 0,
            Format::SixMax => 1,
        }
    }

    pub fn from_code(code: u8) -> Option<Format> {
        match code {
            0 => Some(Format::HeadsUp),
            1 => Some(Format::SixMax),
            _ => None,
        }
    }

    /// Nodes in each dense level (L0 to L4).
    pub fn level_len(self) -> [usize; DENSE_LEVELS] {
        let l3 = STREETS * FACINGS * POT_TYPES * PLAYER_COUNTS;
        [1, STREETS, STREETS * FACINGS, l3, l3 * self.positions() * DEPTH_BANDS]
    }

    /// Where each dense level starts in the one dense array.
    pub fn level_start(self) -> [usize; DENSE_LEVELS] {
        let len = self.level_len();
        let mut start = [0; DENSE_LEVELS];
        for l in 1..DENSE_LEVELS {
            start[l] = start[l - 1] + len[l - 1];
        }
        start
    }

    /// Dense nodes in all (1,173 heads-up, 2,197 six-max).
    pub fn dense_nodes(self) -> usize {
        self.level_len().iter().sum()
    }

    /// Every L5 class there could be (24,576 heads-up, 49,152 six-max).
    pub fn l5_classes(self) -> usize {
        self.level_len()[4] * L5_PER_L4
    }
}

/// What the player faces at a decision.
#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize, Deserialize)]
pub enum Facing {
    /// No bet this street and nobody acted before them on it.
    First = 0,
    /// No bet to answer, and someone checked before them (before the flop: the big blind's
    /// option after limps).
    CheckedTo = 1,
    /// One bet this street (before the flop the big blind counts as the bet).
    Bet = 2,
    /// Two or more bets or raises this street.
    Raise = 3,
}

impl Facing {
    pub fn index(self) -> usize {
        self as usize
    }

    pub fn facing_bet(self) -> bool {
        matches!(self, Facing::Bet | Facing::Raise)
    }

    pub const ALL: [Facing; 4] = [Facing::First, Facing::CheckedTo, Facing::Bet, Facing::Raise];

    pub fn name(self) -> &'static str {
        match self {
            Facing::First => "first to act",
            Facing::CheckedTo => "checked to",
            Facing::Bet => "facing a bet",
            Facing::Raise => "facing a raise",
        }
    }
}

/// The public facts that place a decision in the class tree.
#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize, Deserialize)]
pub struct Situation {
    /// 0 preflop, 1 flop, 2 turn, 3 river.
    pub street: u8,
    pub facing: Facing,
    /// 0 limped (no raise before the flop), 1 single-raised, 2 3-bet, 3 4-bet or more.
    pub pot_type: u8,
    /// Three or more players still in.
    pub multiway: bool,
    /// Heads-up: 0 out of position, 1 in position (after the flop). Six-max: 0 early,
    /// 1 middle, 2 late, 3 blinds.
    pub position: u8,
    /// [`depth_band`] of the effective stack at the start of the hand.
    pub depth: u8,
    /// [`texture`] of the board (ignored before the flop).
    pub texture: u8,
    /// [`size_bin`] of the bet faced; 0 when not facing a bet.
    pub size: u8,
}

/// A decision's class: the dense node of each level L0 to L4 and, after the flop, the L5
/// code.
#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash)]
pub struct ClassPath {
    /// Indices into the dense node array, L0 to L4.
    pub dense: [u32; DENSE_LEVELS],
    /// The L5 code (`l4 * 24 + texture * 4 + size`), after the flop only.
    pub l5: Option<u32>,
}

impl ClassPath {
    /// Levels on the path: 6 after the flop, 5 before it.
    pub fn depth(&self) -> usize {
        if self.l5.is_some() {
            LEVELS
        } else {
            DENSE_LEVELS
        }
    }
}

impl Situation {
    /// The class path of this situation in `format`'s tree.
    pub fn path(&self, format: Format) -> ClassPath {
        let start = format.level_start();
        debug_assert!((self.street as usize) < STREETS);
        debug_assert!((self.pot_type as usize) < POT_TYPES);
        debug_assert!((self.position as usize) < format.positions());
        debug_assert!((self.depth as usize) < DEPTH_BANDS);
        let l1 = self.street as usize;
        let l2 = l1 * FACINGS + self.facing.index();
        let l3 = (l2 * POT_TYPES + self.pot_type as usize) * PLAYER_COUNTS + self.multiway as usize;
        let l4 = (l3 * format.positions() + self.position as usize) * DEPTH_BANDS + self.depth as usize;
        let l5 = (self.street > 0).then(|| {
            debug_assert!((self.texture as usize) < TEXTURES && (self.size as usize) < SIZE_BINS);
            (l4 * L5_PER_L4 + self.texture as usize * SIZE_BINS + self.size as usize) as u32
        });
        ClassPath {
            dense: [
                start[0] as u32,
                (start[1] + l1) as u32,
                (start[2] + l2) as u32,
                (start[3] + l3) as u32,
                (start[4] + l4) as u32,
            ],
            l5,
        }
    }
}

/// The level (0 to 4) of a dense node index, and its index within the level.
pub fn dense_level(format: Format, node: usize) -> (usize, usize) {
    let start = format.level_start();
    let mut level = 0;
    for l in 1..DENSE_LEVELS {
        if node >= start[l] {
            level = l;
        }
    }
    (level, node - start[level])
}

/// Describes a dense node (any level L0 to L4) as the situation it covers, for notes:
/// the fields of the path so far, or `None` for the levels it does not split.
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq)]
pub struct NodeLabel {
    pub level: usize,
    pub street: Option<u8>,
    pub facing: Option<Facing>,
    pub pot_type: Option<u8>,
    pub multiway: Option<bool>,
    pub position: Option<u8>,
    pub depth: Option<u8>,
}

pub fn node_label(format: Format, node: usize) -> NodeLabel {
    let (level, mut i) = dense_level(format, node);
    let mut label = NodeLabel {
        level,
        ..NodeLabel::default()
    };
    if level >= 4 {
        label.depth = Some((i % DEPTH_BANDS) as u8);
        i /= DEPTH_BANDS;
        label.position = Some((i % format.positions()) as u8);
        i /= format.positions();
    }
    if level >= 3 {
        label.multiway = Some(i % PLAYER_COUNTS == 1);
        i /= PLAYER_COUNTS;
        label.pot_type = Some((i % POT_TYPES) as u8);
        i /= POT_TYPES;
    }
    if level >= 2 {
        label.facing = Some(Facing::ALL[i % FACINGS]);
        i /= FACINGS;
    }
    if level >= 1 {
        label.street = Some(i as u8);
    }
    label
}

/// The dense node of `label`'s parent, for any node but L0.
pub fn dense_parent(format: Format, node: usize) -> Option<usize> {
    let (level, i) = dense_level(format, node);
    if level == 0 {
        return None;
    }
    let start = format.level_start();
    let branching = [1, STREETS, FACINGS, POT_TYPES * PLAYER_COUNTS, format.positions() * DEPTH_BANDS];
    Some(start[level - 1] + i / branching[level])
}

/// The depth band of an effective stack in big blinds: under 25, 25 to 60, 60 to 150, over
/// 150.
pub fn depth_band(bb: f64) -> u8 {
    if bb < 25.0 {
        0
    } else if bb < 60.0 {
        1
    } else if bb <= 150.0 {
        2
    } else {
        3
    }
}

/// The bin of a bet faced, in pots: the amount to call over the pot before that bet (the pot
/// with everything in it, minus the amount to call). Under 0.4, 0.4 to 0.8, 0.8 to 1.3, over
/// 1.3.
pub fn size_bin(pots: f64) -> u8 {
    if pots < 0.4 {
        0
    } else if pots < 0.8 {
        1
    } else if pots <= 1.3 {
        2
    } else {
        3
    }
}

pub const TEXTURE_NAMES: [&str; TEXTURES] = ["dry", "paired", "two-tone", "monotone", "connected", "two-tone and connected"];

/// The board's texture class, cards `rank * 4 + suit` as in `nlhe`:
///
/// - 3: three or more of one suit (a flush is possible: "monotone" on the flop);
/// - 1: paired (two cards of a rank), when not 3;
/// - 5: two of a suit and connected; 2: two of a suit; 4: connected; 0: none of these
///   (dry). "Connected": three distinct ranks within five in a row (a straight is possible),
///   the ace also low.
pub fn texture(board: &[u8]) -> u8 {
    if board.len() < 3 {
        return 0;
    }
    let mut suits = [0u8; 4];
    let mut ranks: u16 = 0;
    let mut paired = false;
    for &c in board {
        suits[(c % 4) as usize] += 1;
        let bit = 1u16 << (c / 4);
        if ranks & bit != 0 {
            paired = true;
        }
        ranks |= bit;
    }
    let most = *suits.iter().max().unwrap();
    // Ranks as bits 1..=13 with the ace also at bit 0.
    let mut wide = (ranks as u32) << 1;
    if ranks & (1 << 12) != 0 {
        wide |= 1;
    }
    let connected = (0..=9).any(|low| (wide >> low & 0b11111).count_ones() >= 3);
    if most >= 3 {
        3
    } else if paired {
        1
    } else if most == 2 && connected {
        5
    } else if most == 2 {
        2
    } else if connected {
        4
    } else {
        0
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn cards(s: &str) -> Vec<u8> {
        s.split_whitespace()
            .map(|c| {
                let b = c.as_bytes();
                let r = b"23456789TJQKA".iter().position(|&x| x == b[0]).unwrap() as u8;
                let su = b"cdhs".iter().position(|&x| x == b[1]).unwrap() as u8;
                r * 4 + su
            })
            .collect()
    }

    #[test]
    fn sizes_match_the_plan() {
        assert_eq!(Format::HeadsUp.dense_nodes(), 1_173);
        assert_eq!(Format::SixMax.dense_nodes(), 2_197);
        assert_eq!(Format::HeadsUp.l5_classes(), 24_576);
        assert_eq!(Format::SixMax.l5_classes(), 49_152);
    }

    #[test]
    fn every_path_is_inside_its_level_and_labels_round_trip() {
        for format in [Format::HeadsUp, Format::SixMax] {
            let start = format.level_start();
            let len = format.level_len();
            let mut seen_l4 = std::collections::HashSet::new();
            for street in 0..4u8 {
                for facing in Facing::ALL {
                    for pot_type in 0..4u8 {
                        for multiway in [false, true] {
                            for position in 0..format.positions() as u8 {
                                for depth in 0..4u8 {
                                    let s = Situation {
                                        street,
                                        facing,
                                        pot_type,
                                        multiway,
                                        position,
                                        depth,
                                        texture: 5,
                                        size: 3,
                                    };
                                    let p = s.path(format);
                                    for l in 0..DENSE_LEVELS {
                                        let i = p.dense[l] as usize;
                                        assert!(i >= start[l] && i < start[l] + len[l]);
                                    }
                                    assert!(seen_l4.insert(p.dense[4]));
                                    let label = node_label(format, p.dense[4] as usize);
                                    assert_eq!(label.street, Some(street));
                                    assert_eq!(label.facing, Some(facing));
                                    assert_eq!(label.pot_type, Some(pot_type));
                                    assert_eq!(label.multiway, Some(multiway));
                                    assert_eq!(label.position, Some(position));
                                    assert_eq!(label.depth, Some(depth));
                                    for l in 1..DENSE_LEVELS {
                                        assert_eq!(
                                            dense_parent(format, p.dense[l] as usize),
                                            Some(p.dense[l - 1] as usize)
                                        );
                                    }
                                    assert_eq!(p.l5.is_some(), street > 0);
                                    if let Some(code) = p.l5 {
                                        assert!((code as usize) < format.l5_classes());
                                    }
                                }
                            }
                        }
                    }
                }
            }
            assert_eq!(seen_l4.len(), len[4]);
        }
    }

    #[test]
    fn textures() {
        assert_eq!(texture(&cards("Kc 7d 2h")), 0);
        assert_eq!(texture(&cards("Kc Kd 2h")), 1);
        assert_eq!(texture(&cards("Kc 7c 2h")), 2);
        assert_eq!(texture(&cards("Kc 7c 2c")), 3);
        assert_eq!(texture(&cards("9c 8d 6h")), 4);
        assert_eq!(texture(&cards("9c 8c 6h")), 5);
        assert_eq!(texture(&cards("Ac 2d 4h")), 4, "the wheel counts");
        assert_eq!(texture(&cards("Ac Kd Qh")), 4);
        assert_eq!(texture(&cards("Ac Kd 9h 2s")), 0);
        assert_eq!(texture(&cards("Ac Kc 9c 2s 2d")), 3);
    }

    #[test]
    fn bands() {
        assert_eq!(depth_band(20.0), 0);
        assert_eq!(depth_band(25.0), 1);
        assert_eq!(depth_band(100.0), 2);
        assert_eq!(depth_band(150.0), 2);
        assert_eq!(depth_band(200.0), 3);
        assert_eq!(size_bin(0.0), 0);
        assert_eq!(size_bin(0.5), 1);
        assert_eq!(size_bin(1.0), 2);
        assert_eq!(size_bin(2.0), 3);
    }
}
