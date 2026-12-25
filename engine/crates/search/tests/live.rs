//! Leaf values worked out on the real flop (`search::live`): one pair of hands on one board is worth what the
//! leaf tables' walk says, in all sixteen versions; a leaf's table is the mean of that over the cards that can come.

use abstract_game::{
    preflop_class, table_root, Bucketer, Card, Menus, Size, Street, TableGame, TableMenus, TableNext,
};
use blueprint::{StrategyFile, TableBlueprint};
use cfr::{Mccfr, MccfrConfig, Rng, Sampling, Solver};
use nlhe::{Action, State};
use search::cards::{combo_cards, combo_index};
use search::leaf::{lane_of, Deal, LeafGame, Start, BOTH_LANES, MAX_LANES};
use search::live::{Draw, Rest, Runouts};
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

fn at(line: &[Action]) -> State {
    let mut s = table_root(PLAYERS, STACK_BB).unwrap();
    line.iter().for_each(|&a| s.apply(a).unwrap());
    s
}

#[test]
fn a_pair_of_hands_is_worth_what_the_tables_walk_says() {
    let bp = blueprint();
    let leaves = TableLeaves::new(&bp, Start::Turn);
    let mut rng = Rng::new(3);
    let mut draw = |n: usize| (rng.next_f64() * n as f64) as usize;
    let starts = two_seat_turn_starts(&bp);
    assert!(starts.len() > 20);
    for (node, line) in &starts {
        let rest = Rest::new(&bp, *node, &at(line)).unwrap();
        let (committed, pot) = leaves.committed_and_pot(*node);
        for _ in 0..12 {
            // [turn, river][in position, out of position]
            let g = [[draw(9), draw(9)], [draw(9), draw(9)]].map(|s| s.map(|x| x as u64));
            let result = draw(3);
            let deal = Deal { buckets: [[0, 0], g[0], g[1]], classes: [0, 0], result };
            let mut want = [0.0; MAX_LANES];
            leaves.walk::<false>(&(), *node, &deal, BOTH_LANES, &mut want, &mut [0.0; MAX_LANES]);
            let got = rest.value((g[0][1] as u16, g[1][1] as u16), (g[0][0] as u16, g[1][0] as u16), result);
            for (lane, v) in got.iter().enumerate() {
                let w = want[lane_of(BOTH_LANES, lane % 4, lane / 4).unwrap()];
                assert!((*v as f64 - (w + committed) / pot).abs() < 1e-5, "node {node}, lane {lane}: {v} and {w}");
            }
        }
    }
    // Somewhere that isn't a start of the turn there is nothing to work out.
    assert!(Rest::new(&bp, 0, &table_root(PLAYERS, STACK_BB).unwrap()).is_none());
}

#[test]
fn a_leaf_on_a_real_flop_is_the_mean_over_the_cards_to_come() {
    let bp = blueprint();
    let (node, line) = &two_seat_turn_starts(&bp)[5];
    let rest = Rest::new(&bp, *node, &at(line)).unwrap();
    let flop: [Card; 3] = [3, 17, 30];
    // The first player's third hand and the second one's share a card with another's.
    let hands: [Vec<usize>; 2] = [vec![(50, 51), (20, 25), (0, 1)], vec![(48, 49), (0, 44)]]
        .map(|l| l.into_iter().map(|(a, b)| combo_index(a, b)).collect());
    let classes: [Vec<u32>; 2] = [vec![0, 1, 2], vec![0, 1]];
    let draw = Draw { runouts: 49 * 48, partners: 0, seed: 1 };
    let table = |draw: &Draw| {
        let on = Runouts::new(&Category, &flop, [&hands[0], &hands[1]], draw);
        rest.table(&on, [&classes[0], &classes[1]], [3, 2], draw, 9)
    };
    let all = table(&draw);
    for i in 0..3 {
        for j in 0..2 {
            let (a, b) = (combo_cards(hands[0][i]), combo_cards(hands[1][j]));
            if a.iter().any(|c| b.contains(c)) {
                continue;
            }
            let (mut sum, mut n) = ([0.0; 16], 0.0);
            let live: Vec<Card> = (0..52).filter(|c| !flop.contains(c) && !a.contains(c) && !b.contains(c)).collect();
            for &t in &live {
                for &r in live.iter().filter(|&&r| r != t) {
                    let board = [flop[0], flop[1], flop[2], t, r];
                    let g = |h| (Category.bucket(h, &board[..4]) as u16, Category.bucket(h, &board) as u16);
                    let v = |h: [Card; 2]| {
                        let cards: Vec<eval::Card> = h.iter().chain(&board).map(|&c| eval::Card::from_index(c).unwrap()).collect();
                        eval::eval(&cards).value()
                    };
                    let result = match v(a).cmp(&v(b)) {
                        std::cmp::Ordering::Less => 0,
                        std::cmp::Ordering::Equal => 1,
                        std::cmp::Ordering::Greater => 2,
                    };
                    sum.iter_mut().zip(rest.value(g(a), g(b), result)).for_each(|(s, x)| *s += x as f64);
                    n += 1.0;
                }
            }
            for (lane, s) in sum.iter().enumerate() {
                let got = all[(i * 2 + j) * 16 + lane] as f64;
                // Three made-up draws pull a cell by about 1 in 700.
                assert!((got - s / n).abs() < 3e-3, "hands {i} {j}, lane {lane}: {got} and {}", s / n);
            }
        }
    }
    // The same draws give the same table, and drawn hands come near all of them.
    let few = Draw { runouts: 49 * 48, partners: 40, seed: 2 };
    assert_eq!(table(&few), table(&few));
    let far = table(&few).iter().zip(&all).map(|(a, b)| (a - b).abs()).fold(0.0, f32::max);
    assert!(far < 0.04, "{far}");
}
