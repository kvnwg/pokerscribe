//! The table generator: five weak players for a session, of one of three kinds, on one of three
//! ranges of seeds.
//!
//! A table is named by its kind, its seed and its number, and is the same whenever it is asked
//! for. The seed says which range it belongs to (`docs/research/seeds.json`): tuning tables are
//! for anyone who builds or chooses, judging tables decide about a version, and sealed tables
//! wait for the final validation. No table is in two ranges, and the learned players of each
//! range come from recorded files the other two never saw.

use arena::simbots::{self, SimBot, Style};
use arena::{mix, Agent, Stacks};
use nlhe::{Chips, Rng};

use crate::amateur::Amateur;
use crate::people::{unit, People, Person};

/// Players at a table besides the one being examined.
pub const OTHERS: usize = 5;

/// The three kinds of weak players. A table has one kind.
#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash)]
pub enum Kind {
    /// The simulator's formula with numbers of its own for every player.
    Formula,
    /// Hand-written amateurs ([`crate::amateur`]).
    Amateur,
    /// Players learned from recorded hands ([`crate::people`]).
    Learned,
}

impl Kind {
    pub const ALL: [Kind; 3] = [Kind::Formula, Kind::Amateur, Kind::Learned];

    pub fn name(self) -> &'static str {
        match self {
            Kind::Formula => "formula",
            Kind::Amateur => "amateur",
            Kind::Learned => "learned",
        }
    }

    pub fn named(name: &str) -> Option<Kind> {
        Kind::ALL.into_iter().find(|k| k.name() == name)
    }
}

/// The three ranges of seeds.
#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash)]
pub enum Range {
    Tuning = 0,
    Judging = 1,
    Sealed = 2,
}

impl Range {
    pub const ALL: [Range; 3] = [Range::Tuning, Range::Judging, Range::Sealed];

    pub fn name(self) -> &'static str {
        match self {
            Range::Tuning => "tuning",
            Range::Judging => "judging",
            Range::Sealed => "sealed",
        }
    }

    /// The range's seeds, as registered.
    pub fn seeds(self) -> std::ops::RangeInclusive<u64> {
        match self {
            Range::Tuning => 1_316_601..=1_316_700,
            Range::Judging => 1_316_701..=1_316_800,
            Range::Sealed => 1_316_801..=1_316_900,
        }
    }

    /// The range a seed belongs to.
    pub fn of(seed: u64) -> Result<Range, String> {
        let range = Range::ALL.into_iter().find(|r| r.seeds().contains(&seed));
        range.ok_or(format!("seed {seed} is not one of the exam's (1316601 to 1316900)"))
    }
}

/// A formula player. How often people play, raise and raise again comes from how widely real
/// people differ (the middle 90% of the 383 people of the tuning files with 100 hands or more,
/// `exam people`); the play after
/// the flop starts from what the simulator's *tuning* bots span (bet strength 0.40 to 0.85, call
/// strength 0.30 to 0.70, bluff 0.02 to 0.50, aggression 0.15 to 0.95), the first two moved down:
/// the formula gives top pair about 0.25, so with the bots' own numbers a table bets 13% of the
/// time when nobody has, where people bet 36%. Nothing is copied from the held-out bots, the
/// wildcard's ranges included.
pub fn formula(rng: &mut Rng) -> Style {
    let mut u = |a: f64, b: f64| a + (b - a) * unit(rng);
    let vpip = u(0.13, 0.49);
    let pfr = vpip * u(0.18, 0.94);
    let numbers = [
        vpip,
        pfr,
        pfr * u(0.0, 0.33),
        u(0.10, 0.70),
        u(0.10, 0.60),
        u(0.02, 0.50),
        u(0.15, 0.95),
    ];
    let small = u(0.3, 0.7);
    Style {
        station: u(0.0, 1.0) < 0.2,
        size: (small, small + u(0.1, 0.6)),
        ..Style::plain(numbers)
    }
}

/// The dice that draw the player in chair `seat` of a table.
pub(crate) fn seat_rng(kind: Kind, seed: u64, number: u64, seat: u64) -> Rng {
    Rng::new(mix(mix(mix(seed, 1 + kind as u64), number), seat))
}

/// The players of table `number` of `seed`, `count` of them: the first [`OTHERS`] are the table,
/// a sixth is one more of the same kind (for `exam tables`, which needs a full table).
pub fn players(kind: Kind, seed: u64, number: u64, count: usize) -> Result<Vec<Agent>, String> {
    let range = Range::of(seed)?;
    Ok((0..count as u64)
        .map(|seat| {
            let mut rng = seat_rng(kind, seed, number, seat);
            let name = format!("{}:{seed}/{number}#{seat}", kind.name());
            match kind {
                Kind::Formula => Agent::of(name, SimBot::new(formula(&mut rng))),
                Kind::Amateur => Agent::of(name, Amateur::drawn(&mut rng)),
                Kind::Learned => Agent::of(name, Person::drawn(People::of(range), &mut rng)),
            }
        })
        .collect())
}

/// The five bots of one of the seven old tables (the simulator's tuning tables), which the exam still
/// plays and reports for a while. They are the same five every session. A held-out table is refused.
pub fn old_table(name: &str) -> Result<Vec<Agent>, String> {
    match simbots::table(name) {
        Some((five, false)) => Ok(five),
        Some((_, true)) => Err(format!("{name} is held out: the exam never plays it")),
        None => Err(format!("no old table is called {name}")),
    }
}

/// What everybody sits down with, as a command writes it: nothing or `equal` (100 big blinds), a number of big blinds for everybody, or as
/// [`Stacks::parse`] reads it (`drawn:20,50,100` draws every seat's anew for each hand).
pub fn stacks(text: Option<&str>) -> Result<Stacks, String> {
    let blinds = text.and_then(|t| t.parse::<Chips>().ok());
    match (text, blinds) {
        (None, _) => Ok(Stacks::Equal),
        (_, Some(n)) => Stacks::parse(&format!("seats:{}", vec![n.to_string(); OTHERS + 1].join(",")), 100),
        (Some(text), None) => Stacks::parse(text, 100),
    }
}

/// The five weak players of table `number` of `seed`.
pub fn table(kind: Kind, seed: u64, number: u64) -> Result<Vec<Agent>, String> {
    players(kind, seed, number, OTHERS)
}
