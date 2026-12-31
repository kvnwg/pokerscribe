//! The yardstick (`search::yardstick`): what an ending pays, against the engine's own count; small rivers and turns of two and three
//! players, against the exact walks; the rest of the hand behind a leaf, against playing it out; and the bot in its seat.

use std::sync::Arc;

use abstract_game::{preflop_class, table_root, winnings, Bucketer, Card, Ending, Menus, Size, Street, TableGame, TableMenus};
use blueprint::{StrategyFile, TableBlueprint};
use cfr::{Mccfr, MccfrConfig, Rng, Sampling, Solver as _};
use lbr::{card_mask, combo_cards, combo_index, ActionProbs, PublicState, Strategy as _, NUM_COMBOS};
use nlhe::{Action, Config, State, MAX_PLAYERS};
use search::adviser::{all_in, Adviser, Them};
use search::cards::eval_card;
use search::depth::Depths;
use search::lean::Lean;
use search::multi::game::round_start;
use search::multi::rollout::{Rollout, StrategyRollout};
use search::multi::{exact, DepthRule, ExactHands, MultiGame, MultiTree};
use search::over::{Named, Over};
use search::six::Limit;
use search::yardstick::beyond::{Beyond, LANES};
use search::yardstick::solver::{worth, Against, End, Holder, How, Rows, Same, Solver, Table};
use search::yardstick::{Settings, Yardstick};

/// Every hand its own group.
struct Alone;

impl Bucketer for Alone {
    fn num_buckets(&self, _: Street) -> u64 {
        NUM_COMBOS as u64
    }
    fn bucket(&self, hole: [Card; 2], _: &[Card]) -> u64 {
        combo_index(hole[0], hole[1]) as u64
    }
}

/// On the river, every hand of a short list with every river card its own group.
struct WithRiver(Vec<usize>);

impl Bucketer for WithRiver {
    fn num_buckets(&self, _: Street) -> u64 {
        52 * self.0.len() as u64
    }
    fn bucket(&self, hole: [Card; 2], board: &[Card]) -> u64 {
        let hand = self.0.iter().position(|&c| c == combo_index(hole[0], hole[1])).unwrap();
        (52 * hand + board[board.len() - 1] as usize) as u64
    }
}

/// The 169 starting hands, then the category of the best hand.
#[derive(Clone, Copy, Debug, Default)]
struct Category;

impl Bucketer for Category {
    fn num_buckets(&self, street: Street) -> u64 {
        if street == Street::Preflop { 169 } else { 9 }
    }
    fn bucket(&self, hole: [Card; 2], board: &[Card]) -> u64 {
        if board.is_empty() {
            return preflop_class(hole) as u64;
        }
        let cards: Vec<eval::Card> = hole.iter().chain(board).map(|&c| eval_card(c)).collect();
        eval::eval(&cards).category() as u64
    }
}

fn small_menus() -> Menus {
    use Size::*;
    let later = vec![vec![Pot(0.5), Pot(1.0)], vec![AllIn], vec![]];
    Menus { streets: [vec![vec![Times(2.5)], vec![Times(3.0)], vec![]], later.clone(), later.clone(), later], limp: true }
}

/// Seats of these stacks who all call, and then check up to `street`.
fn all_in_to(stacks: &[u32], street: Street) -> State {
    let n = stacks.len();
    let config = Config::new(stacks, 50, 100, 0, 0).unwrap();
    let mut actions = vec![Action::Call; n - 1];
    actions.push(Action::Check);
    actions.extend(vec![Action::Check; n * (street.index() - 1)]);
    let s = round_start(&config, &actions);
    assert_eq!(s.street(), street);
    s
}

/// `n` hands that `board` allows, with chances, taken only from cards whose number leaves `rest` when divided by `parts` (so that two
/// ranges can be kept apart).
fn hands(seed: u64, n: usize, board: &[Card], parts: u8, rest: u8) -> Vec<f64> {
    let mut rng = Rng::new(seed);
    let mut w = vec![0.0; NUM_COMBOS];
    let mut left = n;
    while left > 0 {
        let c = (rng.next_f64() * NUM_COMBOS as f64) as usize;
        let cards = combo_cards(c);
        if w[c] == 0.0 && card_mask(&cards) & card_mask(board) == 0 && cards.iter().all(|x| x / 4 % parts == rest) {
            w[c] = 0.2 + rng.next_f64();
            left -= 1;
        }
    }
    w
}

fn strength(hand: [Card; 2], board: &[Card; 5]) -> u32 {
    let cards: Vec<eval::Card> = hand.iter().chain(board).map(|&c| eval_card(c)).collect();
    eval::eval(&cards).value() as u32
}

/// An ending with side pots, ties and folded chips pays what `winnings` pays, summed over every pair of opponents' hands.
#[test]
fn an_ending_pays_what_the_table_pays() {
    let board: [Card; 5] = [0, 13, 26, 39, 51];
    // Four seats; the last has folded with chips in. Uneven stacks, so two side pots.
    let committed = [700u32, 1500, 1500, 300];
    let start = [100u32, 100, 100, 100];
    let ranges: Vec<Vec<f64>> = (0..3).map(|k| hands(3 + k, 25, &board, 3, k as u8)).collect();
    let holders: Vec<Holder> = ranges.iter().enumerate().map(|(s, r)| Holder::new(s, r, &board, 0.0).unwrap()).collect();
    let table = Table::new(&holders, &Alone, &board, 5, [false; 4]);
    let same = Same::new(&holders);
    for in_hand in [0b111u8, 0b110, 0b011, 0b101, 0b001, 0b100] {
        let end = End::new(&committed, &start, &[0, 1, 2], in_hand);
        let ending = { let mut c = [0; MAX_PLAYERS]; c[..4].copy_from_slice(&committed); Ending { committed: c, contenders: in_hand, rake: 0 } };
        for me in 0..3 {
            let reach: Vec<Vec<f32>> = holders.iter().map(|h| h.weight.clone()).collect();
            // Those who are out have been counted before: their chances stand in `scale`, here 1.
            let mut got = vec![0f32; holders[me].len()];
            let ones = vec![1f32; holders[me].len()];
            worth(&holders, &same, &table, me, &end, &reach, &ones, &mut got, &mut Rows::default());
            for (i, &mine) in holders[me].cards.iter().enumerate().take(holders[me].len() - 1) {
                let others: Vec<usize> = (0..3).filter(|&k| k != me && in_hand >> k & 1 == 1).collect();
                let mut want = 0.0;
                let mut go = |picked: &[(usize, usize)]| {
                    let mut ranks = [0u32; MAX_PLAYERS];
                    ranks[me] = strength(mine, &board);
                    let mut p = 1.0;
                    for &(k, j) in picked {
                        ranks[k] = strength(holders[k].cards[j], &board);
                        p *= holders[k].weight[j] as f64;
                    }
                    want += p * (winnings(&ending, 4, &ranks)[me] as f64 - (committed[me] - start[me]) as f64);
                };
                match others[..] {
                    [] => go(&[]),
                    [a] => (0..holders[a].len() - 1).for_each(|x| go(&[(a, x)])),
                    [a, b] => (0..holders[a].len() - 1).for_each(|x| (0..holders[b].len() - 1).for_each(|y| go(&[(a, x), (b, y)]))),
                    _ => unreachable!(),
                }
                // An odd chip of a split pot is the only thing that may differ.
                assert!((got[i] as f64 - want).abs() < 1.0 + 1e-3 * want.abs(), "in {in_hand:b}, seat {me}, hand {i}: {} for {want}", got[i]);
            }
        }
    }
}

fn solved(tree: &MultiTree, board: &[Card], ranges: &[Vec<f64>], iterations: u32, rare: f32) -> (search::yardstick::solver::Strategy, search::yardstick::solver::Strategy, f64) {
    let how = How { iterations, prune: 0.0, rare, ..How::default() };
    let mut s = Solver::new(tree, board, ranges, &Alone, None, how).unwrap();
    s.run();
    let best: f64 = (0..s.holders.len()).map(|k| s.best(k, &[board.to_vec().try_into().unwrap()], true)).sum();
    (s.strategy(true), s.strategy(false), best)
}

/// Rivers of two and three players: a perfect opponent finds next to nothing, by the exact walk, which knows nothing of this solver.
#[test]
fn a_river_leaves_a_perfect_opponent_nothing() {
    let board: Vec<Card> = vec![2, 17, 24, 35, 45];
    // The last with rare lines followed only now and then.
    for (n, bar, rare) in [(2, 0.004, 0.0), (3, 0.02, 0.0), (3, 0.02, 0.05)] {
        let start = all_in_to(&vec![2_000; n], Street::River);
        let tree = MultiTree::build(&start, &small_menus(), &[], DepthRule::END);
        let ranges: Vec<Vec<f64>> = (0..n).map(|k| hands(20 + k as u64, 50, &board, 1, 0)).collect();
        let (average, last, best) = solved(&tree, &board, &ranges, 1_500, rare);
        let refs: Vec<Option<&[f64]>> = ranges.iter().map(|r| Some(&r[..])).collect();
        let game = MultiGame::new(tree.clone(), &board, &refs, 0.0, ExactHands).unwrap();
        let share = |s: &search::yardstick::solver::Strategy| {
            let policy = |node: u32, combo: usize, out: &mut [f64]| {
                let row = s.row(node, tree.node(node).seat as usize, combo);
                let even = 1.0 / out.len() as f64;
                (0..out.len()).for_each(|i| out[i] = row.as_ref().map_or(even, |r| r[i]));
            };
            let r = exact::exact(&game, &policy);
            (r.nash_conv_share(), r.best.iter().sum::<f64>())
        };
        let (a, exact_best) = share(&average);
        let (l, _) = share(&last);
        println!("{n} players: average {a:.5}, last {l:.5} of the pot; best {best:.2}, by the exact walk {exact_best:.2}");
        assert!(a < bar, "{n} players: {a}");
        // One last iteration jumps between 1 and 13% of the pot, so a single one says nothing. Not worse than that is all it promises, and
        // only where every line is followed every time: with rare lines left out now and then the seat plays the average.
        assert!(rare > 0.0 || l < 0.25, "{n} players, the last iteration: {l}");
        if n == 2 {
            assert!((best - exact_best).abs() < 0.05, "{best} and {exact_best}");
        }
    }
}

/// A turn of two players on drawn rivers: against every river that can come, the average gives a perfect opponent little, and less with
/// more iterations.
#[test]
fn a_turn_on_drawn_rivers_gets_better() {
    let board: Vec<Card> = vec![2, 17, 24, 35];
    let start = all_in_to(&[1_000, 1_000], Street::Turn);
    let tree = MultiTree::build(&start, &small_menus(), &[], DepthRule::END);
    let ranges: Vec<Vec<f64>> = (0..2).map(|k| hands(30 + k, 60, &board, 1, 0)).collect();
    let every: Vec<[Card; 5]> = (0..52).filter(|c| !board.contains(c)).map(|c| [2, 17, 24, 35, c]).collect();
    let pot = start.pot() as f64;
    let mut before = f64::MAX;
    let groups = WithRiver((0..NUM_COMBOS).filter(|&c| ranges.iter().any(|r| r[c] > 0.0)).collect());
    for iterations in [480, 9_600] {
        let mut s = Solver::new(&tree, &board, &ranges, &groups, None, How { iterations, prune: 0.0, ..How::default() }).unwrap();
        s.run();
        let give = ((0..2).map(|k| s.best(k, &every, true)).sum::<f64>() - pot) / pot;
        println!("{iterations} iterations: {give:.4} of the pot");
        assert!(give > -1e-4 && give < before / 2.0);
        before = give;
    }
    assert!(before < 0.03, "{before}");
}

fn menus() -> TableMenus {
    use Size::*;
    TableMenus::from_menus(&Menus {
        streets: [vec![vec![Times(3.0), AllIn], vec![AllIn]], vec![vec![Pot(0.75), AllIn], vec![AllIn]], vec![vec![Pot(1.0), AllIn], vec![AllIn]], vec![vec![AllIn]]],
        limp: true,
    })
}

const PLAYERS: usize = 4;
const STACK_BB: u32 = 20;

/// A table file of four at 20 big blinds, trained briefly on one thread.
fn file() -> Arc<TableBlueprint<Category>> {
    trained(5)
}

/// The same game practised on other cards for every `seed`.
fn trained(seed: u64) -> Arc<TableBlueprint<Category>> {
    let game = || TableGame::new(PLAYERS, STACK_BB, &menus(), Category, 1 << 22).unwrap();
    let mut solver = Mccfr::new(game(), MccfrConfig::new(Sampling::External, seed));
    solver.run(if cfg!(debug_assertions) { 300 } else { 3_000 });
    let file = StrategyFile::from_table_solver(&solver, None, None, 0.0).file;
    Arc::new(TableBlueprint::new(game(), file).unwrap())
}

/// Behind a leaf of three players: what the hands are worth in each way of playing on is what comes out when the hand is played on that
/// often.
#[test]
fn behind_a_leaf_the_book_plays_on() {
    let file = file();
    // Three see the flop, the first bets, two call: the turn starts.
    let mut state = table_root(PLAYERS, STACK_BB).unwrap();
    for a in [Action::Fold, Action::Call, Action::Call, Action::Check] {
        state.apply(a).unwrap();
    }
    let deal = nlhe::Deal::new(&[[0, 1], [2, 3], [4, 5], [6, 7]], [9, 22, 35, 48, 50]).unwrap();
    let start = state.with_deal(deal).unwrap();
    let mut leaf = start.clone();
    let mut offered = vec![];
    file.game().menus().actions(&leaf, &mut offered);
    let bet = *offered.iter().find(|a| matches!(a, Action::RaiseTo(_))).unwrap();
    for a in [bet, Action::Call, Action::Call] {
        leaf.apply(a).unwrap();
    }
    assert_eq!(leaf.street(), Street::Turn);
    let flop = &leaf.board()[..3].to_vec();
    let seats: Vec<usize> = (0..PLAYERS).filter(|&s| !leaf.is_folded(s)).collect();
    let me = 1;
    // The two opponents' hands never share a card, so the product of their chances is the true chance.
    let ranges: Vec<Vec<f64>> = (0..3).map(|k| if k == me { hands(40, 3, flop, 1, 0) } else { hands(41 + k as u64, 4, flop, 2, (k / 2) as u8) }).collect();
    let holders: Vec<Holder> = seats.iter().zip(&ranges).map(|(&s, r)| Holder::new(s, r, flop, 0.0).unwrap()).collect();
    let picks: Vec<Vec<f32>> = holders.iter().enumerate().map(|(k, h)| (0..LANES).flat_map(|w| vec![[0.1, 0.2, 0.3, 0.4][(w + k) % 4]; h.len()]).collect()).collect();
    let mut rng = Rng::new(9);
    let mut draw = |taken: &[Card]| -> [Card; 5] {
        let mut b = [flop[0], flop[1], flop[2], 0, 0];
        for i in 3..5 {
            b[i] = loop {
                let c = (rng.next_f64() * 52.0) as Card;
                if !b[..i].contains(&c) && !taken.contains(&c) {
                    break c;
                }
            };
        }
        b
    };
    let same = Same::new(&holders);
    let mut beyond = Beyond::new(&*file, start.committed(), seats.clone());
    let (n, mut value, mut squares, mut mass) = (holders[me].len(), vec![0f64; LANES * holders[me].len()], vec![0f64; LANES * holders[me].len()], vec![0f64; holders[me].len()]);
    let boards = 60_000;
    let (mut dice, mut rows) = (Rng::new(10), Rows::default());
    for _ in 0..boards {
        let board = draw(&[]);
        let table = Table::new(&holders, &Category, &board, 3, [false, true, true, true]);
        let reach: Vec<Vec<f32>> = holders.iter().zip(&table.free).map(|(h, f)| h.weight.iter().zip(f).map(|(w, f)| w * f).collect()).collect();
        let v = beyond.play_on(&holders, &same, &table, me, 0, &leaf, &reach, &picks, &table.free[me], &mut dice, &mut rows);
        assert_eq!(v.len(), LANES * n);
        v.iter().enumerate().for_each(|(i, &x)| { value[i] += x as f64; squares[i] += (x as f64).powi(2) });
        let mut m = table.free[me].clone();
        for k in (0..3).filter(|&k| k != me) {
            Against::new(&holders, &same, me, k).mass(&reach[k], &mut m);
        }
        m.iter().enumerate().for_each(|(i, &x)| mass[i] += x as f64);
    }
    assert_eq!(beyond.lost, 0);
    // The same hand dealt and played to its end, over and over.
    let play = StrategyRollout::new(Arc::clone(&file));
    let mut other = Rng::new(11);
    for i in 0..n - 1 {
        for way in [0, 2, 3] {
            let deals = 40_000;
            let (mut sum, mut square, mut count) = (0.0, 0.0, 0);
            while count < deals {
                let mut hole = *leaf.deal();
                hole.hole[seats[me]] = holders[me].cards[i];
                let mut choices = [0u8; MAX_PLAYERS];
                choices[seats[me]] = way as u8;
                let mut used = card_mask(flop) | card_mask(&holders[me].cards[i]);
                let mut fits = true;
                for k in (0..3).filter(|&k| k != me) {
                    let j = other.sample(&holders[k].weight[..holders[k].len() - 1].iter().map(|&w| w as f64).collect::<Vec<_>>());
                    let c = holders[k].cards[j];
                    fits &= used & card_mask(&c) == 0;
                    used |= card_mask(&c);
                    hole.hole[seats[k]] = c;
                    choices[seats[k]] = other.sample(&(0..LANES).map(|w| picks[k][w * holders[k].len()] as f64).collect::<Vec<_>>()) as u8;
                }
                if !fits {
                    continue;
                }
                let taken: Vec<Card> = (0..52).filter(|c| used >> c & 1 == 1).collect();
                hole.board = draw(&taken);
                // The seat that folded holds what is left over.
                let gone = used | card_mask(&hole.board);
                let mut spare = (0..52).filter(|c| gone >> c & 1 == 0);
                for s in (0..PLAYERS).filter(|s| !seats.contains(s)) {
                    hole.hole[s] = [spare.next().unwrap(), spare.next().unwrap()];
                }
                let won = play.play(leaf.with_deal(hole).unwrap(), &choices, &mut other)[seats[me]] as f64 + start.committed()[seats[me]] as f64;
                sum += won;
                square += won * won;
                count += 1;
            }
            let d = deals as f64;
            let (want, error) = (sum / d, ((square / d - (sum / d).powi(2)) / d).sqrt());
            let at = way * n + i;
            let b = boards as f64;
            let (got, mine) = (value[at] / mass[i], ((squares[at] / b - (value[at] / b).powi(2)) / b).sqrt() / (mass[i] / b));
            println!("hand {i}, way {way}: {got:.1} +- {mine:.1}, played out {want:.1} +- {error:.1}");
            assert!((got - want).abs() < 4.0 * (error * error + mine * mine).sqrt() + 0.5, "hand {i}, way {way}: {got} for {want} +- {error}");
        }
    }
}

/// In its seat: chances that add up, the same for one hand as for all of them, digit for digit again; it thinks in pots of two and more, and
/// before the flop only after a strange raise with four or fewer left.
#[test]
fn the_seat_thinks_when_the_recipe_says_so() {
    let file = file();
    let settings = Settings::parse("live=4/2/s8&live-turn=4/2/s8&iters=12/12/12&many=4/4/4&before=8").unwrap();
    let bots = [0, 1].map(|_| Yardstick::new(Arc::clone(&file), settings.clone()));
    let every: Vec<[Card; 2]> = (0..NUM_COMBOS).map(combo_cards).collect();
    let mut rng = Rng::new(77);
    let config = Config::new(&[2_000; PLAYERS], 50, 100, 0, 0).unwrap();
    let (mut thought, mut plain, mut early) = ([0; 5], 0, 0);
    for deal in 0..60u64 {
        let mut state = State::from_seed(&config, 500 + deal);
        while let Some(seat) = state.current_player() {
            let public = PublicState::new(&state);
            let mut p = ActionProbs::new();
            bots[0].action_probs(&public, state.hole_cards(seat), &mut p);
            assert!((p.total() - 1.0).abs() < 1e-6);
            let left = state.active_mask().count_ones() as usize;
            if state.street() != Street::Preflop {
                assert!(bots[0].thinks(&public));
                thought[left] += 1;
            } else if bots[0].thinks(&public) {
                early += 1;
            } else {
                let mut f = ActionProbs::new();
                file.action_probs(&public, state.hole_cards(seat), &mut f);
                assert_eq!(p, f, "it plays the file");
                plain += 1;
            }
            let mut again = ActionProbs::new();
            bots[1].action_probs(&public, state.hole_cards(seat), &mut again);
            assert_eq!(p, again, "a question repeats");
            let live: Vec<[Card; 2]> = every.iter().copied().filter(|h| card_mask(h) & card_mask(state.board()) == 0).collect();
            let at = live.iter().position(|h| card_mask(h) == card_mask(&state.hole_cards(seat))).unwrap();
            for &(a, x) in p.as_slice() {
                let mut row = vec![0.0; live.len()];
                bots[1].action_prob_for_range(&public, a, &live, &mut row);
                assert!((row[at] - x).abs() < 1e-9);
            }
            // Somebody strange sits here too: now and then a raise of a size of his own.
            let legal = state.legal_actions();
            let action = match legal.raise {
                // Before the flop they mostly call, so that three see it.
                _ if state.street() == Street::Preflop && rng.next_f64() < 0.6 => if legal.check { Action::Check } else { Action::Call },
                Some(r) if rng.next_f64() < 0.15 => Action::RaiseTo(r.min_to + ((r.max_to - r.min_to) as f64 * rng.next_f64() * 0.4) as u32),
                _ => p.sample(rng.next_f64()).unwrap(),
            };
            state.apply(action).unwrap();
        }
    }
    println!("decisions by players left {thought:?}, before the flop {early} thought and {plain} not; {:?}", bots[0].counts());
    assert!(thought[2] > 20 && thought[3] > 20 && thought[4] > 20 && early > 5 && plain > 50);
}

/// In its first round with two players it is our own searcher (`over:`) with other habits: playing the average and guessing nothing, the two
/// play the same, digit for digit, on the flop and on a turn or river after bigger pots that the file played (`many=off`). By the recipe it
/// plays the last iteration, which is something else.
#[test]
fn a_pot_of_two_is_our_own_searchers() {
    let file = file();
    let how = "live=4/2/s8&live-turn=4/2/s8&iters=20/20/20&stop=0.001";
    let named = Named::parse(&format!("streets=flop+turn+river&{how}@x")).unwrap();
    let menus = Arc::new(file.game().menus().clone());
    let over = Over::new(Arc::clone(&file), menus, named.settings, Limit::default(), true).unwrap().read_by(file.clone()).looking_on(file.clone());
    let bot = |play: &str| Yardstick::new(Arc::clone(&file), Settings::parse(&format!("{how}&many=off&before=0&play={play}")).unwrap());
    let (average, last) = (bot("average/average"), bot("last/average"));
    let hands: Vec<[Card; 2]> = (0..NUM_COMBOS).map(combo_cards).collect();
    let config = Config::new(&[2_000; PLAYERS], 50, 100, 0, 0).unwrap();
    // By street: decisions of a first round with two players. And hands whose last iteration isn't the average, and what the file played.
    let (mut same, mut differ, mut left_alone) = ([0; 4], 0, 0);
    let mut rng = Rng::new(78);
    for deal in 0..200u64 {
        let mut state = State::from_seed(&config, 900 + deal);
        let mut first = None;
        while state.current_player().is_some() && first.is_none_or(|s| s == state.street()) {
            let public = PublicState::new(&state);
            let mut played = ActionProbs::new();
            file.action_probs(&public, state.hole_cards(state.current_player().unwrap()), &mut played);
            let (mut a, mut b, mut c) = (ActionProbs::new(), ActionProbs::new(), ActionProbs::new());
            if average.thinks(&public) {
                first = Some(state.street());
                same[state.street().index()] += 1;
                for &hand in hands.iter().filter(|h| card_mask(*h) & card_mask(public.board()) == 0).step_by(7) {
                    [&mut a, &mut b, &mut c].into_iter().for_each(|p| p.clear());
                    over.action_probs(&public, hand, &mut a);
                    average.action_probs(&public, hand, &mut b);
                    last.action_probs(&public, hand, &mut c);
                    assert_eq!(a, b, "{hand:?} on the {:?}", state.street());
                    differ += usize::from(b != c);
                }
            } else {
                average.action_probs(&public, state.hole_cards(state.current_player().unwrap()), &mut b);
                assert_eq!(b, played, "the file plays");
                left_alone += usize::from(state.street() != Street::Preflop);
            }
            let legal = state.legal_actions();
            let calls = state.street() == Street::Preflop && rng.next_f64() < 0.6;
            state.apply(if calls { if legal.check { Action::Check } else { Action::Call } } else { played.sample(rng.next_f64()).unwrap() }).unwrap();
        }
    }
    println!("first rounds of two, by street {same:?}; {differ} hands play the last iteration otherwise; {left_alone} left to the file");
    assert!(same[1] > 10 && same[2] > 5 && same[3] > 0 && differ > 100 && left_alone > 50);
}

/// Beside the recipe (`docs/research/runs/three_in/README.md`): with `two=off` and `before=0` only the flop and the turn of three and more are
/// thought through; the brake never plays what the file hardly makes there and leaves the rest as the solve has it; the doubt changes the play; and a
/// question to one hand and to all of them get the same answer.
#[test]
fn the_doubt_and_the_brake() {
    let file = file();
    let bot = |more: &str| Yardstick::new(Arc::clone(&file), Settings::parse(&format!("two=off&before=0&many=6/6/0{more}")).unwrap());
    let bots = ["", "&known=0.05", "&blind=0.2", "&blind=0.2&known=0.05&read=file"].map(bot);
    let every: Vec<[Card; 2]> = (0..NUM_COMBOS).map(combo_cards).collect();
    let config = Config::new(&[2_000; PLAYERS], 50, 100, 0, 0).unwrap();
    let mut rng = Rng::new(78);
    let (mut thought, mut held, mut doubted) = (0, 0, 0);
    for deal in 0..60u64 {
        let mut state = State::from_seed(&config, 900 + deal);
        let mut began = 0;
        while let Some(seat) = state.current_player() {
            let public = PublicState::new(&state);
            if public.history().last().is_none_or(|m| m.street != state.street()) {
                began = state.active_mask().count_ones();
            }
            let ask = |i: usize| {
                let mut p = ActionProbs::new();
                bots[i].action_probs(&public, state.hole_cards(seat), &mut p);
                p
            };
            let mut f = ActionProbs::new();
            file.action_probs(&public, state.hole_cards(seat), &mut f);
            let [plain, brake, doubt, both] = [0, 1, 2, 3].map(ask);
            if matches!(state.street(), Street::Flop | Street::Turn) && began > 2 {
                assert!(bots.iter().all(|b| b.thinks(&public)));
                thought += 1;
                // A hand that the solve left out is played by the file.
                for &(a, x) in [&brake, &both].into_iter().filter(|p| **p != f).flat_map(|p| p.as_slice()) {
                    // A bet of the solve's own menu counts as the file's nearest one, so only what both have is compared.
                    if x > 0.0 && f.as_slice().iter().any(|y| y.0 == a) && !matches!(a, Action::RaiseTo(_)) {
                        assert!(f.prob(a) >= 0.05, "{a:?} {x} {f:?}");
                    }
                }
                held += usize::from(brake != plain);
                doubted += usize::from(doubt != plain);
                let live: Vec<[Card; 2]> = every.iter().copied().filter(|h| card_mask(h) & card_mask(state.board()) == 0).collect();
                let at = live.iter().position(|h| card_mask(h) == card_mask(&state.hole_cards(seat))).unwrap();
                for &(a, x) in both.as_slice() {
                    let mut row = vec![0.0; live.len()];
                    bots[3].action_prob_for_range(&public, a, &live, &mut row);
                    assert!((row[at] - x).abs() < 1e-6);
                }
            } else {
                assert!([&plain, &brake, &doubt, &both].iter().all(|p| **p == f), "the file plays the rest");
            }
            let legal = state.legal_actions();
            let action = match legal.raise {
                _ if state.street() == Street::Preflop && rng.next_f64() < 0.6 => if legal.check { Action::Check } else { Action::Call },
                _ => plain.sample(rng.next_f64()).unwrap(),
            };
            state.apply(action).unwrap();
        }
    }
    println!("{thought} decisions, held {held}, doubted {doubted}");
    assert!(thought > 30 && held > 0 && doubted > 5);
}

const THINKS: &str = "streets=flop+turn+river&live=4/2/s8&live-turn=4/2/s8&iters=12/12/12&stop=0.001&blind=0.2&known=0.05";

/// Our searcher on `file`, with these words more.
fn searcher(file: &Arc<TableBlueprint<Category>>, words: &str) -> Over<TableBlueprint<Category>> {
    searcher_on(Arc::clone(file), file, words)
}

/// The same with the file as `base`, for whoever wants it as any strategy.
fn searcher_on<S: lbr::Strategy + Send + Sync + ?Sized>(base: Arc<S>, file: &Arc<TableBlueprint<Category>>, words: &str) -> Over<S> {
    let named = Named::parse(&format!("{THINKS}{words}@x")).unwrap();
    let over = Over::new(base, Arc::new(file.game().menus().clone()), named.settings, Limit::default(), true).unwrap();
    let over = over.guessing(named.guess).unwrap().staying(named.near).staying_on_the_river(named.near_river).offering(named.more).read_by(file.clone()).looking_on(file.clone());
    let over = match named.adviser {
        Some(words) => {
            let others = std::iter::once(them(&trained(6))).chain(words.and.iter().zip(7..).map(|(_, seed)| them(&trained(seed)))).collect();
            over.advised_by(Arc::new(Adviser::new(words, them(file), others, Arc::new(file.game().menus().clone()))))
        }
        None => over,
    };
    let over = match named.lean {
        Some(words) => {
            let others = words.on.iter().zip(6..).map(|(_, seed)| them(&trained(seed))).collect();
            over.leaning(Arc::new(Lean::new(words, them(file), others)))
        }
        None => over,
    };
    match named.many {
        Some(n) => over.with_a_crowd(Arc::new(Yardstick::new(Arc::clone(file), Settings::crowd(n, 0.05, named.near.is_some_and(|n| n.rule.unless_lost))))),
        None => over,
    }
}

fn them(file: &Arc<TableBlueprint<Category>>) -> Them {
    Them { plays: file.clone(), reads: Some(file.clone()) }
}

/// `many=` in an `over:` name: our searcher for pots of two with the yardstick's solves for three and more. Where three or more came to the flop or the
/// turn it plays as the yardstick by itself; in pots of two that were so from the first card on it is the searcher without the word, to the last digit;
/// and where the third left on the flop, its own hands on the turn are those that made its moves there, everybody else's as ever.
#[test]
fn our_searcher_with_a_crowd() {
    let file = file();
    let bot = |words: &str| searcher(&file, words);
    let (today, new, alone) = (bot(""), Arc::new(bot("&many=6/6")), Yardstick::new(Arc::clone(&file), Settings::parse("two=off&before=0&many=6/6/0&known=0.05").unwrap()));
    // In another gear it is the searcher that the new words name, and where three or more are in the same one plays.
    let high = new.in_another_gear(&format!("over:{THINKS}&many=6/6@x"), "blind=0.1&anchor=4&floor=0.0001").unwrap();
    let named = bot("").other(&Named::parse(&format!("{}&anchor=4&floor=0.0001@x", THINKS.replace("blind=0.2", "blind=0.1"))).unwrap()).unwrap();
    let config = Config::new(&[2_000; PLAYERS], 50, 100, 0, 0).unwrap();
    let mut rng = Rng::new(79);
    // Decisions with three and more, in pots of two all along, and in those where the third left on the flop; there: hands whose chance is another one.
    let (mut crowd, mut two, mut later, mut moved) = (0, 0, 0, 0);
    for deal in 0..150u64 {
        let mut state = State::from_seed(&config, 1_900 + deal);
        let (mut began, mut most) = (0, 0);
        while let Some(seat) = state.current_player() {
            let public = PublicState::new(&state);
            if public.history().last().is_none_or(|m| m.street != state.street()) {
                began = state.active_mask().count_ones();
                most = if state.street() == Street::Preflop { 0 } else { most.max(began) };
            }
            let hand = state.hole_cards(seat);
            let ask = |bot: &dyn lbr::Strategy| {
                let mut p = ActionProbs::new();
                bot.action_probs(&public, hand, &mut p);
                p
            };
            let p = ask(&*new);
            if deal < 40 && (began > 2 || state.street() == Street::Preflop) {
                assert_eq!(p, ask(&high));
            } else if deal < 40 && most <= 2 {
                assert_eq!(ask(&high), ask(&named));
            }
            assert!((p.total() - 1.0).abs() < 1e-6);
            for &(a, x) in p.as_slice() {
                let mut one = [0.0];
                new.action_prob_for_range(&public, a, &[hand], &mut one);
                assert!((one[0] - x).abs() < 1e-6, "one hand and a range get the same answer");
            }
            if began > 2 && matches!(state.street(), Street::Flop | Street::Turn) {
                assert_eq!(p, ask(&alone));
                assert!(alone.thinks(&public));
                crowd += 1;
            } else if most <= 2 || state.street() == Street::Preflop {
                assert_eq!(p, ask(&today));
                two += usize::from(state.street() != Street::Preflop);
            } else if began == 2 && state.street() == Street::Turn {
                let (a, b) = (new.guess_at(&public, Street::Turn, seat), today.guess_at(&public, Street::Turn, seat));
                for other in (0..PLAYERS).filter(|&s| s != seat) {
                    assert_eq!(a.seat(other), b.seat(other), "the others are read as ever");
                }
                moved += (0..NUM_COMBOS).filter(|&c| (a.seat(seat)[c] - b.seat(seat)[c]).abs() > 1e-6).count();
                // Its own hands at the flop's start, times the chances of its own moves there.
                let mut mine = new.guess_at(&public, Street::Flop, seat).seat(seat).to_vec();
                let mut then = State::from_seed(&config, 1_900 + deal);
                for m in public.history().iter().take_while(|m| m.street != Street::Turn) {
                    if m.street == Street::Flop && m.seat as usize == seat {
                        for c in (0..NUM_COMBOS).filter(|&c| card_mask(&combo_cards(c)) & card_mask(then.board()) == 0) {
                            let mut p = ActionProbs::new();
                            alone.action_probs(&PublicState::new(&then), combo_cards(c), &mut p);
                            mine[c] *= p.prob(m.action);
                        }
                    }
                    then.apply(m.action).unwrap();
                }
                (0..NUM_COMBOS).filter(|&c| card_mask(&combo_cards(c)) & card_mask(state.board()) != 0).for_each(|c| mine[c] = 0.0);
                let (sum, all) = (mine.iter().sum::<f64>(), a.seat(seat).iter().sum::<f64>());
                if sum > 0.0 {
                    (0..NUM_COMBOS).for_each(|c| assert!((mine[c] / sum - a.seat(seat)[c] / all).abs() < 2e-3, "{} {}", mine[c] / sum, a.seat(seat)[c] / all));
                }
                later += 1;
            }
            let legal = state.legal_actions();
            let action = match legal.raise {
                _ if state.street() == Street::Preflop && rng.next_f64() < 0.6 => if legal.check { Action::Check } else { Action::Call },
                _ => p.sample(rng.next_f64()).unwrap(),
            };
            state.apply(action).unwrap();
        }
    }
    println!("with three and more {crowd}, two all along {two}, two after three {later}, where {moved} chances of its own hands moved");
    assert!(crowd > 30 && two > 20 && later > 5 && moved > 100);
    for (words, refused) in [
        ("&many=6/6", false), ("&many=6/0&unless=odd", false), ("&many=0/0", true), ("&many=6", true), ("&many=6/6/6", true), ("&many=6/6&upto=0.05", true), ("&many=6/6&menu=six-lean", true),
    ] {
        assert_eq!(Named::parse(&format!("{THINKS}{words}@x")).is_err(), refused, "{words}");
    }
    assert!(Named::parse("streets=river&many=6/6@x").is_err(), "it goes with known=");
}

/// The two words together: three and more are the crowd's as without the sizes, a pot that was one of two from the first card on has the sizes as without the crowd, and where the
/// third left on the flop the sizes come on top of the crowd's play. And the two that differ in the sizes alone still share what they solved, to the last digit what each finds by itself.
#[test]
fn more_sizes_go_with_a_crowd() {
    let file = file();
    let words = "&more-turn=b0.2+b0.8&more-river=b0.2+b0.8";
    let (sizes, crowd, both) = (searcher(&file, words), searcher(&file, "&many=6/6"), searcher(&file, &format!("&many=6/6{words}")));
    let beside = crowd.weighing(Named::parse(&format!("{THINKS}{words}@x")).unwrap().more);
    let config = Config::new(&[2_000; PLAYERS], 50, 100, 0, 0).unwrap();
    let mut rng = Rng::new(80);
    // Decisions with three and more in, in pots of two all along, and in those where the third left; among the last two: new bets that were made.
    let (mut many, mut two, mut later, mut made) = (0, 0, 0, [0; 2]);
    for deal in 0..240u64 {
        let mut state = State::from_seed(&config, 2_100 + deal);
        let (mut began, mut most) = (0, 0);
        while let Some(seat) = state.current_player() {
            let public = PublicState::new(&state);
            if public.history().last().is_none_or(|m| m.street != state.street()) {
                began = state.active_mask().count_ones();
                most = if state.street() == Street::Preflop { 0 } else { most.max(began) };
            }
            let ask = |bot: &dyn lbr::Strategy| {
                let mut p = ActionProbs::new();
                bot.action_probs(&public, state.hole_cards(seat), &mut p);
                p
            };
            let (p, without) = (ask(&both), ask(&crowd));
            assert_eq!(p, ask(&beside), "side by side as alone");
            let own = |p: &ActionProbs| p.as_slice().iter().filter(|x| x.1 > 0.0 && matches!(x.0, Action::RaiseTo(_)) && !without.as_slice().iter().any(|y| y.0 == x.0)).count();
            if state.street() == Street::Preflop || state.street() == Street::Flop || began > 2 {
                assert_eq!(p, without);
                many += usize::from(began > 2 && state.street() >= Street::Flop);
            } else if most <= 2 {
                assert_eq!(p, ask(&sizes));
                (two, made[0]) = (two + 1, made[0] + own(&p));
            } else {
                (later, made[1]) = (later + 1, made[1] + own(&p));
            }
            let legal = state.legal_actions();
            let action = match legal.raise {
                _ if state.street() == Street::Preflop && rng.next_f64() < 0.6 => if legal.check { Action::Check } else { Action::Call },
                _ => p.sample(rng.next_f64()).unwrap(),
            };
            state.apply(action).unwrap();
        }
    }
    println!("with three and more {many}, two all along {two}, two after three {later}, new bets {made:?}");
    assert!(many > 30 && two > 15 && later > 15 && made.iter().all(|&x| x > 0));
}

/// A mend answers before the flop, so the moves there are read by it ([`Yardstick::reading`]): by one that only ever calls with pairs, everybody who called holds a pair, and
/// after the flop the file reads as ever.
#[test]
fn a_reader_of_its_own_before_the_flop() {
    struct Pairs;
    impl search::table::ActionModel for Pairs {
        fn probs(&self, before: &PublicState<'_>, _: Action, hands: &[[Card; 2]], out: &mut [f64]) {
            assert_eq!(before.street(), Street::Preflop);
            hands.iter().zip(out).for_each(|(h, x)| *x = f64::from(u8::from(eval_card(h[0]).rank() == eval_card(h[1]).rank())));
        }
    }
    let file = file();
    let bot = || Yardstick::new(Arc::clone(&file), Settings::crowd([4, 4], 0.05, false));
    let (plain, mended) = (bot(), bot().reading(Arc::new(Pairs)));
    let mut state = State::from_seed(&Config::new(&[2_000; PLAYERS], 50, 100, 0, 0).unwrap(), 11);
    while state.street() != Street::Turn {
        state.apply(if state.legal_actions().check { Action::Check } else { Action::Call }).unwrap();
    }
    let public = PublicState::new(&state);
    let pairs = |hands: &[f64]| (0..NUM_COMBOS).filter(|&c| hands[c] > 0.0).all(|c| { let [a, b] = combo_cards(c); eval_card(a).rank() == eval_card(b).rank() });
    for street in [Street::Flop, Street::Turn] {
        let (a, b) = (plain.ranges(&public, street), mended.ranges(&public, street));
        for seat in 0..PLAYERS {
            assert!(!pairs(a.seat(seat)) && pairs(b.seat(seat)) && b.seat(seat).iter().any(|&w| w > 0.0));
        }
    }
    let mut p = ActionProbs::new();
    mended.action_probs(&public, state.hole_cards(state.current_player().unwrap()), &mut p);
    assert!((p.total() - 1.0).abs() < 1e-6);
}

/// The judge of a decision: a long solve gives up less than the file and than a solve of a few rounds, on average over spots, and next to nothing itself.
#[test]
fn a_long_solve_judges_the_file() {
    let file = file();
    let bot = |n: u32| Yardstick::new(Arc::clone(&file), Settings::parse(&format!("two=off&before=0&many={n}/{n}/0")).unwrap());
    let (long, short) = (bot(150), bot(3));
    let config = Config::new(&[2_000; PLAYERS], 50, 100, 0, 0).unwrap();
    let mut rng = Rng::new(79);
    let (mut lost, mut spots) = ([0.0; 3], 0);
    for deal in 0..24u64 {
        let mut state = State::from_seed(&config, 1_700 + deal);
        while let Some(seat) = state.current_player() {
            let public = PublicState::new(&state);
            if state.street() == Street::Turn && state.active_mask().count_ones() > 2 {
                if let Some(x) = long.judge(&public, 30, &[&short]) {
                    x.lost.iter().zip(&mut lost).for_each(|(x, l)| *l += x / x_pot(&state));
                    spots += 1;
                }
                break;
            }
            let legal = state.legal_actions();
            let mut p = ActionProbs::new();
            file.action_probs(&public, state.hole_cards(seat), &mut p);
            let action = if rng.next_f64() < 0.8 && !matches!(legal.raise, None) { if legal.check { Action::Check } else { Action::Call } } else { p.sample(rng.next_f64()).unwrap() };
            state.apply(action).unwrap();
        }
    }
    let lost = lost.map(|x| x / spots as f64);
    println!("{spots} turns, given up in parts of the pot: long {:.3}, file {:.3}, short {:.3}", lost[0], lost[1], lost[2]);
    assert!(spots > 8 && lost[0] < 0.1 && lost[0] < lost[1] && lost[0] < lost[2]);
}

fn x_pot(state: &State) -> f64 {
    state.pot() as f64
}

/// The whole bot with every piece in one name (`docs/research/runs/pieces/README.md`): two gears, a council that plans ahead and tells the searcher what the others hold, thinking for three
/// and more, more bets of our own, a second file that is asked, and a brake that rests where the file is lost. Each piece is held against the bot without it, at the same decisions with the
/// same notes:
///
/// - the gear: it is the bot of the usual gear or the one that has the high gear's words in its name, as the notes say, and never the high one for want of hands on them;
/// - more bets: none where three or more began the street, and there it is the bot without them;
/// - three and more: where two were in from the flop on it is the bot without `many=`;
/// - the second file: it isn't asked with three or more in, nor on a river where the council tells the hands, and there it is the bot without it. Elsewhere, in either gear, what is other is an
///   agreed move, never an all-in and never a bet that the files don't know, or the file's own mix after one that the thinking didn't know;
/// - `adviser-when=shut`: the bot with the second file while the council isn't open, and the one without it where it is; and beside a council that is never open the bot without the word;
/// - more files than two, in the form `least` (the panel's, with `adviser-when=shut`): the bot without a second file at every decision where nobody is asked, and else a move that they have ahead;
/// - `lean=` on more files (the panel's too, with `lean-when=shut`): the bot without it but on a river of two while the council isn't open. With files that are asked beside it, what is
///   played is what they have ahead or the leaning bot's own mix;
/// - the council, planning ahead: when it speaks, and what it says, is the same whatever the thinking has.
#[test]
fn the_pieces_together() {
    use arena::View;
    use council::agent::Named as CouncilNamed;
    use search::both::{Both, From, Seated};
    use search::council_river::Telling;
    use search::gears::{Gears, Sign};
    let file = file();
    let on: Arc<dyn council::File> = file.clone();
    let council = |pays: &str| {
        let name = format!("file?salt=1&home=seat&pays={pays}&credit=60&copies=2&counts=now&asked=2&kinds=GT&ahead=8:2&trust=10:0.3");
        Arc::new(CouncilNamed::parse(&name).unwrap().open_on(Arc::clone(&on)).unwrap())
    };
    // The second one is at a price that nobody ever pays.
    let (council, never_open) = (council("0.06"), council("1000"));
    let (many, sizes, high) = ("&many=6/6", "&more-turn=b0.2+b0.8&more-river=b0.2+b0.8", "blind-river=0.05&step=4");
    let second = "&unless=lost&adviser=second?tables=cards&adviser-plays=100";
    let lean = "&lean=0.75&lean-on=second?tables=cards&lean-on=third?tables=cards&lean-when=shut";
    let sign = Sign { most: 0.5, hands: 40 };
    let with = |council: &Arc<council::agent::Council>, words: String, gear: Option<Sign>| {
        let usual = Arc::new(searcher_on(Arc::clone(&file) as Arc<dyn lbr::Strategy + Send + Sync>, &file, &words));
        let gears = gear.map(|sign| Gears { high: Arc::new(Depths::new(vec![(1, Arc::new(usual.in_another_gear(&format!("over:{THINKS}{words}@x"), high).unwrap()))])), sign });
        let mut bot = Seated::new(Arc::new(Both::telling(Arc::clone(council), usual, Telling::parse("posterior@river").unwrap()).unwrap().with_gears(gears).unwrap()));
        bot.begin_session(0);
        bot
    };
    let bot = |words: String, gear: Option<Sign>| with(&council, words, gear);
    let mut bots = [
        bot(format!("{many}{sizes}{second}"), Some(sign)),
        bot(format!("{many}{sizes}{second}"), None),
        // The high gear's river holds on to the file, so it knows the file's bets alone; its turn is the usual one's.
        bot(format!("{many}&more-turn=b0.2+b0.8&{high}{second}"), None),
        bot(format!("{many}{second}"), Some(sign)),
        bot(format!("{sizes}{second}"), Some(sign)),
        bot(format!("{many}{sizes}{second}"), Some(Sign { most: 1e9, hands: 100_000 })),
        bot(format!("{many}{sizes}&unless=lost"), Some(sign)),
        bot(format!("{many}{sizes}{second}&adviser-when=shut"), Some(sign)),
        bot(format!("{many}{sizes}{second}&adviser-and=third?tables=cards&adviser-form=least&adviser-when=shut"), Some(sign)),
        bot(format!("{many}{sizes}&unless=lost{lean}"), None),
        bot(format!("{many}{sizes}{second}&adviser-when=shut{lean}"), None),
    ];
    let mut closed = ["", "&adviser-when=shut"].map(|when| with(&never_open, format!("{many}{sizes}{second}{when}"), None));
    let mut rng = Rng::new(81);
    // Decisions of the thinking with three and more, and of two in the high gear and in the usual one; those of the council; and new bets on the turn and on the river, by the gear.
    let (mut crowd, mut two, mut spoke, mut new) = (0, [0; 2], 0, [[0; 2]; 2]);
    // Agreed moves by the gear, and rivers on which the council told the hands.
    let (mut agreed, mut told) = ([0; 2], 0);
    // Agreed moves that `adviser-when=shut` leaves out, and those that it keeps.
    let mut left_out = [0; 2];
    // Moves of the three files' smallest lead.
    let mut of_three = 0;
    // Rivers on which leaning changed the mix, and decisions of all streets where a move of the files that were asked beside it took the place of the leaning bot's.
    let (mut leaned, mut beside) = (0, 0);
    for deal in 0..1_000u64 {
        let config = Config::new(&[2_000; PLAYERS], 50, 100, 0, deal as usize % PLAYERS).unwrap();
        let mut state = State::from_seed(&config, 5_100 + deal);
        let ids = [0, 1, 2, 3];
        let begin = View::new(&state, 0, deal).with_ids(&ids);
        bots.iter_mut().chain(&mut closed).for_each(|b| b.begin_hand(&begin));
        let (mut began, mut most) = (0, 0);
        // Whether the council was open at our decisions of this round, the last one among them.
        let mut was_open = vec![];
        while let Some(seat) = state.current_player() {
            if PublicState::new(&state).history().last().is_none_or(|m| m.street != state.street()) {
                began = state.active_mask().count_ones();
                most = if state.street() == Street::Preflop { 0 } else { most.max(began) };
                was_open.clear();
            }
            let mut played = None;
            // The notes grow for a while, and with three and more in it isn't asked for ever.
            if seat == 0 && (deal < 60 || began > 2 && crowd >= 25) {
                let view = View::new(&state, 0, deal).with_ids(&ids);
                bots.iter_mut().chain(&mut closed).for_each(|b| { b.without_thinking(&view); });
                was_open.push(bots[0].adviser().judged());
            } else if seat == 0 {
                let view = View::new(&state, 0, deal).with_ids(&ids);
                let others: Vec<usize> = (1..PLAYERS).filter(|&s| !state.is_folded(s)).collect();
                let notes = bots[0].adviser().notes().get(&(others[0] as u32));
                let up = others.len() == 1 && notes.is_some_and(|x| x.hands() >= sign.hands && x.leaning() <= sign.most);
                let [(all, from), low, high, unsized_, uncrowded, never, unasked, shut, panel, leans, leans_and_asks] = bots.each_mut().map(|b| b.chances(&view));
                was_open.push(bots[0].adviser().judged());
                assert!([&low, &high, &unsized_, &uncrowded, &never, &unasked, &shut, &panel, &leans, &leans_and_asks].iter().all(|x| x.1 == from), "the council speaks when it speaks");
                assert_eq!(never.0, low.0, "too few hands on the notes");
                let public = PublicState::new(&state);
                if from == From::Council || state.street() == Street::Preflop {
                    assert!([&low, &high, &unsized_, &uncrowded, &unasked, &shut, &panel, &leans, &leans_and_asks].iter().all(|x| x.0 == all));
                    spoke += usize::from(from == From::Council);
                } else {
                    assert_eq!(all, if up { high.0 } else { low.0.clone() });
                    let crowded = began > 2 && state.street() != Street::River;
                    if began > 2 {
                        assert_eq!(all, unsized_.0, "no new bets with three or more in");
                        assert_eq!(all, unasked.0, "nobody is asked with three or more in");
                        assert_eq!(all, panel.0, "nor are three files");
                        crowd += usize::from(crowded);
                    } else if most <= 2 {
                        assert_eq!(all, uncrowded.0, "nobody else was there");
                    }
                    // If it opened or shut within the round, an earlier agreed move of the one is none of the other's.
                    let open = *was_open.last().unwrap();
                    if was_open.iter().all(|&x| x == open) {
                        assert_eq!(shut.0, if open { unasked.0.clone() } else { all.clone() }, "the second file is asked while the council is shut");
                        left_out[usize::from(!open)] += usize::from(all != unasked.0);
                        assert!(!open || panel.0 == unasked.0, "three files are asked while the council is shut");
                        if !up {
                            let river = state.street() == Street::River;
                            assert!(!(open || began > 2 || !river) || leans.0 == unasked.0, "it leans on a river of two while the council is shut");
                            assert!(river && !open || leans_and_asks.0 == shut.0, "elsewhere the files that are asked are all there is");
                            leaned += usize::from(leans.0 != unasked.0);
                            if leans_and_asks.0 != leans.0 && river && !open {
                                let mut own = ActionProbs::new();
                                file.action_probs(&public, state.hole_cards(0), &mut own);
                                let one = leans_and_asks.0.iter().find(|x| x.1 == 1.0).map(|x| x.0);
                                assert!(one.is_some_and(|a| !all_in(&public, a)) || leans_and_asks.0 == own.as_slice(), "{leans_and_asks:?} for {leans:?}");
                            }
                            beside += usize::from(leans_and_asks.0 != leans.0);
                        }
                    }
                    if began == 2 {
                        two[usize::from(up)] += 1;
                        let pot = state.pot() as f64;
                        let small = |a: Action| matches!(a, Action::RaiseTo(to) if state.max_bet() == 0 && (to as f64 / pot - 0.2).abs() < 0.02);
                        let bets_small = |p: &[(Action, f64)]| p.iter().any(|x| x.1 > 0.0 && small(x.0));
                        let river = state.street() == Street::River;
                        if state.street() != Street::Flop {
                            new[usize::from(up)][usize::from(river)] += usize::from(bets_small(&unasked.0));
                        }
                        if panel.0 != unasked.0 {
                            let mut own = ActionProbs::new();
                            file.action_probs(&public, state.hole_cards(0), &mut own);
                            let one = panel.0.iter().find(|x| x.1 == 1.0).map(|x| x.0);
                            assert!(one.is_some_and(|a| !all_in(&public, a) && !small(a)) || panel.0 == own.as_slice(), "{panel:?} for {unasked:?}");
                            of_three += 1;
                        }
                        if river && bots[0].adviser().judged() {
                            assert_eq!(all, unasked.0, "the council told it what the other one holds");
                            told += 1;
                        } else if all != unasked.0 {
                            let mut own = ActionProbs::new();
                            file.action_probs(&public, state.hole_cards(0), &mut own);
                            let one = all.iter().find(|x| x.1 == 1.0).map(|x| x.0);
                            assert!(one.is_some_and(|a| !all_in(&public, a) && !small(a)) || all == own.as_slice(), "{all:?} for {unasked:?}");
                            agreed[usize::from(up)] += 1;
                        }
                    }
                }
                let [always, shut] = closed.each_mut().map(|b| b.chances(&view));
                assert_eq!(always, shut, "a council that is never open");
                assert!(always.1 == From::Searcher);
                played = Some(all);
            }
            let legal = state.legal_actions();
            let mut p = ActionProbs::new();
            file.action_probs(&PublicState::new(&state), state.hole_cards(seat), &mut p);
            let mut action = p.sample(rng.next_f64()).unwrap();
            if let Some(all) = played.filter(|_| state.street() != Street::Preflop) {
                let mut x = rng.next_f64() * all.iter().map(|y| y.1).sum::<f64>();
                action = all.iter().find(|y| { x -= y.1; x <= 0.0 }).unwrap_or(&all[0]).0;
            } else if state.street() == Street::Preflop && rng.next_f64() < [1.0, 0.6, 0.2, 0.2][seat] || seat == 1 && action == Action::Fold && rng.next_f64() < 0.7 {
                action = if legal.check { Action::Check } else { Action::Call };
            }
            state.apply(action).unwrap();
        }
        let net = state.payouts(&nlhe::EvalRanker).unwrap()[0];
        let end = View::finished(&state, 0, deal, net).with_ids(&ids);
        bots.iter_mut().chain(&mut closed).for_each(|b| b.end_hand(&end));
    }
    println!("three and more {crowd}, two in the usual gear and the high one {two:?}, the council {spoke}, new bets {new:?}, agreed moves {agreed:?}, told rivers {told}, agreed while open and while shut {left_out:?}, by the smallest lead of three {of_three}, leaning {leaned}, asked beside it {beside}");
    assert!(crowd > 20 && two.iter().all(|&n| n > 10) && spoke > 0);
    assert!(new[0].iter().all(|&n| n > 0) && new[1][0] > 0 && new[1][1] == 0, "{new:?}");
    assert!(agreed.iter().all(|&n| n > 2) && told > 0, "{agreed:?} {told}");
    assert!(left_out.iter().all(|&n| n > 0) && of_three > 0, "{left_out:?} {of_three}");
    assert!(leaned > 0 && beside > 0, "{leaned} {beside}");
}

/// `lean-weigh=notes` in a chair ([`Seated`]): it keeps for every other player the sums of what the files say about his hands, for nobody else's, forgets them with the session, and leans on the river of
/// a hand by the notes as they were when the hand began.
#[test]
fn a_chair_keeps_count_of_whom_they_play_like() {
    use council::agent::Named as CouncilNamed;
    use arena::View;
    use search::both::{Both, Seated};
    use search::council_river::Telling;
    let file = file();
    let on: Arc<dyn council::File> = file.clone();
    let council = Arc::new(CouncilNamed::parse("file?salt=1&home=seat&pays=1000&credit=60&copies=2&counts=now&asked=2&kinds=GT&ahead=8:2&trust=10:0.3").unwrap().open_on(on).unwrap());
    let words = |weigh: &str| format!("&lean=0.5&lean-on=second?tables=cards&lean-on=third?tables=cards&lean-weigh={weigh}");
    let over = |weigh: &str| Arc::new(searcher_on(Arc::clone(&file) as Arc<dyn lbr::Strategy + Send + Sync>, &file, &words(weigh)));
    let (beside, alone) = (over("notes"), over("notes"));
    let chair = |over| {
        let mut chair = Seated::new(Arc::new(Both::telling(Arc::clone(&council), over, Telling::parse("posterior@river").unwrap()).unwrap()));
        chair.begin_session(0);
        chair
    };
    let (mut notes, mut hand) = (chair(beside), chair(over("hand")));
    let mut rng = Rng::new(82);
    // By player, as the seats change: what this test adds up by itself.
    let mut sums = vec![[0.0; 3]; PLAYERS];
    let (mut rivers, mut other) = (0, 0);
    for deal in 0..if cfg!(debug_assertions) { 40 } else { 120u64 } {
        let config = Config::new(&[2_000; PLAYERS], 50, 100, 0, deal as usize % PLAYERS).unwrap();
        let mut state = State::from_seed(&config, 9_100 + deal);
        // We sit in seat 0, the others move on by a seat with every hand.
        let ids: Vec<u32> = (0..PLAYERS as u32).map(|s| if s == 0 { 0 } else { 1 + (s - 1 + deal as u32) % 3 }).collect();
        let begin = View::new(&state, 0, deal).with_ids(&ids);
        [&mut notes, &mut hand].into_iter().for_each(|x| x.begin_hand(&begin));
        let met = (0..PLAYERS).map(|s| (s > 0 && deal > 0).then(|| sums[ids[s] as usize].to_vec()).filter(|x| x[0] != 0.0)).collect();
        let now = alone.having_met(Arc::new(met));
        while let Some(seat) = state.current_player() {
            let mut p = ActionProbs::new();
            if seat == 0 {
                let view = View::new(&state, 0, deal).with_ids(&ids);
                let (said, by_hand) = (notes.chances(&view), hand.chances(&view));
                if state.street() == Street::River {
                    now.action_probs(&PublicState::new(&state), state.hole_cards(0), &mut p);
                    assert_eq!(said.0, p.as_slice());
                    (rivers, other) = (rivers + 1, other + usize::from(said.0 != by_hand.0));
                } else {
                    assert_eq!(said.0, by_hand.0);
                }
            }
            let legal = state.legal_actions();
            p.clear();
            file.action_probs(&PublicState::new(&state), state.hole_cards(seat), &mut p);
            let mut action = p.sample(rng.next_f64()).unwrap();
            // Most hands get to the river with us and one other.
            let stays = seat == 0 || seat == 1 + deal as usize % 3;
            if state.street() == Street::Preflop && !stays && !legal.check && rng.next_f64() < 0.9 {
                action = Action::Fold;
            } else if stays && rng.next_f64() < if state.street() == Street::Preflop { 1.0 } else { 0.7 } {
                action = if legal.check { Action::Check } else { Action::Call };
            }
            state.apply(action).unwrap();
        }
        let public = PublicState::new(&state);
        for seat in 1..PLAYERS {
            let says = alone.lean().unwrap().likely(&public, seat);
            sums[ids[seat] as usize].iter_mut().zip(says).for_each(|(sum, x)| *sum += x);
        }
        let net = state.payouts(&nlhe::EvalRanker).unwrap()[0];
        let end = View::finished(&state, 0, deal, net).with_ids(&ids);
        [&mut notes, &mut hand].into_iter().for_each(|x| x.end_hand(&end));
        for id in 1..PLAYERS as u32 {
            assert_eq!(notes.met(id).unwrap_or(&[0.0; 3]), sums[id as usize], "player {id} after hand {deal}");
        }
        assert!(notes.met(0).is_none() && hand.met(1).is_none(), "nobody keeps count of oneself, and nobody who doesn't need it");
    }
    println!("{rivers} decisions on the river, {other} other than without the notes");
    assert!(rivers > 10 && other > 5, "{rivers} {other}");
    notes.begin_session(1);
    assert!((0..4).all(|id| notes.met(id).is_none()), "a new session, new people");
}
