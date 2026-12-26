//! Phase 8b, S2: leaf tables for a table blueprint's pots of two. The leaves are the turn
//! starts with two seats in, found again here from the real betting; each one's walk gives
//! the out-of-position player's net chips in every lane as an independent expectation over
//! the real game does (`nlhe`'s own payouts, the blueprint's stored strategy, the biased
//! lanes); the build in parts matches the reference bit for bit; and a flop solve at a table
//! values its leaves from these tables.

use abstract_game::{
    preflop_class, table_root, Bucketer, Card, EvalRanker, Menus, Size, Street, TableGame,
    TableMenus, TableNext,
};
use blueprint::{StrategyFile, TableBlueprint};
use cfr::{Mccfr, MccfrConfig, Rng, Sampling, Solver};
use lbr::PublicState;
use nlhe::{Action, Config, Deal as Cards, Rake, State};
use rayon::prelude::*;
use search::cards::{combo_cards, NUM_COMBOS};
use search::leaf::{
    biased, build_part, build_reference, lane_choices, BuildConfig, Deal, Header, LeafGame,
    LeafTables, Start, BOTH_LANES, MAX_LANES,
};
use search::solve::{solve_street, Inputs, Settings};
use search::street::pot_seats;
use search::table_leaf::TableLeaves;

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

fn table_game() -> TableGame<Category> {
    TableGame::new(PLAYERS, STACK_BB, &menus(), Category, 1 << 22).unwrap()
}

/// A table blueprint of four at 20 big blinds, trained briefly on one thread.
fn blueprint() -> TableBlueprint<Category> {
    let iterations = if cfg!(debug_assertions) { 300 } else { 3_000 };
    let mut solver = Mccfr::new(table_game(), MccfrConfig::new(Sampling::External, 5));
    solver.run(iterations);
    let file = StrategyFile::from_table_solver(&solver, None, None, 0.0).file;
    TableBlueprint::new(table_game(), file).unwrap()
}

/// Every turn start of the table tree with two seats in, found from the real betting: its
/// node and the line to it.
fn two_seat_turn_starts(bp: &TableBlueprint<Category>) -> Vec<(u32, Vec<Action>)> {
    fn go(
        bp: &TableBlueprint<Category>,
        id: u32,
        state: &State,
        line: &mut Vec<Action>,
        out: &mut Vec<(u32, Vec<Action>)>,
    ) {
        let tree = bp.game().tree();
        if state.street() == Street::Turn {
            let n = state.num_players();
            if (0..n).filter(|&s| !state.is_folded(s)).count() == 2 {
                out.push((id, line.clone()));
            }
            return;
        }
        let actions: Vec<Action> = tree.actions(id).collect();
        for (i, a) in actions.into_iter().enumerate() {
            let mut s = state.clone();
            s.apply(a).unwrap();
            match tree.next(id, i) {
                TableNext::Node(c) => {
                    line.push(a);
                    go(bp, c, &s, line, out);
                    line.pop();
                }
                TableNext::End(_) => assert!(s.is_terminal()),
            }
        }
    }
    let mut out = Vec::new();
    let root = table_root(PLAYERS, STACK_BB).unwrap();
    go(bp, 0, &root, &mut Vec::new(), &mut out);
    out
}

/// The two seats of a pot by position, found by hand: the first one still in after the
/// button (seat 0) is out of position.
fn by_position(state: &State) -> [usize; 2] {
    let n = state.num_players();
    let seats: Vec<usize> = (1..=n)
        .map(|k| k % n)
        .filter(|&s| !state.is_folded(s))
        .collect();
    assert_eq!(seats.len(), 2);
    [seats[0], seats[1]]
}

/// The real hand of the line, with `cards` dealt (two a seat, then the board).
fn replay(line: &[Action], cards: &[Card]) -> State {
    let stacks = vec![STACK_BB * 100; PLAYERS];
    let config = Config::new(&stacks, 50, 100, 0, 0).unwrap();
    let hole: Vec<[Card; 2]> = (0..PLAYERS)
        .map(|s| [cards[2 * s], cards[2 * s + 1]])
        .collect();
    let board: [Card; 5] = cards[2 * PLAYERS..2 * PLAYERS + 5].try_into().unwrap();
    let mut s = State::new(&config, Cards::new(&hole, board).unwrap()).unwrap();
    for &a in line {
        s.apply(a).unwrap();
    }
    s
}

/// The out-of-position seat's net chips over the hand in every lane, from `state` at node
/// `id`, by the real game: each seat's stored strategy for its real bucket, biased as the
/// lane says for the player in position (the lane's first choice) or out of position (its
/// second), and `nlhe`'s payouts at the end.
fn expected(
    bp: &TableBlueprint<Category>,
    id: u32,
    state: &State,
    seats: [usize; 2],
) -> [f64; MAX_LANES] {
    let tree = bp.game().tree();
    let seat = state.current_player().unwrap();
    assert_eq!(tree.node(id).player as usize, seat);
    let street = state.street();
    let board = &state.deal().board[..street.board_len()];
    let bucket = Category.bucket(state.hole_cards(seat), board);
    let probs = bp.strategy(id, bucket);
    let actions: Vec<Action> = tree.actions(id).collect();
    let kinds: Vec<usize> = actions
        .iter()
        .map(|a| match a {
            Action::Fold => 0,
            Action::Check | Action::Call => 1,
            Action::RaiseTo(_) => 2,
        })
        .collect();
    let mut children = Vec::new();
    for (i, &a) in actions.iter().enumerate() {
        let mut s = state.clone();
        s.apply(a).unwrap();
        children.push(match tree.next(id, i) {
            TableNext::Node(c) => expected(bp, c, &s, seats),
            TableNext::End(_) => {
                assert!(s.is_terminal());
                [s.payouts(&EvalRanker).unwrap()[seats[0]] as f64; MAX_LANES]
            }
        });
    }
    let slot = usize::from(seat == seats[0]);
    let mut out = [0.0; MAX_LANES];
    let mut w = vec![0.0; probs.len()];
    for (lane, o) in out.iter_mut().enumerate() {
        match lane_choices(BOTH_LANES, lane)[slot] {
            0 => w.copy_from_slice(&probs),
            c => biased(&probs, &kinds, c - 1, &mut w),
        }
        *o = (0..probs.len()).map(|a| w[a] * children[a][lane]).sum();
    }
    out
}

/// The deal the leaf walk sees for these real cards: the player in position in the small
/// blind's slot.
fn leaf_deal(state: &State, seats: [usize; 2]) -> Deal {
    let [oop, ip] = seats;
    let board = &state.deal().board;
    let (h_ip, h_oop) = (state.hole_cards(ip), state.hole_cards(oop));
    let mut buckets = [[0u64; 2]; 3];
    for (s, len) in [3usize, 4, 5].into_iter().enumerate() {
        buckets[s] = [
            Category.bucket(h_ip, &board[..len]),
            Category.bucket(h_oop, &board[..len]),
        ];
    }
    let rank = |h: [Card; 2]| {
        let cards: Vec<eval::Card> = h
            .iter()
            .chain(board)
            .map(|&c| eval::Card::from_index(c).unwrap())
            .collect();
        eval::eval(&cards)
    };
    let result = match rank(h_ip).cmp(&rank(h_oop)) {
        std::cmp::Ordering::Greater => 0,
        std::cmp::Ordering::Equal => 1,
        std::cmp::Ordering::Less => 2,
    };
    Deal {
        buckets,
        classes: [preflop_class(h_ip), preflop_class(h_oop)],
        result,
    }
}

fn shuffled(rng: &mut Rng) -> Vec<Card> {
    let mut deck: Vec<Card> = (0..52).collect();
    for i in 0..2 * PLAYERS + 5 {
        let j = i + rng.below(52 - i);
        deck.swap(i, j);
    }
    deck.truncate(2 * PLAYERS + 5);
    deck
}

#[test]
fn the_leaves_are_the_turn_starts_with_two_seats_in_and_their_walk_is_the_real_game_s() {
    let bp = blueprint();
    let leaves = TableLeaves::new(&bp, Start::Turn);
    let found = two_seat_turn_starts(&bp);
    assert!(found.len() > 20, "{}", found.len());
    assert!(leaves.multiway() > 0, "four players reach the turn too");
    assert_eq!(
        leaves.leaf_nodes(Start::Turn),
        found.iter().map(|(id, _)| *id).collect::<Vec<_>>()
    );
    assert_eq!(leaves.leaf_cells(Start::Turn), 9);
    let mut rng = Rng::new(3);
    let mut checked = 0;
    let mut by_slot = [0usize; 2];
    for (k, (id, line)) in found.iter().enumerate() {
        let cards = shuffled(&mut rng);
        let state = replay(line, &cards);
        let seats = by_position(&state);
        assert_eq!(pot_seats(&state), seats);
        let leaf = leaves.leaves()[k];
        assert_eq!((leaf.node, leaf.seats), (*id, seats));
        assert_eq!(
            leaves.committed_and_pot(*id),
            (state.committed()[seats[0]] as f64, state.pot() as f64)
        );
        assert_eq!(state.current_player(), Some(seats[0]));
        by_slot[usize::from(seats.contains(&0))] += 1;
        // Several deals at a sample of the leaves (all of them in a release build).
        if cfg!(debug_assertions) && k % 7 != 0 {
            continue;
        }
        for _ in 0..4 {
            let cards = shuffled(&mut rng);
            let state = replay(line, &cards);
            let want = expected(&bp, *id, &state, seats);
            let mut got = [0.0; MAX_LANES];
            let mut paid = [0.0; MAX_LANES];
            let d = leaf_deal(&state, seats);
            leaves.walk::<false>(&(), *id, &d, BOTH_LANES, &mut got, &mut paid);
            for lane in 0..BOTH_LANES {
                assert!(
                    (got[lane] - want[lane]).abs() < 1e-9,
                    "leaf {id}, lane {lane}: {} walked, {} expected",
                    got[lane],
                    want[lane]
                );
            }
            checked += 1;
        }
    }
    assert!(checked >= 20, "{checked}");
    // Pots with the button in them and pots without it.
    assert!(by_slot[0] > 0 && by_slot[1] > 0, "{by_slot:?}");
}

#[test]
fn the_build_in_parts_is_the_reference_bit_for_bit() {
    let bp = blueprint();
    let leaves = TableLeaves::new(&bp, Start::Turn);
    let nodes = leaves.leaf_nodes(Start::Turn);
    let config = BuildConfig {
        deals: if cfg!(debug_assertions) { 400 } else { 6_000 },
        seed: 11,
        block: 1_000,
        lanes: BOTH_LANES,
        start: Start::Turn,
        rake: Rake::NONE,
    };
    let reference = build_reference(&leaves, &nodes, &config);
    // The six-max game has no rake yet: a raked build is refused before anything is walked.
    let raked = Rake {
        basis_points: 500,
        cap: Some(300),
        no_flop_no_drop: true,
    };
    assert!(leaves.payoffs(&raked).is_err());
    let path = std::path::Path::new("in memory");
    let raked_config = BuildConfig {
        rake: raked,
        ..config
    };
    assert!(search::leaf::build(&leaves, path, &raked_config, |_| {}).is_err());
    let half = nodes.len() / 2;
    let mut parts = Vec::new();
    for range in [0..half, half..nodes.len()] {
        let part = build_part(&leaves, &nodes[range], &config, &|| false, |_| {}).unwrap();
        parts.extend(part.q);
    }
    assert_eq!(parts.len(), reference.len());
    assert!(parts
        .iter()
        .zip(&reference)
        .all(|(a, b)| a.to_bits() == b.to_bits()));
    // Shares of the pot: finite, and on average near what a pot of two splits.
    assert!(reference.iter().all(|v| v.is_finite()));
    let mean = reference.iter().map(|&v| v as f64).sum::<f64>() / reference.len() as f64;
    assert!((0.2..0.8).contains(&mean), "{mean}");
}

#[test]
fn a_flop_solve_at_a_table_values_its_leaves_from_the_tables() {
    let bp = blueprint();
    let leaves = TableLeaves::new(&bp, Start::Turn);
    let nodes = leaves.leaf_nodes(Start::Turn);
    let config = BuildConfig {
        deals: 2_000,
        seed: 5,
        block: 1_000,
        lanes: BOTH_LANES,
        start: Start::Turn,
        rake: Rake::NONE,
    };
    let q = build_reference(&leaves, &nodes, &config);
    let header = Header {
        nodes: nodes.clone(),
        buckets: leaves.leaf_cells(Start::Turn),
        start: Start::Turn,
        lanes: BOTH_LANES,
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
    let tables = LeafTables::new(header, q);
    // Four at the table, the button in seat 2: the first to act opens three times, the
    // button and the small blind fold, the big blind calls.
    let stacks = vec![STACK_BB * 100; PLAYERS];
    let config = Config::new(&stacks, 50, 100, 0, 2).unwrap();
    let mut state = State::new(&config, Cards::from_seed(17, PLAYERS, 2)).unwrap();
    for a in [
        Action::RaiseTo(300),
        Action::Fold,
        Action::Fold,
        Action::Call,
    ] {
        state.apply(a).unwrap();
    }
    assert_eq!(state.street(), Street::Flop);
    assert_eq!(pot_seats(&state), [0, 1]);
    assert!(bp.decision_point(&PublicState::new(&state)).is_some());
    let board = state.board().to_vec();
    let weights: Vec<Vec<f64>> = (0..2)
        .map(|_| {
            (0..NUM_COMBOS)
                .map(|c| {
                    let [a, b] = combo_cards(c);
                    if board.contains(&a) || board.contains(&b) {
                        0.0
                    } else {
                        1.0
                    }
                })
                .collect()
        })
        .collect();
    let inputs = Inputs {
        start: &state,
        board: &board,
        weights: [&weights[0], &weights[1]],
        extras: Vec::new(),
        frozen: Vec::new(),
        searcher: 0,
    };
    let settings = Settings {
        flop_iterations: 30,
        flop_parallel: false,
        ..Settings::default()
    };
    let menus = menus();
    let solved = solve_street(&bp, Some(&tables), &menus, &settings, &inputs, None).unwrap();
    assert!(solved.table_leaves > 0, "{}", solved.table_leaves);
    assert_eq!(
        solved.equity_leaves, 0,
        "every leaf is a turn start of the table tree"
    );
    let without = solve_street(&bp, None, &menus, &settings, &inputs, None).unwrap();
    assert_eq!(without.table_leaves, 0);
    assert_eq!(without.equity_leaves, solved.table_leaves);
    assert_ne!(
        solved.strategy, without.strategy,
        "the tables change the solve"
    );
}

/// [`search::shares`]: every pair of hands on each board at once says what deals of one pair at a time do.
#[test]
fn shares_of_all_hands_at_once_are_those_of_single_deals() {
    let bp = blueprint();
    let leaves = TableLeaves::new(&bp, Start::Flop);
    let all = leaves.leaf_nodes(Start::Flop);
    let nodes = [all[0], all[all.len() / 2], all[all.len() - 1]];
    let (boards, deals) = if cfg!(debug_assertions) { (100, 20_000) } else { (8_000, 4_000_000) };
    let own = |&node: &u32| leaves.leaf_at(node).map(|l| (node, search::shares::depth(l.behind, l.pot))).unwrap();
    let starts: Vec<_> = nodes.iter().map(own).collect();
    let made = search::shares::shares(&leaves, &starts, boards, 3, |_| ());
    assert_eq!(made.starts, starts);
    let again = search::shares::shares(&leaves, &starts, boards, 3, |_| ());
    assert!(made.values.iter().zip(&again.values).all(|(a, b)| (a - b).abs() < 1e-4), "the same boards, the same shares");
    let config = BuildConfig { deals, seed: 4, start: Start::Flop, ..Default::default() };
    let part = build_part(&leaves, &nodes, &config, &|| false, |_| ()).unwrap();
    let pairs = &search::preflop::class_tables().pairs;
    for (n, &node) in nodes.iter().enumerate() {
        let ours = made.at(starts[n]).unwrap();
        let theirs = &part.q[n * part.node_values..][..169 * 169];
        // Over all pairs, and over those where one player holds a pair, or two suited cards.
        type Kind = fn(usize) -> bool;
        let kinds: [Kind; 3] = [|_| true, |c| c / 13 == c % 13, |c| c / 13 < c % 13];
        for (k, kind) in kinds.iter().enumerate() {
            for first in [true, false] {
                let (mut sums, mut weight) = ([0.0f64; 2], 0.0);
                for (cell, w) in pairs.iter().enumerate().filter(|x| kind(if first { x.0 / 169 } else { x.0 % 169 })) {
                    sums[0] += w * f64::from(ours[cell]);
                    sums[1] += w * f64::from(theirs[cell]);
                    weight += w;
                }
                let gap = (sums[0] - sums[1]) / weight;
                let most = if cfg!(debug_assertions) { 0.15 } else { 0.03 };
                assert!(gap.abs() < most, "node {node}, kind {k}, first {first}: {gap}");
            }
        }
    }
    let path = std::env::temp_dir().join(format!("shares-{}", std::process::id()));
    made.save(&path).unwrap();
    assert_eq!(search::shares::Shares::load(&path).unwrap(), made);
    std::fs::write(&path, b"PSSHARE2 and nothing").unwrap();
    assert!(search::shares::Shares::load(&path).is_err());
    std::fs::remove_file(&path).unwrap();
}

/// [`search::patch::Tables::play`]: a hand of every class at once, walked through the file's own tree, takes home what hands dealt one at a
/// time do when the file plays them at a real table.
#[test]
fn a_flop_played_with_every_hand_is_worth_what_single_hands_win() {
    use search::patch::{Starts, Tables};
    let (tables, rounds) = (Tables::new(blueprint(), vec![]), if cfg!(debug_assertions) { 2_000 } else { 400_000 });
    let config = Config::new(&[100 * STACK_BB; PLAYERS], 50, 100, 0, 0).unwrap();
    // Everybody limps, and three see the flop after a raise.
    let lines = [vec![Action::Call, Action::Call, Action::Call, Action::Check], vec![Action::RaiseTo(300), Action::Call, Action::Fold, Action::Call]];
    for (l, line) in lines.iter().enumerate() {
        let at_flop = |seed: u64| {
            let mut state = State::from_seed(&config, seed);
            line.iter().for_each(|&a| state.apply(a).unwrap());
            assert_eq!(state.street(), Street::Flop);
            state
        };
        for who in (0..PLAYERS).filter(|&s| !at_flop(1).is_folded(s)) {
            // All hands, and pairs: what a hand takes home in pots, every one at once and dealt one at a time.
            let one = |d: u64| {
                let mut sums = [[0.0f64; 3]; 4];
                let mut state = at_flop(arena::mix(9 + l as u64, d));
                let flop = tables.flop(&state).expect("the file's own flop");
                assert_eq!(flop.readings.len(), 1);
                let (cards, pot, paid) = ((0..PLAYERS).map(|s| state.hole_cards(s)).collect::<Vec<_>>(), f64::from(state.pot()), f64::from(state.committed()[who]));
                let dealt = tables.deal(&cards, who, arena::mix(d, 7)).unwrap();
                let row = tables.play(&flop, &dealt, arena::mix(d, 8)).unwrap();
                for hand in (0..NUM_COMBOS).map(combo_cards).filter(|h| (0..PLAYERS).all(|s| s == who || cards[s].iter().all(|c| !h.contains(c)))) {
                    let class = preflop_class(hand) as usize;
                    let w = f64::from(dealt.left[class]);
                    for k in [0, 1].into_iter().filter(|&k| k == 0 || hand[0] / 4 == hand[1] / 4) {
                        sums[k][0] += w * f64::from(row[class]);
                        sums[k][1] += w;
                    }
                }
                let mut rng = Rng::new(arena::mix(d, 11));
                while let Some(seat) = state.current_player() {
                    let mut probs = lbr::ActionProbs::new();
                    lbr::Strategy::action_probs(&tables.bp, &PublicState::new(&state), state.hole_cards(seat), &mut probs);
                    state.apply(probs.sample(rng.next_f64()).unwrap()).unwrap();
                }
                let won = if state.is_folded(who) { -f64::from(state.committed()[who]) } else { state.payouts(&EvalRanker).unwrap()[who] as f64 };
                for k in [0, 1].into_iter().filter(|&k| k == 0 || cards[who][0] / 4 == cards[who][1] / 4) {
                    sums[2 + k] = [(won + paid) / pot, 1.0, 0.0];
                }
                sums.iter_mut().filter(|s| s[1] > 0.0).for_each(|s| s[2] = s[0] * s[0] / s[1]);
                sums
            };
            let add = |mut a: [[f64; 3]; 4], b: [[f64; 3]; 4]| {
                a.iter_mut().flatten().zip(b.iter().flatten()).for_each(|(a, b)| *a += b);
                a
            };
            let sums = (0..rounds).into_par_iter().map(one).reduce(|| [[0.0; 3]; 4], add);
            // Within four errors, over all hands and over pairs.
            for k in [0, 1] {
                let [every, single] = [sums[k], sums[2 + k]].map(|s| (s[0] / s[1], (s[2] / s[1] - (s[0] / s[1]).powi(2)) / s[1].min(rounds as f64)));
                let error = (every.1 + single.1).sqrt();
                assert!((every.0 - single.0).abs() < 4.0 * error, "line {l}, seat {who}, pairs {k}: {} {}, error {error}", every.0, single.0);
                assert!(cfg!(debug_assertions) || error < [0.01, 0.05][k], "a sharp enough look: {error}");
            }
        }
    }
}
