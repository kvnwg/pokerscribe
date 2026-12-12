//! S1b's S_pf (`docs/research/runs/s1b/b_lab/PREREG_PF.md`): Mark 4's agent `search6` with
//! the table's preflop search of pots of two on ([`Search6::with_preflop`]), on a small
//! trained four-seat blueprint at 20 big blinds with its preflop leaf tables:
//!
//! - Before the flop it is the table preflop search ([`TablePreflop`]) on the same blueprint
//!   with the same settings and tables, bit for bit, in its play and its range readings;
//!   after the flop, at a seat whose own preflop decisions the search never played, it is
//!   the agent without it, bit for bit; at a seat whose were, its pots of two play otherwise.
//! - The searcher's own preflop actions are read by what it played: at the flop its range is
//!   the preflop solve's reading of its call, everyone else's the blueprint's, and the flop
//!   is solved as S2 solves it with those ranges.
//! - Its counts: the agent's, and the preflop search's as the table preflop search counts
//!   them, flat in the report (`seat6::report`), none without it.
//! - Tables that don't start the flop are refused, and so is the heads-up preflop search.

use std::sync::Arc;

use abstract_game::{preflop_class, Bucketer, Card, Menus, Size, Street, TableGame, TableMenus};
use blueprint::{StrategyFile, TableBlueprint};
use cfr::{Mccfr, MccfrConfig, Rng, Sampling, Solver};
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Config, Deal as Cards, Rake, State};
use search::leaf::{
    build_reference, BuildConfig, Header, LeafGame, LeafTables, Start, MODICUM_LANES,
};
use search::six::{Limit, Multiway, Search6, SixSettings};
use search::solve::{solve_street_with, Extras, Inputs, LeafChoice, Settings, StreetSolve};
use search::street::pot_seats;
use search::table::{ranges_at, ActionModel, TableRanges};
use search::table_leaf::TableLeaves;
use search::table_preflop::{TablePreflop, TablePreflopSettings};

use Action::{Call, Check, Fold, RaiseTo};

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

/// Before the flop an open to three times and all in, then all in; only the small blind may
/// limp.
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

fn table_game() -> TableGame<Category> {
    TableGame::new(PLAYERS, STACK_BB, &menus(), Category, 1 << 22).unwrap()
}

/// Mark 3 here, trained briefly on one thread, and its preflop leaf tables (flop starts, the
/// opponent choosing).
fn setup() -> (Arc<TableBlueprint<Category>>, Arc<LeafTables>) {
    let iterations = if cfg!(debug_assertions) { 300 } else { 3_000 };
    let mut solver = Mccfr::new(table_game(), MccfrConfig::new(Sampling::External, 5));
    solver.run(iterations);
    let file = StrategyFile::from_table_solver(&solver, None, None, 0.0).file;
    let bp = TableBlueprint::new(table_game(), file).unwrap();
    let pfleaf = leaf_tables(&bp, Start::Flop);
    (Arc::new(bp), pfleaf)
}

/// Leaf tables of `bp`'s pots of two at `start`, built in memory with the opponent's lanes.
fn leaf_tables(bp: &TableBlueprint<Category>, start: Start) -> Arc<LeafTables> {
    let leaves = TableLeaves::new(bp, start);
    let nodes = leaves.leaf_nodes(start);
    assert!(!nodes.is_empty());
    let config = BuildConfig {
        deals: if cfg!(debug_assertions) { 400 } else { 4_000 },
        seed: 9,
        block: 1_000,
        lanes: MODICUM_LANES,
        start,
        rake: Rake::NONE,
    };
    let q = build_reference(&leaves, &nodes, &config);
    let header = Header {
        nodes: nodes.clone(),
        buckets: leaves.leaf_cells(start),
        start,
        lanes: MODICUM_LANES,
        deals: config.deals,
        seed: config.seed,
        bias: search::leaf::BIAS,
        prior_deals: search::leaf::PRIOR_DEALS,
        strategy: "in memory".into(),
        strategy_hash: "0".into(),
        cell_deals: [0; 3],
        seconds: 0.0,
        rake: None,
        groups: None,
        cells: None,
    };
    Arc::new(LeafTables::new(header, q))
}

/// The searcher at small iteration counts, the opponent choosing at the flop's leaves (no
/// turn tables here: the flop's leaves are checked down).
fn settings() -> SixSettings {
    SixSettings {
        two: Settings {
            flop_iterations: 60,
            turn_iterations: 40,
            river_iterations: 200,
            flop_parallel: false,
            leaf_choice: LeafChoice::Opponent,
            ..Settings::default()
        },
        multiway: Multiway::Blueprint,
        limit: Limit::default(),
    }
}

/// The preflop search's default settings at 100 iterations a solve.
fn on() -> TablePreflopSettings {
    TablePreflopSettings {
        iterations: 100,
        ..TablePreflopSettings::default()
    }
}

/// The agent without the preflop search (S), with it (S_pf), and the table preflop search
/// alone on the same blueprint, tables and settings.
fn agents(
    bp: &Arc<TableBlueprint<Category>>,
    pfleaf: &Arc<LeafTables>,
) -> (Search6<Category>, Search6<Category>, TablePreflop<Category>) {
    let s = Search6::new(Arc::clone(bp), None, settings());
    let spf = Search6::new(Arc::clone(bp), None, settings())
        .with_preflop(Arc::clone(pfleaf), on())
        .unwrap();
    let p = TablePreflop::new(Arc::clone(bp), Some(Arc::clone(pfleaf)), Some(on())).unwrap();
    (s, spf, p)
}

/// Four at the table, 20 big blinds each, the button in seat 2 (the small blind 3, the big
/// blind 0; seat 1 acts first before the flop), dealt from `seed`, after `actions`.
fn hand(seed: u64, actions: &[Action]) -> State {
    let config = Config::new(&[STACK; PLAYERS], 50, 100, 0, 2).unwrap();
    let mut s = State::new(&config, Cards::from_seed(seed, PLAYERS, 2)).unwrap();
    for &a in actions {
        s.apply(a).unwrap();
    }
    s
}

fn probs<S: Strategy + ?Sized>(s: &S, state: &State, hole: [Card; 2]) -> Vec<(Action, f64)> {
    let mut out = ActionProbs::new();
    s.action_probs(&PublicState::new(state), hole, &mut out);
    out.as_slice().to_vec()
}

/// The same answers, bit for bit.
fn same(a: &[(Action, f64)], b: &[(Action, f64)]) -> bool {
    a.len() == b.len()
        && a.iter()
            .zip(b)
            .all(|(x, y)| x.0 == y.0 && x.1.to_bits() == y.1.to_bits())
}

/// The range readings of `a` and `b` for `action` at `state` over every combo, bit for bit.
fn same_reading<A: Strategy + ?Sized, B: Strategy + ?Sized>(
    a: &A,
    b: &B,
    state: &State,
    action: Action,
) -> bool {
    let hands: Vec<[Card; 2]> = (0..search::cards::NUM_COMBOS)
        .map(search::cards::combo_cards)
        .collect();
    let public = PublicState::new(state);
    let (mut x, mut y) = (vec![0.0; hands.len()], vec![0.0; hands.len()]);
    a.action_prob_for_range(&public, action, &hands, &mut x);
    b.action_prob_for_range(&public, action, &hands, &mut y);
    x.iter().zip(&y).all(|(p, q)| p.to_bits() == q.to_bits())
}

/// A random legal action: a fold, a check or call, or a raise of any size (the minimum, all
/// in, or anything between).
fn random_action(state: &State, rng: &mut Rng) -> Action {
    let legal = state.legal_actions();
    loop {
        match rng.below(4) {
            0 if legal.fold => return Fold,
            1 if legal.check => return Check,
            1 if legal.call.is_some() => return Call,
            2 | 3 => {
                if let Some(r) = legal.raise {
                    let to = match rng.below(3) {
                        0 => r.min_to,
                        1 => r.max_to,
                        _ => r.min_to + rng.below((r.max_to - r.min_to + 1) as usize) as u32,
                    };
                    return RaiseTo(to);
                }
            }
            _ => {}
        }
    }
}

/// The table preflop search's reading of an action, as an action model.
struct ByPlay<'a>(&'a TablePreflop<Category>);

impl ActionModel for ByPlay<'_> {
    fn probs(
        &self,
        before: &PublicState<'_>,
        action: Action,
        hands: &[[Card; 2]],
        out: &mut [f64],
    ) {
        self.0.action_prob_for_range(before, action, hands, out);
    }
}

/// S2's solve of the table's pot of two at the start of `state`'s round, with `ranges`, the
/// flop's leaves checked down.
fn direct_solve(
    bp: &TableBlueprint<Category>,
    settings: &Settings,
    start: &State,
    ranges: &TableRanges,
) -> StreetSolve {
    let seats = pot_seats(start);
    let inputs = Inputs {
        start,
        board: start.board(),
        weights: [ranges.seat(seats[0]), ranges.seat(seats[1])],
        extras: Vec::new(),
        frozen: Vec::new(),
        searcher: 0,
    };
    solve_street_with(
        bp,
        None,
        &Extras::default(),
        bp.game().menus(),
        settings,
        &inputs,
        None,
    )
    .unwrap()
}

#[test]
fn before_the_flop_it_is_the_table_preflop_search_and_after_it_the_searcher() {
    let (bp, pfleaf) = setup();
    let (s, spf, p) = agents(&bp, &pfleaf);
    let mut rng = Rng::new(7);
    let (mut preflop, mut searched, mut untouched, mut touched, mut differ) = (0, 0, 0, 0, 0);
    for seed in 0..260 {
        let mut state = hand(1_000 + seed, &[]);
        // The seats whose own preflop decisions the search played.
        let mut by_search = [false; PLAYERS];
        while let Some(seat) = state.current_player() {
            let public = PublicState::new(&state);
            let hole = state.hole_cards(seat);
            let got = probs(&spf, &state, hole);
            if state.street() == Street::Preflop {
                preflop += 1;
                let planned = p.plan(&public).is_some();
                searched += planned as usize;
                by_search[seat] |= planned;
                assert!(
                    same(&got, &probs(&p, &state, hole)),
                    "{:?}",
                    state.history()
                );
                for &(a, _) in &got {
                    assert!(same_reading(&spf, &p, &state, a), "{a:?}");
                }
            } else if !by_search[seat] {
                untouched += 1;
                assert!(
                    same(&got, &probs(&s, &state, hole)),
                    "{:?}",
                    state.history()
                );
                for &(a, _) in &got {
                    assert!(same_reading(&spf, &s, &state, a), "{a:?}");
                }
            } else {
                touched += 1;
                differ += !same(&got, &probs(&s, &state, hole)) as usize;
            }
            let legal = state.legal_actions();
            for &(a, _) in &got {
                assert!(legal.allows(a), "{a:?} at {:?}", state.history());
            }
            // Before the flop half the decisions of seats the search doesn't play are random
            // (off the menu, so that it searches); every other is the agent's.
            let a = if state.street() == Street::Preflop
                && p.plan(&public).is_none()
                && rng.below(2) == 0
            {
                random_action(&state, &mut rng)
            } else {
                let w: Vec<f64> = got.iter().map(|x| x.1).collect();
                got[rng.sample(&w)].0
            };
            state.apply(a).unwrap();
        }
    }
    println!(
        "{preflop} preflop decisions, {searched} searched; after the flop {untouched} at seats \
         it never searched before it, {touched} at seats it did ({differ} played otherwise)"
    );
    assert!(searched > 20, "{searched}");
    assert!(untouched > 50, "{untouched}");
    assert!(differ > 5, "{differ} of {touched}");

    // The counts: the searcher's as without the search (one a decision asked of it: every
    // one of S_pf, the ones after the flop of S), the preflop search's as the table preflop
    // search's, flat beside them.
    let (with, without) = (search::seat6::report(&spf), search::seat6::report(&s));
    let pc = p.take_counts();
    let n = |r: &serde_json::Value, k: &str| r[k].as_u64().unwrap_or_else(|| panic!("{k}: {r}"));
    assert_eq!(
        n(&with, "decisions"),
        (preflop + untouched + touched) as u64
    );
    assert_eq!(n(&without, "decisions"), (untouched + touched) as u64);
    for (k, v) in [
        ("preflop_decisions", pc.preflop),
        ("preflop_off_menu", pc.off_menu),
        ("preflop_two", pc.two),
        ("preflop_searched", pc.searched),
        ("preflop_fallback", pc.fallback),
    ] {
        assert_eq!(n(&with, k), v, "{k}: {with}");
    }
    assert_eq!(pc.preflop, preflop as u64);
    assert!(n(&with, "preflop_solves") > 0, "{with}");
    assert!(
        without
            .as_object()
            .unwrap()
            .keys()
            .all(|k| !k.starts_with("preflop")),
        "{without}"
    );
    assert_eq!(
        with.as_object().unwrap().len(),
        without.as_object().unwrap().len() + 6
    );
    // Taken: none left.
    let again = search::seat6::report(&spf);
    assert_eq!(n(&again, "preflop_decisions"), 0);
}

/// `agent`'s range answers at `state` are its play, hand by hand: over every seventh combo
/// off the board, for each action any of them plays and for a fold when there is a bet to
/// call (the question LBR6 asks), the answer is each hand's own probability of the action,
/// to 1e-12 (Mark 3's range path rounds apart from its play, by about 1e-16). With
/// `range_first`, a range query runs before any play, and so runs any solve the decision
/// needs; otherwise the play runs it. The largest gap.
fn reads_as_it_plays<S: Strategy + ?Sized>(agent: &S, state: &State, range_first: bool) -> f64 {
    let public = PublicState::new(state);
    let hands: Vec<[Card; 2]> = (0..search::cards::NUM_COMBOS)
        .step_by(7)
        .map(search::cards::combo_cards)
        .filter(|h| state.board().iter().all(|b| !h.contains(b)))
        .collect();
    let range = |action: Action| {
        let mut out = vec![f64::NAN; hands.len()];
        agent.action_prob_for_range(&public, action, &hands, &mut out);
        out
    };
    let legal = state.legal_actions();
    let first = range_first.then(|| {
        let a = if legal.fold { Fold } else { Check };
        (a, range(a))
    });
    let plays: Vec<Vec<(Action, f64)>> = hands.iter().map(|&h| probs(agent, state, h)).collect();
    let mut asked = Vec::new();
    if legal.fold {
        asked.push(Fold);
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

/// What LBR6 reads of S_pf is what it plays, hand by hand (A6's condition; `six.rs` and
/// `six_multi.rs` have S's pots of two and of three or more): at every decision of hands
/// played out with actions of any size, before the flop (the preflop search's pots of two,
/// and the blueprint elsewhere) and after it, the range answer is each hand's own
/// probability of the action, exactly, whether a range query or a play ran the solve.
#[test]
fn what_lbr6_reads_of_it_is_what_it_plays_hand_by_hand() {
    let (bp, pfleaf) = setup();
    let (_, spf, p) = agents(&bp, &pfleaf);
    let mut rng = Rng::new(17);
    let (mut decisions, mut preflop, mut searched) = (0, 0, 0);
    let mut gap = 0.0f64;
    for seed in 0..160 {
        let mut state = hand(2_000 + seed, &[]);
        while let Some(seat) = state.current_player() {
            let public = PublicState::new(&state);
            gap = gap.max(reads_as_it_plays(&spf, &state, decisions % 2 == 0));
            if state.street() == Street::Preflop {
                preflop += p.plan(&public).is_some() as usize;
            } else {
                searched += spf.searched(&public).is_some() as usize;
            }
            decisions += 1;
            let action = if decisions % 2 == 0 {
                random_action(&state, &mut rng)
            } else {
                let mine = probs(&spf, &state, state.hole_cards(seat));
                let w: Vec<f64> = mine.iter().map(|x| x.1).collect();
                mine[rng.sample(&w)].0
            };
            state.apply(action).unwrap();
        }
    }
    println!(
        "{decisions} decisions: {preflop} by the preflop search, {searched} after the flop; \
         the largest gap {gap:e}"
    );
    assert!(decisions > 300 && preflop > 10 && searched > 20);
}

#[test]
fn its_own_preflop_actions_are_read_by_what_it_played() {
    let (bp, pfleaf) = setup();
    let (s, spf, p) = agents(&bp, &pfleaf);
    // Seat 1 opens to 7 big blinds (4 from the menu's 3), the button and the small blind
    // fold: the big blind (seat 0) searches the rest of the preflop and calls.
    let line = [RaiseTo(700), Fold, Fold];
    let before = hand(17, &line);
    assert!(p.plan(&PublicState::new(&before)).is_some(), "searched");
    let flop = hand(17, &[RaiseTo(700), Fold, Fold, Call]);
    assert_eq!(flop.street(), Street::Flop);
    assert_eq!(pot_seats(&flop), [0, 1]);
    let public = PublicState::new(&flop);

    // The big blind's range at the flop: its call read by the preflop solve's strategy;
    // the opener's by the blueprint. Without the search, both by the blueprint.
    let by_play = ByPlay(&p);
    let by_mark_3 = |_: Street, _: usize| -> &dyn ActionModel { &*bp };
    let mine = |_: Street, seat: usize| -> &dyn ActionModel {
        if seat == 0 {
            &by_play
        } else {
            &*bp
        }
    };
    let plain = ranges_at(&public, Street::Flop, by_mark_3).ranges;
    let want = ranges_at(&public, Street::Flop, mine).ranges;
    assert_eq!(*spf.round_ranges(&public, Street::Flop, 0), want);
    assert_eq!(*s.round_ranges(&public, Street::Flop, 0), plain);
    assert_ne!(
        want.seat(0),
        plain.seat(0),
        "the solve's call isn't the blueprint's"
    );
    assert_eq!(want.seat(1), plain.seat(1));
    // The opener never searched before the flop: its own view is the blueprint's either way.
    assert_eq!(*spf.round_ranges(&public, Street::Flop, 1), plain);

    // The flop is S2's solve of the pot with those ranges, bit for bit.
    let two = settings().two;
    let solve = direct_solve(&bp, &two, &flop, &want);
    let plan = spf.plan(&public).expect("a pot of two is searched");
    assert_eq!((plan.node, plan.player), (0, 0));
    assert_eq!(
        plan.solve.strategy, solve.strategy,
        "the flop solve, bit for bit"
    );
    assert_eq!(plan.solve.combos, solve.combos);
    let without = s.plan(&public).unwrap();
    assert_eq!(
        without.solve.strategy,
        direct_solve(&bp, &two, &flop, &plain).strategy
    );
    assert_ne!(without.solve.strategy, plan.solve.strategy);

    // Each of the big blind's combos at the flop: the chance the search called with it (the
    // solve's, the blueprint's for a combo the solve left out), 0 for one the flop holds.
    let hands: Vec<[Card; 2]> = (0..search::cards::NUM_COMBOS)
        .map(search::cards::combo_cards)
        .collect();
    let mut call = vec![0.0; hands.len()];
    p.action_prob_for_range(&PublicState::new(&before), Call, &hands, &mut call);
    let board = &flop.board()[..3];
    for (c, h) in hands.iter().enumerate() {
        let live = !board.contains(&h[0]) && !board.contains(&h[1]);
        let w = if live { call[c] } else { 0.0 };
        assert_eq!(want.seat(0)[c].to_bits(), w.to_bits(), "{h:?}");
    }
    assert!(call.iter().any(|&c| c > 0.0) && call.iter().any(|&c| c < 1.0));
}

#[test]
fn only_preflop_leaf_tables_are_taken() {
    let (bp, _) = setup();
    let turn = leaf_tables(&bp, Start::Turn);
    let e = Search6::new(Arc::clone(&bp), None, settings())
        .with_preflop(turn, on())
        .err()
        .unwrap();
    assert!(e.contains("start the flop"), "{e}");
}

#[test]
#[should_panic(expected = "with_preflop")]
fn the_heads_up_preflop_search_is_refused_pointing_at_this_one() {
    let (bp, _) = setup();
    let mut s = settings();
    s.two.preflop = Some(Default::default());
    Search6::new(bp, None, s);
}
