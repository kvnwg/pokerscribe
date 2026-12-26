//! Bots with a memory for [`crate::forks`]: the council, and the council with a searcher under it.
//!
//! A council remembers from hand to hand, not within one: with its notes as they were when the hand began, it is a strategy that
//! says its chances for every hand it could hold ([`ThisHand`]). So its own hand can be averaged like that of a bot without a memory,
//! which takes most of the noise away.

use std::collections::HashMap;
use std::sync::{Arc, Mutex};

use arena::{Player, View};
use council::agent::{heard, Adviser, Council};
use council::fixed::{spot, turned, Asked, Clock, Followed};
use council::notes::Notes;
use council::spot::SEATS;
use lbr::{combo_index, ActionProbs, PublicState, Strategy, NUM_COMBOS};
use nlhe::{Action, Card, Config, Deal, State};

use crate::forks::{Remembers, Shared};

/// The hand as the table sees it, with any cards where none are seen.
fn seen(public: &PublicState<'_>) -> State {
    let config = Config::new(public.starting_stacks(), public.small_blind(), public.big_blind(), public.ante(), public.button());
    let used = lbr::card_mask(public.board());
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

/// The council with the notes it had when the hand began. It does what [`council::agent::Seated`] does at the table, for as many hands
/// as are asked about. ([`council::strategy::Readable`] is the same for an attacker, but it sets the button into the first chair before
/// it asks the file, and the file rounds a bet it doesn't know by the chairs' numbers.)
struct ThisHand {
    council: Arc<Council>,
    /// By chair.
    notes: Vec<Option<Notes>>,
    /// By spot, then hand.
    said: Mutex<HashMap<u64, Vec<Said>>>,
}

impl ThisHand {
    /// Makes sure that these hands have been asked about, and gives what was said about all.
    fn ask<T>(&self, public: &PublicState<'_>, hands: &[[Card; 2]], then: impl FnOnce(&[Said]) -> T) -> T {
        let s = seen(public);
        let round = turned(&s);
        // The number of a spot knows the moves from the button on, but not where the button is.
        let mut said = self.said.lock().expect("no thread has died");
        let said = said.entry(spot(&round)).or_insert_with(|| vec![None; NUM_COMBOS]);
        let at = |h: &[Card; 2]| combo_index(h[0], h[1]);
        let new: Vec<[Card; 2]> = hands.iter().copied().filter(|h| said[at(h)].is_none()).collect();
        if !new.is_empty() {
            let mut probs = ActionProbs::new();
            let homes: Vec<Vec<(Action, f64)>> = new
                .iter()
                .map(|&hand| {
                    probs.clear();
                    self.council.file().chances(&PublicState::new(&s), hand, &mut probs);
                    match self.council.drawn(spot(&round), hand, &probs) {
                        Some(home) => vec![(home, 1.0)],
                        None => probs.as_slice().iter().copied().filter(|x| x.1 > 0.0).collect(),
                    }
                })
                .collect();
            let (n, button) = (s.num_players(), s.button());
            let known: [Option<&Notes>; SEATS] = std::array::from_fn(|k| self.notes[(k + button) % n].as_ref());
            let asked: Vec<Asked> = new.iter().zip(&homes).map(|(&hand, x)| Asked { hand, homes: x.iter().map(|x| x.0).collect() }).collect();
            let mut followed = Followed::default();
            self.council.follow(&mut followed, &round, &known);
            let answers = self.council.answer(&round, &asked, &mut followed, &known, &Clock::default());
            for ((hand, moves), homes) in new.iter().zip(answers).zip(homes) {
                let mut out: Vec<(Action, f64)> = vec![];
                for (action, (_, chance)) in moves.into_iter().zip(homes) {
                    match out.iter_mut().find(|x| x.0 == action) {
                        Some(x) => x.1 += chance,
                        None => out.push((action, chance)),
                    }
                }
                said[at(hand)] = Some(out);
            }
        }
        then(said)
    }
}

impl Strategy for ThisHand {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        self.ask(public, &[hole], |said| said[combo_index(hole[0], hole[1])].as_ref().expect("it was asked").iter().for_each(|x| out.push(x.0, x.1)))
    }

    fn action_prob_for_range(&self, public: &PublicState<'_>, action: Action, hands: &[[Card; 2]], out: &mut [f64]) {
        self.ask(public, hands, |said| {
            for (hand, slot) in hands.iter().zip(out) {
                let moves = said[combo_index(hand[0], hand[1])].as_ref().expect("it was asked");
                *slot = moves.iter().filter(|x| x.0 == action).map(|x| x.1).sum::<f64>() / moves.iter().map(|x| x.1).sum::<f64>();
            }
        })
    }
}

/// The council in a chair, with its notes laid open for the hand that begins.
pub struct Noted {
    council: Arc<Council>,
    adviser: Adviser,
    /// The same council once more. It says what it noted after each hand, which the adviser doesn't.
    twin: Box<dyn Player>,
    notes: Arc<Mutex<HashMap<u32, Notes>>>,
    now: Option<Shared>,
}

impl Noted {
    pub fn new(council: Arc<Council>) -> Noted {
        let notes = Arc::new(Mutex::new(HashMap::new()));
        let to = Arc::clone(&notes);
        let hears = Arc::new(move |_, _, _, x: &HashMap<u32, Notes>| *to.lock().expect("no thread has died") = x.clone());
        let twin = heard("twin", Arc::clone(&council), Some(hears)).player();
        Noted { adviser: Adviser::new(Arc::clone(&council)), council, twin, notes, now: None }
    }
}

impl Remembers for Noted {
    fn begin_session(&mut self, session: u64) {
        self.adviser.begin_session(session);
        self.twin.begin_session(session);
        self.notes.lock().expect("no thread has died").clear();
    }

    fn begin_hand(&mut self, view: &View<'_>) {
        self.adviser.begin_hand(view);
        self.twin.begin_hand(view);
        self.now = None;
        if self.council.is_fixed() {
            let notes = self.notes.lock().expect("no thread has died");
            let of = |seat: usize| view.player_id(seat).filter(|_| seat != view.seat()).and_then(|id| notes.get(&id).cloned());
            let notes = (0..view.num_players()).map(of).collect();
            self.now = Some(Arc::new(ThisHand { council: Arc::clone(&self.council), notes, said: Mutex::default() }));
        }
    }

    fn chances(&mut self, view: &View<'_>) -> Vec<(Action, f64)> {
        self.twin.act(view);
        self.adviser.chances(view)
    }

    fn end_hand(&mut self, view: &View<'_>) {
        self.adviser.end_hand(view);
        self.twin.end_hand(view);
    }

    fn this_hand(&self) -> Option<Shared> {
        self.now.clone()
    }
}

/// Whether two mixes of moves are the same.
fn same(a: &ActionProbs, b: &ActionProbs) -> bool {
    let (x, y) = (a.total(), b.total());
    a.as_slice().iter().all(|m| (m.1 / x - b.prob(m.0) / y).abs() < 1e-9) && b.as_slice().iter().all(|m| (m.1 / y - a.prob(m.0) / x).abs() < 1e-9)
}

/// The council, and the searcher with every hand with which the council would play as the file.
pub struct Under {
    council: Shared,
    file: Shared,
    search: Shared,
}

impl Under {
    pub fn new(council: Shared, file: Shared, search: Shared) -> Under {
        Under { council, file, search }
    }

    fn of(who: &Shared, public: &PublicState<'_>, hole: [Card; 2]) -> ActionProbs {
        let mut probs = ActionProbs::new();
        who.action_probs(public, hole, &mut probs);
        probs
    }

    /// The council's mix with this hand, if it isn't the file's.
    fn speaks(&self, public: &PublicState<'_>, hole: [Card; 2]) -> Option<ActionProbs> {
        let council = Self::of(&self.council, public, hole);
        (!same(&council, &Self::of(&self.file, public, hole))).then_some(council)
    }
}

impl Strategy for Under {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        match self.speaks(public, hole) {
            None => self.search.action_probs(public, hole, out),
            Some(council) => council.as_slice().iter().for_each(|x| out.push(x.0, x.1)),
        }
    }

    fn action_prob_for_range(&self, public: &PublicState<'_>, action: Action, hands: &[[Card; 2]], out: &mut [f64]) {
        // The council is asked about all of them at once here, so asking hand by hand afterwards costs nothing.
        self.council.action_prob_for_range(public, action, hands, out);
        let quiet: Vec<usize> = (0..hands.len()).filter(|&k| self.speaks(public, hands[k]).is_none()).collect();
        let asked: Vec<[Card; 2]> = quiet.iter().map(|&k| hands[k]).collect();
        let mut search = vec![0.0; asked.len()];
        self.search.action_prob_for_range(public, action, &asked, &mut search);
        quiet.iter().zip(search).for_each(|(&k, chance)| out[k] = chance);
    }
}

/// [`Under`] in a chair, with the council's notes.
pub struct Both {
    council: Noted,
    file: Shared,
    search: Shared,
    now: Option<Shared>,
    /// In this hand it doesn't think: it plays as the council alone.
    rests: bool,
}

impl Both {
    pub fn new(council: Arc<Council>, file: Shared, search: Shared) -> Both {
        Both { council: Noted::new(council), file, search, now: None, rests: false }
    }
}

impl Remembers for Both {
    fn begin_session(&mut self, session: u64) {
        self.council.begin_session(session)
    }

    fn begin_hand(&mut self, view: &View<'_>) {
        self.council.begin_hand(view);
        self.rests = false;
        self.now = self.council.this_hand().map(|council| Arc::new(Under::new(council, Arc::clone(&self.file), Arc::clone(&self.search))) as Shared);
    }

    fn chances(&mut self, view: &View<'_>) -> Vec<(Action, f64)> {
        let said = self.council.chances(view);
        if self.rests {
            return said;
        }
        let state = search::agents::visible_state(view);
        let public = PublicState::new(&state);
        let mut mix = ActionProbs::new();
        said.iter().for_each(|x| mix.push(x.0, x.1));
        if !same(&mix, &Under::of(&self.file, &public, view.hole())) {
            return said;
        }
        Under::of(&self.search, &public, view.hole()).as_slice().to_vec()
    }

    fn end_hand(&mut self, view: &View<'_>) {
        self.council.end_hand(view)
    }

    fn this_hand(&self) -> Option<Shared> {
        self.now.clone()
    }

    fn rest(&mut self) {
        self.rests = true;
    }
}
