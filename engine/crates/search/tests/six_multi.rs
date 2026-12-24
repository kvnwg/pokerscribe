//! Phase 8b, S4b: Mark 4's agent `search6` with the multiway solver in pots of three or more
//! ([`Multiway::Search`]). A multiway round is solved as `search::multi` solves it, bit for
//! bit, from the plan's ranges on the widest rung that fits, the same on any number of
//! threads; an off-tree bet is added and the round solved again on the same rung with the
//! searcher's decision frozen; the next round's ranges follow the round's last solve (the
//! searcher's own by what it played); a hand the solve never met is Mark 3's to play; a bound
//! that leaves a solve short of its minimum hands the round to Mark 3, whose reading the
//! ranges then follow; past the flop's second raise Mark 3 plays; the final iteration (V2)
//! and the turn's depth switch (T5) do what they say;
//! and seated in the arena (beside calling stations, so that multiway pots are common) it
//! plays only legal actions and repeats a match exactly on any number of threads.

use std::sync::Arc;

use abstract_game::{preflop_class, Bucketer, Card, Menus, Size, Street, TableGame, TableMenus};
use arena::{run_match, MatchConfig};
use blueprint::{StrategyFile, TableBlueprint};
use cfr::{Mccfr, MccfrConfig, Rng, Sampling, Solver};
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Config, Deal as Cards, State};
use search::cards::{combo_cards, combo_index, NUM_COMBOS};
use search::multi::{choose, DepthRule, MultiSolve, MultiSpot, Rollout, StrategyRollout};
use search::play::strategy_agent;
use search::six::{
    Limit, Mark3Hands, Mark3Rollouts, MultiPlan, MultiPlay, MultiSix, Multiway, Search6,
    SixSettings, Unplayed, MIN_MULTI_CACHE,
};
use search::solve::{LeafChoice, Settings};
use search::table::{ranges_at, ActionModel, End, Subgame, TableRanges};

/// The 169 starting hands, then the category of the best hand (9 buckets a street).
#[derive(Clone, Copy, Debug, Default)]
struct Category;

impl Bucketer for Category {
    fn num_buckets(&self, street: Street) -> u64 {
        if street == Street::Preflop {
            169
        } else {
            9
        }
    }
    fn bucket(&self, hole: [Card; 2], board: &[Card]) -> u64 {
        if board.is_empty() {
            return preflop_class(hole) as u64;
        }
        let cards: Vec<eval::Card> = hole
            .iter()
            .chain(board)
            .map(|&c| eval::Card::from_index(c).unwrap())
            .collect();
        eval::eval(&cards).category() as u64
    }
}

fn menus() -> TableMenus {
    use Size::*;
    TableMenus::from_menus(&Menus {
        streets: [
            vec![vec![Times(3.0), AllIn], vec![AllIn]],
            vec![vec![Pot(0.75), AllIn], vec![AllIn]],
            vec![vec![Pot(1.0), AllIn], vec![AllIn]],
            vec![vec![AllIn]],
        ],
        limp: true,
    })
}

const PLAYERS: usize = 4;
const STACK_BB: u32 = 20;
const STACK: u32 = STACK_BB * 100;

/// Mark 3 here: a table blueprint of four at 20 big blinds, trained briefly on one thread.
fn blueprint() -> Arc<TableBlueprint<Category>> {
    let game = || TableGame::new(PLAYERS, STACK_BB, &menus(), Category, 1 << 22).unwrap();
    let iterations = if cfg!(debug_assertions) { 300 } else { 3_000 };
    let mut solver = Mccfr::new(game(), MccfrConfig::new(Sampling::External, 5));
    solver.run(iterations);
    let file = StrategyFile::from_table_solver(&solver, None, None, 0.0).file;
    Arc::new(TableBlueprint::new(game(), file).unwrap())
}

/// The plan's multiway search at `iterations` a solve.
fn multi(iterations: u64) -> MultiSix {
    MultiSix {
        iterations: [iterations; 3],
        ..MultiSix::plan()
    }
}

/// The gate agent's two-player settings at small iteration counts, `m` in pots of three or
/// more.
fn settings(m: MultiSix) -> SixSettings {
    SixSettings {
        two: Settings {
            flop_iterations: 60,
            turn_iterations: 40,
            river_iterations: 200,
            flop_parallel: false,
            leaf_choice: LeafChoice::Both,
            ..Settings::default()
        },
        multiway: Multiway::Search(m),
        limit: Limit::default(),
    }
}

/// Iterations a solve in these tests.
fn iterations() -> u64 {
    if cfg!(debug_assertions) {
        256
    } else {
        2_048
    }
}

fn agent(bp: &Arc<TableBlueprint<Category>>, m: MultiSix) -> Search6<Category> {
    Search6::new(Arc::clone(bp), None, settings(m))
}

/// Four at the table, 20 big blinds each, the button in seat 2 (the small blind 3, the big
/// blind 0; seat 1 acts first before the flop), dealt from `seed`.
fn hand(seed: u64) -> State {
    let config = Config::new(&[STACK; PLAYERS], 50, 100, 0, 2).unwrap();
    State::new(&config, Cards::from_seed(seed, PLAYERS, 2)).unwrap()
}

/// A flop of three: seat 1 limps, the button folds, the small blind completes and the big
/// blind checks. Seat 3 (the small blind) acts first on the flop, then 0, then 1.
fn flop_of_three(seed: u64) -> State {
    let mut s = hand(seed);
    for a in [Action::Call, Action::Fold, Action::Call, Action::Check] {
        s.apply(a).unwrap();
    }
    assert_eq!(s.street(), Street::Flop);
    assert_eq!(s.current_player(), Some(3));
    s
}

fn probs_of<S: Strategy + ?Sized>(s: &S, state: &State, hole: [Card; 2]) -> Vec<(Action, f64)> {
    let mut out = ActionProbs::new();
    s.action_probs(&PublicState::new(state), hole, &mut out);
    out.as_slice().to_vec()
}

fn mark_3<'a>(bp: &'a TableBlueprint<Category>) -> impl Fn(Street, usize) -> &'a dyn ActionModel {
    move |_: Street, _: usize| -> &'a dyn ActionModel { bp }
}

fn rollout(bp: &Arc<TableBlueprint<Category>>) -> Arc<dyn Rollout> {
    Arc::new(StrategyRollout::new(Arc::new(Mark3Rollouts(Arc::clone(
        bp,
    )))))
}

/// Every seat's weights, as a multiway spot takes them.
fn refs(r: &TableRanges) -> Vec<Option<&[f64]>> {
    (0..r.players()).map(|s| Some(r.seat(s))).collect()
}

/// `plan`'s strategy at its node for every combo.
fn rows(plan: &MultiPlan<Category>, own: bool) -> Vec<Vec<f64>> {
    let m = plan.round.solve.tree().num_actions(plan.node);
    (0..NUM_COMBOS)
        .map(|c| {
            let mut row = vec![0.0; m];
            plan.round.row(plan.node, c, own, &mut row);
            row
        })
        .collect()
}

#[test]
fn a_multiway_round_is_solved_as_the_multiway_solver_solves_it() {
    let bp = blueprint();
    let agent = agent(&bp, multi(iterations()));
    let s = flop_of_three(11);
    let public = PublicState::new(&s);
    assert_eq!(
        agent.searched(&public),
        Some(Subgame::Multiway(End::CardOrSecondRaise))
    );
    // The flop's ranges: Mark 3's reading of every action before it.
    let flop_ranges = ranges_at(&public, Street::Flop, mark_3(&bp)).ranges;
    assert_eq!(*agent.round_ranges(&public, Street::Flop, 3), flop_ranges);
    let plan = agent.multi_plan(&public).unwrap();
    assert!(agent.plan(&public).is_none(), "no pot of two");
    assert_eq!((plan.node, plan.seat), (0, 3));
    let round = &plan.round;
    let depth = DepthRule::for_round(Street::Flop, 3);
    assert_eq!(round.depth, depth);
    assert_eq!(round.rung.name, "F1");
    assert!(round.extras.is_empty());
    assert_eq!(round.settings.iterations, iterations());
    assert_eq!(round.solve.iterations(), iterations());
    assert!(round.solve.tree().leaves() > 0, "the flop's leaves");

    // The solver run directly on the same spot: the same strategy, bit for bit.
    let choice = choose(&s, &[], depth);
    assert_eq!(choice.rung.name, "F1");
    let spot = MultiSpot {
        start: &s,
        board: s.board(),
        ranges: refs(&flop_ranges),
        extras: &[],
        depth,
        rollout: Some(rollout(&bp)),
        frozen: &[],
    };
    let mut want = MultiSolve::new(
        &spot,
        &choice.rung.menus,
        Mark3Hands(Arc::clone(&bp)),
        &round.settings,
    )
    .unwrap();
    want.run(round.settings.iterations);
    let m = round.solve.tree().num_actions(0);
    let (mut a, mut b) = (vec![0.0; m], vec![0.0; m]);
    for c in 0..NUM_COMBOS {
        want.average(0, c, &mut a);
        round.solve.average(0, c, &mut b);
        assert_eq!(a, b, "combo {c}");
    }
    assert_eq!(want.work(), round.solve.work());

    // The same solve on two threads; another agent finds the same seed.
    let two = Search6::new(
        Arc::clone(&bp),
        None,
        settings(MultiSix {
            threads: 2,
            ..multi(iterations())
        }),
    );
    let other = two.multi_plan(&public).unwrap();
    assert_eq!(other.round.settings.seed, round.settings.seed);
    assert_eq!(rows(&other, true), rows(&plan, true));

    // The agent plays the average for its hand.
    let hole = s.hole_cards(3);
    let c = combo_index(hole[0], hole[1]);
    let mut row = vec![0.0; m];
    round.row(0, c, true, &mut row);
    let total: f64 = row.iter().sum();
    let mine = probs_of(&agent, &s, hole);
    for (action, p) in round.solve.tree().actions(0).zip(&row) {
        let got = mine.iter().find(|x| x.0 == action).map_or(0.0, |x| x.1);
        assert!(
            (got - p / total).abs() < 1e-12,
            "{action:?}: {got} against {p}"
        );
    }
    let counts = agent.take_counts();
    assert_eq!(
        (counts.decisions, counts.searched, counts.multiway),
        (1, 1, 1)
    );
}

#[test]
fn an_off_tree_bet_is_added_and_the_round_solved_again_on_the_same_rung() {
    let bp = blueprint();
    let agent = agent(&bp, multi(iterations()));
    let mut s = flop_of_three(23);
    let first = agent.multi_plan(&PublicState::new(&s)).unwrap();
    // The small blind checks; the big blind bets three quarters of the pot, between F1's
    // half and whole pot; seat 1 calls.
    s.apply(Action::Check).unwrap();
    let bet = Action::RaiseTo(s.max_bet() + s.pot() * 3 / 4);
    assert_eq!(first.round.solve.tree().walk(&[Action::Check, bet]), Err(1));
    s.apply(bet).unwrap();
    s.apply(Action::Call).unwrap();
    assert_eq!(s.current_player(), Some(3));
    let again = agent.multi_plan(&PublicState::new(&s)).unwrap();
    assert_eq!(again.round.rung.name, first.round.rung.name);
    assert_eq!(again.round.extras.len(), 1);
    assert_eq!(again.round.extras[0].path, vec![Action::Check]);
    assert_eq!(again.round.extras[0].action, bet);
    assert_eq!(
        again
            .round
            .solve
            .tree()
            .walk(&[Action::Check, bet, Action::Call]),
        Ok(again.node)
    );
    // The small blind's check is frozen to the strategy it played it with.
    assert!(again.round.solve.game().frozen(0).is_some());
    let m = first.round.solve.tree().num_actions(0);
    let (mut was, mut now) = (vec![0.0; m], vec![0.0; m]);
    for c in 0..NUM_COMBOS {
        first.round.row(0, c, true, &mut was);
        again.round.solve.strategy(0, c, &mut now);
        assert_eq!(was, now, "combo {c}");
    }
    assert_ne!(again.round.settings.seed, first.round.settings.seed);
}

#[test]
fn the_next_rounds_ranges_follow_the_rounds_last_solve() {
    let bp = blueprint();
    let agent = agent(&bp, multi(iterations()));
    let mut s = flop_of_three(31);
    let flop_ranges = agent.round_ranges(&PublicState::new(&s), Street::Flop, 3);
    let plan = agent.multi_plan(&PublicState::new(&s)).unwrap();
    // Everyone checks the flop: the turn, three still in.
    let line = [Action::Check; 3];
    for a in line {
        s.apply(a).unwrap();
    }
    assert_eq!(s.street(), Street::Turn);
    let turn = PublicState::new(&s);
    let got = agent.round_ranges(&turn, Street::Turn, 3);
    // Every seat's flop range times the flop solve's strategy at each of its checks (the
    // average: what the searcher played too), the turn card removed.
    let after = plan
        .round
        .solve
        .ranges_after(&refs(&flop_ranges), &line)
        .unwrap();
    let mut expect = (*flop_ranges).clone();
    for (seat, w) in after.iter().enumerate() {
        expect.seat_mut(seat).copy_from_slice(w.as_ref().unwrap());
    }
    let mut walked = (*flop_ranges).clone();
    assert_eq!(plan.round.ranges_after(&mut walked, 3, &line), 3);
    assert_eq!(walked, expect, "the agent's walk is the solver's");
    expect.remove_cards(&s.board()[..4]);
    assert_eq!(*got, expect, "the turn's ranges");
    for seat in [3, 0, 1] {
        assert_ne!(got.seat(seat), flop_ranges.seat(seat), "seat {seat} moved");
    }
    assert!(got.weight(3, s.hole_cards(3)) > 0.0, "its own hand stays");
    // A turn of three is searched to the end of the hand.
    let plan = agent.multi_plan(&turn).unwrap();
    assert_eq!(plan.round.depth, DepthRule::END);
    assert_eq!(plan.round.solve.tree().leaves(), 0);
}

#[test]
fn under_the_minimum_mark_3_plays_the_round_and_the_ranges_follow_it() {
    let bp = blueprint();
    let capped = MultiSix {
        work: [Some(1); 3],
        ..multi(iterations())
    };
    let agent = agent(&bp, capped);
    let mut s = flop_of_three(37);
    let hole = s.hole_cards(3);
    assert_eq!(probs_of(&agent, &s, hole), probs_of(&*bp, &s, hole));
    assert!(agent.multi_plan(&PublicState::new(&s)).is_none());
    let c = agent.take_counts();
    assert_eq!((c.decisions, c.fallback, c.searched), (1, 1, 0));
    for _ in 0..3 {
        s.apply(Action::Check).unwrap();
    }
    // The turn's ranges are Mark 3's reading of the flop, the searcher's own check included.
    let turn = PublicState::new(&s);
    let by_mark_3 = ranges_at(&turn, Street::Turn, mark_3(&bp)).ranges;
    assert_eq!(*agent.round_ranges(&turn, Street::Turn, 3), by_mark_3);

    // With no minimum the capped solve is played, and counted as capped.
    let agent = Search6::new(
        Arc::clone(&bp),
        None,
        settings(MultiSix {
            min_iterations: 0,
            ..capped
        }),
    );
    let s = flop_of_three(37);
    let plan = agent.multi_plan(&PublicState::new(&s)).unwrap();
    assert_eq!(plan.round.solve.iterations(), 64, "one batch");
    probs_of(&agent, &s, hole);
    let c = agent.take_counts();
    assert_eq!((c.searched, c.work_capped, c.fallback), (1, 1, 0));
}

#[test]
fn a_hand_the_solve_never_met_is_played_by_mark_3() {
    // One batch of 64 iterations deals the first actor 192 hands at most: most of its range
    // never reaches the root's information sets.
    let bp = blueprint();
    let agent = agent(&bp, multi(64));
    let s = flop_of_three(59);
    let plan = agent.multi_plan(&PublicState::new(&s)).unwrap();
    let range = plan
        .round
        .solve
        .game()
        .ranges()
        .iter()
        .find(|r| r.seat == 3)
        .unwrap();
    let (mut met, mut unmet) = (0, 0);
    for &c in &range.combos {
        let hole = combo_cards(c as usize);
        let mine = probs_of(&agent, &s, hole);
        let mut probs = ActionProbs::new();
        match plan.probs(&PublicState::new(&s), hole, &mut probs) {
            Ok(()) => {
                assert_eq!(mine, probs.as_slice());
                met += 1;
            }
            Err(why) => {
                assert_eq!(why, Unplayed::Unmet);
                assert_eq!(mine, probs_of(&*bp, &s, hole), "Mark 3 plays it");
                unmet += 1;
            }
        }
    }
    let c = agent.take_counts();
    assert!(met > 0 && unmet > 0, "{met} met, {unmet} not");
    assert_eq!((c.searched, c.unmet, c.pruned), (met, unmet, 0));
}

#[test]
fn past_the_flops_second_raise_mark_3_plays() {
    let bp = blueprint();
    let agent = agent(&bp, multi(iterations()));
    let mut s = flop_of_three(41);
    s.apply(Action::Check).unwrap();
    let bet = s.max_bet() + s.pot() / 2;
    s.apply(Action::RaiseTo(bet)).unwrap();
    s.apply(Action::RaiseTo(3 * bet)).unwrap();
    assert_eq!(s.current_player(), Some(3));
    let hole = s.hole_cards(3);
    assert_eq!(probs_of(&agent, &s, hole), probs_of(&*bp, &s, hole));
    assert!(agent.multi_plan(&PublicState::new(&s)).is_none());
    let c = agent.take_counts();
    assert_eq!((c.decisions, c.past_leaf, c.searched), (1, 1, 0));
}

#[test]
fn v2_plays_and_freezes_the_final_iteration() {
    let bp = blueprint();
    let agent = agent(
        &bp,
        MultiSix {
            play: MultiPlay::Final,
            ..multi(iterations())
        },
    );
    let mut s = flop_of_three(43);
    let plan = agent.multi_plan(&PublicState::new(&s)).unwrap();
    let m = plan.round.solve.tree().num_actions(0);
    let mut current = vec![0.0; m];
    let played = rows(&plan, true);
    for (c, row) in played.iter().enumerate() {
        plan.round.solve.current(0, c, &mut current);
        assert_eq!(*row, current, "combo {c}");
    }
    assert_ne!(played, rows(&plan, false), "not the average");
    // Its check is frozen to the final iteration when the round is solved again.
    s.apply(Action::Check).unwrap();
    s.apply(Action::RaiseTo(s.max_bet() + s.pot() * 3 / 4))
        .unwrap();
    s.apply(Action::Call).unwrap();
    let again = agent.multi_plan(&PublicState::new(&s)).unwrap();
    let mut now = vec![0.0; m];
    for (c, row) in played.iter().enumerate() {
        again.round.solve.strategy(0, c, &mut now);
        assert_eq!(*row, now, "combo {c}");
    }
}

#[test]
fn the_turns_depth_switch_ends_a_turn_of_three_at_the_rivers_card() {
    let bp = blueprint();
    let mut s = flop_of_three(47);
    for _ in 0..3 {
        s.apply(Action::Check).unwrap();
    }
    let turn = PublicState::new(&s);
    let leafy = agent(
        &bp,
        MultiSix {
            turn_leaf: true,
            ..multi(iterations())
        },
    );
    assert_eq!(leafy.searched(&turn), Some(Subgame::Multiway(End::Card)));
    let plan = leafy.multi_plan(&turn).unwrap();
    assert_eq!(
        plan.round.depth,
        DepthRule {
            next_card: true,
            raises: None
        }
    );
    assert!(plan.round.solve.tree().leaves() > 0);
    let plain = agent(&bp, multi(iterations()));
    assert_eq!(plain.searched(&turn), Some(Subgame::Multiway(End::Hand)));
}

#[test]
fn mark_3_plays_the_multiway_rounds_unless_asked() {
    let bp = blueprint();
    let off = Search6::new(Arc::clone(&bp), None, SixSettings::gate());
    assert_eq!(off.settings.multiway, Multiway::Blueprint);
    let s = flop_of_three(53);
    let public = PublicState::new(&s);
    assert_eq!(off.searched(&public), None);
    assert!(off.multi_plan(&public).is_none());
    let hole = s.hole_cards(3);
    assert_eq!(probs_of(&off, &s, hole), probs_of(&*bp, &s, hole));
}

#[test]
fn seated_in_the_arena_it_plays_legal_actions_and_repeats_a_match_exactly() {
    let bp = blueprint();
    let m = multi(if cfg!(debug_assertions) { 256 } else { 2_048 });
    let made = std::sync::Mutex::new(Vec::new());
    let make = || {
        let agent = Arc::new(agent(&bp, m));
        made.lock().unwrap().push(Arc::clone(&agent));
        vec![
            strategy_agent("search6", agent),
            strategy_agent("mark3", Arc::clone(&bp)),
            arena::bots::builtin("call").unwrap(),
        ]
    };
    // Two calling stations, so that pots of three and four are common.
    let mut config = MatchConfig::new(
        &[0, 1, 2, 2],
        if cfg!(debug_assertions) { 2 } else { 16 },
        7,
    );
    config.stack = STACK;
    config.threads = 1;
    let a = run_match(&config, &make()).unwrap();
    config.threads = 3;
    let b = run_match(&config, &make()).unwrap();
    for (x, y) in a.results.iter().zip(&b.results) {
        assert_eq!(x.illegal_actions, 0);
        assert_eq!(x.hands, y.hands);
        assert_eq!(
            x.bb_per_100.to_bits(),
            y.bb_per_100.to_bits(),
            "{}",
            x.agent
        );
    }
    let agents = made.into_inner().unwrap();
    let (one, three) = (agents[0].take_counts(), agents[1].take_counts());
    assert_eq!(one, three, "the same decisions, the same way");
    println!("{one:?}");
    assert!(one.multiway > 0, "multiway decisions searched");
    let by_mark_3 = one.fallback + one.unsolved + one.pruned + one.unmet + one.past_leaf;
    assert!(one.searched + by_mark_3 <= one.decisions);
    assert_eq!(one.fallback + one.work_capped + one.clock_stopped, 0);
}

/// A smaller multiway cache (`with_multi_cache`, `mcache=N`, the memory fix in the README's
/// To do) changes no play: the same match, bit for bit, with the same decisions counted the
/// same way, at the default's 1,024 rounds and at the minimum's 8. It never goes under the
/// minimum.
#[test]
fn a_smaller_multiway_cache_plays_the_same_match_bit_for_bit() {
    let bp = blueprint();
    let m = multi(if cfg!(debug_assertions) { 256 } else { 2_048 });
    let play = |rounds: Option<usize>| {
        let mut agent = agent(&bp, m);
        if let Some(n) = rounds {
            agent = agent.with_multi_cache(n).unwrap();
            assert_eq!(agent.multi_cache(), n);
        }
        let agent = Arc::new(agent);
        let agents = vec![
            strategy_agent("search6", Arc::clone(&agent)),
            strategy_agent("mark3", Arc::clone(&bp)),
            arena::bots::builtin("call").unwrap(),
        ];
        let mut config = MatchConfig::new(
            &[0, 1, 2, 2],
            if cfg!(debug_assertions) { 3 } else { 24 },
            11,
        );
        config.stack = STACK;
        config.threads = 1;
        (run_match(&config, &agents).unwrap(), agent.take_counts())
    };
    let (a, ca) = play(None);
    let (b, cb) = play(Some(MIN_MULTI_CACHE));
    assert!(
        ca.multiway > MIN_MULTI_CACHE as u64,
        "more multiway decisions than the cache holds: {ca:?}"
    );
    for (x, y) in a.results.iter().zip(&b.results) {
        assert_eq!(x.hands, y.hands);
        assert_eq!(
            x.bb_per_100.to_bits(),
            y.bb_per_100.to_bits(),
            "{}",
            x.agent
        );
        assert_eq!(
            x.se.map(f64::to_bits),
            y.se.map(f64::to_bits),
            "{}",
            x.agent
        );
    }
    assert_eq!(
        (
            ca.decisions,
            ca.searched,
            ca.multiway,
            ca.fallback,
            ca.unsolved,
            ca.unmet
        ),
        (
            cb.decisions,
            cb.searched,
            cb.multiway,
            cb.fallback,
            cb.unsolved,
            cb.unmet
        )
    );
    assert!(agent(&bp, m).with_multi_cache(MIN_MULTI_CACHE - 1).is_err());
}

/// The same for the solves of pots of two (`with_two_cache`, `cache=N`).
#[test]
fn a_smaller_cache_of_pots_of_two_plays_the_same_match_bit_for_bit() {
    let bp = blueprint();
    let play = |solves: Option<usize>| {
        let mut agent = agent(&bp, multi(256));
        if let Some(n) = solves {
            agent = agent.with_two_cache(n).unwrap();
        }
        let agent = Arc::new(agent);
        let agents = vec![
            strategy_agent("search6", Arc::clone(&agent)),
            strategy_agent("mark3", Arc::clone(&bp)),
        ];
        let mut config = MatchConfig::new(&[0, 1, 1, 1], if cfg!(debug_assertions) { 12 } else { 60 }, 13);
        config.stack = STACK;
        config.threads = 1;
        (run_match(&config, &agents).unwrap(), agent.take_counts())
    };
    let ((a, ca), (b, cb)) = (play(None), play(Some(MIN_MULTI_CACHE)));
    let two = ca.searched - ca.multiway;
    assert!(two > MIN_MULTI_CACHE as u64 || cfg!(debug_assertions), "more decisions than the cache holds: {ca:?}");
    for (x, y) in a.results.iter().zip(&b.results) {
        assert_eq!((x.hands, x.bb_per_100.to_bits()), (y.hands, y.bb_per_100.to_bits()), "{}", x.agent);
    }
    assert_eq!((ca.decisions, ca.searched, ca.multiway), (cb.decisions, cb.searched, cb.multiway));
    assert!(agent(&bp, multi(256)).with_two_cache(MIN_MULTI_CACHE - 1).is_err());
}

/// A multiway round is solved once for the searcher, whatever hand it holds and at whichever
/// of its decisions in the round it is asked (LBR6 asks hundreds of questions a deal): the
/// `solves` count says how many solves ran.
#[test]
fn a_round_is_solved_once_for_every_hand_and_decision_in_it() {
    let bp = blueprint();
    let agent = agent(&bp, multi(iterations()));
    let s = flop_of_three(11);
    let mut hands = 0;
    for c in (0..NUM_COMBOS).step_by(97) {
        let hole = combo_cards(c);
        if s.board().iter().any(|b| hole.contains(b)) {
            continue;
        }
        probs_of(&agent, &s, hole);
        hands += 1;
    }
    let c = agent.take_counts();
    assert_eq!((c.decisions, c.solves), (hands, 1), "{c:?}");
    // Seat 3 checks: seat 0 solves the round for itself (a solve is the searcher's, its own
    // decisions frozen to what it played), once however often it is asked.
    let mut t = s.clone();
    t.apply(Action::Check).unwrap();
    let hole = (0..NUM_COMBOS)
        .map(combo_cards)
        .find(|h| h.iter().all(|c| !t.board().contains(c)))
        .unwrap();
    probs_of(&agent, &t, hole);
    probs_of(&agent, &t, hole);
    assert_eq!(agent.take_counts().solves, 1, "seat 0's solve, once");
}

/// A multiway solve is counted where it runs: a range query that runs the round's solve (as
/// LBR6 asks before the searcher acts) counts the solve and no decision, and the decision
/// after it reuses that solve.
#[test]
fn a_multiway_solve_a_range_query_runs_is_counted_once() {
    let bp = blueprint();
    let agent = agent(&bp, multi(iterations()));
    let s = flop_of_three(11);
    let hands: Vec<[Card; 2]> = (0..NUM_COMBOS)
        .step_by(97)
        .map(combo_cards)
        .filter(|h| s.board().iter().all(|b| !h.contains(b)))
        .collect();
    let mut p = vec![0.0; hands.len()];
    agent.action_prob_for_range(&PublicState::new(&s), Action::Check, &hands, &mut p);
    let c = agent.take_counts();
    assert_eq!((c.decisions, c.solves), (0, 1), "{c:?}");
    probs_of(&agent, &s, hands[0]);
    let c = agent.take_counts();
    assert_eq!((c.decisions, c.multiway, c.solves), (1, 1, 0), "{c:?}");
}

/// `agent`'s range answers at `state` are its play, hand by hand: over every seventh combo
/// off the board, for each action any of them plays and for a fold when there is a bet to
/// call (the question LBR6 asks), the answer is each hand's own probability of the action,
/// to 1e-12 (Mark 3's range path rounds apart from its play, by about 1e-16). With
/// `range_first`, a range query runs before any play, and so runs any solve the decision
/// needs; otherwise the play runs it. The largest gap.
fn reads_as_it_plays<S: Strategy + ?Sized>(agent: &S, state: &State, range_first: bool) -> f64 {
    let public = PublicState::new(state);
    let hands: Vec<[Card; 2]> = (0..NUM_COMBOS)
        .step_by(7)
        .map(combo_cards)
        .filter(|h| state.board().iter().all(|b| !h.contains(b)))
        .collect();
    let range = |action: Action| {
        let mut out = vec![f64::NAN; hands.len()];
        agent.action_prob_for_range(&public, action, &hands, &mut out);
        out
    };
    let legal = state.legal_actions();
    let first = range_first.then(|| {
        let a = if legal.fold {
            Action::Fold
        } else {
            Action::Check
        };
        (a, range(a))
    });
    let plays: Vec<Vec<(Action, f64)>> = hands.iter().map(|&h| probs_of(agent, state, h)).collect();
    let mut asked = Vec::new();
    if legal.fold {
        asked.push(Action::Fold);
    }
    for &(a, _) in plays.iter().flatten() {
        if !asked.contains(&a) {
            asked.push(a);
        }
    }
    let check = |a: Action, got: &[f64]| {
        let mut gap = 0.0f64;
        for ((hand, play), &read) in hands.iter().zip(&plays).zip(got) {
            let p = play.iter().find(|x| x.0 == a).map_or(0.0, |x| x.1);
            assert!(
                (read - p).abs() <= 1e-12,
                "{a:?} with {hand:?} after {:?}: read {read}, played {p}",
                state.history()
            );
            gap = gap.max((read - p).abs());
        }
        gap
    };
    let mut gap = 0.0f64;
    for &a in &asked {
        gap = gap.max(check(a, &range(a)));
    }
    if let Some((a, got)) = first {
        gap = gap.max(check(a, &got));
    }
    gap
}

/// A legal action of any size: a fold, a check or call, or a raise (the minimum, all in, or
/// anything between), as LBR6's bets off the searcher's menu are.
fn random_action(state: &State, rng: &mut Rng) -> Action {
    let legal = state.legal_actions();
    loop {
        match rng.below(4) {
            0 if legal.fold => return Action::Fold,
            1 if legal.check => return Action::Check,
            1 if legal.call.is_some() => return Action::Call,
            2 | 3 => {
                if let Some(r) = legal.raise {
                    let to = match rng.below(3) {
                        0 => r.min_to,
                        1 => r.max_to,
                        _ => r.min_to + rng.below((r.max_to - r.min_to + 1) as usize) as u32,
                    };
                    return Action::RaiseTo(to);
                }
            }
            _ => {}
        }
    }
}

/// What LBR6 reads of the searcher in pots of three or more is what it plays, hand by hand
/// (A6's condition; `six.rs` has the pots of two): at every decision from flops of three
/// played out, multiway rounds searched (after bets on and off its menu, so re-solved too),
/// past the flop's second raise and in pots that fall to two, the range answer is each
/// hand's own probability of the action, exactly, whether a range query or a play ran the
/// round's solve. A hand the solve never met (Mark 3's to play) is read as Mark 3 plays it.
#[test]
fn what_lbr6_reads_of_it_is_what_it_plays_hand_by_hand() {
    let bp = blueprint();
    let agent = agent(&bp, multi(iterations()));
    let mut rng = Rng::new(13);
    let (mut decisions, mut multiway) = (0, 0);
    let mut gap = 0.0f64;
    for seed in 0..8 {
        let mut s = flop_of_three(20 + seed);
        while let Some(seat) = s.current_player() {
            let public = PublicState::new(&s);
            gap = gap.max(reads_as_it_plays(&agent, &s, decisions % 2 == 0));
            multiway += matches!(agent.searched(&public), Some(Subgame::Multiway(_))) as usize;
            decisions += 1;
            let action = if decisions % 2 == 0 {
                random_action(&s, &mut rng)
            } else {
                let mine = probs_of(&agent, &s, s.hole_cards(seat));
                let w: Vec<f64> = mine.iter().map(|x| x.1).collect();
                mine[rng.sample(&w)].0
            };
            s.apply(action).unwrap();
        }
    }
    let c = agent.take_counts();
    println!(
        "{decisions} decisions, {multiway} in multiway rounds, the largest gap {gap:e}: {c:?}"
    );
    assert!(decisions > 20 && multiway > 10 && c.multiway > 10, "{c:?}");
}

/// In the latency harness (`blueprint::latency::command`, as `search table-latency` runs it),
/// a seat from the hook is opened once, records the same set from the same seed, decides
/// every point itself in time, and `run`'s report has its counts under `seats`: its solves
/// and the multiway decisions it searched. A run without such a seat has no `seats`.
#[test]
fn in_the_latency_harness_it_is_timed_and_its_counts_reported() {
    use blueprint::latency::{command, Latency, LatencySeat};

    let bp = blueprint();
    let opened = std::sync::Mutex::new(0);
    let hook = |name: &str, _: &Latency<'_>| -> Option<Result<LatencySeat, String>> {
        if name != "s6" {
            return None;
        }
        *opened.lock().unwrap() += 1;
        let a = Arc::new(agent(
            &bp,
            multi(if cfg!(debug_assertions) { 256 } else { 2_048 }),
        ));
        let counted = Arc::clone(&a);
        Some(Ok(LatencySeat {
            agent: strategy_agent("s6", a),
            label: "search6:test".into(),
            report: Box::new(move || search::seat6::report(&counted)),
        }))
    };
    let dir = std::env::temp_dir().join(format!("search-latency6-{}", std::process::id()));
    let _ = std::fs::remove_dir_all(&dir);
    std::fs::create_dir_all(&dir).unwrap();
    let path = |f: &str| dir.join(f).display().to_string();
    let run = |args: &[&str]| {
        let args: Vec<String> = args.iter().map(|s| s.to_string()).collect();
        command(&args, &hook)
    };
    let deals = if cfg!(debug_assertions) { "2" } else { "6" };
    for out in ["set.json", "again.json"] {
        run(&[
            "record",
            "--agents",
            "s6,call,call,s6",
            "--deals",
            deals,
            "--seed",
            "3",
            "--stack",
            "20",
            "--out",
            &path(out),
        ])
        .unwrap();
    }
    assert_eq!(
        *opened.lock().unwrap(),
        2,
        "once a command, for both its seats"
    );
    let set = std::fs::read_to_string(path("set.json")).unwrap();
    assert_eq!(set, std::fs::read_to_string(path("again.json")).unwrap());
    let n = serde_json::from_str::<serde_json::Value>(&set).unwrap()["points"]
        .as_array()
        .unwrap()
        .len() as u64;
    assert!(n > 10, "{n} decisions");

    run(&[
        "run",
        "--agent",
        "s6",
        "--fallback",
        "call",
        "--sets",
        &path("set.json"),
        "--out",
        &path("report.json"),
    ])
    .unwrap();
    let r: serde_json::Value =
        serde_json::from_str(&std::fs::read_to_string(path("report.json")).unwrap()).unwrap();
    let all = &r["groups"]["all"];
    assert_eq!(all["n"].as_u64(), Some(n), "{all}");
    assert_eq!(all["fallbacks"].as_u64(), Some(0), "{all}");
    let c = &r["seats"]["search6:test"];
    assert_eq!(c["decisions"].as_u64(), Some(n), "{c}");
    assert!(c["multiway"].as_u64().unwrap() > 0, "{c}");
    let solves = c["solves"].as_u64().unwrap();
    assert!(solves > 0 && solves <= n, "{c}");

    run(&[
        "run",
        "--agent",
        "call",
        "--fallback",
        "call",
        "--sets",
        &path("set.json"),
        "--out",
        &path("bots.json"),
    ])
    .unwrap();
    let r: serde_json::Value =
        serde_json::from_str(&std::fs::read_to_string(path("bots.json")).unwrap()).unwrap();
    assert!(r.get("seats").is_none(), "no seat of the hook's");
    std::fs::remove_dir_all(&dir).unwrap();
}
