//! Check C: thin rows and all-ins, over the searcher's own decisions in hands it plays.

use abstract_game::Bucketer;
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, State};
use rayon::prelude::*;

use super::hands::{file_action, file_probs, play, tables, HERO};
use crate::cards::{combo_index, mix};
use crate::six::Search6;
use crate::table::{RoundRoot, Subgame};

/// Deals played at once at each table.
const BLOCK: u64 = 8;

/// A row with fewer regret updates than this is thin.
pub const THIN: u64 = 50;
/// The most of its rows that may be thin (PLAN.md, bar C).
pub const MOST_THIN: f64 = 0.10;

/// What was counted in one size of pot.
#[derive(Clone, Copy, Debug, Default, PartialEq)]
pub struct Pots {
    pub decisions: u64,
    /// The chance of going all in with a raise, added up: the searcher's, and the file's at the
    /// same decisions.
    pub all_in: f64,
    pub file_all_in: f64,
    /// The searcher's chances squared, added up.
    squares: f64,
}

impl Pots {
    fn add(&mut self, o: &Pots) {
        self.decisions += o.decisions;
        self.all_in += o.all_in;
        self.file_all_in += o.file_all_in;
        self.squares += o.squares;
    }

    /// The searcher's rate and the file's.
    pub fn rates(&self) -> [f64; 2] {
        [self.all_in, self.file_all_in].map(|x| x / self.decisions.max(1) as f64)
    }

    /// The standard error of the searcher's rate, decisions taken one by one.
    pub fn error(&self) -> f64 {
        let (n, mean) = (self.decisions.max(1) as f64, self.rates()[0]);
        ((self.squares / n - mean * mean).max(0.0) / (n - 1.0).max(1.0)).sqrt()
    }

    /// Bar C: at most twice the file's rate and a point. `None` without decisions.
    pub fn passes(&self) -> Option<bool> {
        let [mine, file] = self.rates();
        (self.decisions > 0).then_some(mine <= 2.0 * file + 0.01)
    }
}

/// One searcher's decisions.
#[derive(Clone, Copy, Debug, Default, PartialEq)]
pub struct DecisionCounts {
    pub deals: u64,
    pub two: Pots,
    pub bigger: Pots,
    /// The rows of multiway solves it asked for, and the thin ones among them (a row never met
    /// is thin).
    pub rows: u64,
    pub thin: u64,
    /// The same two by the players in the hand at the round's start: three, four, five, six.
    pub by_players: [[u64; 2]; 4],
}

impl DecisionCounts {
    pub fn thin_share(&self) -> f64 {
        self.thin as f64 / self.rows.max(1) as f64
    }

    /// Bar C for the rows; `None` without any.
    pub fn rows_pass(&self) -> Option<bool> {
        (self.rows > 0).then(|| self.thin_share() < MOST_THIN)
    }
}

/// The chance that `probs` raises all in at `state`.
fn all_in(probs: &ActionProbs, state: &State) -> f64 {
    match state.legal_actions().raise {
        Some(r) => probs.prob(Action::RaiseTo(r.max_to)),
        None => 0.0,
    }
}

/// `agent` in the hero's seat at the eight tables in turn, until it has made `wanted` searched
/// decisions in pots of two and as many in bigger pots (or `most` deals a table are played).
/// Without a search of bigger pots only the first count. A size of pot with enough is left to the
/// file from the next deals on: its solves would only cost time.
pub fn count<B: Bucketer + Sync + Send + 'static>(
    agent: &Search6<B>,
    seed: u64,
    wanted: u64,
    most: u64,
) -> DecisionCounts {
    let file = &agent.bp;
    let seats = tables();
    let mut out = DecisionCounts::default();
    let searches_bigger = matches!(agent.settings.multiway, crate::six::Multiway::Search(_));
    let mut from = 0;
    while from < most && (out.two.decisions < wanted || (searches_bigger && out.bigger.decisions < wanted)) {
        let jobs: Vec<(usize, u64)> =
            (from..from + BLOCK).flat_map(|d| (0..seats.len()).map(move |t| (t, d))).collect();
        let enough = [out.two.decisions >= wanted, out.bigger.decisions >= wanted];
        let one = |&(t, deal): &(usize, u64)| {
            let mut c = DecisionCounts::default();
            play(file, &seats[t], mix(mix(seed) ^ t as u64), deal, &mut |state, draw| {
                let public = PublicState::new(state);
                let hole = state.hole_cards(HERO);
                let searched = agent.searched(&public).is_some();
                let two = searched && RoundRoot::of(&public).subgame() == Subgame::TwoPlayer;
                if searched && enough[!two as usize] {
                    return file_action(file, state, draw);
                }
                let mut probs = ActionProbs::new();
                agent.action_probs(&public, hole, &mut probs);
                if searched {
                    let pots = if two { &mut c.two } else { &mut c.bigger };
                    pots.decisions += 1;
                    let mine = all_in(&probs, state);
                    pots.all_in += mine;
                    pots.squares += mine * mine;
                    pots.file_all_in += all_in(&file_probs(file, state, hole), state);
                    if let Some(plan) = agent.multi_plan_for(&public, hole) {
                        let combo = combo_index(hole[0], hole[1]);
                        let updates = plan.round.solve.updates(plan.node, combo);
                        let thin = (updates.map_or(0, |u| u[0]) < THIN) as u64;
                        c.rows += 1;
                        c.thin += thin;
                        let of = &mut c.by_players[RoundRoot::of(&public).players() - 3];
                        of[0] += 1;
                        of[1] += thin;
                    }
                }
                probs.sample(draw).expect("a play")
            });
            c
        };
        let block: Vec<DecisionCounts> = jobs.par_iter().with_max_len(1).map(one).collect();
        for c in &block {
            out.two.add(&c.two);
            out.bigger.add(&c.bigger);
            out.rows += c.rows;
            out.thin += c.thin;
            for (all, x) in out.by_players.iter_mut().zip(c.by_players) {
                all[0] += x[0];
                all[1] += x[1];
            }
        }
        out.deals += jobs.len() as u64;
        from += BLOCK;
    }
    out
}
