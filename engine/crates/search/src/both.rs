//! The one bot with both: the council ([`council::agent`]) with a searcher under it (`docs/research/runs/one_bot/README.md`).
//!
//! **Who plays.** The council is asked at every decision. Where it changes the file's chances, its move stands. Where it would play as the
//! file, the searcher plays, or the file itself where nothing is searched. The two stand on one and the same file.
//!
//! - A searcher that changes nothing leaves the council, move for move: the same dice pick the same moves (`tests/both.rs`).
//! - A council that changes nothing leaves the searcher, move for move.
//! - Its notes are the council's own. The council sits behind the chair ([`Adviser`]), sees every hand to its end and is asked at every decision,
//!   heard or not. What the searcher does is one more thing that happens at the table, as the file's own dice are.
//! - With `pays=` a council without notes on somebody still in plays as the file. So for whoever reads it as a strategy that knows nobody
//!   ([`Read`]), it is the searcher, and the council isn't even asked. (Without `pays=` it can open within one hand, by what is done there.)
//!
//! By name: `both:COUNCIL|SEARCHER`, COUNCIL a whole `council:` name with `salt=N` and SEARCHER any name that says its chances (`over:...`).
//!
//! Both may stand on a shelf of books instead of one file, the same one ([`crate::shelf`]): `both:council:shelf:LIST?...|over:...@shelf:LIST`. The notes, the
//! accounts and the gate are one set over all hands. `hands=` goes with a shelf too: the searcher of the book that answers at a decision is told.
//!
//! **When the searcher rests** ([`Rests`]), one word before the two names, off unless named:
//!
//! - `both:rest=open:COUNCIL|SEARCHER`: the searcher is asked only where the council is shut. Where the council is open it has judged the moves against
//!   players it knows (everybody still in has paid, the hand counts and the gate lets it through), and its word stands also where that is the file's
//!   move. The searcher believes that the others play as the file does, and an open council says that they don't.
//! - `both:rest=late:COUNCIL|SEARCHER`: the same, but only on the turn and the river.
//!
//! Why: `docs/research/runs/one_bot/RESULTS.md`, "Where it comes from".
//!
//! **Whose hands the searcher thinks of** ([`crate::council_river::Word`]), another word before the two names, off unless named, and not beside `rest=`:
//!
//! - `both:hands=posterior:COUNCIL|SEARCHER`: at a decision where the council is open the searcher takes the other player's hands at the round's start from the
//!   council's models, by its notes as they were when the hand began, not from its own reading with a blind share. On every street it searches. Where
//!   the council is shut it is the searcher as ever. `equal` in place of `posterior`: every kind of model counts the same; `+0.2` behind either: with that blind
//!   share; `@river` behind it all (`posterior@river`): on the last card only. SEARCHER must be an `over:` name. (`docs/research/runs/council_guess/README.md`.)
//!
//! **Two gears** ([`crate::gears`]), off unless named, before `hands=` if that is there, and not beside `rest=`: `both:gear=unsure/MOST/HANDS/WORDS:COUNCIL|SEARCHER`.
//! SEARCHER must be an `over:` name here too.

use std::collections::HashMap;
use std::sync::Arc;

use arena::{Agent, Player, View};
use council::agent::{Adviser, Council};
use council::seated::AsSeated;
use council::strategy::Frozen;
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, Street};

use crate::agents::{visible_state, Shared};
use crate::council_river::{Telling, Word};
use crate::depth::Depths;
use crate::gears::{Gear, Geared, Gears};
use crate::lean::{Lean, Weigh};
use crate::over::{Helper, Over};

pub const PREFIX: &str = "both:";

/// Where the searcher isn't asked though the council would play as the file.
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq)]
pub enum Rests {
    /// Nowhere: it is asked wherever the council doesn't change the file's chances.
    #[default]
    Never,
    /// Where the council is open.
    Open,
    /// Where the council is open, on the turn and the river.
    Late,
}

impl Rests {
    /// Whether an open council's word stands on `street` whatever it is.
    fn on(self, street: Street) -> bool {
        match self {
            Rests::Never => false,
            Rests::Open => true,
            Rests::Late => matches!(street, Street::Turn | Street::River),
        }
    }
}

/// What stands before the two names.
#[derive(Clone, Copy, Debug, Default, PartialEq)]
pub struct Words<'a> {
    /// `rest=`.
    pub rests: Rests,
    /// `hands=`: how the kinds of models are put together, and on which streets the searcher hears it.
    pub hands: Option<Telling>,
    /// `gear=`: when the thinking is in its high gear, and what is other there.
    pub gear: Option<Gear<'a>>,
}

/// What follows [`PREFIX`]: the words before the two names, and those.
pub fn split(rest: &str) -> Result<(Words<'_>, &str, &str), String> {
    let (gear, rest) = match rest.strip_prefix("gear=") {
        Some(x) => x.split_once(':').ok_or("both:gear=SIGN/WORDS:COUNCIL|SEARCHER".to_string()).and_then(|(word, rest)| Ok((Some(Gear::parse(word)?), rest)))?,
        None => (None, rest),
    };
    if gear.is_some() && rest.starts_with("rest=") {
        return Err("both: gear= doesn't go with rest=".into());
    }
    let (words, rest) = if let Some(x) = rest.strip_prefix("rest=") {
        match x.split_once(':') {
            Some(("open", names)) => (Words { rests: Rests::Open, ..Words::default() }, names),
            Some(("late", names)) => (Words { rests: Rests::Late, ..Words::default() }, names),
            _ => return Err("both:rest=open:COUNCIL|SEARCHER or both:rest=late:COUNCIL|SEARCHER".into()),
        }
    } else if let Some(x) = rest.strip_prefix("hands=") {
        let (how, names) = x.split_once(':').ok_or("both:hands=posterior:COUNCIL|SEARCHER")?;
        (Words { hands: Some(Telling::parse(how)?), ..Words::default() }, names)
    } else {
        (Words::default(), rest)
    };
    let words = Words { gear, ..words };
    if rest.starts_with("gear=") {
        return Err("both: gear= stands once, before hands=".into());
    }
    if ["rest=", "hands="].iter().any(|word| rest.starts_with(word)) {
        return Err("both: takes one word, rest= or hands=, not two".into());
    }
    let (council, searcher) = rest.split_once('|').ok_or("both:COUNCIL|SEARCHER, two whole names")?;
    // The file, how it is read and its patch must be the same: elsewhere "the council plays as the file" would not mean the searcher's file.
    let base = searcher.split_once('@').map_or(searcher, |x| x.1);
    let (base, on) = match base.strip_prefix(crate::patch::PREFIX) {
        Some(rest) => rest.rsplit_once('|').map(|(file, patch)| (file, Some(patch))).ok_or("patched:FILE|PATCH")?,
        None => (base, None),
    };
    let shelf = council.strip_prefix(council::agent::PREFIX).and_then(|a| a.split('?').next()?.strip_prefix(crate::shelf::PREFIX));
    if shelf != searcher.split_once('@').and_then(|x| x.1.strip_prefix(crate::shelf::PREFIX)) {
        return Err("the council and the searcher stand on one and the same shelf, or neither on any".into());
    }
    if let (Some(a), Some(b)) = (council.strip_prefix(council::agent::PREFIX), base.strip_prefix("blueprint:")) {
        let (a, patch) = crate::agents::without_patch(a);
        let a = council::agent::Named::parse(&a)?;
        let b = council::agent::Named::parse(b)?;
        if (a.file, a.tables, &a.read) != (b.file, b.tables, &b.read) {
            return Err(format!("the council stands on {} and the searcher on {}: one file, tables and reading for both", a.file.display(), b.file.display()));
        }
        if patch != on {
            return Err(format!("the council has the patch {} and the searcher {}: one for both", patch.unwrap_or("none"), on.unwrap_or("none")));
        }
    }
    Ok((words, council, searcher))
}

/// Chances of moves, as they come: the same move may stand there twice.
type Chances = Vec<(Action, f64)>;

/// Whether two mixes of moves are the same but for roundings.
pub fn same(a: &[(Action, f64)], b: &[(Action, f64)]) -> bool {
    let all = |x: &[(Action, f64)]| x.iter().map(|y| y.1).sum::<f64>();
    let (all_a, all_b) = (all(a), all(b));
    let of = |x: &[(Action, f64)], action, all: f64| x.iter().filter(|y| y.0 == action).map(|y| y.1).sum::<f64>() / all;
    a.iter().chain(b).all(|x| (of(a, x.0, all_a) - of(b, x.0, all_b)).abs() < 1e-9)
}

/// Where a decision's chances came from.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum From {
    /// The council changed the file's answer, or it was open and the searcher rests there.
    Council,
    /// The searcher was asked. It may have given the file's answer: not every spot is searched.
    Searcher,
}

/// The bot, shared by every seat and thread that plays it.
pub struct Both {
    council: Arc<Council>,
    searcher: Shared,
    rests: Rests,
    /// The searcher again, on a shelf the one of each book, for whoever tells it the others' hands, and how the council does that ([`Both::telling`]).
    /// `None`: it only says whether it is open ([`Both::watched`]).
    told: Option<(Arc<Depths<Searcher>>, Option<Telling>)>,
    /// The high gear, if there is one.
    gears: Option<Gears>,
}

/// For each seat what its player's earlier hands of the session say about the files ([`Lean::likely`]), `None` for a stranger.
type Met = Vec<Option<Vec<f64>>>;

/// A searcher over any strategy.
pub type Searcher = Over<dyn Strategy + Send + Sync>;

impl Both {
    /// The council must be a fixed one (`salt=N`): only that says its chances for any hand.
    pub fn new(council: Arc<Council>, searcher: Shared) -> Result<Both, String> {
        if !council.is_fixed() {
            return Err("the council must be a fixed one: give it salt=N".into());
        }
        Ok(Both { council, searcher, rests: Rests::Never, told: None, gears: None })
    }

    /// The bot whose council tells `searcher` what the others hold wherever it is open, by `how`.
    pub fn telling(council: Arc<Council>, searcher: Arc<Searcher>, how: impl Into<Telling>) -> Result<Both, String> {
        // A list of one: it answers everywhere.
        let one = Arc::new(Depths::new(vec![(1, Arc::clone(&searcher))]));
        Ok(Both { told: Some((one, Some(how.into()))), ..Both::new(council, searcher)? })
    }

    /// The same on a shelf of books, which has a searcher for each ([`crate::shelf`]). Which one answers is the shelf's rule, and each hears the same word.
    pub fn telling_each(council: Arc<Council>, searchers: Depths<Searcher>, how: impl Into<Telling>) -> Result<Both, String> {
        let searchers = Arc::new(searchers);
        Ok(Both { told: Some((Arc::clone(&searchers), Some(how.into()))), ..Both::new(council, searchers)? })
    }

    /// The same where the council tells nothing about the hands, only whether it is open, for a second file that is asked while it isn't (`adviser-when=shut`, [`crate::adviser`]).
    pub fn watched(council: Arc<Council>, searchers: Depths<Searcher>) -> Result<Both, String> {
        let searchers = Arc::new(searchers);
        Ok(Both { told: Some((Arc::clone(&searchers), None)), ..Both::new(council, searchers)? })
    }

    /// The files that the searcher leans on by whom a player plays like (`lean-weigh=notes`, [`crate::lean`]), if it does: a chair keeps count of them ([`Seated`]).
    fn weighs(&self) -> Option<Arc<Lean>> {
        let lean = self.told.as_ref()?.0.first().lean()?;
        (lean.words().weigh == Weigh::Notes).then(|| Arc::clone(lean))
    }

    /// The searcher for a hand that begins with these notes: the one for all hands, or one that asks this council. `met`: for each seat what its player's earlier hands say
    /// ([`Over::having_met`]).
    fn for_a_hand(&self, notes: Option<Frozen>, met: Option<Arc<Met>>) -> Shared {
        let knowing = |over: Over<dyn Strategy + Send + Sync>| match &met {
            Some(met) => Arc::new(over).having_met(Arc::clone(met)),
            None => over,
        };
        let Some(notes) = notes else { return Arc::clone(&self.searcher) };
        let word = self.told.as_ref().map(|(searchers, how)| {
            let (council, notes) = (Arc::clone(&self.council), notes.clone());
            (searchers, Arc::new(match how { Some(how) => Word::told(council, notes, *how), None => Word::silent(council, notes) }) as Arc<dyn Helper>)
        });
        let usual: Shared = match &word {
            Some((searchers, word)) => Arc::new(searchers.each(|over| knowing(over.helped_by(Arc::clone(word))))),
            None => Arc::clone(&self.searcher),
        };
        let Some(Gears { high, sign }) = &self.gears else { return usual };
        let high: Shared = match &word {
            Some((_, word)) => Arc::new(high.each(|over| knowing(over.helped_by(Arc::clone(word))))),
            None => Arc::clone(high) as _,
        };
        Arc::new(Geared { usual, high, sign: *sign, notes })
    }

    /// The same, with a high gear ([`crate::gears`]).
    pub fn with_gears(self, gears: Option<Gears>) -> Result<Both, String> {
        if gears.is_some() && !self.council.counts_hands() {
            return Err("gear= needs a council whose notes count the hands: one with a word of a trial, such as counts=now".into());
        }
        Ok(Both { gears, ..self })
    }

    /// The same, with a searcher that rests there.
    pub fn resting(self, rests: Rests) -> Both {
        Both { rests, ..self }
    }

    pub fn council(&self) -> &Arc<Council> {
        &self.council
    }

    pub fn searcher(&self) -> &Shared {
        &self.searcher
    }

    /// The file's own chances, which both are held against.
    pub fn file(&self, public: &PublicState<'_>, hand: [Card; 2]) -> Chances {
        let mut probs = ActionProbs::new();
        self.council.file().chances(public, hand, &mut probs);
        probs.as_slice().to_vec()
    }
}

/// A strategy's chances for each of these hands: the moves found by asking about a few, then each move for all hands at once. A hand whose
/// chances don't add up to 1 over those moves is asked by itself.
pub fn in_rows(strategy: &(dyn Strategy + Send + Sync), public: &PublicState<'_>, hands: &[[Card; 2]]) -> Vec<Chances> {
    let mut probs = ActionProbs::new();
    let mut moves: Vec<Action> = vec![];
    for &hand in hands.iter().step_by((hands.len() / 8).max(1)) {
        probs.clear();
        strategy.action_probs(public, hand, &mut probs);
        probs.as_slice().iter().for_each(|x| if !moves.contains(&x.0) { moves.push(x.0) });
    }
    let mut out: Vec<Chances> = vec![vec![]; hands.len()];
    let mut column = vec![0.0; hands.len()];
    for &action in &moves {
        column.fill(0.0);
        strategy.action_prob_for_range(public, action, hands, &mut column);
        out.iter_mut().zip(&column).filter(|x| *x.1 > 0.0).for_each(|(row, &p)| row.push((action, p)));
    }
    for (row, &hand) in out.iter_mut().zip(hands) {
        if (row.iter().map(|x| x.1).sum::<f64>() - 1.0).abs() > 1e-6 {
            probs.clear();
            strategy.action_probs(public, hand, &mut probs);
            *row = probs.as_slice().to_vec();
        }
    }
    out
}

/// The bot in one chair for a session, with its notes.
pub struct Seated {
    both: Arc<Both>,
    adviser: Adviser,
    /// The searcher in this hand.
    searcher: Shared,
    /// Where the searcher leans by whom a player plays like: the files, and for each player whom it has met the sums of what they say.
    weighs: Option<Arc<Lean>>,
    met: HashMap<u32, Vec<f64>>,
    /// The last decision, and whose it was.
    said: Chances,
    from: From,
}

impl Seated {
    pub fn new(both: Arc<Both>) -> Seated {
        let adviser = Adviser::new(Arc::clone(&both.council));
        Seated { searcher: Arc::clone(&both.searcher), weighs: both.weighs(), met: HashMap::new(), both, adviser, said: vec![], from: From::Searcher }
    }

    pub fn begin_session(&mut self, session: u64) {
        self.adviser.begin_session(session);
        self.met.clear();
    }

    pub fn begin_hand(&mut self, view: &View<'_>) {
        self.adviser.begin_hand(view);
        if self.both.told.is_some() || self.both.gears.is_some() {
            let met = |seat: usize| view.player_id(seat).filter(|_| seat != view.seat()).and_then(|id| self.met.get(&id).cloned());
            let met: Option<Met> = self.weighs.as_ref().map(|_| (0..view.num_players()).map(met).collect());
            let met = met.filter(|m| m.iter().any(Option::is_some)).map(Arc::new);
            self.searcher = self.both.for_a_hand(Some(self.adviser.frozen(view)), met);
        }
    }

    pub fn end_hand(&mut self, view: &View<'_>) {
        self.adviser.end_hand(view);
        let Some(lean) = &self.weighs else { return };
        let state = visible_state(view);
        let public = PublicState::new(&state);
        for seat in (0..view.num_players()).filter(|&s| s != view.seat() && public.history().iter().any(|m| m.seat as usize == s)) {
            let Some(id) = view.player_id(seat) else { continue };
            let says = lean.likely(&public, seat);
            self.met.entry(id).or_insert_with(|| vec![0.0; says.len()]).iter_mut().zip(says).for_each(|(sum, x)| *sum += x);
        }
    }

    /// Its chances at `view`, and whose they are. To be asked at each of its decisions, as [`Adviser::chances`].
    pub fn chances(&mut self, view: &View<'_>) -> (Chances, From) {
        let said = self.adviser.chances(view);
        let state = visible_state(view);
        let public = PublicState::new(&state);
        let stands = self.both.rests.on(state.street()) && self.adviser.judged();
        if stands || !same(&said, &self.both.file(&public, view.hole())) {
            return (said, From::Council);
        }
        let mut probs = ActionProbs::new();
        self.searcher.action_probs(&public, view.hole(), &mut probs);
        (probs.as_slice().to_vec(), From::Searcher)
    }

    /// The council's chances alone, for a hand in which nobody shall think. In place of [`Seated::chances`].
    pub fn without_thinking(&mut self, view: &View<'_>) -> Chances {
        self.adviser.chances(view)
    }

    /// The bot as a strategy in the hand that has just begun, `view` its first look at it: what it knows is what it knows here, and the two share their solves.
    pub fn laid_open(&self, view: &View<'_>) -> Read {
        let council = Asked::Seated(Arc::new(AsSeated::new(Arc::clone(&self.both.council), Some(self.adviser.frozen(view)))));
        Read { both: Arc::clone(&self.both), searcher: Arc::clone(&self.searcher), council: Some(council) }
    }

    /// What it has met of this player, for each file that it leans on by whom he plays like: the sums of [`Lean::likely`].
    pub fn met(&self, id: u32) -> Option<&[f64]> {
        self.met.get(&id).map(Vec::as_slice)
    }

    /// The council behind the chair, with its notes.
    pub fn adviser(&self) -> &Adviser {
        &self.adviser
    }

    /// Whose the last decision was.
    pub fn from(&self) -> From {
        self.from
    }
}

impl Player for Seated {
    fn begin_session(&mut self, session: u64) {
        Seated::begin_session(self, session)
    }

    fn begin_hand(&mut self, view: &View<'_>) {
        Seated::begin_hand(self, view)
    }

    /// Each of the two draws its move as it does when it plays alone.
    fn act(&mut self, view: &View<'_>) -> Action {
        (self.said, self.from) = self.chances(view);
        match self.from {
            From::Council => self.adviser.act(view),
            From::Searcher => {
                let weights: Vec<f64> = self.said.iter().map(|x| x.1.max(0.0)).collect();
                if weights.iter().sum::<f64>() <= 0.0 {
                    // As a strategy at the table: never legal, so the arena counts it and replaces it.
                    return Action::RaiseTo(0);
                }
                self.said[view.pick(&weights)].0
            }
        }
    }

    fn end_hand(&mut self, view: &View<'_>) {
        Seated::end_hand(self, view)
    }

    /// The chances its move was drawn with.
    fn probabilities(&self) -> Option<&[(Action, f64)]> {
        Some(&self.said)
    }
}

/// Seats the bot.
pub fn agent(name: &str, both: Arc<Both>) -> Agent {
    Agent::new(name, move || Box::new(Seated::new(Arc::clone(&both))) as Box<dyn Player>)
}

/// The bot as a strategy, for whoever reads its chances for every hand.
pub struct Read {
    both: Arc<Both>,
    /// The searcher with the notes it is read with.
    searcher: Shared,
    /// `None` if it would never say anything but the file's moves.
    council: Option<Asked>,
}

/// Who says what the council does with every hand.
enum Asked {
    /// Exactly as it plays in its chair.
    Seated(Arc<AsSeated>),
    /// Any other reader. It can't say whether the council is open.
    Other(Shared),
}

impl Asked {
    fn chances(&self) -> &(dyn Strategy + Send + Sync) {
        match self {
            Asked::Seated(x) => &**x,
            Asked::Other(x) => &**x,
        }
    }
}

impl Read {
    /// For somebody who sits at the table as a stranger: it knows nobody.
    pub fn new(both: Arc<Both>) -> Read {
        if both.council.is_shut_to_strangers() {
            return Read { searcher: Arc::clone(&both.searcher), both, council: None };
        }
        Read::knowing(both, None)
    }

    /// With notes that stay as they are, or with none. The council is read as it plays in its chair ([`AsSeated`]), not by the short ways of
    /// [`council::strategy::Readable`]: that one leaves out hands which its own earlier moves would hardly have brought here, but some of the moves
    /// were the searcher's. And it asks the file about a table with other chairs, where a bet the file doesn't know is rounded in another way, so
    /// a silent council would look as if it spoke.
    pub fn knowing(both: Arc<Both>, notes: Option<Frozen>) -> Read {
        let searcher = both.for_a_hand(notes.clone(), None);
        let council = Asked::Seated(Arc::new(AsSeated::new(Arc::clone(&both.council), notes)));
        Read { both, searcher, council: Some(council) }
    }

    /// Where `council` says what its council does with every hand, by a reading of its own. Only to hold it against [`Read::knowing`].
    pub fn by(both: Arc<Both>, council: Shared) -> Read {
        assert!(both.rests == Rests::Never, "nobody but AsSeated says whether the council is open");
        Read { searcher: Arc::clone(&both.searcher), both, council: Some(Asked::Other(council)) }
    }

    /// Whether the council plays this hand at `public`: it isn't the searcher's.
    fn is_the_councils(&self, council: &Asked, public: &PublicState<'_>, hand: [Card; 2], probs: &mut ActionProbs) -> bool {
        if let Asked::Seated(x) = council {
            if self.both.rests.on(public.street()) && x.judges(public, hand) {
                return true;
            }
        }
        probs.clear();
        council.chances().action_probs(public, hand, probs);
        !same(probs.as_slice(), &self.both.file(public, hand))
    }
}

impl Strategy for Read {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        let Some(council) = &self.council else { return self.searcher.action_probs(public, hole, out) };
        if self.is_the_councils(council, public, hole, &mut ActionProbs::new()) {
            council.chances().action_probs(public, hole, out)
        } else {
            self.searcher.action_probs(public, hole, out)
        }
    }

    fn action_prob_for_range(&self, public: &PublicState<'_>, action: Action, hands: &[[Card; 2]], out: &mut [f64]) {
        // The council is asked about all of them at once here, so asking hand by hand afterwards costs next to nothing.
        let Some(council) = &self.council else { return self.searcher.action_prob_for_range(public, action, hands, out) };
        council.chances().action_prob_for_range(public, action, hands, out);
        let mut probs = ActionProbs::new();
        let quiet: Vec<usize> = (0..hands.len()).filter(|&i| !self.is_the_councils(council, public, hands[i], &mut probs)).collect();
        if !quiet.is_empty() {
            let asked: Vec<[Card; 2]> = quiet.iter().map(|&i| hands[i]).collect();
            let mut p = vec![0.0; asked.len()];
            self.searcher.action_prob_for_range(public, action, &asked, &mut p);
            quiet.into_iter().zip(p).for_each(|(i, x)| out[i] = x);
        }
    }
}
