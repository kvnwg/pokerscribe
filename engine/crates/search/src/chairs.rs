//! Our agents at tables with empty chairs: which of them need the chairs filled, and a strategy that gets them filled (`docs/research/runs/empty_chair/README.md`).
//!
//! A strategy file knows one table, of as many players as it was trained with. With fewer it was lost from the first card and checked or called with every hand, and
//! so was everything that stands on it. [`nlhe::Chairs`] turns such a hand into one of the file's own table, in which the empty chairs have folded first. That
//! happens once, on the outside: for a player at the table by [`arena::filled`], for whoever asks for chances by [`Filled`]. So the file, its patch, the council's
//! models and notes and the searcher all see one and the same hand. The searcher goes on counting the real cards, because it only ever looks at the hands still in.
//!
//! At a full table nothing is touched. Two players are another game, in which these files are as lost as ever ([`nlhe::Chairs`] says why).

use std::path::Path;

use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, Chairs, Sizes, State};

use crate::agents::Shared;
use crate::real::{config, rebuild};

/// The names that a strategy file of ours follows.
const FILES: [&str; 6] = ["blueprint:", "council:", "search6:", "search:", "think:", "route:"];
/// What the outside bot's file was made for.
const OUTSIDE: usize = 6;

/// How many chairs the table has that the files of the agent `name` were made for. `None`: it stands on no file and plays at any table. An error for a file whose
/// header can't be read, and for files that were made for different tables. The books of a shelf ([`crate::shelf`]) may be: a hand is then shown to it at the
/// smallest of their tables that seats everybody, and that is where the book for it comes from.
pub fn chairs_of(name: &str) -> Result<Option<Sizes>, String> {
    let mut chairs = None;
    for part in name.split(['|', '@', ';']) {
        let part = part.split(['?', '&']).next().unwrap_or("");
        let file = FILES.iter().filter_map(|p| part.rfind(p).map(|at| at + p.len())).max().map(|at| &part[at..]);
        let of_this: Sizes = match file {
            _ if part.contains(crate::shelf::PREFIX) => {
                let list = part.split_once(crate::shelf::PREFIX).expect("a shelf").1;
                Sizes::new(crate::shelf::read(list).map_err(|e| format!("{name}: {e}"))?.iter().map(|book| book.table.players))
            }
            Some(file) if file.starts_with(outside::plcp::reader::PREFIX) => OUTSIDE.into(),
            Some(file) => {
                let header = blueprint::StrategyFile::read_header(Path::new(file)).map_err(|e| format!("{name}: {file}: {e}"))?;
                (header.game.players as usize).into()
            }
            None if part.contains(outside::plcp::reader::PREFIX) => OUTSIDE.into(),
            None => continue,
        };
        if let Some(other) = chairs.filter(|other| *other != of_this) {
            return Err(format!("{name}: one of its files was made for a table of {other}, another for {of_this}"));
        }
        chairs = Some(of_this);
    }
    Ok(chairs)
}

/// A strategy that only knows tables of `chairs`, or of several such numbers, asked at any table.
pub struct Filled {
    strategy: Shared,
    chairs: Sizes,
    /// It has notes on the players of a full table, told by their places, and at another table the places would be other people's.
    places: bool,
}

impl Filled {
    /// `name`: what `strategy` was opened by.
    pub fn new(name: &str, strategy: Shared, chairs: impl Into<Sizes>) -> Filled {
        Filled { strategy, chairs: chairs.into(), places: name.contains("frozen=") }
    }

    fn laid(&self, public: &PublicState<'_>) -> Option<State> {
        let table = config(public);
        let at = Chairs::new(&table, self.chairs.chairs(table.num_players()))?;
        assert!(!self.places, "notes that stay as they are belong to a table of {}, and here are {}", self.chairs, public.num_players());
        Some(at.laid(&rebuild(&table, public.history(), public.board())))
    }
}

impl Strategy for Filled {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        match self.laid(public) {
            Some(laid) => self.strategy.action_probs(&PublicState::new(&laid), hole, out),
            None => self.strategy.action_probs(public, hole, out),
        }
    }

    fn action_prob_for_range(&self, public: &PublicState<'_>, action: Action, hands: &[[Card; 2]], out: &mut [f64]) {
        match self.laid(public) {
            Some(laid) => self.strategy.action_prob_for_range(&PublicState::new(&laid), action, hands, out),
            None => self.strategy.action_prob_for_range(public, action, hands, out),
        }
    }
}
