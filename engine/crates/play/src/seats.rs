//! Who sits where, by name.

use std::collections::HashMap;
use std::sync::Arc;

use arena::{Agent, View};
use exam::tables::{players, Kind, Range, OTHERS};
use lbr::{ActionProbs, PublicState};
use nlhe::{Action, Rake};
use outside::plcp::reader;
use search::agents::{agent, check_ante, council_named, shared_agent, strategy, visible_state, Shared};

/// A chair at the table.
#[derive(Clone)]
pub enum Seat {
    /// Somebody who is asked from outside.
    Person,
    Bot(Agent),
}

/// Whoever is asked "what would you do here?" about the person's hand.
pub enum Adviser {
    /// A strategy file: it needs to know nothing but the hand.
    File(Shared),
    /// The council remembers the session, so it watches all of it from the person's chair.
    Council(Box<council::agent::Adviser>),
}

impl Adviser {
    /// Each move with a chance above 0. They add up to 1.
    pub fn chances(&mut self, view: &View<'_>) -> Vec<(Action, f64)> {
        let mut chances = match self {
            Adviser::Council(council) => council.chances(view),
            Adviser::File(file) => {
                let (state, mut probs) = (visible_state(view), ActionProbs::new());
                file.action_probs(&PublicState::new(&state), view.hole(), &mut probs);
                probs.as_slice().iter().copied().filter(|x| x.1 > 0.0).collect()
            }
        };
        let all: f64 = chances.iter().map(|x| x.1).sum();
        chances.iter_mut().for_each(|x| x.1 /= all);
        chances
    }
}

/// One name, opened once however many chairs it has: the file is on the disk, but its card tables are in memory.
struct Opened {
    agent: Agent,
    ask: Option<Ask>,
}

#[derive(Clone)]
enum Ask {
    File(Shared),
    Council(Arc<council::agent::Council>),
}

/// The exam's own name for one of its weak players: `formula:SEED/TABLE#CHAIR`. `None` for any other name. Only tables
/// of the tuning range: nobody may get to know the others by playing at them.
fn weak(name: &str) -> Option<Result<Agent, String>> {
    let (kind, rest) = name.split_once(':')?;
    let kind = Kind::named(kind)?;
    let one = || {
        let bad = || format!("{name}: a weak player is KIND:SEED/TABLE#CHAIR, the chair from 0 to {OTHERS}");
        let (seed, rest) = rest.split_once('/').ok_or_else(bad)?;
        let (table, chair) = rest.split_once('#').ok_or_else(bad)?;
        let number = |x: &str| x.parse::<u64>().map_err(|_| bad());
        let (seed, table, chair) = (number(seed)?, number(table)?, number(chair)? as usize);
        if Range::of(seed)? != Range::Tuning {
            return Err(format!("{name}: this seed belongs to the exam's held-out tables, which nobody plays at"));
        }
        // The table's five, and one more of the same kind for a table without the person in the first chair.
        players(kind, seed, table, OTHERS + 1)?.into_iter().nth(chair).ok_or_else(bad)
    };
    Some(one())
}

fn open_one(name: &str) -> Result<Opened, String> {
    let only = |agent| Opened { agent, ask: None };
    if let Some(agent) = weak(name) {
        return agent.map(only);
    }
    if let Some(council) = council_named(name, 0) {
        let council = council?;
        return Ok(Opened { agent: council::agent::agent(name, council.clone()), ask: Some(Ask::Council(council)) });
    }
    if let Some(rest) = name.strip_prefix(reader::PREFIX) {
        let file = Arc::new(reader::Reader::named(rest)?);
        return Ok(Opened { agent: reader::agent(name, file.clone()), ask: Some(Ask::File(file)) });
    }
    if name.starts_with("blueprint:") {
        // As `search::agents::blueprint_agent` seats it, with one copy for the chairs and the adviser.
        let opened = strategy(name)?;
        check_ante(name, opened.ante, 0)?;
        return Ok(Opened { agent: shared_agent(name, opened.strategy.clone(), true), ask: Some(Ask::File(opened.strategy)) });
    }
    let mut opened = agent(name, 0, &Rake::NONE).map(only)?;
    if !name.contains(':') {
        // A test player: it takes no file, so asking for its strategy opens nothing twice.
        opened.ask = strategy(name).ok().map(|x| Ask::File(x.strategy));
    }
    Ok(opened)
}

/// Opens a table: each chair's name (`None`: the person), and the adviser's, if there is one. The names are the arena's
/// (`council:FILE?...`, `blueprint:FILE?...`, `plcp:FILE?...`, `tag`), and the exam's for its weak players
/// (`formula:1316601/12#3`).
pub fn open(names: &[Option<String>], adviser: Option<&str>) -> Result<(Vec<Seat>, Option<Adviser>), String> {
    let mut opened: HashMap<&str, Opened> = HashMap::new();
    for name in names.iter().flatten().map(String::as_str).chain(adviser) {
        if !opened.contains_key(name) {
            opened.insert(name, open_one(name)?);
        }
    }
    let seat = |name: &Option<String>| name.as_deref().map_or(Seat::Person, |n| Seat::Bot(opened[n].agent.clone()));
    let adviser = adviser.map(|name| match opened[name].ask.clone() {
        Some(Ask::File(file)) => Ok(Adviser::File(file)),
        Some(Ask::Council(council)) => Ok(Adviser::Council(Box::new(council::agent::Adviser::new(council)))),
        None => Err(format!("{name}: it plays, but can't say its chances for a hand")),
    });
    Ok((names.iter().map(seat).collect(), adviser.transpose()?))
}
