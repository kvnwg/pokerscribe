//! The yardstick in its seat: when it thinks, about what, and what it believes ([`crate::yardstick`]).

use std::sync::atomic::{AtomicU64, Ordering::Relaxed};
use std::sync::{Arc, Mutex};
use std::time::Instant;

use abstract_game::{Bucketer, Menus, Offers, TableMenus};
use blueprint::{Buckets, TableBlueprint};
use lbr::{ActionProbs, PublicState, Strategy as Plays};
use nlhe::{Action, Card, State, Street};

use super::beyond::Beyond;
use super::solver::{How, Solver, Strategy};
use crate::agent::{row_probs, Bounded};
use crate::cards::{blocked, card_mask, combo_index, mix, NUM_COMBOS};
use crate::multi::ladder::{choose, lists};
use crate::multi::tree::{DepthRule, Kind, MultiTree};
use crate::real::{board_at, config, rebuild, street_start};
use crate::six::table_key;
use crate::street::{find_action, Extra};
use crate::table::{ActionModel, TableRanges};
use crate::table_preflop::off_menu_by;

pub const PREFIX: &str = "yardstick:";

/// Most decision points of a flop solve that goes to the end of the hand.
const MOST: usize = 2_000;
/// Solves and ranges kept. A hand needs a few.
const KEPT: usize = 64;

#[derive(Clone, Debug, PartialEq)]
pub struct Settings {
    /// Iterations on the flop, the turn and the river, with two players and with more.
    pub two: [u32; 3],
    pub many: [u32; 3],
    /// Before the flop. 0: never.
    pub before: u32,
    pub times: f64,
    /// A flop with two players goes to the end of the hand.
    pub flop_to_end: bool,
    /// The last iteration is played, or the average.
    pub last: bool,
    pub prune: f64,
    pub trigger: f64,
}

impl Default for Settings {
    fn default() -> Settings {
        Settings { two: [500, 500, 300], many: [300, 300, 300], before: 200, times: 1.0, flop_to_end: true, last: true, prune: 0.001, trigger: 1.0 }
    }
}

impl Settings {
    /// Reads the options of a name (what stands between [`PREFIX`] and `@`).
    pub fn parse(text: &str) -> Result<Settings, String> {
        let mut s = Settings::default();
        let mut seen = vec![];
        for option in text.split('&').filter(|o| !o.is_empty()) {
            let (key, value) = option.split_once('=').ok_or_else(|| format!("{option:?}: an option is KEY=VALUE"))?;
            if seen.contains(&key) {
                return Err(format!("{key}= is given twice"));
            }
            seen.push(key);
            let bad = || format!("{key}={value}: not a value it takes");
            let three = || -> Result<[u32; 3], String> {
                let v: Vec<u32> = value.split('/').map(|x| x.parse().ok().filter(|&n| n > 0)).collect::<Option<_>>().ok_or_else(bad)?;
                v.try_into().map_err(|_| bad())
            };
            let number = |ok: fn(f64) -> bool| value.parse::<f64>().ok().filter(|&x| x.is_finite() && ok(x)).ok_or_else(bad);
            match key {
                "two" => s.two = three()?,
                "many" => s.many = three()?,
                "before" => s.before = value.parse().map_err(|_| bad())?,
                "times" => s.times = number(|x| x > 0.0)?,
                "flop" => s.flop_to_end = match value { "end" => true, "cut" => false, _ => return Err(bad()) },
                "play" => s.last = match value { "last" => true, "average" => false, _ => return Err(bad()) },
                "prune" => s.prune = number(|x| (0.0..1.0).contains(&x))?,
                "trigger" => s.trigger = number(|x| x >= 0.0)?,
                _ => return Err(format!("{key}=: the options are two, many, before, times, flop, play, prune, trigger")),
            }
        }
        Ok(s)
    }

    fn iterations(&self, street: Street, players: usize) -> u32 {
        let n = match (street, players) {
            (Street::Preflop, _) => self.before,
            (s, 2) => self.two[s.index() - 1],
            (s, _) => self.many[s.index() - 1],
        };
        ((n as f64 * self.times).round() as u32).max(1)
    }
}

/// A round, thought through.
pub struct Solved {
    pub tree: MultiTree,
    pub average: Strategy,
    pub last: Strategy,
    /// Leaves whose betting the file can't follow, and all of them.
    pub lost: [usize; 2],
    pub ms: f64,
}

/// What it did, for the reports.
#[derive(Clone, Copy, Debug, Default, PartialEq)]
pub struct Counts {
    /// Solves and their milliseconds, by street, with two players and with more.
    pub solves: [[u64; 2]; 4],
    pub ms: [[u64; 2]; 4],
    /// Questions it answered from a solve, and those where it should have thought but the file answered.
    pub thought: u64,
    pub fell_back: u64,
    /// Leaves the file can't follow, and all leaves.
    pub lost: u64,
    pub leaves: u64,
}

#[derive(Default)]
struct Tally {
    solves: [[AtomicU64; 2]; 4],
    ms: [[AtomicU64; 2]; 4],
    thought: AtomicU64,
    fell_back: AtomicU64,
    lost: AtomicU64,
    leaves: AtomicU64,
}

/// The file's bets in the round the solve starts in, a short list after it.
struct Rounds<'a> {
    first: Street,
    menus: &'a TableMenus,
    later: Option<Menus>,
}

impl Offers for Rounds<'_> {
    fn offer(&self, state: &State, out: &mut Vec<Action>) {
        match &self.later {
            Some(later) if state.street() != self.first => later.actions(state, out),
            _ => self.menus.actions(state, out),
        }
    }
}

/// The bets of the turn and the river in a flop solve that goes to the end, widest first; the first with at most [`MOST`] decision points
/// plays, else the last.
const LATER: [[&str; 2]; 4] = [["0.5,1,a/0.75,a/a", "0.5,1,a/a"], ["0.5,1,a/a", "0.75,a/a"], ["0.75,a/a", "0.75,a/a"], ["0.75,a/a", "a"]];

pub struct Yardstick<B = Arc<Buckets>> {
    pub file: Arc<TableBlueprint<B>>,
    pub settings: Settings,
    solves: Mutex<Bounded<Option<Arc<Solved>>>>,
    ranges: Mutex<Bounded<Arc<TableRanges>>>,
    tally: Tally,
}

impl<B: Bucketer + Sync + Send + 'static> Yardstick<B> {
    pub fn new(file: Arc<TableBlueprint<B>>, settings: Settings) -> Yardstick<B> {
        Yardstick { file, settings, solves: Mutex::new(Bounded::new(KEPT)), ranges: Mutex::new(Bounded::new(KEPT)), tally: Tally::default() }
    }

    pub fn counts(&self) -> Counts {
        let t = &self.tally;
        let grid = |g: &[[AtomicU64; 2]; 4]| std::array::from_fn(|s| std::array::from_fn(|m| g[s][m].load(Relaxed)));
        let one = |a: &AtomicU64| a.load(Relaxed);
        Counts { solves: grid(&t.solves), ms: grid(&t.ms), thought: one(&t.thought), fell_back: one(&t.fell_back), lost: one(&t.lost), leaves: one(&t.leaves) }
    }

    fn at(public: &PublicState<'_>, len: usize) -> State {
        rebuild(&config(public), &public.history()[..len], public.board())
    }

    /// Where the solve of `street` starts in the history, if that round is solved: the round's start, or before the flop the first moment at
    /// which a strange raise has been made and four or fewer are left.
    fn root(&self, public: &PublicState<'_>, street: Street) -> Option<usize> {
        let history = public.history();
        if street != Street::Preflop {
            return Some(street_start(history, street));
        }
        if self.settings.before == 0 {
            return None;
        }
        let end = street_start(history, Street::Flop);
        let mut state = Self::at(public, 0);
        let mut strange = false;
        let mut menu = Vec::new();
        for (i, m) in history[..end].iter().enumerate() {
            if strange && state.active_mask().count_ones() <= 4 {
                return Some(i);
            }
            if !strange && matches!(m.action, Action::RaiseTo(_)) {
                menu.clear();
                self.file.game().menus().actions(&state, &mut menu);
                strange = off_menu_by(&state, &menu, m.action, self.settings.trigger * state.big_blind() as f64);
            }
            state.apply(m.action).expect("the history is legal");
        }
        let goes_on = !state.is_terminal() && state.street() == Street::Preflop;
        (strange && goes_on && state.active_mask().count_ones() <= 4).then_some(end)
    }

    /// The solve of the round of `street` that knows its moves up to `len` moves of the history. `None` when the round isn't solved or somebody
    /// can't hold any hand.
    pub fn solved(&self, public: &PublicState<'_>, street: Street, len: usize) -> Option<Arc<Solved>> {
        let from = self.root(public, street)?;
        let start = Self::at(public, from);
        if start.is_terminal() || start.current_player().is_none() || start.street() != street {
            return None;
        }
        let moves: Vec<Action> = public.history()[from..len.max(from)].iter().map(|m| m.action).collect();
        let players = start.active_mask().count_ones() as usize;
        let mut extras: Vec<Extra> = vec![];
        let tree = loop {
            let tree = self.tree(&start, players, &extras);
            match tree.walk(&moves) {
                Ok(_) => break tree,
                Err(k) => {
                    let extra = Extra { path: self.path(&tree, &moves[..k])?, action: moves[k] };
                    if extras.contains(&extra) {
                        return None;
                    }
                    extras.push(extra);
                }
            }
        };
        let mut key = table_key(public, from, street);
        extras.iter().for_each(|e| key.push_str(&format!("+{:?}{}", e.path, e.action)));
        if let Some(s) = self.solves.lock().unwrap().get(&key) {
            return s;
        }
        let made = self.solve(public, street, &start, tree, players, &key).map(Arc::new);
        self.solves.lock().unwrap().insert(key, made.clone());
        made
    }

    /// The tree's own names for real moves that are in it.
    fn path(&self, tree: &MultiTree, moves: &[Action]) -> Option<Vec<Action>> {
        let mut at = 0;
        let mut out = vec![];
        for &m in moves {
            let here: Vec<Action> = tree.actions(at).collect();
            let i = find_action(tree.state(at), &here, m)?;
            out.push(here[i]);
            at = tree.child(at, i);
        }
        Some(out)
    }

    /// The tree a round is thought through on.
    pub fn tree(&self, start: &State, players: usize, extras: &[Extra]) -> MultiTree {
        let street = start.street();
        let menus = self.file.game().menus();
        let cut = DepthRule { next_card: true, raises: None };
        match (street, players) {
            (Street::Preflop, _) => MultiTree::build(start, menus, extras, cut),
            (Street::Flop, 2) if !self.settings.flop_to_end => MultiTree::build(start, menus, extras, cut),
            (Street::Flop, 2) => {
                let with = |[turn, river]: [&str; 2]| Rounds {
                    first: street,
                    menus,
                    later: Some(Menus { streets: [vec![], vec![], lists(turn), lists(river)], limp: false }),
                };
                LATER
                    .iter()
                    .find_map(|&l| MultiTree::build_capped(start, &with(l), extras, DepthRule::END, MOST))
                    .unwrap_or_else(|| MultiTree::build(start, &with(LATER[LATER.len() - 1]), extras, DepthRule::END))
            }
            (_, 2) => MultiTree::build(start, menus, extras, DepthRule::END),
            _ => choose(start, extras, DepthRule::for_round(street, players)).tree,
        }
    }

    fn solve(&self, public: &PublicState<'_>, street: Street, start: &State, tree: MultiTree, players: usize, key: &str) -> Option<Solved> {
        let from = Instant::now();
        let ranges = self.ranges(public, street);
        let board = board_at(public.board(), street);
        let by_seat: Vec<Vec<f64>> = (0..start.num_players()).map(|s| ranges.seat(s).to_vec()).collect();
        let seats = (0..start.num_players()).filter(|&s| !start.is_folded(s)).collect();
        let beyond = (tree.leaves() > 0).then(|| Beyond::new(&*self.file, start.committed(), seats));
        let how = How {
            iterations: self.settings.iterations(street, players),
            prune: self.settings.prune,
            draw_later: false,
            seed: key.bytes().fold(0x7961_7264, |h, b| mix(h ^ b as u64)),
        };
        let mut solver = Solver::new(&tree, board, &by_seat, self.file.game().bucketer(), beyond, how)?;
        solver.run();
        let (average, last) = (solver.strategy(true), solver.strategy(false));
        let lost = [solver.lost(), tree.leaves()];
        drop(solver);
        let ms = from.elapsed().as_secs_f64() * 1000.0;
        let more = usize::from(players > 2);
        self.tally.solves[street.index()][more].fetch_add(1, Relaxed);
        self.tally.ms[street.index()][more].fetch_add(ms as u64, Relaxed);
        self.tally.lost.fetch_add(lost[0] as u64, Relaxed);
        self.tally.leaves.fetch_add(lost[1] as u64, Relaxed);
        Some(Solved { tree, average, last, lost, ms })
    }

    /// What everybody can hold where the solve of `street` starts.
    pub fn ranges(&self, public: &PublicState<'_>, street: Street) -> Arc<TableRanges> {
        let to = self.root(public, street).unwrap_or_else(|| street_start(public.history(), street));
        let before = match street {
            Street::Preflop | Street::Flop => Street::Preflop,
            Street::Turn => Street::Flop,
            Street::River => Street::Turn,
        };
        let key = table_key(public, to, before) + if street == Street::Preflop { "p" } else { "" };
        if let Some(r) = self.ranges.lock().unwrap().get(&key) {
            return r;
        }
        let mut out = if street == Street::Preflop {
            let mut out = TableRanges::uniform(public.num_players());
            self.read(public, 0..to, &mut out);
            out
        } else {
            let root = self.root(public, before);
            let solved = root.and_then(|_| self.solved(public, before, to));
            let mut out = match before {
                // Nothing was solved there: the file from the first move on.
                Street::Preflop if root.is_none() => TableRanges::uniform(public.num_players()),
                _ => (*self.ranges(public, before)).clone(),
            };
            let from = root.unwrap_or(0);
            match solved {
                Some(s) => self.follow(public, &s, from..to, &mut out),
                None => self.read(public, from..to, &mut out),
            }
            out
        };
        out.remove_cards(board_at(public.board(), before));
        let out = Arc::new(out);
        self.ranges.lock().unwrap().insert(key, Arc::clone(&out));
        out
    }

    /// Moves read by the file.
    fn read(&self, public: &PublicState<'_>, moves: std::ops::Range<usize>, ranges: &mut TableRanges) {
        for i in moves {
            let before = Self::at(public, i);
            ranges.update(&PublicState::new(&before), public.history()[i].action, &*self.file as &dyn ActionModel);
        }
    }

    /// Moves of a solved round, read by its average. A move that no hand makes in it says nothing.
    fn follow(&self, public: &PublicState<'_>, solved: &Solved, moves: std::ops::Range<usize>, ranges: &mut TableRanges) {
        let mut at = 0;
        for m in &public.history()[moves] {
            let tree = &solved.tree;
            let here: Vec<Action> = tree.actions(at).collect();
            let Some(i) = find_action(tree.state(at), &here, m.action) else { return };
            let seat = m.seat as usize;
            let old = ranges.seat(seat).to_vec();
            let new: Vec<f64> = (0..NUM_COMBOS)
                .map(|c| if old[c] > 0.0 { solved.average.row(at, seat, c).map_or(0.0, |p| old[c] * p[i]) } else { 0.0 })
                .collect();
            if new.iter().sum::<f64>() > 0.0 {
                ranges.seat_mut(seat).copy_from_slice(&new);
            }
            at = tree.child(at, i);
        }
    }

    /// The solve that answers here, and the place in its tree.
    fn thought(&self, public: &PublicState<'_>) -> Option<(Arc<Solved>, u32)> {
        let street = public.street();
        let len = public.history().len();
        let from = self.root(public, street)?;
        let solved = self.solved(public, street, len)?;
        let moves: Vec<Action> = public.history()[from..].iter().map(|m| m.action).collect();
        let at = solved.tree.walk(&moves).ok()?;
        let node = solved.tree.node(at);
        (node.kind == Kind::Decision && Some(node.seat as usize) == public.current_player()).then_some((solved, at))
    }

    /// Whether it thinks for itself here.
    pub fn thinks(&self, public: &PublicState<'_>) -> bool {
        self.root(public, public.street()).is_some()
    }

    fn row(&self, solved: &Solved, at: u32, seat: usize, combo: usize) -> Option<Vec<f32>> {
        let by = if self.settings.last { &solved.last } else { &solved.average };
        by.row(at, seat, combo).map(|r| r.into_iter().map(|x| x as f32).collect())
    }
}

impl<B: Bucketer + Sync + Send + 'static> Plays for Yardstick<B> {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        if let Some((solved, at)) = self.thought(public) {
            let seat = public.current_player().expect("somebody acts");
            if let Some(row) = self.row(&solved, at, seat, combo_index(hole[0], hole[1])) {
                let actions: Vec<Action> = solved.tree.actions(at).collect();
                if row_probs(&actions, &row, public, out) {
                    self.tally.thought.fetch_add(1, Relaxed);
                    return;
                }
            }
        }
        if self.thinks(public) {
            self.tally.fell_back.fetch_add(1, Relaxed);
        }
        out.clear();
        self.file.action_probs(public, hole, out);
    }

    fn action_prob_for_range(&self, public: &PublicState<'_>, action: Action, hands: &[[Card; 2]], out: &mut [f64]) {
        let Some((solved, at)) = self.thought(public) else {
            return self.file.action_prob_for_range(public, action, hands, out);
        };
        let seat = public.current_player().expect("somebody acts");
        let actions: Vec<Action> = solved.tree.actions(at).collect();
        let mut probs = ActionProbs::new();
        let board = card_mask(public.board());
        for (&hand, o) in hands.iter().zip(out) {
            probs.clear();
            let c = combo_index(hand[0], hand[1]);
            let row = if blocked(c, board) { None } else { self.row(&solved, at, seat, c) };
            if !row.is_some_and(|r| row_probs(&actions, &r, public, &mut probs)) {
                probs.clear();
                self.file.action_probs(public, hand, &mut probs);
            }
            *o = probs.prob(action);
        }
    }
}
