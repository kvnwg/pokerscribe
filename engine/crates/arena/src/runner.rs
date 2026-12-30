//! Running a match: many deals, on every core, with fixed seeds.
//!
//! # Seats
//!
//! The button is always seat 0, so a seat number is a position: seat 1 is the small
//! blind, seat 2 the big blind and so on (heads-up, seat 0 is the button and small
//! blind and seat 1 the big blind). The agents move, not the button.
//!
//! `lineup` says which agent holds each place at the table. Rotation `r` moves every
//! place `r` seats clockwise: the agent of place `j` sits in seat `(j + r) % players`.
//!
//! - Plain play: deal `d` is played once, with rotation `d % players`, so every agent
//!   visits every seat equally often.
//! - Duplicate play: every deal is played with every rotation. Heads-up that is twice,
//!   seats swapped. With `[b, a, a, a, a, a]`, b sits in each seat in turn with a in the
//!   five others. Any other lineup works the same way. Rotations that give the same
//!   seating again are played once.
//! - Fixed rotation ([`MatchConfig::fixed_rotation`], L3's `DESIGN.md`, section 9): every
//!   deal is played once, with rotation `r`, on one thread in deal order, so an agent that
//!   learns from its hands meets them as one stream. Each hand is exactly the hand the
//!   duplicate match plays at that deal and rotation (the same cards, seats and private
//!   numbers, scored the same way), so the runs at rotations 0 to `players - 1` make the
//!   duplicate set, their rows pairing with the duplicate match's by deal and rotation.
//!
//! # Samples
//!
//! One sample per deal and agent: the agent's score averaged over all its seats in all
//! the replays of the deal. The win rate is the mean of the samples and its standard
//! error is `sd / sqrt(deals)`. Deals are independent; hands of the same deal are not,
//! which is the point of duplicate play.
//!
//! # Seeds
//!
//! Every random number comes from `seed`: the cards of deal `d`, and one private number
//! per seat and hand that the players draw their own randomness from (and, with
//! [`Stacks::Drawn`], each seat's stack). Deals are split into fixed blocks
//! ([`MatchConfig::block`], 32 by default), each block is added up in order and the blocks
//! are merged in order, so the result is the same to the last bit on 1 thread or 64. A thread
//! plays one block at a time, so a match keeps at most `deals / block` threads busy.
//!
//! A match can be played in shards ([`MatchConfig::first_deal`]): deals `first_deal` to
//! `first_deal + deals - 1` of the same seed. Every hand is the one the whole match plays,
//! so the shards' rows ([`run_match_rows`]) put end to end are the whole match's, row for
//! row; the shards' sums differ from the whole match's only in the last bits.
//!
//! # Rake and stacks (Phase 10)
//!
//! With [`MatchConfig::rake`] the house takes its chips from every hand as nlhe's raked
//! payouts do; every figure is net of it, and the report says what each agent paid.
//! [`MatchConfig::stacks`] gives the seats their own stacks: fixed per seat, or drawn per
//! deal from the seed (the same in every replay of the deal). The stacks belong to the
//! seats, so in duplicate play every agent plays every seat's stack. Both default to what
//! a match was before (no rake, equal stacks), with the same results to the last bit, and
//! a report without them has the same JSON.

use std::fmt;
use std::time::Instant;

use nlhe::{Chips, Config, ConfigError, Deal, Rake, Rng, MAX_PLAYERS};
use rayon::prelude::*;
use serde::{Deserialize, Serialize};

use crate::aivat::{Aivat, AivatParts, PART_NAMES};
use crate::equity::below;
use crate::hand::{play_hand_raked, Decisions};
use crate::luck::{ActualChips, AllInEquity, HandRecord, Scorer};
use crate::mix;
use crate::player::{Agent, Player};
use crate::report::{
    position_name, AgentResult, AivatResult, MatchReport, RakeReport, SeatResult, Timing, FORMAT,
};

/// The default of [`MatchConfig::max_runouts`]. On the test bots it gives the same
/// standard error as every board, to three digits (see the README).
pub const DEFAULT_MAX_RUNOUTS: u32 = 10_000;

/// The default of [`MatchConfig::block`]: deals a thread plays in a row.
pub const DEFAULT_BLOCK: u64 = 32;

fn default_block() -> u64 {
    DEFAULT_BLOCK
}

fn is_default_block(block: &u64) -> bool {
    *block == DEFAULT_BLOCK
}

fn is_zero(x: &u64) -> bool {
    *x == 0
}

/// Each seat's starting stack (Phase 10, D1). The button is seat 0, so a seat is a
/// position; the stacks stay with the seats when the agents rotate.
#[derive(Clone, Debug, Default, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum Stacks {
    /// Every seat starts with [`MatchConfig::stack`].
    #[default]
    Equal,
    /// Seat `s` starts with the `s`-th, in chips: one per seat.
    Seats(Vec<Chips>),
    /// For every deal, each seat's stack is drawn from these (in chips), each equally
    /// likely, from the deal's seed: the same in every replay of the deal.
    Drawn(Vec<Chips>),
}

/// The bots' stacks of `tools/simulate.py --stacks uneven`, in big blinds.
pub const UNEVEN_BB: [Chips; 7] = [15, 25, 40, 60, 100, 150, 250];
/// The bots' stacks of `tools/simulate.py --stacks tourney`, in big blinds.
pub const TOURNEY_BB: [Chips; 8] = [8, 12, 15, 20, 25, 35, 50, 70];

impl Stacks {
    pub fn is_equal(&self) -> bool {
        *self == Stacks::Equal
    }

    /// The stacks of `seats` seats for the deal with this seed, where `equal` is everybody's if nothing else is asked for.
    pub fn of(&self, equal: Chips, seats: usize, deal_seed: u64) -> Vec<Chips> {
        match self {
            Stacks::Equal => vec![equal; seats],
            Stacks::Seats(stacks) => stacks.clone(),
            Stacks::Drawn(choices) => {
                let mut rng = Rng::new(mix(deal_seed, 0x5_7AC4));
                (0..seats).map(|_| choices[below(&mut rng, choices.len() as u64) as usize]).collect()
            }
        }
    }

    /// Reads `equal`, `uneven`, `tourney` (drawn from [`UNEVEN_BB`] or [`TOURNEY_BB`]),
    /// `seats:A,B,...` or `drawn:A,B,...`, in big blinds of `big_blind` chips.
    pub fn parse(text: &str, big_blind: Chips) -> Result<Stacks, String> {
        let chips = |list: &[Chips]| -> Result<Vec<Chips>, String> {
            list.iter()
                .map(|&bb| {
                    bb.checked_mul(big_blind)
                        .ok_or_else(|| format!("{bb} big blinds is too many chips"))
                })
                .collect()
        };
        let numbers = |list: &str| -> Result<Vec<Chips>, String> {
            let bbs = list
                .split(',')
                .map(|x| x.trim().parse::<Chips>())
                .collect::<Result<Vec<_>, _>>()
                .map_err(|_| format!("{list:?} is not a list of big blinds"))?;
            chips(&bbs)
        };
        match text {
            "equal" => Ok(Stacks::Equal),
            "uneven" => Ok(Stacks::Drawn(chips(&UNEVEN_BB)?)),
            "tourney" => Ok(Stacks::Drawn(chips(&TOURNEY_BB)?)),
            _ => match text.split_once(':') {
                Some(("seats", list)) => Ok(Stacks::Seats(numbers(list)?)),
                Some(("drawn", list)) => Ok(Stacks::Drawn(numbers(list)?)),
                _ => Err(format!(
                    "{text:?}: equal, uneven, tourney, seats:A,B,... or drawn:A,B,... (big blinds)"
                )),
            },
        }
    }
}

fn is_no_rake(rake: &format::Rake) -> bool {
    *rake == format::Rake::NONE
}

/// The settings of a match.
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct MatchConfig {
    /// The agent (an index into the agents given to [`run_match`]) at each place of the
    /// table. Its length is the table size, 2 to 6.
    pub lineup: Vec<usize>,
    /// Every seat starts every hand with this many chips (with [`Stacks::Equal`]).
    pub stack: Chips,
    pub small_blind: Chips,
    pub big_blind: Chips,
    pub ante: Chips,
    /// How many deals. With duplicate play each is played several times.
    pub deals: u64,
    pub seed: u64,
    /// The first deal played (module docs, Seeds): a shard of a longer match plays deals
    /// `first_deal` to `first_deal + deals - 1`, each the hand that match plays. 0 unless
    /// set, and then left out of the JSON.
    #[serde(default, skip_serializing_if = "is_zero")]
    pub first_deal: u64,
    /// Replay every deal with the lineup rotated through every seat.
    pub duplicate: bool,
    /// Score the equity when players are all in before the river.
    pub all_in_equity: bool,
    /// The most boards the equity is averaged over (see [`AllInEquity::max_runouts`]).
    /// The default, 10,000, is exact on the flop and the turn and draws 10,000 random
    /// boards before the flop. `None` is exact everywhere, at 10 to 15 ms per hand that
    /// is all in before the flop.
    pub max_runouts: Option<u32>,
    /// Give a seat the same private random numbers in every replay of a deal. Agents
    /// that play alike then make the same random choices in the same spot, which
    /// tightens the comparison of two close versions. Off, every replay has its own.
    pub shared_randomness: bool,
    /// Worker threads. 0 uses every core.
    pub threads: usize,
    /// Also score every hand with AIVAT ([`crate::aivat`]) and report it next to the main
    /// figure (`AgentResult::aivat`). `None`: not done (it costs about 20 to 50
    /// microseconds a hand heads-up, more at six-max).
    #[serde(default)]
    pub aivat: Option<Aivat>,
    /// What the house takes from each hand (Phase 10): `--rake 5,3,nfnd` is K1, 5% capped
    /// at 3 big blinds with no flop no drop. Left out of the JSON when there is none.
    #[serde(default, skip_serializing_if = "is_no_rake")]
    pub rake: format::Rake,
    /// Each seat's stack (Phase 10): equal (the default, left out of the JSON), fixed per
    /// seat, or drawn per deal.
    #[serde(default, skip_serializing_if = "Stacks::is_equal")]
    pub stacks: Stacks,
    /// Deals in a block (module docs, Seeds): a thread plays a block's deals in a row and
    /// the blocks run side by side, so a match keeps at most `deals / block` threads busy.
    /// For a given block the result is the same on any number of threads; another block
    /// plays the same hands, and its sums differ only in the last bits. [`DEFAULT_BLOCK`]
    /// (32) unless set, and then left out of the JSON. A short match of agents that each
    /// play on one thread wants a small block (the harvest of Phase 9 plays one deal a
    /// block, `search::valuedata`).
    #[serde(default = "default_block", skip_serializing_if = "is_default_block")]
    pub block: u64,
    /// Every deal at this one rotation ([`MatchConfig::fixed_rotation`]); `None`, the
    /// default (left out of the JSON): the rotations of plain or duplicate play.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub rotation: Option<usize>,
}

impl MatchConfig {
    /// A match with this lineup: 100 big blinds deep at 50/100, duplicate play and
    /// all-in equity on (over at most [`DEFAULT_MAX_RUNOUTS`] boards).
    pub fn new(lineup: &[usize], deals: u64, seed: u64) -> MatchConfig {
        MatchConfig {
            lineup: lineup.to_vec(),
            stack: 10_000,
            small_blind: 50,
            big_blind: 100,
            ante: 0,
            deals,
            seed,
            first_deal: 0,
            duplicate: true,
            all_in_equity: true,
            max_runouts: Some(DEFAULT_MAX_RUNOUTS),
            shared_randomness: false,
            threads: 0,
            aivat: None,
            rake: format::Rake::NONE,
            stacks: Stacks::Equal,
            block: DEFAULT_BLOCK,
            rotation: None,
        }
    }

    /// The same match played as one stream at rotation `r` (module docs, Seats): every deal
    /// once, at rotation `r`, on one thread in deal order, scored as before. Its rows are the
    /// duplicate match's rows at rotation `r`.
    pub fn fixed_rotation(mut self, r: usize) -> MatchConfig {
        self.duplicate = false;
        self.threads = 1;
        self.rotation = Some(r);
        self
    }

    /// The same match played `block` deals at a time on a thread ([`MatchConfig::block`]).
    pub fn with_block(mut self, block: u64) -> MatchConfig {
        self.block = block;
        self
    }

    /// Deals `first` to `first + deals - 1` of the same match ([`MatchConfig::first_deal`]).
    pub fn with_first_deal(mut self, first: u64) -> MatchConfig {
        self.first_deal = first;
        self
    }

    /// The same match with the house taking `rake`.
    pub fn with_rake(mut self, rake: format::Rake) -> MatchConfig {
        self.rake = rake;
        self
    }

    /// The same match with these stacks.
    pub fn with_stacks(mut self, stacks: Stacks) -> MatchConfig {
        self.stacks = stacks;
        self
    }

    /// The rake in chips, or why it can't be one.
    pub fn rake_chips(&self) -> Result<Rake, ArenaError> {
        self.rake
            .at(self.big_blind)
            .map_err(|e| ArenaError::Config(format!("rake: {e}")))
    }

    /// Each seat's stack for the deal with this seed.
    pub fn stacks_for(&self, deal_seed: u64) -> Vec<Chips> {
        self.stacks.of(self.stack, self.lineup.len(), deal_seed)
    }

    /// The same match, also scored with AIVAT (the default settings).
    pub fn with_aivat(mut self) -> MatchConfig {
        self.aivat = Some(Aivat::default());
        self
    }

    /// Agent 0 against agent 1 heads-up: every deal played twice, seats swapped.
    pub fn heads_up(deals: u64, seed: u64) -> MatchConfig {
        MatchConfig::new(&[0, 1], deals, seed)
    }

    /// Agent 1 against copies of agent 0 at a table of `players`: every deal replayed so
    /// that agent 1 sits in each seat in turn, with agent 0 in all the others.
    pub fn one_against_the_rest(players: usize, deals: u64, seed: u64) -> MatchConfig {
        let mut lineup = vec![0; players];
        lineup[0] = 1;
        MatchConfig::new(&lineup, deals, seed)
    }

    /// Plain play with real chips: no duplicate, no adjustment.
    pub fn plain(mut self) -> MatchConfig {
        self.duplicate = false;
        self.all_in_equity = false;
        self
    }

    /// The table size.
    pub fn players(&self) -> usize {
        self.lineup.len()
    }

    /// How many times each deal is played.
    pub fn replays(&self) -> usize {
        if !self.duplicate {
            return 1;
        }
        // The smallest rotation that gives the same seating again.
        let n = self.lineup.len();
        (1..=n)
            .find(|&p| (0..n).all(|j| self.lineup[j] == self.lineup[(j + p) % n]))
            .unwrap_or(n)
    }

    /// Hands played: `deals` times [`MatchConfig::replays`].
    pub fn hands(&self) -> u64 {
        self.deals * self.replays() as u64
    }

    fn table(&self, agents: usize) -> Result<Config, ArenaError> {
        let n = self.lineup.len();
        if !(2..=MAX_PLAYERS).contains(&n) {
            return Err(ArenaError::Config(format!(
                "the lineup has {n} places; a table takes 2 to 6"
            )));
        }
        if let Some(&a) = self.lineup.iter().find(|&&a| a >= agents) {
            return Err(ArenaError::Config(format!(
                "the lineup names agent {a} but only {agents} agents were given"
            )));
        }
        if self.deals == 0 {
            return Err(ArenaError::Config("a match needs at least 1 deal".into()));
        }
        if self.block == 0 {
            return Err(ArenaError::Config("a block needs at least 1 deal".into()));
        }
        if let Some(r) = self.rotation {
            if r >= n {
                return Err(ArenaError::Config(format!(
                    "rotation {r} at a table of {n}: 0 to {}",
                    n - 1
                )));
            }
            if self.duplicate || self.threads != 1 {
                return Err(ArenaError::Config(
                    "a fixed rotation is one stream: no duplicate replays, one thread".into(),
                ));
            }
        }
        if self.max_runouts == Some(0) {
            return Err(ArenaError::Config("max_runouts must be at least 1".into()));
        }
        if self.aivat.is_some_and(|a| a.boards == 0) {
            return Err(ArenaError::Config("AIVAT needs at least 1 board".into()));
        }
        self.rake_chips()?;
        let config =
            |stacks: &[Chips]| Config::new(stacks, self.small_blind, self.big_blind, self.ante, 0);
        match &self.stacks {
            Stacks::Equal => {}
            Stacks::Seats(stacks) => {
                if stacks.len() != n {
                    return Err(ArenaError::Config(format!(
                        "{} stacks for a table of {n}",
                        stacks.len()
                    )));
                }
                config(stacks)?;
            }
            Stacks::Drawn(choices) => {
                let (Some(&low), Some(&high)) = (choices.iter().min(), choices.iter().max()) else {
                    return Err(ArenaError::Config("no stacks to draw from".into()));
                };
                config(&vec![low; n])?;
                config(&vec![high; n])?;
            }
        }
        Ok(config(&vec![self.stack; n])?)
    }
}

/// Why a match could not run or a report could not be saved.
#[derive(Debug)]
pub enum ArenaError {
    /// The match settings make no sense.
    Config(String),
    Io(std::io::Error),
    Json(serde_json::Error),
}

impl fmt::Display for ArenaError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            ArenaError::Config(why) => write!(f, "{why}"),
            ArenaError::Io(e) => write!(f, "{e}"),
            ArenaError::Json(e) => write!(f, "{e}"),
        }
    }
}

impl std::error::Error for ArenaError {}

impl From<ConfigError> for ArenaError {
    fn from(e: ConfigError) -> ArenaError {
        ArenaError::Config(e.to_string())
    }
}
impl From<std::io::Error> for ArenaError {
    fn from(e: std::io::Error) -> ArenaError {
        ArenaError::Io(e)
    }
}
impl From<serde_json::Error> for ArenaError {
    fn from(e: serde_json::Error) -> ArenaError {
        ArenaError::Json(e)
    }
}

/// A running count, sum and sum of squares.
#[derive(Clone, Copy, Debug, Default)]
struct Tally {
    n: u64,
    sum: f64,
    sum_sq: f64,
}

impl Tally {
    fn add(&mut self, x: f64) {
        self.n += 1;
        self.sum += x;
        self.sum_sq += x * x;
    }

    fn merge(&mut self, other: &Tally) {
        self.n += other.n;
        self.sum += other.sum;
        self.sum_sq += other.sum_sq;
    }

    fn mean(&self) -> f64 {
        if self.n == 0 {
            0.0
        } else {
            self.sum / self.n as f64
        }
    }

    /// The standard error of the mean, from the sample variance.
    fn se(&self) -> Option<f64> {
        if self.n < 2 {
            return None;
        }
        let n = self.n as f64;
        let variance = ((self.sum_sq - self.sum * self.sum / n) / (n - 1.0)).max(0.0);
        Some((variance / n).sqrt())
    }
}

/// What one agent has added up so far.
#[derive(Clone, Debug, Default)]
struct AgentTally {
    /// Per deal: the score averaged over the agent's seats and the deal's replays.
    score: Tally,
    /// Per deal: the same in real chips.
    actual: Tally,
    /// Per hand: real chips averaged over the agent's seats.
    per_hand: Tally,
    /// Per deal and seat: the score averaged over the replays that had the agent there.
    by_seat: [Tally; MAX_PLAYERS],
    seat_hands: [u64; MAX_PLAYERS],
    illegal: u64,
    /// Per deal: the AIVAT score, and the AIVAT score minus the main one.
    aivat: Tally,
    aivat_minus: Tally,
    aivat_minus_actual: Tally,
    /// Decisions: corrected by AIVAT, without known chances, with chances that can't be.
    corrected: u64,
    unknown: u64,
    unexplained: u64,
    /// Per deal: the rake the agent paid, averaged over its seats and the replays.
    rake_paid: Tally,
}

/// The sums of a block of deals.
#[derive(Clone, Debug)]
struct Totals {
    agents: Vec<AgentTally>,
    adjusted_hands: u64,
    /// Chips the house took, hands it took any from, and hands that saw a flop.
    raked_chips: u64,
    raked_hands: u64,
    flop_hands: u64,
}

impl Totals {
    fn new(agents: usize) -> Totals {
        Totals {
            agents: vec![AgentTally::default(); agents],
            adjusted_hands: 0,
            raked_chips: 0,
            raked_hands: 0,
            flop_hands: 0,
        }
    }

    fn merge(&mut self, other: &Totals) {
        self.adjusted_hands += other.adjusted_hands;
        self.raked_chips += other.raked_chips;
        self.raked_hands += other.raked_hands;
        self.flop_hands += other.flop_hands;
        for (mine, theirs) in self.agents.iter_mut().zip(&other.agents) {
            mine.score.merge(&theirs.score);
            mine.actual.merge(&theirs.actual);
            mine.per_hand.merge(&theirs.per_hand);
            for s in 0..MAX_PLAYERS {
                mine.by_seat[s].merge(&theirs.by_seat[s]);
                mine.seat_hands[s] += theirs.seat_hands[s];
            }
            mine.illegal += theirs.illegal;
            mine.aivat.merge(&theirs.aivat);
            mine.aivat_minus.merge(&theirs.aivat_minus);
            mine.aivat_minus_actual.merge(&theirs.aivat_minus_actual);
            mine.corrected += theirs.corrected;
            mine.unknown += theirs.unknown;
            mine.unexplained += theirs.unexplained;
            mine.rake_paid.merge(&theirs.rake_paid);
        }
    }
}

/// The players of one worker: one per place of the lineup, kept in seat order.
struct Table {
    players: Vec<Box<dyn Player>>,
    rotation: usize,
    decisions: Decisions,
}

impl Table {
    fn new(lineup: &[usize], agents: &[Agent]) -> Table {
        Table {
            players: lineup.iter().map(|&a| agents[a].player()).collect(),
            rotation: 0,
            decisions: Decisions::new(),
        }
    }

    /// Seats the player of place `j` in seat `(j + rotation) % n`.
    fn rotate_to(&mut self, rotation: usize) {
        let n = self.players.len();
        self.players
            .rotate_right((rotation + n - self.rotation) % n);
        self.rotation = rotation;
    }
}

/// Plays the match and scores it as the config says: all-in equity or real chips.
pub fn run_match(config: &MatchConfig, agents: &[Agent]) -> Result<MatchReport, ArenaError> {
    if config.all_in_equity {
        let scorer = AllInEquity {
            max_runouts: config.max_runouts,
        };
        run_match_scored(config, agents, &scorer)
    } else {
        run_match_scored(config, agents, &ActualChips)
    }
}

/// Plays the match with a scorer of your own for the main figure (see [`crate::luck`]).
/// `config.all_in_equity` and `config.max_runouts` are not used; `config.aivat` is.
pub fn run_match_scored(
    config: &MatchConfig,
    agents: &[Agent],
    scorer: &dyn Scorer,
) -> Result<MatchReport, ArenaError> {
    Ok(run(config, agents, scorer, None)?.0)
}

/// One hand of a match for one agent, as [`run_match_rows`] records it: everything the
/// estimators of `tools/variance.py` are built from. Chips are the agent's total over its
/// seats in the hand.
#[derive(Clone, Copy, Debug, Default, PartialEq)]
pub struct HandRow {
    /// The deal, from 0.
    pub deal: u64,
    /// The rotation of the lineup it was played with.
    pub rotation: u32,
    /// The real chips.
    pub actual: f64,
    /// The main scorer's score (all-in equity, or the real chips).
    pub main: f64,
    /// AIVAT's score (0 without AIVAT): `actual` minus the sum of `parts`.
    pub aivat: f64,
    /// AIVAT's corrections by kind ([`PART_NAMES`]).
    pub parts: [f64; PART_NAMES.len()],
}

impl HandRow {
    /// The names of the numbers [`HandRow::values`] gives, in order.
    pub fn fields() -> Vec<String> {
        let mut out: Vec<String> = ["deal", "rotation", "actual", "main", "aivat"]
            .iter()
            .map(|s| s.to_string())
            .collect();
        out.extend(PART_NAMES.iter().map(|k| format!("part:{k}")));
        out
    }

    /// The row as numbers, in the order of [`HandRow::fields`].
    pub fn values(&self) -> Vec<f64> {
        let mut out = vec![
            self.deal as f64,
            self.rotation as f64,
            self.actual,
            self.main,
            self.aivat,
        ];
        out.extend_from_slice(&self.parts);
        out
    }
}

/// Saves rows for `tools/variance.py`: one line of JSON (`header`, with the field names
/// added as `fields`), then every row as little-endian 64-bit floats, field by field.
pub fn save_rows(
    path: &std::path::Path,
    header: serde_json::Value,
    rows: &[HandRow],
) -> Result<(), ArenaError> {
    use std::io::Write as _;
    let mut header = header;
    header["fields"] = serde_json::json!(HandRow::fields());
    header["rows"] = serde_json::json!(rows.len());
    let mut out = std::io::BufWriter::new(std::fs::File::create(path)?);
    out.write_all(serde_json::to_string(&header)?.as_bytes())?;
    out.write_all(b"\n")?;
    for row in rows {
        for x in row.values() {
            out.write_all(&x.to_le_bytes())?;
        }
    }
    out.flush()?;
    Ok(())
}

/// [`run_match`], also returning every hand of the match for agent `agent` (an index into
/// `agents`) in the order played: deal by deal, rotation by rotation. The report is the
/// same as without the rows.
pub fn run_match_rows(
    config: &MatchConfig,
    agents: &[Agent],
    agent: usize,
) -> Result<(MatchReport, Vec<HandRow>), ArenaError> {
    if !config.lineup.contains(&agent) {
        return Err(ArenaError::Config(format!(
            "rows for agent {agent}, which has no place in the lineup"
        )));
    }
    if config.all_in_equity {
        let scorer = AllInEquity {
            max_runouts: config.max_runouts,
        };
        run(config, agents, &scorer, Some(agent))
    } else {
        run(config, agents, &ActualChips, Some(agent))
    }
}

fn run(
    config: &MatchConfig,
    agents: &[Agent],
    scorer: &dyn Scorer,
    rows_for: Option<usize>,
) -> Result<(MatchReport, Vec<HandRow>), ArenaError> {
    let table = config.table(agents.len())?;
    let rake = config.rake_chips()?;
    let raked = !rake.is_none();
    let n = config.players();
    let replays = config.replays();
    // The deals played: first_deal to end - 1 (module docs, Seeds).
    let end = config
        .first_deal
        .checked_add(config.deals)
        .ok_or_else(|| ArenaError::Config("first_deal + deals is too large".into()))?;
    let mut places = vec![0usize; agents.len()];
    for &a in &config.lineup {
        places[a] += 1;
    }

    let block = |seats: &mut Table, first: u64| -> (Totals, Vec<HandRow>) {
        let mut totals = Totals::new(agents.len());
        let mut rows: Vec<HandRow> = Vec::new();
        let mut parts = AivatParts::default();
        let mut score = vec![0.0; agents.len()];
        let mut actual = vec![0.0; agents.len()];
        let mut hand_actual = vec![0.0; agents.len()];
        let mut seat_sum = vec![[0.0; MAX_PLAYERS]; agents.len()];
        let mut seat_count = vec![[0u32; MAX_PLAYERS]; agents.len()];
        let mut aivat_score = vec![0.0; agents.len()];
        let mut rake_paid = vec![0.0; agents.len()];
        for d in first..(first + config.block).min(end) {
            let deal_seed = mix(config.seed, d);
            let deal = Deal::from_seed(deal_seed, n, 0);
            // The seats' stacks: the same table every deal unless they differ.
            let dealt_table;
            let table = if config.stacks.is_equal() {
                &table
            } else {
                dealt_table = Config::new(
                    &config.stacks_for(deal_seed),
                    config.small_blind,
                    config.big_blind,
                    config.ante,
                    0,
                )
                .expect("the stacks were checked");
                &dealt_table
            };
            score.fill(0.0);
            actual.fill(0.0);
            seat_sum.fill([0.0; MAX_PLAYERS]);
            seat_count.fill([0; MAX_PLAYERS]);
            aivat_score.fill(0.0);
            rake_paid.fill(0.0);
            for k in 0..replays {
                let rotation = if let Some(r) = config.rotation {
                    r
                } else if config.duplicate {
                    k
                } else {
                    (d % n as u64) as usize
                };
                seats.rotate_to(rotation);
                let replay_key = if config.shared_randomness {
                    0
                } else {
                    1 + rotation as u64
                };
                let mut seeds = [0; MAX_PLAYERS];
                let mut agent_at = [0; MAX_PLAYERS];
                for s in 0..n {
                    seeds[s] = mix(mix(deal_seed, replay_key), 100 + s as u64);
                    agent_at[s] = config.lineup[(s + n - rotation) % n];
                }
                let played = play_hand_raked(
                    table,
                    &rake,
                    deal,
                    &mut seats.players,
                    &seeds[..n],
                    &mut seats.decisions,
                )
                .expect("a seeded deal is valid");
                if raked {
                    totals.raked_chips += played.rake as u64;
                    totals.raked_hands += (played.rake > 0) as u64;
                    for s in 0..n {
                        rake_paid[agent_at[s]] += played.rake_paid[s] as f64;
                    }
                }
                totals.flop_hands += played.state.saw_flop() as u64;
                let mut scores = [0.0; MAX_PLAYERS];
                for s in 0..n {
                    scores[s] = played.payouts[s] as f64;
                }
                let record = HandRecord {
                    deal: d,
                    replay: rotation,
                    seed: mix(deal_seed, 99),
                    agents: &agent_at[..n],
                    state: &played.state,
                    payouts: &played.payouts[..n],
                    decisions: &seats.decisions,
                    rake,
                };
                scorer.score(&record, &mut scores[..n]);
                let mut row = rows_for.map(|_| HandRow {
                    deal: d,
                    rotation: rotation as u32,
                    ..HandRow::default()
                });
                if let Some(aivat) = &config.aivat {
                    let scored = aivat.score_hand_parts(
                        &record,
                        Some(&seats.players),
                        row.is_some().then_some(&mut parts),
                    );
                    for s in 0..n {
                        let t = &mut totals.agents[agent_at[s]];
                        aivat_score[agent_at[s]] += scored.scores[s];
                        t.corrected += scored.corrected[s] as u64;
                        t.unknown += scored.unknown[s] as u64;
                        t.unexplained += scored.unexplained[s] as u64;
                    }
                    if let (Some(row), Some(a)) = (row.as_mut(), rows_for) {
                        for s in (0..n).filter(|&s| agent_at[s] == a) {
                            row.aivat += scored.scores[s];
                            for (k, part) in parts.parts.iter().enumerate() {
                                row.parts[k] += part[s];
                            }
                        }
                    }
                }
                if (0..n).any(|s| scores[s] != played.payouts[s] as f64) {
                    totals.adjusted_hands += 1;
                }
                hand_actual.fill(0.0);
                for s in 0..n {
                    let a = agent_at[s];
                    let chips = played.payouts[s] as f64;
                    score[a] += scores[s];
                    actual[a] += chips;
                    hand_actual[a] += chips;
                    seat_sum[a][s] += scores[s];
                    seat_count[a][s] += 1;
                    totals.agents[a].seat_hands[s] += 1;
                    totals.agents[a].illegal += played.illegal[s] as u64;
                }
                for a in 0..agents.len() {
                    if places[a] > 0 {
                        totals.agents[a]
                            .per_hand
                            .add(hand_actual[a] / places[a] as f64);
                    }
                }
                if let (Some(mut row), Some(a)) = (row, rows_for) {
                    for s in (0..n).filter(|&s| agent_at[s] == a) {
                        row.actual += played.payouts[s] as f64;
                        row.main += scores[s];
                    }
                    rows.push(row);
                }
            }
            for a in 0..agents.len() {
                if places[a] == 0 {
                    continue;
                }
                let hands = (places[a] * replays) as f64;
                totals.agents[a].score.add(score[a] / hands);
                totals.agents[a].actual.add(actual[a] / hands);
                if raked {
                    totals.agents[a].rake_paid.add(rake_paid[a] / hands);
                }
                if config.aivat.is_some() {
                    totals.agents[a].aivat.add(aivat_score[a] / hands);
                    totals.agents[a]
                        .aivat_minus
                        .add((aivat_score[a] - score[a]) / hands);
                    totals.agents[a]
                        .aivat_minus_actual
                        .add((aivat_score[a] - actual[a]) / hands);
                }
                for s in 0..n {
                    if seat_count[a][s] > 0 {
                        totals.agents[a].by_seat[s].add(seat_sum[a][s] / seat_count[a][s] as f64);
                    }
                }
            }
        }
        (totals, rows)
    };

    let start = Instant::now();
    let firsts: Vec<u64> = (config.first_deal..end)
        .step_by(config.block as usize)
        .collect();
    let (blocks, threads): (Vec<(Totals, Vec<HandRow>)>, usize) = if config.threads == 1 {
        let mut seats = Table::new(&config.lineup, agents);
        (firsts.iter().map(|&f| block(&mut seats, f)).collect(), 1)
    } else {
        let run = || {
            let blocks = firsts
                .par_iter()
                .map_init(
                    || Table::new(&config.lineup, agents),
                    |seats, &f| block(seats, f),
                )
                .collect();
            (blocks, rayon::current_num_threads())
        };
        if config.threads == 0 {
            run()
        } else {
            rayon::ThreadPoolBuilder::new()
                .num_threads(config.threads)
                .build()
                .map_err(|e| ArenaError::Config(format!("cannot start the threads: {e}")))?
                .install(run)
        }
    };
    let mut totals = Totals::new(agents.len());
    let mut rows = Vec::new();
    for (b, r) in blocks {
        totals.merge(&b);
        rows.extend(r);
    }
    let seconds = start.elapsed().as_secs_f64();

    let per_100 = 100.0 / config.big_blind as f64;
    let results = (0..agents.len())
        .filter(|&a| places[a] > 0)
        .map(|a| {
            let t = &totals.agents[a];
            AgentResult {
                index: a,
                agent: agents[a].name().to_string(),
                seats: places[a],
                hands: config.hands() * places[a] as u64,
                bb_per_100: t.score.mean() * per_100,
                se: t.score.se().map(|x| x * per_100),
                actual_bb_per_100: t.actual.mean() * per_100,
                actual_se: t.actual.se().map(|x| x * per_100),
                plain_se: t.per_hand.se().map(|x| x * per_100),
                illegal_actions: t.illegal,
                rake_paid_bb_per_100: raked.then(|| t.rake_paid.mean() * per_100),
                aivat: config.aivat.map(|_| {
                    let se = t.aivat.se().map(|x| x * per_100);
                    let main = t.score.se().map(|x| x * per_100);
                    AivatResult {
                        bb_per_100: t.aivat.mean() * per_100,
                        se,
                        minus_main: t.aivat_minus.mean() * per_100,
                        minus_main_se: t.aivat_minus.se().map(|x| x * per_100),
                        minus_actual: t.aivat_minus_actual.mean() * per_100,
                        minus_actual_se: t.aivat_minus_actual.se().map(|x| x * per_100),
                        se_ratio: match (se, main) {
                            (Some(a), Some(m)) if m > 0.0 => Some(a / m),
                            _ => None,
                        },
                        corrected_decisions: t.corrected,
                        unknown_decisions: t.unknown,
                        unexplained_decisions: t.unexplained,
                    }
                }),
                by_seat: (0..n)
                    .filter(|&s| t.seat_hands[s] > 0)
                    .map(|s| SeatResult {
                        seat: s,
                        position: position_name(n, s).to_string(),
                        hands: t.seat_hands[s],
                        bb_per_100: t.by_seat[s].mean() * per_100,
                        se: t.by_seat[s].se().map(|x| x * per_100),
                    })
                    .collect(),
            }
        })
        .collect();

    let report = MatchReport {
        format: FORMAT.to_string(),
        config: config.clone(),
        scoring: scorer.name(),
        aivat_scoring: config.aivat.map(|a| a.describe()),
        agents: agents.iter().map(|a| a.name().to_string()).collect(),
        players: n,
        deals: config.deals,
        replays_per_deal: replays,
        hands: config.hands(),
        adjusted_hands: totals.adjusted_hands,
        rake: raked.then(|| RakeReport {
            structure: config.rake.to_string(),
            bb_per_100_hands: totals.raked_chips as f64 / config.hands() as f64 * per_100,
            raked_hands: totals.raked_hands,
            flop_share: totals.flop_hands as f64 / config.hands() as f64,
        }),
        results,
        timing: Timing {
            seconds,
            hands_per_second: config.hands() as f64 / seconds.max(1e-9),
            threads,
        },
    };
    Ok((report, rows))
}
