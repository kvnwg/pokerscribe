//! Check A: what the searcher's play for one round gives up, on real spots, against a best reply
//! to a converged solve of the same spot.

use std::sync::Arc;
use std::time::Instant;

use abstract_game::Bucketer;
use cfr::Rng;
use lbr::{ActionProbs, PublicState, Strategy, NUM_COMBOS};
use nlhe::{Action, Card, State, Street};
use rayon::prelude::*;

use super::hands::{file_action, hero_to_act, play, table, tables, Plain, HERO};
use super::vector::{ranks_on, River};
use super::Mean;
use crate::cards::{combo_cards, combo_index, mix};
use crate::agent::Plan;
use crate::multi::{choose, DepthRule, ExactHands, MultiSettings, MultiSolve, MultiSpot};
use crate::over::Over;
use crate::real::{config, rebuild};
use crate::six::{Multiway, Search6};
use crate::solve::{solve_late_street, Extras, Inputs, Score, Settings, SolveError, StreetSolve};
use crate::street::{self, player_of, pot_seats, StreetTree};
use crate::table::{RoundRoot, Subgame, TableRanges};

/// A kind of spot with a reference that is cheap enough.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum SpotKind {
    River2,
    River3,
    Turn2,
    Flop2,
}

impl SpotKind {
    pub const ALL: [SpotKind; 4] = [SpotKind::River2, SpotKind::River3, SpotKind::Turn2, SpotKind::Flop2];

    pub fn name(self) -> &'static str {
        match self {
            SpotKind::River2 => "river, two players",
            SpotKind::River3 => "river, three players",
            SpotKind::Turn2 => "turn, two players",
            SpotKind::Flop2 => "flop, two players",
        }
    }

    /// Its short name, for `--kinds`.
    pub fn key(self) -> &'static str {
        match self {
            SpotKind::River2 => "river2",
            SpotKind::River3 => "river3",
            SpotKind::Turn2 => "turn2",
            SpotKind::Flop2 => "flop2",
        }
    }

    fn street(self) -> Street {
        match self {
            SpotKind::River2 | SpotKind::River3 => Street::River,
            SpotKind::Turn2 => Street::Turn,
            SpotKind::Flop2 => Street::Flop,
        }
    }

    /// Whether a round starting at `state` is one of these: the hero can act in it, against one
    /// other player or two.
    fn is(self, state: &State) -> bool {
        let public = PublicState::new(state);
        let root = RoundRoot::of(&public);
        let size = match self {
            SpotKind::River3 => root.players() == 3,
            _ => root.subgame() == Subgame::TwoPlayer,
        };
        let turns = root.deciders().any(|s| s == HERO);
        size && turns && root.deciders().count() >= 2
    }
}

/// How the references are made.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Reference {
    /// The targets of a two-player flop, turn and river, in shares of the pot.
    pub targets: [f64; 3],
    pub iterations: [u32; 3],
    /// Passes of the solver for three players.
    pub passes: u32,
    /// The hands scored on a river with three players.
    pub hands: usize,
}

impl Default for Reference {
    /// PLAN.md's: 0.1% of the pot on the river, 0.25% on the turn; 128 passes and 6 hands with
    /// three players. The flop, for which the plan gives no figure, runs to 0.25% too.
    fn default() -> Reference {
        Reference {
            targets: [0.0025, 0.0025, 0.001],
            iterations: [6_000, 6_000, 20_000],
            passes: 128,
            hands: 6,
        }
    }
}

/// A real spot: the start of a round.
pub struct Spot {
    pub kind: SpotKind,
    pub table: &'static str,
    pub deal: u64,
    pub state: State,
}

/// At most this many two-player spots of a kind come from one table, so that eight tables share
/// the twenty.
fn per_table(count: usize) -> usize {
    count.div_ceil(tables().len())
}

/// `count` spots of `kind` from the stream `seed`, in the order of the deals: rivers of three from
/// the table of stations, the others from all eight tables in turn. The file plays the hero, so
/// every searcher gets the same spots. Fewer when `most` deals don't have them.
///
/// With `only`, every such spot of that table's deals from the first on: what a street gives up a
/// hand is then the sum over the spots by the deals up to the last one.
pub fn collect<P: Plain + ?Sized>(
    file: &P,
    kind: SpotKind,
    count: usize,
    seed: u64,
    most: u64,
    only: Option<&str>,
) -> Vec<Spot> {
    let seats = match (only, kind) {
        (Some(name), _) => vec![table(name)],
        (None, SpotKind::River3) => vec![table("stations")],
        _ => tables(),
    };
    let cap = if seats.len() == 1 { count } else { per_table(count) };
    let stream = mix(seed ^ mix(kind.key().bytes().fold(7, |h, b| h * 31 + b as u64)));
    let mut spots: Vec<Spot> = Vec::new();
    for deal in 0..most {
        if spots.len() == count {
            break;
        }
        let at = &seats[deal as usize % seats.len()];
        if spots.iter().filter(|s| s.table == at.name).count() >= cap {
            continue;
        }
        let hand = play(file, at, stream, deal, &mut |s, u| file_action(file, s, u));
        if let Some(state) = hand.start_of(kind.street()).filter(|s| kind.is(s)) {
            spots.push(Spot {
                kind,
                table: at.name,
                deal,
                state: state.clone(),
            });
        }
    }
    spots
}

/// One searcher at one spot. Losses are in chips a deal.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Outcome {
    /// What the file's own play gives up there.
    pub file: f64,
    /// What the searcher's gives up; `None` when it leaves the round to the file.
    pub searcher: Option<f64>,
    /// How good the reference is: with two players its exploitability in shares of the pot, with
    /// three what its own play gives up, in shares of the pot.
    pub reference: f64,
    /// Seconds of the searcher's solve.
    pub seconds: f64,
    /// Seconds of the reference.
    pub reference_seconds: f64,
}

/// A spot and every searcher's outcome.
pub struct Scored {
    pub kind: SpotKind,
    pub table: &'static str,
    pub deal: u64,
    pub pot: f64,
    pub outcomes: Vec<Outcome>,
}

/// What check A asks of a searcher in a pot of two. [`Search6`] and [`crate::over::Over`] answer it.
pub trait PotsOfTwo: Sync + Send {
    /// The player it searches on.
    fn plain(&self) -> &dyn Plain;
    fn settings(&self) -> &Settings;
    /// The ranges the searcher in seat `me` starts `street` from, holding `hole`.
    fn start_ranges(&self, public: &PublicState<'_>, street: Street, me: usize, hole: [Card; 2]) -> Arc<TableRanges>;
    /// The solve it plays its decision at `public` from; `None` when the plain player makes it.
    fn plan(&self, public: &PublicState<'_>, hole: [Card; 2]) -> Option<Plan>;
    /// One solve of a round, with its menus.
    fn solve(&self, inputs: &Inputs<'_>, settings: &Settings, extras: &Extras<'_>) -> Result<StreetSolve, SolveError>;
}

impl<B: Bucketer + Sync + Send + 'static> PotsOfTwo for Search6<B> {
    fn plain(&self) -> &dyn Plain {
        &self.bp
    }

    fn settings(&self) -> &Settings {
        &self.settings.two
    }

    fn start_ranges(&self, public: &PublicState<'_>, street: Street, me: usize, hole: [Card; 2]) -> Arc<TableRanges> {
        self.start_ranges_for(public, street, me, hole)
    }

    fn plan(&self, public: &PublicState<'_>, hole: [Card; 2]) -> Option<Plan> {
        self.plan_for(public, hole)
    }

    fn solve(&self, inputs: &Inputs<'_>, settings: &Settings, extras: &Extras<'_>) -> Result<StreetSolve, SolveError> {
        self.solve_two(inputs, settings, extras)
    }
}

/// A searcher over any strategy ([`crate::over`]) with its table, for check A: the seats, and the stacks in big blinds.
pub struct OnAny<S: ?Sized> {
    pub over: Arc<Over<S>>,
    pub table: (usize, u32),
}

impl<S: Strategy + Send + Sync + ?Sized> Plain for OnAny<S> {
    fn probs(&self, state: &State, hole: [Card; 2]) -> ActionProbs {
        let mut out = ActionProbs::new();
        self.over.base.action_probs(&PublicState::new(state), hole, &mut out);
        out
    }

    fn table(&self) -> (usize, u32) {
        self.table
    }
}

impl<S: Strategy + Send + Sync + ?Sized> PotsOfTwo for OnAny<S> {
    fn plain(&self) -> &dyn Plain {
        self
    }

    fn settings(&self) -> &Settings {
        &self.over.settings
    }

    fn start_ranges(&self, public: &PublicState<'_>, street: Street, me: usize, _: [Card; 2]) -> Arc<TableRanges> {
        self.over.start_ranges(public, street, me)
    }

    fn plan(&self, public: &PublicState<'_>, _: [Card; 2]) -> Option<Plan> {
        self.over.plan(public)
    }

    fn solve(&self, inputs: &Inputs<'_>, settings: &Settings, extras: &Extras<'_>) -> Result<StreetSolve, SolveError> {
        solve_late_street(&*self.over.menus, settings, inputs, extras)
    }
}

/// Every searcher at every spot; a spot that can't be solved is left out.
pub fn score<B: Bucketer + Sync + Send + 'static>(
    agents: &[Search6<B>],
    spots: &[Spot],
    reference: &Reference,
) -> Vec<Scored> {
    each(spots, |spot| match spot.kind {
        SpotKind::River3 => three(agents, spot, reference),
        _ => two(agents, spot, reference),
    })
}

/// [`score`] for spots of two players only.
pub fn score_two<A: PotsOfTwo>(agents: &[A], spots: &[Spot], reference: &Reference) -> Vec<Scored> {
    assert!(spots.iter().all(|s| s.kind != SpotKind::River3), "spots of two players");
    each(spots, |spot| two(agents, spot, reference))
}

fn each(spots: &[Spot], outcomes: impl Fn(&Spot) -> Option<Vec<Outcome>> + Sync) -> Vec<Scored> {
    let one = |spot: &Spot| {
        let outcomes = outcomes(spot)?;
        Some(Scored {
            kind: spot.kind,
            table: spot.table,
            deal: spot.deal,
            pot: spot.state.pot() as f64,
            outcomes,
        })
    };
    spots.par_iter().with_max_len(1).filter_map(one).collect()
}

/// The searchers by the ranges they start the round from: each group shares a reference.
fn by_ranges<A: PotsOfTwo>(
    agents: &[A],
    spot: &Spot,
) -> Vec<(Arc<TableRanges>, Vec<usize>)> {
    let public = PublicState::new(&spot.state);
    let hole = spot.state.hole_cards(HERO);
    let mut groups: Vec<(Arc<TableRanges>, Vec<usize>)> = Vec::new();
    for (i, agent) in agents.iter().enumerate() {
        let ranges = PotsOfTwo::start_ranges(agent, &public, spot.state.street(), HERO, hole);
        match groups.iter_mut().find(|(r, _)| **r == *ranges) {
            Some((_, members)) => members.push(i),
            None => groups.push((ranges, vec![i])),
        }
    }
    groups
}

/// `probs` as a row over `actions` at `state`: a raise goes to the nearest size (in ratio), an
/// action the tree hasn't to the check or call.
pub(super) fn on_tree(probs: &ActionProbs, actions: &[Action], out: &mut [f64]) {
    out.fill(0.0);
    let passive = actions.iter().position(|a| matches!(a, Action::Check | Action::Call));
    for &(action, p) in probs.as_slice() {
        let ratio = |to: u32, x: u32| (x as f64 / to as f64).ln().abs();
        let nearest = |to: u32| {
            let sizes = actions.iter().enumerate().filter_map(|(i, a)| match a {
                Action::RaiseTo(x) => Some((i, ratio(to, *x))),
                _ => None,
            });
            sizes.min_by(|a, b| a.1.total_cmp(&b.1)).map(|x| x.0)
        };
        let i = match action {
            Action::RaiseTo(to) => nearest(to),
            a => actions.iter().position(|&b| a == b),
        };
        out[i.or(passive).expect("a check or a call")] += p;
    }
}

/// The file's play on the hero's nodes of a two-player round's tree.
fn file_rows(
    file: &dyn Plain,
    tree: &StreetTree,
    player: usize,
    combos: &[usize],
) -> Vec<Vec<f32>> {
    let rows = |node: &street::Node| match &node.kind {
        street::Kind::Decision { player: p, actions, .. } if *p == player => {
            let mut row = vec![0.0; actions.len()];
            let mut out = Vec::with_capacity(combos.len() * row.len());
            for &c in combos {
                on_tree(&file.probs(&node.state, combo_cards(c)), actions, &mut row);
                out.extend(row.iter().map(|&p| p as f32));
            }
            out
        }
        _ => Vec::new(),
    };
    tree.nodes.iter().map(rows).collect()
}

/// A two-player spot: the whole range, exactly.
fn two<A: PotsOfTwo>(
    agents: &[A],
    spot: &Spot,
    reference: &Reference,
) -> Option<Vec<Outcome>> {
    let state = &spot.state;
    let turn = hero_to_act(state);
    let hole = state.hole_cards(HERO);
    // The ranges first: they need the solves of the earlier rounds, which are not this one's.
    let groups = by_ranges(agents, spot);
    let mut plans = Vec::new();
    for agent in agents {
        let t0 = Instant::now();
        let plan = agent.plan(&PublicState::new(&turn), hole);
        plans.push((plan, t0.elapsed().as_secs_f64()));
    }
    let public = PublicState::new(state);
    let start = rebuild(&config(&public), public.history(), public.board());
    let (seats, player) = (pot_seats(&start), player_of(&start, HERO));
    let mut outcomes = vec![None; agents.len()];
    for (ranges, members) in groups {
        let solved: Vec<usize> = members.iter().copied().filter(|&i| plans[i].0.is_some()).collect();
        let first = plans[*solved.first()?].0.as_ref()?;
        let agent = &agents[members[0]];
        let mut plays = vec![file_rows(agent.plain(), &first.solve.tree, player, &first.solve.combos[player])];
        plays.extend(solved.iter().map(|&i| plans[i].0.as_ref().expect("solved").solve.strategy.clone()));
        let inputs = Inputs {
            start: &start,
            board: public.board(),
            weights: [ranges.seat(seats[0]), ranges.seat(seats[1])],
            extras: Vec::new(),
            frozen: Vec::new(),
            searcher: player,
        };
        let settings = Settings {
            flop_target: reference.targets[0],
            turn_target: reference.targets[1],
            river_target: reference.targets[2],
            flop_iterations: reference.iterations[0],
            turn_iterations: reference.iterations[1],
            river_iterations: reference.iterations[2],
            play: crate::solve::Play::Average,
            // The update rule and storage that near a fine target soonest (0.5% of the pot in 200
            // iterations of a turn, where the default had 1.65% after 109); how near is
            // measured exactly either way.
            method: subgame::Method::DCFR_PLUS,
            precision: subgame::Precision::F32,
            ..agent.settings().clone()
        };
        let extras = Extras {
            score: Some(Score { player, plays: &plays }),
            ..Extras::default()
        };
        let t0 = Instant::now();
        let solve = agent.solve(&inputs, &settings, &extras).ok()?;
        let scores = solve.scores.as_ref()?;
        for &i in &members {
            let k = solved.iter().position(|&s| s == i);
            outcomes[i] = Some(Outcome {
                file: scores.best - scores.plays[0],
                searcher: k.map(|k| scores.best - scores.plays[k + 1]),
                reference: solve.exploitability,
                seconds: plans[i].1,
                reference_seconds: t0.elapsed().as_secs_f64(),
            });
        }
    }
    outcomes.into_iter().collect()
}

/// `count` hands by their chance of being dealt, spread evenly from the weakest to the strongest.
pub(super) fn spread(dealt: &[f64], rank: &[u32], count: usize, draw: f64) -> Vec<usize> {
    let mut order: Vec<usize> = (0..dealt.len()).collect();
    order.sort_by_key(|&h| rank[h]);
    let total: f64 = dealt.iter().sum();
    let (mut run, mut next, mut out) = (0.0, 0, Vec::with_capacity(count));
    for h in order {
        run += dealt[h];
        while next < count && run > (next as f64 + draw) / count as f64 * total {
            out.push(h);
            next += 1;
        }
    }
    out
}

/// A river with three players: a few hands, each played by the solve the searcher would run
/// holding it.
fn three<B: Bucketer + Sync + Send + 'static>(
    agents: &[Search6<B>],
    spot: &Spot,
    reference: &Reference,
) -> Option<Vec<Outcome>> {
    let public = PublicState::new(&spot.state);
    let board = public.board();
    let start = rebuild(&config(&public), public.history(), board);
    let choice = choose(&start, &[], DepthRule::END);
    let file = &agents[0].bp;
    let (tree, pot) = (&choice.tree, spot.state.pot() as f64);
    let seed = mix(spot.deal ^ combo_seed(&spot.state));
    let rank = ranks_on(board);
    let mut outcomes = vec![None; agents.len()];
    for (ranges, members) in by_ranges(agents, spot) {
        let on = MultiSpot {
            start: &start,
            board,
            ranges: (0..ranges.players())
                .map(|s| (!spot.state.is_folded(s)).then(|| ranges.seat(s)))
                .collect(),
            extras: &[],
            depth: DepthRule::END,
            rollout: None,
            frozen: &[],
        };
        let set = MultiSettings::default();
        let empty = MultiSolve::new(&on, &choice.rung.menus, ExactHands, &set).ok()?;
        let t0 = Instant::now();
        let mut river = River::new(tree, board, empty.game().ranges());
        river.run(reference.passes);
        let against = river.against(HERO);
        let reference_seconds = t0.elapsed().as_secs_f64();
        let dealt: Vec<f64> = (0..against.combos.len()).map(|h| against.dealt(h)).collect();
        let ranked: Vec<u32> = against.combos.iter().map(|&c| rank[c as usize]).collect();
        let hands = spread(&dealt, &ranked, reference.hands, Rng::new(seed).next_f64());
        let file_row = |node: u32, combo: usize, out: &mut [f64]| {
            let actions: Vec<Action> = tree.actions(node).collect();
            on_tree(&file.probs(tree.state(node), combo_cards(combo)), &actions, out);
        };
        let mean = |value: &mut dyn FnMut(usize, usize) -> f64| {
            let lost = |&h: &usize| against.best(h) - value(h, against.combos[h] as usize);
            hands.iter().map(lost).sum::<f64>() / hands.len() as f64
        };
        let by_file = mean(&mut |h, c| against.value(h, &mut |n, o| file_row(n, c, o)));
        let own = mean(&mut |h, c| against.value(h, &mut |n, o| river.average(n, c, o)));
        for i in members {
            let agent = &agents[i];
            let mut outcome = Outcome {
                file: by_file,
                searcher: None,
                reference: own / pot,
                seconds: 0.0,
                reference_seconds,
            };
            if let Multiway::Search(m) = agent.settings.multiway {
                let bound = m.bound(Street::River, None);
                let mut shared = None;
                let mut seconds = 0.0;
                outcome.searcher = Some(mean(&mut |h, c| {
                    let t0 = Instant::now();
                    let solve = |focus| agent.solve_multi(&m, &on, &choice.rung, focus, mix(seed ^ c as u64), &bound);
                    // Without the focus the solve doesn't depend on the hand.
                    let round = match (m.focus, shared.take()) {
                        (false, Some(round)) => Some(round),
                        (false, None) => solve(None),
                        (true, _) => solve(Some((HERO, c))),
                    };
                    seconds += t0.elapsed().as_secs_f64();
                    let round = round.filter(|r| r.run.playable());
                    let value = against.value(h, &mut |n, o| match &round {
                        Some(r) if r.met(n, c) => r.row(n, c, true, o),
                        _ => file_row(n, c, o),
                    });
                    shared = round;
                    value
                }));
                outcome.seconds = seconds / if m.focus { hands.len() as f64 } else { 1.0 };
            }
            outcomes[i] = Some(outcome);
        }
    }
    outcomes.into_iter().collect()
}

/// A number of the real cards of a spot, for its seeds.
pub(super) fn combo_seed(state: &State) -> u64 {
    let [a, b] = state.hole_cards(HERO);
    let cards = state.board().iter().fold(combo_index(a, b) as u64, |h, &c| h * 53 + c as u64);
    cards % (NUM_COMBOS as u64 * 418_195_493)
}

/// One searcher on one kind of spot: every figure in shares of the pot, and in big blinds.
#[derive(Clone, Debug)]
pub struct KindReading {
    pub kind: SpotKind,
    pub spots: usize,
    /// How many of them the searcher left to the file.
    pub left: usize,
    pub file: Mean,
    pub searcher: Mean,
    /// The file's loss less the searcher's, spot by spot.
    pub gain: Mean,
    pub file_bb: Mean,
    pub searcher_bb: Mean,
    pub gain_bb: Mean,
    pub reference: f64,
    pub seconds: f64,
}

/// The most a searcher may give up a round, in shares of the pot (PLAN.md, bar A).
pub const MOST_LOST: f64 = 0.05;

impl KindReading {
    /// Searcher `i` over the spots of `kind`.
    pub fn of(kind: SpotKind, scored: &[Scored], i: usize) -> KindReading {
        let (mut pot, mut bb) = ([Vec::new(), Vec::new(), Vec::new()], [Vec::new(), Vec::new(), Vec::new()]);
        let (mut left, mut reference, mut seconds) = (0, 0.0, 0.0);
        for s in scored {
            let o = &s.outcomes[i];
            left += o.searcher.is_none() as usize;
            let mine = o.searcher.unwrap_or(o.file);
            for (k, x) in [o.file, mine, o.file - mine].into_iter().enumerate() {
                pot[k].push(x / s.pot);
                bb[k].push(x / 100.0);
            }
            reference += o.reference / scored.len() as f64;
            seconds += o.seconds / scored.len() as f64;
        }
        let ([file, searcher, gain], [file_bb, searcher_bb, gain_bb]) =
            (pot.map(|x| Mean::of(&x)), bb.map(|x| Mean::of(&x)));
        KindReading {
            kind,
            spots: scored.len(),
            left,
            file,
            searcher,
            gain,
            file_bb,
            searcher_bb,
            gain_bb,
            reference,
            seconds,
        }
    }

    /// Bar A; `None` when the searcher leaves the kind to the file.
    pub fn passes(&self) -> Option<bool> {
        if self.left == self.spots {
            return None;
        }
        Some(self.gain.mean >= 2.0 * self.gain.se && self.searcher.mean <= MOST_LOST)
    }
}
