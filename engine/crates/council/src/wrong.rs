//! Players with a wrong goal: kind W. Each plays from a small strategy file of its own that our trainer made for somebody who doesn't count chips only
//! ([`abstract_game::goal`]): curious, bored, stubborn, scared, proud, greedy, blind to size, or a mixture. They think a hand through as our own
//! file does, but want the wrong thing. No formula and no recorded hand is in them.
//!
//! The files aren't in the repo: `docs/research/runs/council/kinds/README.md` says how they are made. A council with `kinds=...W` is given
//! their folder, `wrong=DIR`: every `*.bps` in it is a player, in the order of their names, and `tables` in it is the folder of their card groups.

use std::collections::HashMap;
use std::ops::Range;
use std::path::{Path, PathBuf};
use std::sync::{Arc, Mutex, OnceLock};
use std::sync::atomic::{AtomicUsize, Ordering};

use abstract_game::{Bucketer, Goal};
use blueprint::{Beside, Load, TableBlueprint};
use lbr::PublicState;
use nlhe::{Action, Card, State, Street};

use crate::cards::{mask, OnBoard, Starts, STARTS};
use crate::dice::Dice;
use crate::spot::{check_or_call, raise_to, Did, Facts, SEATS};

/// The least chance of any move that the rules allow: nobody is as strict as a file.
const LEAST: f64 = 0.02;

/// A strategy file with its betting tree and its card groups, whichever they are.
trait Book: Send + Sync {
    fn groups(&self, street: Street) -> u64;
    fn group(&self, hand: [Card; 2], board: &[Card]) -> u64;
    /// [`TableBlueprint::stored_by_group`].
    fn stored(&self, other: Option<&Beside>, s: &State, groups: Range<u64>) -> Option<Stored>;
}

/// The actions of a menu, and by card group the chance of each, `None` where nothing is stored.
type Stored = (Vec<Action>, Vec<Option<Vec<f64>>>);

impl<B: Bucketer + Send + Sync> Book for TableBlueprint<B> {
    fn groups(&self, street: Street) -> u64 {
        self.game().bucketer().num_buckets(street)
    }
    fn group(&self, hand: [Card; 2], board: &[Card]) -> u64 {
        self.game().bucketer().bucket(hand, board)
    }
    fn stored(&self, other: Option<&Beside>, s: &State, groups: Range<u64>) -> Option<Stored> {
        self.stored_by_group(other, &PublicState::new(s), groups)
    }
}

/// What the players of a folder share: its first file, with the betting tree and the card groups, and which group before the flop is which starting
/// hand. The tables have a number of their own for each.
struct Shelf {
    book: Box<dyn Book>,
    /// By [`Starts::stands`], and back.
    group_of: Vec<usize>,
    start_of: Vec<usize>,
    /// No other shelf of this program has it: boards are kept with the groups of one ([`OnBoard::shared`]), longer than a shelf may live.
    number: usize,
}

impl Shelf {
    fn new(book: impl Book + 'static) -> Shelf {
        let group_of: Vec<usize> = Starts::get().stands.iter().map(|h| book.group(*h, &[]) as usize).collect();
        let mut start_of = vec![0; book.groups(Street::Preflop) as usize];
        group_of.iter().enumerate().for_each(|(start, &group)| start_of[group] = start);
        static SHELVES: AtomicUsize = AtomicUsize::new(0);
        Shelf { book: Box::new(book), group_of, start_of, number: SHELVES.fetch_add(1, Ordering::Relaxed) }
    }
}

/// One of them.
pub struct Wrong {
    /// Its file's name without the ending.
    pub name: String,
    /// What it was trained for.
    pub goal: Goal,
    shelf: Arc<Shelf>,
    /// Its own file, if it isn't the shelf's first.
    own: Option<Beside>,
}

impl std::fmt::Debug for Wrong {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        write!(f, "Wrong({})", self.name)
    }
}

type Opened = Mutex<HashMap<PathBuf, Vec<Arc<Wrong>>>>;
static OPENED: OnceLock<Opened> = OnceLock::new();

/// From now on [`open`] gives `players` for `dir`, which needn't be there: for tests, whose players are made up.
pub fn pretend(dir: &Path, players: Vec<Arc<Wrong>>) {
    OPENED.get_or_init(Default::default).lock().expect("no opener failed halfway").insert(dir.into(), players);
}

/// Everybody in `dir`, once for the whole program: they share one betting tree and one set of card groups.
pub fn open(dir: &Path) -> Result<Vec<Arc<Wrong>>, String> {
    let mut opened = OPENED.get_or_init(Default::default).lock().expect("no opener failed halfway");
    if let Some(all) = opened.get(dir) {
        return Ok(all.clone());
    }
    let of_dir = |e: &dyn std::fmt::Display| format!("{}: {e}", dir.display());
    let entries = std::fs::read_dir(dir).map_err(|e| of_dir(&e))?;
    let mut files: Vec<PathBuf> = entries.flatten().map(|x| x.path()).filter(|p| p.extension().is_some_and(|x| x == "bps")).collect();
    files.sort();
    let first = files.first().ok_or_else(|| of_dir(&"no strategy file in it"))?;
    let book = TableBlueprint::open(first, Some(&dir.join("tables")), Load::Map).map_err(|e| of_dir(&e))?;
    if book.game().players() != SEATS {
        return Err(of_dir(&"the council plays six"));
    }
    let own: Result<Vec<Option<Beside>>, _> = (0..files.len()).map(|i| (i > 0).then(|| book.beside(&files[i], Load::Map)).transpose()).collect();
    let own = own.map_err(|e| of_dir(&e))?;
    let shelf = Arc::new(Shelf::new(book));
    let mut all = vec![];
    for (path, own) in files.iter().zip(own) {
        let spec = TableBlueprint::spec_of(path).map_err(|e| of_dir(&e))?.expect("a table strategy file");
        let name = path.file_stem().unwrap_or_default().to_string_lossy().into();
        all.push(Arc::new(Wrong { name, goal: spec.training.goal.unwrap_or_default(), shelf: Arc::clone(&shelf), own }));
    }
    opened.insert(dir.into(), all.clone());
    Ok(all)
}

/// The chances by [`Did`] of somebody at a spot its file knows nothing about, where its hand beats `beats` of the others.
fn unknown(f: &Facts, beats: f64) -> [f64; 4] {
    f.chances(0.0, if beats >= 0.5 { 1.0 } else { 0.0 })
}

impl Wrong {
    /// A player who plays from `book`, whatever its card groups: those before the flop have to be the starting hands.
    pub fn new<B: Bucketer + Send + Sync + 'static>(name: &str, book: TableBlueprint<B>) -> Wrong {
        Wrong { name: name.into(), goal: book.game().goal().copied().unwrap_or_default(), shelf: Arc::new(Shelf::new(book)), own: None }
    }

    /// The share of hands that group `group` beats, about.
    fn beats(&self, street: Street, group: usize) -> f64 {
        match street {
            // The groups before the flop are the starting hands, not in order.
            Street::Preflop => 1.0 - Starts::get().places[self.shelf.start_of[group]],
            _ => (group as f64 + 0.5) / self.shelf.book.groups(street) as f64,
        }
    }

    /// The menu's actions at `s` and the chance of each for card group `group`, if the file has an answer.
    fn stored(&self, s: &State, group: u64) -> Option<(Vec<Action>, Vec<f64>)> {
        let (actions, mut chances) = self.shelf.book.stored(self.own.as_ref(), s, group..group + 1)?;
        Some((actions, chances.pop()??))
    }

    /// Each card group's chances by [`Did`] at `s`.
    fn by_group(&self, s: &State) -> Vec<[f64; 4]> {
        let f = Facts::of(s);
        let groups = self.shelf.book.groups(s.street());
        let stored = self.shelf.book.stored(self.own.as_ref(), s, 0..groups);
        let of = |group: usize| -> [f64; 4] {
            let known = stored.as_ref().and_then(|(actions, groups)| Some((actions, groups[group].as_ref()?)));
            let Some((actions, chances)) = known else { return unknown(&f, self.beats(s.street(), group)) };
            let mut by = [0.0; 4];
            actions.iter().zip(chances).for_each(|(a, c)| by[Did::of(*a) as usize] += c);
            by
        };
        (0..groups as usize).map(of).collect()
    }

    /// The chance of `did` before the flop, by starting hand.
    pub(crate) fn before(&self, s: &State, did: Did) -> [f64; STARTS] {
        let by = self.by_group(s);
        std::array::from_fn(|k| by[self.shelf.group_of[k]][did as usize].max(LEAST))
    }

    /// Multiplies each hand's weight by the chance of `did` after the flop.
    pub(crate) fn weigh(&self, s: &State, on: &OnBoard, did: Did, weights: &mut [f64]) {
        let by = self.by_group(s);
        let groups = on.groups(self.shelf.number, || {
            let dead = mask(s.board());
            let group = |h: &[Card; 2]| if dead & mask(h) == 0 { self.shelf.book.group(*h, s.board()) as u8 } else { 0 };
            Starts::get().hands.iter().map(group).collect()
        });
        weights.iter_mut().zip(groups.iter()).for_each(|(w, &g)| *w *= by[g as usize][did as usize].max(LEAST));
    }

    /// The move at `s` with `hand`.
    pub(crate) fn act(&self, s: &State, hand: [Card; 2], dice: &mut Dice) -> Action {
        self.act_as(s, hand, dice, |_| None)
    }

    /// The same with other chances by [`Did`], if `other` has any to say for this player's own.
    pub(crate) fn act_as(&self, s: &State, hand: [Card; 2], dice: &mut Dice, other: impl FnOnce(&[f64; 4]) -> Option<[f64; 4]>) -> Action {
        let f = Facts::of(s);
        let group = self.shelf.book.group(hand, s.board());
        let (mut actions, mut chances) = self.stored(s, group).unwrap_or_else(|| {
            let by = unknown(&f, self.beats(s.street(), group as usize));
            (vec![Action::Fold, Action::Check, Action::Call], by[..3].to_vec())
        });
        let mut by = [0.0; 4];
        actions.iter().zip(&chances).for_each(|(a, c)| by[Did::of(*a) as usize] += c);
        if let Some(want) = other(&by) {
            // Its own sizes at the new chances; a move that isn't in its file is made in the plainest way.
            for (a, c) in actions.iter().zip(&mut chances) {
                let did = Did::of(*a) as usize;
                *c *= if by[did] > 0.0 { want[did] / by[did] } else { 0.0 };
            }
            let plain = [Action::Fold, Action::Check, Action::Call, raise_to(s, f.bet + 0.6 * (f.pot + f.to_call))];
            for (did, a) in plain.into_iter().enumerate().filter(|(did, _)| by[*did] <= 0.0 && want[*did] > 0.0) {
                actions.push(a);
                chances.push(want[did]);
            }
        }
        let sum: f64 = chances.iter().sum();
        let mut x = dice.unit() * sum;
        let mut move_ = check_or_call(&f);
        for (a, c) in actions.iter().zip(&chances).filter(|(_, c)| **c > 0.0) {
            move_ = *a;
            if x < *c {
                break;
            }
            x -= c;
        }
        move_
    }

    /// Whether its file has an answer at `s` for a player holding `hand`. For measuring how well a file is trained.
    pub fn knows(&self, s: &State, hand: [Card; 2]) -> bool {
        self.stored(s, self.shelf.book.group(hand, s.board())).is_some()
    }
}
