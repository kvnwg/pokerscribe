//! The council as a strategy that an attacker can read: what it does with every hand it could hold,
//! at once ([`lbr::Strategy`]).
//!
//! With `home=seat` our file's own move is drawn at the table, so a hand has a chance for each move:
//! the sum of the file's chances over the moves that the council answers so. With `home=salt` every
//! hand has one move.
//!
//! Asked about every hand, it judges those it may still hold here, by its own earlier moves in the hand. The
//! rest, the ones it would have come here with less than a thousandth as often as with its likeliest, get the
//! file's chances ([`SELDOM`]): they hardly weigh in anybody's sums. A hand asked about alone, as at the table, is
//! always judged.
//!
//! With a second file ([`crate::second`]) the file's chances are those of the file that plays the hand.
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
use crate::dice::mix;
use crate::fixed::{spot, Asked, Clock, Followed};
use crate::notes::Notes;
use crate::second::first_decision;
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
    /// The notes by seat of a [`turned`](crate::fixed::turned) table of `players`, where the seat `us` is ours.
    pub fn known(&self, players: usize, us: usize) -> crate::agent::Known<'_> {
        std::array::from_fn(|seat| if seat < players { self.notes.get((seat + self.place + players - us) % players)?.as_ref() } else { None })
    }

    /// One line of a file of notes: what `me` knew of `about` after some hands of a session, at which both sat from the start.
    pub fn line(session: u64, hands: u32, me: u32, about: u32, notes: &Notes) -> String {
        assert!([0, hands].contains(&notes.hands), "notes on {} hands after {hands} of the session", notes.hands);
        format!("{session} {hands} {me} {about} {}\n", notes.line())
    }

    /// The notes of the player `place` after `hands` hands of a session, from the lines of a file.
    pub fn of_lines(text: &str, session: u64, hands: u32, place: usize, council: &Council) -> Result<Frozen, String> {
        let mut notes = vec![None; SEATS];
        let from = format!("{session} {hands} {place} ");
        for line in text.lines().filter_map(|x| x.strip_prefix(&from)) {
            let (about, line) = line.split_once(' ').ok_or("notes: half a line")?;
            let about = about.parse::<usize>().ok().filter(|&x| x < SEATS && x != place).ok_or("notes on nobody")?;
            notes[about] = Some(council.recall(line, hands)?);
        }
        if notes.iter().all(|x| x.is_none()) {
            return Err(format!("no notes of player {place} after {hands} hands of session {session}"));
        }
        Ok(Frozen { place, notes })
    }
}

/// The chance of each move, by hand.
struct Answers {
    moves: Vec<(Action, Box<[f64; HANDS]>)>,
    /// The hands that were judged; the others have the file's chances.
    judged: Box<[bool; HANDS]>,
}

impl Answers {
    fn of(&self, action: Action) -> Option<&[f64; HANDS]> {
        self.moves.iter().find(|x| x.0 == action).map(|x| &*x.1)
    }
}

/// A hand that comes to a spot less than this often, against the likeliest one, isn't judged there.
pub const SELDOM: f64 = 0.001;

/// Answers kept: before the flop the same spots come again and again, after it only for as long as
/// a hand lasts.
#[derive(Default)]
struct Kept {
    before: HashMap<u64, Arc<Answers>>,
    after: VecDeque<(u64, Arc<Answers>)>,
}

const MOST_BEFORE: usize = 30_000;
const MOST_AFTER: usize = 400;

/// How often it was asked, and what that took.
#[derive(Default)]
struct Counts {
    spots: AtomicU64,
    /// New ones by street, the time they took, the hands judged there, and how much of what we may hold the
    /// others were, in billionths.
    new: [[AtomicU64; 4]; 4],
    hands: AtomicU64,
    hand_nanos: AtomicU64,
}

/// A fixed council that can be read.
pub struct Readable {
    council: Arc<Council>,
    frozen: Option<Frozen>,
    seldom: f64,
    kept: Mutex<Kept>,
    /// By the spot of our first decision: whether the second file plays the hand.
    seconds: Mutex<HashMap<u64, bool>>,
    counts: Counts,
    /// Of a range it judges only the hands that it is asked about ([`Readable::only_asked`]). The last answers, by the spot and these hands.
    few: Option<Mutex<VecDeque<(u64, Arc<ByHand>)>>>,
}

/// For each hand that was asked about: our moves with it, and their chances.
type ByHand = Vec<Vec<(Action, f64)>>;

/// How many of these answers are kept: whoever asks about a raise and then makes it asks twice in a row.
const MOST_FEW: usize = 64;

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
    /// What the agent's name after `council:` asks for. Two more options than at the table:
    /// `frozen=FILE@SESSION@HANDS`, notes that stay as they are ([`Frozen`]); `place` is then our seat,
    /// counted from the attacker's. `seldom=N`: another bar than [`SELDOM`].
    pub fn named(rest: &str, place: Option<usize>) -> Result<Readable, String> {
        Readable::named_on(rest, place, &|named| named.open())
    }

    /// [`Readable::named`], with the council that `open` makes of the name ([`Named::open_on`]).
    pub fn named_on(rest: &str, place: Option<usize>, open: &dyn Fn(&Named<'_>) -> Result<Council, String>) -> Result<Readable, String> {
        let (file, options) = rest.split_once('?').unwrap_or((rest, ""));
        let (frozen, options): (Vec<_>, Vec<_>) = options.split('&').partition(|x| x.starts_with("frozen="));
        let (seldom, options): (Vec<_>, Vec<_>) = options.into_iter().partition(|x| x.starts_with("seldom="));
        let share = |x: &&str| x["seldom=".len()..].parse().ok().filter(|x| (0.0..=1.0).contains(x));
        let seldom = seldom.first().map_or(Some(SELDOM), share).ok_or("seldom=: a number from 0 to 1")?;
        let name = format!("{file}?{}", options.join("&"));
        let council = open(&Named::parse(&name)?)?;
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
        Ok(Readable::new(Arc::new(council), frozen).with_seldom(seldom))
    }

    /// `frozen`: the notes, for a council that keeps some; without them it knows nobody.
    pub fn new(council: Arc<Council>, frozen: Option<Frozen>) -> Readable {
        assert!(council.is_fixed(), "only a fixed council can be read: give it a salt");
        Readable { council, frozen, seldom: SELDOM, kept: Mutex::default(), seconds: Mutex::default(), counts: Counts::default(), few: None }
    }

    /// Another bar than [`SELDOM`]; 0 judges every hand.
    pub fn with_seldom(self, seldom: f64) -> Readable {
        Readable { seldom, ..self }
    }

    /// Asked about a range, it judges the hands of that range and no others, for a council that takes long and an attacker that has only some of our hands in mind.
    /// What it says about a hand stays the same.
    pub fn only_asked(self) -> Readable {
        Readable { few: Some(Mutex::default()), ..self }
    }

    /// Our moves with each of `hands` at `s`, made by [`seen`], of [`Readable::only_asked`].
    fn few(&self, few: &Mutex<VecDeque<(u64, Arc<ByHand>)>>, s: &State, hands: &[[Card; 2]]) -> Arc<ByHand> {
        let at = spot(s);
        let key = hands.iter().fold(at, |key, hand| mix(key, Starts::get().at(*hand) as u64));
        if let Some((_, answers)) = few.lock().expect("no thread has died").iter().rev().find(|x| x.0 == key) {
            return Arc::clone(answers);
        }
        let (second, mut probs) = (self.takes_second(s), ActionProbs::new());
        let homes = hands.iter().map(|&hand| self.homes(s, second, at, hand, &mut probs)).collect();
        let answers = Arc::new(self.judge(s, hands, homes));
        let mut few = few.lock().expect("no thread has died");
        few.push_back((key, Arc::clone(&answers)));
        if few.len() > MOST_FEW {
            few.pop_front();
        }
        answers
    }

    /// Who sits where, for whoever is to act at `s`: us.
    fn known(&self, s: &State) -> Known<'_> {
        let us = s.current_player().expect("our turn");
        std::array::from_fn(|seat| {
            let frozen = self.frozen.as_ref()?;
            let n = s.num_players();
            frozen.notes.get((seat + frozen.place + n - us) % n)?.as_ref()
        })
    }

    /// Whether the second file plays this hand for us. Kept, because every hand we could hold asks it at every spot.
    fn takes_second(&self, s: &State) -> bool {
        if self.council.second().is_none() {
            return false;
        }
        let first = first_decision(s);
        let key = spot(&first);
        if let Some(&second) = self.seconds.lock().expect("no thread has died").get(&key) {
            return second;
        }
        let second = self.council.takes_second(&first, &self.known(&first));
        self.seconds.lock().expect("no thread has died").insert(key, second);
        second
    }

    /// The home moves with `hand` at `s`, from the file that plays the hand, and their chances.
    fn homes(&self, s: &State, second: bool, spot: u64, hand: [Card; 2], probs: &mut ActionProbs) -> Vec<(Action, f64)> {
        probs.clear();
        self.council.file_of(second).chances(&PublicState::new(s), hand, probs);
        match self.council.drawn(spot, hand, probs) {
            Some(home) => vec![(home, 1.0)],
            None => {
                let total = probs.total();
                probs.as_slice().iter().filter(|x| x.1 > 0.0).map(|x| (x.0, x.1 / total)).collect()
            }
        }
    }

    /// Our moves with each of `hands` at `s`, and their chances, where `homes` are the file's.
    fn judge(&self, s: &State, hands: &[[Card; 2]], homes: Vec<Vec<(Action, f64)>>) -> Vec<Vec<(Action, f64)>> {
        let moves = |x: &Vec<(Action, f64)>| x.iter().map(|x| x.0).collect();
        let asked: Vec<Asked> = hands.iter().zip(&homes).map(|(&hand, x)| Asked { hand, homes: moves(x) }).collect();
        let known = self.known(s);
        let mut followed = Followed::default();
        self.council.follow(&mut followed, s, &known);
        let answers = self.council.answer(s, &asked, &mut followed, &known, &Clock::default());
        let chances = |x: Vec<(Action, f64)>| x.into_iter().map(|x| x.1);
        answers.into_iter().zip(homes).map(|(moves, x)| moves.into_iter().zip(chances(x)).collect()).collect()
    }

    /// At `s` with `hole`: a page of the log for each move our file may make there, and the file's chance of it ([`crate::agent::Trial::log`]). None where the
    /// council isn't open. For programs that measure.
    pub fn pages(&self, s: &State, hole: [Card; 2]) -> Vec<(f64, crate::ledger::Page)> {
        assert!(self.council.logs(), "a council that writes nothing: log=on");
        let s = seen(&PublicState::new(s));
        let homes = self.homes(&s, self.takes_second(&s), spot(&s), hole, &mut ActionProbs::new());
        crate::ledger::take();
        self.judge(&s, &[hole], vec![homes.clone()]);
        let chance = |home: Action| homes.iter().filter(|x| x.0 == home).map(|x| x.1).sum();
        crate::ledger::take().into_iter().map(|page| (chance(page.home), page)).collect()
    }

    /// Which hands we may still hold at `s`, by our own moves so far, and how much of the whole the rest are.
    fn may_hold(&self, s: &State) -> (Vec<bool>, f64) {
        let us = s.current_player().expect("our turn");
        let board = mask(s.board());
        let mut reach: Vec<f64> = Starts::get().hands.iter().map(|h| (board & mask(h) == 0) as u8 as f64).collect();
        let free = reach.clone();
        let config = Config::new(s.starting_stacks(), s.small_blind(), s.big_blind(), s.ante(), s.button());
        let mut at = State::new(&config.expect("a table"), *s.deal()).expect("the same cards");
        for m in s.history() {
            if m.seat as usize == us {
                match self.all(&at).of(m.action) {
                    Some(chances) => reach.iter_mut().zip(chances).for_each(|(x, &c)| *x *= c),
                    None => reach.fill(0.0),
                }
            }
            at.apply(m.action).expect("a legal move");
        }
        let most = reach.iter().copied().fold(0.0, f64::max);
        // Somebody made a move we never make: any hand, then.
        let reach = if most > 0.0 { reach } else { free };
        let least = most.max(f64::MIN_POSITIVE) * self.seldom;
        let rest: f64 = reach.iter().filter(|&&x| x < least).sum();
        let share = rest / reach.iter().sum::<f64>().max(f64::MIN_POSITIVE);
        (reach.into_iter().map(|x| x >= least).collect(), share)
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

    /// Our chances with every hand at `s`, made by [`seen`].
    fn all(&self, s: &State) -> Arc<Answers> {
        let (spot, before) = (spot(s), s.board().is_empty());
        self.counts.spots.fetch_add(1, Ordering::Relaxed);
        if let Some(answers) = self.kept(before, spot) {
            return answers;
        }
        let mut answers = Answers { moves: vec![], judged: Box::new([false; HANDS]) };
        let (judged, rest) = self.may_hold(s);
        answers.judged.copy_from_slice(&judged);
        let from = Instant::now();
        let mut put = |hand: usize, moves: Vec<(Action, f64)>| {
            for (action, chance) in moves {
                let at = answers.moves.iter().position(|x| x.0 == action).unwrap_or_else(|| {
                    answers.moves.push((action, Box::new([0.0; HANDS])));
                    answers.moves.len() - 1
                });
                answers.moves[at].1[hand] += chance;
            }
        };
        let (board, second, mut probs) = (mask(s.board()), self.takes_second(s), ActionProbs::new());
        let (mut places, mut hands, mut homes) = (vec![], vec![], vec![]);
        for (i, &hand) in Starts::get().hands.iter().enumerate().filter(|x| board & mask(x.1) == 0) {
            let home = self.homes(s, second, spot, hand, &mut probs);
            if answers.judged[i] {
                places.push(i);
                hands.push(hand);
                homes.push(home);
            } else {
                put(i, home);
            }
        }
        for (i, moves) in places.iter().zip(self.judge(s, &hands, homes)) {
            put(*i, moves);
        }
        let counts = [1, from.elapsed().as_nanos() as u64, hands.len() as u64, (rest * 1e9) as u64];
        let street = &self.counts.new[s.street().index()];
        street.iter().zip(counts).for_each(|(sum, x)| {
            sum.fetch_add(x, Ordering::Relaxed);
        });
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
        answers
    }

    /// Spots asked about with every hand; by street the new ones among them, the seconds they took, the
    /// hands judged in one and the share of what we may hold that wasn't; single hands asked about, and the
    /// seconds they took.
    pub fn report(&self) -> Vec<(String, f64)> {
        let get = |x: &AtomicU64| x.load(Ordering::Relaxed) as f64;
        let mut all = vec![("spots".to_string(), get(&self.counts.spots))];
        for (name, x) in ["preflop", "flop", "turn", "river"].iter().zip(&self.counts.new) {
            let [new, nanos, judged, rest] = x.each_ref().map(get);
            all.push((format!("{name}_new"), new));
            all.push((format!("{name}_seconds"), nanos / 1e9));
            all.push((format!("{name}_judged"), judged / new.max(1.0)));
            all.push((format!("{name}_seldom"), rest / 1e9 / new.max(1.0)));
        }
        all.push(("hands".into(), get(&self.counts.hands)));
        all.push(("hands_seconds".into(), get(&self.counts.hand_nanos) / 1e9));
        all
    }
}

impl Strategy for Readable {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        let from = Instant::now();
        let s = seen(public);
        let (spot, hand) = (spot(&s), Starts::get().at(hole));
        let known = self.kept(public.board().is_empty(), spot).filter(|x| x.judged[hand]);
        let mut moves: Vec<(Action, f64)> = match known {
            Some(answers) => answers.moves.iter().map(|x| (x.0, x.1[hand])).filter(|x| x.1 > 0.0).collect(),
            None => {
                let homes = self.homes(&s, self.takes_second(&s), spot, hole, &mut ActionProbs::new());
                let mut moves: Vec<(Action, f64)> = vec![];
                // The same move for two of the file's: once, with both chances.
                for (action, chance) in self.judge(&s, &[hole], vec![homes]).remove(0) {
                    match moves.iter_mut().find(|x| x.0 == action) {
                        Some(x) => x.1 += chance,
                        None => moves.push((action, chance)),
                    }
                }
                moves
            }
        };
        // Always in the same order, so that the same dice pick the same move whatever was kept.
        moves.sort_by_key(|x| match x.0 {
            Action::Fold => (0, 0),
            Action::Check | Action::Call => (1, 0),
            Action::RaiseTo(to) => (2, to),
        });
        moves.into_iter().for_each(|x| out.push(x.0, x.1));
        self.counts.hands.fetch_add(1, Ordering::Relaxed);
        self.counts.hand_nanos.fetch_add(from.elapsed().as_nanos() as u64, Ordering::Relaxed);
    }

    fn action_prob_for_range(&self, public: &PublicState<'_>, action: Action, hands: &[[Card; 2]], out: &mut [f64]) {
        if let Some(few) = &self.few {
            let answers = self.few(few, &seen(public), hands);
            out.iter_mut().zip(&*answers).for_each(|(slot, moves)| *slot = moves.iter().filter(|x| x.0 == action).map(|x| x.1).sum());
            return;
        }
        let answers = self.all(&seen(public));
        let chances = answers.of(action);
        for (hand, slot) in hands.iter().zip(out) {
            *slot = chances.map_or(0.0, |x| x[Starts::get().at(*hand)]);
        }
    }
}
