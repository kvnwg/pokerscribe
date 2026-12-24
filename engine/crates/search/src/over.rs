//! Search over any strategy: [`Over`] plays a [`Strategy`] and searches the river, or the turn and the river, of
//! pots of two on top of it. [`crate::six::Search6`] does the same for our own files, and more. This one asks nothing of
//! the strategy but what every [`Strategy`] gives, so a file of another program can have search as well
//! (`docs/research/runs/search_next/streets/PAPER.md`, "What search asks of a file").
//!
//! - **What it needs**: the strategy, for its own play and for the ranges, and a table menu, for the bets a solve
//!   offers ([`Offers`]). Bets that were really made are added. No tree, no card groups and no leaf tables: a turn or river
//!   solve goes to the end of the hand with every real card. That is why there is no flop here.
//! - **What it does** is Phase 7's search as [`crate::six::Search6`] plays it: the round solved from its start with both
//!   ranges, solved again when somebody bets what isn't in it, its own earlier decisions of the round frozen. On one of our own
//!   files, with that file's menu, it plays the same as `Search6` with the same streets, digit for digit
//!   (`tests/over.rs`).
//! - **The ranges**: every move of the others is read by the strategy, and so are its own in the rounds that weren't
//!   searched. A raise that the strategy never makes itself has no chance in it, so it is read as a mix of its two nearest raises
//!   ([`nearest`]). A strategy with a reading of its own can bring it ([`Over::read_by`]).
//! - Pots of three or more, the flop and the play before it are the strategy's.
//!
//! By name ([`Named`], `search::agents`): `over:OPTIONS@NAME`, NAME any agent that can say its chances, OPTIONS
//! `KEY=VALUE` joined by `&`:
//!
//! - `streets=river` or `streets=turn+river` (it must be given);
//! - `iters=T/R`: the iteration caps of a turn and a river solve (default 300/1000);
//! - `blind=SHARE`: the blind share in the others' ranges (default none; the search page's choice is 0.2);
//! - `menu=NAME`: the table menu of a solve's bets (default the file's own for one of our files, else `six-lean`).
//!
//! `over:streets=river&blind=0.2@blueprint:FILE?tables=DIR` is `search6:FILE?tables=DIR&streets=river&blind=0.2`.

use std::collections::BTreeSet;
use std::sync::atomic::{AtomicU64, Ordering::Relaxed};
use std::sync::{Arc, Mutex};

use abstract_game::Offers;
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, Chips, Street};

use crate::agent::{extras_for, plan_probs, Bounded, Plan, CACHE_ENTRIES};
use crate::cards::{card_mask, combo_index};
use crate::floor;
use crate::quality::rest::{by_hand, Moves};
use crate::real::{board_at, config, rebuild, street_start};
use crate::six::{previous, table_key, Limit, SixSettings};
use crate::solve::{solve_late_street, Extras, Inputs, Settings, StreetSolve};
use crate::street::{find_action, player_of, pot_seats, Extra, Kind};
use crate::table::{ActionModel, RoundRoot, TableRanges};

pub const PREFIX: &str = "over:";

/// What a name `over:OPTIONS@NAME` asks for.
#[derive(Clone, Debug)]
pub struct Named {
    pub turn: bool,
    pub settings: Settings,
    /// The menu, when one is named.
    pub menu: Option<String>,
    /// The strategy's own name.
    pub base: String,
}

impl Named {
    /// Reads what follows [`PREFIX`].
    pub fn parse(rest: &str) -> Result<Named, String> {
        let (options, base) = rest.split_once('@').ok_or("over:OPTIONS@NAME, NAME the strategy to search on")?;
        let (mut turn, mut settings, mut menu, mut seen) = (None, SixSettings::gate().two, None, Vec::new());
        for option in options.split('&') {
            let (key, value) = option.split_once('=').ok_or_else(|| format!("{option:?}: an option is KEY=VALUE"))?;
            if seen.contains(&key) {
                return Err(format!("{key}= is given twice"));
            }
            seen.push(key);
            match key {
                "streets" => {
                    turn = Some(match value {
                        "river" => false,
                        "turn+river" => true,
                        _ => return Err(format!("streets={value}: river or turn+river")),
                    })
                }
                "iters" => {
                    let caps = value.split_once('/').and_then(|(t, r)| Some((t.parse::<u32>().ok()?, r.parse::<u32>().ok()?)));
                    (settings.turn_iterations, settings.river_iterations) =
                        caps.filter(|&(t, r)| t > 0 && r > 0).ok_or_else(|| format!("iters={value}: two numbers, TURN/RIVER"))?;
                }
                "blind" => {
                    settings.blind = value.parse().map_err(|_| format!("blind={value}: a share, such as 0.2"))?;
                    settings.check_blind()?;
                }
                "menu" => menu = Some(value.to_string()),
                _ => return Err(format!("{key}=: the options are streets, iters, blind and menu")),
            }
        }
        let turn = turn.ok_or("streets= is needed: river or turn+river")?;
        Ok(Named { turn, settings, menu, base: base.to_string() })
    }
}

/// The solves its cache keeps, as `Search6`'s.
const SOLVES: usize = 1024;

/// How often it searched, and what became of it ([`Over::counts`]).
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq)]
pub struct Counts {
    pub decisions: u64,
    /// Decisions played from a solve.
    pub searched: u64,
    pub solves: u64,
    /// Decisions of a searched round the strategy played: the solve failed or was cut short, or left the hand out.
    pub left: u64,
}

struct Caches {
    ranges: Bounded<Arc<TableRanges>>,
    solves: Bounded<Arc<StreetSolve>>,
    /// Decisions whose solve was cut short: the rest of the round is the strategy's.
    short: Bounded<bool>,
}

/// A strategy with search on top ([module](self)).
pub struct Over<S: ?Sized> {
    base: Arc<S>,
    menus: Arc<dyn Offers + Send + Sync>,
    settings: Settings,
    limit: Limit,
    turn: bool,
    reader: Option<Arc<dyn ActionModel + Send + Sync>>,
    /// The ranges every solve starts from, in place of its own ([`Over::beside`]).
    given: Option<Arc<TableRanges>>,
    caches: Mutex<Caches>,
    asked: [AtomicU64; 4],
}

impl<S: Strategy + Send + Sync + ?Sized> Over<S> {
    /// `base` with the river searched, and the turn too if `turn`. `menus` are the bets a solve offers.
    pub fn new(base: Arc<S>, menus: Arc<dyn Offers + Send + Sync>, settings: Settings, limit: Limit, turn: bool) -> Result<Over<S>, String> {
        settings.check_blind()?;
        settings.check_rake()?;
        if settings.grow.is_some() || settings.range_floor.is_some() {
            return Err("search over any strategy takes a fixed blind share, no growing one and no floor".into());
        }
        let caches = Caches { ranges: Bounded::new(CACHE_ENTRIES), solves: Bounded::new(SOLVES), short: Bounded::new(CACHE_ENTRIES) };
        Ok(Over { base, menus, settings, limit, turn, reader: None, given: None, caches: Mutex::new(caches), asked: Default::default() })
    }

    /// The same, with moves read by `reader` instead of [`nearest`].
    pub fn read_by(mut self, reader: Arc<dyn ActionModel + Send + Sync>) -> Over<S> {
        self.reader = Some(reader);
        self
    }

    /// The same searcher again, with nothing remembered, for looking at **one** river. With `given` its solves start from
    /// those chances of every seat's hands, not from its own reading: no guess and no blind share. Only for measuring
    /// what the guess costs ([`crate::quality::rest`]); at a table nobody knows them.
    pub fn beside(&self, given: Option<Arc<TableRanges>>) -> Over<S> {
        let caches = Caches { ranges: Bounded::new(CACHE_ENTRIES), solves: Bounded::new(SOLVES), short: Bounded::new(CACHE_ENTRIES) };
        Over {
            base: Arc::clone(&self.base),
            menus: Arc::clone(&self.menus),
            settings: self.settings.clone(),
            limit: self.limit,
            turn: self.turn && given.is_none(),
            reader: self.reader.clone(),
            given,
            caches: Mutex::new(caches),
            asked: Default::default(),
        }
    }

    /// The strategy it searches on.
    pub fn base(&self) -> &Arc<S> {
        &self.base
    }

    pub fn counts(&self) -> Counts {
        let [decisions, searched, solves, left] = [0, 1, 2, 3].map(|i: usize| self.asked[i].load(Relaxed));
        Counts { decisions, searched, solves, left }
    }

    /// Whether the round of `street` is searched: two players at its start, one of them still to act for chips.
    fn searches(&self, public: &PublicState<'_>, street: Street) -> bool {
        (street == Street::River || (self.turn && street == Street::Turn))
            && RoundRoot::at(public, street).is_some_and(|r| r.heads_up().is_some())
    }

    /// Every seat's weights at the start of `street`, for the searcher in seat `me`.
    fn ranges(&self, public: &PublicState<'_>, street: Street, me: usize) -> Arc<TableRanges> {
        let Some(prev) = previous(street) else {
            return Arc::new(TableRanges::uniform(public.num_players()));
        };
        let history = public.history();
        let (from, to) = (street_start(history, prev), street_start(history, street));
        let key = format!("R{me}|{}", table_key(public, to, street));
        if let Some(r) = self.caches.lock().unwrap().ranges.get(&key) {
            return r;
        }
        let mut r = (*self.ranges(public, prev, me)).clone();
        let own_by_solve = self.searches(public, prev);
        let mut state = rebuild(&config(public), &history[..from], public.board());
        for m in &history[from..to] {
            let before = PublicState::new(&state);
            let model: &dyn ActionModel = match &self.reader {
                _ if own_by_solve && m.seat as usize == me => &Own(self),
                Some(reader) => &**reader,
                None => &Nearest(&*self.base),
            };
            r.update(&before, m.action, model);
            state.apply(m.action).expect("the public history is legal in its own table");
        }
        r.remove_cards(board_at(public.board(), street));
        let r = Arc::new(r);
        self.caches.lock().unwrap().ranges.insert(key, Arc::clone(&r));
        r
    }

    /// The ranges a solve starts from: small weights cut, and the blind share in every other seat's.
    fn start_ranges(&self, public: &PublicState<'_>, street: Street, me: usize) -> Arc<TableRanges> {
        if let Some(given) = &self.given {
            return Arc::clone(given);
        }
        let tracked = self.ranges(public, street, me);
        if !self.settings.guesses() {
            return tracked;
        }
        let board = card_mask(board_at(public.board(), street));
        let mut mixed = (*tracked).clone();
        for seat in 0..mixed.players() {
            let w = mixed.seat_mut(seat);
            floor::prune(w, board, self.settings.prune);
            if seat != me {
                floor::apply(w, &floor::uniform(), board, self.settings.blind);
            }
        }
        Arc::new(mixed)
    }

    /// The solve that plays the decision at `public` and where in it that is, or `None`: the strategy plays it.
    fn plan(&self, public: &PublicState<'_>) -> Option<Plan> {
        let (me, street, history) = (public.current_player()?, public.street(), public.history());
        if !self.searches(public, street) {
            return None;
        }
        let start = street_start(history, street);
        let actions: Vec<Action> = history[start..].iter().map(|m| m.action).collect();
        let start_state = rebuild(&config(public), &history[..start], public.board());
        let seats = pot_seats(&start_state);
        let player = player_of(&start_state, me);
        // The searcher's decisions of the round so far, and this one: each has the solve it was played from.
        let mine = (0..actions.len()).filter(|&k| history[start + k].seat as usize == me).chain([actions.len()]);
        let mut last: Option<Arc<StreetSolve>> = None;
        let mut frozen: Vec<(Vec<Action>, Vec<f32>)> = Vec::new();
        for k in mine {
            let key = format!("S{me}|{}", table_key(public, start + k, street));
            let (kept, short) = {
                let c = self.caches.lock().unwrap();
                (c.solves.get(&key), c.short.get(&key).is_some())
            };
            if short {
                return None;
            }
            let solve = match (kept, &last) {
                (Some(s), _) => s,
                (None, Some(s)) if s.tree.walk(&actions[..k]).is_ok() => Arc::clone(s),
                _ => {
                    let extras: Vec<Extra> = last.as_ref().map(|s| s.extras.clone()).unwrap_or_default();
                    let extras = extras_for(&start_state, &*self.menus, extras, &actions[..k])?;
                    let ranges = self.start_ranges(public, street, me);
                    let inputs = Inputs {
                        start: &start_state,
                        board: board_at(public.board(), street),
                        weights: [ranges.seat(seats[0]), ranges.seat(seats[1])],
                        extras,
                        frozen: frozen.clone(),
                        searcher: player,
                    };
                    let bounded = Extras { bound: self.limit.bound(street, None), ..Extras::default() };
                    self.asked[2].fetch_add(1, Relaxed);
                    match solve_late_street(&*self.menus, &self.settings, &inputs, &bounded) {
                        Ok(s) => Arc::new(s),
                        Err(e) => {
                            if e.is_bound() {
                                self.caches.lock().unwrap().short.insert(key, true);
                            }
                            return None;
                        }
                    }
                }
            };
            self.caches.lock().unwrap().solves.insert(key, Arc::clone(&solve));
            if k < actions.len() {
                let node = solve.tree.walk(&actions[..k]).ok()?;
                frozen.push((solve.tree.nodes[node].path.clone(), solve.strategy[node].clone()));
            }
            last = Some(solve);
        }
        let solve = last?;
        let node = solve.tree.walk(&actions).ok()?;
        let mine = matches!(&solve.tree.nodes[node].kind, Kind::Decision { player: p, .. } if *p == player);
        mine.then_some(Plan { solve, node, player })
    }
}

/// The searcher's own moves in a round it searched, read by the solves it played them from.
struct Own<'a, S: ?Sized>(&'a Over<S>);

impl<S: Strategy + Send + Sync + ?Sized> ActionModel for Own<'_, S> {
    fn probs(&self, before: &PublicState<'_>, action: Action, hands: &[[Card; 2]], out: &mut [f64]) {
        let Some(plan) = self.0.plan(before) else {
            return match &self.0.reader {
                Some(reader) => reader.probs(before, action, hands, out),
                None => nearest(&*self.0.base, before, action, hands, out),
            };
        };
        let node = &plan.solve.tree.nodes[plan.node];
        let Kind::Decision { actions, .. } = &node.kind else { unreachable!("a plan is at a decision") };
        let at = find_action(&node.state, actions, action);
        for (hand, slot) in hands.iter().zip(out.iter_mut()) {
            let row = plan.solve.position(plan.player, combo_index(hand[0], hand[1])).map(|pos| plan.solve.row(plan.node, pos));
            *slot = at.and_then(|a| row.map(|r| r[a] as f64)).unwrap_or(0.0);
        }
    }
}

/// Moves read by [`nearest`].
struct Nearest<'a, S: ?Sized>(&'a S);

impl<S: Strategy + ?Sized> ActionModel for Nearest<'_, S> {
    fn probs(&self, before: &PublicState<'_>, action: Action, hands: &[[Card; 2]], out: &mut [f64]) {
        nearest(self.0, before, action, hands, out)
    }
}

/// The chance that `base` makes this move with each of `hands`. If it never does and the move is a raise, the raise is read as a
/// mix of the nearest smaller and the nearest larger one it does make here, by the pseudo-harmonic rule on their
/// sizes as shares of the pot. Beyond its smallest or its largest, that one alone.
pub fn nearest<S: Strategy + ?Sized>(base: &S, before: &PublicState<'_>, action: Action, hands: &[[Card; 2]], out: &mut [f64]) {
    base.action_prob_for_range(before, action, hands, out);
    let Action::RaiseTo(to) = action else { return };
    if out.iter().any(|&p| p > 0.0) {
        return;
    }
    let mut plays: Vec<ActionProbs> = Vec::with_capacity(hands.len());
    let mut sizes: BTreeSet<Chips> = BTreeSet::new();
    for hand in hands {
        let mut p = ActionProbs::new();
        base.action_probs(before, *hand, &mut p);
        sizes.extend(p.as_slice().iter().filter(|&&(_, x)| x > 0.0).filter_map(|&(a, _)| match a {
            Action::RaiseTo(size) => Some(size),
            _ => None,
        }));
        plays.push(p);
    }
    let (below, above) = (sizes.range(..to).next_back().copied(), sizes.range(to..).next().copied());
    let (small, large, w) = match (below, above) {
        (Some(a), Some(b)) => (a, b, small_share(before, a, b, to)),
        (Some(a), None) | (None, Some(a)) => (a, a, 1.0),
        (None, None) => return,
    };
    for (p, slot) in plays.iter().zip(out.iter_mut()) {
        *slot = w * p.prob(Action::RaiseTo(small)) + (1.0 - w) * p.prob(Action::RaiseTo(large));
    }
}

/// The share of the smaller size `a` in a raise to `x` between `a` and `b`: (B - X)(1 + A) / ((B - A)(1 + X)), each size
/// as what it adds to a call, over the pot after the call.
fn small_share(before: &PublicState<'_>, a: Chips, b: Chips, x: Chips) -> f64 {
    let seat = before.current_player().expect("someone is to act");
    let call = before.max_bet();
    let pot = (before.pot() + call - before.bets()[seat]) as f64;
    let [a, b, x] = [a, b, x].map(|size| (size - call) as f64 / pot);
    ((b - x) * (1.0 + a) / ((b - a) * (1.0 + x))).clamp(0.0, 1.0)
}

/// One solve answers for every hand, so it is looked for once.
impl<S: Strategy + Send + Sync + ?Sized> Moves for Over<S> {
    fn moves(&self, public: &PublicState<'_>, hands: &[[Card; 2]], weights: &[f64]) -> Vec<(Action, Vec<f64>)> {
        let plan = self.plan(public);
        by_hand(hands, weights, &mut |hand, out| {
            if !plan.as_ref().is_some_and(|plan| plan_probs(plan, public, hand, out)) {
                out.clear();
                self.base.action_probs(public, hand, out);
            }
        })
    }
}

impl<S: Strategy + Send + Sync + ?Sized> Strategy for Over<S> {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        self.asked[0].fetch_add(1, Relaxed);
        if self.plan(public).is_some_and(|plan| plan_probs(&plan, public, hole, out)) {
            self.asked[1].fetch_add(1, Relaxed);
            return;
        }
        if self.searches(public, public.street()) {
            self.asked[3].fetch_add(1, Relaxed);
        }
        out.clear();
        self.base.action_probs(public, hole, out)
    }

    /// One solve answers for every hand. A hand it left out is the strategy's, as in play.
    fn action_prob_for_range(&self, public: &PublicState<'_>, action: Action, hands: &[[Card; 2]], out: &mut [f64]) {
        let Some(plan) = self.plan(public) else {
            return self.base.action_prob_for_range(public, action, hands, out);
        };
        let mut probs = ActionProbs::new();
        let mut left: Vec<usize> = Vec::new();
        for (i, hand) in hands.iter().enumerate() {
            probs.clear();
            if plan_probs(&plan, public, *hand, &mut probs) {
                out[i] = probs.prob(action);
            } else {
                left.push(i);
            }
        }
        if !left.is_empty() {
            let hs: Vec<[Card; 2]> = left.iter().map(|&i| hands[i]).collect();
            let mut p = vec![0.0; hs.len()];
            self.base.action_prob_for_range(public, action, &hs, &mut p);
            for (&i, x) in left.iter().zip(p) {
                out[i] = x;
            }
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn a_name_says_what_is_searched_and_on_what() {
        let n = Named::parse("streets=turn+river&iters=100/500&blind=0.2&menu=six-lean@plcp:B?tables=D&x=1").unwrap();
        assert_eq!((n.turn, n.menu.as_deref(), n.base.as_str()), (true, Some("six-lean"), "plcp:B?tables=D&x=1"));
        assert_eq!((n.settings.turn_iterations, n.settings.river_iterations, n.settings.blind), (100, 500, 0.2));
        let n = Named::parse("streets=river@call").unwrap();
        let gate = SixSettings::gate().two;
        assert_eq!((n.turn, n.menu), (false, None));
        assert_eq!((n.settings.turn_iterations, n.settings.river_iterations, n.settings.blind), (gate.turn_iterations, gate.river_iterations, 0.0));
        for bad in ["streets=river", "@call", "blind=0.2@call", "streets=flop+river@call", "streets=river&streets=river@call", "streets=river&iters=100@call",
                    "streets=river&iters=0/100@call", "streets=river&blind=2@call", "streets=river&leaf=x@call"] {
            assert!(Named::parse(bad).is_err(), "{bad}");
        }
    }
}
