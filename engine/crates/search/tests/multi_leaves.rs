//! The multiway solver's leaves (Phase 8b, S3c): the depth rule stops the tree where the plan
//! says, each seat able to act picks a continuation at a leaf from its own hand only, the
//! continuations bias the strategy as Phase 7's leaves do, rollouts
//! through a table blueprint match the exact expectation of the rest of the hand (the check
//! Q3 at a small size), a solve with leaves is the same on any number of threads, and a seat
//! learns the continuation that pays it most.

use std::collections::HashMap;
use std::sync::Arc;

use abstract_game::{
    preflop_class, raises_this_street, Bucketer, Menus, Size, Street, TableGame, TableMenus,
};
use blueprint::{StrategyFile, TableBlueprint};
use cfr::{Game, Mccfr, MccfrConfig, Node, Rng, Sampling, Solver};
use lbr::{card_mask, combo_cards, ActionProbs, PublicState, Strategy, NUM_COMBOS};
use nlhe::{parse_card, Action, Card, Config, Deal, EvalRanker, State, MAX_PLAYERS};
use search::multi::game::round_start;
use search::multi::rollout::biased_probs;
use search::multi::{
    DepthRule, ExactHands, Kind, MultiGame, MultiSettings, MultiSolve, MultiSpot, MultiState,
    MultiTree, Rollout, StrategyRollout, CONTINUATIONS,
};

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

const PLAYERS: usize = 4;
const STACK: u32 = 2_000;

fn table_game() -> TableGame<Category> {
    use Size::*;
    let menus = TableMenus::from_menus(&Menus {
        streets: [
            vec![vec![Times(3.0), AllIn], vec![AllIn]],
            vec![vec![Pot(0.75), AllIn], vec![AllIn]],
            vec![vec![Pot(1.0), AllIn], vec![AllIn]],
            vec![vec![AllIn]],
        ],
        limp: true,
    });
    TableGame::new(PLAYERS, STACK / 100, &menus, Category, 1 << 22).unwrap()
}

/// A table blueprint of four at 20 big blinds, trained briefly on one thread.
fn blueprint() -> Arc<TableBlueprint<Category>> {
    let iterations = if cfg!(debug_assertions) { 300 } else { 3_000 };
    let mut solver = Mccfr::new(table_game(), MccfrConfig::new(Sampling::External, 5));
    solver.run(iterations);
    let file = StrategyFile::from_table_solver(&solver, None, None, 0.0).file;
    Arc::new(TableBlueprint::new(table_game(), file).unwrap())
}

/// Bets of half and the whole pot, raises all in only.
fn search_menus() -> Menus {
    use Size::*;
    let later = vec![vec![Pot(0.5), Pot(1.0)], vec![AllIn], vec![]];
    Menus {
        streets: [vec![vec![Times(2.5)]], later.clone(), later.clone(), later],
        limp: true,
    }
}

fn cards(s: &str) -> Vec<Card> {
    s.split_whitespace()
        .map(|c| parse_card(c).unwrap())
        .collect()
}

/// Four seats of 20 big blinds (button 0): the seat after the big blind folds, the others
/// call and check, then `checks` more checks.
fn three_in(checks: usize) -> State {
    let config = Config::new(&[STACK; PLAYERS], 50, 100, 0, 0).unwrap();
    let mut actions = vec![Action::Fold, Action::Call, Action::Call, Action::Check];
    actions.extend(std::iter::repeat_n(Action::Check, checks));
    round_start(&config, &actions)
}

fn random_range(seed: u64, n: usize, board: &[Card]) -> Vec<f64> {
    let mask = card_mask(board);
    let mut rng = Rng::new(seed);
    let mut w = vec![0.0; NUM_COMBOS];
    let mut placed = 0;
    while placed < n {
        let k = rng.below(NUM_COMBOS);
        let [a, b] = combo_cards(k);
        if mask & ((1 << a) | (1 << b)) != 0 || w[k] > 0.0 {
            continue;
        }
        w[k] = 0.05 + rng.next_f64();
        placed += 1;
    }
    w
}

/// Ranges for every seat in the hand (`None` for the folded one).
fn ranges_for(start: &State, board: &[Card], seed: u64, n: usize) -> Vec<Option<Vec<f64>>> {
    (0..start.num_players())
        .map(|s| (!start.is_folded(s)).then(|| random_range(seed + s as u64, n, board)))
        .collect()
}

fn refs(r: &[Option<Vec<f64>>]) -> Vec<Option<&[f64]>> {
    r.iter().map(|x| x.as_deref()).collect()
}

#[test]
fn the_depth_rule_stops_where_the_plan_says() {
    assert_eq!(
        DepthRule::for_round(Street::Flop, 3),
        DepthRule {
            next_card: true,
            raises: Some(2)
        }
    );
    assert_eq!(DepthRule::for_round(Street::Turn, 4), DepthRule::END);
    for players in [5, 6] {
        assert_eq!(
            DepthRule::for_round(Street::Turn, players),
            DepthRule {
                next_card: true,
                raises: None
            }
        );
    }
    assert_eq!(DepthRule::for_round(Street::River, 6), DepthRule::END);

    // A three-way flop: leaves at the turn's card and right after the second raise.
    let start = three_in(0);
    assert_eq!(start.street(), Street::Flop);
    let tree = MultiTree::build(
        &start,
        &search_menus(),
        &[],
        DepthRule::for_round(Street::Flop, 3),
    );
    let (mut at_card, mut at_raise) = (0, 0);
    for id in 0..tree.len() as u32 {
        let n = tree.node(id);
        let s = tree.state(id);
        match n.kind {
            Kind::Decision => {
                assert_eq!(s.street(), Street::Flop, "no decision after the flop");
                assert!(
                    raises_this_street(s) < 2,
                    "no decision after the second raise"
                );
            }
            Kind::Leaf => {
                assert!(!s.is_terminal());
                if s.street() == Street::Turn {
                    at_card += 1;
                } else {
                    assert_eq!(s.street(), Street::Flop);
                    assert_eq!(raises_this_street(s), 2);
                    at_raise += 1;
                }
                let mut choosers = 0u8;
                for seat in 0..PLAYERS {
                    if !s.is_folded(seat) && s.stacks()[seat] > 0 {
                        choosers |= 1 << seat;
                    }
                }
                assert_eq!(tree.choosers(id), choosers);
                assert_eq!(choosers & 1 << 3, 0, "the folded seat never picks");
            }
            Kind::Chance => {
                // Only an all-in runout deals a card: nobody acts after it.
                let child = tree.node(tree.chance_child(id));
                assert!(matches!(child.kind, Kind::Chance | Kind::Terminal));
            }
            Kind::Terminal => {}
        }
    }
    assert!(at_card > 0 && at_raise > 0, "{at_card} {at_raise}");
    assert_eq!(tree.leaves(), at_card + at_raise);

    // Five on the turn: leaves at the river's card.
    let config = Config::new(&[10_000; 5], 50, 100, 0, 0).unwrap();
    let mut actions = vec![Action::Call; 4];
    actions.push(Action::Check);
    actions.extend(std::iter::repeat_n(Action::Check, 5));
    let start = round_start(&config, &actions);
    assert_eq!(start.street(), Street::Turn);
    let tree = MultiTree::build(
        &start,
        &search_menus(),
        &[],
        DepthRule::for_round(Street::Turn, 5),
    );
    assert!(tree.leaves() > 0);
    for id in 0..tree.len() as u32 {
        let s = tree.state(id);
        match tree.node(id).kind {
            Kind::Decision => assert_eq!(s.street(), Street::Turn),
            Kind::Leaf => assert_eq!(s.street(), Street::River),
            _ => {}
        }
    }
}

/// Deals `game`'s root with seed `seed` and follows `path` (decision indices) to a node.
fn reach(game: &MultiGame<ExactHands>, seed: u32, path: &[usize]) -> MultiState {
    let mut s = game.root();
    game.apply(&mut s, seed);
    for &i in path {
        game.apply(&mut s, i as u32);
    }
    s
}

/// The decision indices from the root to every leaf.
fn leaf_paths(tree: &MultiTree) -> Vec<(u32, Vec<usize>)> {
    fn go(tree: &MultiTree, id: u32, path: &mut Vec<usize>, out: &mut Vec<(u32, Vec<usize>)>) {
        match tree.node(id).kind {
            Kind::Decision => {
                for i in 0..tree.num_actions(id) {
                    path.push(i);
                    go(tree, tree.child(id, i), path, out);
                    path.pop();
                }
            }
            Kind::Leaf => out.push((id, path.clone())),
            _ => {}
        }
    }
    let mut out = Vec::new();
    go(tree, 0, &mut Vec::new(), &mut out);
    out
}

#[test]
fn picks_are_simultaneous_and_the_rollout_pays_every_chip() {
    let bp = blueprint();
    let start = three_in(0);
    let board = cards("Kh 8d 5c");
    let ranges = ranges_for(&start, &board, 1, 60);
    let tree = MultiTree::build(
        &start,
        &search_menus(),
        &[],
        DepthRule::for_round(Street::Flop, 3),
    );
    let game = MultiGame::new(tree, &board, &refs(&ranges), 0.0, ExactHands)
        .unwrap()
        .with_rollout(Arc::new(StrategyRollout::new(bp)));
    let pot = start.pot() as f64;
    let mut scratch = Vec::new();
    let mut rng = Rng::new(4);
    for (leaf, path) in leaf_paths(game.tree()) {
        let s = reach(&game, 7, &path);
        assert_eq!(s.node, leaf);
        let pickers: Vec<usize> = (0..PLAYERS)
            .filter(|&seat| game.tree().choosers(leaf) & (1 << seat) != 0)
            .collect();
        // Each picker in seat order, four continuations, a key of its own hand only.
        let mut keys = HashMap::new();
        for first in 0..CONTINUATIONS as u32 {
            let mut t = s;
            for (k, &seat) in pickers.iter().enumerate() {
                assert_eq!(game.node(&t), Node::Player(game.player_of(seat).unwrap()));
                let mut actions = Vec::new();
                game.legal_actions(&t, &mut actions);
                assert_eq!(actions, vec![0, 1, 2, 3]);
                let key = game.info_key(&t);
                assert_eq!(
                    key,
                    MultiGame::<ExactHands>::pick_key(leaf, seat, t.hands[seat] as usize)
                );
                // The earlier picks don't show.
                assert_eq!(*keys.entry(seat).or_insert(key), key);
                game.apply(&mut t, if k == 0 { first } else { 2 });
            }
            assert_eq!(game.node(&t), Node::Chance);
            let seed = game.sample_chance(&t, &mut rng, &mut scratch);
            game.apply(&mut t, seed);
            assert_eq!(game.node(&t), Node::Terminal);
            assert_eq!(t.choices[pickers[0]], first as u8);
            // Every chip in the pot goes somewhere, and the folded seat gets nothing.
            let total: f64 = (0..PLAYERS).map(|seat| game.seat_utility(&t, seat)).sum();
            assert_eq!(total, pot);
            assert_eq!(game.seat_utility(&t, 3), 0.0);
        }
    }
}

#[test]
fn the_continuations_bias_the_strategy_as_phase_7s_leaves_do() {
    // Continuation k > 0 multiplies the probability of kind k - 1 (folding; checking or
    // calling; betting or raising, all sizes together) by 5, then renormalizes.
    assert_eq!(search::leaf::BIAS, 5.0);
    let mut facing = ActionProbs::new();
    facing.push(Action::Fold, 0.2);
    facing.push(Action::Call, 0.5);
    facing.push(Action::RaiseTo(600), 0.2);
    facing.push(Action::RaiseTo(2_000), 0.1);
    let mut first = ActionProbs::new();
    first.push(Action::Check, 0.6);
    first.push(Action::RaiseTo(300), 0.4);
    let cases: [(&ActionProbs, u8, Vec<f64>); 8] = [
        (&facing, 0, vec![0.2, 0.5, 0.2, 0.1]),
        (&facing, 1, vec![1.0 / 1.8, 0.5 / 1.8, 0.2 / 1.8, 0.1 / 1.8]),
        (&facing, 2, vec![0.2 / 3.0, 2.5 / 3.0, 0.2 / 3.0, 0.1 / 3.0]),
        (&facing, 3, vec![0.2 / 2.2, 0.5 / 2.2, 1.0 / 2.2, 0.5 / 2.2]),
        (&first, 0, vec![0.6, 0.4]),
        // Nothing to fold: folding's bias changes nothing.
        (&first, 1, vec![0.6, 0.4]),
        (&first, 2, vec![3.0 / 3.4, 0.4 / 3.4]),
        (&first, 3, vec![0.6 / 2.6, 2.0 / 2.6]),
    ];
    let mut out = Vec::new();
    for (probs, choice, want) in cases {
        biased_probs(probs, choice, &mut out);
        assert_eq!(out.len(), want.len());
        for (got, want) in out.iter().zip(&want) {
            assert!((got - want).abs() < 1e-12, "choice {choice}: {out:?}");
        }
    }
}

/// What `seat` wins from `state` on (each seat picking `choices[seat]`), exactly: every
/// remaining board card and every action of the strategy, from the root (`root[seat]`
/// counted back in).
fn exact_rest(
    bp: &TableBlueprint<Category>,
    state: &State,
    choices: &[u8; MAX_PLAYERS],
    root: &[u32; MAX_PLAYERS],
) -> [f64; MAX_PLAYERS] {
    match state.current_player() {
        None => {
            let paid = state.payouts(&EvalRanker).unwrap();
            std::array::from_fn(|s| paid[s] as f64 + root[s] as f64)
        }
        Some(seat) => {
            let mut probs = ActionProbs::new();
            bp.action_probs(&PublicState::new(state), state.hole_cards(seat), &mut probs);
            let mut w = Vec::new();
            biased_probs(&probs, choices[seat], &mut w);
            let mut out = [0.0; MAX_PLAYERS];
            for (&(a, _), &p) in probs.as_slice().iter().zip(&w) {
                if p == 0.0 {
                    continue;
                }
                let mut next = state.clone();
                next.apply(a).unwrap();
                let v = exact_rest(bp, &next, choices, root);
                for s in 0..MAX_PLAYERS {
                    out[s] += p * v[s];
                }
            }
            out
        }
    }
}

#[test]
#[cfg_attr(
    debug_assertions,
    ignore = "slow in a debug build: cargo test --release"
)]
fn rollouts_match_the_exact_rest_of_the_hand() {
    // Q3 at a small size: leaves at the river's card of a three-way turn (seat 3 folded
    // before the flop, so its cards are made up in every rollout).
    let bp = blueprint();
    let start = three_in(3);
    assert_eq!(start.street(), Street::Turn);
    let board = cards("Kh 8d 5c 2s");
    let ranges = ranges_for(&start, &board, 11, 80);
    let depth = DepthRule {
        next_card: true,
        raises: None,
    };
    let tree = MultiTree::build(&start, &search_menus(), &[], depth);
    let game = MultiGame::new(tree, &board, &refs(&ranges), 0.0, ExactHands)
        .unwrap()
        .with_rollout(Arc::new(StrategyRollout::new(bp.clone())));
    let rollouts = 2_000;
    let mut rng = Rng::new(21);
    let mut scratch = Vec::new();
    let (mut within, mut cases) = (0, 0);
    let mut worst: f64 = 0.0;
    let leaves = leaf_paths(game.tree());
    assert!(leaves.len() >= 10, "{}", leaves.len());
    for (k, (leaf, path)) in leaves.iter().enumerate() {
        let s = reach(&game, 1_000 + k as u32, path);
        let pickers: Vec<usize> = (0..PLAYERS)
            .filter(|&seat| game.tree().choosers(*leaf) & (1 << seat) != 0)
            .collect();
        for _ in 0..2 {
            let mut t = s;
            for _ in &pickers {
                game.apply(&mut t, rng.below(CONTINUATIONS) as u32);
            }
            // The exact rest: the river card uniform over the cards left (the board and
            // the holders' hands out), then every action of the biased strategy.
            let leaf_state = game.tree().state(*leaf);
            let mut used = card_mask(&board);
            let mut hole = [[0 as Card; 2]; PLAYERS];
            for (seat, h) in hole.iter_mut().enumerate() {
                if !start.is_folded(seat) {
                    *h = combo_cards(t.hands[seat] as usize);
                    used |= (1 << h[0]) | (1 << h[1]);
                }
            }
            let mut want = [0.0; MAX_PLAYERS];
            let rivers: Vec<Card> = (0..52).filter(|&c| used & (1 << c) == 0).collect();
            for &river in &rivers {
                // The folded seat's made-up cards change nothing: it never acts again.
                let u = used | 1 << river;
                let mut free = (0..52u8).filter(|&c| u & (1 << c) == 0);
                hole[3] = [free.next().unwrap(), free.next().unwrap()];
                let b = [board[0], board[1], board[2], board[3], river];
                let state = leaf_state.with_deal(Deal::new(&hole, b).unwrap()).unwrap();
                let v = exact_rest(&bp, &state, &t.choices, game.tree().root_committed());
                for s in 0..MAX_PLAYERS {
                    want[s] += v[s] / rivers.len() as f64;
                }
            }
            // The rollouts, through the game.
            let mut sum = [0.0; MAX_PLAYERS];
            let mut sq = [0.0; MAX_PLAYERS];
            for _ in 0..rollouts {
                let mut r = t;
                let seed = game.sample_chance(&r, &mut rng, &mut scratch);
                game.apply(&mut r, seed);
                for seat in 0..PLAYERS {
                    let x = game.seat_utility(&r, seat);
                    sum[seat] += x;
                    sq[seat] += x * x;
                }
            }
            for &seat in &pickers {
                let mean = sum[seat] / rollouts as f64;
                let var = (sq[seat] / rollouts as f64 - mean * mean).max(0.0);
                let se = (var / rollouts as f64).sqrt();
                let gap = (mean - want[seat]).abs();
                cases += 1;
                if gap <= 3.0 * se + 1e-9 {
                    within += 1;
                }
                let z = if se > 0.0 { gap / se } else { 0.0 };
                worst = worst.max(z);
                assert!(
                    gap <= 5.0 * se + 1e-9,
                    "seat {seat}: {mean} against {}",
                    want[seat]
                );
            }
        }
    }
    println!(
        "{} leaves: {within} of {cases} within 3 SE, the largest gap {worst:.2} SE",
        leaves.len()
    );
    assert!(within as f64 >= 0.97 * cases as f64, "{within} of {cases}");
}

#[test]
fn a_solve_with_leaves_is_the_same_on_any_number_of_threads() {
    let bp = blueprint();
    let start = three_in(0);
    let board = cards("Kh 8d 5c");
    let ranges = ranges_for(&start, &board, 31, 30);
    let rollout: Arc<dyn Rollout> = Arc::new(StrategyRollout::new(bp));
    let spot = MultiSpot {
        start: &start,
        board: &board,
        ranges: refs(&ranges),
        extras: &[],
        depth: DepthRule::for_round(Street::Flop, 3),
        rollout: Some(rollout),
        frozen: &[],
    };
    let iterations = if cfg!(debug_assertions) { 128 } else { 1_280 };
    let run = |threads| {
        let settings = MultiSettings {
            iterations,
            batch: 32,
            threads,
            seed: 3,
            ..MultiSettings::default()
        };
        let s = MultiSolve::solve(&spot, &search_menus(), ExactHands, &settings).unwrap();
        let table = s.solver().table();
        let mut picks = 0;
        let mut out = Vec::new();
        for (&key, set) in table.keys().iter().zip(table.sets()) {
            let mut probs = vec![0.0; set.num_actions as usize];
            s.solver().average(key, &mut probs);
            if (key >> 20) & 0x800 != 0 {
                picks += 1;
            }
            out.push((key, probs.iter().map(|p| p.to_bits()).collect::<Vec<_>>()));
        }
        assert!(picks > 0, "picks met at the leaves");
        out
    };
    let one = run(1);
    assert!(run(3) == one);
    // Without a rollout, a tree with leaves is refused.
    let none = MultiSpot {
        rollout: None,
        ..spot
    };
    assert!(MultiSolve::new(
        &none,
        &search_menus(),
        ExactHands,
        &MultiSettings::default()
    )
    .is_err());
}

/// A rollout that pays a seat 50 starting stacks for continuation 2 and nothing otherwise
/// (each seat still pays what it put in). The prize outweighs any pot, so every seat wants
/// to reach a leaf and the picks are on the path.
struct PaysForTwo;

const PRIZE: i64 = 50 * STACK as i64;

impl Rollout for PaysForTwo {
    fn play(
        &self,
        state: State,
        choices: &[u8; MAX_PLAYERS],
        _rng: &mut Rng,
    ) -> [i64; MAX_PLAYERS] {
        let committed = state.committed();
        std::array::from_fn(|s| {
            if s >= state.num_players() {
                0
            } else if choices[s] == 2 {
                PRIZE - committed[s] as i64
            } else {
                -(committed[s] as i64)
            }
        })
    }
}

#[test]
#[cfg_attr(
    debug_assertions,
    ignore = "slow in a debug build: cargo test --release"
)]
fn a_seat_learns_the_continuation_that_pays_it_most() {
    let start = three_in(0);
    let board = cards("Kh 8d 5c");
    let ranges = ranges_for(&start, &board, 41, 20);
    let spot = MultiSpot {
        start: &start,
        board: &board,
        ranges: refs(&ranges),
        extras: &[],
        depth: DepthRule::for_round(Street::Flop, 3),
        rollout: Some(Arc::new(PaysForTwo)),
        frozen: &[],
    };
    let settings = MultiSettings {
        iterations: 64_000,
        threads: 4,
        ..MultiSettings::default()
    };
    let s = MultiSolve::solve(&spot, &search_menus(), ExactHands, &settings).unwrap();
    // Hands played under the average profile: at every pick reached, the paying
    // continuation's probability. (A pick its seat never reaches under its own profile, as
    // after a bet it doesn't make, keeps the uniform average of a set never averaged: in
    // external sampling a seat's average grows only where the other seats' traversals reach
    // it under its current strategy.)
    let game = s.game();
    let mut rng = Rng::new(8);
    let mut scratch = Vec::new();
    let (mut picks, mut paying) = (0, 0.0);
    for _ in 0..4_000 {
        let mut t = game.root();
        loop {
            match game.node(&t) {
                Node::Terminal => break,
                Node::Chance => {
                    let a = game.sample_chance(&t, &mut rng, &mut scratch);
                    game.apply(&mut t, a);
                }
                Node::Player(_) => {
                    let mut actions = Vec::new();
                    game.legal_actions(&t, &mut actions);
                    let mut probs = vec![0.0; actions.len()];
                    s.solver().average(game.info_key(&t), &mut probs);
                    if game.tree().node(t.node).kind == Kind::Leaf {
                        picks += 1;
                        paying += probs[2];
                    }
                    let i = rng.sample(&probs);
                    game.apply(&mut t, actions[i]);
                }
            }
        }
    }
    let share = paying / picks as f64;
    println!("{picks} picks reached, {share:.3} on the paying continuation on average");
    assert!(picks > 1_000);
    assert!(share > 0.95, "{share}");
}
