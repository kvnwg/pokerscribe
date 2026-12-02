//! The exact walk from the turn (Phase 8b, the check Q2 on turns): its values are the game's
//! own, deal by deal through `cfr::Game`; its best responses are a brute force's; it is the
//! same on any number of threads; and a three-way turn solve's NashConv falls.

use abstract_game::{Menus, Size};
use cfr::{Game, InfoKey, Node, Rng};
use lbr::{card_mask, combo_cards, combo_index, NUM_COMBOS};
use nlhe::{parse_card, Action, Card, Config, HandRanker, State, Street, MAX_PLAYERS};
use search::cards::mix;
use search::multi::game::round_start;
use search::multi::{
    exact, exact_on, DepthRule, ExactHands, Kind, MultiGame, MultiPolicy, MultiSettings,
    MultiSolve, MultiSpot, MultiTree,
};

fn c(s: &str) -> Card {
    parse_card(s).unwrap()
}

fn cards(s: &str) -> Vec<Card> {
    s.split_whitespace().map(c).collect()
}

/// Bets of half and the whole pot, raises all in only, on every street after the flop.
fn small_menus() -> Menus {
    use Size::*;
    let later = vec![vec![Pot(0.5), Pot(1.0)], vec![AllIn], vec![]];
    Menus {
        streets: [
            vec![vec![Times(2.5)], vec![Times(3.0)], vec![]],
            later.clone(),
            later.clone(),
            later,
        ],
        limp: true,
    }
}

/// `players` seats of `stack` chips (button 0): everyone calls before the flop, checks to
/// the turn.
fn to_the_turn(players: usize, stack: u32) -> State {
    let config = Config::new(&vec![stack; players], 50, 100, 0, 0).unwrap();
    let mut actions = vec![Action::Call; players - 1];
    actions.push(Action::Check);
    actions.extend(std::iter::repeat_n(Action::Check, players));
    let s = round_start(&config, &actions);
    assert_eq!(s.street(), Street::Turn);
    s
}

/// Weights for `n` random combos the board leaves (seeded), the rest 0.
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
        let z = mix(key.wrapping_mul(0x9e37_79b9_7f4a_7c15) ^ a as u64 ^ 0xabcdef);
        *o = 0.05 + (z >> 11) as f64 / (1u64 << 53) as f64;
        total += *o;
    }
    for o in out.iter_mut() {
        *o /= total;
    }
}

/// [`scrambled`] by the game's information keys, in every round.
struct Scrambled;

impl MultiPolicy for Scrambled {
    fn probs(&self, node: u32, combo: usize, out: &mut [f64]) {
        scrambled(MultiGame::<ExactHands>::key(node, 0, combo as u32), out)
    }

    fn later_probs(&self, node: u32, later: u16, hand: u32, out: &mut [f64]) {
        scrambled(MultiGame::<ExactHands>::key(node, later, hand), out)
    }
}

/// A game from `start` on `board` with `n` random combos a player (plus combos in every
/// range, some sharing cards), played to the end of the hand.
fn turn_game(start: &State, board: &[Card], n: usize, seed: u64) -> MultiGame<ExactHands> {
    let players = start.num_players();
    let mut ranges: Vec<Vec<f64>> = (0..players as u64)
        .map(|k| random_range(seed + k, n, board))
        .collect();
    for r in ranges.iter_mut() {
        r[combo_index(c("Ks"), c("8s"))] = 1.0;
        r[combo_index(c("Kh"), c("Th"))] = 0.7;
        r[combo_index(c("As"), c("Ah"))] = 0.4;
    }
    let refs: Vec<Option<&[f64]>> = ranges.iter().map(|r| Some(&r[..])).collect();
    let tree = MultiTree::build(start, &small_menus(), &[], DepthRule::END);
    assert!((0..tree.len() as u32).any(|i| tree.node(i).kind == Kind::Chance));
    MultiGame::new(tree, board, &refs, 0.0, ExactHands).unwrap()
}

/// Each holder's seat and live combos with their reach (zero for a combo the river took).
type Reach = Vec<(usize, Vec<(usize, f64)>)>;

/// Each holder's root reach.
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

/// Every deal of the holders' hands sharing no card, with its weight.
fn deals(game: &MultiGame<ExactHands>) -> Vec<(Vec<usize>, f64)> {
    let mut out = vec![(Vec::new(), 1.0, 0u64)];
    for (_, live) in root_reach(game) {
        let mut next = Vec::new();
        for (hands, w, used) in &out {
            for &(k, x) in &live {
                let m = card_mask(&combo_cards(k));
                if x > 0.0 && m & used == 0 {
                    let mut h = hands.clone();
                    h.push(k);
                    next.push((h, w * x, used | m));
                }
            }
        }
        out = next;
    }
    out.into_iter().map(|(h, w, _)| (h, w)).collect()
}

/// `seat`'s expected payoff from `s` under [`scrambled`], through the game's own chance
/// outcomes, information keys and payoffs.
fn expect(
    game: &MultiGame<ExactHands>,
    s: &<MultiGame<ExactHands> as Game>::State,
    seat: usize,
) -> f64 {
    match game.node(s) {
        Node::Terminal => game.seat_utility(s, seat),
        Node::Chance => {
            let mut outcomes = Vec::new();
            game.chance_outcomes(s, &mut outcomes);
            outcomes
                .iter()
                .map(|&(a, p)| {
                    let mut t = *s;
                    game.apply(&mut t, a);
                    p * expect(game, &t, seat)
                })
                .sum()
        }
        Node::Player(_) => {
            let mut actions = Vec::new();
            game.legal_actions(s, &mut actions);
            let mut probs = vec![0.0; actions.len()];
            scrambled(game.info_key(s), &mut probs);
            actions
                .iter()
                .zip(&probs)
                .map(|(&a, &p)| {
                    let mut t = *s;
                    game.apply(&mut t, a);
                    p * expect(game, &t, seat)
                })
                .sum()
        }
    }
}

/// Each river card's combo ranks on the whole board (empty for the board's own cards).
fn river_ranks(board: &[Card]) -> Vec<Vec<u32>> {
    let ranker = nlhe::EvalRanker;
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
                    ranker.rank7(&[a, b, board[0], board[1], board[2], board[3], r])
                })
                .collect()
        })
        .collect()
}

/// Holder `seat`'s values at `node` by brute force, in the order of its combos in `reach`:
/// every pair (or single) of the others' hands, ranked and paid one by one, every river
/// card dealt one by one. `river` is the river's packed card and its ranks (`None` on the
/// turn), `ranks` every river's.
fn brute(
    game: &MultiGame<ExactHands>,
    node: u32,
    seat: usize,
    reach: &Reach,
    best: bool,
    river: Option<(u16, &[u32])>,
    ranks: &[Vec<u32>],
) -> Vec<f64> {
    let tree = game.tree();
    let n = tree.node(node);
    let me = reach.iter().position(|(s, _)| *s == seat).unwrap();
    let mine = &reach[me].1;
    let mut out = vec![0.0; mine.len()];
    match n.kind {
        Kind::Leaf => unreachable!(),
        Kind::Chance => {
            assert!(river.is_none());
            let left = (48 - 2 * reach.len()) as f64;
            for r in (0..52u8).filter(|&x| !ranks[x as usize].is_empty()) {
                // The hands holding the river card are on no deal with it.
                let mut next = reach.clone();
                for (_, live) in next.iter_mut() {
                    for (k, x) in live.iter_mut() {
                        if card_mask(&combo_cards(*k)) & (1 << r) != 0 {
                            *x = 0.0;
                        }
                    }
                }
                let below = Some((r as u16 + 1, &ranks[r as usize][..]));
                let v = brute(
                    game,
                    tree.chance_child(node),
                    seat,
                    &next,
                    best,
                    below,
                    ranks,
                );
                for (o, x) in out.iter_mut().zip(&v) {
                    *o += x / left;
                }
            }
        }
        Kind::Terminal => {
            let zeros = [0u32; NUM_COMBOS];
            let rank = river.map_or(&zeros[..], |(_, r)| r);
            let others: Vec<&(usize, Vec<(usize, f64)>)> =
                reach.iter().filter(|(s, _)| *s != seat).collect();
            for (i, &(h, wh)) in mine.iter().enumerate() {
                if wh == 0.0 {
                    continue;
                }
                let hm = card_mask(&combo_cards(h));
                let mut v = 0.0;
                let mut each = |hs: &[(usize, usize)], w: f64| {
                    let mut r = [0u32; MAX_PLAYERS];
                    r[seat] = rank[h];
                    for &(s, c) in hs {
                        r[s] = rank[c];
                    }
                    v += w * tree.payoff(node, &r, seat);
                };
                let (o0, live0) = others[0];
                for &(c0, w0) in live0 {
                    let m0 = card_mask(&combo_cards(c0));
                    if w0 == 0.0 || m0 & hm != 0 {
                        continue;
                    }
                    if others.len() == 1 {
                        each(&[(*o0, c0)], w0);
                        continue;
                    }
                    let (o1, live1) = others[1];
                    for &(c1, w1) in live1 {
                        let m1 = card_mask(&combo_cards(c1));
                        if w1 == 0.0 || m1 & (hm | m0) != 0 {
                            continue;
                        }
                        each(&[(*o0, c0), (*o1, c1)], w0 * w1);
                    }
                }
                out[i] = v;
            }
        }
        Kind::Decision => {
            let actor = n.seat as usize;
            let m = tree.num_actions(node);
            let probs_of = |h: usize| {
                let later = river.map_or(0, |(later, _)| later);
                let mut p = vec![0.0; m];
                scrambled(MultiGame::<ExactHands>::key(node, later, h as u32), &mut p);
                p
            };
            if actor == seat {
                let kids: Vec<Vec<f64>> = (0..m)
                    .map(|a| brute(game, tree.child(node, a), seat, reach, best, river, ranks))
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
                    let v = brute(game, tree.child(node, a), seat, &next, best, river, ranks);
                    for (o, x) in out.iter_mut().zip(&v) {
                        *o += x;
                    }
                }
            }
        }
    }
    out
}

fn close(a: f64, b: f64) -> bool {
    (a - b).abs() < 1e-9 * (1.0 + b.abs())
}

#[test]
fn from_the_turn_the_exact_walk_is_the_game_deal_by_deal() {
    // Two and three players; short stacks, so that some lines go all in on the turn and
    // run the river out.
    for (players, stack, board) in [
        (3, 10_000, "Ts Jd Qh 9c"),
        (2, 1_200, "Kh 8d 5c Qs"),
        (3, 1_500, "9s 9d 4h 2c"),
    ] {
        let start = to_the_turn(players, stack);
        let board = cards(board);
        let game = turn_game(&start, &board, 6, 20 + players as u64);
        let ours = exact(&game, &Scrambled);
        let all = deals(&game);
        let z: f64 = all.iter().map(|(_, w)| w).sum();
        for (i, &seat) in ours.seats.iter().enumerate() {
            let mut want = 0.0;
            for (hands, w) in &all {
                let mut s = game.root();
                for (r, &h) in game.ranges().iter().zip(hands) {
                    s.hands[r.seat] = h as u16;
                }
                s.dealt = true;
                want += w * expect(&game, &s, seat);
            }
            want /= z;
            assert!(
                close(ours.values[i], want),
                "{players} players, seat {seat}: {} against {want}",
                ours.values[i]
            );
        }
        // Constant-sum: nobody all in at the root.
        let sum: f64 = ours.values.iter().sum();
        assert!((sum - ours.pot).abs() < 1e-6, "{sum} {}", ours.pot);
    }
}

#[test]
fn from_the_turn_the_best_responses_are_the_brute_force_s() {
    for (players, stack, board) in [(3, 10_000, "Ts Jd Qh 9c"), (2, 1_200, "Kh 8d 5c Qs")] {
        let start = to_the_turn(players, stack);
        let board = cards(board);
        let game = turn_game(&start, &board, 5, 40 + players as u64);
        let ours = exact_on(&game, &Scrambled, 1);
        let reach = root_reach(&game);
        let ranks = river_ranks(&board);
        let z: f64 = deals(&game).iter().map(|(_, w)| w).sum();
        for (i, &seat) in ours.seats.iter().enumerate() {
            let mine = &reach.iter().find(|(s, _)| *s == seat).unwrap().1;
            for (best, got) in [(false, ours.values[i]), (true, ours.best[i])] {
                let v = brute(&game, 0, seat, &reach, best, None, &ranks);
                let want: f64 = mine.iter().zip(&v).map(|(&(_, w), x)| w * x).sum::<f64>() / z;
                assert!(
                    close(got, want),
                    "{players} players, seat {seat}, best {best}: {got} against {want}"
                );
            }
        }
        assert!(ours.nash_conv() > 0.0);
        // The same to the bit on any number of threads.
        for threads in [2, 3, 8] {
            assert_eq!(exact_on(&game, &Scrambled, threads), ours);
        }
    }
}

#[test]
#[cfg_attr(
    debug_assertions,
    ignore = "slow in a debug build: cargo test --release"
)]
fn three_player_nash_conv_falls_on_a_turn() {
    // Q2 at a small size: a three-way turn of 20 big blinds, the river by exact hands. Each
    // river card has information sets of its own, so this falls far slower than a river
    // solve's NashConv (at 1M iterations about 41% of the pot here; 1.8% on a river of the
    // same menus and stacks of 100 big blinds).
    let start = to_the_turn(3, 2_000);
    let board = cards("Kh 8d 5c Qs");
    let ranges: Vec<Vec<f64>> = (0..3).map(|k| random_range(60 + k, 30, &board)).collect();
    let spot = MultiSpot {
        start: &start,
        board: &board,
        ranges: ranges.iter().map(|r| Some(&r[..])).collect(),
        extras: &[],
        depth: DepthRule::END,
        rollout: None,
        frozen: &[],
    };
    let settings = MultiSettings {
        threads: 4,
        prune: 0.0,
        ..MultiSettings::default()
    };
    let mut solve = MultiSolve::new(&spot, &small_menus(), ExactHands, &settings).unwrap();
    println!("3 players: {} decision points", solve.tree().decisions());
    let mut curve = Vec::new();
    for target in [64_000, 256_000, 1_024_000] {
        solve.run(target - solve.iterations());
        curve.push(exact(solve.game(), &solve.average_policy()).nash_conv_share());
    }
    let shown: Vec<String> = curve.iter().map(|x| format!("{x:.2e}")).collect();
    println!("3 players: NashConv / pot {}", shown.join(", "));
    for w in curve.windows(2) {
        assert!(w[1] < w[0], "NashConv rose: {curve:?}");
    }
    assert!(*curve.last().unwrap() < 0.5, "{curve:?}");
}
