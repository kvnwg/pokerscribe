//! The one bot with both: the council ([`council::agent`]) with a searcher under it (`docs/research/runs/one_bot/README.md`).
//!
//! **Who plays.** The council is asked at every decision. Where it changes the file's chances, its move stands. Where it would play as the
//! file, the searcher plays, or the file itself where nothing is searched. The two stand on one and the same file.
//!
//! - A searcher that changes nothing leaves the council, move for move: the same dice pick the same moves (`tests/both.rs`).
//! - A council that changes nothing leaves the searcher, move for move.
//! - Its notes are the council's own. The council sits behind the chair ([`Adviser`]), sees every hand to its end and is asked at every decision,
//!   heard or not. What the searcher does is one more thing that happens at the table, as the file's own dice are.
//! - Without notes the council's gate is shut and it says what the file says. So for whoever reads it as a strategy that knows nobody
//!   ([`Read`]), it is the searcher.
//!
//! By name: `both:COUNCIL|SEARCHER`, COUNCIL a whole `council:` name with `salt=N` and SEARCHER any name that says its chances (`over:...`).

use std::sync::Arc;

use arena::{Agent, Player, View};
use council::agent::{Adviser, Council};
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card};

use crate::agents::{visible_state, Shared};

pub const PREFIX: &str = "both:";

/// The two names in what follows [`PREFIX`].
pub fn split(rest: &str) -> Result<(&str, &str), String> {
    let (council, searcher) = rest.split_once('|').ok_or("both:COUNCIL|SEARCHER, two whole names")?;
    // The file and how it is read must be the same: elsewhere "the council plays as the file" would not mean the searcher's file.
    if let (Some(a), Some((_, b))) = (council.strip_prefix(council::agent::PREFIX), searcher.split_once("@blueprint:")) {
        let a = council::agent::Named::parse(a)?;
        let b = council::agent::Named::parse(b)?;
        if (a.file, a.tables, &a.read) != (b.file, b.tables, &b.read) {
            return Err(format!("the council stands on {} and the searcher on {}: one file, tables and reading for both", a.file.display(), b.file.display()));
        }
    }
    Ok((council, searcher))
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
    /// The council changed the file's answer.
    Council,
    /// The searcher was asked. It may have given the file's answer: not every spot is searched.
    Searcher,
}

/// The bot, shared by every seat and thread that plays it.
pub struct Both {
    council: Arc<Council>,
    searcher: Shared,
}

impl Both {
    /// The council must be a fixed one (`salt=N`): only that says its chances for any hand.
    pub fn new(council: Arc<Council>, searcher: Shared) -> Result<Both, String> {
        if !council.is_fixed() {
            return Err("the council must be a fixed one: give it salt=N".into());
        }
        Ok(Both { council, searcher })
    }

    pub fn council(&self) -> &Arc<Council> {
        &self.council
    }

    pub fn searcher(&self) -> &Shared {
        &self.searcher
    }

    fn file(&self, public: &PublicState<'_>, hand: [Card; 2]) -> Chances {
        let mut probs = ActionProbs::new();
        self.council.file().chances(public, hand, &mut probs);
        probs.as_slice().to_vec()
    }

    /// The searcher's chances for each hand. It solves once, and answers for the range move by move, as the attackers ask it.
    fn searched(&self, public: &PublicState<'_>, hands: &[[Card; 2]]) -> Vec<Chances> {
        in_rows(&*self.searcher, public, hands)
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
    /// The last decision, and whose it was.
    said: Chances,
    from: From,
}

impl Seated {
    pub fn new(both: Arc<Both>) -> Seated {
        let adviser = Adviser::new(Arc::clone(&both.council));
        Seated { both, adviser, said: vec![], from: From::Searcher }
    }

    pub fn begin_session(&mut self, session: u64) {
        self.adviser.begin_session(session);
    }

    pub fn begin_hand(&mut self, view: &View<'_>) {
        self.adviser.begin_hand(view);
    }

    pub fn end_hand(&mut self, view: &View<'_>) {
        self.adviser.end_hand(view);
    }

    /// Its chances at `view`, and whose they are. To be asked at each of its decisions, as [`Adviser::chances`].
    pub fn chances(&mut self, view: &View<'_>) -> (Chances, From) {
        let said = self.adviser.chances(view);
        let state = visible_state(view);
        let public = PublicState::new(&state);
        if !same(&said, &self.both.file(&public, view.hole())) {
            return (said, From::Council);
        }
        let mut probs = ActionProbs::new();
        self.both.searcher.action_probs(&public, view.hole(), &mut probs);
        (probs.as_slice().to_vec(), From::Searcher)
    }

    /// The same for each of these hands in place of the one it holds, by the notes as they are. Asking changes nothing.
    pub fn chances_of(&mut self, view: &View<'_>, hands: &[[Card; 2]]) -> Vec<Chances> {
        let mut out = self.adviser.chances_of(view, hands).expect("a fixed council");
        let state = visible_state(view);
        let public = PublicState::new(&state);
        let quiet: Vec<usize> = (0..hands.len()).filter(|&i| same(&out[i], &self.both.file(&public, hands[i]))).collect();
        if !quiet.is_empty() {
            let asked: Vec<[Card; 2]> = quiet.iter().map(|&i| hands[i]).collect();
            quiet.into_iter().zip(self.both.searched(&public, &asked)).for_each(|(i, x)| out[i] = x);
        }
        out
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

/// The bot as a strategy, for whoever reads its chances: it knows nobody then. The council is read as [`council::strategy::Readable`] reads it.
pub struct Read {
    both: Arc<Both>,
    council: council::strategy::Readable,
}

impl Read {
    pub fn new(both: Arc<Both>) -> Read {
        let council = council::strategy::Readable::new(Arc::clone(&both.council), None);
        Read { both, council }
    }
}

impl Strategy for Read {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        self.council.action_probs(public, hole, out);
        if same(out.as_slice(), &self.both.file(public, hole)) {
            out.clear();
            self.both.searcher.action_probs(public, hole, out);
        }
    }

    fn action_prob_for_range(&self, public: &PublicState<'_>, action: Action, hands: &[[Card; 2]], out: &mut [f64]) {
        let said = in_rows(&self.council, public, hands);
        let quiet: Vec<usize> = (0..hands.len()).filter(|&i| same(&said[i], &self.both.file(public, hands[i]))).collect();
        for (slot, row) in out.iter_mut().zip(&said) {
            *slot = row.iter().filter(|x| x.0 == action).map(|x| x.1).sum();
        }
        if !quiet.is_empty() {
            let asked: Vec<[Card; 2]> = quiet.iter().map(|&i| hands[i]).collect();
            let mut p = vec![0.0; asked.len()];
            self.both.searcher.action_prob_for_range(public, action, &asked, &mut p);
            quiet.into_iter().zip(p).for_each(|(i, x)| out[i] = x);
        }
    }
}
