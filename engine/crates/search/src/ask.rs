//! The one-blind question (`docs/research/runs/council/alone/one_blind/README.md`): where the whole bot would check after the flop, it bets one big blind
//! instead, against a player who folds to that too often.
//!
//! **Why.** A bot that plays from a book has no answer to a bet that small. It takes it for the smallest bet in the book, a third of the pot, and folds to it as
//! often as to that: three times in ten. One blind into a pot of ten needs one fold in eleven. Our own file had the same hole and has it no more: it reads such a bet
//! as a check (`tiny-first`, [`blueprint::ReadRules`]). Whoever does that never folds to it before he has checked himself, so one single fold there says nearly all.
//!
//! **When it asks.** On the turn and the river, against one player, in a pot of at least [`Words::from`] blinds, where nobody has bet and the bot would check. How likely
//! each player is to play from a book is told from his answers (fold, call, raise) to our questions so far, and to a part from the others' answers: people who sit at
//! one table are often the same program ([`Belief`]). It asks where the pots he then gives up are worth more than what the question costs against one who is mended.
//!
//! **When it stops.** When his answers say that he is mended, when what the questions have cost has eaten his purse, and for good when he raises them too often: so
//! somebody who folds three times on purpose and raises from then on gets a few blinds and no more.
//!
//! **What stays as it was.** Without the word nothing is touched. With it, the bot underneath decides everything first, by its own dice, and only its checks
//! turn into questions. It plays on as if it had checked, because its file reads one blind as a check. So does an attacker who knows it: whether it asks doesn't hang on our
//! cards, only on what everybody has seen ([`Laid`]).
//!
//! **With a searcher underneath** its name should say `tiny=check` ([`crate::over`]). Without it the searcher doesn't know its own bet: it leaves the rest of the street
//! to the file, and takes its hands on the next one for those before the bet.
//!
//! It is not strength: a player who thinks for himself has no such hole. What it wins from players with a book belongs on a line of its own.
//!
//! By name: `ask:WORDS:NAME`, NAME a `both:`, a `council:` with `salt=N` or any strategy, WORDS `on` or some of [`Words::parse`]'s joined by `&`.

use std::sync::Arc;

use arena::{Agent, Player, View};
use council::agent::Adviser;
use council::seated::{seen, AsSeated};
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, State, Street, MAX_PLAYERS};

use crate::agents::{visible_state, Shared};

pub const PREFIX: &str = "ask:";

/// What a player does when he is asked, by where he stands: before he has acted on this street, or after he has checked. `fold`, `call`, `raise` for one who plays from
/// a book and for one who is mended, counted at tables of our own files (`exam/examples/asks.rs`). Two in a hundred folds are left to the mended one who has none.
const ANSWERS: [[[f64; 3]; 2]; 2] = [[[0.30, 0.52, 0.18], [0.02, 0.55, 0.43]], [[0.36, 0.51, 0.13], [0.08, 0.80, 0.12]]];
/// What a question costs in blinds against a mended player who hasn't acted on the street: next to nothing, in any pot, because he answers as he would answer our check.
const FRESH: f64 = 0.15;
/// What it costs against one who has checked to us, as a share of the pot, on the turn and on the river. There a check of ours would have ended the street, and he may
/// raise instead.
const CHECKED: [f64; 2] = [0.02, 0.06];
/// What a fold is worth to us there, as a share of the pot: the part of it that we wouldn't have won by a check.
const WORTH: [f64; 2] = [0.3, 0.4];

/// Where the question is put.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Place {
    Both,
    /// Only to somebody who hasn't acted on this street.
    Fresh,
    /// Only to somebody who has checked to us.
    Checked,
}

/// How it asks.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Words {
    /// How likely a stranger is to play from a book.
    pub prior: f64,
    /// How likely it is that all at a table are of one kind.
    pub alike: f64,
    /// What it is worth to find somebody out, in blinds, beside the pot at hand. Only a question to somebody who hasn't acted may be put for that alone: his answer says
    /// the most there, and it costs the least.
    pub look: f64,
    /// The least pot, in blinds. Under about seven, one blind isn't tiny any more: a file reads it as a real bet, and so do people.
    pub from: f64,
    /// What the questions to one player may cost in an evening, in blinds, before he has given up a pot.
    pub purse: f64,
    /// How far his answers can move us, as a logarithm: so whoever has folded often is still found out when he stops.
    pub top: f64,
    /// So many raises, less a half for every other answer since, and he is never asked again.
    pub raises: f64,
    pub streets: [bool; 2],
    pub place: Place,
    /// It asks everybody all the time. For measurements only.
    pub always: bool,
}

impl Default for Words {
    fn default() -> Words {
        Words { prior: 0.2, alike: 0.9, look: 2.0, from: 7.0, purse: 4.0, top: 3.0, raises: 3.0, streets: [true; 2], place: Place::Both, always: false }
    }
}

impl Words {
    /// `on`, or some of these joined by `&`: `prior=`, `alike=`, `look=`, `from=`, `purse=`, `top=`, `raises=` with a number, `streets=turn|river`,
    /// `place=fresh|checked` and `always`.
    pub fn parse(text: &str) -> Result<Words, String> {
        let mut out = Words::default();
        if text == "on" {
            return Ok(out);
        }
        for word in text.split('&') {
            let (key, value) = word.split_once('=').unwrap_or((word, ""));
            let number = || value.parse::<f64>().ok().filter(|x| x.is_finite() && *x >= 0.0).ok_or(format!("ask:{word}: a number from 0 up"));
            let share = || number().and_then(|x| if x < 1.0 { Ok(x) } else { Err(format!("ask:{word}: under 1")) });
            match (key, value) {
                ("prior", _) => out.prior = share()?,
                ("alike", _) => out.alike = share()?,
                ("look", _) => out.look = number()?,
                ("from", _) => out.from = number()?,
                ("purse", _) => out.purse = number()?,
                ("top", _) => out.top = number()?,
                ("raises", _) => out.raises = number()?,
                ("streets", "turn") => out.streets = [true, false],
                ("streets", "river") => out.streets = [false, true],
                ("place", "fresh") => out.place = Place::Fresh,
                ("place", "checked") => out.place = Place::Checked,
                ("always", "") => out.always = true,
                _ => return Err(format!("ask:{word}: on, or prior=, alike=, look=, from=, purse=, top=, raises=, streets=turn|river, place=fresh|checked, always")),
            }
        }
        Ok(out)
    }
}

/// What follows [`PREFIX`]: the words, and the bot that asks.
pub fn split(rest: &str) -> Result<(Words, &str), String> {
    let (words, name) = rest.split_once(':').ok_or("ask:WORDS:NAME")?;
    Ok((Words::parse(words)?, name))
}

/// Turn 0, river 1.
fn street(s: &State) -> Option<usize> {
    match s.street() {
        Street::Turn => Some(0),
        Street::River => Some(1),
        _ => None,
    }
}

/// A question that could be put at `s` by whoever is to act: to whom, on which street, whether he has acted on it already, and the pot in blinds.
#[derive(Clone, Copy, Debug, PartialEq)]
struct Spot {
    him: usize,
    street: usize,
    checked: bool,
    pot: f64,
}

/// `None` where no such question can be put, whoever he is.
fn spot(s: &State, from: f64) -> Option<Spot> {
    let (me, street, blind) = (s.current_player()?, street(s)?, s.big_blind());
    let mut others = (0..s.num_players()).filter(|&k| k != me && !s.is_folded(k));
    let him = others.next().filter(|_| others.next().is_none())?;
    let pot = s.pot() as f64 / blind as f64;
    // Both have more than the blind left: a bet that is all somebody has is another question.
    let small = s.legal_actions().raise.is_some_and(|r| r.min_to == blind && r.max_to > blind) && s.stacks()[him] > blind;
    let checked = s.history().iter().any(|m| m.street == s.street() && m.seat as usize == him);
    (s.max_bet() == 0 && small && pot >= from).then_some(Spot { him, street, checked, pot })
}

/// What he did when we asked.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum How {
    Fold = 0,
    Call = 1,
    Raise = 2,
}

/// One question of a hand and its answer.
#[derive(Clone, Copy, Debug, PartialEq)]
struct Asked {
    spot: Spot,
    how: How,
}

/// Every question that `me` has put in the hand that `s` shows, with its answer, if there was one.
fn asked(s: &State, me: usize, from: f64) -> Vec<Asked> {
    let mut at = State::new(&crate::real::config(&PublicState::new(s)), s.deal().clone()).expect("the same table");
    let mut out = vec![];
    let mut open: Option<Spot> = None;
    for m in s.history() {
        if let Some(spot) = open.take().filter(|q| q.him == m.seat as usize) {
            let how = match m.action {
                Action::Fold => How::Fold,
                Action::RaiseTo(_) => How::Raise,
                _ => How::Call,
            };
            out.push(Asked { spot, how });
        }
        if m.seat as usize == me && m.action == Action::RaiseTo(s.big_blind()) {
            open = spot(&at, from);
        }
        at.apply(m.action).expect("a legal move");
    }
    out
}

/// What is known of one player.
#[derive(Clone, Copy, Debug, Default, PartialEq)]
pub struct Note {
    /// How much likelier his answers are from somebody with a book than from one who is mended, as a logarithm.
    pub book: f64,
    /// Raises, less a half for every other answer, never under 0.
    pub raises: f64,
    /// He has raised too often, once.
    pub stopped: bool,
    /// What our questions have won from him less what they have cost, in blinds.
    pub won: f64,
    /// Folds, calls and raises.
    pub answers: [u32; 3],
}

impl Note {
    fn add(&mut self, words: &Words, x: &Asked) {
        let [book, mended] = ANSWERS[x.spot.checked as usize].map(|kind| kind[x.how as usize]);
        self.book = (self.book + (book / mended).ln()).clamp(-words.top, words.top);
        self.raises = if x.how == How::Raise { self.raises + 1.0 } else { (self.raises - 0.5).max(0.0) };
        self.stopped |= self.raises >= words.raises;
        self.won += if x.how == How::Fold { WORTH[x.spot.street] * x.spot.pot } else { -1.0 };
        self.answers[x.how as usize] += 1;
    }
}

/// How likely each player is to play from a book, by the answers of all of them.
///
/// Either all are of one kind (with the chance `alike`), or each is what he is by himself. Both are weighed by how well they say what happened.
pub fn belief(words: &Words, books: &[f64]) -> Vec<f64> {
    let p = words.prior;
    let odds: Vec<f64> = books.iter().map(|x| x.exp()).collect();
    let one_kind = words.alike * p * odds.iter().product::<f64>();
    let each: f64 = (1.0 - words.alike) * odds.iter().map(|x| p * x + 1.0 - p).product::<f64>();
    let all = one_kind + words.alike * (1.0 - p) + each;
    odds.iter().map(|x| (one_kind + each * p * x / (p * x + 1.0 - p)) / all).collect()
}

/// What it knows of everybody in the hand, by seat, as it was when the hand began: how likely he is to play from a book, and what is left of his purse. `None`:
/// nobody to ask.
#[derive(Clone, Copy, Debug, Default, PartialEq)]
pub struct Known([Option<(f64, f64)>; MAX_PLAYERS]);

impl Known {
    /// Whether the bot asks at `s`, where it is to act. It hangs on what everybody has seen and on the notes from earlier hands, never on our cards.
    fn asks(&self, words: &Words, s: &State) -> bool {
        let Some(q) = spot(s, words.from) else { return false };
        let place = match words.place {
            Place::Both => true,
            Place::Fresh => !q.checked,
            Place::Checked => q.checked,
        };
        if !words.streets[q.street] || !place {
            return false;
        }
        if words.always {
            return true;
        }
        let Some((book, left)) = self.0[q.him] else { return false };
        // The questions of this hand are paid from his purse too, and whoever has raised one isn't asked again in it.
        let here = asked(s, s.current_player().expect("our turn"), words.from);
        if left < here.len() as f64 + 1.0 || here.iter().any(|x| x.how == How::Raise) {
            return false;
        }
        let pot = ANSWERS[q.checked as usize][0][0] * WORTH[q.street] * q.pot;
        if q.checked { book * pot > CHECKED[q.street] * q.pot } else { book * (pot + words.look) > FRESH }
    }
}

/// The bot's move in the place of `action`.
fn instead(action: Action, blind: nlhe::Chips) -> Action {
    if action == Action::Check { Action::RaiseTo(blind) } else { action }
}

/// Moves with their chances, where the checks have become questions.
fn asking(chances: &[(Action, f64)], blind: nlhe::Chips) -> Vec<(Action, f64)> {
    let homes: Vec<Action> = chances.iter().map(|x| instead(x.0, blind)).collect();
    council::agent::added(homes, chances)
}

/// A bot that may ask, by what it is made of.
#[derive(Clone)]
pub enum Under {
    Both(Arc<crate::both::Both>),
    Council(Arc<council::agent::Council>),
    File(Shared),
}

enum Bot {
    Both(Box<crate::both::Seated>),
    Council(Box<Adviser>),
    File(Shared),
}

/// The bot in one chair for a session, with its notes.
pub struct Seated {
    words: Words,
    bot: Bot,
    /// By the player's number at the table.
    notes: Vec<(u32, Note)>,
    known: Known,
    said: Vec<(Action, f64)>,
}

impl Seated {
    pub fn new(words: Words, under: &Under) -> Seated {
        let bot = match under {
            Under::Both(both) => Bot::Both(Box::new(crate::both::Seated::new(Arc::clone(both)))),
            Under::Council(council) => Bot::Council(Box::new(Adviser::new(Arc::clone(council)))),
            Under::File(file) => Bot::File(Arc::clone(file)),
        };
        Seated { words, bot, notes: vec![], known: Known::default(), said: vec![] }
    }

    /// What it has noted of each player, by [`View::player_id`].
    pub fn notes(&self) -> &[(u32, Note)] {
        &self.notes
    }

    /// What it knows of the players in this hand. Where nobody has a number there is nobody to remember, and it asks nobody.
    fn know(&self, view: &View<'_>) -> Known {
        let of = |seat: usize| {
            let id = view.player_id(seat).filter(|_| seat != view.seat() && !view.is_empty_chair(seat))?;
            Some((seat, self.notes.iter().find(|x| x.0 == id).map_or(Note::default(), |x| x.1)))
        };
        let here: Vec<(usize, Note)> = (0..view.num_players()).filter_map(of).collect();
        let books = belief(&self.words, &here.iter().map(|x| x.1.book).collect::<Vec<_>>());
        let mut known = Known::default();
        for ((seat, note), book) in here.into_iter().zip(books) {
            known.0[seat] = Some((book, if note.stopped { 0.0 } else { self.words.purse + note.won }));
        }
        known
    }

    pub fn begin_session(&mut self, session: u64) {
        self.notes.clear();
        match &mut self.bot {
            Bot::Both(x) => x.begin_session(session),
            Bot::Council(x) => x.begin_session(session),
            Bot::File(_) => {}
        }
    }

    pub fn begin_hand(&mut self, view: &View<'_>) {
        self.known = self.know(view);
        match &mut self.bot {
            Bot::Both(x) => x.begin_hand(view),
            Bot::Council(x) => x.begin_hand(view),
            Bot::File(_) => {}
        }
    }

    pub fn end_hand(&mut self, view: &View<'_>) {
        for x in asked(&visible_state(view), view.seat(), self.words.from) {
            let Some(id) = view.player_id(x.spot.him) else { continue };
            let at = self.notes.iter().position(|n| n.0 == id).unwrap_or_else(|| {
                self.notes.push((id, Note::default()));
                self.notes.len() - 1
            });
            self.notes[at].1.add(&self.words, &x);
        }
        match &mut self.bot {
            Bot::Both(x) => x.end_hand(view),
            Bot::Council(x) => x.end_hand(view),
            Bot::File(_) => {}
        }
    }

    /// The bot's chances with its checks turned into questions, if this is the place for one.
    fn turned(&self, view: &View<'_>, chances: Vec<(Action, f64)>) -> Vec<(Action, f64)> {
        if self.known.asks(&self.words, &visible_state(view)) { asking(&chances, view.big_blind()) } else { chances }
    }

    /// Its chances at `view`. To be asked at each of its decisions, as [`Adviser::chances`].
    pub fn chances(&mut self, view: &View<'_>) -> Vec<(Action, f64)> {
        let chances = match &mut self.bot {
            Bot::Both(x) => x.chances(view).0,
            Bot::Council(x) => x.chances(view),
            Bot::File(file) => of_file(file, view),
        };
        self.turned(view, chances)
    }

    /// The same for a hand in which nobody shall think ([`crate::both::Seated::without_thinking`]).
    pub fn without_thinking(&mut self, view: &View<'_>) -> Vec<(Action, f64)> {
        let Bot::Both(x) = &mut self.bot else { return self.chances(view) };
        let chances = x.without_thinking(view);
        self.turned(view, chances)
    }

    /// The bot as a strategy in the hand that has just begun: what it knows is what it knows here. `None` for a council whose dice come from the deal.
    pub fn laid_open(&self, view: &View<'_>) -> Option<Laid> {
        let bot: Shared = match &self.bot {
            Bot::Both(x) => Arc::new(x.laid_open(view)),
            Bot::Council(x) if x.council().is_fixed() => Arc::new(AsSeated::new(Arc::clone(x.council()), Some(x.frozen(view)))),
            Bot::Council(_) => return None,
            Bot::File(file) => Arc::clone(file),
        };
        Some(Laid { words: self.words, known: self.known, bot })
    }
}

fn of_file(file: &Shared, view: &View<'_>) -> Vec<(Action, f64)> {
    let (state, mut probs) = (visible_state(view), ActionProbs::new());
    file.action_probs(&PublicState::new(&state), view.hole(), &mut probs);
    probs.as_slice().to_vec()
}

impl Player for Seated {
    fn begin_session(&mut self, session: u64) {
        Seated::begin_session(self, session)
    }

    fn begin_hand(&mut self, view: &View<'_>) {
        Seated::begin_hand(self, view)
    }

    /// The bot underneath draws its move as it does when it plays alone.
    fn act(&mut self, view: &View<'_>) -> Action {
        let (action, chances) = match &mut self.bot {
            Bot::Both(x) => {
                let action = x.act(view);
                (action, x.probabilities().map_or_else(Vec::new, |p| p.to_vec()))
            }
            Bot::Council(x) => {
                let action = x.act(view);
                (action, vec![(action, 1.0)])
            }
            Bot::File(file) => {
                let chances = of_file(file, view);
                let weights: Vec<f64> = chances.iter().map(|x| x.1.max(0.0)).collect();
                if weights.iter().sum::<f64>() <= 0.0 {
                    // As a strategy at the table: never legal, so the arena counts it and replaces it.
                    return Action::RaiseTo(0);
                }
                (chances[view.pick(&weights)].0, chances)
            }
        };
        let asks = self.known.asks(&self.words, &visible_state(view));
        self.said = if asks { asking(&chances, view.big_blind()) } else { chances };
        if asks { instead(action, view.big_blind()) } else { action }
    }

    fn end_hand(&mut self, view: &View<'_>) {
        Seated::end_hand(self, view)
    }

    /// The chances its move was drawn with. A council alone draws by its own dice, and says the move.
    fn probabilities(&self) -> Option<&[(Action, f64)]> {
        Some(&self.said)
    }
}

/// Seats the bot.
pub fn agent(name: &str, words: Words, under: Under) -> Agent {
    Agent::new(name, move || Box::new(Seated::new(words, &under)) as Box<dyn Player>)
}

/// The bot as a strategy, with what it knew when the hand began.
pub struct Laid {
    words: Words,
    known: Known,
    bot: Shared,
}

impl Laid {
    /// For somebody who sits down as a stranger: it knows nobody, as in the first hand of an evening. `bot`: the same of the bot underneath.
    pub fn to_strangers(words: Words, bot: Shared) -> Laid {
        let none = belief(&words, &[0.0; MAX_PLAYERS - 1])[0];
        Laid { words, known: Known([Some((none, words.purse)); MAX_PLAYERS]), bot }
    }

    fn asks(&self, public: &PublicState<'_>) -> bool {
        // Cheap things first: most decisions are none of these.
        let late = matches!(public.street(), Street::Turn | Street::River);
        late && !public.history().iter().any(|m| m.street == public.street() && matches!(m.action, Action::RaiseTo(_))) && self.known.asks(&self.words, &seen(public))
    }
}

impl Strategy for Laid {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        if !self.asks(public) {
            return self.bot.action_probs(public, hole, out);
        }
        let mut probs = ActionProbs::new();
        self.bot.action_probs(public, hole, &mut probs);
        asking(probs.as_slice(), public.big_blind()).into_iter().for_each(|x| out.push(x.0, x.1));
    }

    fn action_prob_for_range(&self, public: &PublicState<'_>, action: Action, hands: &[[Card; 2]], out: &mut [f64]) {
        if !self.asks(public) {
            return self.bot.action_prob_for_range(public, action, hands, out);
        }
        if action == Action::Check {
            return out.fill(0.0);
        }
        self.bot.action_prob_for_range(public, action, hands, out);
        if action == Action::RaiseTo(public.big_blind()) {
            let mut checks = vec![0.0; hands.len()];
            self.bot.action_prob_for_range(public, Action::Check, hands, &mut checks);
            out.iter_mut().zip(checks).for_each(|(a, b)| *a += b);
        }
    }
}
