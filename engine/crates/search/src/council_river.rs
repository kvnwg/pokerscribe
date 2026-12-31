//! Search on the river that takes the other player's hands from the council's models of weaker players, not from our own file with a blind share
//! (`docs/research/runs/council_river/README.md`).
//!
//! **Off unless named.** Only `both:hands=...` asks for it ([`crate::both`], `docs/research/runs/council_guess/README.md`), and no bot of ours has that word. It is
//! there to be measured: on rivers of two (`exam/examples/council_river.rs`), and as a bot on every street that is searched ([`Word`]).
//!
//! At a decision on the river of two players:
//!
//! 1. The council says whether it is open: the player is surely unlike us, and the account covers the hand's price.
//! 2. It is shut: today's search plays, its hands read by our file with a blind share.
//! 3. It is open: the council's own move stands wherever it differs from the file's. Elsewhere search plays, and starts from the hands that the council's
//!    models give the player ([`Mix`]).

use std::collections::HashMap;
use std::sync::{Arc, Mutex};

use council::agent::{Council, Known};
use council::cards::Starts;
use council::fixed::{turned, Asked, Clock, Followed};
use council::seated::seen;
use council::strategy::Frozen;
use lbr::{combo_index, ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, State, Street};

use crate::cards::{blocked, card_mask, combo_cards, NUM_COMBOS};
use crate::over::{Helper, Over};
use crate::quality::rest::Moves;
use crate::real::{config, rebuild};
use crate::table::TableRanges;

/// What the council does at one decision, hand by hand.
pub struct Answer {
    /// Whether it may leave the file here.
    pub open: bool,
    /// Its moves, each with its chance for every hand.
    pub moves: Vec<(Action, Vec<f64>)>,
    /// The hands with which it plays exactly as the file.
    pub quiet: Vec<bool>,
}

/// What each kind of model makes of a player's hand so far.
pub struct Reading {
    /// By kind: how likely it was to act as the player did in this hand.
    pub likely: Vec<f64>,
    /// By kind: the chance of each of the council's 1,326 hands to do so.
    pub hands: Vec<Vec<f64>>,
    /// By kind: the logarithm of how much better than our file it foretold the player before this hand.
    pub odds: Vec<f64>,
}

/// The council in its chair for one hand, with the notes it had when the hand began. It is asked once for each decision, always with the same hands.
pub struct Chair<'a> {
    council: &'a Council,
    known: Known<'a>,
    file: &'a (dyn Strategy + Send + Sync),
    answers: Mutex<HashMap<Vec<Action>, Arc<Answer>>>,
}

impl<'a> Chair<'a> {
    /// `known`: the notes by chair from the button, as [`Council::answer`] wants them.
    pub fn new(council: &'a Council, known: Known<'a>, file: &'a (dyn Strategy + Send + Sync)) -> Chair<'a> {
        Chair { council, known, file, answers: Mutex::default() }
    }

    /// What the council does at `public` with each of `hands` that has a weight.
    pub fn answer(&self, public: &PublicState<'_>, hands: &[[Card; 2]], weights: &[f64]) -> Arc<Answer> {
        let key: Vec<Action> = public.history().iter().map(|m| m.action).collect();
        if let Some(answer) = self.answers.lock().unwrap().get(&key) {
            return Arc::clone(answer);
        }
        let s = turned(&rebuild(&config(public), public.history(), public.board()));
        let mut followed = Followed::default();
        self.council.follow(&mut followed, &s, &self.known);
        let (mut asked, mut chances) = (vec![], vec![]);
        for (h, &hand) in hands.iter().enumerate().filter(|x| weights[x.0] > 0.0) {
            let mut probs = ActionProbs::new();
            self.file.action_probs(public, hand, &mut probs);
            let mine: Vec<(Action, f64)> = probs.as_slice().iter().copied().filter(|x| x.1 > 0.0).collect();
            asked.push(Asked { hand, homes: mine.iter().map(|x| x.0).collect() });
            chances.push((h, mine));
        }
        let answers = self.council.answer(&s, &asked, &mut followed, &self.known, &Clock::default());
        let mut answer = Answer { open: followed.open.contains(&true), moves: vec![], quiet: vec![true; hands.len()] };
        for ((h, mine), answers) in chances.into_iter().zip(answers) {
            for ((home, p), action) in mine.into_iter().zip(answers) {
                answer.quiet[h] &= home == action;
                row(&mut answer.moves, action, hands.len())[h] += p;
            }
        }
        let answer = Arc::new(answer);
        self.answers.lock().unwrap().insert(key, Arc::clone(&answer));
        answer
    }

    /// How many decisions it was asked for, and at how many of them it was open.
    pub fn asked(&self) -> [usize; 2] {
        let answers = self.answers.lock().unwrap();
        [answers.len(), answers.values().filter(|x| x.open).count()]
    }

    /// What its models say that the player in `seat` holds at `state`, as seen from the seat `me`.
    pub fn reads(&self, state: &State, me: usize, seat: usize) -> Reading {
        reads(self.council, &self.known, state, me, seat)
    }
}

/// What the models of `council` say that the player in `seat` holds at `state`, as seen from the seat `me`. `known`: the notes by chair from the button.
fn reads(council: &Council, known: &Known<'_>, state: &State, me: usize, seat: usize) -> Reading {
    let (n, button) = (state.num_players(), state.button());
    let chair = |seat: usize| (seat + n - button) % n;
    let kinds = council.hands_at(&turned(state), chair(me), chair(seat), known);
    let odds = |kind: usize| known[chair(seat)].map_or(0.0, |notes| notes.odds(kind).clamp(1e-300, 1e300).ln());
    let odds = (0..kinds.len()).map(odds).collect();
    let (likely, hands) = kinds.into_iter().unzip();
    Reading { likely, hands, odds }
}

/// The council's word for a searcher ([`Helper`]), for one hand of poker: what the others hold, by its models and the notes it had when the hand began. It
/// counts at the decisions at which the council is open. By name `both:hands=...` ([`crate::both`]).
pub struct Word {
    council: Arc<Council>,
    notes: Frozen,
    mix: Mix,
    /// It is silent before the last card.
    river_only: bool,
    /// It never says a hand, only whether the council is open.
    silent: bool,
    /// By the moves so far: whether the council is open.
    open: Mutex<HashMap<Vec<Action>, bool>>,
}

impl Word {
    pub fn new(council: Arc<Council>, notes: Frozen, mix: Mix) -> Word {
        Word { council, notes, mix, river_only: false, silent: false, open: Mutex::default() }
    }

    /// The same word, by what a name says of it.
    pub fn told(council: Arc<Council>, notes: Frozen, telling: Telling) -> Word {
        Word { river_only: telling.river_only, ..Word::new(council, notes, telling.mix) }
    }

    /// Nothing about the others' hands, only whether the council is open.
    pub fn silent(council: Arc<Council>, notes: Frozen) -> Word {
        Word { silent: true, ..Word::new(council, notes, Mix { posterior: false, blind: 0.0 }) }
    }
}

impl Helper for Word {
    fn knows(&self, at: &PublicState<'_>) -> bool {
        !self.silent && (!self.river_only || at.street() == Street::River) && self.sure(at)
    }

    fn sure(&self, at: &PublicState<'_>) -> bool {
        let key: Vec<Action> = at.history().iter().map(|m| m.action).collect();
        if let Some(&open) = self.open.lock().unwrap().get(&key) {
            return open;
        }
        let s = turned(&seen(at));
        let open = self.council.opens(&s, &self.notes.known(s.num_players(), s.current_player().expect("our turn")));
        self.open.lock().unwrap().insert(key, open);
        open
    }

    fn hands(&self, start: &State, me: usize, seat: usize) -> Vec<f64> {
        let (n, board) = (start.num_players(), card_mask(start.board()));
        let known = self.notes.known(n, (me + n - start.button()) % n);
        let combos: Vec<usize> = (0..NUM_COMBOS).filter(|&c| !blocked(c, board)).collect();
        let hands: Vec<[Card; 2]> = combos.iter().map(|&c| combo_cards(c)).collect();
        let weights = self.mix.weights(&reads(&self.council, &known, start, me, seat), &hands);
        let mut all = vec![0.0; NUM_COMBOS];
        combos.into_iter().zip(weights).for_each(|(c, w)| all[c] = w);
        all
    }
}

/// The chances of `action` in a list of moves, a new row of zeros if it isn't there yet.
fn row(moves: &mut Vec<(Action, Vec<f64>)>, action: Action, hands: usize) -> &mut Vec<f64> {
    let at = moves.iter().position(|m| m.0 == action).unwrap_or_else(|| {
        moves.push((action, vec![0.0; hands]));
        moves.len() - 1
    });
    &mut moves[at].1
}

/// How a council tells a searcher what the others hold, and when: what stands behind `hands=` in a name ([`crate::both`]).
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Telling {
    pub mix: Mix,
    /// On the last card only. Otherwise on every street that is searched.
    pub river_only: bool,
}

impl From<Mix> for Telling {
    fn from(mix: Mix) -> Telling {
        Telling { mix, river_only: false }
    }
}

impl Telling {
    /// A [`Mix`], and perhaps `@river`: `posterior@river`.
    pub fn parse(word: &str) -> Result<Telling, String> {
        match word.split_once('@') {
            None => Ok(Mix::parse(word)?.into()),
            Some((mix, "river")) => Ok(Telling { mix: Mix::parse(mix)?, river_only: true }),
            Some(_) => Err(format!("{word}: only @river may stand behind it")),
        }
    }
}

/// How the hands that the kinds of models give are put together.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Mix {
    /// Each kind counts by how well it foretold the player, before this hand and in it. Otherwise all count the same.
    pub posterior: bool,
    /// The share of hands that may be anything, as [`crate::solve::Settings::blind`].
    pub blind: f64,
}

impl Mix {
    /// `equal` or `posterior`, and perhaps a blind share: `equal+0.2`.
    pub fn parse(word: &str) -> Result<Mix, String> {
        let (how, blind) = word.split_once('+').unwrap_or((word, "0"));
        let posterior = match how {
            "equal" => false,
            "posterior" => true,
            _ => return Err(format!("{word}: equal or posterior, and perhaps +SHARE")),
        };
        match blind.parse::<f64>() {
            Ok(blind) if (0.0..1.0).contains(&blind) => Ok(Mix { posterior, blind }),
            _ => Err(format!("{word}: a blind share from 0 to 1")),
        }
    }

    /// One chance for each of `hands`, which must be all that the board leaves. Their sum is 1.
    pub fn weights(self, reading: &Reading, hands: &[[Card; 2]]) -> Vec<f64> {
        let starts = Starts::get();
        let places: Vec<usize> = hands.iter().map(|&h| starts.at(h)).collect();
        let best = reading.odds.iter().copied().fold(f64::MIN, f64::max);
        let mut sum = vec![0.0; hands.len()];
        for (kind, weights) in reading.hands.iter().enumerate() {
            let all: f64 = places.iter().map(|&p| weights[p]).sum();
            let counts = if self.posterior { reading.likely[kind] * (reading.odds[kind] - best).exp() } else { 1.0 };
            if all > 0.0 {
                sum.iter_mut().zip(&places).for_each(|(s, &p)| *s += counts * weights[p] / all);
            }
        }
        let (all, even) = (sum.iter().sum::<f64>(), 1.0 / hands.len() as f64);
        // No kind would ever have come here: then it may be anything.
        sum.iter().map(|x| if all > 0.0 { (1.0 - self.blind) * x / all + self.blind * even } else { even }).collect()
    }
}

/// `over` for one river, with the hands of the two players at its start given: `mine` and `theirs`, by `hands`.
pub fn told<S: Strategy + Send + Sync + ?Sized>(over: &Over<S>, players: usize, hands: &[[Card; 2]], seats: [(usize, &[f64]); 2]) -> Over<S> {
    let mut all = TableRanges::uniform(players);
    for (seat, weights) in seats {
        let row = all.seat_mut(seat);
        row.fill(0.0);
        hands.iter().zip(weights).for_each(|(h, &w)| row[combo_index(h[0], h[1])] = w);
    }
    over.beside(Some(Arc::new(all)))
}

/// One way to play the seat: `open` where the council is open, `shut` where it isn't.
pub struct Way<'a> {
    pub chair: &'a Chair<'a>,
    /// Whether the council's own move goes before `open` with every hand it would play otherwise than the file.
    pub council: bool,
    pub open: &'a dyn Moves,
    pub shut: &'a dyn Moves,
}

impl Moves for Way<'_> {
    fn moves(&self, public: &PublicState<'_>, hands: &[[Card; 2]], weights: &[f64]) -> Vec<(Action, Vec<f64>)> {
        let answer = self.chair.answer(public, hands, weights);
        if !answer.open {
            return self.shut.moves(public, hands, weights);
        }
        if !self.council {
            return self.open.moves(public, hands, weights);
        }
        // Whoever plays below the council is asked only with the hands left to it.
        let left: Vec<f64> = weights.iter().zip(&answer.quiet).map(|(&w, &quiet)| if quiet { w } else { 0.0 }).collect();
        let mut out = if left.iter().any(|&w| w > 0.0) { self.open.moves(public, hands, &left) } else { vec![] };
        for (_, p) in &mut out {
            p.iter_mut().zip(&left).filter(|x| *x.1 <= 0.0).for_each(|x| *x.0 = 0.0);
        }
        for (action, p) in &answer.moves {
            let row = row(&mut out, *action, hands.len());
            row.iter_mut().zip(p).zip(&answer.quiet).filter(|x| !x.1).for_each(|((r, p), _)| *r += p);
        }
        out.retain(|m| m.1.iter().any(|&p| p > 0.0));
        out
    }
}
