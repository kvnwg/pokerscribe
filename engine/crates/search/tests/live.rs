//! Leaf values worked out on the real flop (`search::live`): one pair of hands on one board is worth what the
//! leaf tables' walk says, in all sixteen versions; a leaf's table is the mean of that over the cards that can come.

use abstract_game::{
    preflop_class, table_root, Bucketer, Card, Menus, Size, Street, TableGame, TableMenus, TableNext,
};
use blueprint::{StrategyFile, TableBlueprint};
use cfr::{Mccfr, MccfrConfig, Rng, Sampling, Solver};
use lbr::PublicState;
use nlhe::{Action, State};
use std::sync::Arc;
use search::anchor::Only;
use search::cards::{combo_cards, combo_index};
use search::leaf::{lane_of, Deal, LeafGame, Start, BOTH_LANES, MAX_LANES};
use outside::plcp::{small::Stored, walk::Walk};
use search::live::{Alike, Draw, How, LeafWorker, Rest, Runouts};
use search::over::{Named, Over};
use search::six::Limit;
use search::six::{Search6, SixSettings};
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

/// The first hand past the first `cards` board cards where two are in and somebody acts, on real cards.
fn deal(cards: usize) -> State {
    let deal = nlhe::Deal::new(&[[50, 45], [20, 25], [0, 14], [48, 9]], [3, 17, 30, 40, 11]).unwrap();
    let mut s = table_root(PLAYERS, STACK_BB).unwrap().with_deal(deal).unwrap();
    // Two fold, the small blind calls and the big blind checks; then checks.
    for a in [Action::Fold, Action::Fold, Action::Call, Action::Check] {
        s.apply(a).unwrap();
    }
    while s.board().len() < cards {
        s.apply(Action::Check).unwrap();
    }
    s
}

#[test]
fn a_name_says_how_and_a_wrong_one_is_refused() {
    let how = How { runouts: 98, partners: 2, classes: Some((Alike::Cards, 200)) };
    assert_eq!(How::parse("98/2/c200"), Ok(how));
    assert_eq!(how.name(), "98/2/c200");
    assert_eq!(How::parse("48/16/file").unwrap().name(), "48/16/file");
    assert_eq!(How::parse("48/16/s60").unwrap().classes, Some((Alike::Spread, 60)));
    assert_eq!(How::parse("98/all/s200").unwrap().partners, 0);
    assert_eq!(How::parse("98/all/s200").unwrap().name(), "98/all/s200");
    for bad in ["98/2", "0/2/c200", "98/0/file", "98/2/200", "98/2/c0", "98/2/x9", "98/2/", "98/2/c200/1"] {
        assert!(How::parse(bad).is_err(), "{bad}");
    }
}

/// After a size the file doesn't know, the file's hand and the real one hold other chips. The leaf plays by the file and pays the real ones.
#[test]
fn a_leaf_after_a_foreign_size_pays_the_real_chips() {
    let bp = blueprint();
    // A raise to `to`, one call, and a bet on the flop that is called.
    let line = |to: u32, bet: u32| {
        [Action::RaiseTo(to), Action::Fold, Action::Fold, Action::Call, Action::Check, Action::RaiseTo(bet), Action::Call]
    };
    let real = |to: u32, bet: u32| at(&line(to, bet));
    let versions = |rest: &Rest| (0..9).flat_map(|a| (0..9).map(move |b| (a, b))).flat_map(|(a, b)| (0..3).flat_map(move |r| rest.value((a, b), (b, a), r))).collect::<Vec<f32>>();
    // The file's own sizes: nothing changes.
    let known = real(300, 488);
    let (node, abs, _) = bp.walk(&PublicState::new(&known));
    let node = node.expect("the file follows");
    assert_eq!((abs.pot(), known.pot()), (known.pot(), known.pot()), "300 and three quarters of 650 are the file's sizes");
    let (a, b) = (Rest::new(&bp, node, &abs).unwrap(), Rest::with_real_chips(&bp, node, &abs, &known).unwrap());
    assert_eq!(a.ends(), b.ends());
    for (x, y) in versions(&a).iter().zip(versions(&b)) {
        assert!((x - y).abs() < 1e-5, "{x} {y}");
    }
    // A foreign size that the file reads as one of its own: other chips, and never more than the real stacks allow.
    let (foreign, node, abs) = [340, 350, 360, 370, 380].into_iter().find_map(|to| {
        let hand = real(to, 600);
        let (node, abs, _) = bp.walk(&PublicState::new(&hand));
        Some((hand, node?, abs))
    }).expect("the file follows one of them");
    assert_ne!(abs.pot(), foreign.pot());
    let rest = Rest::with_real_chips(&bp, node, &abs, &foreign).unwrap();
    let seats = search::street::pot_seats(&foreign);
    let behind = foreign.stacks()[seats[0]].min(foreign.stacks()[seats[1]]) as f32 / foreign.pot() as f32;
    let all = versions(&rest);
    let (low, high) = all.iter().fold((f32::MAX, f32::MIN), |(l, h), &x| (l.min(x), h.max(x)));
    assert!(low >= -behind - 1e-5 && high <= 1.0 + behind + 1e-5, "{low} {high}, {behind} behind");
    let other = versions(&Rest::new(&bp, node, &abs).unwrap());
    assert!(all.iter().zip(&other).any(|(x, y)| (x - y).abs() > 1e-3), "the file's chips would pay something else");
}

#[test]
fn a_searcher_works_its_leaf_values_out_and_repeats_itself() {
    let bp = Arc::new(blueprint());
    let agent = |live: bool| {
        let mut settings = SixSettings::gate();
        if live {
            settings.two.live = Some(How::parse("98/2/c40").unwrap());
            settings.two.live_turn = Some(How::parse("48/8/c40").unwrap());
        }
        Search6::new(Arc::clone(&bp), None, settings)
    };
    for cards in [3, 4] {
        let state = deal(cards);
        let public = PublicState::new(&state);
        let plan = |a: &Search6<Category>| a.plan(&public).expect("a searched decision").solve;
        let (one, two, off) = (plan(&agent(true)), plan(&agent(true)), plan(&agent(false)));
        assert!(one.table_leaves > 0, "{cards} cards: no leaf was worked out");
        assert_eq!(one.strategy, two.strategy, "{cards} cards: the same decision twice");
        assert_eq!(off.table_leaves, 0, "{cards} cards: off, there is nothing to read");
        assert_ne!(one.strategy, off.strategy, "{cards} cards");
        assert!(one.exploitability < 0.02 * state.pot() as f64, "{cards} cards: {}", one.exploitability);
    }
}

#[test]
fn a_turns_leaf_is_the_mean_over_the_rivers() {
    let bp = blueprint();
    let state = deal(4);
    let mut river = state.clone();
    river.apply(Action::Check).unwrap();
    river.apply(Action::Check).unwrap();
    let on = state.board().to_vec();
    let hands: [Vec<usize>; 2] = [vec![(50, 51), (20, 25)], vec![(48, 49), (0, 44)]]
        .map(|l| l.into_iter().map(|(a, b)| combo_index(a, b)).collect());
    // Many meetings a hand, so every river counts nearly alike for every pair.
    let how = How { runouts: 48, partners: 4_000, classes: Some((Alike::Cards, 2)) };
    let got = bp.values(&how, &on, [&hands[0], &hands[1]], &[&river], [4, 4]);
    assert_eq!(got.sizes, [2, 2]);
    let table = got.tables[0].as_ref().expect("a start of the river");
    let (node, at, _) = bp.walk(&PublicState::new(&river));
    let rest = Rest::new(&bp, node.unwrap(), &at).unwrap();
    for i in 0..2 {
        for j in 0..2 {
            let (a, b) = (combo_cards(hands[0][i]), combo_cards(hands[1][j]));
            let (mut sum, mut n) = (0.0, 0.0);
            for r in (0..52).filter(|r| !on.contains(r) && !a.contains(r) && !b.contains(r)) {
                let board = [on[0], on[1], on[2], on[3], r];
                let g = |h| (Category.bucket(h, &on) as u16, Category.bucket(h, &board) as u16);
                let v = |h: [Card; 2]| {
                    let cards: Vec<eval::Card> = h.iter().chain(&board).map(|&c| eval::Card::from_index(c).unwrap()).collect();
                    eval::eval(&cards).value()
                };
                let result = match v(a).cmp(&v(b)) {
                    std::cmp::Ordering::Less => 0,
                    std::cmp::Ordering::Equal => 1,
                    std::cmp::Ordering::Greater => 2,
                };
                sum += rest.value(g(a), g(b), result)[0] as f64;
                n += 1.0;
            }
            let (ci, cj) = (got.classes[0][i] as usize, got.classes[1][j] as usize);
            let mine = table[(ci * 2 + cj) * 16] as f64;
            assert!((mine - sum / n).abs() < 0.02, "hands {i} {j}: {mine} and {}", sum / n);
        }
    }
}

/// A made-up file of the outside bot: every line and group has its own chances, a few groups have none.
fn made_up(walk: &Walk) -> Vec<Option<Stored>> {
    let n = walk.moves().as_slice().len();
    (0..9u64)
        .map(|g| {
            let mut rng = Rng::new(walk.key(g as usize));
            let mut left = 255.0;
            let mut out = Stored::default();
            for q in out.iter_mut().take(n - 1) {
                let x = (rng.next_f64() * left).floor();
                (*q, left) = (x as u8, left - x);
            }
            out[n - 1] = left as u8;
            (rng.next_f64() < 0.9).then_some(out)
        })
        .collect()
}

/// What the player in `seats[0]` ends the hand with, in chips, when both play the made-up file, each in its version (0: as it is, else
/// five times as fond of folding, calling or raising). `groups`: a turn and a river group for each.
fn played(walk: &Walk, seats: [usize; 2], groups: [[usize; 2]; 2], versions: [usize; 2]) -> f64 {
    let game = walk.game();
    if game.is_terminal() {
        return game.payouts(&lbr::EvalRanker).expect("the hand is over")[seats[0]] as f64;
    }
    let p = usize::from(game.current_player() != Some(seats[0]));
    let group = groups[p][usize::from(walk.street() == Street::River)];
    let moves = walk.moves();
    let mut chance: Vec<f64> = match made_up(walk)[group] {
        Some(q) => q.iter().take(moves.as_slice().len()).map(|&q| q as f64).collect(),
        None => vec![1.0; moves.as_slice().len()],
    };
    for (c, a) in chance.iter_mut().zip(moves.as_slice()) {
        let kind = match a {
            Action::Fold => 1,
            Action::Check | Action::Call => 2,
            Action::RaiseTo(_) => 3,
        };
        *c *= if kind == versions[p] { 5.0 } else { 1.0 };
    }
    let all: f64 = chance.iter().sum();
    chance.iter().enumerate().filter(|(_, c)| **c > 0.0).map(|(i, c)| c / all * played(&walk.after(i), seats, groups, versions)).sum()
}

/// The first place of the outside bot's own game with this many board cards after a raise, two folds round it and one call.
fn outside_start(cards: usize) -> (Walk, [usize; 2]) {
    let mut walk = Walk::start();
    let go = |walk: &Walk, want: &dyn Fn(&Action) -> bool| walk.after(walk.moves().as_slice().iter().position(want).unwrap());
    walk = go(&walk, &|a| matches!(a, Action::RaiseTo(_)));
    for _ in 0..4 {
        walk = go(&walk, &|a| *a == Action::Fold);
    }
    walk = go(&walk, &|a| *a == Action::Call);
    while walk.game().board().len() < cards {
        walk = go(&walk, &|a| matches!(a, Action::Check | Action::Call));
    }
    let first = walk.game().current_player().unwrap();
    let other = (0..6).find(|&s| s != first && !walk.game().is_folded(s)).unwrap();
    (walk, [first, other])
}

#[test]
fn on_the_outside_bots_file_a_pair_of_hands_is_worth_what_playing_it_out_gives() {
    for cards in [4, 5] {
        let (walk, seats) = outside_start(cards);
        let rest = Rest::of_walk(&walk, seats, [9, 9], &made_up);
        let game = walk.game();
        let (committed, pot) = (game.committed()[seats[0]] as f64, game.pot() as f64);
        // Its own game has cards too: who wins with them is the one result to compare.
        let mut end = walk.clone();
        while !end.game().is_terminal() {
            end = end.after(end.moves().as_slice().iter().position(|a| matches!(a, Action::Check | Action::Call)).unwrap());
        }
        let net = end.game().payouts(&lbr::EvalRanker).expect("the hand is over")[seats[0]];
        let result = if net > 0 { 2 } else { 0 };
        assert_ne!(net, 0);
        for groups in [[[0, 1], [2, 3]], [[4, 4], [8, 0]], [[7, 5], [6, 6]]] {
            let [a, b] = groups.map(|g| (g[0] as u16, g[1] as u16));
            let got = rest.value(a, b, result);
            for x in 0..4 {
                for y in 0..4 {
                    let want = (played(&walk, seats, groups, [x, y]) + committed) / pot;
                    assert!((got[x * 4 + y] as f64 - want).abs() < 1e-4, "{cards} cards, {groups:?}, versions {x} {y}: {} and {want}", got[x * 4 + y]);
                }
            }
        }
    }
}

/// Search over any strategy with the flop and a turn that stops at the river card is the file's own searcher, digit for digit.
/// `known=` on the flop, the turn and the river: no move that the file makes more rarely than that with the hand, and the others keep
/// their shares. The shares are compared on the flop alone: later the two searchers come with other hands, as each reads its own play.
/// With `only=raises` or `only=rest` that holds for some moves, and the others stay search's own.
#[test]
fn moves_the_file_hardly_makes_are_left_out_on_every_street() {
    let bp = Arc::new(blueprint());
    let play = |known: &str| {
        let named = Named::parse(&format!("streets=flop+turn+river&blind=0.2&live=98/2/c40&live-turn=48/8/c40&iters=300/1000{known}@x")).unwrap();
        let menus = Arc::new(bp.game().menus().clone());
        Over::new(Arc::clone(&bp), menus, named.settings, Limit::default(), named.turn).unwrap().read_by(bp.clone()).looking_on(bp.clone()).staying(named.near)
    };
    let every = play("");
    for (word, only) in [("", Only::All), ("&only=raises", Only::Raises), ("&only=rest", Only::Rest)] {
        let known = play(&format!("&known=0.19{word}"));
        for cards in [3, 4, 5] {
            let state = deal(cards);
            let public = PublicState::new(&state);
            let (mut left_out, mut free, mut compared) = (0, 0, 0);
            for c in (0..1326).step_by(11) {
                let hole = search::cards::combo_cards(c);
                if state.board().iter().any(|b| hole.contains(b)) {
                    continue;
                }
                let mut said = [lbr::ActionProbs::new(), lbr::ActionProbs::new(), lbr::ActionProbs::new()];
                lbr::Strategy::action_probs(&*bp, &public, hole, &mut said[0]);
                lbr::Strategy::action_probs(&every, &public, hole, &mut said[1]);
                lbr::Strategy::action_probs(&known, &public, hole, &mut said[2]);
                let [file, every, known] = &said;
                // A hand that can't be here isn't in the solve: the file plays it. Later that can be one that `known` alone never brings here.
                if known.as_slice() == file.as_slice() || every.as_slice() == file.as_slice() {
                    assert!(cards > 3 || known.as_slice() == every.as_slice());
                    continue;
                }
                compared += 1;
                let rare = |a: Action| only.holds(a) && file.prob(a) < 0.19;
                let kept: f64 = every.as_slice().iter().filter(|x| !rare(x.0)).map(|x| x.1).sum();
                assert!((known.total() - 1.0).abs() < 1e-5);
                for &(a, p) in every.as_slice() {
                    if rare(a) {
                        assert_eq!(known.prob(a), 0.0, "{word}, {cards} cards, {a:?}");
                        left_out += (p > 0.01) as usize;
                    } else if cards == 3 && kept > 0.01 {
                        assert!((known.prob(a) - p / kept).abs() < 1e-4, "{word}, {cards} cards, {a:?}: {} for {p} of {kept}", known.prob(a));
                    }
                    free += (!only.holds(a) && file.prob(a) < 0.19 && known.prob(a) > 0.01) as usize;
                }
            }
            println!("{word:13} {cards} cards: {compared} hands compared, {left_out} rare moves left out, {free} rare moves left alone");
            assert!(compared > 40, "{cards} cards: only {compared} hands are in both solves");
            // The river has a test of its own in `search::over`, where the solve does make such moves.
            assert!(left_out > 0 || cards == 5, "{word}, {cards} cards: the solve makes no rare move here, the test says nothing");
            assert!(free > 0 || cards == 5 || only == Only::All, "{word}, {cards} cards: no rare move was left alone");
        }
    }
}

/// `inside=`: the same rare moves are left out as without the word, but the solves of the streets it names knew of it, so what is left there isn't just the
/// free solve's rest. On a street that it doesn't name everything stays as it was, to the last digit.
#[test]
fn the_brake_inside_the_solves_of_every_street() {
    let bp = Arc::new(blueprint());
    let play = |known: &str| {
        let named = Named::parse(&format!("streets=flop+turn+river&blind=0.2&live=98/2/c40&live-turn=48/8/c40&iters=300/1000{known}@x")).unwrap();
        let menus = Arc::new(bp.game().menus().clone());
        Over::new(Arc::clone(&bp), menus, named.settings, Limit::default(), named.turn).unwrap().read_by(bp.clone()).looking_on(bp.clone()).staying(named.near)
    };
    let says = |who: &Over<TableBlueprint<Category>>, public: &PublicState<'_>, hole| {
        let mut out = lbr::ActionProbs::new();
        lbr::Strategy::action_probs(who, public, hole, &mut out);
        out
    };
    let (free, after) = (play(""), play("&known=0.19"));
    let (all, late) = (play("&known=0.19&inside=flop+turn+river"), play("&known=0.19&inside=turn+river"));
    for cards in [3, 4] {
        let state = deal(cards);
        let public = PublicState::new(&state);
        let (mut left_out, mut moved, mut compared) = (0, 0, 0);
        for c in (0..1326).step_by(11) {
            let hole = combo_cards(c);
            if state.board().iter().any(|b| hole.contains(b)) {
                continue;
            }
            let (file, after, all, late) = (says_of(&*bp, &public, hole), says(&after, &public, hole), says(&all, &public, hole), says(&late, &public, hole));
            if cards == 3 {
                assert_eq!(late.as_slice(), after.as_slice(), "the flop isn't named");
            }
            if [&after, &all].iter().any(|x| x.as_slice() == file.as_slice()) {
                continue;
            }
            compared += 1;
            assert!((all.total() - 1.0).abs() < 1e-5);
            for &(a, p) in says(&free, &public, hole).as_slice() {
                if file.prob(a) < 0.19 {
                    assert_eq!((after.prob(a), all.prob(a)), (0.0, 0.0), "{cards} cards, {a:?}");
                    left_out += usize::from(p > 0.01);
                }
                moved += usize::from((all.prob(a) - after.prob(a)).abs() > 0.02);
            }
        }
        println!("{cards} cards: {compared} hands compared, {left_out} rare moves left out, {moved} others moved");
        assert!(compared > 40 && left_out > 20 && moved > 10, "{cards} cards: {compared}, {left_out}, {moved}");
    }
}

fn says_of(who: &dyn lbr::Strategy, public: &PublicState<'_>, hole: [nlhe::Card; 2]) -> lbr::ActionProbs {
    let mut out = lbr::ActionProbs::new();
    who.action_probs(public, hole, &mut out);
    out
}

/// Where the file can't follow the hand it only checks or calls, and `known=0.01` takes that for the only moves that aren't rare. The file knows 20 big blinds.
///
/// - **The fault that was mended:** four have 60, a raise to 20 is the file's all-in, it is called, and the hand goes on. There the searcher plays what it has worked
///   out: it bets, and it folds.
/// - **At the file's own 20** a raise to 14 is read as all in as well. There nothing changes without `unless=lost`: the searcher checks or calls, whatever it knows.
/// - Where the file can follow the hand, `known=` holds as ever, and `unless=lost` changes nothing.
#[test]
fn where_the_file_is_lost_the_searchers_own_moves_stay() {
    let bp = Arc::new(blueprint());
    let play = |known: &str| {
        let named = Named::parse(&format!("streets=flop+turn+river&blind=0.2&live=98/2/c40&live-turn=48/8/c40&iters=300/1000{known}@x")).unwrap();
        let menus = Arc::new(bp.game().menus().clone());
        Over::new(Arc::clone(&bp), menus, named.settings, Limit::default(), named.turn).unwrap().read_by(bp.clone()).looking_on(bp.clone()).staying(named.near)
    };
    let (free, known, rests) = (play(""), play("&known=0.01"), play("&known=0.01&unless=lost"));
    let (fold, call, check, to) = (Action::Fold, Action::Call, Action::Check, Action::RaiseTo);
    let says = |who: &Over<TableBlueprint<Category>>, public: &PublicState<'_>, hole| {
        let mut out = lbr::ActionProbs::new();
        lbr::Strategy::action_probs(who, public, hole, &mut out);
        out.as_slice().to_vec()
    };
    let passive = |x: &(Action, f64)| matches!(x.0, Action::Check | Action::Call);
    for (stacks, raise, bet, own) in [(6_000, 2_000, 4_000, false), (2_000, 1_400, 600, true)] {
        // The first seat opens, the big blind raises to what the file takes for all in, and is called. On the flop it checks, or it bets all it has.
        let mut others = [0, 0];
        for more in [check, to(bet)] {
            let mut state = State::from_seed(&nlhe::Config::new(&[stacks; PLAYERS], 50, 100, 0, 0).unwrap(), 11);
            [to(300), fold, fold, to(raise), call, more].into_iter().for_each(|a| state.apply(a).unwrap());
            let public = PublicState::new(&state);
            assert!(bp.decision_point(&public).is_none() && bp.trained_for(&public) == own, "{stacks}");
            for c in (0..1326).step_by(13) {
                let hole = combo_cards(c);
                if state.board().iter().any(|b| hole.contains(b)) {
                    continue;
                }
                let (free, known, rests) = (says(&free, &public, hole), says(&known, &public, hole), says(&rests, &public, hole));
                assert_eq!(rests, free, "{stacks}");
                match own {
                    true => assert!(known.iter().all(|x| x.1 == 0.0 || passive(x)), "{known:?}"),
                    false => assert_eq!(known, free),
                }
                others[(more != check) as usize] += free.iter().any(|x| x.1 > 0.5 && !passive(x)) as usize;
            }
        }
        assert!(others[0] + others[1] > 10, "{stacks}: the searcher itself hardly ever bets or folds here, the test says nothing: {others:?}");
    }
    // An ordinary pot.
    let state = deal(3);
    let public = PublicState::new(&state);
    assert!(bp.decision_point(&public).is_some() && bp.trained_for(&public));
    for c in (0..1326).step_by(13) {
        assert_eq!(says(&known, &public, combo_cards(c)), says(&rests, &public, combo_cards(c)));
    }
    // One seat with another stack is enough to be away from what the file knows. Other blinds with as many of them aren't.
    let trained = |stacks: [u32; PLAYERS], small| bp.trained_for(&PublicState::new(&State::from_seed(&nlhe::Config::new(&stacks, small, 2 * small, 0, 0).unwrap(), 1)));
    assert!(trained([2_000; 4], 50) && trained([4_000; 4], 100) && !trained([2_000, 2_000, 500, 2_000], 50) && !trained([2_000; 4], 100));
    assert!(Named::parse("streets=river&known=0.01&unless=lost@x").is_err() && Named::parse("streets=flop+river&live=98/2/c40&unless=lost@x").is_err());
}

/// Nor is anything else asked of a file that is lost, once `unless=lost` says that its silence means nothing: a river's `step=` isn't taken from it, for a small step from calling with
/// anything calls with nearly anything, and the second file (`adviser=`) isn't asked, for the play-outs would be of players who call everything. At other stacks than the file's own this holds
/// without the word, as for `known=`.
#[test]
fn where_the_file_is_lost_no_step_is_taken_from_it_and_nobody_is_asked() {
    use search::adviser::{Adviser, Them, Words};
    let bp = Arc::new(blueprint());
    let play = |words: &str| {
        let named = Named::parse(&format!("streets=flop+turn+river&blind=0.2&live=98/2/c40&live-turn=48/8/c40&iters=30/100&known=0.01{words}@x")).unwrap();
        let menus = Arc::new(bp.game().menus().clone());
        let over = Over::new(Arc::clone(&bp), menus, named.settings, Limit::default(), named.turn).unwrap().read_by(bp.clone()).looking_on(bp.clone()).staying(named.near);
        over.staying_on_the_river(named.near_river)
    };
    let them = || Them { plays: bp.clone(), reads: Some(bp.clone()) };
    let mut words = Words::parse("second?tables=cards").unwrap();
    words.read("plays", "100").unwrap();
    let adviser = || Arc::new(Adviser::new(words.clone(), them(), vec![them()], Arc::new(bp.game().menus().clone())));
    let (rests, stepped, known, still) = (play("&unless=lost"), play("&unless=lost&step=4"), play(""), play("&step=4"));
    let (asking, always) = (rests.advised_by(adviser()), known.advised_by(adviser()));
    let (fold, call, check, to) = (Action::Fold, Action::Call, Action::Check, Action::RaiseTo);
    let says = |who: &Over<TableBlueprint<Category>>, state: &State, hole| {
        let mut out = lbr::ActionProbs::new();
        lbr::Strategy::action_probs(who, &PublicState::new(state), hole, &mut out);
        out.as_slice().to_vec()
    };
    let asked = |who: &Over<TableBlueprint<Category>>| who.adviser().unwrap().counts().asked;
    // As above; then nobody bets up to the river, where the first one checks or bets a part of what is left. And an ordinary pot, which the file knows.
    for (stacks, before, bet, lost) in [(6_000, vec![to(300), fold, fold, to(2_000), call], 2_000, true), (2_000, vec![to(300), fold, fold, to(1_400), call], 300, true), (2_000, vec![to(300), fold, fold, call], 300, false)] {
        let own = stacks == 2_000;
        let mut start = State::from_seed(&nlhe::Config::new(&[stacks; PLAYERS], 50, 100, 0, 0).unwrap(), 11);
        before.into_iter().for_each(|a| start.apply(a).unwrap());
        let mut others = 0;
        let was = [asked(&asking), asked(&always)];
        for more in [vec![check], vec![check, check, check, check, check], vec![check, check, check, check, to(bet)]] {
            let mut state = start.clone();
            more.into_iter().for_each(|a| state.apply(a).unwrap());
            assert_eq!(bp.decision_point(&PublicState::new(&state)).is_none(), lost, "{stacks}");
            for c in (0..1326).step_by(29) {
                let hole = combo_cards(c);
                if state.board().iter().any(|b| hole.contains(b)) {
                    continue;
                }
                let plain = says(&rests, &state, hole);
                let (step, second) = (says(&stepped, &state, hole), says(&asking, &state, hole));
                others += usize::from(says(&still, &state, hole) != plain);
                says(&always, &state, hole);
                match lost {
                    true => assert_eq!((&step, &second), (&plain, &plain), "{stacks}"),
                    false => assert_eq!(step, says(&still, &state, hole)),
                }
            }
        }
        let now = [asked(&asking) - was[0], asked(&always) - was[1]];
        println!("{stacks}, lost {lost}: {others} hands otherwise with a step that doesn't rest, asked {now:?}");
        // Without the word, at the file's own stacks, the step and the second file stay as they were, and that is another bot.
        assert_eq!(others > 5, own, "{others}");
        assert_eq!(now.map(|n| n > 20), [!lost, own], "{now:?}");
    }
}

#[test]
fn search_over_a_strategy_works_its_leaf_values_out_as_the_files_own_searcher_does() {
    let bp = Arc::new(blueprint());
    let named = Named::parse("streets=flop+turn+river&blind=0.2&live=98/2/c40&live-turn=48/8/c40&iters=300/1000@x").unwrap();
    let mut settings = SixSettings::gate();
    settings.two = named.settings.clone();
    let six = Search6::new(Arc::clone(&bp), None, settings);
    let menus = Arc::new(bp.game().menus().clone());
    let over = Over::new(Arc::clone(&bp), menus, named.settings, Limit::default(), named.turn).unwrap().read_by(bp.clone()).looking_on(bp.clone());
    for cards in [3, 4, 5] {
        let state = deal(cards);
        let public = PublicState::new(&state);
        let (mut a, mut b, mut plain) = (lbr::ActionProbs::new(), lbr::ActionProbs::new(), lbr::ActionProbs::new());
        let hole = state.hole_cards(state.current_player().unwrap());
        lbr::Strategy::action_probs(&six, &public, hole, &mut a);
        lbr::Strategy::action_probs(&over, &public, hole, &mut b);
        lbr::Strategy::action_probs(&*bp, &public, hole, &mut plain);
        assert_eq!(a, b, "{cards} cards");
        assert_ne!(a, plain, "{cards} cards: it wasn't searched");
    }
    assert_eq!(over.counts().left, 0);
    // Without the turn: the flop and the river are searched, the turn is the file's.
    let named = Named::parse("streets=flop+river&blind=0.2&live=98/2/c40&iters=300/1000@x").unwrap();
    let menus = Arc::new(bp.game().menus().clone());
    let two = Over::new(Arc::clone(&bp), menus, named.settings, Limit::default(), named.turn).unwrap().read_by(bp.clone()).looking_on(bp.clone());
    for (cards, searched) in [(3, 1), (4, 1), (5, 2)] {
        let state = deal(cards);
        let mut out = lbr::ActionProbs::new();
        lbr::Strategy::action_probs(&two, &PublicState::new(&state), state.hole_cards(state.current_player().unwrap()), &mut out);
        assert_eq!(two.counts().searched, searched, "{cards} cards");
    }
    for bad in ["streets=flop+turn+river@x", "streets=turn+river&live=98/2/c40@x", "streets=river&live-turn=48/8/c40@x"] {
        assert!(Named::parse(bad).is_err(), "{bad}");
    }
}
