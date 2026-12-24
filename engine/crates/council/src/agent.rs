//! The council at the table.

use std::collections::HashMap;
use std::path::Path;
use std::sync::Arc;

use arena::{Agent, Player, View};
use blueprint::seat::visible_state;
use blueprint::{Load, ReadRules, TableBlueprint};
use lbr::{ActionProbs, PublicState};
use nlhe::{Action, State};

use crate::dice::{mix, Dice};
use crate::models::{library, Kind, Model};
use crate::notes::{Notes, GATE};
use crate::reading::{turn, Reading};
use crate::rule::{choose, HEDGE};
use crate::spot::SEATS;
use crate::File;

/// Its name in `arena/agents.json`.
pub const PREFIX: &str = "council:";
/// Models of each kind asked about each player.
const ASKED: usize = 6;

/// The switches.
#[derive(Clone, Debug, PartialEq)]
pub struct Options {
    /// The kinds of model that have a say. A test at a table made from one kind leaves it out.
    pub kinds: Vec<Kind>,
    /// Ask the models that fit what each player did in this session; without it, any of them.
    pub notes: bool,
    /// Act only when everybody still in is surely unlike us.
    pub gate: bool,
    /// [`HEDGE`].
    pub hedge: f64,
    /// Draws the invented players and the amateurs.
    pub library_seed: u64,
}

impl Default for Options {
    fn default() -> Options {
        Options {
            kinds: Kind::ALL.to_vec(),
            notes: true,
            gate: true,
            hedge: HEDGE,
            library_seed: 1,
        }
    }
}

/// The council, shared by every seat and thread that plays it.
pub struct Council {
    file: Arc<dyn File>,
    library: Vec<Vec<Model>>,
    options: Options,
}

/// What is known of each seat's player. `None`: nothing.
pub type Known<'a> = [Option<&'a Notes>; SEATS];

impl Council {
    pub fn new(file: Arc<dyn File>, options: Options) -> Council {
        Council {
            file,
            library: library(&options.kinds, options.library_seed),
            options,
        }
    }

    pub fn file(&self) -> &dyn File {
        &*self.file
    }

    pub fn library(&self) -> &[Vec<Model>] {
        &self.library
    }

    /// Whether it keeps notes on the players of a session.
    pub fn remembers(&self) -> bool {
        self.options.notes || self.options.gate
    }

    /// The models asked about each player: those that fit the notes best, in an order drawn from
    /// `seed` where the notes don't say.
    fn asked(&self, known: &Known<'_>, us: usize, seed: u64) -> Vec<[Vec<(&Model, f64)>; SEATS]> {
        let of_seat = |kind: usize, seat: usize| {
            let models = &self.library[kind];
            let weights = match known[seat] {
                Some(notes) if self.options.notes => notes.weights(kind),
                _ => vec![1.0; models.len()],
            };
            let mut order: Vec<(&Model, f64)> = models.iter().zip(weights).collect();
            let mut dice = Dice::new(mix(seed, 40 + seat as u64));
            for i in (1..order.len()).rev() {
                order.swap(i, dice.below(i + 1));
            }
            order.sort_by(|a, b| b.1.total_cmp(&a.1));
            order.truncate(ASKED);
            order
        };
        let of_kind = |kind| std::array::from_fn(|seat| if seat == us { vec![] } else { of_seat(kind, seat) });
        (0..self.library.len()).map(of_kind).collect()
    }

    /// Our move at `s`, where the file would make `home`. `reading` has followed the hand; `seed`
    /// is the hand's.
    pub fn choose(&self, s: &State, home: Action, reading: &Reading, known: &Known<'_>, seed: u64) -> Action {
        let us = s.current_player().expect("our turn");
        let (table, chances) = reading.table(s, &self.asked(known, us, seed));
        if self.options.gate {
            let dead = crate::cards::mask(&s.hole_cards(us)) | crate::cards::mask(s.board());
            let kinds = chances.len() as f64;
            let unlike_us = table.live.iter().enumerate().all(|(k, &seat)| {
                let by_file = reading.chance_of_file(seat, dead).max(1e-9);
                let odds = chances.iter().enumerate().map(|(kind, chance)| {
                    known[seat].map_or(1.0, |n| n.odds(kind)) * chance[k] / by_file / kinds
                });
                let odds = odds.sum::<f64>();
                odds / (1.0 + odds) >= GATE
            });
            if !unlike_us {
                return home;
            }
        }
        let seed = mix(seed ^ 0x7777, turn(s, us));
        choose(s, home, &table, &*self.file, self.options.hedge, seed)
    }
}

/// The council in one seat.
struct Seated {
    council: Arc<Council>,
    /// By [`View::player_id`]; empty in a match, where nobody is known.
    notes: HashMap<u32, Notes>,
    reading: Reading,
    probs: ActionProbs,
}

impl Seated {
    fn follow(&mut self, view: &View<'_>) -> State {
        let s = visible_state(view);
        self.reading.follow(&s, view.seat(), self.council.file());
        s
    }
}

impl Player for Seated {
    fn begin_session(&mut self, _session: u64) {
        self.notes.clear();
    }

    fn begin_hand(&mut self, _view: &View<'_>) {
        self.reading = Reading::default();
    }

    fn act(&mut self, view: &View<'_>) -> Action {
        let s = self.follow(view);
        self.probs.clear();
        self.council.file().chances(&PublicState::new(&s), view.hole(), &mut self.probs);
        let weights: Vec<f64> = self.probs.as_slice().iter().map(|x| x.1.max(0.0)).collect();
        // The same draw as the plain file's in this seat.
        let home = self.probs.as_slice()[view.pick(&weights)].0;
        let known = std::array::from_fn(|seat| view.player_id(seat).and_then(|id| self.notes.get(&id)));
        self.council.choose(&s, home, &self.reading, &known, view.seed())
    }

    fn end_hand(&mut self, view: &View<'_>) {
        if !self.council.remembers() {
            return;
        }
        let s = self.follow(view);
        for seat in (0..view.num_players()).filter(|&p| p != view.seat()) {
            if let Some(id) = view.player_id(seat) {
                let library = self.council.library();
                let notes = self.notes.entry(id).or_insert_with(|| Notes::new(library));
                notes.add(library, &self.reading, &s, view.seat(), seat);
            }
        }
    }
}

/// Seats the council.
pub fn agent(name: &str, council: Arc<Council>) -> Agent {
    Agent::new(name, move || {
        Box::new(Seated {
            council: Arc::clone(&council),
            notes: HashMap::new(),
            reading: Reading::default(),
            probs: ActionProbs::new(),
        })
    })
}

/// What `council:FILE[?OPTION=VALUE&...]` asks for.
#[derive(Clone, Debug, PartialEq)]
pub struct Named<'a> {
    pub file: &'a Path,
    pub tables: Option<&'a Path>,
    pub load: Load,
    pub read: ReadRules,
    pub options: Options,
}

impl<'a> Named<'a> {
    /// Reads the part of the name after [`PREFIX`]. Options: `tables=DIR`, `read=RULES` and `map=1`
    /// as for a strategy file; `kinds=GTDR` (letters of [`Kind`]), `notes=on|off`, `gate=on|off`.
    pub fn parse(rest: &'a str) -> Result<Named<'a>, String> {
        let (file, options) = rest.split_once('?').unwrap_or((rest, ""));
        let mut named = Named {
            file: Path::new(file),
            tables: None,
            load: Load::Read,
            read: ReadRules::default(),
            options: Options::default(),
        };
        let switch = |value: &str| match value {
            "on" | "1" => Ok(true),
            "off" | "0" => Ok(false),
            _ => Err(format!("{value:?} is neither on nor off")),
        };
        for option in options.split('&').filter(|x| !x.is_empty()) {
            let (key, value) = option.split_once('=').ok_or(format!("{option:?} is not an option"))?;
            match key {
                "tables" => named.tables = Some(Path::new(value)),
                "read" => named.read = ReadRules::parse(value)?,
                "map" => named.load = if switch(value)? { Load::Map } else { Load::Read },
                "notes" => named.options.notes = switch(value)?,
                "gate" => named.options.gate = switch(value)?,
                "kinds" => {
                    let kind = |c| Kind::of_letter(c).ok_or(format!("kinds={value}: {c:?} is no kind of model"));
                    let kinds = value.chars().map(kind).collect::<Result<Vec<_>, _>>()?;
                    if kinds.is_empty() || (1..kinds.len()).any(|i| kinds[..i].contains(&kinds[i])) {
                        return Err(format!("kinds={value}: each kind once, and at least one"));
                    }
                    named.options.kinds = kinds;
                }
                _ => return Err(format!("{key}= is not an option of the council")),
            }
        }
        Ok(named)
    }

    /// The outside bot's file, when it is one.
    pub fn outside(&self) -> Option<&Path> {
        self.file.to_str()?.strip_prefix(outside::plcp::reader::PREFIX).map(Path::new)
    }

    /// Opens the strategy file, for a table of six. `plcp:FILE` with `tables=` is an outside bot's file.
    pub fn open(&self) -> Result<Council, String> {
        let path = self.file.display();
        if let Some(file) = self.outside() {
            if self.read != ReadRules::default() {
                return Err(format!("{path}: read= is for our own files"));
            }
            let tables = self.tables.ok_or(format!("{path}: it needs tables=DIR"))?;
            let reader = outside::plcp::reader::Reader::open(file, tables).map_err(|e| format!("{path}: {e}"))?;
            return Ok(Council::new(Arc::new(reader), self.options.clone()));
        }
        let spec = TableBlueprint::spec_of(self.file).map_err(|e| format!("{path}: {e}"))?;
        let spec = spec.ok_or(format!("{path}: the council needs a table strategy file"))?;
        if spec.players != SEATS {
            return Err(format!("{path}: a file for {} players, the council plays six", spec.players));
        }
        let file = TableBlueprint::open(self.file, self.tables, self.load).map_err(|e| format!("{path}: {e}"))?;
        Ok(Council::new(Arc::new(file.with_read_rules(self.read)), self.options.clone()))
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn a_name_says_the_file_and_the_switches() {
        let plain = Named::parse("a/b.bps").unwrap();
        assert_eq!((plain.file, plain.tables, plain.load), (Path::new("a/b.bps"), None, Load::Read));
        assert_eq!(plain.options, Options::default());
        assert!(plain.options.notes && plain.options.gate && plain.options.kinds.len() == 4);
        let core = Named::parse("b.bps?tables=k&read=never-all-in+near-all-in&map=1&kinds=GT&notes=off&gate=off").unwrap();
        assert_eq!((core.tables, core.load), (Some(Path::new("k")), Load::Map));
        assert_eq!(core.read, ReadRules::parse("never-all-in+near-all-in").unwrap());
        assert_eq!(core.options.kinds, [Kind::Invented, Kind::Learned]);
        assert!(!core.options.notes && !core.options.gate);
        for wrong in ["b.bps?kinds=GX", "b.bps?kinds=GG", "b.bps?kinds=", "b.bps?notes=yes", "b.bps?heat=1", "b.bps?map"] {
            assert!(Named::parse(wrong).is_err(), "{wrong}");
        }
    }
}
