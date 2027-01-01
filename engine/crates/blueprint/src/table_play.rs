//! Playing a table blueprint in the real game (Phase 8): `lbr::Strategy` for a trained table
//! strategy, so the arena plays it at a table of 2 to 6 (with AIVAT, through the `py`
//! crate's answering adapter) and the search can ask it later.
//!
//! The real betting is walked through the table tree one action at a time, as the heads-up
//! [`crate::Blueprint`] walks its own:
//!
//! - seats are read by position: the real button is the abstract button (seat 0), and the
//!   others follow it round the table, so the real table may put its button anywhere;
//! - fold, check and call are the abstract fold and check-or-call;
//! - a call where the abstract game has none (a limp by a seat that may not limp: in
//!   `six-lean` everyone but the small blind) is read as the smallest open, the plan's rule
//!   (`docs/research/runs/phase8/README.md`, "Off-menu actions");
//! - an all-in is the menu's all-in when the menu has one there;
//! - any other raise is read as one of the two menu raises around it by the pseudo-harmonic
//!   mapping on sizes as shares of the pot (the real raise in the real pot, the menu raises in
//!   the abstract pot), drawn with a hash of the public cards and the betting up to it, so the
//!   same public state is always read the same way. A raise smaller than every menu raise is
//!   read as the smallest (the heads-up default, kept for Phase 6 and here).
//!
//! The answer is the stored strategy for the decision point reached and the hand's bucket on
//! this street, each menu raise turned back into real chips: the same share of the real pot
//! (all in stays all in), rounded and kept inside the legal range; raises that land on the
//! same amount are merged. In a file whose game shares storage (design B's E4a) the stored
//! strategy is the decision point's group's ([`TableBlueprint::group_of`]), read with the
//! decision point's own edges, pot and line; the walk through the tree is the same.
//!
//! When the abstract game cannot follow (a raise where the menu has none, a seat to act that
//! is not the abstract game's, or a hand over in the abstract game but not in the real one)
//! the blueprint checks or calls; [`TableBlueprint::off_tree_share`] says how often.
//!
//! [`ReadRules`] change this at play time (ROADMAP 4.1 item 2), each off by default: with
//! `never_all_in` a raise that isn't all in is never read as the menu's all-in where the menu
//! has another raise; with `last_node`, off the tree a seat plays the stored strategy of the
//! last decision point where it acted on the tree instead of checking or calling; with
//! `limp_hu`, a pot that reached the flop with two players after one limp the tree has no room
//! for is read after the flop as the tree's own limped pot (the small blind's complete and the
//! big blind's check), seats by their order after the flop; with `near_all_in`, a raise above
//! the menu's other raises that leaves the raiser at most a quarter of the pot behind once
//! called is read as the menu's all-in, as a real all-in is. `multiway_raise_all_in` is a
//! diagnostic, not a way to play.

use std::fs;
use std::io;
use std::ops::Range;
use std::path::{Path, PathBuf};
use std::sync::atomic::{AtomicU64, Ordering};
use std::sync::Arc;
use std::time::SystemTime;

use abstract_game::{
    map_size, pot_fraction, table_root_with_ante, Bucketer, Limp, Mapping, TableGame, TableNext,
    TableTree,
};
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, Config, LegalActions, State, Street};

use crate::book::{Book, BookId};
use crate::buckets::Buckets;
use crate::file::{decode, Layout, OpenFile, StrategyFile};
use crate::held::Held;
use crate::play::{action_code, mix, passive, MAX_READINGS};
use crate::probs::{Load, Probs};
use crate::spec::TableSpec;
use crate::train::open_table_file;

/// Up to this many actions at a decision point (fold, call and the menu's 64 sizes).
const MAX_ACTIONS: usize = 66;

/// Below this many hands a question reads each hand's own numbers, not the whole decision's.
const FEW_HANDS: usize = 32;

/// Play-time rules for reading real raises (ROADMAP 4.1 item 2). Each is off by default, so
/// `ReadRules::default()` reads as Phase 8 did; play and the range reading follow the same
/// rules (they share [`TableBlueprint`]'s reading).
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq)]
pub struct ReadRules {
    /// Item 2a, G4's counterfactual (`docs/research/runs/phase8/g4_diagnosis/`): a raise that
    /// isn't all in is never read as the menu's all-in where the menu has another raise; it
    /// is read between the other raises by the mapping (above the largest, as the largest).
    /// A real all-in is still the menu's all-in.
    pub never_all_in: bool,
    /// Item 2b: where the abstract game can't follow the hand, the seat to act plays the
    /// stored strategy of the last decision point of the tree where it acted (the one where
    /// its own action left the tree included), for its hand's bucket on that point's
    /// street, each action carried over by kind as on the tree: a fold stays a fold (a check with nothing to call), a check or
    /// call stays the check or call, a raise is the same share of the real pot (clamped to
    /// the legal range), the all-in stays all in. A seat that never acted on the tree still
    /// checks or calls.
    pub last_node: bool,
    /// A limp-specific mapping onto existing nodes (`docs/research/runs/phase8b/s1a/
    /// limps_approx/`): a hand that reached the flop with two players after exactly one limp
    /// by a seat other than the small blind, nobody raising and the small blind folded, is
    /// read after the flop as the tree's own limped pot, the small blind's complete and the big
    /// blind's check, everyone else folded. The real big blind (first to act after the flop)
    /// takes the abstract small blind's seat and the limper the abstract big blind's; the real
    /// pot (the folded small blind's chips in it) differs from the abstract one only by that
    /// dead half blind. Before the flop the hand is read as without the rule (the limp as the
    /// smallest open). Only for a tree where that seat can't limp (where it can, the limp is
    /// read as itself and the rule changes nothing). Play and the range readings follow it.
    pub limp_hu: bool,
    /// A raise that isn't all in but commits the raiser is read as the menu's all-in, as a
    /// real all-in is (the salvage review, `docs/research/runs/phase8b/s1a/SALVAGE.md`, N's
    /// near-all-in edge): where the menu has the all-in and another raise, a raise above every
    /// other raise of the menu (as shares of the pot) that leaves the raiser at most
    /// [`NEAR_ALL_IN_BEHIND`] of the pot behind once one player calls it. Without it,
    /// `never_all_in` reads such a raise as the menu's largest other raise (a raise to 99 of
    /// 100 big blinds before the flop as the 2.5 times open), so the hand goes on as if the
    /// raiser had most of the stack behind. Any other raise is read as without it.
    pub near_all_in: bool,
    /// A diagnostic for the limp review's remedies screen
    /// (`docs/research/runs/s1b/limp_review/remedies_screen/SPLIT.md`), not a way to play:
    /// after the flop, with three or more players in the abstract pot, another seat's raise of
    /// a bet is read as the menu's all-in whatever the menu's other raises, as a tree whose
    /// only raise there is all in reads it. A first bet and the seat's own raises are read as
    /// without it.
    pub multiway_raise_all_in: bool,
    /// A raise between two of the menu's is read as the likelier of the two, always, instead of being drawn by the mapping's
    /// chances (`docs/research/runs/next_tree/PLAN.md`: does another reading win back what foreign sizes cost?).
    pub nearest: bool,
    /// A tiny first bet after the flop is read as a check, not as the menu's smallest bet, as `abstract_game::map_size` says the
    /// mapping's paper allows (`docs/research/runs/adapting/README.md`): where the pseudo-harmonic mapping between a check (0) and
    /// the menu's smallest bet gives the check at least half (under about a seventh of the pot, for a smallest bet of a third).
    /// The seats after it answer as after a check: they call it where they would have checked, raise it where they would have bet,
    /// and never fold to it. A street on which it was only called is a street that was checked, so the pot stays right.
    /// **Where a check can't be answered so, it is the menu's smallest bet as ever:** for a seat that had acted on this street before it,
    /// once such a seat has raised it, and once somebody has folded to it or is all in by calling it. The rule never leaves the
    /// tree where the hand stays on it without the rule.
    pub tiny_check: bool,
    /// After the flop, against a bet or raise that is smaller than any the menu has there, the file folds less: its folds are cut in
    /// the proportion in which the two should be folded to, and what is cut is called. A bet of x should be folded to x / (1 + x) of the
    /// time (x as a share of the pot, as [`pot_fraction`] counts). For a raise it is (c + x) / (1 + x), c the call in it as a share of the same
    /// pot, because the raiser risks the call as well. Not against an all-in, which is the menu's all-in. In play and in the
    /// range questions ([`Strategy`], [`TableBlueprint::mapped_action_prob_for_range`]), not in what the file stores
    /// ([`TableBlueprint::stored_by_group`], [`TableBlueprint::mapped_readings_of`]).
    pub small_folds: bool,
    /// The same only against tiny bets and raises, those that [`ReadRules::tiny_check`] would read as a check (a raise: as a call) if it
    /// could. Ordinary people's small bets are honest, and folding less to all of them costs
    /// (`docs/research/runs/adapting/README.md`); hardly anybody makes tiny ones.
    pub tiny_folds: bool,
    /// The same only against tiny first bets of a street, not against raises: weaker players' least raises are honest as well.
    pub tiny_first_folds: bool,
    /// [`ReadRules::small_folds`] only on a street that three players or more began, those who are all in counted: there our best bot doesn't think, so
    /// the file alone answers (`search::over`; `docs/research/runs/exam/thinker/fuzzing/MEND.md`). A bet within [`SAME_SIZE`] of the menu's smallest is
    /// that one, rounded to chips, so nothing changes against somebody who only makes the menu's bets.
    pub small_folds_many: bool,
    /// After the flop, a bet or raise over the menu's largest that isn't all in, which [`ReadRules::never_all_in`] reads as that largest one: it is answered
    /// between the answer to that one and the answer to the menu's all-in, with the pseudo-harmonic mapping's shares. So it is folded to about as often as
    /// its price deserves, and by the weak hands, not by all alike. Only the answer changes, not the reading: the hand goes on from the
    /// menu's largest other raise, because a hand that is all in doesn't go on. In play and in the range questions, as [`ReadRules::small_folds`]. A bet
    /// within [`SAME_SIZE`] of the largest is that one. Without
    /// `never_all_in` it says nothing: there the mapping draws one of the two.
    pub big_between: bool,
    /// Before the flop, a raise that leaves chips behind is not taken for all in where the menu has only all-in left to raise to (in our trees the fifth raise):
    /// `docs/research/runs/public_coin/README.md`. Only with two left in the hand, both with chips, and only for a raise that the pseudo-harmonic mapping puts nearer to a
    /// call than to the all-in (up to two thirds of the pot, or a little less). While it stands, the file answers as to the all-in, but it folds less, in the proportion in which
    /// the two should be folded to ([`ReadRules::small_folds`] says how it is reckoned), and what is cut is called. Once it is called the hand goes on from the flop on as if the raiser
    /// had called instead: both still have chips there, and the menu's bets are shares of the real pot. Without it the file takes the hand for over after the
    /// call, and checks or calls to the end.
    pub small_fifth: bool,
    /// A private number for the draw that reads a raise between two of the menu's as one of them (`coin-N`). The draw hangs on the moves alone, so that a
    /// match repeats exactly; with 0, the default, whoever runs this code can work it out for every amount and bet the one that is misread
    /// (`docs/research/runs/review_2026_12_31/REPORT.md`, 3.10: +6.7 ± 0.6 bb/100 for him among five of our file). With a number of its own for every
    /// session, that nobody else knows, he meets a fair coin. The two readings keep their chances, and everything told by both readings
    /// ([`TableBlueprint::decision_points_mapped`]) stays as it is. Every part of one bot has to be given the same number, or its parts read one hand in two ways.
    pub coin: u64,
    /// `book:PATH`: other answers before the flop than the file's own ([`crate::book`], `docs/research/runs/book/README.md`), wherever the file is read: when it plays and when somebody asks
    /// what it holds. Made for one file's tree, and refused on another. Not for a helper that is asked beside our file: it has its own play.
    pub book: Option<BookId>,
}

/// [`ReadRules::near_all_in`]: a raise commits the raiser when what it leaves behind is at
/// most this share of the pot once one player calls it. With a quarter, calling the rest
/// later needs at most a sixth of the pot's equity, and every bet `six-lean` makes after the
/// flop (a third of the pot or more) would be all in.
pub const NEAR_ALL_IN_BEHIND: f64 = 0.25;

/// [`ReadRules::small_folds_many`] and [`ReadRules::big_between`]: a bet this near to one of the menu's, as a share of it, is that one. A bet of 0.66 of a
/// pot of 3 big blinds is rounded by up to a four-hundredth, and once more in the tree.
pub const SAME_SIZE: f64 = 0.02;

impl ReadRules {
    /// Rules as a name writes them: `none`, or `never-all-in`, `last-node`, `limp-hu`,
    /// `near-all-in`, `multiway-raise-all-in`, `nearest`, `tiny-check`, `tiny-folds`, `tiny-first-folds`, `small-folds`, `small-folds-many`, `big-between`, `small-fifth` and `coin-NUMBER` joined by `+` (not a comma, which
    /// separates the files of a list such as `table-match --strategies`). `tiny-first` is `tiny-check` and `tiny-first-folds` together, `tiny-bets`
    /// is `tiny-check` and `tiny-folds` together, `small-bets`
    /// `tiny-check` and `small-folds`.
    pub fn parse(text: &str) -> Result<ReadRules, String> {
        let mut rules = ReadRules::default();
        if text == "none" {
            return Ok(rules);
        }
        for word in text.split('+') {
            match word {
                "never-all-in" => rules.never_all_in = true,
                "last-node" => rules.last_node = true,
                "limp-hu" => rules.limp_hu = true,
                "near-all-in" => rules.near_all_in = true,
                "multiway-raise-all-in" => rules.multiway_raise_all_in = true,
                "nearest" => rules.nearest = true,
                "tiny-check" => rules.tiny_check = true,
                "small-folds" => rules.small_folds = true,
                "tiny-folds" => rules.tiny_folds = true,
                "tiny-bets" => (rules.tiny_check, rules.tiny_folds) = (true, true),
                "tiny-first-folds" => rules.tiny_first_folds = true,
                "tiny-first" => (rules.tiny_check, rules.tiny_first_folds) = (true, true),
                "small-bets" => (rules.tiny_check, rules.small_folds) = (true, true),
                "small-folds-many" => rules.small_folds_many = true,
                "big-between" => rules.big_between = true,
                "small-fifth" => rules.small_fifth = true,
                _ => {
                    if let Some(Ok(n @ 1..)) = word.strip_prefix("coin-").map(str::parse) {
                        rules.coin = n;
                        continue;
                    }
                    if let Some(path) = word.strip_prefix("book:") {
                        rules.book = Some(BookId::open(Path::new(path)).map_err(|e| format!("read={text}: {e}"))?);
                        continue;
                    }
                    return Err(format!(
                        "read={text}: none, or a list of never-all-in, last-node, limp-hu, \
                         near-all-in, multiway-raise-all-in, nearest, tiny-check, tiny-folds, tiny-bets, tiny-first-folds, tiny-first, small-folds, small-bets, \
                         small-folds-many, big-between, small-fifth, coin-NUMBER (from 1) and book:PATH (no + in it)"
                    ))
                }
            }
        }
        Ok(rules)
    }

    /// Whether any of the rules that fold less to small bets is on.
    fn cuts_folds(&self) -> bool {
        self.small_folds || self.small_folds_many || self.tiny_folds || self.tiny_first_folds || self.small_fifth
    }

    /// The rules as [`ReadRules::parse`] reads them.
    pub fn name(&self) -> String {
        let coin = format!("coin-{}", self.coin);
        let book = self.book.map_or(String::new(), |id| format!("book:{}", id.path().display()));
        let mut words = Vec::new();
        if self.never_all_in {
            words.push("never-all-in");
        }
        if self.last_node {
            words.push("last-node");
        }
        if self.limp_hu {
            words.push("limp-hu");
        }
        if self.near_all_in {
            words.push("near-all-in");
        }
        if self.multiway_raise_all_in {
            words.push("multiway-raise-all-in");
        }
        if self.nearest {
            words.push("nearest");
        }
        // The check and one way of folding less have a word together.
        let folds = [(self.small_folds, "small-folds", "small-bets"), (self.tiny_folds, "tiny-folds", "tiny-bets"), (self.tiny_first_folds, "tiny-first-folds", "tiny-first")];
        let mut check = self.tiny_check;
        for (_, alone, together) in folds.into_iter().filter(|f| f.0) {
            words.push(if std::mem::take(&mut check) { together } else { alone });
        }
        if check {
            words.push("tiny-check");
        }
        if self.small_folds_many {
            words.push("small-folds-many");
        }
        if self.big_between {
            words.push("big-between");
        }
        if self.small_fifth {
            words.push("small-fifth");
        }
        if self.coin > 0 {
            words.push(&coin);
        }
        if self.book.is_some() {
            words.push(&book);
        }
        if words.is_empty() {
            "none".into()
        } else {
            words.join("+")
        }
    }

    /// A strategy file's name with the rules written after it (`FILE?read=RULES` or, after
    /// other options, `...&read=RULES`) as the name and the rules; the default rules when
    /// there are none. The rules must come last.
    pub fn split(text: &str) -> Result<(&str, ReadRules), String> {
        match text.rsplit_once(['?', '&']) {
            Some((head, last)) => match last.strip_prefix("read=") {
                Some(rules) => Ok((head, ReadRules::parse(rules)?)),
                None => Ok((text, ReadRules::default())),
            },
            None => Ok((text, ReadRules::default())),
        }
    }
}

/// A trained table strategy, ready to play.
pub struct TableBlueprint<B> {
    game: TableGame<B>,
    layout: Layout,
    /// The strategy file's numbers (5.9 GB for six-lean), in memory or mapped ([`Load`]).
    probs: Probs,
    /// The abstract game's first state as a real `nlhe` hand.
    root: State,
    /// Feeds the hash that draws the mapping of off-menu raises.
    seed: u64,
    rules: ReadRules,
    /// Other numbers before the flop ([`ReadRules::book`]).
    book: Option<Arc<Book>>,
    decisions: AtomicU64,
    off_tree: AtomicU64,
}

/// The numbers of another strategy file for a blueprint's game, trained otherwise ([`TableBlueprint::beside`]): with the
/// tree and the card tables of the first, dozens of them fit into memory.
pub struct Beside(Probs);

/// Where a public state falls in the abstract game.
struct Place {
    /// The decision point, or `None` once the abstract game can't follow the hand.
    node: Option<u32>,
    /// The abstract line as an `nlhe` hand (meaningful while `node` is `Some`).
    abs: State,
    /// The real betting, replayed.
    real: State,
    /// With [`ReadRules::last_node`], where `node` is `None`: the last decision point where
    /// the seat to act acted on the tree, and the abstract line there.
    fallback: Option<(u32, State)>,
    /// With [`ReadRules::small_folds`] or one like it, what is left of the file's folds here; 1 where nothing changes.
    left: f64,
    /// With [`ReadRules::big_between`], against a bet or raise over the menu's.
    over: Option<Over>,
}

/// How [`ReadRules::big_between`] answers a bet over the menu's: where the hand would be if it had been all in, and the share of that answer.
struct Over {
    at: u32,
    abs: State,
    share: f64,
}

/// How [`ReadRules::tiny_check`] reads a tiny bet (and [`ReadRules::small_fifth`] a small raise: as a call): as this check, and the calls of the seats in `skip` (bits), who had acted before it, as
/// nothing at all, because the check has ended the street.
struct AsCheck {
    edge: usize,
    skip: u16,
}

/// Where [`ReadRules::limp_hu`] starts reading a hand: the decision point at the flop of the
/// tree's own limped pot, the abstract line there, the first move of the real history after
/// the flop, and each real seat's abstract seat after the flop.
struct LimpHu {
    node: u32,
    abs: State,
    from: usize,
    seats: [u8; nlhe::MAX_PLAYERS],
}

/// One reading of a real action at a public state
/// ([`TableBlueprint::mapped_readings_of`]).
#[derive(Clone, Debug, PartialEq)]
pub struct MappedReading {
    /// The decision point.
    pub node: u32,
    /// The reading's probability over the mapping's draws of the history before.
    pub prob: f64,
    /// The edges the action is read as there, with their weights.
    pub taken: Vec<(usize, f64)>,
}

/// How a decision point reads a real action (see [`read_action`]).
pub(crate) enum Read {
    /// As this edge.
    Edge(usize),
    /// As one of two menu raises (edge indices), by the mapping's probabilities.
    Between(Mapping),
}

/// How the node `at` reads a real action: one edge, or two menu raises with the
/// pseudo-harmonic mapping's probability of the lower; `None` when the abstract game
/// can't follow (no such edge). `own`: the action is the reading seat's own
/// ([`ReadRules::multiway_raise_all_in`] leaves those alone).
pub(crate) fn read_action(
    tree: &TableTree,
    rules: &ReadRules,
    at: u32,
    abs: &State,
    real: &State,
    action: Action,
    own: bool,
) -> Option<Read> {
    let mut edges = [Action::Fold; MAX_ACTIONS];
    let mut len = 0;
    for a in tree.actions(at) {
        edges[len] = a;
        len += 1;
    }
    let edges = &edges[..len];
    let find = |want: fn(&Action) -> bool| edges.iter().position(want);
    let mut raises = [(0usize, 0u32); MAX_ACTIONS];
    let mut count = 0;
    for (i, a) in edges.iter().enumerate() {
        if let Action::RaiseTo(x) = a {
            raises[count] = (i, *x);
            count += 1;
        }
    }
    let raises = &raises[..count];
    Some(match action {
        Action::Fold => Read::Edge(find(|a| *a == Action::Fold)?),
        Action::Check | Action::Call => {
            match find(|a| matches!(a, Action::Check | Action::Call)) {
                Some(i) => Read::Edge(i),
                // A limp the tree has no room for: the smallest open.
                None => Read::Edge(raises.first()?.0),
            }
        }
        Action::RaiseTo(to) => {
            if raises.is_empty() {
                return None;
            }
            let real_all_in = real.legal_actions().raise.map(|r| r.max_to) == Some(to);
            let abs_all_in = abs.legal_actions().raise.map(|r| r.max_to);
            let last = raises[raises.len() - 1];
            // The near-all-in rule: a raise above the menu's other raises that commits
            // the raiser counts as all in.
            let near_all_in = rules.near_all_in
                && raises.len() > 1
                && pot_fraction(real, to) > pot_fraction(abs, raises[raises.len() - 2].1)
                && commits(real, to);
            let misread = rules.multiway_raise_all_in
                && !own
                && abs.street() != Street::Preflop
                && abs.max_bet() > 0
                && (0..abs.num_players()).filter(|&i| !abs.is_folded(i)).count() > 2;
            if (real_all_in || near_all_in || misread) && abs_all_in == Some(last.1) {
                Read::Edge(last.0)
            } else {
                // Item 2a: the menu's all-in is no reading of a raise that isn't all in
                // where the menu has another raise.
                let raises = if rules.never_all_in
                    && abs_all_in == Some(last.1)
                    && raises.len() > 1
                {
                    &raises[..raises.len() - 1]
                } else {
                    raises
                };
                let mut sizes = [0f64; MAX_ACTIONS];
                for (k, &(_, y)) in raises.iter().enumerate() {
                    sizes[k] = pot_fraction(abs, y);
                }
                let m = map_size(&sizes[..raises.len()], pot_fraction(real, to));
                if m.lower == m.upper || rules.nearest {
                    Read::Edge(raises[m.nearest()].0)
                } else {
                    Read::Between(Mapping {
                        lower: raises[m.lower].0,
                        upper: raises[m.upper].0,
                        p_lower: m.p_lower,
                    })
                }
            }
        }
    })
}

/// Whether every read of a stored strategy by node id goes through [`Layout::node_start`] and
/// [`Layout::node_actions`], so that shared files play. Set by part 5 of
/// `docs/research/runs/s1b/blueprint2/INTERFACES.md` once each read was checked: the stored
/// numbers are read only by `with_stored` (behind [`TableBlueprint::strategy`],
/// [`TableBlueprint::strategy_into`] and `probs_of`) and `for_hands` (behind
/// [`Strategy::action_prob_for_range`] and [`TableBlueprint::mapped_action_prob_for_range`]),
/// each at the `block_of` the decision point; every count of a decision point's actions (those three, `menu_at`, `probs_of` and
/// the two range readings) is `node_actions`, which a group shares with each member's own
/// edges (`GroupMap::check`, run by `TableGame::with_group_map`). Everything else walks the
/// full tree by decision point, as for an unshared file. `tests/bp2_p5_play.rs` holds it.
const SHARED_LOOKUP: bool = true;

impl<B: Bucketer> TableBlueprint<B> {
    /// A blueprint from a table game and a strategy file made for it.
    pub fn new(game: TableGame<B>, file: StrategyFile) -> Result<TableBlueprint<B>, String> {
        TableBlueprint::from_open(game, file.into())
    }

    /// A blueprint from a table game and a strategy file opened for it
    /// ([`StrategyFile::open`]), in memory or mapped.
    pub fn from_open(game: TableGame<B>, file: OpenFile) -> Result<TableBlueprint<B>, String> {
        let layout = file.check_game(&game)?;
        if layout.is_shared() && !SHARED_LOOKUP {
            // Only while some node-id read below is not `Layout::node_*`: a shared file would
            // be read at the wrong blocks, so it is refused rather than misplayed.
            return Err("a strategy file with shared storage is not played yet \
                        (INTERFACES.md part 5)"
                .into());
        }
        let root = table_root_with_ante(game.players(), game.stack_bb(), game.rules().ante)
            .map_err(|e| e.to_string())?;
        Ok(TableBlueprint {
            game,
            layout,
            probs: file.probs,
            root,
            seed: 0x5053_5441_424C_4550,
            rules: ReadRules::default(),
            decisions: AtomicU64::new(0),
            off_tree: AtomicU64::new(0),
            book: None,
        })
    }

    /// Another seed for the draws that map off-menu raises.
    pub fn with_translation_seed(mut self, seed: u64) -> TableBlueprint<B> {
        self.seed = seed;
        self
    }

    /// The same blueprint reading real raises by `rules`.
    ///
    /// # Panics
    /// If they name a book that was made for another tree ([`TableBlueprint::shared`] says so instead).
    pub fn with_read_rules(mut self, rules: ReadRules) -> TableBlueprint<B> {
        self.rules = rules;
        self.book = rules.book.map(|id| {
            let book = id.book();
            assert!(book.fits(self.game.tree(), self.game.buckets()[0]), "{}: a book of another file", id.path().display());
            book
        });
        self
    }

    pub fn read_rules(&self) -> ReadRules {
        self.rules
    }

    pub fn game(&self) -> &TableGame<B> {
        &self.game
    }

    pub fn layout(&self) -> &Layout {
        &self.layout
    }

    /// The storage group decision point `node` reads its strategy from: `node` itself for an
    /// unshared file (design B's E4a; [`Layout::block_of`]).
    #[inline]
    pub fn group_of(&self, node: u32) -> u32 {
        self.layout.block_of(node)
    }

    /// The stored strategy at decision point `node` for a hand in `bucket`, one probability
    /// per action in the tree's order; uniform where training never reached it.
    pub fn strategy(&self, node: u32, bucket: u64) -> Vec<f64> {
        let mut out = vec![0.0; self.layout.node_actions(node)];
        self.with_stored(node, bucket, |stored| decode(stored, &mut out));
        out
    }

    /// [`TableBlueprint::strategy`] into `out` (one slot per action of the node), without
    /// allocating: the leaf tables' walk (Phase 8b).
    pub fn strategy_into(&self, node: u32, bucket: u64, out: &mut [f64]) {
        self.with_stored(node, bucket, |stored| decode(stored, &mut out[..stored.len()]));
    }

    /// Decisions answered through [`Strategy::action_probs`] so far.
    pub fn decisions(&self) -> u64 {
        self.decisions.load(Ordering::Relaxed)
    }

    /// The share of those decisions where the abstract game could not follow the hand: the
    /// blueprint checked or called, or with [`ReadRules::last_node`] played the seat's last
    /// decision point where it had one.
    pub fn off_tree_share(&self) -> f64 {
        let d = self.decisions();
        if d == 0 {
            0.0
        } else {
            self.off_tree.load(Ordering::Relaxed) as f64 / d as f64
        }
    }

    pub fn reset_counters(&self) {
        self.decisions.store(0, Ordering::Relaxed);
        self.off_tree.store(0, Ordering::Relaxed);
    }

    /// The abstract decision point a public state is read as, or `None` when the abstract
    /// game can't follow the hand (the blueprint then checks or calls, or with
    /// [`ReadRules::last_node`] plays [`TableBlueprint::fallback_point`]).
    pub fn decision_point(&self, public: &PublicState<'_>) -> Option<u32> {
        self.place(public).node
    }

    /// Whether everybody sat down with exactly the big blinds that this file was trained at.
    pub fn trained_for(&self, public: &PublicState<'_>) -> bool {
        let (own, blind) = (self.root.starting_stacks()[0] as u64, self.root.big_blind() as u64);
        public.starting_stacks().iter().all(|&s| s as u64 * blind == own * public.big_blind() as u64)
    }

    /// The real actions of the menu at a public state (the node's abstract actions turned
    /// into chips as in play, each once), or `None` when the abstract game can't follow the
    /// hand there. For measuring what the menu leaves out (ROADMAP S0.3's menu error).
    pub fn menu_at(&self, public: &PublicState<'_>) -> Option<Vec<Action>> {
        let place = self.place(public);
        let at = place.node?;
        let n = self.layout.node_actions(at);
        let mut actions = [Action::Fold; MAX_ACTIONS];
        self.real_actions(at, &place.abs, &place.real, &mut actions[..n]);
        let mut out: Vec<Action> = Vec::with_capacity(n);
        for &a in &actions[..n] {
            if !out.contains(&a) {
                out.push(a);
            }
        }
        Some(out)
    }

    /// How the abstract game reads a public state: the decision point (as
    /// [`TableBlueprint::decision_point`]) and the abstract action taken for each real one,
    /// in the abstract game's seats (the button is seat 0). The line is shorter than the real
    /// history once the abstract game stopped following it. For diagnostics.
    pub fn reading(&self, public: &PublicState<'_>) -> (Option<u32>, Vec<(usize, Action)>) {
        let place = self.place(public);
        let line = place
            .abs
            .history()
            .iter()
            .map(|m| (m.seat as usize, m.action))
            .collect();
        (place.node, line)
    }

    /// The uniform draw for reading the raise at `index` of the history, from the public
    /// information at that moment (as the heads-up blueprint draws it) and the rules' private number ([`ReadRules::coin`]).
    fn draw(&self, public: &PublicState<'_>, index: usize) -> f64 {
        let history = public.history();
        let mut h = mix(self.seed ^ self.rules.coin);
        for m in &history[..=index] {
            h = mix(h ^ action_code(m.action) ^ (m.seat as u64) << 40);
        }
        let shown = history[index].street.board_len();
        for &card in &public.board()[..shown] {
            h = mix(h ^ (card as u64 + 1) << 48);
        }
        (h >> 11) as f64 / (1u64 << 53) as f64
    }

    /// The real table of a public state.
    fn config_of(public: &PublicState<'_>) -> Config {
        Config::new(
            public.starting_stacks(),
            public.small_blind(),
            public.big_blind(),
            public.ante(),
            public.button(),
        )
        .expect("the public state's table is valid")
    }

    /// Walks the public betting through the table tree.
    fn place(&self, public: &PublicState<'_>) -> Place {
        let mut real = State::from_seed(&Self::config_of(public), 0);
        let mut abs = self.root.clone();
        let tree = self.game.tree();
        let n = self.game.players();
        let button = public.button();
        let mut node = (!tree.is_empty() && public.num_players() == n).then_some(0u32);
        let hu = self.limp_hu_start(public);
        let (from, seats) = match &hu {
            Some(h) => {
                abs = h.abs.clone();
                node = Some(h.node);
                (h.from, Some(h.seats))
            }
            None => (0, None),
        };
        let seat_of = |real: usize| match seats {
            Some(map) => map[real] as usize,
            None => (real + n - button) % n,
        };
        // With `last_node`: each abstract seat's last decision point on the tree, and the
        // length of the abstract line there.
        let mut last = [None::<(u32, usize)>; nlhe::MAX_PLAYERS];
        let to_act = public.current_player().map(seat_of);
        let (mut skip, mut left, mut over) = (0u16, 1.0, None::<Over>);
        for (i, m) in public.history().iter().enumerate() {
            if i < from {
                real.apply(m.action)
                    .expect("the public history is legal in its own table");
                continue;
            }
            if skip & 1 << m.seat != 0 {
                skip &= !(1 << m.seat);
            } else if let Some(at) = node {
                let seat = seat_of(m.seat as usize);
                if self.rules.cuts_folds() && matches!(m.action, Action::RaiseTo(_)) {
                    left = self.folds_left(at, &abs, &real, m.action);
                }
                over = match m.action {
                    Action::RaiseTo(_) => self.over_the_menu(at, &abs, &real, m.action),
                    _ => over.and_then(|o| self.beside_it(o, m.action)),
                };
                node = if tree.node(at).player as usize != seat {
                    None
                } else {
                    if self.rules.last_node {
                        last[seat] = Some((at, abs.history().len()));
                    }
                    match self.check_for(public, i, at, &abs, &real) {
                        Some(check) => {
                            (skip, left) = (check.skip, 1.0);
                            self.follow(at, &mut abs, check.edge)
                        }
                        None => {
                            let own = to_act == Some(seat);
                            self.step(at, &mut abs, &real, m.action, own, || self.draw(public, i))
                        }
                    }
                };
            }
            real.apply(m.action)
                .expect("the public history is legal in its own table");
        }
        if let Some(at) = node {
            if tree.node(at).street != public.street()
                || to_act != Some(tree.node(at).player as usize)
            {
                node = None;
            }
        }
        let fallback = match (node, to_act) {
            (None, Some(seat)) if self.rules.last_node && public.num_players() == n => last[seat]
                .map(|(at, len)| {
                    let mut there = self.root.clone();
                    for m in &abs.history()[..len] {
                        there
                            .apply(m.action)
                            .expect("the abstract line is legal in its own game");
                    }
                    (at, there)
                }),
            _ => None,
        };
        // Only a bet that stands on this street counts.
        if public.history().last().is_none_or(|m| m.street != public.street()) {
            (left, over) = (1.0, None);
        }
        let over = over.filter(|o| node.is_some() && to_act == Some(tree.node(o.at).player as usize));
        Place {
            node,
            abs,
            real,
            fallback,
            left,
            over,
        }
    }

    /// With [`ReadRules::limp_hu`], where the reading of a heads-up limped pot starts after
    /// the flop: `None` without the rule, before the flop, for any other hand, or where the
    /// tree has no such limped pot (no small blind's complete) or has room for the limp.
    fn limp_hu_start(&self, public: &PublicState<'_>) -> Option<LimpHu> {
        let n = self.game.players();
        if !self.rules.limp_hu
            || n < 3
            || public.num_players() != n
            || public.street() == Street::Preflop
            || !matches!(self.game.menus().limp, Limp::SmallBlind)
        {
            return None;
        }
        let (sb, bb) = (public.small_blind_seat(), public.big_blind_seat());
        let history = public.history();
        let mut limper = None;
        let mut from = history.len();
        for (i, m) in history.iter().enumerate() {
            if m.street != Street::Preflop {
                from = i;
                break;
            }
            let seat = m.seat as usize;
            match m.action {
                Action::RaiseTo(_) => return None,
                Action::Call if seat != sb && seat != bb && limper.is_none() => limper = Some(seat),
                Action::Call => return None,
                Action::Check if seat == bb => {}
                Action::Check => return None,
                Action::Fold => {}
            }
        }
        let limper = limper?;
        if !public.is_folded(sb) || (0..n).filter(|&s| !public.is_folded(s)).count() != 2 {
            return None;
        }
        // The tree's own limped pot: everyone folds to the small blind, who completes, and
        // the big blind checks (abstract seats: the button 0, the small blind 1, the big
        // blind 2).
        let tree = self.game.tree();
        let (small, big) = (1usize, 2usize);
        let mut abs = self.root.clone();
        let mut at = 0u32;
        while tree.node(at).street == Street::Preflop {
            let p = tree.node(at).player as usize;
            let want = if p == small {
                Action::Call
            } else if p == big {
                Action::Check
            } else {
                Action::Fold
            };
            let index = tree.actions(at).position(|a| a == want)?;
            at = self.follow(at, &mut abs, index)?;
        }
        if tree.node(at).player as usize != small {
            return None;
        }
        let mut seats = [u8::MAX; nlhe::MAX_PLAYERS];
        seats[bb] = small as u8;
        seats[limper] = big as u8;
        Some(LimpHu {
            node: at,
            abs,
            from,
            seats,
        })
    }

    /// The decision point whose strategy answers at `place`, the abstract line and
    /// how many board cards its buckets see: the decision point reached, or off the tree the
    /// [`ReadRules::last_node`] fallback; `None` where the blueprint checks or calls.
    fn answering<'p>(
        &self,
        place: &'p Place,
        public: &PublicState<'_>,
    ) -> Option<(u32, &'p State, usize)> {
        match (place.node, &place.fallback) {
            (Some(at), _) => Some((at, &place.abs, public.board().len())),
            (None, Some((at, abs))) => {
                Some((*at, abs, self.game.tree().node(*at).street.board_len()))
            }
            (None, None) => None,
        }
    }

    /// The real actions of the decision point that answers for the seat to act at `public`
    /// (the node's menu turned into real chips as play turns it, each real action once, in
    /// the menu's order); `None` where the blueprint has no decision point there and checks
    /// or calls. ABR6's `menu` grid (`engine/crates/abr6`) lets its learner choose among the
    /// target's own menu this way, as BR6 does inside the abstract game. Reads only.
    pub fn menu_actions(&self, public: &PublicState<'_>) -> Option<Vec<Action>> {
        let place = self.place(public);
        let (at, abs, _) = self.answering(&place, public)?;
        let n = self.layout.node_actions(at);
        let mut actions = [Action::Fold; MAX_ACTIONS];
        self.real_actions(at, abs, &place.real, &mut actions[..n]);
        let mut out: Vec<Action> = Vec::with_capacity(n);
        for a in &actions[..n] {
            if !out.contains(a) {
                out.push(*a);
            }
        }
        Some(out)
    }

    /// The walk of `public`'s betting through the tree, for diagnostics and tests (the limp
    /// review's translation audit, `docs/research/runs/s1b/limp_review/mechanism/`): the
    /// decision point the blueprint answers from (`None` once the abstract game can't follow
    /// the hand), the abstract line as an `nlhe` hand (where the walk stopped, when off the
    /// tree) and the real betting replayed. Seats in the abstract hand count from its button
    /// (seat 0); with [`ReadRules::limp_hu`] they are the rule's.
    pub fn walk(&self, public: &PublicState<'_>) -> (Option<u32>, State, State) {
        let place = self.place(public);
        (place.node, place.abs, place.real)
    }

    /// Off the tree with [`ReadRules::last_node`], the decision point whose strategy the
    /// seat to act plays (the last where it acted on the tree); `None` on the tree, without
    /// the rule, or for a seat that never acted on the tree. For diagnostics and tests.
    pub fn fallback_point(&self, public: &PublicState<'_>) -> Option<u32> {
        self.place(public).fallback.map(|(at, _)| at)
    }

    /// [`read_action`] in this game, by these rules.
    fn read(
        &self,
        at: u32,
        abs: &State,
        real: &State,
        action: Action,
        own: bool,
    ) -> Option<Read> {
        read_action(self.game.tree(), &self.rules, at, abs, real, action, own)
    }

    /// The smallest raise of the menu at `at`, as a share of the pot there; infinite where it has none.
    fn smallest(&self, at: u32, abs: &State) -> f64 {
        let raises = self.game.tree().actions(at).filter_map(|a| if let Action::RaiseTo(y) = a { Some(pot_fraction(abs, y)) } else { None });
        raises.fold(f64::INFINITY, f64::min)
    }

    /// With [`ReadRules::small_folds`] or one like it: what is left of the folds to the bet `action`, made at decision point `at`.
    fn folds_left(&self, at: u32, abs: &State, real: &State, action: Action) -> f64 {
        let Action::RaiseTo(to) = action else {
            return 1.0;
        };
        let (x, s) = (pot_fraction(real, to), self.smallest(at, abs));
        let all_in = real.legal_actions().raise.map(|r| r.max_to) == Some(to);
        // The call that is in a raise, as a share of the pot after it; 0 for a first bet.
        let to_call = real.max_bet() - real.current_player().map_or(0, |seat| real.bets()[seat]);
        let call = to_call as f64 / (real.pot() + to_call) as f64;
        if real.street() == Street::Preflop {
            return if self.small_for_all_in(at, abs, real, action) { (call + x) * (1.0 + s) / ((call + s) * (1.0 + x)) } else { 1.0 };
        }
        if all_in || !s.is_finite() || x >= s {
            return 1.0;
        }
        let tiny = map_size(&[0.0, s], x).nearest() == 0;
        let every = self.rules.small_folds || self.rules.small_folds_many && x < s * (1.0 - SAME_SIZE) && began_with(real) > 2;
        let first = self.rules.tiny_first_folds && to_call == 0;
        if every || tiny && (self.rules.tiny_folds || first) { (call + x) * (1.0 + s) / ((call + s) * (1.0 + x)) } else { 1.0 }
    }

    /// With [`ReadRules::small_fifth`]: whether `action`, made before the flop at decision point `at`, is a raise far from all in where the menu has only the all-in.
    fn small_for_all_in(&self, at: u32, abs: &State, real: &State, action: Action) -> bool {
        let Action::RaiseTo(to) = action else {
            return false;
        };
        if !self.rules.small_fifth || real.street() != Street::Preflop || real.legal_actions().raise.map(|r| r.max_to) == Some(to) {
            return false;
        }
        let mut raises = self.game.tree().actions(at).filter_map(|a| if let Action::RaiseTo(y) = a { Some(y) } else { None });
        let (Some(top), None) = (raises.next(), raises.next()) else {
            return false;
        };
        let in_it = || (0..real.num_players()).filter(|&s| !real.is_folded(s));
        abs.legal_actions().raise.map(|r| r.max_to) == Some(top)
            && in_it().count() == 2
            && in_it().all(|s| real.stacks()[s] > 0)
            && map_size(&[0.0, pot_fraction(abs, top)], pot_fraction(real, to)).nearest() == 0
    }

    /// How move `i` of the hand is read if it is such a raise and has been called: the raiser called instead, and the call is a check, or nothing at all where the street is over.
    fn call_for(&self, public: &PublicState<'_>, i: usize, at: u32, abs: &State, real: &State) -> Option<AsCheck> {
        let next = public.history().get(i + 1)?;
        if next.action != Action::Call || !self.small_for_all_in(at, abs, real, public.history()[i].action) {
            return None;
        }
        let edge = self.game.tree().actions(at).position(|a| a == Action::Call)?;
        let mut then = abs.clone();
        then.apply(Action::Call).expect("the tree holds legal actions");
        // Where the other one has his say after a call, as the big blind has after a limp, he checks.
        Some(AsCheck { edge, skip: if then.street() == Street::Preflop { 0 } else { 1 << next.seat } })
    }

    /// With [`ReadRules::tiny_check`]: how move `i` of the hand is read if it is a tiny bet that may be read as a check, by all that has
    /// happened since. `real` and `abs` stand before that move, `abs` at decision point `at`.
    fn check_for(&self, public: &PublicState<'_>, i: usize, at: u32, abs: &State, real: &State) -> Option<AsCheck> {
        let history = public.history();
        let (street, Action::RaiseTo(to)) = (history[i].street, history[i].action) else {
            return None;
        };
        if street == Street::Preflop {
            return self.call_for(public, i, at, abs, real);
        }
        if !self.rules.tiny_check || real.max_bet() > 0 || abs.max_bet() > 0 {
            return None;
        }
        let smallest = self.smallest(at, abs);
        if real.legal_actions().raise.map(|r| r.max_to) == Some(to) || !smallest.is_finite() || map_size(&[0.0, smallest], pot_fraction(real, to)).nearest() != 0 {
            return None;
        }
        let edge = self.game.tree().actions(at).position(|a| a == Action::Check)?;
        // Who has answered it, and how. A seat that acted on this street before it can't answer a check on the same street.
        let acted = |seat: usize| history[..i].iter().any(|m| m.street == street && m.seat as usize == seat);
        let (mut skip, mut raised) = (0u16, false);
        for m in history[i + 1..].iter().take_while(|m| m.street == street) {
            let seat = m.seat as usize;
            match m.action {
                Action::Fold => return None,
                Action::RaiseTo(_) if skip != 0 || acted(seat) => return None,
                Action::RaiseTo(_) => {
                    raised = true;
                    break;
                }
                _ if real.stacks()[seat] <= to => return None,
                _ if acted(seat) => skip |= 1 << seat,
                _ => {}
            }
        }
        let open = !raised && public.street() == street;
        if open && (skip != 0 || public.current_player().is_some_and(acted)) {
            return None;
        }
        Some(AsCheck { edge, skip })
    }

    /// With [`ReadRules::big_between`]: the raise `action`, made at decision point `at`, if it is over the menu's others and read as the largest of them.
    fn over_the_menu(&self, at: u32, abs: &State, real: &State, action: Action) -> Option<Over> {
        let Action::RaiseTo(to) = action else {
            return None;
        };
        if !self.rules.big_between || !self.rules.never_all_in || real.street() == Street::Preflop || real.legal_actions().raise.map(|r| r.max_to) == Some(to) {
            return None;
        }
        let tree = self.game.tree();
        let raises: Vec<(usize, u32)> = tree.actions(at).enumerate().filter_map(|(i, a)| if let Action::RaiseTo(y) = a { Some((i, y)) } else { None }).collect();
        let [.., (largest, y), (all_in, top)] = raises[..] else {
            return None;
        };
        let x = pot_fraction(real, to);
        if abs.legal_actions().raise.map(|r| r.max_to) != Some(top) || x <= pot_fraction(abs, y) * (1.0 + SAME_SIZE) {
            return None;
        }
        // Read as all in all the same, by another rule.
        if !matches!(self.read(at, abs, real, action, false), Some(Read::Edge(i)) if i == largest) {
            return None;
        }
        let m = map_size(&[pot_fraction(abs, y), pot_fraction(abs, top)], x);
        let share = if m.lower == m.upper { m.upper as f64 } else { 1.0 - m.p_lower };
        let mut abs = abs.clone();
        let at = self.follow(at, &mut abs, all_in)?;
        Some(Over { at, abs, share })
    }

    /// The next one's fold or call, behind a bet that is taken as all in there.
    fn beside_it(&self, mut over: Over, action: Action) -> Option<Over> {
        let edge = self.game.tree().actions(over.at).position(|a| match action {
            Action::Fold => a == Action::Fold,
            _ => matches!(a, Action::Check | Action::Call),
        })?;
        over.at = self.follow(over.at, &mut over.abs, edge)?;
        Some(over)
    }

    /// The chance of `action` in the answers `out`, mixed with that of the answer to an all-in.
    fn mix_in(&self, over: &Over, action: Action, hands: &[[Card; 2]], board: &[Card], out: &mut [f64]) {
        let edge = self.game.tree().actions(over.at).position(|a| a == action);
        let n = self.layout.node_actions(over.at);
        let mut there = vec![0.0; hands.len()];
        if let Some(edge) = edge {
            self.for_hands(over.at, hands, board, &mut there, |stored| {
                let sum = stored[..n].iter().map(|&q| q as u32).sum::<u32>();
                if sum == 0 { 1.0 / n as f64 } else { stored[edge] as f64 / sum as f64 }
            });
        }
        out.iter_mut().zip(there).for_each(|(p, q)| *p += over.share * (q - *p));
    }

    /// With [`ReadRules::small_folds`]: the weights of a node's actions in a question about the stored strategy, so that the same question
    /// about the strategy with fewer folds is answered: what is cut from the folds is called.
    fn weigh(left: f64, actions: &[Action], weight: &mut [f64]) {
        let at = |a: Action| actions.iter().position(|&x| x == a);
        if let (true, Some(fold), Some(call)) = (left < 1.0, at(Action::Fold), at(Action::Call)) {
            weight[fold] = left * weight[fold] + (1.0 - left) * weight[call];
        }
    }

    /// The edge taken at decision point `at` for a real action; `abs` moves along it.
    /// Returns the next decision point, or `None` when the abstract game can't follow.
    fn step(
        &self,
        at: u32,
        abs: &mut State,
        real: &State,
        action: Action,
        own: bool,
        draw: impl FnOnce() -> f64,
    ) -> Option<u32> {
        let index = match self.read(at, abs, real, action, own)? {
            Read::Edge(i) => i,
            Read::Between(m) => m.pick(draw()),
        };
        self.follow(at, abs, index)
    }

    /// Takes edge `index` of decision point `at`, `abs` moving along it: the next decision
    /// point, or `None` where the abstract hand ends.
    fn follow(&self, at: u32, abs: &mut State, index: usize) -> Option<u32> {
        let tree = self.game.tree();
        let edge = tree.actions(at).nth(index).expect("an edge of the node");
        abs.apply(edge).expect("the tree holds legal actions");
        match tree.next(at, index) {
            TableNext::Node(next) => Some(next),
            TableNext::End(_) => None,
        }
    }

    /// Every decision point `public` can be read as, with the probability of each reading
    /// over the mapping's draws: each off-menu raise read as one of the two menu raises
    /// around it is followed both ways, the lower with the pseudo-harmonic mapping's
    /// probability and the upper with the rest (as the heads-up
    /// [`crate::Blueprint::decision_points_mapped`]). Every other action is read as play
    /// reads it, by the same [`ReadRules`]. Readings the abstract game can't follow to the
    /// end, or that end on another street or with another seat to act, are left out, so the
    /// probabilities sum to 1 only when every reading is followed; off the tree
    /// [`ReadRules::last_node`] has no part here. In node order; the same public state gives
    /// the same answer whatever the translation seed, and
    /// [`TableBlueprint::decision_point`] is the one reading the draws pick. Past 64
    /// readings only the likeliest are followed. The table preflop search values its flop
    /// starts with it (the search crate).
    pub fn decision_points_mapped(&self, public: &PublicState<'_>) -> Vec<(u32, f64)> {
        let mut out: Vec<(u32, f64)> = Vec::new();
        for (at, _, p) in self.mapped_branches(public).0 {
            match out.iter_mut().find(|(x, _)| *x == at) {
                Some(e) => e.1 += p,
                None => out.push((at, p)),
            }
        }
        out.sort_by_key(|&(at, _)| at);
        out
    }

    /// How the real `action` taken at `public` is read at each decision point `public` can
    /// be read as ([`TableBlueprint::decision_points_mapped`]'s readings, each kept apart):
    /// the reading's node and probability, and the node's edges the action is read as with
    /// their weights. An action the node plays exactly (its menu actions turned into real
    /// chips as in play) is every edge landing on it, each at weight 1; any other is read as
    /// play reads it, one edge at 1 or the two menu raises around it at the pseudo-harmonic
    /// mapping's probabilities: so a reading's likelihood of the action for a hand is the
    /// weights times its strategy, as [`TableBlueprint::mapped_action_prob_for_range`]
    /// gives it. Readings that can't read the action are left out. In the order the
    /// readings are followed (by node and then by line); the same public state gives the
    /// same answer whatever the translation seed. For L3's six-max observer
    /// (`oppmodel::observe6`).
    pub fn mapped_readings_of(
        &self,
        public: &PublicState<'_>,
        action: Action,
    ) -> Vec<MappedReading> {
        let (branches, real) = self.mapped_branches(public);
        let Some(real) = real else {
            return Vec::new();
        };
        let mut out = Vec::new();
        for (at, abs, prob) in branches {
            let n = self.layout.node_actions(at);
            let mut actions = [Action::Fold; MAX_ACTIONS];
            self.real_actions(at, &abs, &real, &mut actions[..n]);
            let taken: Vec<(usize, f64)> = if actions[..n].contains(&action) {
                (0..n)
                    .filter(|&i| actions[i] == action)
                    .map(|i| (i, 1.0))
                    .collect()
            } else {
                match self.read(at, &abs, &real, action, true) {
                    None => continue,
                    Some(Read::Edge(i)) => vec![(i, 1.0)],
                    Some(Read::Between(m)) => {
                        let mut t = Vec::with_capacity(2);
                        if m.p_lower > 0.0 {
                            t.push((m.lower, m.p_lower));
                        }
                        if m.p_lower < 1.0 {
                            t.push((m.upper, 1.0 - m.p_lower));
                        }
                        t
                    }
                }
            };
            out.push(MappedReading {
                node: at,
                prob,
                taken,
            });
        }
        out.sort_by_key(|r| r.node);
        out
    }

    /// The readings of `public`'s history: each decision point it can be read as, with the
    /// abstract state there and its probability, kept only where the reading ends on the
    /// same street with the same seat to act; and the real state at the end of the history
    /// (`None` when the table doesn't match).
    fn mapped_branches(&self, public: &PublicState<'_>) -> (Vec<(u32, State, f64)>, Option<State>) {
        let tree = self.game.tree();
        let n = self.game.players();
        if tree.is_empty() || public.num_players() != n {
            return (Vec::new(), None);
        }
        let button = public.button();
        let mut real = State::from_seed(&Self::config_of(public), 0);
        let hu = self.limp_hu_start(public);
        let (from, seats) = match &hu {
            Some(h) => (h.from, Some(h.seats)),
            None => (0, None),
        };
        let seat_of = |real: usize| match seats {
            Some(map) => map[real] as usize,
            None => (real + n - button) % n,
        };
        let mut branches: Vec<(u32, State, f64, u16)> = match hu {
            Some(h) => vec![(h.node, h.abs, 1.0, 0)],
            None => vec![(0, self.root.clone(), 1.0, 0)],
        };
        let to_act = public.current_player().map(seat_of);
        for (i, m) in public.history().iter().enumerate() {
            if i < from {
                real.apply(m.action)
                    .expect("the public history is legal in its own table");
                continue;
            }
            let seat = seat_of(m.seat as usize);
            let mut next = Vec::with_capacity(branches.len() * 2);
            for (at, abs, p, skip) in branches {
                if skip & 1 << m.seat != 0 {
                    next.push((at, abs, p, skip & !(1 << m.seat)));
                    continue;
                }
                if tree.node(at).player as usize != seat {
                    continue;
                }
                let mut go = |mut abs: State, index: usize, p: f64, skip: u16| {
                    if let Some(to) = self.follow(at, &mut abs, index) {
                        next.push((to, abs, p, skip));
                    }
                };
                if let Some(check) = self.check_for(public, i, at, &abs, &real) {
                    go(abs, check.edge, p, check.skip);
                    continue;
                }
                match self.read(at, &abs, &real, m.action, to_act == Some(seat)) {
                    None => {}
                    Some(Read::Edge(i)) => go(abs, i, p, skip),
                    Some(Read::Between(map)) => {
                        if map.p_lower > 0.0 {
                            go(abs.clone(), map.lower, p * map.p_lower, skip);
                        }
                        if map.p_lower < 1.0 {
                            go(abs, map.upper, p * (1.0 - map.p_lower), skip);
                        }
                    }
                }
            }
            if next.len() > MAX_READINGS {
                next.sort_by(|x, y| y.2.total_cmp(&x.2));
                next.truncate(MAX_READINGS);
            }
            branches = next;
            real.apply(m.action)
                .expect("the public history is legal in its own table");
        }
        branches.retain(|(at, ..)| {
            let node = tree.node(*at);
            node.street == public.street() && to_act == Some(node.player as usize)
        });
        let branches: Vec<(u32, State, f64)> = branches.into_iter().map(|(at, abs, p, _)| (at, abs, p)).collect();
        (branches, Some(real))
    }

    /// The real action for each of the node's abstract actions.
    fn real_actions(&self, at: u32, abs: &State, real: &State, out: &mut [Action]) {
        let legal = real.legal_actions();
        let abs_all_in = abs.legal_actions().raise.map(|r| r.max_to);
        let seat = real.current_player().expect("someone is to act");
        let to_call = real.max_bet() - real.bets()[seat];
        let pot_after_call = (real.pot() + to_call) as f64;
        for (o, a) in out.iter_mut().zip(self.game.tree().actions(at)) {
            *o = match a {
                Action::Fold if legal.fold => Action::Fold,
                Action::Fold | Action::Check | Action::Call => passive(&legal),
                Action::RaiseTo(y) => match legal.raise {
                    None => passive(&legal),
                    Some(r) if Some(y) == abs_all_in => Action::RaiseTo(r.max_to),
                    Some(r) => {
                        let share = pot_fraction(abs, y);
                        let to = (real.max_bet() as f64 + share * pot_after_call)
                            .round()
                            .clamp(r.min_to as f64, r.max_to as f64);
                        Action::RaiseTo(to as u32)
                    }
                },
            };
        }
    }

    /// For each of `hands`, the probability this blueprint gives the real `action` at
    /// `public`, as Phase 8b's range updates read it (`docs/research/runs/phase8b/README.md`,
    /// 1.5). An action the node plays exactly (its menu actions turned into real chips as in
    /// play, those landing on the same real action added up) gets that probability, as
    /// [`Strategy::action_prob_for_range`] gives it. Any other action is read as the node
    /// reads it in play, averaged over the mapping's draw: a raise between menu raises `a`
    /// and `b`, read as `a` with probability `f`, gets `f σ(a) + (1 - f) σ(b)` (`σ` the
    /// stored strategy of the hand's bucket); an all-in is the menu's all-in when it has
    /// one; a limp where the tree has none is the smallest open. The history before
    /// `action` is placed as always (its off-menu raises by their draws). Where the abstract
    /// game can't follow the hand the blueprint checks or calls: 1 for that action, 0 for
    /// the others; with [`ReadRules::last_node`] the seat's last decision point on the tree
    /// answers as play takes it, read as above. An action the node can't read (a raise
    /// where the menu has none) is 0.
    pub fn mapped_action_prob_for_range(
        &self,
        public: &PublicState<'_>,
        action: Action,
        hands: &[[Card; 2]],
        out: &mut [f64],
    ) {
        let place = self.place(public);
        let Some((at, abs, shown)) = self.answering(&place, public) else {
            return passive_only(&place.real.legal_actions(), action, out);
        };
        let n = self.layout.node_actions(at);
        let mut actions = [Action::Fold; MAX_ACTIONS];
        self.real_actions(at, abs, &place.real, &mut actions[..n]);
        let mut weight = [0f64; MAX_ACTIONS];
        if actions[..n].contains(&action) {
            for i in 0..n {
                if actions[i] == action {
                    weight[i] = 1.0;
                }
            }
        } else {
            match self.read(at, abs, &place.real, action, true) {
                None => {
                    out.fill(0.0);
                    return;
                }
                Some(Read::Edge(i)) => weight[i] = 1.0,
                Some(Read::Between(m)) => {
                    weight[m.lower] = m.p_lower;
                    weight[m.upper] = 1.0 - m.p_lower;
                }
            }
        }
        Self::weigh(place.left, &actions[..n], &mut weight[..n]);
        let uniform = weight[..n].iter().sum::<f64>() / n as f64;
        let board = &public.board()[..shown];
        self.for_hands(at, hands, board, out, |stored| {
            let (mut hit, mut sum) = (0f64, 0u32);
            for i in 0..n {
                sum += stored[i] as u32;
                hit += weight[i] * stored[i] as f64;
            }
            if sum == 0 { uniform } else { hit / sum as f64 }
        });
        if let Some(over) = &place.over {
            self.mix_in(over, action, hands, board, out);
        }
    }

    /// What the file stores at `public` for the card groups `groups` of the street: the real actions of the menu there, and
    /// for each group its chance of each, `None` for a group with nothing stored (never met in training). `None` where the
    /// abstract game can't follow the hand. Two actions may be the same real one. `other`: what that file stores instead.
    pub fn stored_by_group(&self, other: Option<&Beside>, public: &PublicState<'_>, groups: Range<u64>) -> Option<(Vec<Action>, Vec<Option<Vec<f64>>>)> {
        let place = self.place(public);
        let (at, abs, _) = self.answering(&place, public)?;
        let mut actions = vec![Action::Fold; self.layout.node_actions(at)];
        self.real_actions(at, abs, &place.real, &mut actions);
        let probs = other.map_or(&self.probs, |other| &other.0);
        let of_group = |group| {
            probs.with(self.layout.node_start(at, group), actions.len(), |stored| {
                let sum = stored.iter().map(|&x| x as f64).sum::<f64>();
                (sum > 0.0).then(|| stored.iter().map(|&x| x as f64 / sum).collect())
            })
        };
        let chances = groups.map(of_group).collect();
        Some((actions, chances))
    }

    /// Calls `f` with the stored numbers at `at` for a hand in `bucket`.
    #[inline]
    fn with_stored<R>(&self, at: u32, bucket: u64, f: impl FnOnce(&[u16]) -> R) -> R {
        if let Some(rows) = self.book.as_ref().and_then(|b| b.rows(at)) {
            let n = self.layout.node_actions(at);
            return f(&rows[bucket as usize * n..][..n]);
        }
        self.probs.row(&self.layout, self.layout.block_of(at), bucket, f)
    }

    /// Answers `f` of the stored numbers at `at` for each of `hands` on `board`. For many hands the
    /// whole decision is read at once, for a few each hand's own numbers: the same answers.
    #[inline]
    fn for_hands(&self, at: u32, hands: &[[Card; 2]], board: &[Card], out: &mut [f64], f: impl Fn(&[u16]) -> f64) {
        let bucket = |hand: &[Card; 2]| self.game.bucketer().bucket(*hand, board);
        if hands.len() < FEW_HANDS {
            for (hand, slot) in hands.iter().zip(out.iter_mut()) {
                *slot = self.with_stored(at, bucket(hand), &f);
            }
            return;
        }
        let n = self.layout.node_actions(at);
        let mut read = |all: &[u16]| {
            for (hand, slot) in hands.iter().zip(out.iter_mut()) {
                let first = bucket(hand) as usize * n;
                *slot = f(&all[first..first + n]);
            }
        };
        match self.book.as_ref().and_then(|b| b.rows(at)) {
            Some(rows) => read(rows),
            None => self.probs.rows(&self.layout, self.layout.block_of(at), read),
        }
    }
}

impl TableBlueprint<Arc<Buckets>> {
    /// Loads a table strategy file and the bucket tables it was trained with (`tables`
    /// overrides the directory the file records; the checksums must match).
    pub fn load(path: &Path, tables: Option<&Path>) -> io::Result<TableBlueprint<Arc<Buckets>>> {
        TableBlueprint::open(path, tables, Load::Read)
    }

    /// [`TableBlueprint::load`], with the strategy file read into memory or memory-mapped
    /// ([`Load`]): the same play either way.
    pub fn open(
        path: &Path,
        tables: Option<&Path>,
        load: Load,
    ) -> io::Result<TableBlueprint<Arc<Buckets>>> {
        let (_, game, file) = open_table_file(path, tables, load)?;
        TableBlueprint::from_open(game, file)
            .map_err(|m| io::Error::new(io::ErrorKind::InvalidData, m))
    }

    /// [`TableBlueprint::open`], read by `rules`, in one copy for everybody in this program who asks for the same while somebody
    /// holds it. Its counts ([`TableBlueprint::decisions`]) are everybody's together: whoever wants their own opens the file.
    pub fn shared(path: &Path, tables: Option<&Path>, load: Load, rules: ReadRules) -> io::Result<Arc<TableBlueprint<Arc<Buckets>>>> {
        /// The file, with its length and age: one that was written anew is another file.
        type Key = (PathBuf, u64, SystemTime, Option<PathBuf>, Load, ReadRules);
        static HELD: Held<Key, TableBlueprint<Arc<Buckets>>> = Held::new();
        let about = fs::metadata(path)?;
        let tables_at = tables.map(fs::canonicalize).transpose()?;
        let key = (fs::canonicalize(path)?, about.len(), about.modified()?, tables_at, load, rules);
        HELD.get(key, || {
            let file = TableBlueprint::open(path, tables, load)?;
            if let Some(id) = rules.book.filter(|id| !id.book().fits(file.game.tree(), file.game.buckets()[0])) {
                return Err(io::Error::new(io::ErrorKind::InvalidData, format!("{}: a book of another file than {}", id.path().display(), path.display())));
            }
            Ok(file.with_read_rules(rules))
        })
    }

    /// Another strategy file for the same game, for [`TableBlueprint::stored_by_group`].
    pub fn beside(&self, path: &Path, load: Load) -> io::Result<Beside> {
        let bad = |m: String| io::Error::new(io::ErrorKind::InvalidData, format!("{}: {m}", path.display()));
        let file = StrategyFile::open(path, load)?;
        if file.header.tables.as_ref().is_some_and(|info| info != self.game.bucketer().info()) {
            return Err(bad("trained with other card tables".into()));
        }
        file.check_game(&self.game).map_err(bad)?;
        Ok(Beside(file.probs))
    }

    /// The spec a table strategy file records, read from its header alone.
    pub fn spec_of(path: &Path) -> io::Result<Option<TableSpec>> {
        Ok(StrategyFile::read_header(path)?.table)
    }
}

/// How many players began the street that `real` is on, those who were all in counted.
fn began_with(real: &State) -> usize {
    let gone = real.history().iter().filter(|m| m.street != real.street() && m.action == Action::Fold).count();
    real.num_players() - gone
}

/// Whether a raise to `to` by the seat to act at `real` commits it ([`ReadRules::near_all_in`]):
/// the chips it keeps behind are at most [`NEAR_ALL_IN_BEHIND`] of the pot once one player
/// calls the raise (the pot with the raise, plus what the bet it raises takes to call it).
pub fn commits(real: &State, to: u32) -> bool {
    let Some(seat) = real.current_player() else {
        return false;
    };
    let put = to.saturating_sub(real.bets()[seat]);
    let behind = real.stacks()[seat].saturating_sub(put);
    let called = real.pot() + put + to.saturating_sub(real.max_bet());
    behind as f64 <= NEAR_ALL_IN_BEHIND * called as f64
}

fn passive_only(legal: &LegalActions, action: Action, out: &mut [f64]) {
    out.fill(if action == passive(legal) { 1.0 } else { 0.0 });
}

impl<B: Bucketer + Sync> TableBlueprint<B> {
    /// [`Strategy::action_probs`] without counting the decision in
    /// [`TableBlueprint::decisions`] or [`TableBlueprint::off_tree_share`]: for the rollouts of
    /// a search (`search::multi`), whose many draws would swamp the counts of the decisions
    /// played, and which would all share the counters across threads.
    pub fn action_probs_uncounted(
        &self,
        public: &PublicState<'_>,
        hole: [Card; 2],
        out: &mut ActionProbs,
    ) {
        self.probs_of(public, hole, out, false)
    }

    /// [`TableBlueprint::action_probs_uncounted`] for each of `holes` at one spot, whose place in the tree is looked up once. `each` gets the number of the
    /// hand and its chances.
    pub fn probs_of_each(&self, public: &PublicState<'_>, holes: &[[Card; 2]], out: &mut ActionProbs, mut each: impl FnMut(usize, &ActionProbs)) {
        let place = self.place(public);
        for (i, &hole) in holes.iter().enumerate() {
            out.clear();
            self.probs_at(&place, public, hole, out);
            each(i, out);
        }
    }

    /// [`Strategy::action_probs`], counted when `count`.
    fn probs_of(
        &self,
        public: &PublicState<'_>,
        hole: [Card; 2],
        out: &mut ActionProbs,
        count: bool,
    ) {
        let place = self.place(public);
        if count {
            self.decisions.fetch_add(1, Ordering::Relaxed);
            if place.node.is_none() {
                self.off_tree.fetch_add(1, Ordering::Relaxed);
            }
        }
        self.probs_at(&place, public, hole, out)
    }

    /// The chances of one hand at `public`, which is at `place`.
    fn probs_at(&self, place: &Place, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        let legal = place.real.legal_actions();
        let Some((at, abs, shown)) = self.answering(place, public) else {
            out.push(passive(&legal), 1.0);
            return;
        };
        let n = self.layout.node_actions(at);
        let mut actions = [Action::Fold; MAX_ACTIONS];
        self.real_actions(at, abs, &place.real, &mut actions[..n]);
        let bucket = self.game.bucketer().bucket(hole, &public.board()[..shown]);
        let mut probs = [0f64; MAX_ACTIONS];
        self.with_stored(at, bucket, |stored| decode(stored, &mut probs[..n]));
        if place.left < 1.0 {
            let find = |a: Action| actions[..n].iter().position(|&x| x == a);
            if let (Some(fold), Some(call)) = (find(Action::Fold), find(Action::Call)) {
                probs[call] += probs[fold] * (1.0 - place.left);
                probs[fold] *= place.left;
            }
        }
        if let Some(over) = &place.over {
            let mut there = [0f64; MAX_ACTIONS];
            let m = self.layout.node_actions(over.at);
            self.with_stored(over.at, bucket, |stored| decode(stored, &mut there[..m]));
            probs[..n].iter_mut().for_each(|p| *p *= 1.0 - over.share);
            for (a, q) in self.game.tree().actions(over.at).zip(there) {
                let i = actions[..n].iter().position(|&x| x == a).expect("a bet can be folded to and called");
                probs[i] += over.share * q;
            }
        }
        // Merge actions that became the same real action.
        for i in 0..n {
            if probs[i] == 0.0 {
                continue;
            }
            let mut p = probs[i];
            for j in i + 1..n {
                if actions[j] == actions[i] {
                    p += probs[j];
                    probs[j] = 0.0;
                }
            }
            out.push(actions[i], p);
        }
        if out.is_empty() {
            out.push(passive(&legal), 1.0);
        }
    }
}

impl<B: Bucketer + Sync> Strategy for TableBlueprint<B> {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        self.probs_of(public, hole, out, true)
    }

    fn action_prob_for_range(
        &self,
        public: &PublicState<'_>,
        action: Action,
        hands: &[[Card; 2]],
        out: &mut [f64],
    ) {
        let place = self.place(public);
        let Some((at, abs, shown)) = self.answering(&place, public) else {
            return passive_only(&place.real.legal_actions(), action, out);
        };
        let n = self.layout.node_actions(at);
        let mut actions = [Action::Fold; MAX_ACTIONS];
        self.real_actions(at, abs, &place.real, &mut actions[..n]);
        let mut mask = [false; MAX_ACTIONS];
        let mut any = false;
        for i in 0..n {
            mask[i] = actions[i] == action;
            any |= mask[i];
        }
        if !any {
            out.fill(0.0);
            return;
        }
        let uniform = mask[..n].iter().filter(|&&m| m).count() as f64 / n as f64;
        let board = &public.board()[..shown];
        if let Some(over) = &place.over {
            let mut weight = [0f64; MAX_ACTIONS];
            (0..n).filter(|&i| mask[i]).for_each(|i| weight[i] = 1.0);
            self.for_hands(at, hands, board, out, |stored| {
                let sum = stored[..n].iter().map(|&q| q as u32).sum::<u32>();
                let hit = (0..n).map(|i| weight[i] * stored[i] as f64).sum::<f64>();
                if sum == 0 { uniform } else { hit / sum as f64 }
            });
            return self.mix_in(over, action, hands, board, out);
        }
        if place.left < 1.0 {
            let mut weight = [0f64; MAX_ACTIONS];
            (0..n).filter(|&i| mask[i]).for_each(|i| weight[i] = 1.0);
            Self::weigh(place.left, &actions[..n], &mut weight[..n]);
            let uniform = weight[..n].iter().sum::<f64>() / n as f64;
            return self.for_hands(at, hands, board, out, |stored| {
                let sum = stored[..n].iter().map(|&q| q as u32).sum::<u32>();
                let hit = (0..n).map(|i| weight[i] * stored[i] as f64).sum::<f64>();
                if sum == 0 { uniform } else { hit / sum as f64 }
            });
        }
        self.for_hands(at, hands, board, out, |stored| {
            let (mut hit, mut sum) = (0u32, 0u32);
            for i in 0..n {
                let q = stored[i] as u32;
                sum += q;
                if mask[i] {
                    hit += q;
                }
            }
            if sum == 0 {
                uniform
            } else {
                hit as f64 / sum as f64
            }
        });
    }
}
