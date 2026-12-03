//! The exact walk of a depth-limited subgame (Phase 8b, the 10 s limit's lever (2)): a turn
//! stopped at the river's card, each leaf's rest of the hand played by the rollouts'
//! strategy. The walk's values and best responses are a brute force's (every deal, every
//! seat's continuation, every river card, every action of the strategy); its values are the
//! mean of the game's own playouts, rollouts included; it is the same on any number of
//! threads; and a solve's NashConv in the depth-limited game falls.

use std::collections::HashMap;
use std::sync::Arc;

use abstract_game::{preflop_class, Bucketer, Menus, Size, Street, TableGame, TableMenus};
use blueprint::{StrategyFile, TableBlueprint};
use cfr::{Game, InfoKey, Mccfr, MccfrConfig, Node, Rng, Sampling, Solver};
use lbr::{card_mask, combo_cards, combo_index, ActionProbs, PublicState, Strategy, NUM_COMBOS};
use nlhe::{parse_card, Action, Card, Config, Deal, EvalRanker, HandRanker, State, MAX_PLAYERS};
use search::cards::mix;
use search::multi::game::round_start;
use search::multi::rollout::biased_probs;
use search::multi::{
    exact_limited, DepthRule, ExactHands, Kind, LeafRest, MultiGame, MultiPolicy, MultiSettings,
    MultiSolve, MultiSpot, MultiTree, Rollout, StrategyRollout, CONTINUATIONS,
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
            vec![vec![Pot(0.5), Pot(1.0), AllIn], vec![AllIn]],
        ],
        limp: true,
    });
    TableGame::new(PLAYERS, STACK / 100, &menus, Category, 1 << 22).unwrap()
}

/// A table blueprint of four at 20 big blinds, trained briefly on one thread.
fn blueprint() -> Arc<TableBlueprint<Category>> {
    let iterations = if cfg!(debug_assertions) { 300 } else { 3_000 };
    let mut solver = Mccfr::new(table_game(), MccfrConfig::new(Sampling::External, 7));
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

/// Leaves at the river's card.
const AT_THE_RIVER: DepthRule = DepthRule {
    next_card: true,
    raises: None,
};

fn c(s: &str) -> Card {
    parse_card(s).unwrap()
}

fn cards(s: &str) -> Vec<Card> {
    s.split_whitespace().map(c).collect()
}

/// Four seats of 20 big blinds (button 0): the seat after the big blind folds, the others
/// call and check to the turn.
fn three_on_the_turn() -> State {
    let config = Config::new(&[STACK; PLAYERS], 50, 100, 0, 0).unwrap();
    let mut actions = vec![Action::Fold, Action::Call, Action::Call, Action::Check];
    actions.extend(std::iter::repeat_n(Action::Check, 3));
    let s = round_start(&config, &actions);
    assert_eq!(s.street(), nlhe::Street::Turn);
    s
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

/// A made-up strategy for each information set, the same for the same key and action.
fn scrambled(key: InfoKey, out: &mut [f64]) {
    let mut total = 0.0;
    for (a, o) in out.iter_mut().enumerate() {
        let z = mix(key.wrapping_mul(0x9e37_79b9_7f4a_7c15) ^ a as u64 ^ 0x5eed);
        *o = 0.05 + (z >> 11) as f64 / (1u64 << 53) as f64;
        total += *o;
    }
    for o in out.iter_mut() {
        *o /= total;
    }
}

/// [`scrambled`] by the game's information keys: the turn's decisions and the picks.
struct Scrambled;

impl MultiPolicy for Scrambled {
    fn probs(&self, node: u32, combo: usize, out: &mut [f64]) {
        scrambled(MultiGame::<ExactHands>::key(node, 0, combo as u32), out)
    }

    fn pick_probs(&self, leaf: u32, seat: usize, combo: usize, out: &mut [f64]) {
        scrambled(MultiGame::<ExactHands>::pick_key(leaf, seat, combo), out)
    }
}

/// A game on `board` from the three-way turn, leaves at the river's card, with each seat's
/// range `ranges[seat]` (seat 3 folded).
fn limited_game(
    board: &[Card],
    ranges: &[Vec<f64>],
    bp: &Arc<TableBlueprint<Category>>,
) -> MultiGame<ExactHands> {
    let start = three_on_the_turn();
    let tree = MultiTree::build(&start, &search_menus(), &[], AT_THE_RIVER);
    assert!(tree.leaves() > 0);
    let mut refs: Vec<Option<&[f64]>> = ranges.iter().map(|r| Some(&r[..])).collect();
    refs.push(None);
    let rollout: Arc<dyn Rollout> = Arc::new(StrategyRollout::new(bp.clone()));
    MultiGame::new(tree, board, &refs, 0.0, ExactHands)
        .unwrap()
        .with_rollout(rollout)
}

/// Each holder's seat and live combos with their reach (zero for a combo the river took).
type Reach = Vec<(usize, Vec<(usize, f64)>)>;

fn root_reach(game: &MultiGame<ExactHands>) -> Reach {
    game.ranges()
        .iter()
        .map(|r| {
            let live = r
                .combos
                .iter()
                .map(|&k| k as usize)
                .zip(r.weights.iter().copied());
            (r.seat, live.collect())
        })
        .collect()
}

/// The continuations of the holders (seats 0 to 2) as one number, seat 0's lowest.
fn profile(choices: &[usize; 3]) -> usize {
    choices[0] + CONTINUATIONS * choices[1] + CONTINUATIONS * CONTINUATIONS * choices[2]
}

const PROFILES: usize = CONTINUATIONS * CONTINUATIONS * CONTINUATIONS;

/// Each seat's payoff (from the root) for each profile of continuations below `state`,
/// summed over the strategy's every action: `factors[seat][choice]` is the probability of
/// the seat's actions so far when it plays continuation `choice`.
fn rest_by_profile(
    bp: &TableBlueprint<Category>,
    state: &State,
    factors: [[f64; CONTINUATIONS]; 3],
    root: &[u32; MAX_PLAYERS],
    weight: f64,
    out: &mut [[f64; MAX_PLAYERS]; PROFILES],
) {
    match state.current_player() {
        None => {
            let paid = state.payouts(&EvalRanker).unwrap();
            for c0 in 0..CONTINUATIONS {
                for c1 in 0..CONTINUATIONS {
                    for c2 in 0..CONTINUATIONS {
                        let p = factors[0][c0] * factors[1][c1] * factors[2][c2] * weight;
                        let o = &mut out[profile(&[c0, c1, c2])];
                        for s in 0..MAX_PLAYERS {
                            o[s] += p * (paid[s] as f64 + root[s] as f64);
                        }
                    }
                }
            }
        }
        Some(seat) => {
            assert!(seat < 3, "the folded seat never acts");
            let mut probs = ActionProbs::new();
            bp.action_probs(&PublicState::new(state), state.hole_cards(seat), &mut probs);
            let biased: Vec<Vec<f64>> = (0..CONTINUATIONS)
                .map(|ch| {
                    let mut w = Vec::new();
                    biased_probs(&probs, ch as u8, &mut w);
                    w
                })
                .collect();
            for (i, &(a, _)) in probs.as_slice().iter().enumerate() {
                let mut f = factors;
                for ch in 0..CONTINUATIONS {
                    f[seat][ch] *= biased[ch][i];
                }
                if f[seat].iter().all(|&x| x == 0.0) {
                    continue;
                }
                let mut next = state.clone();
                next.apply(a).unwrap();
                rest_by_profile(bp, &next, f, root, weight, out);
            }
        }
    }
}

/// Each seat's payoff for each profile of continuations at `leaf` with the holders' hands
/// `hands` (seats 0 to 2): every river card left, every action of the strategy.
fn leaf_table(
    game: &MultiGame<ExactHands>,
    bp: &TableBlueprint<Category>,
    leaf: u32,
    hands: [usize; 3],
) -> [[f64; MAX_PLAYERS]; PROFILES] {
    let board = game.board();
    let mut used = card_mask(board);
    let mut hole = [[0 as Card; 2]; PLAYERS];
    for (seat, &h) in hands.iter().enumerate() {
        hole[seat] = combo_cards(h);
        used |= card_mask(&hole[seat]);
    }
    let rivers: Vec<Card> = (0..52).filter(|&x| used & (1 << x) == 0).collect();
    assert_eq!(rivers.len(), 42);
    let mut out = [[0.0; MAX_PLAYERS]; PROFILES];
    for &river in &rivers {
        let u = used | 1 << river;
        let mut free = (0..52u8).filter(|&x| u & (1 << x) == 0);
        hole[3] = [free.next().unwrap(), free.next().unwrap()];
        let b = [board[0], board[1], board[2], board[3], river];
        let state = game
            .tree()
            .state(leaf)
            .with_deal(Deal::new(&hole, b).unwrap())
            .unwrap();
        let root = game.tree().root_committed();
        let ones = [[1.0; CONTINUATIONS]; 3];
        rest_by_profile(bp, &state, ones, root, 1.0 / 42.0, &mut out);
    }
    out
}

/// Holder `seat`'s values at `node` by brute force, in the order of its combos in `reach`:
/// every pair of the others' hands one by one; at a leaf every profile of continuations,
/// river card and action of the strategy (`tables`, memoized); after an all-in on the turn
/// every river card.
#[allow(clippy::too_many_arguments)]
fn brute(
    game: &MultiGame<ExactHands>,
    bp: &TableBlueprint<Category>,
    node: u32,
    seat: usize,
    reach: &Reach,
    best: bool,
    river: Option<&[u32]>,
    ranks: &[Vec<u32>],
    tables: &mut HashMap<(u32, [usize; 3]), [[f64; MAX_PLAYERS]; PROFILES]>,
) -> Vec<f64> {
    let tree = game.tree();
    let n = tree.node(node);
    let me = reach.iter().position(|(s, _)| *s == seat).unwrap();
    let mine = reach[me].1.clone();
    let mut out = vec![0.0; mine.len()];
    // Every deal of the others' hands with mine, with the others' weight.
    let deals_with = |h: usize| {
        let hm = card_mask(&combo_cards(h));
        let others: Vec<&(usize, Vec<(usize, f64)>)> =
            reach.iter().filter(|(s, _)| *s != seat).collect();
        let mut all = Vec::new();
        for &(c0, w0) in &others[0].1 {
            let m0 = card_mask(&combo_cards(c0));
            if w0 == 0.0 || m0 & hm != 0 {
                continue;
            }
            for &(c1, w1) in &others[1].1 {
                let m1 = card_mask(&combo_cards(c1));
                if w1 == 0.0 || m1 & (hm | m0) != 0 {
                    continue;
                }
                let mut hands = [0usize; 3];
                hands[seat] = h;
                hands[others[0].0] = c0;
                hands[others[1].0] = c1;
                all.push((hands, w0 * w1));
            }
        }
        all
    };
    match n.kind {
        Kind::Leaf => {
            assert!(river.is_none());
            let picks: Vec<bool> = (0..3)
                .map(|s| tree.choosers(node) & (1 << s) != 0)
                .collect();
            let pick_row = |s: usize, h: usize| {
                let mut row = [0.0; CONTINUATIONS];
                if picks[s] {
                    scrambled(MultiGame::<ExactHands>::pick_key(node, s, h), &mut row);
                } else {
                    row[0] = 1.0;
                }
                row
            };
            for (i, &(h, wh)) in mine.iter().enumerate() {
                if wh == 0.0 {
                    continue;
                }
                let mut by_choice = [0.0; CONTINUATIONS];
                for (hands, w) in deals_with(h) {
                    let table = *tables
                        .entry((node, hands))
                        .or_insert_with(|| leaf_table(game, bp, node, hands));
                    let rows: Vec<[f64; CONTINUATIONS]> =
                        (0..3).map(|s| pick_row(s, hands[s])).collect();
                    for (p, t) in table.iter().enumerate() {
                        let ch = [p % 4, (p / 4) % 4, p / 16];
                        let mut q = w;
                        for s in 0..3 {
                            if s != seat {
                                q *= rows[s][ch[s]];
                            }
                        }
                        by_choice[ch[seat]] += q * t[seat];
                    }
                }
                let own = pick_row(seat, h);
                out[i] = if !picks[seat] {
                    by_choice[0]
                } else if best {
                    by_choice.iter().copied().fold(f64::MIN, f64::max)
                } else {
                    (0..CONTINUATIONS).map(|ch| own[ch] * by_choice[ch]).sum()
                };
            }
        }
        Kind::Chance => {
            assert!(river.is_none());
            for r in (0..52u8).filter(|&x| !ranks[x as usize].is_empty()) {
                let mut next = reach.clone();
                for (_, live) in next.iter_mut() {
                    for (k, x) in live.iter_mut() {
                        if card_mask(&combo_cards(*k)) & (1 << r) != 0 {
                            *x = 0.0;
                        }
                    }
                }
                let v = brute(
                    game,
                    bp,
                    tree.chance_child(node),
                    seat,
                    &next,
                    best,
                    Some(&ranks[r as usize]),
                    ranks,
                    tables,
                );
                for (o, x) in out.iter_mut().zip(&v) {
                    *o += x / 42.0;
                }
            }
        }
        Kind::Terminal => {
            let zeros = vec![0u32; NUM_COMBOS];
            let rank = river.unwrap_or(&zeros);
            for (i, &(h, wh)) in mine.iter().enumerate() {
                if wh == 0.0 {
                    continue;
                }
                for (hands, w) in deals_with(h) {
                    let mut r = [0u32; MAX_PLAYERS];
                    for s in 0..3 {
                        r[s] = rank[hands[s]];
                    }
                    out[i] += w * tree.payoff(node, &r, seat);
                }
            }
        }
        Kind::Decision => {
            let actor = n.seat as usize;
            let m = tree.num_actions(node);
            let probs_of = |h: usize| {
                let mut p = vec![0.0; m];
                scrambled(MultiGame::<ExactHands>::key(node, 0, h as u32), &mut p);
                p
            };
            if actor == seat {
                let kids: Vec<Vec<f64>> = (0..m)
                    .map(|a| {
                        let child = tree.child(node, a);
                        brute(game, bp, child, seat, reach, best, river, ranks, tables)
                    })
                    .collect();
                for (i, &(h, _)) in mine.iter().enumerate() {
                    let probs = probs_of(h);
                    out[i] = if best {
                        kids.iter().map(|v| v[i]).fold(f64::MIN, f64::max)
                    } else {
                        (0..m).map(|a| probs[a] * kids[a][i]).sum()
                    };
                }
            } else {
                let them = reach.iter().position(|(s, _)| *s == actor).unwrap();
                for a in 0..m {
                    let mut next = reach.clone();
                    for (h, x) in next[them].1.iter_mut() {
                        *x *= probs_of(*h)[a];
                    }
                    let child = tree.child(node, a);
                    let v = brute(game, bp, child, seat, &next, best, river, ranks, tables);
                    for (o, x) in out.iter_mut().zip(&v) {
                        *o += x;
                    }
                }
            }
        }
    }
    out
}

/// Each river card's combo ranks on the whole board (empty for the board's own cards).
fn river_ranks(board: &[Card]) -> Vec<Vec<u32>> {
    (0..52u8)
        .map(|r| {
            if card_mask(board) & (1 << r) != 0 {
                return Vec::new();
            }
            let taken = card_mask(board) | (1 << r);
            (0..NUM_COMBOS)
                .map(|k| {
                    let [a, b] = combo_cards(k);
                    if taken & ((1 << a) | (1 << b)) != 0 {
                        return 0;
                    }
                    EvalRanker.rank7(&[a, b, board[0], board[1], board[2], board[3], r])
                })
                .collect()
        })
        .collect()
}

fn close(a: f64, b: f64) -> bool {
    (a - b).abs() < 1e-9 * (1.0 + b.abs())
}

#[test]
#[cfg_attr(
    debug_assertions,
    ignore = "slow in a debug build: cargo test --release"
)]
fn the_limited_walk_is_a_brute_force_s() {
    let bp = blueprint();
    let board = cards("Kh 8d 5c 2s");
    // Three hands a seat, one of them shared by every range (deals blocked by cards).
    let ranges: Vec<Vec<f64>> = (0..3)
        .map(|s| {
            let mut r = random_range(70 + s, 2, &board);
            r[combo_index(c("Ks"), c("8s"))] = 0.6;
            r
        })
        .collect();
    let game = limited_game(&board, &ranges, &bp);
    println!(
        "{} decision points, {} leaves",
        game.tree().decisions(),
        game.tree().leaves()
    );
    let rest = LeafRest::new(&game, bp.as_ref(), 1);
    let ours = exact_limited(&game, &Scrambled, &rest, 1);
    let reach = root_reach(&game);
    let ranks = river_ranks(&board);
    let mut tables = HashMap::new();
    // Every deal's weight.
    let mut z = 0.0;
    for &(h0, w0) in &reach[0].1 {
        for &(h1, w1) in &reach[1].1 {
            for &(h2, w2) in &reach[2].1 {
                let m = [h0, h1, h2].map(|h| card_mask(&combo_cards(h)));
                if m[0] & m[1] == 0 && m[0] & m[2] == 0 && m[1] & m[2] == 0 {
                    z += w0 * w1 * w2;
                }
            }
        }
    }
    for (i, &seat) in ours.seats.iter().enumerate() {
        let mine = reach.iter().find(|(s, _)| *s == seat).unwrap().1.clone();
        for (best, got) in [(false, ours.values[i]), (true, ours.best[i])] {
            let v = brute(&game, &bp, 0, seat, &reach, best, None, &ranks, &mut tables);
            let want: f64 = mine.iter().zip(&v).map(|(&(_, w), x)| w * x).sum::<f64>() / z;
            assert!(
                close(got, want),
                "seat {seat}, best {best}: {got} against {want}"
            );
        }
    }
    assert!(ours.nash_conv() > 0.0);
    // Constant-sum: the folded seat's chips are dead money in the pot.
    let sum: f64 = ours.values.iter().sum();
    assert!((sum - ours.pot).abs() < 1e-6, "{sum} {}", ours.pot);
    // The same to the bit on any number of threads.
    for threads in [2, 3, 8] {
        let rest = LeafRest::new(&game, bp.as_ref(), threads);
        assert_eq!(exact_limited(&game, &Scrambled, &rest, threads), ours);
    }
}

#[test]
#[cfg_attr(
    debug_assertions,
    ignore = "slow in a debug build: cargo test --release"
)]
fn the_limited_walk_is_the_mean_of_the_game_s_playouts() {
    // One hand a seat: the walk's values are then that deal's, which the game's own
    // playouts (the turn by the policy, the picks, the rollouts) estimate.
    let bp = blueprint();
    let board = cards("Kh 8d 5c 2s");
    let hands = [("Ks", "Qs"), ("8h", "8c"), ("Ad", "5d")];
    let ranges: Vec<Vec<f64>> = hands
        .iter()
        .map(|&(a, b)| {
            let mut r = vec![0.0; NUM_COMBOS];
            r[combo_index(c(a), c(b))] = 1.0;
            r
        })
        .collect();
    let game = limited_game(&board, &ranges, &bp);
    let rest = LeafRest::new(&game, bp.as_ref(), 4);
    let ours = exact_limited(&game, &Scrambled, &rest, 4);
    let playouts = 200_000;
    let mut rng = Rng::new(5);
    let mut scratch = Vec::new();
    let mut sum = [0.0; 3];
    let mut sq = [0.0; 3];
    for _ in 0..playouts {
        let mut s = game.root();
        loop {
            match game.node(&s) {
                Node::Terminal => break,
                Node::Chance => {
                    let a = game.sample_chance(&s, &mut rng, &mut scratch);
                    game.apply(&mut s, a);
                }
                Node::Player(_) => {
                    let mut actions = Vec::new();
                    game.legal_actions(&s, &mut actions);
                    let mut probs = vec![0.0; actions.len()];
                    scrambled(game.info_key(&s), &mut probs);
                    let a = actions[rng.sample(&probs)];
                    game.apply(&mut s, a);
                }
            }
        }
        for (p, &seat) in ours.seats.iter().enumerate() {
            let x = game.seat_utility(&s, seat);
            sum[p] += x;
            sq[p] += x * x;
        }
    }
    for (p, &seat) in ours.seats.iter().enumerate() {
        let mean = sum[p] / playouts as f64;
        let var = (sq[p] / playouts as f64 - mean * mean).max(0.0);
        let se = (var / playouts as f64).sqrt();
        println!(
            "seat {seat}: walk {:.2}, playouts {mean:.2} ± {se:.2}",
            ours.values[p]
        );
        assert!(
            (mean - ours.values[p]).abs() <= 4.0 * se,
            "seat {seat}: {mean} ± {se} against {}",
            ours.values[p]
        );
    }
}

#[test]
#[cfg_attr(
    debug_assertions,
    ignore = "slow in a debug build: cargo test --release"
)]
fn nash_conv_in_the_depth_limited_game_falls() {
    let bp = blueprint();
    let board = cards("Kh 8d 5c 2s");
    let start = three_on_the_turn();
    let mut ranges: Vec<Vec<f64>> = (0..3).map(|s| random_range(80 + s, 30, &board)).collect();
    ranges.push(Vec::new());
    let rollout: Arc<dyn Rollout> = Arc::new(StrategyRollout::new(bp.clone()));
    let spot = MultiSpot {
        start: &start,
        board: &board,
        ranges: (0..PLAYERS)
            .map(|s| (s < 3).then(|| &ranges[s][..]))
            .collect(),
        extras: &[],
        depth: AT_THE_RIVER,
        rollout: Some(rollout),
        frozen: &[],
    };
    let settings = MultiSettings {
        threads: 4,
        prune: 0.0,
        ..MultiSettings::default()
    };
    let mut solve = MultiSolve::new(&spot, &search_menus(), ExactHands, &settings).unwrap();
    let rest = LeafRest::new(solve.game(), bp.as_ref(), 4);
    let mut curve = Vec::new();
    for target in [16_000, 64_000, 256_000] {
        solve.run(target - solve.iterations());
        let r = exact_limited(solve.game(), &solve.average_policy(), &rest, 4);
        curve.push(r.nash_conv_share());
    }
    let shown: Vec<String> = curve.iter().map(|x| format!("{x:.2e}")).collect();
    println!(
        "NashConv in the depth-limited game / pot: {}",
        shown.join(", ")
    );
    for w in curve.windows(2) {
        assert!(w[1] < w[0], "NashConv rose: {curve:?}");
    }
}
