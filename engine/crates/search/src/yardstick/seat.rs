//! The yardstick in its seat: when it thinks, about what, and what it believes ([`crate::yardstick`]).

use std::sync::atomic::{AtomicU64, Ordering::Relaxed};
use std::sync::{Arc, Mutex};
use std::time::Instant;

use abstract_game::Bucketer;
use blueprint::{Buckets, TableBlueprint};
use lbr::{ActionProbs, PublicState, Strategy as Plays};
use nlhe::{Action, Card, State, Street};

use super::beyond::Beyond;
use super::solver::{How, Solver, Strategy};
use crate::agent::{extras_for, row_probs, Bounded};
use crate::anchor::known;
use crate::cards::{blocked, card_mask, combo_cards, combo_index, mix, NUM_COMBOS};
use crate::floor;
use crate::live::LeafWorker;
use crate::multi::ladder::choose;
use crate::multi::tree::{DepthRule, Kind, MultiTree};
use crate::quality::spots::on_tree;
use crate::real::{board_at, config, rebuild, street_start};
use crate::six::table_key;
use crate::solve::{self, solve_street_with, Extras, Inputs, LeafChoice, StreetSolve};
use crate::street::{find_action, pot_seats, Extra, Kind as StreetKind};
use crate::table::{ActionModel, TableRanges};
use crate::table_preflop::off_menu_by;

pub const PREFIX: &str = "yardstick:";

/// Solves and ranges kept. A hand needs a few.
const KEPT: usize = 64;

/// The solves of a pot of two, as the names of [`crate::over`] write them: those of our own searcher in
/// `docs/research/runs/search_road/PLAN.md`, so that the two think equally long.
const TWO: [(&str, &str); 4] = [("live", "98/16/s60"), ("live-turn", "48/400/s200"), ("stop", "0.004"), ("iters", "1000/1000/1000")];

#[derive(Clone, Debug)]
pub struct Settings {
    /// How a pot of two is solved after the flop is dealt.
    pub two: solve::Settings,
    /// Iterations on the flop, the turn and the river with three players and more. 0: the file plays there.
    pub many: [u32; 3],
    /// Before the flop. 0: never.
    pub before: u32,
    /// The last iteration is played, or the average: with two players after the flop, and everywhere else.
    pub last: [bool; 2],
    pub prune: f64,
    /// [`How::rare`].
    pub rare: f64,
    pub trigger: f64,
    /// Whether pots of two are thought through after the flop is dealt. Off: the file plays them.
    pub pairs: bool,
    /// The doubt: this share of every other player's hands is any hand, in solves with three and more. 0: none, by the recipe.
    pub blind: f64,
    /// The brake: a move that the file makes more rarely than this with the hand isn't played ([`known`]), three and more. 0: none, by the recipe.
    pub known: f64,
    /// The others' moves of a solved round are read by the file and not by the solve. By the recipe: no.
    pub by_file: bool,
    /// The brake rests wherever the file can't follow the hand ([`crate::anchor::Rule::unless_lost`]), and not only at other stacks than its own.
    pub unless_lost: bool,
}

impl Default for Settings {
    fn default() -> Settings {
        Settings::parse("").expect("the defaults are fine")
    }
}

impl Settings {
    /// Only flops and turns with three and more, by these many rounds, with the brake: what `many=` in an `over:` name asks for ([`crate::over`]).
    pub fn crowd(rounds: [u32; 2], known: f64, unless_lost: bool) -> Settings {
        Settings { pairs: false, many: [rounds[0], rounds[1], 0], before: 0, known, unless_lost, ..Settings::default() }
    }

    /// Reads the options of a name (what stands between [`PREFIX`] and `@`).
    pub fn parse(text: &str) -> Result<Settings, String> {
        let (mut many, mut before, mut last, mut prune, mut rare, mut trigger) = ([300; 3], 200, [true, false], 0.001, 0.1, 1.0);
        let (mut pairs, mut blind, mut brake, mut by_file) = (true, 0.0, 0.0, false);
        let mut two = TWO.map(|(k, v)| (k, v.to_string()));
        let mut seen = vec![];
        for option in text.split('&').filter(|o| !o.is_empty()) {
            let (key, value) = option.split_once('=').ok_or_else(|| format!("{option:?}: an option is KEY=VALUE"))?;
            if seen.contains(&key) {
                return Err(format!("{key}= is given twice"));
            }
            seen.push(key);
            if let Some(t) = two.iter_mut().find(|t| t.0 == key) {
                t.1 = value.to_string();
                continue;
            }
            let bad = || format!("{key}={value}: not a value it takes");
            let number = |ok: fn(f64) -> bool| value.parse::<f64>().ok().filter(|&x| x.is_finite() && ok(x)).ok_or_else(bad);
            match key {
                "many" if value == "off" => many = [0; 3],
                "many" => {
                    let v: Vec<u32> = value.split('/').map(|x| x.parse().ok()).collect::<Option<_>>().ok_or_else(bad)?;
                    many = v.try_into().map_err(|_| bad())?;
                }
                "before" => before = value.parse().map_err(|_| bad())?,
                "play" => {
                    let one = |x: &str| match x { "last" => Ok(true), "average" => Ok(false), _ => Err(bad()) };
                    let (a, b) = value.split_once('/').ok_or_else(bad)?;
                    last = [one(a)?, one(b)?];
                }
                "two" => pairs = match value { "on" => true, "off" => false, _ => return Err(bad()) },
                "read" => by_file = match value { "solve" => false, "file" => true, _ => return Err(bad()) },
                "blind" => blind = number(|x| x > 0.0 && x < 1.0)?,
                "known" => brake = number(|x| x > 0.0 && x < 1.0)?,
                "prune" => prune = number(|x| (0.0..1.0).contains(&x))?,
                "rare" => rare = number(|x| (0.0..1.0).contains(&x))?,
                "trigger" => trigger = number(|x| x >= 0.0)?,
                _ => return Err(format!("{key}=: the options are live, live-turn, stop, iters, many, before, play, prune, rare, trigger, two, blind, known, read")),
            }
        }
        // `live-turn=end`: the turn is solved to the end of the hand.
        let options: Vec<String> = two.iter().filter(|(k, v)| (*k, v.as_str()) != ("live-turn", "end")).map(|(k, v)| format!("{k}={v}")).collect();
        let mut two = crate::over::Named::parse(&format!("streets=flop+turn+river&{}@", options.join("&")))?.settings;
        two.play = if last[0] { solve::Play::Final } else { solve::Play::Average };
        two.leaf_choice = LeafChoice::Both;
        two.prune = prune;
        Ok(Settings { two, many, before, last, prune, rare, trigger, pairs, blind, known: brake, by_file, unless_lost: false })
    }
}

/// A round, thought through.
pub enum Solved {
    /// Two players after the flop is dealt: by the solvers our own searcher uses.
    Two(StreetSolve),
    /// Everything else: by [`super::solver`].
    More(More),
}

pub struct More {
    pub tree: MultiTree,
    pub average: Strategy,
    pub last: Strategy,
    /// Leaves whose betting the file can't follow, and all of them.
    pub lost: [usize; 2],
    pub ms: f64,
}

impl Solved {
    fn walk(&self, moves: &[Action]) -> Option<usize> {
        match self {
            Solved::Two(s) => s.tree.walk(moves).ok(),
            Solved::More(s) => s.tree.walk(moves).ok().map(|at| at as usize),
        }
    }

    /// Who decides at a place in the tree.
    fn seat(&self, at: usize) -> Option<usize> {
        match self {
            Solved::Two(s) => match &s.tree.nodes[at].kind {
                StreetKind::Decision { player, .. } => Some(s.tree.seats[*player]),
                _ => None,
            },
            Solved::More(s) => (s.tree.node(at as u32).kind == Kind::Decision).then(|| s.tree.node(at as u32).seat as usize),
        }
    }

    fn state(&self, at: usize) -> &State {
        match self {
            Solved::Two(s) => &s.tree.nodes[at].state,
            Solved::More(s) => s.tree.state(at as u32),
        }
    }

    /// The moves at a place where somebody decides.
    fn actions(&self, at: usize) -> Vec<Action> {
        match self {
            Solved::Two(s) => match &s.tree.nodes[at].kind {
                StreetKind::Decision { actions, .. } => actions.clone(),
                _ => vec![],
            },
            Solved::More(s) => s.tree.actions(at as u32).collect(),
        }
    }

    fn next(&self, at: usize, i: usize) -> usize {
        match self {
            Solved::Two(s) => match &s.tree.nodes[at].kind {
                StreetKind::Decision { children, .. } => children[i],
                _ => unreachable!("somebody decides"),
            },
            Solved::More(s) => s.tree.child(at as u32, i) as usize,
        }
    }

    /// The chances of the moves with a hand, by its combo index, in the average or the last iteration. `None` for a hand the solve left out.
    fn row(&self, at: usize, combo: usize, last: bool) -> Option<Vec<f64>> {
        match self {
            Solved::Two(s) => {
                let StreetKind::Decision { player, actions, .. } = &s.tree.nodes[at].kind else { return None };
                let (i, n) = (s.position(*player, combo)?, actions.len());
                // The played strategy is the last iteration's when the average stands beside it.
                let rows = s.average.as_ref().filter(|_| !last).unwrap_or(&s.strategy);
                Some(rows[at][i * n..(i + 1) * n].iter().map(|&x| x as f64).collect())
            }
            Solved::More(s) => (if last { &s.last } else { &s.average }).row(at as u32, s.tree.node(at as u32).seat as usize, combo),
        }
    }
}

/// What [`Yardstick::judge`] finds.
#[derive(Clone, Debug)]
pub struct Judged {
    /// Chips in the middle when the decision comes, players when the round began, moves.
    pub pot: f64,
    pub players: usize,
    pub moves: usize,
    /// Given up in chips against the best move, a decision: by the long solve itself, by the file, then by each of the others.
    pub lost: Vec<f64>,
    /// The long solve's milliseconds.
    pub ms: f64,
}

/// A round to solve: where it starts in the history, its first state, and what is in it.
enum SetUp {
    Two(usize, State, Vec<Extra>),
    More(Box<(usize, State, MultiTree, Vec<Extra>, usize)>),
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

pub struct Yardstick<B = Arc<Buckets>> {
    pub file: Arc<TableBlueprint<B>>,
    pub settings: Settings,
    kept: Arc<Kept>,
    tally: Tally,
    /// Who reads the moves before the flop, if not the file: a patch answers there ([`Yardstick::reading`]).
    first: Option<Arc<dyn ActionModel + Send + Sync>>,
}

/// Solves and ranges that are done. Bots that differ only in the brake can share them ([`Yardstick::sharing`]).
pub struct Kept {
    solves: Mutex<Bounded<Option<Arc<Solved>>>>,
    ranges: Mutex<Bounded<Arc<TableRanges>>>,
}

impl Default for Kept {
    fn default() -> Kept {
        Kept { solves: Mutex::new(Bounded::new(KEPT)), ranges: Mutex::new(Bounded::new(KEPT)) }
    }
}

impl<B: Bucketer + Sync + Send + 'static> Yardstick<B> {
    pub fn new(file: Arc<TableBlueprint<B>>, settings: Settings) -> Yardstick<B> {
        Yardstick::sharing(file, settings, Arc::default())
    }

    /// One whose solves lie with those of others on the same file, whose settings may differ in nothing but [`Settings::known`]: that one only says
    /// what is played of a solve, so the same round is thought through once for all of them.
    pub fn sharing(file: Arc<TableBlueprint<B>>, settings: Settings, kept: Arc<Kept>) -> Yardstick<B> {
        Yardstick { file, settings, kept, tally: Tally::default(), first: None }
    }

    /// The same, with the moves before the flop read by `first`. It doesn't share its solves with one that reads them otherwise.
    pub fn reading(mut self, first: Arc<dyn ActionModel + Send + Sync>) -> Yardstick<B> {
        self.first = Some(first);
        self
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
            let start = street_start(history, street);
            let players = Self::at(public, start).active_mask().count_ones();
            let thinks = if players == 2 { self.settings.pairs } else { self.settings.many[street.index() - 1] > 0 };
            return thinks.then_some(start);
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
        self.solved_by(self.asks(public), public, street, len)
    }

    /// Whose solves and ranges these are. By the recipe they are everybody's alike; only the doubt and `read=file` know who asks.
    fn asks(&self, public: &PublicState<'_>) -> Option<usize> {
        if self.settings.blind > 0.0 || self.settings.by_file { public.current_player() } else { None }
    }

    fn solved_by(&self, me: Option<usize>, public: &PublicState<'_>, street: Street, len: usize) -> Option<Arc<Solved>> {
        self.solved_with(me, public, street, len, &[])
    }

    /// The same, with these bets at its last place in the tree too.
    fn solved_with(&self, me: Option<usize>, public: &PublicState<'_>, street: Street, len: usize, also: &[Action]) -> Option<Arc<Solved>> {
        let (from, start, tree, extras, players) = match self.set_up(public, street, len, also)? {
            SetUp::Two(from, start, extras) => return self.kept(me, public, from, street, &extras, |bot, _| bot.solve_two(me, public, street, &start, extras.clone())),
            SetUp::More(x) => *x,
        };
        self.kept(me, public, from, street, &extras, |bot, key| bot.solve(me, public, street, &start, tree, players, key))
    }

    /// What there is to solve.
    fn set_up(&self, public: &PublicState<'_>, street: Street, len: usize, also: &[Action]) -> Option<SetUp> {
        let from = self.root(public, street)?;
        let start = Self::at(public, from);
        if start.is_terminal() || start.current_player().is_none() || start.street() != street {
            return None;
        }
        let moves: Vec<Action> = public.history()[from..len.max(from)].iter().map(|m| m.action).collect();
        let players = start.active_mask().count_ones() as usize;
        if players == 2 && street != Street::Preflop {
            let extras = extras_for(&start, self.file.game().menus(), vec![], &moves)?;
            return Some(SetUp::Two(from, start, extras));
        }
        let mut extras: Vec<Extra> = vec![];
        let tree = loop {
            let tree = self.tree(&start, players, &extras);
            match tree.walk(&moves) {
                Ok(at) => {
                    let here: Vec<Action> = tree.actions(at).collect();
                    match also.iter().find(|&&a| find_action(tree.state(at), &here, a).is_none()) {
                        None => break tree,
                        Some(&action) => {
                            let extra = Extra { path: self.path(&tree, &moves)?, action };
                            if extras.contains(&extra) {
                                return None;
                            }
                            extras.push(extra);
                        }
                    }
                }
                Err(k) => {
                    let extra = Extra { path: self.path(&tree, &moves[..k])?, action: moves[k] };
                    if extras.contains(&extra) {
                        return None;
                    }
                    extras.push(extra);
                }
            }
        };
        Some(SetUp::More(Box::new((from, start, tree, extras, players))))
    }

    /// The solve of a round with these bets added, made if it isn't there yet.
    fn kept(&self, me: Option<usize>, public: &PublicState<'_>, from: usize, street: Street, extras: &[Extra], make: impl FnOnce(&Self, &str) -> Option<Solved>) -> Option<Arc<Solved>> {
        let mut key = table_key(public, from, street);
        me.iter().for_each(|m| key.push_str(&format!("by{m}")));
        extras.iter().for_each(|e| key.push_str(&format!("+{:?}{}", e.path, e.action)));
        if let Some(s) = self.kept.solves.lock().unwrap().get(&key) {
            return s;
        }
        let made = make(self, &key).map(Arc::new);
        self.kept.solves.lock().unwrap().insert(key, made.clone());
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

    fn tree(&self, start: &State, players: usize, extras: &[Extra]) -> MultiTree {
        match start.street() {
            Street::Preflop => MultiTree::build(start, self.file.game().menus(), extras, DepthRule { next_card: true, raises: None }),
            street => choose(start, extras, DepthRule::for_round(street, players)).tree,
        }
    }

    fn solve_two(&self, me: Option<usize>, public: &PublicState<'_>, street: Street, start: &State, extras: Vec<Extra>) -> Option<Solved> {
        let ranges = self.ranges_by(me, public, street);
        let seats = pot_seats(start);
        let weights = [ranges.seat(seats[0]), ranges.seat(seats[1])];
        // Both pick a way to play on, so it makes no difference who asks.
        let inputs = Inputs { start, board: board_at(public.board(), street), weights, extras, frozen: vec![], searcher: 0 };
        let live = Extras { live: Some(&*self.file), ..Extras::default() };
        let solved = solve_street_with(&*self.file, None, &live, self.file.game().menus(), &self.settings.two, &inputs, None).ok()?;
        self.tally(street, 0, solved.ms, [solved.equity_leaves, solved.table_leaves + solved.equity_leaves]);
        Some(Solved::Two(solved))
    }

    fn solve(&self, me: Option<usize>, public: &PublicState<'_>, street: Street, start: &State, tree: MultiTree, players: usize, key: &str) -> Option<Solved> {
        let from = Instant::now();
        let board = board_at(public.board(), street);
        let by_seat = self.start_hands(me, public, street, players);
        let seats = (0..start.num_players()).filter(|&s| !start.is_folded(s)).collect();
        let beyond = (tree.leaves() > 0).then(|| Beyond::new(&*self.file, start.committed(), seats));
        let how = self.how(street, key);
        let mut solver = Solver::new(&tree, board, &by_seat, self.file.game().bucketer(), beyond, how)?;
        solver.run();
        let (average, last) = (solver.strategy(true), solver.strategy(false));
        let lost = [solver.lost(), tree.leaves()];
        drop(solver);
        let ms = from.elapsed().as_secs_f64() * 1000.0;
        self.tally(street, usize::from(players > 2), ms, lost);
        Some(Solved::More(More { tree, average, last, lost, ms }))
    }

    /// The judge of a decision with three and more: what the ways to play here give up against a long solve of the round by these settings
    /// (`docs/research/runs/three_in/README.md`). Every hand that the file can hold here counts by its chance. `None` where nothing is solved.
    pub fn judge(&self, public: &PublicState<'_>, boards: u32, others: &[&Yardstick<B>]) -> Option<Judged> {
        let (street, len) = (public.street(), public.history().len());
        // The file's own moves here have to be in the tree, or it would be judged by moves that it doesn't make.
        let mut also: Vec<Action> = Vec::new();
        let here = Self::at(public, len);
        self.file.game().menus().actions(&here, &mut also);
        also.retain(|&a| here.legal_actions().allows(a));
        let SetUp::More(x) = self.set_up(public, street, len, &also)? else { return None };
        let (from, start, tree, _, players) = *x;
        let me = self.asks(public);
        let by_seat = self.start_hands(me, public, street, players);
        let moves: Vec<Action> = public.history()[from..].iter().map(|m| m.action).collect();
        let node = tree.walk(&moves).ok()?;
        let seats = (0..start.num_players()).filter(|&s| !start.is_folded(s)).collect();
        let beyond = (tree.leaves() > 0).then(|| Beyond::new(&*self.file, start.committed(), seats));
        let clock = Instant::now();
        let key = format!("{}j{}", table_key(public, from, street), self.settings.many[street.index() - 1]);
        let mut solver = Solver::new(&tree, board_at(public.board(), street), &by_seat, self.file.game().bucketer(), beyond, self.how(street, &key))?;
        solver.run();
        let ms = clock.elapsed().as_secs_f64() * 1000.0;
        let long = solver.strategy(true);
        let halves = [(); 2].map(|_| solver.moves_worth(node, boards.div_ceil(2)));
        let holder = &solver.holders[halves[0].0];
        let actions: Vec<Action> = tree.actions(node).collect();
        // What the file holds here, by its own moves alone.
        let mut own = TableRanges::uniform(public.num_players());
        self.read(public, 0..len, &mut own);
        let n = actions.len();
        let hands: Vec<(usize, usize, f64)> = holder.combos.iter().enumerate().filter(|x| (*x.1 as usize) < NUM_COMBOS).filter_map(|(i, &c)| {
            let c = c as usize;
            let w = own.seat(holder.seat)[c];
            (w > 0.0 && halves.iter().all(|h| h.2[i] > 0.0)).then_some((i, c, w))
        }).collect();
        let their: Vec<Option<(Arc<Solved>, usize)>> = others.iter().map(|o| o.solved_with(o.asks(public), public, street, len, &also).and_then(|s| Some((Arc::clone(&s), s.walk(&moves)?)))).collect();
        let mut out = Judged { pot: public.pot() as f64, players, lost: vec![0.0; 2 + others.len()], ms, moves: n };
        let mut all = 0.0;
        for &(i, c, w) in &hands {
            let mut rows = vec![long.row(node, holder.seat, c).unwrap_or_else(|| self.file_row(public, &actions, c)), self.file_row(public, &actions, c)];
            for (o, t) in others.iter().zip(&their) {
                rows.push(t.as_ref().and_then(|(s, at)| (s.actions(*at) == actions).then(|| o.played(public, s, *at, c))?)
                    .map_or_else(|| self.file_row(public, &actions, c), |r| r.iter().map(|&x| x as f64).collect()));
            }
            // The best move is chosen on the boards of one half and paid by the other's.
            for h in 0..2 {
                let (choose, pay) = (&halves[h], &halves[1 - h]);
                let best = (0..n).max_by(|&a, &b| choose.1[a][i].total_cmp(&choose.1[b][i])).expect("a move");
                for (lost, row) in out.lost.iter_mut().zip(&rows) {
                    *lost += w * (pay.1[best][i] - (0..n).map(|a| row[a] * pay.1[a][i]).sum::<f64>());
                }
                all += w * pay.2[i];
            }
        }
        if all <= 0.0 {
            return None;
        }
        out.lost.iter_mut().for_each(|x| *x /= all);
        Some(out)
    }

    fn how(&self, street: Street, key: &str) -> How {
        How {
            iterations: if street == Street::Preflop { self.settings.before } else { self.settings.many[street.index() - 1] },
            prune: self.settings.prune,
            rare: self.settings.rare as f32,
            seed: key.bytes().fold(0x7961_7264, |h, b| mix(h ^ b as u64)),
        }
    }

    /// The hands that a solve starts from, by seat, the doubt laid in.
    fn start_hands(&self, me: Option<usize>, public: &PublicState<'_>, street: Street, players: usize) -> Vec<Vec<f64>> {
        let (ranges, board) = (self.ranges_by(me, public, street), card_mask(board_at(public.board(), street)));
        let mut hands: Vec<Vec<f64>> = (0..ranges.players()).map(|s| ranges.seat(s).to_vec()).collect();
        if let Some(me) = me.filter(|_| self.settings.blind > 0.0 && players > 2) {
            for (_, w) in hands.iter_mut().enumerate().filter(|x| x.0 != me) {
                floor::prune(w, board, self.settings.prune);
                floor::apply(w, &floor::uniform(), board, self.settings.blind);
            }
        }
        hands
    }

    fn tally(&self, street: Street, more: usize, ms: f64, lost: [usize; 2]) {
        self.tally.solves[street.index()][more].fetch_add(1, Relaxed);
        self.tally.ms[street.index()][more].fetch_add(ms as u64, Relaxed);
        self.tally.lost.fetch_add(lost[0] as u64, Relaxed);
        self.tally.leaves.fetch_add(lost[1] as u64, Relaxed);
    }

    /// What everybody can hold where the solve of `street` starts.
    pub fn ranges(&self, public: &PublicState<'_>, street: Street) -> Arc<TableRanges> {
        self.ranges_by(self.asks(public), public, street)
    }

    fn ranges_by(&self, me: Option<usize>, public: &PublicState<'_>, street: Street) -> Arc<TableRanges> {
        let to = self.root(public, street).unwrap_or_else(|| street_start(public.history(), street));
        let before = match street {
            Street::Preflop | Street::Flop => Street::Preflop,
            Street::Turn => Street::Flop,
            Street::River => Street::Turn,
        };
        let key = table_key(public, to, before) + if street == Street::Preflop { "p" } else { "" } + &me.map_or(String::new(), |m| format!("by{m}"));
        if let Some(r) = self.kept.ranges.lock().unwrap().get(&key) {
            return r;
        }
        let mut out = if street == Street::Preflop {
            let mut out = TableRanges::uniform(public.num_players());
            self.read(public, 0..to, &mut out);
            out
        } else {
            let root = self.root(public, before);
            let solved = root.and_then(|_| self.solved_by(me, public, before, to));
            let mut out = match before {
                // Nothing was solved there: the file from the first move on.
                Street::Preflop if root.is_none() => TableRanges::uniform(public.num_players()),
                _ => (*self.ranges_by(me, public, before)).clone(),
            };
            let from = root.unwrap_or(if before == Street::Preflop { 0 } else { street_start(public.history(), before) });
            match solved {
                Some(s) => {
                    let old = out.clone();
                    self.follow(public, &s, from..to, &mut out);
                    if let Some(me) = me.filter(|_| self.settings.by_file) {
                        let mut read = old;
                        self.read(public, from..to, &mut read);
                        read.seat_mut(me).copy_from_slice(out.seat(me));
                        out = read;
                    }
                }
                None => self.read(public, from..to, &mut out),
            }
            out
        };
        out.remove_cards(board_at(public.board(), before));
        let out = Arc::new(out);
        self.kept.ranges.lock().unwrap().insert(key, Arc::clone(&out));
        out
    }

    /// Moves read by the file.
    fn read(&self, public: &PublicState<'_>, moves: std::ops::Range<usize>, ranges: &mut TableRanges) {
        for i in moves {
            let before = Self::at(public, i);
            let first = self.first.as_deref().filter(|_| before.street() == Street::Preflop);
            ranges.update(&PublicState::new(&before), public.history()[i].action, first.map_or(&*self.file as &dyn ActionModel, |x| x));
        }
    }

    /// Moves of a solved round, read by its average. A move that no hand makes in it says nothing.
    fn follow(&self, public: &PublicState<'_>, solved: &Solved, moves: std::ops::Range<usize>, ranges: &mut TableRanges) {
        let mut at = 0;
        for m in &public.history()[moves] {
            let Some(i) = find_action(solved.state(at), &solved.actions(at), m.action) else { return };
            let seat = m.seat as usize;
            let old = ranges.seat(seat).to_vec();
            let new: Vec<f64> = (0..NUM_COMBOS)
                .map(|c| if old[c] > 0.0 { solved.row(at, c, false).map_or(0.0, |p| old[c] * p[i]) } else { 0.0 })
                .collect();
            if new.iter().sum::<f64>() > 0.0 {
                ranges.seat_mut(seat).copy_from_slice(&new);
            }
            at = solved.next(at, i);
        }
    }

    /// The solve that answers here, and the place in its tree.
    fn thought(&self, public: &PublicState<'_>) -> Option<(Arc<Solved>, usize)> {
        let street = public.street();
        let len = public.history().len();
        let from = self.root(public, street)?;
        let solved = self.solved(public, street, len)?;
        let moves: Vec<Action> = public.history()[from..].iter().map(|m| m.action).collect();
        let at = solved.walk(&moves)?;
        (solved.seat(at).is_some() && solved.seat(at) == public.current_player()).then_some((solved, at))
    }

    /// Whether it thinks for itself here.
    pub fn thinks(&self, public: &PublicState<'_>) -> bool {
        self.root(public, public.street()).is_some()
    }

    fn row(&self, solved: &Solved, at: usize, combo: usize) -> Option<Vec<f32>> {
        let last = self.settings.last[usize::from(matches!(solved, Solved::More(_)))];
        solved.row(at, combo, last).map(|r| r.into_iter().map(|x| x as f32).collect())
    }

    /// The row that is played: the solve's, held to the moves that the file knows. The brake is only for three and more. Where the file can't
    /// follow the hand it only checks and calls, and its silence holds nothing back at other stacks than its own, as in [`crate::over`].
    fn played(&self, public: &PublicState<'_>, solved: &Solved, at: usize, combo: usize) -> Option<Vec<f32>> {
        let mut row = self.row(solved, at, combo)?;
        let silent = || (self.settings.unless_lost || !self.file.own_stacks(public)) && !self.file.follows(public);
        if self.settings.known > 0.0 && matches!(solved, Solved::More(_)) && !silent() {
            let file = self.file_row(public, &solved.actions(at), combo);
            known(&mut row, &file, file.len(), self.settings.known);
        }
        Some(row)
    }

    /// The file's own chances here on these moves.
    fn file_row(&self, public: &PublicState<'_>, actions: &[Action], combo: usize) -> Vec<f64> {
        let mut probs = ActionProbs::new();
        self.file.action_probs(public, combo_cards(combo), &mut probs);
        let mut out = vec![0.0; actions.len()];
        on_tree(&probs, actions, &mut out);
        out
    }
}

impl<B: Bucketer + Sync + Send + 'static> crate::over::Crowd for Yardstick<B> {
    fn thinks_in(&self, public: &PublicState<'_>, street: Street) -> bool {
        self.root(public, street).is_some()
    }
}

impl<B: Bucketer + Sync + Send + 'static> Plays for Yardstick<B> {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        if let Some((solved, at)) = self.thought(public) {
            if let Some(row) = self.played(public, &solved, at, combo_index(hole[0], hole[1])) {
                if row_probs(&solved.actions(at), &row, public, out) {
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
        let actions = solved.actions(at);
        let mut probs = ActionProbs::new();
        let board = card_mask(public.board());
        for (&hand, o) in hands.iter().zip(out) {
            probs.clear();
            let c = combo_index(hand[0], hand[1]);
            let row = if blocked(c, board) { None } else { self.played(public, &solved, at, c) };
            if !row.is_some_and(|r| row_probs(&actions, &r, public, &mut probs)) {
                probs.clear();
                self.file.action_probs(public, hand, &mut probs);
            }
            *o = probs.prob(action);
        }
    }
}
