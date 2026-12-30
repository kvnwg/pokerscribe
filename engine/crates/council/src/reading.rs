//! Reading one hand: what everybody still in was seen doing, and what it says about their cards.

use nlhe::{Action, Card, State};

use crate::cards::{mask, Starts, HANDS};
use crate::models::{range, Boards, Drawer, Model};
use crate::people::{self, Moods};
use crate::rule::{Suspects, Table};
use crate::spot::{Did, Facts, Seen, SEATS};
use crate::File;

/// The least chance our own file gives to anything another player does.
pub(crate) const LEAST_OF_FILE: f64 = 0.002;

/// With the cards shown, a single move can't speak louder than this against a model.
pub(crate) const LEAST_SHOWN: f64 = 0.02;
/// A single hand can't speak louder than this, against a model or our file.
pub(crate) const LEAST_HAND: f64 = 1e-3;

/// How small the chance of what a player did may be in the notes (`level=`, `docs/research/runs/council/same_floor/README.md`).
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Level {
    /// Once the cards are shown, a move counts at least [`LEAST_SHOWN`] under our file too, as under a model. Off in every named council: there it is [`LEAST_OF_FILE`].
    pub shown: bool,
    /// The least that a whole hand counts, under a model and under our file.
    pub hand: f64,
}

impl Default for Level {
    fn default() -> Level {
        Level { shown: false, hand: LEAST_HAND }
    }
}

impl Level {
    /// `on|off[:HAND]`.
    pub fn of_word(word: &str) -> Option<Level> {
        let (shown, hand) = word.split_once(':').map_or((word, Some(LEAST_HAND)), |(shown, hand)| (shown, hand.parse().ok()));
        let shown = match shown {
            "on" => true,
            "off" => false,
            _ => return None,
        };
        hand.filter(|x| (1e-9..=LEAST_HAND).contains(x)).map(|hand| Level { shown, hand })
    }
}

/// Which of our moves in the hand is next (the first is 1).
pub fn turn(s: &State, us: usize) -> u64 {
    1 + s.history().iter().filter(|m| m.seat as usize == us).count() as u64
}

/// What a player's moves in a hand say if the player is a copy of our own file.
#[derive(Clone, Default)]
pub(crate) struct AsFile {
    /// By hand: how likely our file would hold it and act as this player did. Empty before the first move.
    weights: Vec<f32>,
    /// The same if every move without a stored answer counts as 1: the most it can be, whatever somebody
    /// put in the gap. `None` while every answer was stored.
    most: Option<Vec<f32>>,
    /// [`AsFile::most`] where every move counts at least [`LEAST_SHOWN`]. Empty before the first move.
    level: Vec<f32>,
    /// See [`AsFile::gap`].
    gap: f64,
}

impl AsFile {
    /// The player to act in `s` does `did`. Multiplies each hand's weight by the chance that our own file
    /// does the same with it, a raise being whatever isn't something else, whatever its size. Hands with a
    /// card of the board get 0.
    pub(crate) fn weigh(&mut self, s: &State, did: Did, file: &dyn File) {
        let hands = &Starts::get().hands;
        let board = mask(s.board());
        let weights = &mut self.weights;
        if weights.is_empty() {
            weights.resize(HANDS, 1.0);
            self.level.resize(HANDS, 1.0);
        }
        for (w, h) in weights.iter_mut().zip(hands) {
            if board & mask(h) != 0 {
                *w = 0.0;
            }
        }
        let live: Vec<usize> = (0..HANDS).filter(|&i| weights[i] != 0.0).collect();
        let held: Vec<[Card; 2]> = live.iter().map(|&i| hands[i]).collect();
        let kinds: &[Action] = match did {
            Did::Raise if Facts::of(s).free() => &[Action::Check],
            Did::Raise => &[Action::Fold, Action::Call],
            Did::Fold => &[Action::Fold],
            Did::Check => &[Action::Check],
            Did::Call => &[Action::Call],
        };
        let public = lbr::PublicState::new(s);
        let (mut chance, mut one) = (vec![0.0; held.len()], vec![0.0; held.len()]);
        for &kind in kinds {
            file.action_prob_for_range(&public, kind, &held, &mut one);
            chance.iter_mut().zip(&one).for_each(|(sum, x)| *sum += x);
        }
        let mut gaps = vec![false; held.len()];
        if file.has_gaps() {
            file.unstored(&public, &held, &mut gaps);
        }
        if gaps.contains(&true) && self.most.is_none() {
            self.most = Some(weights.clone());
        }
        if let Some(most) = &self.most {
            let sum = |all: bool| live.iter().zip(&gaps).filter(|x| all || *x.1).map(|x| most[*x.0] as f64).sum::<f64>();
            self.gap = self.gap.max(sum(false) / sum(true).max(f64::MIN_POSITIVE));
        }
        for ((&i, x), gap) in live.iter().zip(chance).zip(gaps) {
            let x = if did == Did::Raise { 1.0 - x } else { x };
            let x = x.max(LEAST_OF_FILE) as f32;
            weights[i] *= x;
            if !gap {
                self.level[i] *= x.max(LEAST_SHOWN as f32);
            }
            if let Some(most) = self.most.as_mut().filter(|_| !gap) {
                most[i] *= x;
            }
        }
    }

    /// How likely a copy would hold hand `i` and act so; `None` before the player's first move.
    pub(crate) fn weight(&self, i: usize) -> Option<f32> {
        self.weights.get(i).copied()
    }

    /// The most that [`AsFile::weight`] can be, whatever fills the gaps. The same number without any.
    pub(crate) fn most(&self, i: usize) -> Option<f32> {
        self.most.as_ref().unwrap_or(&self.weights).get(i).copied()
    }

    /// The same where every move counts at least [`LEAST_SHOWN`].
    pub(crate) fn level(&self, i: usize) -> Option<f32> {
        self.level.get(i).copied()
    }

    /// The largest part, at one of the player's moves, of the hands the player could hold for which our file has
    /// no stored answer there. Hands count by how likely a copy would hold them, with the gaps at their most.
    pub(crate) fn gap(&self) -> f64 {
        self.gap
    }
}

/// What the table saw in this hand.
#[derive(Default)]
pub struct Reading {
    pub(crate) boards: Boards,
    /// By seat.
    pub(crate) seen: [Vec<Seen>; SEATS],
    /// By seat: what its moves say if it is a copy of our own file.
    pub(crate) as_file: [AsFile; SEATS],
    /// Moves of the hand already read.
    read: usize,
    /// How small a chance may be once the hand is over.
    pub(crate) level: Level,
}

impl Reading {
    /// Of a new hand, for notes with these floors.
    pub fn with(level: Level) -> Reading {
        Reading { level, ..Reading::default() }
    }

    /// What `seat` had been through before the hand, for the moves read so far.
    pub fn feel(&mut self, seat: usize, moods: &Moods) {
        self.seen[seat].iter_mut().for_each(|o| people::feel(&mut o.sight, o.street, moods));
    }

    /// Reads the moves of `s` it hasn't read yet. Only the board and the moves are looked at.
    pub fn follow(&mut self, s: &State, us: usize, file: &dyn File) {
        let config = nlhe::Config::new(s.starting_stacks(), s.small_blind(), s.big_blind(), s.ante(), s.button());
        let mut at = State::new(&config.expect("a hand that was played"), *s.deal()).expect("the same cards");
        for (k, m) in s.history().iter().enumerate() {
            if k >= self.read && m.seat as usize != us {
                self.watch(&at, m.action, file);
            }
            at.apply(m.action).expect("a legal move");
        }
        self.read = s.history().len();
        self.boards.see(s.board());
    }

    /// The player to act in `s` does `action`.
    fn watch(&mut self, s: &State, action: Action, file: &dyn File) {
        let p = s.current_player().expect("somebody is to act");
        self.boards.see(s.board());
        self.seen[p].push(Seen::new(s, action));
        self.as_file[p].weigh(s, Did::of(action), file);
    }

    /// The mean of a seat's weights as a copy of our file over the hands without a card of `dead`:
    /// the chance our file had of acting as this seat did. Where the file has gaps, the most it can be.
    pub(crate) fn chance_of_file(&self, seat: usize, dead: u64) -> f64 {
        let hands = Starts::get().hands.iter().enumerate();
        let free = hands.filter(|(_, h)| dead & mask(&h[..]) == 0).map(|(i, _)| self.as_file[seat].most(i));
        let (sum, count) = free.fold((0.0, 0.0), |(sum, n), w| (sum + w.unwrap_or(1.0) as f64, n + 1.0));
        sum / count
    }

    /// The chance our file had of acting as this seat did: with hand `shown` if its cards were turned up, else over all hands without a card of `dead`.
    pub(crate) fn as_copy(&self, shown: Option<usize>, seat: usize, dead: u64) -> f64 {
        let of = |i| if self.level.shown { self.as_file[seat].level(i) } else { self.as_file[seat].most(i) };
        shown.and_then(of).map_or_else(|| self.chance_of_file(seat, dead), |x| x as f64)
    }

    /// How much of what a seat could hold met a gap in our file at one of its moves ([`crate::gaps`]).
    pub fn gap(&self, seat: usize) -> f64 {
        self.as_file[seat].gap()
    }

    /// What `asked` (by kind, then by seat: the models a player may be and how much each counts)
    /// say about everybody still in at `s`, where we are to act. The second part: by kind and seat
    /// of `live`, how likely those models were to act as the seat did.
    pub fn table<'a>(&self, s: &State, asked: &[[Vec<(&'a Model, f64)>; SEATS]]) -> (Table<'a>, Vec<Vec<f64>>) {
        let us = s.current_player().expect("our turn");
        let dead = mask(&s.hole_cards(us)) | mask(s.board());
        let hands = &Starts::get().hands;
        let free = |i: usize| if dead & mask(&hands[i]) == 0 { 1.0 } else { 0.0 };
        let live: Vec<usize> = (0..s.num_players()).filter(|&p| p != us && !s.is_folded(p)).collect();
        let mut chances = vec![];
        let mut suspects = vec![];
        for seats in asked {
            let mut of_kind = vec![];
            let mut chance = vec![];
            for &p in &live {
                let (mut sum, mut all) = (0.0, 0.0);
                let mut who: Suspects = vec![];
                for &(model, weight) in &seats[p] {
                    let (range, likely) = range(model, &self.boards, &self.seen[p], dead);
                    sum += weight * likely;
                    all += weight;
                    if likely > 0.0 {
                        who.push((model, weight * likely, Drawer::new(range.into_iter())));
                    }
                }
                if who.is_empty() {
                    // None of them could have acted so: any hand, then.
                    who.push((seats[p][0].0, 1.0, Drawer::new((0..HANDS).map(free))));
                }
                of_kind.push(who);
                chance.push(sum / all);
            }
            suspects.push(of_kind);
            chances.push(chance);
        }
        let copy = |&p: &usize| {
            let weight = |i: usize| self.as_file[p].weight(i).map_or(1.0, |w| w as f64) * free(i);
            Drawer::new((0..HANDS).map(weight))
        };
        let copies = live.iter().map(copy).collect();
        (Table { us, live, suspects, copies }, chances)
    }
}
