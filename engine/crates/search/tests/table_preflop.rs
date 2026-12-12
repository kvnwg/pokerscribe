//! The preflop search at a table, in pots of two (ROADMAP 4.1 item 2c), on a small trained
//! four-seat blueprint at 20 big blinds with its preflop leaf tables:
//!
//! - Off, it is the blueprint, bit for bit, at every decision of hands with raises of any
//!   size and limps; on, it is still the blueprint wherever it doesn't search, and it
//!   searches exactly where the rule says: before the flop, in a pot of two, after another
//!   seat's action more than one big blind from every size of the menu (a limp where the menu
//!   has no call included), from the later of the pot becoming one of two and just after
//!   that action.
//! - A searched decision is legal, its range reading is play's own number, its ranges at the
//!   root are the blueprint's readings of the actions before it, its flop starts are valued
//!   from the tables, and it repeats exactly.
//! - An action off the solve's tree is solved again with the searcher's earlier decision
//!   fixed.
//! - Its counts (`take_counts`) follow the rule decision by decision, and `search lbr6`
//!   reads `pfsearch:` names as the bindings do and refuses what it can't play.
//! - The folded seats' chips are in the pot the preflop solve plays for: with them a call
//!   is right with every hand, without them not.

use std::sync::Arc;

use abstract_game::{
    class_from_name, preflop_class, Bucketer, Card, Menus, Offers, Size, Street, TableGame,
    TableMenus,
};
use blueprint::{StrategyFile, TableBlueprint};
use cfr::{Mccfr, MccfrConfig, Rng, Sampling, Solver};
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Config, Deal, State};
use search::cards::{combo_cards, NUM_COMBOS};
use search::leaf::{
    build_reference, BuildConfig, Header, LeafGame, LeafTables, Start, MODICUM_LANES,
};
use search::solve::{solve_preflop, Inputs, LeafBlueprint, Settings};
use search::street::{pot_seats, Kind};
use search::table_leaf::TableLeaves;
use search::table_preflop::{
    lbr6_searcher, off_menu_by, preflop_leaf, split_name, split_settings, Play, PreflopCounts,
    TablePreflop, TablePreflopSettings, OPTION_KEYS,
};
use search::PreflopSettings;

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

/// The blueprint, trained briefly on one thread, and its preflop leaf tables.
fn setup() -> (Arc<TableBlueprint<Category>>, Arc<LeafTables>) {
    let iterations = if cfg!(debug_assertions) { 300 } else { 3_000 };
    let mut solver = Mccfr::new(table_game(), MccfrConfig::new(Sampling::External, 5));
    solver.run(iterations);
    let file = StrategyFile::from_table_solver(&solver, None, None, 0.0).file;
    let bp = TableBlueprint::new(table_game(), file).unwrap();
    let leaves = TableLeaves::new(&bp, Start::Flop);
    let nodes = leaves.leaf_nodes(Start::Flop);
    assert!(!nodes.is_empty());
    let config = BuildConfig {
        deals: if cfg!(debug_assertions) { 400 } else { 4_000 },
        seed: 9,
        block: 1_000,
        lanes: MODICUM_LANES,
        start: Start::Flop,
        rake: nlhe::Rake::NONE,
    };
    let q = build_reference(&leaves, &nodes, &config);
    let header = Header {
        nodes: nodes.clone(),
        buckets: leaves.leaf_cells(Start::Flop),
        start: Start::Flop,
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
    (Arc::new(bp), Arc::new(LeafTables::new(header, q)))
}

fn on() -> TablePreflopSettings {
    TablePreflopSettings {
        iterations: 100,
        ..TablePreflopSettings::default()
    }
}

/// A hand of four at 2,000 chips, the button in seat 2 (the small blind seat 3, the big
/// blind seat 0, seat 1 first to act), the cards from `seed`, after `actions`.
fn hand(seed: u64, actions: &[Action]) -> State {
    let config = Config::new(&[STACK; PLAYERS], 50, 100, 0, 2).unwrap();
    let mut rng = Rng::new(seed);
    let mut cards: Vec<Card> = (0..52).collect();
    for i in 0..2 * PLAYERS + 5 {
        let j = i + rng.below(52 - i);
        cards.swap(i, j);
    }
    let hole: Vec<[Card; 2]> = (0..PLAYERS)
        .map(|k| [cards[2 * k], cards[2 * k + 1]])
        .collect();
    let board: [Card; 5] = cards[2 * PLAYERS..2 * PLAYERS + 5].try_into().unwrap();
    let mut s = State::new(&config, Deal::new(&hole, board).unwrap()).unwrap();
    for &a in actions {
        s.apply(a).unwrap();
    }
    s
}

fn probs(s: &dyn Strategy, state: &State, hole: [Card; 2]) -> Vec<(Action, f64)> {
    let mut p = ActionProbs::new();
    s.action_probs(&PublicState::new(state), hole, &mut p);
    p.as_slice().to_vec()
}

/// The same answers, bit for bit.
fn same(a: &[(Action, f64)], b: &[(Action, f64)]) -> bool {
    a.len() == b.len()
        && a.iter()
            .zip(b)
            .all(|(x, y)| x.0 == y.0 && x.1.to_bits() == y.1.to_bits())
}

/// A random legal action: a fold, a check or call, or a raise of any size (the minimum,
/// all in, or anything between).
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

/// Where the rule says the search of the seat to act at `state` starts, worked out from the
/// hand: `None` after the flop, in a pot of more than two, or with no action of another
/// seat before the flop off the menu by more than a big blind.
fn expected_root(state: &State) -> Option<usize> {
    if state.street() != Street::Preflop {
        return None;
    }
    state.current_player()?;
    let (trigger, two) = expected_scan(state);
    Some(two?.max(trigger? + 1))
}

/// For the seat to act at `state` before the flop: the first action of another seat off the
/// menu by more than a big blind, and where the pot became one of two (numbers of actions).
fn expected_scan(state: &State) -> (Option<usize>, Option<usize>) {
    let me = state.current_player().unwrap();
    let history = state.history();
    let menus = menus();
    let mut real = hand(0, &[]);
    let in_hand = |s: &State| (0..PLAYERS).filter(|&k| !s.is_folded(k)).count();
    let (mut two, mut trigger) = (None, None);
    for (i, m) in history.iter().enumerate() {
        let mut menu = Vec::new();
        menus.actions(&real, &mut menu);
        if trigger.is_none() && m.seat as usize != me && off_menu_by(&real, &menu, m.action, 100.0)
        {
            trigger = Some(i);
        }
        real.apply(m.action).unwrap();
        if two.is_none() && in_hand(&real) == 2 {
            two = Some(i + 1);
        }
    }
    (trigger, two)
}

#[test]
fn off_menu_by_measures_sizes_in_chips() {
    let s = hand(1, &[]);
    // Seat 1 first to act: fold, an open to 300 and all in (no limp for it).
    let mut menu = Vec::new();
    menus().actions(&s, &mut menu);
    assert_eq!(menu, vec![Fold, RaiseTo(300), RaiseTo(STACK)]);
    let off = |a: Action| off_menu_by(&s, &menu, a, 100.0);
    assert!(!off(Fold), "a fold never is");
    assert!(off(Call), "a limp, 200 from the open");
    assert!(
        !off(RaiseTo(400)),
        "100 from the open: not more than a big blind"
    );
    assert!(off(RaiseTo(401)));
    assert!(off(RaiseTo(1_000)));
    assert!(!off(RaiseTo(1_900)), "100 from all in");
    assert!(!off(RaiseTo(STACK)));
    // With a call on the menu, a call is on it and so is a raise near the bet it matches.
    let with_call = [Fold, Call, RaiseTo(300)];
    assert!(!off_menu_by(&s, &with_call, Call, 100.0));
    assert!(!off_menu_by(&s, &with_call, RaiseTo(200), 100.0));
}

#[test]
fn the_root_is_the_later_of_a_pot_of_two_and_the_first_action_off_the_menu() {
    let (bp, tables) = setup();
    let agent = TablePreflop::new(Arc::clone(&bp), Some(tables), Some(on())).unwrap();
    let root = |actions: &[Action]| agent.root(&PublicState::new(&hand(3, actions)));
    // An open to 7 big blinds (4 from the menu's 3), two folds: the big blind searches from
    // the pot of two, the open's reading in its range.
    assert_eq!(root(&[RaiseTo(700), Fold, Fold]), Some(3));
    // An open to 3.5 is within a big blind of the menu's: the blueprint plays.
    assert_eq!(root(&[RaiseTo(350), Fold, Fold]), None);
    // A limp where the menu has none (the smallest open is 2 big blinds away).
    assert_eq!(root(&[Call, Fold, Fold]), Some(3));
    // Three in the pot: no search.
    assert_eq!(root(&[RaiseTo(700), Call, Fold]), None);
    // On the menu until the big blind 3-bets to 12 (the menu has all in only): the opener
    // searches from just after it, the big blind never on its own raise.
    assert_eq!(root(&[RaiseTo(300), Fold, Fold]), None);
    assert_eq!(root(&[RaiseTo(300), Fold, Fold, RaiseTo(1_200)]), Some(4));
    // The opener's own odd open doesn't start its search.
    assert_eq!(root(&[RaiseTo(700), Fold, Fold, RaiseTo(STACK)]), None);
    // After the flop the blueprint plays.
    assert_eq!(root(&[RaiseTo(700), Fold, Fold, Call]), None);
    // Off, never.
    let off = TablePreflop::new(bp, None, None).unwrap();
    assert!(!off.searches());
    assert_eq!(
        off.root(&PublicState::new(&hand(3, &[RaiseTo(700), Fold, Fold]))),
        None
    );
}

#[test]
fn off_it_is_the_blueprint_and_on_it_searches_only_where_the_rule_says() {
    let (bp, tables) = setup();
    let off = TablePreflop::new(Arc::clone(&bp), Some(Arc::clone(&tables)), None).unwrap();
    let agent = TablePreflop::new(Arc::clone(&bp), Some(tables), Some(on())).unwrap();
    let mut rng = Rng::new(11);
    let (mut decisions, mut searched, mut table_leaves) = (0, 0, 0);
    // The counts the agent should give: its preflop decisions, those after another seat's
    // action off the menu, and those in a pot of two.
    let mut want_counts = PreflopCounts::default();
    for seed in 0..300 {
        let mut state = hand(100 + seed, &[]);
        while let Some(seat) = state.current_player() {
            let public = PublicState::new(&state);
            let hole = state.hole_cards(seat);
            if state.street() == Street::Preflop {
                want_counts.preflop += 1;
                let (trigger, two) = expected_scan(&state);
                want_counts.off_menu += trigger.is_some() as u64;
                want_counts.two += (trigger.is_some() && two.is_some()) as u64;
            }
            let blueprint = probs(&*bp, &state, hole);
            assert!(
                same(&probs(&off, &state, hole), &blueprint),
                "off is the blueprint"
            );
            let want = expected_root(&state);
            assert_eq!(agent.root(&public), want, "{:?}", state.history());
            let got = probs(&agent, &state, hole);
            decisions += 1;
            match want {
                None => {
                    assert!(agent.plan(&public).is_none());
                    assert!(same(&got, &blueprint), "{:?}", state.history());
                }
                Some(_) => {
                    let plan = agent
                        .plan(&public)
                        .unwrap_or_else(|| panic!("not searched: {:?}", state.history()));
                    searched += 1;
                    table_leaves += plan.solve.table_leaves;
                    let legal = state.legal_actions();
                    let total: f64 = got.iter().map(|x| x.1).sum();
                    assert!((total - 1.0).abs() < 1e-9, "{got:?}");
                    for &(a, p) in &got {
                        assert!(legal.allows(a), "{a:?}");
                        let mut r = [0.0];
                        agent.action_prob_for_range(&public, a, &[hole], &mut r);
                        assert!((r[0] - p).abs() < 1e-12, "{a:?}: {} against {p}", r[0]);
                    }
                }
            }
            // The range reading where it doesn't search is the blueprint's too.
            if want.is_none() {
                for &(a, p) in &blueprint {
                    let mut r = [0.0];
                    agent.action_prob_for_range(&public, a, &[hole], &mut r);
                    let mut b = [0.0];
                    bp.action_prob_for_range(&public, a, &[hole], &mut b);
                    assert_eq!(r[0].to_bits(), b[0].to_bits(), "{a:?} {p}");
                }
            }
            // A seat that searches plays its own answers (as it does in a match: its later
            // decisions re-solve with them fixed); the others play the blueprint's or a
            // random action.
            let a = if want.is_none() && rng.below(2) == 0 {
                random_action(&state, &mut rng)
            } else {
                let mut p = ActionProbs::new();
                for &(a, x) in &got {
                    p.push(a, x);
                }
                p.sample(rng.below(1 << 30) as f64 / (1u64 << 30) as f64)
                    .unwrap()
            };
            state.apply(a).unwrap();
        }
    }
    println!("{searched} of {decisions} decisions searched");
    assert!(decisions > 1_000, "{decisions}");
    assert!(searched > 20, "{searched} of {decisions}");
    assert!(table_leaves > 0, "flop starts valued from the tables");
    // Its counts: one a decision asked of it (the plans and range questions above add
    // none), each pot of two searched or played by the blueprint.
    let c = agent.take_counts();
    println!("{c:?}");
    assert_eq!(
        (c.preflop, c.off_menu, c.two),
        (want_counts.preflop, want_counts.off_menu, want_counts.two)
    );
    assert!(
        c.off_menu > c.two,
        "some pots of three or more after an action off the menu"
    );
    assert_eq!(c.searched + c.fallback, c.two);
    assert!(c.searched as usize > 20 && c.searched <= c.two, "{c:?}");
    assert!(c.solves > 0, "{c:?}");
    assert_eq!(agent.take_counts(), PreflopCounts::default(), "taken");
    // Off, it counts its preflop decisions and nothing else.
    let c = off.take_counts();
    assert_eq!(c.preflop, want_counts.preflop);
    assert_eq!(
        c,
        PreflopCounts {
            preflop: c.preflop,
            ..PreflopCounts::default()
        }
    );
}

#[test]
fn a_searched_decision_starts_from_the_real_pot_with_the_blueprints_ranges() {
    let (bp, tables) = setup();
    let agent = TablePreflop::new(Arc::clone(&bp), Some(Arc::clone(&tables)), Some(on())).unwrap();
    let line = [RaiseTo(700), Fold, Fold];
    let state = hand(5, &line);
    let public = PublicState::new(&state);
    let plan = agent.plan(&public).expect("searched");
    // The root is the real state: a pot of two, the big blind out of position, the small
    // blind's 50 chips dead in it.
    let root = &plan.solve.tree.nodes[0].state;
    assert_eq!(root.history().len(), 3);
    assert_eq!(pot_seats(root), [0, 1]);
    assert_eq!(root.pot(), 100 + 700 + 50);
    assert_eq!(plan.solve.tree.seats, [0, 1]);
    assert_eq!(plan.player, 0);
    assert_eq!(plan.node, 0);
    assert!(plan.solve.table_leaves > 0);
    // The ranges there: the opener's open read by the blueprint (between its open and all
    // in, averaged over the mapping's draw), the big blind's untouched.
    let ranges = agent.root_ranges(&public, 3, [0, 1]);
    assert!(ranges[0].iter().all(|&w| w == 1.0));
    let hands: Vec<[Card; 2]> = (0..NUM_COMBOS).map(combo_cards).collect();
    let mut p = vec![0.0; NUM_COMBOS];
    bp.mapped_action_prob_for_range(&PublicState::new(&hand(5, &[])), line[0], &hands, &mut p);
    assert_eq!(ranges[1], p);
    assert!(p.iter().any(|&x| x < 1.0) && p.iter().any(|&x| x > 0.0));
    // The solve is the preflop solve from that root with those ranges, out of position
    // first, bit for bit; with the ranges the other way round it isn't.
    let solve = |weights: [&[f64]; 2]| {
        let inputs = Inputs {
            start: root,
            board: &[],
            weights,
            extras: Vec::new(),
            frozen: Vec::new(),
            searcher: 0,
        };
        let s = on().solve_settings();
        solve_preflop(&*bp, Some(&*tables), &menus(), &s, &inputs)
            .unwrap()
            .strategy
    };
    assert_eq!(plan.solve.strategy, solve([&ranges[0], &ranges[1]]));
    assert_ne!(plan.solve.strategy, solve([&ranges[1], &ranges[0]]));
    // A root just after a 3-bet off the menu: the 3-bet is read into the big blind's range,
    // the open into the opener's.
    let three_bet = [RaiseTo(300), Fold, Fold, RaiseTo(1_200)];
    let state3 = hand(5, &three_bet);
    let public3 = PublicState::new(&state3);
    assert_eq!(agent.root(&public3), Some(4));
    let ranges3 = agent.root_ranges(&public3, 4, [0, 1]);
    let mut bb = vec![0.0; NUM_COMBOS];
    let before = hand(5, &three_bet[..3]);
    bp.mapped_action_prob_for_range(&PublicState::new(&before), three_bet[3], &hands, &mut bb);
    let mut opener = vec![0.0; NUM_COMBOS];
    bp.mapped_action_prob_for_range(
        &PublicState::new(&hand(5, &[])),
        three_bet[0],
        &hands,
        &mut opener,
    );
    assert_eq!(ranges3[0], bb);
    assert_eq!(ranges3[1], opener);
    assert!(bb.iter().any(|&x| x < 1.0) && bb.iter().any(|&x| x > 0.0));
    // The same answer after the caches are cleared.
    let hole = state.hole_cards(0);
    let first = probs(&agent, &state, hole);
    agent.clear();
    assert!(same(&probs(&agent, &state, hole), &first));
}

#[test]
fn an_action_off_the_solves_tree_is_solved_again_with_the_earlier_decision_fixed() {
    let (bp, tables) = setup();
    let agent = TablePreflop::new(bp, Some(tables), Some(on())).unwrap();
    // Seat 1 limps where the menu has no limp, two folds: the big blind searches, and raises
    // with the tree's open (3 big blinds; all in is the other raise).
    let line = [Call, Fold, Fold];
    let first = agent.plan(&PublicState::new(&hand(5, &line))).unwrap();
    let Kind::Decision {
        actions, children, ..
    } = &first.solve.tree.nodes[0].kind
    else {
        panic!("a decision")
    };
    assert_eq!(actions, &vec![Check, RaiseTo(300), RaiseTo(STACK)]);
    let raise = RaiseTo(300);
    let at = children[1];
    let Kind::Decision { actions: next, .. } = &first.solve.tree.nodes[at].kind else {
        panic!("the limper answers")
    };
    assert_eq!(next, &vec![Fold, Call, RaiseTo(STACK)]);
    // The limper answers on the tree, all in: the first solve goes on.
    let on_tree = hand(5, &[Call, Fold, Fold, raise, RaiseTo(STACK)]);
    let p = agent.plan(&PublicState::new(&on_tree)).unwrap();
    assert!(Arc::ptr_eq(&p.solve, &first.solve));
    // It raises to 12 big blinds instead, off the tree: solved again, with the big blind's
    // raise fixed to the strategy it was made with.
    let odd = RaiseTo(1_200);
    let off_tree = hand(5, &[Call, Fold, Fold, raise, odd]);
    let resolved = agent
        .plan(&PublicState::new(&off_tree))
        .expect("searched again");
    assert!(!Arc::ptr_eq(&resolved.solve, &first.solve));
    assert_eq!(resolved.solve.extras.len(), 1);
    assert_eq!(resolved.solve.extras[0].action, odd);
    assert_eq!(
        resolved.solve.tree.nodes[resolved.node].path,
        vec![raise, odd]
    );
    assert_eq!(resolved.solve.strategy[0], first.solve.strategy[0]);
    let legal = off_tree.legal_actions();
    for (a, _) in probs(&agent, &off_tree, off_tree.hole_cards(0)) {
        assert!(legal.allows(a), "{a:?}");
    }
}

/// No leaf tables: every flop start is checked down.
struct NoLeaves;

impl LeafBlueprint for NoLeaves {
    fn leaf_bucket(&self, hole: [Card; 2], _: &[Card]) -> u64 {
        preflop_class(hole) as u64
    }
    fn leaf_node(&self, _: &PublicState<'_>) -> Option<u32> {
        None
    }
}

/// Fold or call, nothing else.
struct FoldOrCall;

impl Offers for FoldOrCall {
    fn offer(&self, _: &State, out: &mut Vec<Action>) {
        out.extend([Fold, Call]);
    }
}

#[test]
fn the_dead_chips_are_in_the_pot_the_preflop_solve_plays_for() {
    // The big blind faces an open to 3 big blinds after the button and the small blind fold:
    // 200 to call into 650, the small blind's 50 in it, the flop checked down. Against any
    // hand every hand has more than 200 / 650 = 30.8% (32o, the worst, 32.3%), so it calls
    // with all of them; without the dead chips the price would be 200 / 600 = 33.3% and 32o
    // and 42o (33.2%) would fold.
    let state = hand(5, &[RaiseTo(300), Fold, Fold]);
    assert_eq!(state.pot(), 450);
    let uniform = vec![1.0; NUM_COMBOS];
    let inputs = Inputs {
        start: &state,
        board: &[],
        weights: [&uniform, &uniform],
        extras: Vec::new(),
        frozen: Vec::new(),
        searcher: 0,
    };
    let settings = Settings {
        preflop: Some(PreflopSettings {
            target: 0.0,
            iterations: 60,
            ..PreflopSettings::default()
        }),
        flop_parallel: false,
        ..Settings::default()
    };
    let solved = solve_preflop(&NoLeaves, None, &FoldOrCall, &settings, &inputs).unwrap();
    assert_eq!(solved.equity_leaves, 1);
    let Kind::Decision { actions, .. } = &solved.tree.nodes[0].kind else {
        panic!("a decision")
    };
    assert_eq!(actions, &vec![Fold, Call]);
    for name in ["32o", "42o", "72o", "AA"] {
        let c = class_from_name(name).unwrap() as usize;
        assert!(solved.strategy[0][c * 2 + 1] > 0.99, "{name} calls");
    }
}

/// A range floor lifts the other seat's range at the root, against every combo at weight 1
/// ([`search::floor`]), bit for bit, and never the searcher's; the solve is the preflop solve
/// with those ranges. Without a floor the ranges are the root's own. A floor outside 0 to 1
/// is refused.
#[test]
fn a_range_floor_lifts_the_other_seats_range_at_the_root_only() {
    let (bp, tables) = setup();
    let off = TablePreflop::new(Arc::clone(&bp), Some(Arc::clone(&tables)), Some(on())).unwrap();
    let f = 0.05;
    let with = |floor: f64| TablePreflopSettings {
        range_floor: Some(floor),
        ..on()
    };
    let floored =
        TablePreflop::new(Arc::clone(&bp), Some(Arc::clone(&tables)), Some(with(f))).unwrap();
    assert_eq!(
        TablePreflopSettings::default().range_floor,
        None,
        "off by default"
    );
    let line = [RaiseTo(700), Fold, Fold];
    let state = hand(5, &line);
    let public = PublicState::new(&state);
    let root = off.root_ranges(&public, 3, [0, 1]);
    assert!(Arc::ptr_eq(
        &off.searched_ranges(&public, 3, [0, 1], 0),
        &root
    ));
    // The big blind (player 0) searches: the opener's range is floored, its own isn't.
    let r = floored.searched_ranges(&public, 3, [0, 1], 0);
    assert_eq!(r[0], root[0]);
    let mut want = root[1].clone();
    search::floor::apply(&mut want, &search::floor::uniform(), 0, f);
    assert_eq!(r[1], want);
    assert!(r[1].iter().all(|&w| w > 0.0));
    assert!(root[1].contains(&0.0), "the reading left some combos at 0");
    // The opener searching instead: the big blind's range (every combo at weight 1, as at the
    // preflop's start) floored, its own the reading.
    let r1 = floored.searched_ranges(&public, 3, [0, 1], 1);
    assert_eq!(r1[1], root[1]);
    let mut bb = root[0].clone();
    search::floor::apply(&mut bb, &search::floor::uniform(), 0, f);
    assert_eq!(r1[0], bb);
    // The plan solves with the floored ranges.
    let plan = floored.plan(&public).expect("searched");
    let inputs = Inputs {
        start: &plan.solve.tree.nodes[0].state,
        board: &[],
        weights: [&r[0], &r[1]],
        extras: Vec::new(),
        frozen: Vec::new(),
        searcher: 0,
    };
    let s = with(f).solve_settings();
    let solved = solve_preflop(&*bp, Some(&*tables), &menus(), &s, &inputs).unwrap();
    assert_eq!(plan.solve.strategy, solved.strategy);
    assert_ne!(
        plan.solve.strategy,
        off.plan(&public).unwrap().solve.strategy
    );
    for bad in [0.0, 1.0, -0.5, f64::NAN] {
        assert!(
            TablePreflop::new(Arc::clone(&bp), Some(Arc::clone(&tables)), Some(with(bad))).is_err(),
            "{bad}"
        );
    }
}

#[test]
fn search_lbr6_reads_pfsearch_names_as_the_bindings_do() {
    use blueprint::{Load, ReadRules};
    use std::path::Path;
    // The options in the bindings' order: S1b step 3(a)'s arm, and each alone.
    let read = ReadRules::parse("never-all-in+near-all-in").unwrap();
    assert_eq!(
        split_name("/m/B.bps?tables=/a/k10&read=never-all-in+near-all-in&map=1").unwrap(),
        (
            Path::new("/m/B.bps"),
            Some(Path::new("/a/k10")),
            Some(Load::Map),
            read
        )
    );
    assert_eq!(
        split_name("/m/B.bps").unwrap(),
        (Path::new("/m/B.bps"), None, None, ReadRules::default())
    );
    assert_eq!(split_name("/m/B.bps?map=0").unwrap().2, Some(Load::Read));
    assert_eq!(
        split_name("/m/B.bps?read=near-all-in").unwrap().3.name(),
        "near-all-in"
    );
    assert_eq!(
        split_name("/m/B.bps?tables=/a/k10").unwrap().1,
        Some(Path::new("/a/k10"))
    );
    // Refused: another order, an unknown option, a bad map or read rule.
    for bad in [
        "/m/B.bps?read=never-all-in&tables=/a/k10",
        "/m/B.bps?map=1&read=never-all-in",
        "/m/B.bps?bogus=1",
    ] {
        assert!(
            split_name(bad).unwrap_err().contains("in this order"),
            "{bad}"
        );
    }
    assert!(split_name("/m/B.bps?map=yes")
        .unwrap_err()
        .contains("map=1 or map=0"));
    assert!(split_name("/m/B.bps?read=sometimes")
        .unwrap_err()
        .contains("never-all-in"));
}

#[test]
fn search_lbr6_takes_pfsearch_names_and_refuses_what_it_cant_play() {
    use blueprint::Load;
    for other in [
        "blueprint:/m/table.bps",
        "search6:/m/table.bps",
        "call",
        "/m/table.bps",
    ] {
        assert!(lbr6_searcher(other, None, Load::Read).is_none(), "{other}");
    }
    let refused = |name: &str| match lbr6_searcher(name, None, Load::Read) {
        Some(Err(e)) => e,
        Some(Ok(_)) => panic!("{name} is opened"),
        None => panic!("{name} isn't the hook's"),
    };
    assert!(refused("pfsearch:/m/table.bps?bogus=1").contains("in this order"));
    let missing = refused("pfsearch:/nonexistent/table.bps?tables=/t&read=never-all-in&map=1");
    assert!(missing.starts_with("/nonexistent/table.bps:"), "{missing}");
    // A file without a table spec (as this file's in-memory blueprints are) isn't one.
    let mut solver = Mccfr::new(table_game(), MccfrConfig::new(Sampling::External, 5));
    solver.run(10);
    let dir = std::env::temp_dir().join(format!("pfsearch-names-{}", std::process::id()));
    std::fs::create_dir_all(&dir).unwrap();
    let path = dir.join("no-spec.bps");
    StrategyFile::from_table_solver(&solver, None, None, 0.0)
        .file
        .save(&path)
        .unwrap();
    let name = format!("pfsearch:{}", path.display());
    assert!(
        refused(&name).contains("is for table strategy files"),
        "{name}"
    );
    std::fs::remove_dir_all(&dir).unwrap();
}

/// The preflop search's options in a `pfsearch:` name (S1b's trade-offs p1, p3 and p5): with
/// none the name and the settings are what they were, bit for bit; each sets its field; the
/// rest of the name reads as before; a bad value, a key twice, or another option after them
/// is refused; the label writes the ones that differ from the default.
#[test]
fn the_preflop_options_of_a_name_set_the_search_and_nothing_else() {
    use search::solve::LeafChoice;
    use std::path::PathBuf;
    let d = TablePreflopSettings::default();
    for name in [
        "/m/B.bps",
        "/m/B.bps?tables=/a/k10&read=never-all-in+near-all-in&map=1",
    ] {
        let (rest, s) = split_settings(name).unwrap();
        assert_eq!(rest, name);
        assert_eq!(s, d);
        assert!(s.options().is_empty());
    }
    let (rest, s) = split_settings(
        "/m/B.bps?read=never-all-in&map=1&pf-trigger=0.25&pf-iters=1_600&pf-target=0.0025\
         &pf-leaf-choice=both&pf-play=final&pf-floor=0.02&pf-leaf=/x/B.bps.pfleaf80",
    )
    .unwrap();
    assert_eq!(rest, "/m/B.bps?read=never-all-in&map=1");
    assert_eq!(
        split_name(rest).unwrap(),
        split_name("/m/B.bps?read=never-all-in&map=1").unwrap()
    );
    assert_eq!(
        s,
        TablePreflopSettings {
            trigger_bb: 0.25,
            target: 0.0025,
            iterations: 1600,
            leaf_choice: LeafChoice::Both,
            play: Play::Final,
            parallel: true,
            range_floor: Some(0.02),
            leaf: Some(PathBuf::from("/x/B.bps.pfleaf80")),
        }
    );
    assert_eq!(
        s.options(),
        [
            "pf-trigger=0.25",
            "pf-target=0.0025",
            "pf-iters=1600",
            "pf-leaf-choice=both",
            "pf-play=final",
            "pf-floor=0.02",
            "pf-leaf=B.bps.pfleaf80"
        ]
    );
    // The default's values written out are the default.
    let (_, same) = split_settings(
        "/m/B.bps?pf-trigger=1&pf-target=0.01&pf-iters=400&pf-leaf-choice=opponent&pf-play=average",
    )
    .unwrap();
    assert_eq!(same, d);
    assert_eq!(d.trigger_bb, 1.0);
    assert_eq!((d.target, d.iterations), (0.01, 400));
    // First after `?`.
    let (rest, s) = split_settings("/m/B.bps?pf-iters=800").unwrap();
    assert_eq!((rest, s.iterations), ("/m/B.bps", 800));
    assert_eq!(OPTION_KEYS.len(), 7);
    for (bad, why) in [
        ("pf-trigger=-1", "0 or more"),
        ("pf-trigger=x", "0 or more"),
        ("pf-target=-0.1", "0 or more"),
        ("pf-iters=0", "positive"),
        ("pf-leaf-choice=me", "opponent or both"),
        ("pf-play=last", "average or final"),
        ("pf-floor=1", "strictly between"),
        ("pf-floor=0", "strictly between"),
        ("pf-leaf=", "a file"),
        ("pf-iters=1&pf-iters=2", "twice"),
        ("pf-iters=1&map=1", "come last"),
        ("pf-bogus=1", "come last"),
        ("pf-iters", "KEY=VALUE"),
    ] {
        let e = split_settings(&format!("/m/B.bps?map=1&{bad}")).unwrap_err();
        assert!(e.contains(why), "{bad}: {e}");
    }
    // `search lbr6` reads them too, and opens the file the name gives.
    let missing = match lbr6_searcher(
        "pfsearch:/nonexistent/table.bps?map=1&pf-iters=0",
        None,
        blueprint::Load::Read,
    ) {
        Some(Err(e)) => e,
        _ => panic!("refused"),
    };
    assert!(missing.contains("positive"), "{missing}");
}

/// `pf-leaf` names the preflop leaf tables: the search looks for that file, not `<file>.pfleaf`.
#[test]
fn the_preflop_leaf_tables_are_the_named_file() {
    let strategy = std::path::Path::new("/nonexistent/table.bps");
    let named = TablePreflopSettings {
        leaf: Some("/nonexistent/other.pfleaf80".into()),
        ..TablePreflopSettings::default()
    };
    let e = preflop_leaf(strategy, &named, blueprint::Load::Read)
        .err()
        .unwrap()
        .to_string();
    assert!(e.contains("/nonexistent/other.pfleaf80"), "{e}");
    let e = preflop_leaf(
        strategy,
        &TablePreflopSettings::default(),
        blueprint::Load::Read,
    )
    .err()
    .unwrap()
    .to_string();
    assert!(e.contains("/nonexistent/table.bps.pfleaf"), "{e}");
}
