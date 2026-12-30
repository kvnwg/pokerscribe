//! The council as a strategy, read exactly as it plays in its chair ([`AsSeated`]).
//!
//! [`crate::strategy::Readable`] is the same for an attacker who knows our file and asks about every hand all the time. It takes two short ways
//! that are right for a council alone, and wrong where somebody holds its answer against the file's or where another player made some of its moves
//! (the bot with both, `docs/research/runs/one_bot/README.md`, "The 26 odd ones"):
//!
//! - it sets the button into the first chair before it asks the file, and the file rounds a bet it doesn't know by the chairs' numbers. So a
//!   council that says nothing gives other chances than the file does at the table;
//! - it doesn't judge hands that its own earlier moves would hardly have brought here.
//!
//! This one asks the file about the table as it is, and judges every hand it is asked about.

use std::collections::HashMap;
use std::sync::{Arc, Mutex};

use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, Config, Deal, State};

use crate::agent::{added, Council, Known};
use crate::cards::{mask, Starts, HANDS};
use crate::fixed::{spot, turned, Asked, Clock, Followed};
use crate::spot::SEATS;
use crate::strategy::Frozen;

/// The hand as the table sees it, with any cards where none are seen.
pub fn seen(public: &PublicState<'_>) -> State {
    let config = Config::new(public.starting_stacks(), public.small_blind(), public.big_blind(), public.ante(), public.button());
    let used = mask(public.board());
    let mut spare = (0..52 as Card).filter(|c| used >> c & 1 == 0);
    let mut card = || spare.next().expect("a card");
    let hole: Vec<_> = (0..public.num_players()).map(|_| [card(), card()]).collect();
    let board = std::array::from_fn(|k| public.board().get(k).copied().unwrap_or_else(&mut card));
    let mut s = State::new(&config.expect("a table"), Deal::new(&hole, board).expect("different cards")).expect("a table");
    public.history().iter().for_each(|m| s.apply(m.action).expect("a legal move"));
    s
}

/// A hand's moves and their chances, once it has been asked about.
type Said = Option<Vec<(Action, f64)>>;

/// Spots kept. When there are more all are forgotten: that costs time only.
const MOST: usize = 300;

/// A fixed council with notes that stay as they are.
pub struct AsSeated {
    council: Arc<Council>,
    notes: Option<Frozen>,
    /// By spot and button: whether the council is open there, and what it said by hand.
    said: Mutex<HashMap<(u64, usize), (bool, Vec<Said>)>>,
}

impl AsSeated {
    /// `notes`: what it knows of the others; without them it knows nobody.
    pub fn new(council: Arc<Council>, notes: Option<Frozen>) -> AsSeated {
        assert!(council.is_fixed(), "only a fixed council can be read: give it a salt");
        AsSeated { council, notes, said: Mutex::default() }
    }

    /// Our moves with each of `hands` at `s`, and their chances, and whether the council is open at `s`.
    fn judge(&self, s: &State, round: &State, hands: &[[Card; 2]]) -> (bool, Vec<Vec<(Action, f64)>>) {
        let mut probs = ActionProbs::new();
        let homes: Vec<Vec<(Action, f64)>> = hands
            .iter()
            .map(|&hand| {
                probs.clear();
                self.council.file().chances(&PublicState::new(s), hand, &mut probs);
                match self.council.drawn(spot(round), hand, &probs) {
                    Some(home) => vec![(home, 1.0)],
                    None => probs.as_slice().iter().copied().filter(|x| x.1 > 0.0).collect(),
                }
            })
            .collect();
        let (n, us) = (s.num_players(), round.current_player().expect("our turn"));
        // Seats of the turned hand are counted from the button on, the notes' places from the chair they are told from.
        let known: Known = self.notes.as_ref().map_or([None; SEATS], |notes| notes.known(n, us));
        let asked: Vec<Asked> = hands.iter().zip(&homes).map(|(&hand, x)| Asked { hand, homes: x.iter().map(|x| x.0).collect() }).collect();
        let mut followed = Followed::default();
        self.council.follow(&mut followed, round, &known);
        let answers = self.council.answer(round, &asked, &mut followed, &known, &Clock::default());
        (followed.judged, answers.into_iter().zip(&homes).map(|(moves, homes)| added(moves, homes)).collect())
    }

    /// Makes sure that these hands have been asked about, and gives what was said about all.
    /// [`Council::throws`] for the bot that holds this council: what becomes of its answer for each of these hands. Kept by whoever asks.
    pub fn throws(&self, public: &PublicState<'_>, mixes: &[([Card; 2], Vec<(Action, f64)>)]) -> Vec<Vec<(Action, f64)>> {
        let round = turned(&seen(public));
        let known: Known = self.notes.as_ref().map_or([None; SEATS], |notes| notes.known(round.num_players(), round.current_player().expect("our turn")));
        let mut followed = Followed::default();
        self.council.follow(&mut followed, &round, &known);
        self.council.throws(&round, mixes, &mut followed, &known, &Clock::default())
    }

    fn ask<T>(&self, public: &PublicState<'_>, hands: &[[Card; 2]], then: impl FnOnce(bool, &[Said]) -> T) -> T {
        let s = seen(public);
        let round = turned(&s);
        // The number of a spot knows the moves from the button on, but not where the button is.
        let key = (spot(&round), s.button());
        let at = |h: &[Card; 2]| Starts::get().at(*h);
        let new: Vec<[Card; 2]> = {
            let said = self.said.lock().expect("no thread has died");
            let row = said.get(&key);
            hands.iter().copied().filter(|h| row.is_none_or(|x| x.1[at(h)].is_none())).collect()
        };
        // Nobody waits while this thinks. Two who ask the same get the same.
        let (open, answers) = if new.is_empty() { (false, vec![]) } else { self.judge(&s, &round, &new) };
        let mut said = self.said.lock().expect("no thread has died");
        if said.len() >= MOST && !said.contains_key(&key) {
            said.clear();
        }
        // Whether it is open doesn't hang on the hand.
        let (is_open, row) = said.entry(key).or_insert_with(|| (false, vec![None; HANDS]));
        *is_open |= open;
        new.iter().zip(answers).for_each(|(hand, moves)| row[at(hand)] = Some(moves));
        // What was there a moment ago may have been forgotten since.
        let gone: Vec<[Card; 2]> = hands.iter().copied().filter(|h| row[at(h)].is_none()).collect();
        if !gone.is_empty() {
            let (open, answers) = self.judge(&s, &round, &gone);
            *is_open |= open;
            gone.iter().zip(answers).for_each(|(hand, moves)| row[at(hand)] = Some(moves));
        }
        then(*is_open, row)
    }

    /// Whether the council is open where `public` stands: everybody still in has paid and the gate lets it through. Then it judged the moves,
    /// and what it says is its word, also where that is the file's move.
    pub fn judges(&self, public: &PublicState<'_>, hand: [Card; 2]) -> bool {
        self.ask(public, &[hand], |open, _| open)
    }
}

impl Strategy for AsSeated {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        self.ask(public, &[hole], |_, said| said[Starts::get().at(hole)].as_ref().expect("it was asked").iter().for_each(|x| out.push(x.0, x.1)))
    }

    fn action_prob_for_range(&self, public: &PublicState<'_>, action: Action, hands: &[[Card; 2]], out: &mut [f64]) {
        self.ask(public, hands, |_, said| {
            for (hand, slot) in hands.iter().zip(out) {
                let moves = said[Starts::get().at(*hand)].as_ref().expect("it was asked");
                *slot = moves.iter().filter(|x| x.0 == action).map(|x| x.1).sum::<f64>() / moves.iter().map(|x| x.1).sum::<f64>();
            }
        })
    }
}
