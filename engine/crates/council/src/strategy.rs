//! The council as a strategy that an attacker can read: what it does with every hand it could hold,
//! at once ([`lbr::Strategy`]).
//!
//! With `home=seat` our file's own move is drawn at the table, so a hand has a chance for each move:
//! the sum of the file's chances over the moves that the council answers so. With `home=salt` every
//! hand has one move.
//!
//! With notes, the players must be known. An attacker's test freezes them: [`Frozen`] says who sits
//! where, counted from the attacker.

use std::collections::{HashMap, VecDeque};
use std::sync::atomic::{AtomicU64, Ordering};
use std::sync::{Arc, Mutex};
use std::time::Instant;

use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, Config, Deal, State};

use crate::agent::{Council, Known, Named};
use crate::cards::{mask, Starts, HANDS};
use crate::fixed::{spot, Asked, Clock, Followed};
use crate::notes::Notes;
use crate::spot::SEATS;

/// Notes that stay as they are, for a test in which the attacker has a seat of its own.
#[derive(Clone, Debug)]
pub struct Frozen {
    /// Our seat, counted clockwise from the attacker's.
    pub place: usize,
    /// What we know of each player, counted the same way; the attacker is 0.
    pub notes: Vec<Option<Notes>>,
}

impl Frozen {
    /// One line of a file of notes: what `me` knew of `about` after some hands of a session.
    pub fn line(session: u64, hands: u32, me: u32, about: u32, notes: &Notes) -> String {
        format!("{session} {hands} {me} {about} {}\n", notes.line())
    }

    /// The notes of the player `place` after `hands` hands of a session, from the lines of a file.
    pub fn of_lines(text: &str, session: u64, hands: u32, place: usize, council: &Council) -> Result<Frozen, String> {
        let mut notes = vec![None; SEATS];
        let from = format!("{session} {hands} {place} ");
        for line in text.lines().filter_map(|x| x.strip_prefix(&from)) {
            let (about, line) = line.split_once(' ').ok_or("notes: half a line")?;
            let about = about.parse::<usize>().ok().filter(|&x| x < SEATS && x != place).ok_or("notes on nobody")?;
            notes[about] = Some(Notes::of_line(line, council.library())?);
        }
        if notes.iter().all(|x| x.is_none()) {
            return Err(format!("no notes of player {place} after {hands} hands of session {session}"));
        }
        Ok(Frozen { place, notes })
    }
}

/// The chance of each move, by hand.
struct Answers {
    moves: Vec<(Action, Box<[f32; HANDS]>)>,
}

/// Answers kept: before the flop the same spots come again and again, after it only for as long as
/// a hand lasts.
#[derive(Default)]
struct Kept {
    before: HashMap<u64, Arc<Answers>>,
    after: VecDeque<(u64, Arc<Answers>)>,
}

const MOST_BEFORE: usize = 12_000;
const MOST_AFTER: usize = 400;

/// How often it was asked, and what that took.
#[derive(Default)]
struct Counts {
    spots: AtomicU64,
    known_spots: AtomicU64,
    spot_nanos: AtomicU64,
    hands: AtomicU64,
    hand_nanos: AtomicU64,
}

/// A fixed council that can be read.
pub struct Readable {
    council: Arc<Council>,
    frozen: Option<Frozen>,
    kept: Mutex<Kept>,
    counts: Counts,
}

/// The hand as the table sees it, with the button in the first chair and any cards where none are seen.
fn seen(public: &PublicState<'_>) -> State {
    let (n, button) = (public.num_players(), public.button());
    let stacks: Vec<_> = (0..n).map(|k| public.starting_stacks()[(k + button) % n]).collect();
    let config = Config::new(&stacks, public.small_blind(), public.big_blind(), public.ante(), 0);
    let used = mask(public.board());
    let mut spare = (0..52 as Card).filter(|c| used & 1 << c == 0);
    let mut card = || spare.next().expect("a card");
    let hole: Vec<_> = (0..n).map(|_| [card(), card()]).collect();
    let board = std::array::from_fn(|k| public.board().get(k).copied().unwrap_or_else(&mut card));
    let deal = Deal::new(&hole, board).expect("different cards");
    let mut s = State::new(&config.expect("a table"), deal).expect("different cards");
    public.history().iter().for_each(|m| s.apply(m.action).expect("a legal move"));
    s
}

impl Readable {
    /// What the agent's name after `council:` asks for. One more option than at the table:
    /// `frozen=FILE@SESSION@HANDS`, notes that stay as they are ([`Frozen`]); `place` is then our seat,
    /// counted from the attacker's.
    pub fn named(rest: &str, place: Option<usize>) -> Result<Readable, String> {
        let (file, options) = rest.split_once('?').unwrap_or((rest, ""));
        let (frozen, options): (Vec<_>, Vec<_>) = options.split('&').partition(|x| x.starts_with("frozen="));
        let name = format!("{file}?{}", options.join("&"));
        let council = Named::parse(&name)?.open()?;
        if !council.is_fixed() {
            return Err("only a fixed council can be read: give it salt=N".into());
        }
        let frozen = frozen.first().map(|option| {
            let parts: Vec<&str> = option["frozen=".len()..].split('@').collect();
            let [path, session, hands] = parts[..] else { return Err(format!("{option}: FILE@SESSION@HANDS")) };
            let number = |x: &str| x.parse::<u64>().map_err(|_| format!("{option}: {x:?} is not a number"));
            let place = place.ok_or(format!("{option}: one council a place, please"))?;
            let text = std::fs::read_to_string(path).map_err(|e| format!("{path}: {e}"))?;
            Frozen::of_lines(&text, number(session)?, number(hands)? as u32, place, &council)
        });
        let frozen = frozen.transpose()?;
        Ok(Readable::new(Arc::new(council), frozen))
    }

    /// `frozen`: the notes, for a council that keeps some; without them it knows nobody.
    pub fn new(council: Arc<Council>, frozen: Option<Frozen>) -> Readable {
        assert!(council.is_fixed(), "only a fixed council can be read: give it a salt");
        Readable { council, frozen, kept: Mutex::default(), counts: Counts::default() }
    }

    /// Our move with each of `hands` at `s`, with its chances.
    fn answer(&self, s: &State, hands: &[[Card; 2]]) -> Vec<Vec<(Action, f64)>> {
        let us = s.current_player().expect("our turn");
        let public = PublicState::new(s);
        let spot = spot(s);
        let mut probs = ActionProbs::new();
        let (asked, chances): (Vec<Asked>, Vec<Vec<f64>>) = hands
            .iter()
            .map(|&hand| {
                probs.clear();
                self.council.file().chances(&public, hand, &mut probs);
                let moves = match self.council.drawn(spot, hand, &probs) {
                    Some(home) => vec![(home, 1.0)],
                    None => {
                        let total = probs.total();
                        probs.as_slice().iter().filter(|x| x.1 > 0.0).map(|x| (x.0, x.1 / total)).collect()
                    }
                };
                let (homes, chances) = moves.into_iter().unzip();
                (Asked { hand, homes }, chances)
            })
            .unzip();
        let mut followed = Followed::default();
        followed.follow(s, us);
        let known: Known = std::array::from_fn(|seat| {
            let frozen = self.frozen.as_ref()?;
            let n = s.num_players();
            frozen.notes.get((seat + frozen.place + n - us) % n)?.as_ref()
        });
        let answers = self.council.answer(s, &asked, &mut followed, &known, &Clock::default());
        answers.into_iter().zip(chances).map(|(moves, chances)| moves.into_iter().zip(chances).collect()).collect()
    }

    /// What was kept for a spot.
    fn kept(&self, before: bool, spot: u64) -> Option<Arc<Answers>> {
        let kept = self.kept.lock().expect("no thread has died");
        if before {
            kept.before.get(&spot).cloned()
        } else {
            kept.after.iter().rev().find(|x| x.0 == spot).map(|x| x.1.clone())
        }
    }

    /// Our chances with every hand.
    fn all(&self, public: &PublicState<'_>) -> Arc<Answers> {
        let from = Instant::now();
        let s = seen(public);
        let (spot, before) = (spot(&s), public.board().is_empty());
        self.counts.spots.fetch_add(1, Ordering::Relaxed);
        if let Some(answers) = self.kept(before, spot) {
            self.counts.known_spots.fetch_add(1, Ordering::Relaxed);
            return answers;
        }
        let board = mask(public.board());
        let hands: Vec<_> = Starts::get().hands.iter().copied().filter(|h| board & mask(h) == 0).collect();
        let mut answers = Answers { moves: vec![] };
        for (hand, moves) in hands.iter().zip(self.answer(&s, &hands)) {
            for (action, chance) in moves {
                let at = answers.moves.iter().position(|x| x.0 == action).unwrap_or_else(|| {
                    answers.moves.push((action, Box::new([0.0; HANDS])));
                    answers.moves.len() - 1
                });
                answers.moves[at].1[Starts::get().at(*hand)] += chance as f32;
            }
        }
        let answers = Arc::new(answers);
        let mut kept = self.kept.lock().expect("no thread has died");
        if !before {
            kept.after.push_back((spot, answers.clone()));
            if kept.after.len() > MOST_AFTER {
                kept.after.pop_front();
            }
        } else if kept.before.len() < MOST_BEFORE {
            kept.before.insert(spot, answers.clone());
        }
        self.counts.spot_nanos.fetch_add(from.elapsed().as_nanos() as u64, Ordering::Relaxed);
        answers
    }

    /// Spots asked about with every hand, how many of them were known already, the milliseconds a new
    /// one took; single hands asked about, and the milliseconds one took.
    pub fn report(&self) -> [(&'static str, f64); 5] {
        let get = |x: &AtomicU64| x.load(Ordering::Relaxed) as f64;
        let c = &self.counts;
        let (spots, known, hands) = (get(&c.spots), get(&c.known_spots), get(&c.hands));
        [
            ("spots", spots),
            ("known_spots", known),
            ("ms_a_new_spot", get(&c.spot_nanos) / 1e6 / (spots - known).max(1.0)),
            ("hands", hands),
            ("ms_a_hand", get(&c.hand_nanos) / 1e6 / hands.max(1.0)),
        ]
    }
}

impl Strategy for Readable {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        let from = Instant::now();
        let s = seen(public);
        if let Some(answers) = self.kept(public.board().is_empty(), spot(&s)) {
            let hand = Starts::get().at(hole);
            let some = answers.moves.iter().filter(|x| x.1[hand] > 0.0);
            some.for_each(|x| out.push(x.0, x.1[hand] as f64));
        } else {
            for (action, chance) in self.answer(&s, &[hole]).remove(0) {
                match out.as_slice().iter().any(|x| x.0 == action) {
                    true => {
                        let sum: Vec<_> = out.as_slice().iter().map(|x| (x.0, x.1 + if x.0 == action { chance } else { 0.0 })).collect();
                        out.clear();
                        sum.into_iter().for_each(|x| out.push(x.0, x.1));
                    }
                    false => out.push(action, chance),
                }
            }
        }
        self.counts.hands.fetch_add(1, Ordering::Relaxed);
        self.counts.hand_nanos.fetch_add(from.elapsed().as_nanos() as u64, Ordering::Relaxed);
    }

    fn action_prob_for_range(&self, public: &PublicState<'_>, action: Action, hands: &[[Card; 2]], out: &mut [f64]) {
        let answers = self.all(public);
        let chances = answers.moves.iter().find(|x| x.0 == action).map(|x| &x.1);
        for (hand, slot) in hands.iter().zip(out) {
            *slot = chances.map_or(0.0, |x| x[Starts::get().at(*hand)] as f64);
        }
    }
}
