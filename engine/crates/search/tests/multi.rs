//! The multiway solver (Phase 8b, S3b): the tree is the real betting, the deal is the
//! ranges' joint distribution, a solve is the same on any number of threads, the exact walk
//! agrees with `subgame`'s on two players and with a brute force on three, and solves
//! converge (the checks Q1 and Q2 at small sizes).

use std::collections::HashMap;

use abstract_game::{Menus, Size};
use cfr::{Game, Node, Rng};
use lbr::{card_mask, combo_cards, combo_index, NUM_COMBOS};
use nlhe::{parse_card, Action, Card, Config, HandRanker, State, Street, MAX_PLAYERS};
use search::cards::{eval_card, mix, subgame_combo};
use search::multi::game::round_start;
use search::multi::{
    exact, DepthRule, ExactHands, Kind, MultiGame, MultiSettings, MultiSolve, MultiSpot, MultiTree,
};
use search::street::{to_subgame, Extra, Kind as StreetKind, StreetTree};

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

/// Three seats of 100 big blinds (button 0): everyone calls before the flop.
fn three_way(street: Street) -> State {
    let config = Config::new(&[10_000, 10_000, 10_000], 50, 100, 0, 0).unwrap();
    let checks = match street {
        Street::Flop => 0,
        Street::Turn => 3,
        _ => 6,
    };
    let mut actions = vec![Action::Call, Action::Call, Action::Check];
    actions.extend(std::iter::repeat_n(Action::Check, checks));
    let s = round_start(&config, &actions);
    assert_eq!(s.street(), street);
    s
}

/// Two seats of `stack` chips, a raise to `open` before the flop and a call, then checks
/// to the river.
fn heads_up_river(stack: u32, open: u32) -> State {
    let config = Config::new(&[stack, stack], 50, 100, 0, 0).unwrap();
    let mut actions = vec![Action::RaiseTo(open), Action::Call];
    actions.extend(std::iter::repeat_n(Action::Check, 4));
    let s = round_start(&config, &actions);
    assert_eq!(s.street(), Street::River);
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

/// A made-up strategy, the same for the same node, combo and action.
fn scrambled(node: u32, combo: usize, out: &mut [f64]) {
    let mut total = 0.0;
    for (a, o) in out.iter_mut().enumerate() {
        let z = mix(((node as u64) << 32) ^ ((combo as u64) << 8) ^ a as u64 ^ 0xabcdef);
        *o = 0.05 + (z >> 11) as f64 / (1u64 << 53) as f64;
        total += *o;
    }
    for o in out.iter_mut() {
        *o /= total;
    }
}

fn exact_game(
    start: &State,
    board: &[Card],
    ranges: &[Option<&[f64]>],
    menus: &Menus,
) -> MultiGame<ExactHands> {
    let tree = MultiTree::build(start, menus, &[], DepthRule::END);
    MultiGame::new(tree, board, ranges, 0.0, ExactHands).unwrap()
}

#[test]
fn the_tree_is_the_real_betting() {
    let start = three_way(Street::River);
    let extra = Extra {
        path: vec![Action::Check],
        action: Action::RaiseTo(130),
    };
    let menus = small_menus();
    let tree = MultiTree::build(&start, &menus, std::slice::from_ref(&extra), DepthRule::END);
    assert_eq!(tree.holders(), 0b111);
    assert_eq!(tree.deciders(), 0b111);
    assert_eq!(tree.node(0).kind, Kind::Decision);
    assert_eq!(tree.node(0).seat as usize, start.current_player().unwrap());
    let ranker = nlhe::EvalRanker;
    let mut decisions = 0;
    let mut extras_seen = 0;
    for id in 0..tree.len() as u32 {
        let n = tree.node(id);
        let state = tree.state(id);
        match n.kind {
            Kind::Decision => {
                decisions += 1;
                assert_eq!(state.current_player(), Some(n.seat as usize));
                let actions: Vec<Action> = tree.actions(id).collect();
                let mut offered = Vec::new();
                menus.actions(state, &mut offered);
                for (i, &a) in actions.iter().enumerate() {
                    assert!(state.legal_actions().allows(a), "{a:?}");
                    let mut next = state.clone();
                    next.apply(a).unwrap();
                    assert_eq!(tree.state(tree.child(id, i)), &next);
                    assert!(tree.child(id, i) > id);
                    if !offered.contains(&a) {
                        extras_seen += 1;
                        assert_eq!(a, Action::RaiseTo(130));
                        assert_eq!(tree.walk(&[Action::Check]), Ok(id));
                    }
                }
                assert!(actions.windows(2).all(|w| w[0] != w[1]));
            }
            Kind::Chance | Kind::Leaf => panic!("no card comes on the river, and no leaf"),
            Kind::Terminal => {
                // What the tree pays is what nlhe pays, from the root.
                let deal = state.deal();
                let mut ranks = [0u32; MAX_PLAYERS];
                for (s, r) in ranks.iter_mut().enumerate().take(3) {
                    let h = deal.hole[s];
                    let b = deal.board;
                    *r = ranker.rank7(&[h[0], h[1], b[0], b[1], b[2], b[3], b[4]]);
                }
                let paid = state.payouts(&ranker).unwrap();
                let ours = tree.payoffs(id, &ranks);
                let mut sum = 0.0;
                for s in 0..3 {
                    assert_eq!(ours[s], (paid[s] + start.committed()[s] as i64) as f64);
                    sum += ours[s];
                }
                assert_eq!(sum, start.pot() as f64);
            }
        }
    }
    assert_eq!(decisions, tree.decisions());
    assert_eq!(extras_seen, 1, "the extra only where it was made");
    assert!(tree.walk(&[Action::RaiseTo(30_000)]).is_err());
}

#[test]
fn an_all_in_before_the_river_deals_the_cards_still_to_come() {
    let start = three_way(Street::Flop);
    let tree = MultiTree::build(&start, &small_menus(), &[], DepthRule::END);
    // Every path to a showdown deals the turn and then the river, and every decision after
    // a chance node is on its street.
    let mut showdowns_through_two = 0;
    for id in 0..tree.len() as u32 {
        let n = tree.node(id);
        if n.kind == Kind::Chance {
            let child = tree.node(tree.chance_child(id));
            match n.street {
                Street::Turn => {
                    assert!(child.street == Street::Turn || child.kind != Kind::Decision);
                    if child.kind == Kind::Chance {
                        assert_eq!(child.street, Street::River);
                        let end = tree.node(tree.chance_child(tree.chance_child(id)));
                        assert_eq!(end.kind, Kind::Terminal);
                        showdowns_through_two += 1;
                    }
                }
                Street::River => {}
                s => panic!("a card on the {s:?}"),
            }
        }
        if n.kind == Kind::Terminal {
            let e = tree.ending(id);
            if e.contenders.count_ones() > 1 {
                // A showdown: the board is complete by then (checked through the walk below).
            }
        }
    }
    assert!(
        showdowns_through_two > 0,
        "an all in on the flop runs out two cards"
    );
    // A walk: chance nodes before every showdown leave five cards.
    fn walk(tree: &MultiTree, id: u32, known: usize) {
        let n = tree.node(id);
        match n.kind {
            Kind::Decision => {
                assert_eq!(n.street.board_len(), known);
                for i in 0..tree.num_actions(id) {
                    walk(tree, tree.child(id, i), known);
                }
            }
            Kind::Chance => walk(tree, tree.chance_child(id), known + 1),
            Kind::Leaf => panic!("no leaf to the end of the hand"),
            Kind::Terminal => {
                if tree.ending(id).contenders.count_ones() > 1 {
                    assert_eq!(known, 5);
                }
            }
        }
    }
    walk(&tree, 0, 3);
}

#[test]
fn the_deal_is_the_ranges_joint_distribution() {
    let start = three_way(Street::River);
    let board = cards("2c 7d 9h Js 4s");
    // Small ranges sharing cards, with uneven weights.
    let hands = [
        vec![("As Ks", 1.0), ("As Qs", 2.0), ("Kh Kd", 1.0)],
        vec![("As Ks", 1.0), ("Qh Qd", 1.0), ("Ks Qs", 3.0)],
        vec![
            ("Kh Qh", 1.0),
            ("Ad Ac", 2.0),
            ("As Qs", 1.0),
            ("Kd Qd", 0.5),
        ],
    ];
    let ranges: Vec<Vec<f64>> = hands
        .iter()
        .map(|list| {
            let mut w = vec![0.0; NUM_COMBOS];
            for (h, x) in list {
                let cs = cards(h);
                w[combo_index(cs[0], cs[1])] = *x;
            }
            w
        })
        .collect();
    let refs: Vec<Option<&[f64]>> = ranges.iter().map(|r| Some(&r[..])).collect();
    let game = exact_game(&start, &board, &refs, &small_menus());
    // The exact probabilities.
    let mut want: HashMap<[u16; 3], f64> = HashMap::new();
    let mut total = 0.0;
    for (h0, w0) in &hands[0] {
        for (h1, w1) in &hands[1] {
            for (h2, w2) in &hands[2] {
                let cs: Vec<Card> = [h0, h1, h2].iter().flat_map(|h| cards(h)).collect();
                if card_mask(&cs).count_ones() != 6 {
                    continue;
                }
                let key = [0, 2, 4].map(|k| combo_index(cs[k], cs[k + 1]) as u16);
                *want.entry(key).or_default() += w0 * w1 * w2;
                total += w0 * w1 * w2;
            }
        }
    }
    let draws = 200_000;
    let mut got: HashMap<[u16; 3], u32> = HashMap::new();
    let mut rng = Rng::new(5);
    let mut scratch = Vec::new();
    for _ in 0..draws {
        let root = game.root();
        assert_eq!(game.node(&root), Node::Chance);
        let a = game.sample_chance(&root, &mut rng, &mut scratch);
        let mut s = root;
        game.apply(&mut s, a);
        *got.entry([s.hands[0], s.hands[1], s.hands[2]]).or_default() += 1;
    }
    assert_eq!(got.len(), want.len(), "only deals without a shared card");
    for (k, &w) in &want {
        let p = w / total;
        let f = *got.get(k).unwrap_or(&0) as f64 / draws as f64;
        let sd = (p * (1.0 - p) / draws as f64).sqrt();
        assert!((f - p).abs() < 5.0 * sd, "{k:?}: {f} drawn, {p} wanted");
    }
}

#[test]
fn later_cards_come_from_the_rest_of_the_deck_and_key_the_information_sets() {
    let start = three_way(Street::Turn);
    let board = cards("2c 7d 9h Js");
    let ranges: Vec<Vec<f64>> = (0..3).map(|k| random_range(10 + k, 40, &board)).collect();
    let refs: Vec<Option<&[f64]>> = ranges.iter().map(|r| Some(&r[..])).collect();
    let game = exact_game(&start, &board, &refs, &small_menus());
    let mut rng = Rng::new(3);
    let mut scratch = Vec::new();
    let mut rivers = 0;
    for _ in 0..2_000 {
        let mut s = game.root();
        let a = game.sample_chance(&s, &mut rng, &mut scratch);
        game.apply(&mut s, a);
        loop {
            match game.node(&s) {
                Node::Terminal => break,
                Node::Chance => {
                    let card = game.sample_chance(&s, &mut rng, &mut scratch);
                    let mut used = card_mask(&s.board[..s.board_len as usize]);
                    for seat in 0..3 {
                        let [x, y] = combo_cards(s.hands[seat] as usize);
                        used |= (1 << x) | (1 << y);
                    }
                    assert_eq!(used & (1 << card), 0);
                    let mut outcomes = Vec::new();
                    game.chance_outcomes(&s, &mut outcomes);
                    assert_eq!(outcomes.len(), 52 - 4 - 6);
                    game.apply(&mut s, card);
                    assert_eq!(s.board[4], card as Card);
                    rivers += 1;
                }
                Node::Player(p) => {
                    let node = game.tree().node(s.node);
                    assert_eq!(game.players()[p], node.seat as usize);
                    let seat = node.seat as usize;
                    let key = game.info_key(&s);
                    if node.street == Street::Turn {
                        assert_eq!(
                            key,
                            MultiGame::<ExactHands>::key(s.node, 0, s.hands[seat] as u32)
                        );
                    } else {
                        let later = s.board[4] as u16 + 1;
                        assert_eq!(
                            key,
                            MultiGame::<ExactHands>::key(s.node, later, s.hands[seat] as u32)
                        );
                    }
                    let mut actions = Vec::new();
                    game.legal_actions(&s, &mut actions);
                    let i = rng.below(actions.len());
                    game.apply(&mut s, actions[i]);
                }
            }
        }
    }
    assert!(rivers > 0);
}

#[test]
fn a_solve_is_the_same_on_any_number_of_threads() {
    let start = three_way(Street::River);
    let board = cards("Kh 8d 5c Qs 2h");
    let ranges: Vec<Vec<f64>> = (0..3).map(|k| random_range(20 + k, 30, &board)).collect();
    let spot = MultiSpot {
        start: &start,
        board: &board,
        ranges: ranges.iter().map(|r| Some(&r[..])).collect(),
        extras: &[],
        depth: DepthRule::END,
        rollout: None,
        frozen: &[],
    };
    let iterations = if cfg!(debug_assertions) { 640 } else { 6_400 };
    let fingerprint = |threads| {
        let settings = MultiSettings {
            iterations,
            batch: 32,
            threads,
            seed: 9,
            ..MultiSettings::default()
        };
        let s = MultiSolve::solve(&spot, &small_menus(), ExactHands, &settings).unwrap();
        assert_eq!(s.iterations(), iterations);
        let table = s.solver().table();
        let mut out = Vec::new();
        for (&key, set) in table.keys().iter().zip(table.sets()) {
            let mut probs = vec![0.0; set.num_actions as usize];
            s.solver().average(key, &mut probs);
            out.push((key, probs.iter().map(|p| p.to_bits()).collect::<Vec<_>>()));
        }
        out
    };
    let one = fingerprint(1);
    assert!(!one.is_empty());
    assert!(fingerprint(2) == one);
    assert!(fingerprint(5) == one);
}

#[test]
fn the_exact_walk_is_subgame_s_on_two_players() {
    let start = heads_up_river(10_000, 300);
    let board = cards("Kh 8d 5c Qs 2h");
    let menus = small_menus();
    let ranges: Vec<Vec<f64>> = (0..2).map(|k| random_range(30 + k, 60, &board)).collect();
    let refs: Vec<Option<&[f64]>> = ranges.iter().map(|r| Some(&r[..])).collect();
    let game = exact_game(&start, &board, &refs, &menus);
    let ours = exact(&game, &scrambled);
    // The same tree in the subgame crate, the same strategy on it.
    let street = StreetTree::build(&start, &menus, &[]);
    let conv = to_subgame(&street, &[], &board);
    let seats = street.seats; // [out of position, in position]
    let spot_ranges = [0, 1].map(|p| {
        let r = game.ranges().iter().find(|r| r.seat == seats[p]).unwrap();
        r.combos
            .iter()
            .zip(&r.weights)
            .map(|(&c, &w)| (subgame_combo(c as usize), w))
            .collect::<Vec<_>>()
    });
    let spot = subgame::Spot {
        id: "multi".into(),
        street: subgame::Street::River,
        board: board.iter().map(|&x| eval_card(x)).collect(),
        pot: start.pot() as f64,
        stacks: [
            start.stacks()[seats[0]] as f64,
            start.stacks()[seats[1]] as f64,
        ],
        max_raises: 0,
        sizes: std::array::from_fn(|_| subgame::spot::BetSizes {
            bets: Vec::new(),
            raises: Vec::new(),
            allin: false,
        }),
        river_sizes: None,
        ranges: spot_ranges,
        expected: Vec::new(),
        sha256: String::new(),
    };
    let sub = subgame::Game::with_tree(spot, conv.tree).unwrap();
    let mut strategy = subgame::exploit::Strategy::uniform(&sub);
    // Both trees are built depth first in the same action order.
    let mut ours_ids = Vec::new();
    for id in 0..game.tree().len() as u32 {
        if game.tree().node(id).kind == Kind::Decision {
            ours_ids.push(id);
        }
    }
    let street_ids: Vec<usize> = (0..street.nodes.len())
        .filter(|&i| matches!(street.nodes[i].kind, StreetKind::Decision { .. }))
        .collect();
    assert_eq!(ours_ids.len(), street_ids.len());
    for (&m, &s) in ours_ids.iter().zip(&street_ids) {
        let StreetKind::Decision {
            player, actions, ..
        } = &street.nodes[s].kind
        else {
            unreachable!()
        };
        let ours_actions: Vec<Action> = game.tree().actions(m).collect();
        assert_eq!(&ours_actions, actions);
        assert_eq!(seats[*player], game.tree().node(m).seat as usize);
        let k = actions.len();
        let sub_id = conv.ids[s];
        for (i, combo) in sub.combos[*player].iter().enumerate() {
            let idx = combo_index(combo.hi.index(), combo.lo.index());
            scrambled(m, idx, &mut strategy.probs[sub_id][i * k..(i + 1) * k]);
        }
    }
    let theirs = subgame::exploitability(&sub, &strategy, false);
    for (p, &seat) in seats.iter().enumerate() {
        let i = ours.seats.iter().position(|&s| s == seat).unwrap();
        let close = |a: f64, b: f64| (a - b).abs() < 1e-9 * (1.0 + b.abs());
        assert!(
            close(ours.values[i], theirs.value[p]),
            "{ours:?} {theirs:?}"
        );
        assert!(
            close(ours.best[i], theirs.best_response[p]),
            "{ours:?} {theirs:?}"
        );
    }
    assert!((ours.nash_conv() - 2.0 * theirs.chips()).abs() < 1e-6);
}

/// Player `k`'s values at `node` by brute force: every pair (or single) of the others'
/// hands, ranked and paid one by one.
fn brute(
    game: &MultiGame<ExactHands>,
    node: u32,
    seat: usize,
    reach: &HashMap<usize, Vec<f64>>,
    best: bool,
    ranks: &[u32],
) -> Vec<f64> {
    let tree = game.tree();
    let n = tree.node(node);
    let mine: Vec<u16> = game
        .ranges()
        .iter()
        .find(|r| r.seat == seat)
        .unwrap()
        .combos
        .clone();
    let mut out = vec![0.0; NUM_COMBOS];
    match n.kind {
        Kind::Chance | Kind::Leaf => unreachable!(),
        Kind::Terminal => {
            let others: Vec<usize> = reach.keys().copied().filter(|&s| s != seat).collect();
            for &h in &mine {
                let hm = card_mask(&combo_cards(h as usize));
                let mut v = 0.0;
                let mut each = |hs: &[(usize, usize)], w: f64| {
                    let mut r = [0u32; MAX_PLAYERS];
                    r[seat] = ranks[h as usize];
                    for &(s, c) in hs {
                        r[s] = ranks[c];
                    }
                    v += w * tree.payoff(node, &r, seat);
                };
                let o0 = others[0];
                for c0 in 0..NUM_COMBOS {
                    let w0 = reach[&o0][c0];
                    let m0 = card_mask(&combo_cards(c0));
                    if w0 == 0.0 || m0 & hm != 0 {
                        continue;
                    }
                    if others.len() == 1 {
                        each(&[(o0, c0)], w0);
                        continue;
                    }
                    let o1 = others[1];
                    for (c1, &w1) in reach[&o1].iter().enumerate() {
                        let m1 = card_mask(&combo_cards(c1));
                        if w1 == 0.0 || m1 & (hm | m0) != 0 {
                            continue;
                        }
                        each(&[(o0, c0), (o1, c1)], w0 * w1);
                    }
                }
                out[h as usize] = v;
            }
        }
        Kind::Decision => {
            let actor = n.seat as usize;
            let m = tree.num_actions(node);
            if actor == seat {
                let kids: Vec<Vec<f64>> = (0..m)
                    .map(|a| brute(game, tree.child(node, a), seat, reach, best, ranks))
                    .collect();
                for &h in &mine {
                    let h = h as usize;
                    let mut probs = vec![0.0; m];
                    scrambled(node, h, &mut probs);
                    out[h] = if best {
                        kids.iter().map(|v| v[h]).fold(f64::MIN, f64::max)
                    } else {
                        (0..m).map(|a| probs[a] * kids[a][h]).sum()
                    };
                }
            } else {
                for a in 0..m {
                    let mut next = reach.clone();
                    let r = next.get_mut(&actor).unwrap();
                    for (h, x) in r.iter_mut().enumerate() {
                        if *x != 0.0 {
                            let mut probs = vec![0.0; m];
                            scrambled(node, h, &mut probs);
                            *x *= probs[a];
                        }
                    }
                    let v = brute(game, tree.child(node, a), seat, &next, best, ranks);
                    for (o, x) in out.iter_mut().zip(&v) {
                        *o += x;
                    }
                }
            }
        }
    }
    out
}

#[test]
fn the_exact_walk_is_the_brute_force_on_three_players() {
    let start = three_way(Street::River);
    // A board with many ties (a pair, straights) and ranges sharing cards.
    let board = cards("Ts Jd Qh 9c 9d");
    let ranges: Vec<Vec<f64>> = (0..3).map(|k| random_range(40 + k, 14, &board)).collect();
    let mut ranges = ranges;
    // Some hands in two ranges, and hands that tie.
    for r in ranges.iter_mut() {
        r[combo_index(c("Ks"), c("8s"))] = 1.0;
        r[combo_index(c("Kh"), c("8h"))] = 0.7;
        r[combo_index(c("As"), c("Ah"))] = 0.4;
    }
    let refs: Vec<Option<&[f64]>> = ranges.iter().map(|r| Some(&r[..])).collect();
    let game = exact_game(&start, &board, &refs, &small_menus());
    let ours = exact(&game, &scrambled);
    let ranker = nlhe::EvalRanker;
    let ranks: Vec<u32> = (0..NUM_COMBOS)
        .map(|k| {
            let [a, b] = combo_cards(k);
            if card_mask(&board) & ((1 << a) | (1 << b)) != 0 {
                return 0;
            }
            ranker.rank7(&[a, b, board[0], board[1], board[2], board[3], board[4]])
        })
        .collect();
    let reach: HashMap<usize, Vec<f64>> = game
        .ranges()
        .iter()
        .map(|r| {
            let mut v = vec![0.0; NUM_COMBOS];
            for (&k, &w) in r.combos.iter().zip(&r.weights) {
                v[k as usize] = w;
            }
            (r.seat, v)
        })
        .collect();
    let mut total = None;
    for (i, &seat) in ours.seats.iter().enumerate() {
        let w = &reach[&seat];
        let ones_total: f64 = {
            // Every deal's weight, by brute force over the live hands.
            let live: Vec<Vec<usize>> = (0..3)
                .map(|s| (0..NUM_COMBOS).filter(|&k| reach[&s][k] > 0.0).collect())
                .collect();
            let mut t = 0.0;
            for &a in &live[0] {
                for &b in &live[1] {
                    for &d in &live[2] {
                        let ms = [a, b, d].map(|k| card_mask(&combo_cards(k)));
                        if ms[0] & ms[1] == 0 && ms[0] & ms[2] == 0 && ms[1] & ms[2] == 0 {
                            t += reach[&0][a] * reach[&1][b] * reach[&2][d];
                        }
                    }
                }
            }
            t
        };
        if total.is_none() {
            total = Some(ones_total);
        }
        for (best, got) in [(false, ours.values[i]), (true, ours.best[i])] {
            let v = brute(&game, 0, seat, &reach, best, &ranks);
            let want: f64 = (0..NUM_COMBOS).map(|h| w[h] * v[h]).sum::<f64>() / ones_total;
            assert!(
                (got - want).abs() < 1e-9 * (1.0 + want.abs()),
                "seat {seat}, best {best}: {got} against {want}"
            );
        }
    }
    // The values add up to the pot (constant-sum: nobody all in at the root).
    let sum: f64 = ours.values.iter().sum();
    assert!((sum - ours.pot).abs() < 1e-6, "{sum} {}", ours.pot);
    assert!(ours.nash_conv() > 0.0);
}

#[test]
#[cfg_attr(
    debug_assertions,
    ignore = "slow in a debug build: cargo test --release"
)]
fn two_players_agree_with_subgame() {
    // Q1 at a small size: a two-player river, the same tree in both solvers.
    let start = heads_up_river(10_000, 300);
    let board = cards("Kh 8d 5c Qs 2h");
    let menus = small_menus();
    let ranges: Vec<Vec<f64>> = (0..2).map(|k| random_range(50 + k, 80, &board)).collect();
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
    let mut solve = MultiSolve::new(&spot, &menus, ExactHands, &settings).unwrap();
    let pot = start.pot() as f64;
    let mut curve = Vec::new();
    for target in [64_000, 256_000, 1_024_000] {
        solve.run(target - solve.iterations());
        let r = exact(solve.game(), &solve.average_policy());
        curve.push((r.nash_conv_share(), r));
    }
    let shown: Vec<String> = curve.iter().map(|(x, _)| format!("{x:.2e}")).collect();
    println!("2 players: NashConv / pot {}", shown.join(", "));
    for w in curve.windows(2) {
        assert!(w[1].0 < w[0].0, "NashConv rose");
    }
    // The subgame crate's equilibrium value, to a hundredth of a percent of the pot.
    let street = StreetTree::build(&start, &menus, &[]);
    let conv = to_subgame(&street, &[], &board);
    let seats = street.seats;
    let spot = subgame::Spot {
        id: "multi".into(),
        street: subgame::Street::River,
        board: board.iter().map(|&x| eval_card(x)).collect(),
        pot,
        stacks: [
            start.stacks()[seats[0]] as f64,
            start.stacks()[seats[1]] as f64,
        ],
        max_raises: 0,
        sizes: std::array::from_fn(|_| subgame::spot::BetSizes {
            bets: Vec::new(),
            raises: Vec::new(),
            allin: false,
        }),
        river_sizes: None,
        ranges: [0, 1].map(|p| {
            (0..NUM_COMBOS)
                .filter(|&k| ranges[seats[p]][k] > 0.0)
                .map(|k| (subgame_combo(k), ranges[seats[p]][k]))
                .collect()
        }),
        expected: Vec::new(),
        sha256: String::new(),
    };
    let sub = subgame::Game::with_tree(spot, conv.tree).unwrap();
    let sol = subgame::solve(
        &sub,
        &subgame::SolveConfig {
            target_exploitability: 0.0001,
            max_iterations: Some(20_000),
            time_ms: None,
            threads: 1,
            method: subgame::Method::DCFR,
            precision: subgame::Precision::F64,
        },
    );
    let value = subgame::exploitability(&sub, &sol.strategy, false).value[0];
    let last = &curve.last().unwrap().1;
    let i = last.seats.iter().position(|&s| s == seats[0]).unwrap();
    let gap = (last.values[i] - value).abs() / pot;
    println!(
        "out of position: {:.3} against subgame's {value:.3} ({gap:.2e} of the pot)",
        last.values[i]
    );
    assert!(gap < 0.01, "{gap}");
    // Q1's bar: exploitability (half the NashConv of two players) under 1% of the pot.
    assert!(curve.last().unwrap().0 / 2.0 < 0.01, "{curve:?}");
}

#[test]
#[cfg_attr(
    debug_assertions,
    ignore = "slow in a debug build: cargo test --release"
)]
fn three_player_nash_conv_falls_on_a_river() {
    // Q2 at a small size: a three-way river.
    let start = three_way(Street::River);
    let board = cards("Kh 8d 5c Qs 2h");
    let ranges: Vec<Vec<f64>> = (0..3).map(|k| random_range(60 + k, 50, &board)).collect();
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
    assert!(*curve.last().unwrap() < 0.05, "{curve:?}");
}

#[test]
#[cfg_attr(
    debug_assertions,
    ignore = "slow in a debug build: cargo test --release"
)]
fn a_lone_decider_s_average_strategy_is_its_answer() {
    // Three-way on the river: the small blind bets all in, the big blind calls, the button
    // decides alone. External sampling accumulates a player's average strategy while another
    // player traverses; here nobody else does, and before the fix the average stayed uniform:
    // half calls with every hand (the spot bank's three-way test met it, 0.2 of the pot lost).
    let config = Config::new(&[10_000, 10_000, 10_000], 50, 100, 0, 0).unwrap();
    let mut actions = vec![Action::Call, Action::Call, Action::Check];
    actions.extend(std::iter::repeat_n(Action::Check, 6));
    actions.extend([Action::RaiseTo(9_900), Action::Call]);
    let start = round_start(&config, &actions);
    assert_eq!(
        (start.street(), start.current_player()),
        (Street::River, Some(0))
    );
    let board = cards("Kh 8d 5c Qs 2h");
    let ranges: Vec<Vec<f64>> = [(5, 120), (6, 140), (7, 150)]
        .iter()
        .map(|&(seed, n)| random_range(seed, n, &board))
        .collect();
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
        threads: 2,
        prune: 0.0,
        ..MultiSettings::default()
    };
    let mut solve = MultiSolve::new(&spot, &small_menus(), ExactHands, &settings).unwrap();
    assert_eq!(solve.game().players(), &[0], "the button decides alone");
    solve.run(1 << 20);
    let share = exact(solve.game(), &solve.average_policy()).nash_conv_share();
    let current = |node: u32, combo: usize, out: &mut [f64]| solve.current(node, combo, out);
    let current_share = exact(solve.game(), &current).nash_conv_share();
    // The hands' play: each near one action.
    let (mut weight, mut settled) = (0.0, 0.0);
    let mut probs = [0.0; 2];
    for (combo, &w) in ranges[0].iter().enumerate().filter(|(_, &w)| w > 0.0) {
        solve.average(0, combo, &mut probs);
        weight += w;
        if probs[0].max(probs[1]) > 0.95 {
            settled += w;
        }
    }
    println!(
        "a lone decider: NashConv {share:.2e} of the pot (the current strategy {current_share:.2e}), \
         {:.1}% of the hands' weight over 95% on one action",
        100.0 * settled / weight
    );
    assert!(share < 0.001, "NashConv {share} of the pot");
    assert!(
        current_share < 0.001,
        "the current strategy's NashConv {current_share}"
    );
    assert!(settled > 0.9 * weight, "{settled} of {weight}");
}
