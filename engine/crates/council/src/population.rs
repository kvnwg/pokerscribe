//! The council's models as weak players at the trainer's practice table
//! ([`blueprint::WeakSeats`]). For each deal a kind is drawn, each with the same chance, and then
//! any player of that kind.

use std::sync::Arc;

use blueprint::{AtTheTable, WeakPlayers, WeakSeats, WeakSeatsSettings};
use nlhe::{Action, State};

use crate::dice::Dice;
use crate::models::{library, Kind, Memo, Model};

/// The council's weak players for a training that asks for them (`training.weak_seats`): a program's
/// [`blueprint::weak_seats::bring`].
pub fn weak_seats(settings: &WeakSeatsSettings) -> Result<AtTheTable, String> {
    let people = Population::parse(&settings.kinds, settings.people)?;
    Ok(Arc::new(WeakSeats::new(Arc::new(people), settings.chance)))
}

/// Weak players of some kinds.
pub struct Population {
    kinds: Vec<Kind>,
    models: Vec<Vec<Model>>,
}

/// Players of a kind that a number can name.
const EACH: u32 = 1 << 16;

impl Population {
    /// The players of these kinds, each one of [`Kind::ALL`]. `seed` draws the invented ones and the amateurs.
    pub fn new(kinds: &[Kind], seed: u64) -> Population {
        assert!(!kinds.is_empty(), "a population of nobody");
        let models = library(kinds, seed, None);
        assert!(models.iter().all(|m| !m.is_empty() && m.len() < EACH as usize));
        Population { kinds: kinds.to_vec(), models }
    }

    /// The kinds by their letters, as `GTDR` ([`Kind::letter`]), each at most once.
    pub fn parse(letters: &str, seed: u64) -> Result<Population, String> {
        let mut kinds = Vec::new();
        for letter in letters.chars() {
            let known = Kind::of_letter(letter).filter(|k| Kind::ALL.contains(k)); // the single people and those with a wrong goal need files of their own
            let kind = known.ok_or(format!("{letter}: a kind is G, T, D or R"))?;
            if kinds.contains(&kind) {
                return Err(format!("{letters}: {letter} twice"));
            }
            kinds.push(kind);
        }
        if kinds.is_empty() {
            return Err("no kind of weak player".into());
        }
        Ok(Population::new(&kinds, seed))
    }

    pub fn kinds(&self) -> &[Kind] {
        &self.kinds
    }

    /// The model behind a number of [`WeakPlayers::draw`].
    pub fn model(&self, who: u32) -> &Model {
        &self.models[(who / EACH) as usize][(who % EACH) as usize]
    }
}

impl WeakPlayers for Population {
    type Memory = Memo;

    fn draw(&self, luck: u64) -> u32 {
        let mut dice = Dice::new(luck);
        let kind = dice.below(self.models.len());
        kind as u32 * EACH + dice.below(self.models[kind].len()) as u32
    }

    fn act(&self, who: u32, s: &State, memory: &mut Memo, luck: u64) -> Action {
        let me = s.current_player().expect("somebody is to act");
        self.model(who).act_once_seen(s, s.hole_cards(me), memory, &mut Dice::new(luck))
    }
}
