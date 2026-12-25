//! Five invented people for a session, from one of two ranges of seeds.
//!
//! A table is named by its seed and its number, and is the same whenever it is asked for. The
//! people behind the two ranges are different real people. Sealed seeds are refused until somebody
//! says why ([`open_sealed`]).

use std::ops::RangeInclusive;
use std::sync::{Arc, OnceLock};

use arena::{mix, Agent};
use nlhe::Rng;

use crate::net::Net;
use crate::person::Person;

/// Players at a table besides the one being examined.
pub const OTHERS: usize = 5;

#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash)]
pub enum Range {
    /// For anyone who builds or chooses.
    Tuning = 0,
    /// Waits for the manager's word.
    Sealed = 1,
}

impl Range {
    pub const ALL: [Range; 2] = [Range::Tuning, Range::Sealed];

    pub fn name(self) -> &'static str {
        ["tuning", "sealed"][self as usize]
    }

    /// The range's seeds, as registered (`docs/research/seeds.json`).
    pub fn seeds(self) -> RangeInclusive<u64> {
        match self {
            Range::Tuning => 1_317_841..=1_317_860,
            Range::Sealed => 1_317_861..=1_317_880,
        }
    }

    pub fn of(seed: u64) -> Result<Range, String> {
        let range = Range::ALL.into_iter().find(|r| r.seeds().contains(&seed));
        range.ok_or(format!("seed {seed} is not one of the folk's (1317841 to 1317880)"))
    }
}

static WHY: OnceLock<String> = OnceLock::new();

/// Opens the sealed seeds for this program, with the reason. An empty reason opens nothing.
pub fn open_sealed(why: &str) -> Result<(), String> {
    if why.trim().is_empty() {
        return Err("sealed seeds need a reason".into());
    }
    WHY.get_or_init(|| why.to_string());
    Ok(())
}

/// The people a seed may use: refused for a sealed seed nobody opened.
fn people(seed: u64) -> Result<Arc<Net>, String> {
    static NETS: [OnceLock<Arc<Net>>; 2] = [OnceLock::new(), OnceLock::new()];
    let range = Range::of(seed)?;
    if range == Range::Sealed && WHY.get().is_none() {
        return Err(format!("seed {seed} is sealed: folk::open_sealed(\"why\") or --open-sealed WHY opens it"));
    }
    let bytes: [&[u8]; 2] = [include_bytes!("../data/folk-tuning.bin"), include_bytes!("../data/folk-sealed.bin")];
    let i = range as usize;
    let net = NETS[i].get_or_init(|| Arc::new(Net::from_bytes(bytes[i]).expect("the file in the repo is whole")));
    Ok(net.clone())
}

/// The part of the seats that solid people have in a range.
pub fn solid(range: Range) -> Result<f64, String> {
    people(*range.seeds().start()).map(|n| n.solid())
}

/// The first `count` people of table `number` of `seed`: the first [`OTHERS`] are the table, one
/// more fills it for whoever wants to watch six of them.
pub fn persons(seed: u64, number: u64, count: usize) -> Result<Vec<Person>, String> {
    let net = people(seed)?;
    let table = mix(mix(seed, 0xF01C), number);
    Ok((0..count as u64).map(|seat| Person::drawn(net.clone(), &mut Rng::new(mix(table, seat)))).collect())
}

/// The five players of table `number` of `seed`, ready for `arena::play_sessions`.
pub fn table(seed: u64, number: u64) -> Result<Vec<Agent>, String> {
    let named = |(seat, p): (usize, Person)| Agent::of(format!("folk:{seed}/{number}#{seat}"), p);
    Ok(persons(seed, number, OTHERS)?.into_iter().enumerate().map(named).collect())
}
