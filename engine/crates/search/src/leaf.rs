//! Leaf values for the depth-limited flop: what the rest of the hand is worth when the flop
//! ends with chips behind, for each pair of flop buckets and each pair of continuation
//! strategies.
//!
//! A leaf of the flop is the start of the turn. The blueprint reads it as one of its
//! decision points (an abstract turn-start node `d`). From there the hand is played out in
//! the abstract game: both players follow the blueprint, or one of them follows a biased
//! version of it (Modicum's continuation strategies, Brown, Sandholm and Amos 2018): at
//! every decision of the rest of the hand the probability of folding, of checking or
//! calling, or of betting or raising (all sizes together) is multiplied by [`BIAS`] and the
//! strategy renormalized. Each player has four choices (0 the blueprint, 1, 2, 3 biased
//! toward folding, calling, raising), and a table holds one of two sets of lanes:
//!
//! - seven ([`MODICUM_LANES`], as Modicum: one player at a time picks, the other plays the
//!   blueprint): 0 both play the blueprint; 1, 2, 3 the small blind (in position) biased
//!   toward folding, calling, raising; 4, 5, 6 the big blind (out of position) biased the
//!   same three ways;
//! - sixteen ([`BOTH_LANES`], as Pluribus: both players pick): lane `4 sb + bb` for the small
//!   blind's choice `sb` and the big blind's `bb`. They hold the seven above.
//!
//! The value of a lane is the big blind's share of the pot at `d`: `(net + C) / P`, with
//! `net` what the big blind wins over the whole hand, `C` what it had put in at `d` and `P`
//! the pot at `d`. A share scales with the pot, so a real flop whose pot differs from the
//! abstract line's (an off-menu bet) uses the same table. It can be below 0 or above 1: the
//! later bets are in it.
//!
//! The tables are Monte Carlo averages over random deals (two hands, a flop, a turn and a
//! river), by the two hands' flop buckets (the blueprint's own 200 flop buckets): for each
//! deal the abstract subtree under every `d` is walked exactly, every action of both
//! players weighted by its probability, with the turn and river buckets of the deal. A cell
//! with few deals is pulled toward an additive fit of its row and column (a pseudo-count
//! of [`PRIOR_DEALS`] deals). The deal stream is fixed by the seed, and every cell adds its
//! deals in the stream's order, so a build gives the same tables on any number of threads.
//!
//! The same build with [`Start::Flop`] gives the preflop search's leaves: the nodes are the
//! abstract flop starts, and a cell is the pair of the two hands' starting-hand classes (169
//! a side) instead of their flop buckets. Each deal's subtree under a flop start is walked
//! the same way, flop, turn and river; everything else (lanes, bias, prior, parts, file) is
//! as for turn starts, and a turn build is what it was before flop starts existed.
//!
//! The build takes any [`LeafGame`]: the heads-up blueprint, or a table blueprint's pots of
//! two (Phase 8b, [`crate::table_leaf`]), whose leaves are the turn starts with two seats in
//! and whose values are the share of the player out of position (in the big blind's place
//! above; the player in position takes the small blind's). The heads-up build is what it was,
//! raked or not; a table's pots of two are built without a rake only (the six-max game has
//! none yet: [`LeafGame::payoffs`] refuses one).
//!
//! A build can be split into parts, each a run of the turn starts ([`build_part`]): a part
//! walks every deal for its nodes only, so its memory is the part's, and the parts put
//! together are the whole build's tables bit for bit (`crate::leaf_job` runs them as a
//! resumable job).
//!
//! A file holds a node's values lane by lane (`[lane][bb][sb]`, 32-bit floats). Loaded, a
//! cell's lanes sit side by side (`[bb][sb][lane]`, [`LeafTables::node`]), so a flop solve
//! reads every lane of a pair of buckets at once; they can be held rounded to 16-bit floats
//! ([`LeafValues::F16`]), half the memory.
//!
//! **Raked tables** (Phase 10, [`BuildConfig::rake`]): every end of the hand pays the rake,
//! so the payoffs are the blueprint's tree's raked as the table is ([`payoff_tree`]: the same
//! nodes and edges, rebuilt when the blueprint was trained at another rake). The big blind's
//! share is then net of the rake it pays, and the two players' shares add up to 1 less the
//! rake's share of the pot, `R / P`. So a raked table holds a second value per cell and lane,
//! the expected rake's share ([`LeafTables::node_rake`]), averaged and pulled toward the
//! additive fit as the shares are: the small blind's share is 1 less the other two. The
//! header records the rake ([`Header::rake`]), and the file holds each node's rake shares
//! right after its shares (`[node][shares, then rake shares][lane][bb][sb]`), so a raked
//! table is twice the size and the parts of a build still go end to end. Without a rake
//! nothing of this is written and every table and file is as before, to the bit.

use std::collections::HashMap;
use std::io::{self, Read, Write};
use std::path::Path;

use abstract_game::tree::BettingTree;
use abstract_game::{preflop_class, Bucketer, GroupMap, Next, PREFLOP_CLASSES};
use blueprint::{Load, RakeInfo};
use memmap2::Mmap;
use nlhe::{Action, Card, Config, Rake, State, Street};
use rayon::prelude::*;
use serde::{Deserialize, Serialize};

use crate::cards::{eval_card, mix};
use crate::cells::CellsInfo;

/// A player's choices of continuation strategy at a leaf: the blueprint, then biased toward
/// folding, toward checking or calling, toward betting or raising.
pub const CHOICES: usize = 4;
/// Lanes in a table where one player at a time picks (Modicum): the blueprint, then three
/// biased lanes for each player.
pub const MODICUM_LANES: usize = 7;
/// Lanes in a table where both players pick (Pluribus): every pair of choices.
pub const BOTH_LANES: usize = CHOICES * CHOICES;
/// The most lanes a table has.
pub const MAX_LANES: usize = BOTH_LANES;
/// How much a biased lane multiplies the favoured kind of action by.
pub const BIAS: f64 = 5.0;
/// Pseudo-count of the prior for sparse cells.
pub const PRIOR_DEALS: f64 = 3.0;

const MAGIC: &[u8; 8] = b"PSLEAF1\n";
/// The magic of a table file whose header has `groups` or `cells` (design B): a reader that
/// predates them refuses the file rather than read group ids as decision points or cells as
/// flop buckets (review finding 5 of #242). Every other file keeps [`MAGIC`], byte for byte.
const MAGIC_KEYED: &[u8; 8] = b"PSLEAF2\n";
pub(crate) const MAX_EDGES: usize = 16;

/// The lane of a table with `lanes` lanes in which the small blind plays choice `sb` and
/// the big blind choice `bb` (0 the blueprint, 1, 2, 3 biased), or `None` when the table
/// doesn't hold that pair.
pub fn lane_of(lanes: usize, sb: usize, bb: usize) -> Option<usize> {
    assert!(sb < CHOICES && bb < CHOICES, "a choice is 0 to 3");
    match lanes {
        MODICUM_LANES => match (sb, bb) {
            (0, 0) => Some(0),
            (s, 0) => Some(s),
            (0, b) => Some(3 + b),
            _ => None,
        },
        BOTH_LANES => Some(sb * CHOICES + bb),
        _ => None,
    }
}

/// The choices of the small blind and the big blind in `lane` of a table with `lanes` lanes.
pub fn lane_choices(lanes: usize, lane: usize) -> [usize; 2] {
    match lanes {
        MODICUM_LANES => match lane {
            0 => [0, 0],
            1..=3 => [lane, 0],
            4..=6 => [0, lane - 3],
            _ => panic!("lane {lane} of {lanes}"),
        },
        BOTH_LANES => [lane / CHOICES, lane % CHOICES],
        _ => panic!("a table has {MODICUM_LANES} or {BOTH_LANES} lanes, not {lanes}"),
    }
}

fn modicum_lanes() -> usize {
    MODICUM_LANES
}

/// Where a table's leaves are: the starts of the turn (the flop search's leaves, valued by
/// the two hands' flop buckets) or the starts of the flop (the preflop search's, valued by
/// the two hands' starting-hand classes).
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "lowercase")]
pub enum Start {
    #[default]
    Turn,
    Flop,
}

impl Start {
    pub fn is_turn(&self) -> bool {
        *self == Start::Turn
    }

    pub fn name(self) -> &'static str {
        match self {
            Start::Turn => "turn",
            Start::Flop => "flop",
        }
    }

    /// The abstract decision points where this street starts, in id order.
    pub fn nodes<B: Bucketer>(self, bp: &blueprint::play::Blueprint<B>) -> Vec<u32> {
        match self {
            Start::Turn => turn_starts(bp),
            Start::Flop => flop_starts(bp),
        }
    }

    /// The cells a table has on each side: the flop buckets, or the 169 starting hands.
    pub fn cells<B: Bucketer>(self, bp: &blueprint::play::Blueprint<B>) -> usize {
        match self {
            Start::Turn => bp.game().bucketer().num_buckets(Street::Flop) as usize,
            Start::Flop => PREFLOP_CLASSES,
        }
    }

    /// The table file's extension: `leaf` (turn starts) or `pfleaf` (flop starts).
    pub fn extension(self) -> &'static str {
        match self {
            Start::Turn => "leaf",
            Start::Flop => "pfleaf",
        }
    }
}

#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct Header {
    /// Abstract decision points where the street starts (turn starts, or flop starts for a
    /// preflop table), in table order.
    pub nodes: Vec<u32>,
    /// Cells on each side (both players use the same numbering): the flop buckets, or for
    /// a preflop table the 169 starting-hand classes.
    pub buckets: usize,
    /// The street the nodes start (files from before preflop tables are turn tables).
    #[serde(default, skip_serializing_if = "Start::is_turn")]
    pub start: Start,
    /// [`MODICUM_LANES`] or [`BOTH_LANES`] (files from before both existed have seven).
    #[serde(default = "modicum_lanes")]
    pub lanes: usize,
    pub deals: u64,
    pub seed: u64,
    pub bias: f64,
    pub prior_deals: f64,
    /// The strategy file the tables were built from, and a hash of its bytes.
    pub strategy: String,
    pub strategy_hash: String,
    /// Deals per cell: the fewest, the median and the most.
    pub cell_deals: [u64; 3],
    pub seconds: f64,
    /// The rake the values are net of, in the blueprint's chips (Phase 10); left out of the
    /// file when there is none. A raked table holds the rake's shares too
    /// ([`LeafTables::node_rake`]), and an agent plays it only at the same rake.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub rake: Option<RakeInfo>,
    /// Tables of a blueprint with shared storage (design B's E4a): one table per storage
    /// group, `nodes` then holds group ids, and each was solved at its representative
    /// decision point. Left out for tables keyed by decision point, as before. Part 6 of
    /// `docs/research/runs/s1b/blueprint2/INTERFACES.md`.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub groups: Option<LeafGroups>,
    /// The cells, when they are not the blueprint's flop buckets ([`crate::cells`]); left out
    /// when they are, as before.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub cells: Option<CellsInfo>,
}

/// The tables a build makes ([`LeafGame::leaf_plan`]): `keys[i]` is table `i`'s key (the
/// header's `nodes[i]`: a decision point, or a storage group when `groups` is set) and
/// `solve_at[i]` the decision point its values are walked from.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct LeafPlan {
    pub keys: Vec<u32>,
    pub solve_at: Vec<u32>,
    pub groups: Option<LeafGroups>,
}

impl LeafPlan {
    /// A plan a table file can hold: a decision point for each key, keys distinct, and with
    /// `groups` a representative for each table (`solve_at`; with
    /// [`Representative::EveryMember`] the keys themselves).
    pub fn check(&self) -> Result<(), String> {
        if self.keys.len() != self.solve_at.len() {
            return Err(format!(
                "a leaf plan of {} keys solved at {} decision points",
                self.keys.len(),
                self.solve_at.len()
            ));
        }
        let mut sorted = self.keys.clone();
        sorted.sort_unstable();
        if sorted.windows(2).any(|w| w[0] == w[1]) {
            return Err("a leaf plan keys two tables alike".into());
        }
        if let Some(g) = &self.groups {
            if g.representatives != self.solve_at {
                return Err("a leaf plan's representatives are not where it solves".into());
            }
            if !g.keyed_by_group() && self.keys != self.solve_at {
                return Err("tables at every member are keyed by the member they solve".into());
            }
        } else if self.keys != self.solve_at {
            return Err("tables keyed by decision point are solved there".into());
        }
        Ok(())
    }
}

/// How a group-keyed leaf table was made ([`Header::groups`]).
#[derive(Clone, Debug, PartialEq, Eq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct LeafGroups {
    /// The blueprint's [`abstract_game::GroupMap::fingerprint`].
    pub fingerprint: u64,
    /// How each group's representative decision point was chosen.
    pub representative: Representative,
    /// Each table's representative decision point, in table order (beside `nodes`).
    pub representatives: Vec<u32>,
}

impl LeafGroups {
    /// Whether the tables are keyed by storage group (`nodes` holds group ids, a member reads
    /// its group's table) rather than by decision point ([`Representative::EveryMember`]).
    pub fn keyed_by_group(&self) -> bool {
        self.representative != Representative::EveryMember
    }
}

/// How a storage group's leaf table picks the decision point it is solved at. Its values
/// are shares of the pot, so every member reads them at its own pot; what differs between
/// members (the stacks behind, within one stack-to-pot band) is the representative's error,
/// which part 6 measures and reports (an unknown-cost trade-off for Kevin, safeguard 1).
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum Representative {
    /// The member with the median stack-to-pot ratio at the start (turn starts for `.leaf`,
    /// flop starts for `.pfleaf`; behind the smaller stack behind of the two seats, pot every
    /// chip in), sorted by (ratio, node id), the one at index `(len - 1) / 2`.
    #[default]
    MedianSpr,
    /// No sharing of tables: one per member, keyed by decision point and solved there, for a
    /// blueprint with shared storage. The reference part 6's measurement of the
    /// representative's error plays against (review finding 7 of #242); `representatives`
    /// then equals `nodes`. The measurement's expansion of group-keyed tables
    /// (`examples/leaf_rep.rs`, `report --expand`) is keyed the same way, each member holding
    /// its group's table, and records each member's representative instead.
    EveryMember,
}

/// Checks a table set against the blueprint it is read with, both ways (review finding 5 of
/// #242): tables of a blueprint with shared storage (`map` not the identity) must record that
/// map's fingerprint, and tables that record one must be read with that map. A permuted
/// identity counts as shared (its group ids are not its node ids). Every reader of leaf
/// tables for a table blueprint calls it before the first lookup (part 7).
pub fn check_groups(header: &Header, map: Option<&GroupMap>) -> Result<(), String> {
    let shared = map.filter(|m| !m.is_identity());
    match (&header.groups, shared) {
        (None, None) => Ok(()),
        (Some(g), Some(m)) if g.fingerprint == m.fingerprint() => {
            if g.representatives.len() != header.nodes.len() {
                return Err(format!(
                    "the leaf tables record {} representatives for {} tables",
                    g.representatives.len(),
                    header.nodes.len()
                ));
            }
            Ok(())
        }
        (Some(g), Some(m)) => Err(format!(
            "the leaf tables were built for storage groups {:#x}, the blueprint's are {:#x}",
            g.fingerprint,
            m.fingerprint()
        )),
        (Some(g), None) => Err(format!(
            "the leaf tables were built for storage groups {:#x}: the blueprint has none",
            g.fingerprint
        )),
        (None, Some(m)) => Err(format!(
            "the leaf tables are keyed by decision point, but the blueprint stores by group \
             ({:#x}): build its tables again",
            m.fingerprint()
        )),
    }
}

impl Header {
    /// The rake the values are net of ([`Rake::NONE`] for none).
    pub fn rake(&self) -> Rake {
        RakeInfo::rake(self.rake)
    }

    /// Whether the file holds the rake's shares after each node's shares.
    pub fn is_raked(&self) -> bool {
        self.rake.is_some()
    }
}

/// How loaded tables hold their values. The file always holds 32-bit floats; 16-bit ones
/// (IEEE half precision, rounded to the nearest) take half the memory, each value within
/// 2^-11 of its size (2^-12 rounded: about 0.0002 of the pot on a share near 1).
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq, Hash)]
pub enum LeafValues {
    /// As in the file (the default).
    #[default]
    F32,
    /// Rounded to 16-bit floats when loaded.
    F16,
}

impl LeafValues {
    pub fn named(name: &str) -> Option<LeafValues> {
        match name {
            "f32" => Some(LeafValues::F32),
            "f16" => Some(LeafValues::F16),
            _ => None,
        }
    }

    pub fn name(self) -> &'static str {
        match self {
            LeafValues::F32 => "f32",
            LeafValues::F16 => "f16",
        }
    }

    /// Bytes a value takes in memory.
    pub fn bytes(self) -> usize {
        match self {
            LeafValues::F32 => 4,
            LeafValues::F16 => 2,
        }
    }
}

/// The nearest 16-bit float to `x` (ties to even), as its bits: overflow gives an
/// infinity, a NaN stays a NaN.
pub fn f16_bits(x: f32) -> u16 {
    let b = x.to_bits();
    let sign = ((b >> 16) & 0x8000) as u16;
    let exp = ((b >> 23) & 0xff) as i32;
    let man = b & 0x7f_ffff;
    if exp == 0xff {
        let nan = if man != 0 {
            0x200 | (man >> 13) as u16
        } else {
            0
        };
        return sign | 0x7c00 | nan;
    }
    let e = exp - 127 + 15;
    if e >= 0x1f {
        return sign | 0x7c00;
    }
    if e <= 0 {
        // A subnormal 16-bit float (or zero): `m * 2^-24`.
        if e < -10 {
            return sign;
        }
        let m = man | 0x80_0000;
        let shift = (14 - e) as u32;
        let rest = m & ((1 << shift) - 1);
        let half = 1 << (shift - 1);
        let mut r = (m >> shift) as u16;
        if rest > half || (rest == half && r & 1 == 1) {
            r += 1;
        }
        return sign | r;
    }
    let mut r = ((e as u32) << 10 | man >> 13) as u16;
    let rest = man & 0x1fff;
    // A carry out of the mantissa moves to the next exponent (or to infinity): still right.
    if rest > 0x1000 || (rest == 0x1000 && r & 1 == 1) {
        r += 1;
    }
    sign | r
}

/// The 32-bit float of a 16-bit float's bits (exact).
#[inline]
pub fn f16_value(h: u16) -> f32 {
    let sign = ((h & 0x8000) as u32) << 16;
    let e = ((h >> 10) & 0x1f) as u32;
    let m = (h & 0x3ff) as u32;
    if e == 0x1f {
        return f32::from_bits(sign | 0x7f80_0000 | m << 13);
    }
    if e == 0 {
        // Subnormal or zero: `m * 2^-24`, exact in a 32-bit float.
        let v = m as f32 * (1.0 / 16_777_216.0);
        return if sign != 0 { -v } else { v };
    }
    f32::from_bits(sign | (e + 112) << 23 | m << 13)
}

/// `x` rounded to the nearest 16-bit float.
pub fn round_f16(x: f32) -> f32 {
    f16_value(f16_bits(x))
}

/// The values of every table, in memory.
enum Store {
    F32(Vec<f32>),
    F16(Vec<u16>),
    /// Memory-mapped from the file ([`LeafTables::map_as`]): the file's own values, lane
    /// by lane (`[node][lane][bb][sb]`, little-endian `f32`; with a rake, each node's rake
    /// shares after its shares), from byte `start`; rounded to 16-bit floats as they are
    /// read when `half`. The rake's shares are read from here too, not from a store of
    /// their own.
    Mapped {
        map: Mmap,
        start: usize,
        half: bool,
    },
}

/// The leaf tables of one blueprint.
///
/// In memory a cell's lanes are side by side, `[node][bb][sb][lane]`, so a flop solve
/// reads every lane of a pair of buckets at once; the file (and each part of a build)
/// holds them lane by lane, `[node][lane][bb][sb]`, and [`LeafTables::load`] puts them
/// side by side as it reads, so the files are the same as before the layout changed.
pub struct LeafTables {
    pub header: Header,
    index: HashMap<u32, usize>,
    /// `[((node * buckets + bb) * buckets + sb) * lanes + lane]`.
    store: Store,
    /// With a rake, the rake's shares, laid out as `store`.
    rake: Option<Store>,
}

/// One node's table: in memory `[bb][sb][lane]`, mapped as the file holds it
/// (`[lane][bb][sb]`). Either way a read gives the same value, bit for bit.
#[derive(Clone, Copy)]
pub struct NodeTable<'a> {
    values: Values<'a>,
    buckets: usize,
    lanes: usize,
}

/// A node's values as they are held.
#[derive(Clone, Copy)]
enum Values<'a> {
    /// In memory, a cell's lanes side by side.
    F32(&'a [f32]),
    F16(&'a [u16]),
    /// The file's bytes, lane by lane, little-endian `f32`; rounded to 16-bit floats as
    /// they are read when `half` (as [`LeafValues::F16`] rounds them when it loads).
    File {
        bytes: &'a [u8],
        half: bool,
    },
}

impl NodeTable<'_> {
    /// The value of `cell` (`bb * buckets + sb`) in `lane`.
    #[inline]
    fn value(&self, cell: usize, lane: usize) -> f32 {
        match self.values {
            Values::F32(v) => v[cell * self.lanes + lane],
            Values::F16(v) => f16_value(v[cell * self.lanes + lane]),
            Values::File { bytes, half } => {
                // Lane by lane, a cell past the end would read the next lane: refused.
                assert!(cell < self.buckets * self.buckets, "cell {cell}");
                let i = 4 * (lane * self.buckets * self.buckets + cell);
                let x = f32::from_le_bytes(bytes[i..i + 4].try_into().unwrap());
                if half {
                    f16_value(f16_bits(x))
                } else {
                    x
                }
            }
        }
    }

    /// The big blind's pot share in `lane` for big blind flop bucket `bb` against small
    /// blind flop bucket `sb`.
    #[inline]
    pub fn get(&self, bb: usize, sb: usize, lane: usize) -> f32 {
        assert!(lane < self.lanes, "lane {lane} of {}", self.lanes);
        self.value(bb * self.buckets + sb, lane)
    }

    /// Every lane of a cell, into `out` (as long as the table's lanes).
    #[inline]
    pub fn cell(&self, bb: usize, sb: usize, out: &mut [f32]) {
        let i = (bb * self.buckets + sb) * self.lanes;
        match self.values {
            Values::F32(v) => out.copy_from_slice(&v[i..i + self.lanes]),
            Values::F16(v) => {
                for (o, &h) in out.iter_mut().zip(&v[i..i + self.lanes]) {
                    *o = f16_value(h);
                }
            }
            Values::File { .. } => {
                assert_eq!(out.len(), self.lanes, "a value for every lane");
                let cell = bb * self.buckets + sb;
                for (lane, o) in out.iter_mut().enumerate() {
                    *o = self.value(cell, lane);
                }
            }
        }
    }
}

impl<'a> NodeTable<'a> {
    /// One lane of the table, read a cell at a time.
    pub fn lane(self, lane: usize) -> Lane<'a> {
        assert!(lane < self.lanes, "lane {lane} of {}", self.lanes);
        Lane::Node(self, lane)
    }
}

/// One lane of a table, `[bb * buckets + sb]`, read a cell at a time: a lane of a node's
/// table (where a cell's lanes sit side by side), or a plain slice of shares.
#[derive(Clone, Copy)]
pub enum Lane<'a> {
    Slice(&'a [f32]),
    Node(NodeTable<'a>, usize),
}

impl Lane<'_> {
    /// The cells: `buckets * buckets`.
    pub fn len(&self) -> usize {
        match self {
            Lane::Slice(s) => s.len(),
            Lane::Node(t, _) => t.buckets * t.buckets,
        }
    }

    pub fn is_empty(&self) -> bool {
        self.len() == 0
    }

    /// The share in cell `cell` (`bb * buckets + sb`): the value the lane-by-lane table
    /// held there, bit for bit.
    #[inline]
    pub fn at(&self, cell: usize) -> f32 {
        match self {
            Lane::Slice(s) => s[cell],
            Lane::Node(t, lane) => t.value(cell, *lane),
        }
    }
}

impl<'a> From<&'a [f32]> for Lane<'a> {
    fn from(s: &'a [f32]) -> Lane<'a> {
        Lane::Slice(s)
    }
}

impl std::fmt::Debug for Lane<'_> {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        match self {
            Lane::Slice(s) => write!(f, "Lane::Slice({} cells)", s.len()),
            Lane::Node(t, lane) => write!(
                f,
                "Lane::Node(lane {lane} of {}, {} cells)",
                t.lanes,
                self.len()
            ),
        }
    }
}

fn bad_lanes(lanes: usize) -> Option<io::Error> {
    (lanes != MODICUM_LANES && lanes != BOTH_LANES).then(|| {
        io::Error::new(
            io::ErrorKind::InvalidData,
            format!("{lanes} lanes: a table has {MODICUM_LANES} or {BOTH_LANES}"),
        )
    })
}

impl LeafTables {
    /// The table of abstract node `node`; `None` when the node has no table.
    pub fn node(&self, node: u32) -> Option<NodeTable<'_>> {
        self.node_in(0, node)
    }

    /// The expected rake's share of the pot at abstract node `node`, laid out as
    /// [`LeafTables::node`]; `None` when the node has no table or the tables are unraked.
    /// The small blind's share is 1 less the big blind's and this.
    pub fn node_rake(&self, node: u32) -> Option<NodeTable<'_>> {
        if !self.header.is_raked() {
            return None;
        }
        self.node_in(1, node)
    }

    /// Block 0 of a node, its shares, or block 1, its rake's shares.
    fn node_in(&self, block: usize, node: u32) -> Option<NodeTable<'_>> {
        let &i = self.index.get(&node)?;
        let (b, lanes) = (self.header.buckets, self.header.lanes);
        let size = b * b * lanes;
        // In memory the rake's shares have a store of their own; mapped, both blocks are
        // in the file.
        let store = match (block, &self.rake) {
            (1, Some(rake)) => rake,
            _ => &self.store,
        };
        let values = match store {
            Store::Mapped { map, start, half } => {
                // With a rake, each node's rake shares follow its shares in the file.
                let blocks = if self.header.is_raked() { 2 } else { 1 };
                let from = start + 4 * (i * blocks + block) * size;
                // The node's table is about to be read whole (a flop solve reads most of
                // its cells): ask for all of it at once rather than a page at a time.
                #[cfg(unix)]
                let _ = map.advise_range(blueprint::Advice::WillNeed, from, 4 * size);
                Values::File {
                    bytes: &map[from..from + 4 * size],
                    half: *half,
                }
            }
            Store::F32(v) => Values::F32(&v[i * size..(i + 1) * size]),
            Store::F16(v) => Values::F16(&v[i * size..(i + 1) * size]),
        };
        Some(NodeTable {
            values,
            buckets: b,
            lanes,
        })
    }

    /// The big blind's pot share at abstract node `node` in `lane`, `[bb][sb]` (big blind
    /// flop bucket by small blind flop bucket), as a copy; `None` when the node has no table.
    pub fn table(&self, node: u32, lane: usize) -> Option<Vec<f32>> {
        let t = self.node(node)?;
        let b = self.header.buckets;
        Some(
            (0..b * b)
                .map(|cell| t.get(cell / b, cell % b, lane))
                .collect(),
        )
    }

    /// How the values are read: as the file holds them, or rounded to 16-bit floats.
    pub fn precision(&self) -> LeafValues {
        match self.store {
            Store::F32(_) => LeafValues::F32,
            Store::F16(_) => LeafValues::F16,
            Store::Mapped { half, .. } => {
                if half {
                    LeafValues::F16
                } else {
                    LeafValues::F32
                }
            }
        }
    }

    /// Whether the values are memory-mapped from the file ([`LeafTables::map_as`]) rather
    /// than held in memory.
    pub fn is_mapped(&self) -> bool {
        matches!(self.store, Store::Mapped { .. })
    }

    /// The bytes the values take: in memory, or for mapped tables the file's values (which
    /// are resident only as far as they have been read and kept).
    pub fn value_bytes(&self) -> usize {
        let bytes = |store: &Store| match store {
            Store::F32(v) => v.len() * 4,
            Store::F16(v) => v.len() * 2,
            Store::Mapped { .. } => {
                let h = &self.header;
                let blocks = if h.is_raked() { 2 } else { 1 };
                blocks * h.nodes.len() * h.lanes * h.buckets * h.buckets * 4
            }
        };
        bytes(&self.store) + self.rake.as_ref().map_or(0, bytes)
    }

    /// Every value in the file's order, `[node][lane][big blind bucket][small blind bucket]`
    /// (with a rake, each node's rake shares right after its shares, the same way).
    pub fn file_values(&self) -> Vec<f32> {
        let (b, lanes) = (self.header.buckets, self.header.lanes);
        let blocks = if self.header.is_raked() { 2 } else { 1 };
        let mut out = Vec::with_capacity(blocks * self.header.nodes.len() * lanes * b * b);
        for &node in &self.header.nodes {
            let shares = self.node(node).expect("a node of the header");
            let rake = self.node_rake(node);
            for t in std::iter::once(shares).chain(rake) {
                for lane in 0..lanes {
                    out.extend((0..b * b).map(|cell| t.get(cell / b, cell % b, lane)));
                }
            }
        }
        out
    }

    /// Writes the table file. Tables held in 16-bit floats are refused: the file holds the
    /// 32-bit values.
    pub fn save(&self, path: &Path) -> io::Result<()> {
        if self.precision() != LeafValues::F32 {
            return Err(io::Error::new(
                io::ErrorKind::InvalidInput,
                "tables held in f16 are not saved: the file holds the f32 values",
            ));
        }
        let mut f = io::BufWriter::new(std::fs::File::create(path)?);
        write_header(&mut f, &self.header)?;
        write_f32s(&mut f, &self.file_values())?;
        f.flush()
    }

    /// The header of a table file, without its values.
    pub fn read_header(path: &Path) -> io::Result<Header> {
        let mut f = io::BufReader::new(std::fs::File::open(path)?);
        read_header_from(&mut f)
    }

    /// The tables of a file, as it holds them (32-bit floats).
    pub fn load(path: &Path) -> io::Result<LeafTables> {
        LeafTables::load_as(path, LeafValues::F32)
    }

    /// The tables of a file, read into memory ([`Load::Read`], as [`LeafTables::load_as`])
    /// or memory-mapped ([`Load::Map`], as [`LeafTables::map_as`]): the same values either
    /// way.
    pub fn open_as(path: &Path, values: LeafValues, load: Load) -> io::Result<LeafTables> {
        match load {
            Load::Read => LeafTables::load_as(path, values),
            Load::Map => LeafTables::map_as(path, values),
        }
    }

    /// The tables of a file, memory-mapped rather than read: the file's values are read
    /// where they lie (lane by lane, the file's order), as a flop solve asks for them, and
    /// rounded to 16-bit floats as they are read when `values` is [`LeafValues::F16`]. Every
    /// value is the one [`LeafTables::load_as`] gives, bit for bit, and a file is refused for
    /// the same reasons (a header that isn't one, lanes other than 7 or 16, a file shorter or
    /// longer than its header says). Only the pages a decision touches are read, and the
    /// system can drop them again: the 22 GB of the 200bb tables need not fit in memory.
    pub fn map_as(path: &Path, values: LeafValues) -> io::Result<LeafTables> {
        let file = std::fs::File::open(path)?;
        let (header, header_len) = read_header_and_len(&mut io::BufReader::new(&file))?;
        if let Some(e) = bad_lanes(header.lanes) {
            return Err(e);
        }
        // The values follow the magic, the header's length and the header.
        let start = 16 + header_len as usize;
        let (b, lanes) = (header.buckets, header.lanes);
        let blocks = if header.is_raked() { 2 } else { 1 };
        let bytes = 4 * blocks * header.nodes.len() * lanes * b * b;
        let len = file.metadata()?.len() as usize;
        if len < start + bytes {
            return Err(io::Error::new(
                io::ErrorKind::UnexpectedEof,
                "failed to fill whole buffer",
            ));
        }
        if len > start + bytes {
            return Err(io::Error::new(
                io::ErrorKind::InvalidData,
                "the file is longer than its header says",
            ));
        }
        let map = blueprint::probs::map_file(&file, blueprint::Advice::Normal)?;
        if map.len() != len {
            return Err(io::Error::new(
                io::ErrorKind::InvalidData,
                "the leaf table file changed while it was opened",
            ));
        }
        let store = Store::Mapped {
            map,
            start,
            half: values == LeafValues::F16,
        };
        // Mapped, the rake's shares (with a rake) are read from the file too.
        Ok(LeafTables::from_stores(header, store, None))
    }

    /// The tables of a file, held as `values`.
    pub fn load_as(path: &Path, values: LeafValues) -> io::Result<LeafTables> {
        let mut f = io::BufReader::new(std::fs::File::open(path)?);
        let header = read_header_from(&mut f)?;
        if let Some(e) = bad_lanes(header.lanes) {
            return Err(e);
        }
        let (b, lanes) = (header.buckets, header.lanes);
        let node_values = lanes * b * b;
        let n = header.nodes.len() * node_values;
        // Read a node at a time straight into the table: a 200bb table is 22 GB at 16
        // lanes, so a second copy of it would double the memory a load needs.
        let empty = || match values {
            LeafValues::F32 => Store::F32(Vec::with_capacity(n)),
            LeafValues::F16 => Store::F16(Vec::with_capacity(n)),
        };
        let mut store = empty();
        let mut rake = header.is_raked().then(empty);
        let mut bytes = vec![0u8; node_values * 4];
        let mut lane_major = vec![0f32; node_values];
        for _ in 0..header.nodes.len() {
            for to in std::iter::once(&mut store).chain(rake.as_mut()) {
                f.read_exact(&mut bytes)?;
                for (x, c) in lane_major.iter_mut().zip(bytes.chunks_exact(4)) {
                    *x = f32::from_le_bytes([c[0], c[1], c[2], c[3]]);
                }
                push_side_by_side(to, &lane_major, lanes, b * b);
            }
        }
        if f.read(&mut [0u8; 1])? != 0 {
            return Err(io::Error::new(
                io::ErrorKind::InvalidData,
                "the file is longer than its header says",
            ));
        }
        Ok(LeafTables::from_stores(header, store, rake))
    }

    fn from_stores(header: Header, store: Store, rake: Option<Store>) -> LeafTables {
        if !matches!(store, Store::Mapped { .. }) {
            assert_eq!(
                header.is_raked(),
                rake.is_some(),
                "raked tables hold the rake's shares"
            );
        }
        let index = header
            .nodes
            .iter()
            .enumerate()
            .map(|(i, &n)| (n, i))
            .collect();
        LeafTables {
            header,
            index,
            store,
            rake,
        }
    }
}

/// One node's values, lane by lane (`[lane][cell]`), added to `store` side by side
/// (`[cell][lane]`).
fn push_side_by_side(store: &mut Store, lane_major: &[f32], lanes: usize, cells: usize) {
    let at = |cell: usize, lane: usize| lane_major[lane * cells + cell];
    match store {
        Store::F32(v) => {
            v.extend((0..cells).flat_map(|cell| (0..lanes).map(move |lane| at(cell, lane))))
        }
        Store::F16(v) => v.extend(
            (0..cells).flat_map(|cell| (0..lanes).map(move |lane| f16_bits(at(cell, lane)))),
        ),
        Store::Mapped { .. } => unreachable!("values are pushed into tables in memory"),
    }
}

fn read_header_from(f: &mut impl Read) -> io::Result<Header> {
    Ok(read_header_and_len(f)?.0)
}

/// The header of a table file and its length in bytes (the values start 16 bytes after it:
/// the magic and the length come first).
fn read_header_and_len(f: &mut impl Read) -> io::Result<(Header, u64)> {
    let bad = |m: &str| io::Error::new(io::ErrorKind::InvalidData, m.to_string());
    let mut magic = [0u8; 8];
    f.read_exact(&mut magic)?;
    let keyed = match &magic {
        m if m == MAGIC => false,
        m if m == MAGIC_KEYED => true,
        _ => return Err(bad("not a leaf table file")),
    };
    let mut len = [0u8; 8];
    f.read_exact(&mut len)?;
    let len = u64::from_le_bytes(len);
    if len > 1 << 30 {
        return Err(bad("a leaf table header too long"));
    }
    let mut header = vec![0u8; len as usize];
    f.read_exact(&mut header)?;
    let header: Header = serde_json::from_slice(&header)?;
    if keyed != is_keyed(&header) {
        return Err(bad(
            "the leaf table file's magic and its header disagree on groups or cells",
        ));
    }
    Ok((header, len))
}

/// Whether a header needs [`MAGIC_KEYED`].
fn is_keyed(header: &Header) -> bool {
    header.groups.is_some() || header.cells.is_some()
}

/// The start of a table file: the magic and the header (the values follow it).
pub fn write_header(f: &mut impl Write, header: &Header) -> io::Result<()> {
    f.write_all(if is_keyed(header) { MAGIC_KEYED } else { MAGIC })?;
    let header = serde_json::to_vec(header)?;
    f.write_all(&(header.len() as u64).to_le_bytes())?;
    f.write_all(&header)
}

/// Values as little-endian f32, the table file's format.
pub fn write_f32s(f: &mut impl Write, values: &[f32]) -> io::Result<()> {
    let mut buf = Vec::with_capacity(1 << 20);
    for chunk in values.chunks(1 << 18) {
        buf.clear();
        for x in chunk {
            buf.extend_from_slice(&x.to_le_bytes());
        }
        f.write_all(&buf)?;
    }
    Ok(())
}

/// FNV-1a over bytes, continuing from `h` (start from [`FNV_START`]).
pub fn fnv(mut h: u64, bytes: &[u8]) -> u64 {
    for &b in bytes {
        h ^= b as u64;
        h = h.wrapping_mul(0x0100_0000_01b3);
    }
    h
}

pub const FNV_START: u64 = 0xcbf2_9ce4_8422_2325;

/// FNV-1a over a file's bytes, as hex: ties a table file to its strategy file. Read in
/// slices, so hashing a 0.5 GB strategy file doesn't hold it all in memory, and where the
/// system allows without filling the file cache with it (`blueprint::probs::open_uncached`:
/// macOS; elsewhere a plain read).
pub fn file_hash(path: &Path) -> io::Result<String> {
    let mut f = blueprint::probs::open_uncached(path)?;
    let mut buf = vec![0u8; 1 << 20];
    let mut h = FNV_START;
    loop {
        let k = f.read(&mut buf)?;
        if k == 0 {
            break;
        }
        h = fnv(h, &buf[..k]);
    }
    Ok(format!("{h:016x}"))
}

/// The abstract decision points where a turn starts (reached from the flop with chips
/// behind), in id order.
pub fn turn_starts<B>(bp: &blueprint::play::Blueprint<B>) -> Vec<u32>
where
    B: Bucketer,
{
    turn_starts_in(bp.game().tree())
}

/// The turn starts of any abstract betting tree (for sizing the tables of a bigger game).
pub fn turn_starts_in(tree: &abstract_game::tree::BettingTree) -> Vec<u32> {
    let mut out = Vec::new();
    for id in 0..tree.len() as u32 {
        if tree.node(id).street != Street::Flop {
            continue;
        }
        for e in tree.edges(id) {
            if let Next::Decision(n) = e.next() {
                if tree.node(n).street == Street::Turn {
                    out.push(n);
                }
            }
        }
    }
    out.sort_unstable();
    out.dedup();
    out
}

/// The abstract decision points where a flop starts (reached from the preflop with chips
/// behind), in id order: the leaves of a preflop search.
pub fn flop_starts<B>(bp: &blueprint::play::Blueprint<B>) -> Vec<u32>
where
    B: Bucketer,
{
    flop_starts_in(bp.game().tree())
}

/// The flop starts of any abstract betting tree.
pub fn flop_starts_in(tree: &abstract_game::tree::BettingTree) -> Vec<u32> {
    let mut out = Vec::new();
    for id in 0..tree.len() as u32 {
        if tree.node(id).street != Street::Preflop {
            continue;
        }
        for e in tree.edges(id) {
            if let Next::Decision(n) = e.next() {
                if tree.node(n).street == Street::Flop {
                    out.push(n);
                }
            }
        }
    }
    out.sort_unstable();
    out.dedup();
    out
}

/// One random deal and its buckets: `[flop, turn, river][small blind, big blind]`, and the
/// showdown result as an abstract `Payoff` row (0 small blind wins, 1 tie, 2 big blind).
/// For a table's pot of two ([`LeafGame`]) the small blind's slot is the player in position
/// and the big blind's the player out of position.
#[derive(Clone, Copy, Debug)]
pub struct Deal {
    pub buckets: [[u64; 2]; 3],
    /// The two hands' starting-hand classes: small blind, big blind.
    pub classes: [u8; 2],
    pub result: usize,
}

impl Deal {
    /// The deal's cell in a table of `start`'s leaves with `nb` cells a side:
    /// `big blind * nb + small blind`.
    fn cell(&self, start: Start, nb: usize) -> usize {
        let [s, b] = match start {
            Start::Turn => self.buckets[0],
            Start::Flop => self.classes.map(|c| c as u64),
        };
        assert!(
            (s as usize) < nb && (b as usize) < nb,
            "a cell out of range"
        );
        b as usize * nb + s as usize
    }
}

pub(crate) fn deal<B: Bucketer>(bucketer: &B, seed: u64, index: u64) -> Deal {
    let mut cards: [Card; 52] = std::array::from_fn(|i| i as Card);
    let mut h = mix(seed ^ mix(index.wrapping_add(0x9E37_79B9_7F4A_7C15)));
    for i in 0..9 {
        h = mix(h.wrapping_add(i as u64));
        let j = i + (h % (52 - i) as u64) as usize;
        cards.swap(i, j);
    }
    let sb = [cards[0], cards[1]];
    let bb = [cards[2], cards[3]];
    let board = &cards[4..9];
    let mut buckets = [[0u64; 2]; 3];
    for (s, len) in [3usize, 4, 5].into_iter().enumerate() {
        buckets[s] = [
            bucketer.bucket(sb, &board[..len]),
            bucketer.bucket(bb, &board[..len]),
        ];
    }
    let full = eval::Hand::from_cards(&board.iter().map(|&c| eval_card(c)).collect::<Vec<_>>());
    let v = |h: [Card; 2]| {
        full.add(eval_card(h[0]))
            .add(eval_card(h[1]))
            .eval7()
            .value()
    };
    let (s, b) = (v(sb), v(bb));
    let result = match s.cmp(&b) {
        std::cmp::Ordering::Greater => 0,
        std::cmp::Ordering::Equal => 1,
        std::cmp::Ordering::Less => 2,
    };
    Deal {
        buckets,
        classes: [preflop_class(sb), preflop_class(bb)],
        result,
    }
}

/// The kind an action is biased as: 0 fold, 1 check or call, 2 bet or raise.
pub(crate) fn kind(a: Action) -> usize {
    match a {
        Action::Fold => 0,
        Action::Check | Action::Call => 1,
        Action::RaiseTo(_) => 2,
    }
}

/// The bias a lane of a table with `lanes` lanes puts on `player` (0 small blind, 1 big
/// blind): the kind favoured, or `None` for the blueprint.
pub(crate) fn lane_bias(lanes: usize, lane: usize, player: usize) -> Option<usize> {
    lane_choices(lanes, lane)[player].checked_sub(1)
}

/// `probs` biased toward `kind` (multiplied by [`BIAS`], renormalized).
pub fn biased(probs: &[f64], kinds: &[usize], favoured: usize, out: &mut [f64]) {
    let mut total = 0.0;
    for ((o, &p), &k) in out.iter_mut().zip(probs).zip(kinds) {
        *o = if k == favoured { p * BIAS } else { p };
        total += *o;
    }
    if total > 0.0 {
        out.iter_mut().for_each(|o| *o /= total);
    }
}

/// A game whose leaf tables [`build_part`] builds: the heads-up blueprint, or a table
/// blueprint's pots of two (Phase 8b, `crate::table_leaf::TableLeaves`). A table's values
/// are player 0's shares of the pot: heads-up the big blind's, at a table the player out of
/// position's (the first of `crate::street::pot_seats`). In a [`Deal`] player 0 is the big
/// blind's slot and player 1 (heads-up the small blind, at a table the player in position)
/// the small blind's, and a lane's choices are `[player 1, player 0]` ([`lane_choices`]).
pub trait LeafGame: Sync {
    type Bucketer: Bucketer + Sync;
    /// What a build at a rake reads its payoffs from, made once a build ([`LeafGame::payoffs`]).
    type Payoffs: Sync;
    /// The bucketer the deals are bucketed with.
    fn deal_bucketer(&self) -> &Self::Bucketer;
    /// The tables' nodes at `start`, in id order.
    fn leaf_nodes(&self, start: Start) -> Vec<u32>;
    /// The cells on each side of a table at `start`.
    fn leaf_cells(&self, start: Start) -> usize;
    /// What the tables at `start` are keyed by and where each is solved: by default a table
    /// per decision point of [`LeafGame::leaf_nodes`], solved there (the header's `groups` left
    /// out, as before). A blueprint with shared storage keys them by group and solves each at
    /// a representative member (part 6 of `docs/research/runs/s1b/blueprint2/INTERFACES.md`,
    /// `crate::table_leaf::TableLeaves`); [`build`] and the cloud job's parts follow the plan.
    fn leaf_plan(&self, start: Start) -> LeafPlan {
        let nodes = self.leaf_nodes(start);
        LeafPlan {
            keys: nodes.clone(),
            solve_at: nodes,
            groups: None,
        }
    }
    /// The cells, when they are not the blueprint's flop buckets ([`crate::cells`]): the
    /// header's `cells`. By default none.
    fn leaf_cells_info(&self) -> Option<CellsInfo> {
        None
    }
    /// Player 0's chips in, and the pot, at decision point `node`.
    fn committed_and_pot(&self, node: u32) -> (f64, f64);
    /// The game's big blind, in its chips (a rake in big blinds is read at it).
    fn big_blind(&self) -> nlhe::Chips;
    /// The payoffs of a build at `rake` (in the game's chips), or why the game has none.
    fn payoffs(&self, rake: &Rake) -> io::Result<Self::Payoffs>;
    /// Player 0's net chips over the hand, in each of the first `lanes` lanes of `out`, from
    /// decision point `node`, with the deal's buckets and result, paid from `payoffs`; with
    /// `RAKED`, the rake the hand pays in each lane of `rake` too.
    fn walk<const RAKED: bool>(
        &self,
        payoffs: &Self::Payoffs,
        node: u32,
        d: &Deal,
        lanes: usize,
        out: &mut [f64; MAX_LANES],
        rake: &mut [f64; MAX_LANES],
    );
}

impl<B: Bucketer + Sync> LeafGame for blueprint::play::Blueprint<B> {
    type Bucketer = B;
    /// The blueprint's tree raked as the table is, `None` when its own tree is at that rake.
    type Payoffs = Option<BettingTree>;
    fn deal_bucketer(&self) -> &B {
        self.game().bucketer()
    }
    fn leaf_nodes(&self, start: Start) -> Vec<u32> {
        start.nodes(self)
    }
    fn leaf_cells(&self, start: Start) -> usize {
        start.cells(self)
    }
    fn committed_and_pot(&self, node: u32) -> (f64, f64) {
        committed_and_pot(self, node)
    }
    fn big_blind(&self) -> nlhe::Chips {
        self.game().config().big_blind
    }
    fn payoffs(&self, rake: &Rake) -> io::Result<Option<BettingTree>> {
        payoff_tree(self, rake)
    }
    fn walk<const RAKED: bool>(
        &self,
        payoffs: &Option<BettingTree>,
        node: u32,
        d: &Deal,
        lanes: usize,
        out: &mut [f64; MAX_LANES],
        rake: &mut [f64; MAX_LANES],
    ) {
        Walker {
            bp: self,
            lanes,
            payoffs: payoffs.as_ref().unwrap_or_else(|| self.game().tree()),
        }
        .walk::<RAKED>(node, d, out, rake)
    }
}

impl<G: LeafGame + Send> LeafGame for std::sync::Arc<G> {
    type Bucketer = G::Bucketer;
    type Payoffs = G::Payoffs;
    fn deal_bucketer(&self) -> &G::Bucketer {
        (**self).deal_bucketer()
    }
    fn leaf_nodes(&self, start: Start) -> Vec<u32> {
        (**self).leaf_nodes(start)
    }
    fn leaf_cells(&self, start: Start) -> usize {
        (**self).leaf_cells(start)
    }
    fn leaf_plan(&self, start: Start) -> LeafPlan {
        (**self).leaf_plan(start)
    }
    fn leaf_cells_info(&self) -> Option<CellsInfo> {
        (**self).leaf_cells_info()
    }
    fn committed_and_pot(&self, node: u32) -> (f64, f64) {
        (**self).committed_and_pot(node)
    }
    fn big_blind(&self) -> nlhe::Chips {
        (**self).big_blind()
    }
    fn payoffs(&self, rake: &Rake) -> io::Result<G::Payoffs> {
        (**self).payoffs(rake)
    }
    fn walk<const RAKED: bool>(
        &self,
        payoffs: &G::Payoffs,
        node: u32,
        d: &Deal,
        lanes: usize,
        out: &mut [f64; MAX_LANES],
        rake: &mut [f64; MAX_LANES],
    ) {
        (**self).walk::<RAKED>(payoffs, node, d, lanes, out, rake)
    }
}

struct Walker<'a, B> {
    bp: &'a blueprint::play::Blueprint<B>,
    /// The lanes walked: [`MODICUM_LANES`] or [`BOTH_LANES`].
    lanes: usize,
    /// Where the payoffs are read: the blueprint's own tree, or that tree raked as the
    /// table is ([`payoff_tree`]; the same nodes and edges).
    payoffs: &'a BettingTree,
}

impl<B: Bucketer> Walker<'_, B> {
    /// The big blind's net chips over the hand, in each lane (the first `lanes` of `out`),
    /// from decision point `node`; with `RAKED`, the rake the hand pays too, in `rake`.
    fn walk<const RAKED: bool>(
        &self,
        node: u32,
        d: &Deal,
        out: &mut [f64; MAX_LANES],
        rake: &mut [f64; MAX_LANES],
    ) {
        let tree = self.bp.game().tree();
        let n = tree.node(node);
        let player = n.player as usize;
        let street = match n.street {
            Street::Flop => 0,
            Street::Turn => 1,
            Street::River => 2,
            s => panic!("a leaf subtree has no {s:?} decisions"),
        };
        let edges = tree.edges(node);
        let k = edges.len();
        assert!(k <= MAX_EDGES, "too many actions at a decision point");
        let mut probs = [0f64; MAX_EDGES];
        self.bp
            .strategy_into(node, d.buckets[street][player], &mut probs[..k]);
        let mut kinds = [0usize; MAX_EDGES];
        for (k, e) in kinds.iter_mut().zip(edges) {
            *k = kind(e.action);
        }
        let mut child = [[0f64; MAX_LANES]; MAX_EDGES];
        let mut child_rake = [[0f64; MAX_LANES]; MAX_EDGES];
        for (a, e) in edges.iter().enumerate() {
            if probs[a] == 0.0 {
                continue; // no lane ever takes it
            }
            match e.next() {
                Next::Decision(c) => self.walk::<RAKED>(c, d, &mut child[a], &mut child_rake[a]),
                Next::End(_) => {
                    // The payoff tree's own ending (the same edge, its own numbering).
                    let p = match self.payoffs.edges(node)[a].next() {
                        Next::End(q) => q,
                        Next::Decision(_) => unreachable!("the payoff tree is the same tree"),
                    };
                    let chips = self.payoffs.payoff(p).chips[d.result];
                    child[a] = [chips[1] as f64; MAX_LANES];
                    if RAKED {
                        // Net chips add up to minus the rake.
                        child_rake[a] = [-(chips[0] + chips[1]) as f64; MAX_LANES];
                    }
                }
            }
        }
        let mut biased_probs = [[0f64; MAX_EDGES]; 3];
        for (f, slot) in biased_probs.iter_mut().enumerate() {
            biased(&probs[..k], &kinds[..k], f, &mut slot[..k]);
        }
        for (lane, o) in out[..self.lanes].iter_mut().enumerate() {
            let w = match lane_bias(self.lanes, lane, player) {
                Some(f) => &biased_probs[f][..k],
                None => &probs[..k],
            };
            *o = (0..k).map(|a| w[a] * child[a][lane]).sum();
            if RAKED {
                rake[lane] = (0..k).map(|a| w[a] * child_rake[a][lane]).sum();
            }
        }
    }
}

/// The tree a build reads its payoffs from, at `rake`: `None` when the blueprint's own tree
/// is at that rake (always, without a rake, for a blueprint trained without one), else its
/// tree rebuilt at `rake` (the same nodes and edges, raked payoffs).
pub fn payoff_tree<B: Bucketer>(
    bp: &blueprint::play::Blueprint<B>,
    rake: &Rake,
) -> io::Result<Option<BettingTree>> {
    let config = bp.game().config();
    if config.rake == *rake {
        return Ok(None);
    }
    config
        .tree_with_rake(rake)
        .map(Some)
        .map_err(|e| io::Error::new(io::ErrorKind::InvalidInput, format!("{e:?}")))
}

/// The big blind's chips in and the pot at an abstract decision point.
fn committed_and_pot<B: Bucketer>(bp: &blueprint::play::Blueprint<B>, node: u32) -> (f64, f64) {
    let c = bp.game().config();
    let rules = Config::new(&[c.stack, c.stack], c.small_blind, c.big_blind, c.ante, 0)
        .expect("the blueprint's table is valid");
    let mut s = State::from_seed(&rules, 0);
    for a in bp.game().tree().line(node) {
        s.apply(a).expect("the tree holds legal lines");
    }
    let bb = s.big_blind_seat();
    (s.committed()[bb] as f64, s.pot() as f64)
}

/// Settings for [`build`].
#[derive(Clone, Debug)]
pub struct BuildConfig {
    pub deals: u64,
    pub seed: u64,
    /// Deals generated (in parallel) before the nodes walk them (in parallel).
    pub block: u64,
    /// [`MODICUM_LANES`] or [`BOTH_LANES`].
    pub lanes: usize,
    /// The leaves: turn starts (the flop search's) or flop starts (the preflop search's).
    pub start: Start,
    /// The table's rake in the blueprint's chips (Phase 10; [`Rake::NONE`] for none): the
    /// values are net of it, and the tables hold the rake's shares too. Turn starts only
    /// (the preflop search has no raked values yet).
    pub rake: Rake,
}

impl Default for BuildConfig {
    fn default() -> Self {
        BuildConfig {
            deals: 4_000_000,
            seed: 7,
            block: 1 << 16,
            lanes: MODICUM_LANES,
            start: Start::Turn,
            rake: Rake::NONE,
        }
    }
}

impl BuildConfig {
    /// A rake only on turn starts, and only a share of the pot.
    pub fn check_rake(&self) -> Result<(), String> {
        if self.rake.is_none() {
            return Ok(());
        }
        if !self.rake.is_valid() {
            return Err(format!(
                "the rake {:?} is not a share of the pot",
                self.rake
            ));
        }
        if !self.start.is_turn() {
            return Err("the preflop search's tables have no raked values yet".into());
        }
        Ok(())
    }
}

/// One part of a build: the tables of a run of turn starts, and the deals per cell (the
/// same for every part, since every part walks every deal).
pub struct Part {
    /// `[node][lane][big blind bucket][small blind bucket]`, for the part's nodes in order.
    pub q: Vec<f32>,
    /// With a rake, the rake's shares laid out as `q`; empty without one.
    pub rake: Vec<f32>,
    /// Values per node and block: lanes times cells.
    pub node_values: usize,
    /// Deals per cell, `[big blind bucket][small blind bucket]`.
    pub count: Vec<u64>,
    pub seconds: f64,
}

impl Part {
    /// The values as a table file holds them: `q`, or with a rake each node's shares then
    /// its rake shares.
    pub fn file_values(&self) -> std::borrow::Cow<'_, [f32]> {
        if self.rake.is_empty() {
            return std::borrow::Cow::Borrowed(&self.q);
        }
        let n = self.node_values.max(1);
        let mut out = Vec::with_capacity(self.q.len() + self.rake.len());
        for (q, r) in self.q.chunks_exact(n).zip(self.rake.chunks_exact(n)) {
            out.extend_from_slice(q);
            out.extend_from_slice(r);
        }
        std::borrow::Cow::Owned(out)
    }
}

/// Cell ranges a block is split into for the walk. Any split gives the same sums: a cell
/// is in one range only and adds its deals in the stream's order.
const SLICES: usize = 64;

/// Builds the tables of `nodes` (turn starts of `game` in table order, or flop starts with
/// `config.start` [`Start::Flop`]) over the deals of `config`. `stop` is asked between blocks
/// of deals; when it says yes the part is given up (`None`). `progress` gets the deals done
/// after each block.
pub fn build_part<G: LeafGame + ?Sized>(
    game: &G,
    nodes: &[u32],
    config: &BuildConfig,
    stop: &dyn Fn() -> bool,
    progress: impl FnMut(u64),
) -> Option<Part> {
    let payoffs = game
        .payoffs(&config.rake)
        .expect("the game has payoffs at the rake");
    build_part_with(game, &payoffs, nodes, config, stop, progress)
}

/// [`build_part`] with the payoffs [`LeafGame::payoffs`] gives for `config.rake` (made once
/// for every part of a job).
pub fn build_part_with<G: LeafGame + ?Sized>(
    game: &G,
    payoffs: &G::Payoffs,
    nodes: &[u32],
    config: &BuildConfig,
    stop: &dyn Fn() -> bool,
    progress: impl FnMut(u64),
) -> Option<Part> {
    if let Err(e) = config.check_rake() {
        panic!("{e}");
    }
    if config.rake.is_none() {
        build_walked::<G, false>(game, payoffs, nodes, config, stop, progress)
    } else {
        build_walked::<G, true>(game, payoffs, nodes, config, stop, progress)
    }
}

fn build_walked<G: LeafGame + ?Sized, const RAKED: bool>(
    game: &G,
    payoffs: &G::Payoffs,
    nodes: &[u32],
    config: &BuildConfig,
    stop: &dyn Fn() -> bool,
    mut progress: impl FnMut(u64),
) -> Option<Part> {
    let start = std::time::Instant::now();
    let bucketer = game.deal_bucketer();
    let nb = game.leaf_cells(config.start);
    let cells = nb * nb;
    let lanes = config.lanes;
    lane_choices(lanes, 0); // a known layout
    let at: Vec<(f64, f64)> = nodes.iter().map(|&n| game.committed_and_pot(n)).collect();
    // sums[node][cell][lane]: a cell's lanes side by side, so a range of cells is one slice;
    // with a rake, the rake's shares after the shares (`[node][block][cell][lane]`).
    let blocks = if RAKED { 2 } else { 1 };
    let mut sums: Vec<Vec<f64>> = vec![vec![0.0; blocks * cells * lanes]; nodes.len()];
    let mut count = vec![0u64; cells];
    // The cell ranges of the walk.
    let bounds: Vec<usize> = (0..=SLICES).map(|i| i * cells / SLICES).collect();
    let mut done = 0u64;
    while done < config.deals {
        if stop() {
            return None;
        }
        let n = config.block.min(config.deals - done);
        let deals: Vec<Deal> = (done..done + n)
            .into_par_iter()
            .map(|i| deal(bucketer, config.seed, i))
            .collect();
        // The block's deals by cell, and within a cell in the stream's order.
        let mut order: Vec<(u32, u32)> = deals
            .iter()
            .enumerate()
            .map(|(i, d)| (d.cell(config.start, nb) as u32, i as u32))
            .collect();
        order.sort_unstable();
        for &(cell, _) in &order {
            count[cell as usize] += 1;
        }
        // Where each cell range starts in `order`.
        let firsts: Vec<usize> = bounds
            .iter()
            .map(|&c| order.partition_point(|&(cell, _)| (cell as usize) < c))
            .collect();
        // One piece of work per node and cell range, each with its own slices of the sums
        // (the shares', and with a rake the rake shares').
        let mut work = Vec::with_capacity(nodes.len() * SLICES);
        for (i, sum) in sums.iter_mut().enumerate() {
            let (shares, rakes) = sum.split_at_mut(cells * lanes);
            let (mut rest, mut rest_rake) = (shares, rakes);
            for r in 0..SLICES {
                let width = (bounds[r + 1] - bounds[r]) * lanes;
                let (piece, tail) = rest.split_at_mut(width);
                rest = tail;
                let (rake_piece, rake_tail) = rest_rake.split_at_mut(if RAKED { width } else { 0 });
                rest_rake = rake_tail;
                if firsts[r] < firsts[r + 1] {
                    work.push((i, r, piece, rake_piece));
                }
            }
        }
        work.into_par_iter().for_each(|(i, r, piece, rake_piece)| {
            let (c, p) = at[i];
            let mut v = [0f64; MAX_LANES];
            let mut paid = [0f64; MAX_LANES];
            for &(cell, k) in &order[firsts[r]..firsts[r + 1]] {
                game.walk::<RAKED>(
                    payoffs,
                    nodes[i],
                    &deals[k as usize],
                    lanes,
                    &mut v,
                    &mut paid,
                );
                let at = (cell as usize - bounds[r]) * lanes;
                for (lane, x) in v[..lanes].iter().enumerate() {
                    piece[at + lane] += (x + c) / p;
                }
                if RAKED {
                    for (lane, x) in paid[..lanes].iter().enumerate() {
                        rake_piece[at + lane] += x / p;
                    }
                }
            }
        });
        done += n;
        progress(done);
    }
    let mut q = vec![0f32; nodes.len() * lanes * cells];
    let mut rake = vec![0f32; if RAKED { q.len() } else { 0 }];
    let mut lane_sum = vec![0f64; cells];
    for (block, values) in [&mut q, &mut rake].into_iter().enumerate().take(blocks) {
        for (i, sum) in sums.iter().enumerate() {
            let sum = &sum[block * cells * lanes..(block + 1) * cells * lanes];
            for lane in 0..lanes {
                for (cell, s) in lane_sum.iter_mut().enumerate() {
                    *s = sum[cell * lanes + lane];
                }
                let out = &mut values[(i * lanes + lane) * cells..(i * lanes + lane + 1) * cells];
                shrink(&lane_sum, &count, nb, out);
            }
        }
    }
    Some(Part {
        q,
        rake,
        node_values: lanes * cells,
        count,
        seconds: start.elapsed().as_secs_f64(),
    })
}

/// Deals per cell: the fewest, the median and the most.
pub fn cell_deals(count: &[u64]) -> [u64; 3] {
    let mut sorted = count.to_vec();
    sorted.sort_unstable();
    let n = sorted.len();
    [sorted[0], sorted[n / 2], sorted[n - 1]]
}

/// Builds the tables of `game` (made from `strategy`, hashed into the header) in one part,
/// held in memory, as its plan says ([`LeafGame::leaf_plan`]): table `i` keyed by
/// `keys[i]` and walked from `solve_at[i]`, the header recording the plan's `groups` and the
/// game's cells ([`LeafGame::leaf_cells_info`]); without either, as before, bit for bit.
/// `crate::leaf_job` builds the same tables in parts.
pub fn build<G: LeafGame + ?Sized>(
    game: &G,
    strategy: &Path,
    config: &BuildConfig,
    progress: impl FnMut(u64),
) -> io::Result<LeafTables> {
    config
        .check_rake()
        .map_err(|e| io::Error::new(io::ErrorKind::InvalidInput, e))?;
    let plan = game.leaf_plan(config.start);
    plan.check()
        .map_err(|e| io::Error::new(io::ErrorKind::InvalidData, e))?;
    let payoffs = game.payoffs(&config.rake)?;
    let part = build_part_with(game, &payoffs, &plan.solve_at, config, &|| false, progress)
        .expect("never stopped");
    let header = Header {
        nodes: plan.keys,
        buckets: game.leaf_cells(config.start),
        start: config.start,
        lanes: config.lanes,
        deals: config.deals,
        seed: config.seed,
        bias: BIAS,
        prior_deals: PRIOR_DEALS,
        strategy: strategy.display().to_string(),
        strategy_hash: file_hash(strategy)?,
        cell_deals: cell_deals(&part.count),
        seconds: part.seconds,
        rake: RakeInfo::of(&config.rake),
        groups: plan.groups,
        cells: game.leaf_cells_info(),
    };
    Ok(LeafTables::new(header, part.file_values().into_owned()))
}

impl LeafTables {
    /// Tables from a header and their values in the file's order (`[node][lane][bb][sb]`,
    /// in the header's node order), held as 32-bit floats.
    pub fn new(header: Header, q: Vec<f32>) -> LeafTables {
        LeafTables::new_as(header, q, LeafValues::F32)
    }

    /// [`LeafTables::new`], held as `values`. With a raked header `q` holds each node's
    /// rake shares after its shares, as the file does.
    pub fn new_as(header: Header, q: Vec<f32>, values: LeafValues) -> LeafTables {
        assert!(bad_lanes(header.lanes).is_none(), "7 or 16 lanes");
        let (b, lanes) = (header.buckets, header.lanes);
        let node_values = lanes * b * b;
        let blocks = if header.is_raked() { 2 } else { 1 };
        assert_eq!(q.len(), blocks * header.nodes.len() * node_values);
        let n = header.nodes.len() * node_values;
        let empty = || match values {
            LeafValues::F32 => Store::F32(Vec::with_capacity(n)),
            LeafValues::F16 => Store::F16(Vec::with_capacity(n)),
        };
        let mut store = empty();
        let mut rake = header.is_raked().then(empty);
        for node in q.chunks_exact((blocks * node_values).max(1)) {
            let (shares, rake_shares) = node.split_at(node_values);
            push_side_by_side(&mut store, shares, lanes, b * b);
            if let Some(r) = rake.as_mut() {
                push_side_by_side(r, rake_shares, lanes, b * b);
            }
        }
        LeafTables::from_stores(header, store, rake)
    }

    /// The same tables held in memory as `values` (rounded when that is f16).
    pub fn to_precision(&self, values: LeafValues) -> LeafTables {
        if self.is_mapped() {
            return LeafTables::new_as(self.header.clone(), self.file_values(), values);
        }
        let convert = |store: &Store| match (store, values) {
            (Store::F32(v), LeafValues::F32) => Store::F32(v.clone()),
            (Store::F16(v), LeafValues::F16) => Store::F16(v.clone()),
            (Store::F32(v), LeafValues::F16) => {
                Store::F16(v.iter().map(|&x| f16_bits(x)).collect())
            }
            (Store::F16(v), LeafValues::F32) => {
                Store::F32(v.iter().map(|&h| f16_value(h)).collect())
            }
            (Store::Mapped { .. }, _) => unreachable!("mapped tables are copied above"),
        };
        LeafTables::from_stores(
            self.header.clone(),
            convert(&self.store),
            self.rake.as_ref().map(convert),
        )
    }
}

/// The sequential build the parallel one must match bit for bit: every node walks every
/// deal in the stream's order (the build as it was before parts). For tests.
#[doc(hidden)]
pub fn build_reference<G: LeafGame + ?Sized>(
    game: &G,
    nodes: &[u32],
    config: &BuildConfig,
) -> Vec<f32> {
    let bucketer = game.deal_bucketer();
    let nb = game.leaf_cells(config.start);
    let cells = nb * nb;
    let lanes = config.lanes;
    let raked = !config.rake.is_none();
    let payoffs = game
        .payoffs(&config.rake)
        .expect("the game has payoffs at the rake");
    let at: Vec<(f64, f64)> = nodes.iter().map(|&n| game.committed_and_pot(n)).collect();
    let mut count = vec![0u64; cells];
    // `[node][block][lane][cell]`: the shares, then with a rake the rake's shares.
    let blocks = if raked { 2 } else { 1 };
    let mut sums = vec![vec![0.0; blocks * lanes * cells]; nodes.len()];
    for i in 0..config.deals {
        let d = deal(bucketer, config.seed, i);
        let cell = d.cell(config.start, nb);
        count[cell] += 1;
        for (k, &node) in nodes.iter().enumerate() {
            let (c, p) = at[k];
            let mut v = [0f64; MAX_LANES];
            let mut paid = [0f64; MAX_LANES];
            if raked {
                game.walk::<true>(&payoffs, node, &d, lanes, &mut v, &mut paid);
            } else {
                game.walk::<false>(&payoffs, node, &d, lanes, &mut v, &mut paid);
            }
            for (lane, x) in v[..lanes].iter().enumerate() {
                sums[k][lane * cells + cell] += (x + c) / p;
            }
            if raked {
                for (lane, x) in paid[..lanes].iter().enumerate() {
                    sums[k][(lanes + lane) * cells + cell] += x / p;
                }
            }
        }
    }
    // The file's order: each node's blocks in turn, lane by lane.
    let mut q = vec![0f32; nodes.len() * blocks * lanes * cells];
    for (k, sum) in sums.iter().enumerate() {
        for row in 0..blocks * lanes {
            let at = (k * blocks * lanes + row) * cells;
            shrink(
                &sum[row * cells..(row + 1) * cells],
                &count,
                nb,
                &mut q[at..at + cells],
            );
        }
    }
    q
}

/// Cell means pulled toward the additive fit `row + column - all` by [`PRIOR_DEALS`].
fn shrink(sum: &[f64], count: &[u64], nb: usize, out: &mut [f32]) {
    let mut row = vec![(0.0, 0.0); nb];
    let mut col = vec![(0.0, 0.0); nb];
    let (mut all, mut all_n) = (0.0, 0.0);
    for i in 0..nb {
        for j in 0..nb {
            let (s, n) = (sum[i * nb + j], count[i * nb + j] as f64);
            row[i].0 += s;
            row[i].1 += n;
            col[j].0 += s;
            col[j].1 += n;
            all += s;
            all_n += n;
        }
    }
    let mean = |(s, n): (f64, f64), fallback: f64| if n > 0.0 { s / n } else { fallback };
    let grand = mean((all, all_n), 0.5);
    for i in 0..nb {
        let r = mean(row[i], grand);
        for j in 0..nb {
            let c = mean(col[j], grand);
            let prior = r + c - grand;
            let (s, n) = (sum[i * nb + j], count[i * nb + j] as f64);
            out[i * nb + j] = ((s + PRIOR_DEALS * prior) / (n + PRIOR_DEALS)) as f32;
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn bias_multiplies_and_renormalizes() {
        let probs = [0.2, 0.5, 0.2, 0.1];
        let kinds = [0, 1, 2, 2];
        let mut out = [0.0; 4];
        biased(&probs, &kinds, 2, &mut out);
        let total = 0.2 + 0.5 + 1.0 + 0.5;
        let want = [0.2 / total, 0.5 / total, 1.0 / total, 0.5 / total];
        for (a, b) in out.iter().zip(want) {
            assert!((a - b).abs() < 1e-12);
        }
        // A kind with no action changes nothing.
        biased(&[0.4, 0.6], &[1, 2], 0, &mut out[..2]);
        assert!((out[0] - 0.4).abs() < 1e-12 && (out[1] - 0.6).abs() < 1e-12);
    }

    #[test]
    fn lanes_bias_the_right_player() {
        let m = MODICUM_LANES;
        assert_eq!(lane_bias(m, 0, 0), None);
        assert_eq!(lane_bias(m, 0, 1), None);
        assert_eq!(lane_bias(m, 1, 0), Some(0));
        assert_eq!(lane_bias(m, 3, 0), Some(2));
        assert_eq!(lane_bias(m, 3, 1), None);
        assert_eq!(lane_bias(m, 4, 1), Some(0));
        assert_eq!(lane_bias(m, 6, 1), Some(2));
        assert_eq!(lane_bias(m, 6, 0), None);
        // The big blind's three lanes and the small blind's.
        assert_eq!(
            [0, 1, 2, 3].map(|c| lane_of(m, 0, c)),
            [0, 4, 5, 6].map(Some)
        );
        assert_eq!(
            [0, 1, 2, 3].map(|c| lane_of(m, c, 0)),
            [0, 1, 2, 3].map(Some)
        );
        assert_eq!(lane_of(m, 1, 1), None);
        // Sixteen: every pair, and the seven are among them with the same biases.
        let b = BOTH_LANES;
        for lane in 0..b {
            let [s, g] = lane_choices(b, lane);
            assert_eq!(lane_of(b, s, g), Some(lane));
            assert_eq!(lane_bias(b, lane, 0), s.checked_sub(1));
            assert_eq!(lane_bias(b, lane, 1), g.checked_sub(1));
        }
        for lane in 0..m {
            let [s, g] = lane_choices(m, lane);
            assert_eq!(lane_of(m, s, g), Some(lane));
            let both = lane_of(b, s, g).unwrap();
            for player in 0..2 {
                assert_eq!(lane_bias(m, lane, player), lane_bias(b, both, player));
            }
        }
    }

    #[test]
    fn every_half_float_comes_back_exactly() {
        for h in 0..=u16::MAX {
            let x = f16_value(h);
            let nan = (h & 0x7c00) == 0x7c00 && (h & 0x3ff) != 0;
            if nan {
                assert!(x.is_nan());
                assert!(f16_value(f16_bits(x)).is_nan());
            } else {
                assert_eq!(f16_bits(x), h, "{h:#06x} {x}");
            }
        }
        assert_eq!(f16_value(0x3c00), 1.0);
        assert_eq!(f16_value(0xc000), -2.0);
        assert_eq!(f16_value(0x0001), 2f32.powi(-24));
        assert_eq!(f16_value(0x7bff), 65504.0);
    }

    #[test]
    fn a_float_rounds_to_the_nearest_half_ties_to_even() {
        // The finite halves in order, as f64; a value's nearest is found by search.
        let mut halves: Vec<f64> = (0..0x7c00u16).map(|h| f16_value(h) as f64).collect();
        let neg: Vec<f64> = halves[1..].iter().map(|x| -x).collect();
        halves.extend(neg);
        halves.sort_by(|a, b| a.partial_cmp(b).unwrap());
        let check = |x: f32| {
            let got = f16_value(f16_bits(x)) as f64;
            let v = x as f64;
            if v.abs() >= 65520.0 {
                // At or past the halfway point to the next exponent: an infinity.
                assert!(got.is_infinite() && got.signum() == v.signum(), "{x}");
                return;
            }
            let i = halves.partition_point(|&h| h < v);
            let below = halves[i.saturating_sub(1)];
            let above = halves[i.min(halves.len() - 1)];
            let (db, da) = ((v - below).abs(), (above - v).abs());
            let want = if db < da {
                below
            } else if da < db {
                above
            } else {
                // A tie: the one with an even last bit.
                if f16_bits(below as f32) & 1 == 0 {
                    below
                } else {
                    above
                }
            };
            assert_eq!(got, want, "{x}: below {below} above {above}");
        };
        // Every tie and its neighbours, in every exponent (subnormals included).
        for h in 0..0x7bffu16 {
            let (a, b) = (f16_value(h) as f64, f16_value(h + 1) as f64);
            let mid = ((a + b) / 2.0) as f32; // exact: one more bit than a half
            for x in [
                mid,
                f32::from_bits(mid.to_bits() - 1),
                f32::from_bits(mid.to_bits() + 1),
            ] {
                check(x);
                check(-x);
            }
        }
        // And many others, from tiny to past the largest half.
        for k in 0..200_000u64 {
            let r = mix(k);
            let exp = (r % 40) as i32 - 26;
            let x = (1.0 + (r >> 20) as f64 / (1u64 << 44) as f64) * 2f64.powi(exp);
            check(x as f32);
            check(-x as f32);
        }
        check(0.0);
        assert_eq!(f16_bits(-0.0), 0x8000);
        assert_eq!(f16_bits(1e-9), 0);
        assert_eq!(f16_bits(f32::INFINITY), 0x7c00);
        assert!(f16_value(f16_bits(f32::NAN)).is_nan());
    }

    #[test]
    fn a_rounded_share_is_within_its_bound() {
        // The bound the docs give: within 2^-12 of a share's size, so about 0.00024 of
        // the pot on a share near 1, and 2^-25 near 0.
        for k in 0..100_000u64 {
            let x = ((mix(k) >> 40) as f64 / (1u64 << 24) as f64 * 4.0 - 1.5) as f32;
            let e = (round_f16(x) - x).abs() as f64;
            let size = (x.abs() as f64).max(2f64.powi(-14));
            assert!(e <= size * 2f64.powi(-11) + 1e-12, "{x}: {e}");
        }
    }

    fn header(nodes: Vec<u32>, buckets: usize, lanes: usize) -> Header {
        Header {
            start: Start::Turn,
            nodes,
            buckets,
            lanes,
            deals: 10,
            seed: 1,
            bias: BIAS,
            prior_deals: PRIOR_DEALS,
            strategy: "s.bps".into(),
            strategy_hash: "0".into(),
            cell_deals: [1, 2, 3],
            seconds: 0.0,
            rake: None,
            groups: None,
            cells: None,
        }
    }

    #[test]
    fn lanes_sit_side_by_side_and_the_file_is_as_before() {
        let dir = std::env::temp_dir().join(format!("leaf-layout-{}", std::process::id()));
        std::fs::create_dir_all(&dir).unwrap();
        for lanes in [MODICUM_LANES, BOTH_LANES] {
            let (b, nodes) = (3usize, vec![5u32, 9, 40]);
            // Distinct values in the file's order, `[node][lane][bb][sb]`.
            let q: Vec<f32> = (0..nodes.len() * lanes * b * b)
                .map(|k| k as f32 * 0.37 - 3.0)
                .collect();
            let t = LeafTables::new(header(nodes.clone(), b, lanes), q.clone());
            assert_eq!(t.precision(), LeafValues::F32);
            assert_eq!(t.value_bytes(), q.len() * 4);
            for (i, &node) in nodes.iter().enumerate() {
                let n = t.node(node).unwrap();
                let mut cell = vec![0f32; lanes];
                for bb in 0..b {
                    for sb in 0..b {
                        n.cell(bb, sb, &mut cell);
                        for lane in 0..lanes {
                            let want = q[((i * lanes + lane) * b + bb) * b + sb];
                            assert_eq!(n.get(bb, sb, lane), want);
                            assert_eq!(cell[lane], want);
                        }
                    }
                }
                for lane in 0..lanes {
                    let start = (i * lanes + lane) * b * b;
                    assert_eq!(t.table(node, lane).unwrap(), &q[start..start + b * b]);
                }
            }
            assert!(t.node(6).is_none() && t.table(6, 0).is_none());
            assert_eq!(t.file_values(), q);
            // Saved and read back: the file holds the values lane by lane, as before.
            let path = dir.join(format!("t{lanes}.leaf"));
            t.save(&path).unwrap();
            let bytes = std::fs::read(&path).unwrap();
            let mut want = Vec::new();
            write_header(&mut want, &t.header).unwrap();
            write_f32s(&mut want, &q).unwrap();
            assert_eq!(bytes, want);
            let back = LeafTables::load(&path).unwrap();
            assert_eq!(back.file_values(), q);
            // Held in f16: every value rounded, half the bytes, and not saved.
            let half = LeafTables::load_as(&path, LeafValues::F16).unwrap();
            assert_eq!(half.precision(), LeafValues::F16);
            assert_eq!(half.value_bytes(), q.len() * 2);
            let rounded: Vec<f32> = q.iter().map(|&x| round_f16(x)).collect();
            assert_eq!(half.file_values(), rounded);
            assert_eq!(t.to_precision(LeafValues::F16).file_values(), rounded);
            assert_eq!(half.to_precision(LeafValues::F32).file_values(), rounded);
            assert!(half.save(&dir.join("half.leaf")).is_err());
            let mut cell = vec![0f32; lanes];
            half.node(9).unwrap().cell(2, 1, &mut cell);
            for (lane, &x) in cell.iter().enumerate() {
                assert_eq!(x, round_f16(q[((lanes + lane) * b + 2) * b + 1]));
            }
        }
        let _ = std::fs::remove_dir_all(&dir);
    }

    #[test]
    fn shrink_keeps_full_cells_and_fills_empty_ones() {
        // 2 x 2: three cells with many deals, one empty.
        let count = [1000, 1000, 1000, 0];
        let sum = [100.0, 300.0, 500.0, 0.0]; // means 0.1, 0.3, 0.5, -
        let mut out = [0f32; 4];
        shrink(&sum, &count, 2, &mut out);
        assert!((out[0] - 0.1).abs() < 1e-3);
        assert!((out[1] - 0.3).abs() < 1e-3);
        assert!((out[2] - 0.5).abs() < 1e-3);
        // Row 1 mean 0.5, column 1 mean 0.3, all 0.3: prior 0.5.
        assert!((out[3] - 0.5).abs() < 1e-6);
    }
}
