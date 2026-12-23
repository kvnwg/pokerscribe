//! L3's two measures on a solved spot (`docs/research/runs/l3/DESIGN.md`, 5.4):
//! `exploit::best_response_value_for`, a best response's value with another range for the
//! player, and `exploit::gift_table`, what each action at the player's decisions on the spot's
//! own street gives away against the solved strategy. On small exact games, a river spot and a
//! turn spot: the gifts equal a brute-force walk with payoffs from the rules; the gifts of a
//! player who follows the strategy average to zero at every node (the review's check, PR #239);
//! a hand at weight 0 changes nothing; and the best response for the game's own range is
//! `best_response_value`.

use eval::Card;
use subgame::exploit::{best_response_root_values_for, best_response_value, best_response_value_for, gift_table};
use subgame::{solve, Combo, Game, NodeId, NodeKind, SolveConfig, Spot, Strategy, IP, OOP};

fn fixed(iterations: u32) -> SolveConfig {
    SolveConfig {
        target_exploitability: 0.0,
        max_iterations: Some(iterations),
        time_ms: None,
        threads: 1,
        method: Default::default(),
        precision: Default::default(),
    }
}

fn combo(text: &str) -> Combo {
    Combo::parse(text).unwrap()
}

fn river_spot(ranges: [&[(&str, f64)]; 2]) -> Spot {
    spot("river", &["Ks", "7d", "2c", "4h", "9s"], ranges)
}

fn turn_spot(ranges: [&[(&str, f64)]; 2]) -> Spot {
    spot("turn", &["Ks", "7d", "2c", "4h"], ranges)
}

fn spot(street: &str, board: &[&str], ranges: [&[(&str, f64)]; 2]) -> Spot {
    let range = |r: &[(&str, f64)]| -> serde_json::Value {
        r.iter().map(|(c, w)| (c.to_string(), serde_json::json!(w))).collect::<serde_json::Map<_, _>>().into()
    };
    let sizes = serde_json::json!({
        "oop": {"bets": [0.75], "raises": [1.0], "allin": true},
        "ip": {"bets": [0.5], "raises": [1.0], "allin": false}});
    let mut v = serde_json::json!({
        "format": "pokerscribe-spot", "version": 1, "id": "gifts", "street": street,
        "board": board, "pot": 100, "stacks": [250, 250], "max_raises": 1,
        "sizes": sizes,
        "ranges": {"oop": range(ranges[OOP]), "ip": range(ranges[IP])}
    });
    if street == "turn" {
        v["river_sizes"] = serde_json::json!({
            "oop": {"bets": [0.5], "raises": [], "allin": false},
            "ip": {"bets": [], "raises": [], "allin": false}});
    }
    Spot::from_json(&v.to_string()).unwrap()
}

const OOP_RANGE: &[(&str, f64)] = &[
    ("KhQh", 1.0),
    ("7h7c", 0.6),
    ("AsJs", 0.8),
    ("6h5h", 1.0),
    ("QdJd", 0.4),
    ("9h8h", 0.7),
];
const IP_RANGE: &[(&str, f64)] = &[
    ("KdJc", 1.0),
    ("AhAd", 0.5),
    ("9d9c", 0.3),
    ("Ts8s", 1.0),
    ("7c6c", 0.8),
    ("QhJh", 0.6),
    ("Jd2d", 0.5),
];

/// The value for `hand` of `player` from node `id` on, both players following `sigma`, with
/// `reach` the other player's reach per combo: payoffs from the rules (a fold, a showdown
/// ranked by `eval::eval`, every river card of a turn spot dealt at weight 1/44), summed over
/// the other player's combos that share no card with the hand. `h` is the hand's index in the
/// player's combos.
#[allow(clippy::too_many_arguments)]
fn follow_value(
    game: &Game,
    sigma: &Strategy,
    player: usize,
    h: usize,
    id: NodeId,
    reach: &[f64],
    river: Option<Card>,
) -> f64 {
    let hand = game.combos[player][h];
    let opp = 1 - player;
    let node = &game.tree.nodes[id];
    let pot = game.spot.pot;
    let theirs = &game.combos[opp];
    let meets = |o: &Combo| !o.contains(hand.hi) && !o.contains(hand.lo) && river.is_none_or(|c| !o.contains(c));
    match &node.kind {
        NodeKind::Fold { folder } => {
            let payoff = if *folder == player { -node.put[player] } else { pot + node.put[*folder] };
            theirs.iter().zip(reach).filter(|(o, _)| meets(o)).map(|(_, r)| r * payoff).sum()
        }
        NodeKind::Showdown => {
            let board: Vec<Card> = game.spot.board.iter().copied().chain(river).collect();
            let rank = |c: &Combo| eval::eval(&board.iter().copied().chain([c.hi, c.lo]).collect::<Vec<_>>());
            let mine = rank(&hand);
            theirs
                .iter()
                .zip(reach)
                .filter(|(o, _)| meets(o))
                .map(|(o, r)| {
                    r * match mine.cmp(&rank(o)) {
                        std::cmp::Ordering::Greater => pot + node.put[opp],
                        std::cmp::Ordering::Less => -node.put[player],
                        std::cmp::Ordering::Equal => 0.5 * pot,
                    }
                })
                .sum()
        }
        NodeKind::Chance { cards, children } => {
            let mut v = 0.0;
            for (&card, &child) in cards.iter().zip(children) {
                if hand.contains(card) {
                    continue;
                }
                let r: Vec<f64> =
                    theirs.iter().zip(reach).map(|(o, r)| if o.contains(card) { 0.0 } else { r / 44.0 }).collect();
                v += follow_value(game, sigma, player, h, child, &r, Some(card));
            }
            v
        }
        NodeKind::Decision { player: p, actions, children } => {
            let k = actions.len();
            let probs = &sigma.probs[id];
            if *p == player {
                (0..k).map(|a| probs[h * k + a] * follow_value(game, sigma, player, h, children[a], reach, river)).sum()
            } else {
                (0..k)
                    .map(|a| {
                        let r: Vec<f64> = reach.iter().enumerate().map(|(o, r)| r * probs[o * k + a]).collect();
                        follow_value(game, sigma, player, h, children[a], &r, river)
                    })
                    .sum()
            }
        }
    }
}

/// The gift table by brute force: walk the spot's own street, carrying both players' reaches;
/// at each decision of `player`, every hand's value of each action played out by
/// [`follow_value`] and u(I, a) of `gift_table`'s documentation (before its mean is taken off).
fn brute_gifts(game: &Game, sigma: &Strategy, player: usize, floor: f64) -> Vec<Option<Vec<f64>>> {
    let mut out = vec![None; game.tree.nodes.len()];
    let own = game.weights[player].clone();
    let opp = game.weights[1 - player].clone();
    walk(game, sigma, player, floor, 0, &own, &opp, &mut out);
    out
}

#[allow(clippy::too_many_arguments)]
fn walk(
    game: &Game,
    sigma: &Strategy,
    player: usize,
    floor: f64,
    id: NodeId,
    own: &[f64],
    opp: &[f64],
    out: &mut [Option<Vec<f64>>],
) {
    let NodeKind::Decision { player: p, actions, children } = &game.tree.nodes[id].kind else {
        return;
    };
    let k = actions.len();
    let probs = &sigma.probs[id];
    if *p != player {
        for a in 0..k {
            let r: Vec<f64> = opp.iter().enumerate().map(|(o, r)| r * probs[o * k + a]).collect();
            walk(game, sigma, player, floor, children[a], own, &r, out);
        }
        return;
    }
    let n = game.n(player);
    let values: Vec<Vec<f64>> = (0..n)
        .map(|h| (0..k).map(|a| follow_value(game, sigma, player, h, children[a], opp, None)).collect())
        .collect();
    let mass: Vec<f64> = (0..n)
        .map(|h| {
            let hand = game.combos[player][h];
            game.combos[1 - player]
                .iter()
                .zip(opp)
                .filter(|(o, _)| !o.contains(hand.hi) && !o.contains(hand.lo))
                .map(|(_, r)| r)
                .sum()
        })
        .collect();
    let table = (0..k)
        .map(|a| {
            let (mut num, mut den) = (0.0, 0.0);
            for h in 0..n {
                let v: f64 = (0..k).map(|b| probs[h * k + b] * values[h][b]).sum();
                let w = own[h] * ((1.0 - floor) * probs[h * k + a] + floor / k as f64);
                num += w * (v - values[h][a]);
                den += w * mass[h];
            }
            if den > 0.0 {
                num / den
            } else {
                0.0
            }
        })
        .collect();
    out[id] = Some(table);
    for a in 0..k {
        let r: Vec<f64> = own.iter().enumerate().map(|(h, r)| r * probs[h * k + a]).collect();
        walk(game, sigma, player, floor, children[a], &r, opp, out);
    }
}

fn close(a: f64, b: f64, tol: f64) -> bool {
    (a - b).abs() <= tol * (1.0 + a.abs().max(b.abs()))
}

/// Each player's decision nodes on the spot's own street (before any card is dealt).
fn first_street(game: &Game, player: usize) -> Vec<NodeId> {
    fn go(game: &Game, id: NodeId, player: usize, out: &mut Vec<NodeId>) {
        if let NodeKind::Decision { player: p, children, .. } = &game.tree.nodes[id].kind {
            if *p == player {
                out.push(id);
            }
            for &c in children {
                go(game, c, player, out);
            }
        }
    }
    let mut out = Vec::new();
    go(game, 0, player, &mut out);
    out
}

/// The action's probability at node `id` over pairs of hands reaching it (the player's reach
/// times the other player's compatible reach), as `gift_table`'s documentation weighs it.
fn pair_probs(game: &Game, sigma: &Strategy, player: usize, id: NodeId) -> Vec<f64> {
    // Reaches at `id`: walk down from the root along the unique path.
    fn path(game: &Game, id: NodeId, target: NodeId, trail: &mut Vec<(NodeId, usize)>) -> bool {
        if id == target {
            return true;
        }
        if let NodeKind::Decision { children, .. } = &game.tree.nodes[id].kind {
            for (a, &c) in children.iter().enumerate() {
                trail.push((id, a));
                if path(game, c, target, trail) {
                    return true;
                }
                trail.pop();
            }
        }
        false
    }
    let mut trail = Vec::new();
    assert!(path(game, 0, id, &mut trail));
    let mut reach = [game.weights[0].clone(), game.weights[1].clone()];
    for (node, a) in trail {
        let p = game.tree.nodes[node].player().unwrap();
        let k = game.tree.nodes[node].actions().len();
        for (h, r) in reach[p].iter_mut().enumerate() {
            *r *= sigma.probs[node][h * k + a];
        }
    }
    let k = game.tree.nodes[id].actions().len();
    let mut probs = vec![0.0; k];
    let mut total = 0.0;
    for (h, hand) in game.combos[player].iter().enumerate() {
        let m: f64 = game.combos[1 - player]
            .iter()
            .zip(&reach[1 - player])
            .filter(|(o, _)| !o.contains(hand.hi) && !o.contains(hand.lo))
            .map(|(_, r)| r)
            .sum();
        for (a, p) in probs.iter_mut().enumerate() {
            *p += reach[player][h] * sigma.probs[id][h * k + a] * m;
        }
        total += reach[player][h] * m;
    }
    probs.iter().map(|p| p / total).collect()
}

fn check(make: fn([&[(&str, f64)]; 2]) -> Spot, iterations: u32) {
    let spot = make([OOP_RANGE, IP_RANGE]);
    let game = Game::new(spot.clone()).unwrap();
    let solved = solve(&game, &fixed(iterations));
    for player in [OOP, IP] {
        let nodes = first_street(&game, player);
        assert!(nodes.len() >= 2, "player {player}: {} nodes", nodes.len());
        for floor in [0.0, 0.02, 0.3] {
            let table = gift_table(&game, &solved.strategy, player, floor);
            let mut brute = brute_gifts(&game, &solved.strategy, player, floor);
            let mut credited: f64 = 0.0;
            for &id in &nodes {
                let probs = pair_probs(&game, &solved.strategy, player, id);
                let row = brute[id].as_mut().unwrap();
                let mean: f64 = row.iter().zip(&probs).map(|(g, p)| g * p).sum();
                row.iter_mut().for_each(|g| *g -= mean);
                credited = credited.max(mean);
            }
            // What the floor alone would credit a player who follows the strategy.
            assert!(if floor == 0.0 { credited < 1e-9 } else { credited > 1e-6 }, "{floor}: {credited}");
            assert_eq!(table.len(), game.tree.nodes.len());
            let mut nonzero = 0;
            for (id, (t, b)) in table.iter().zip(&brute).enumerate() {
                match (t, b) {
                    (None, None) => {}
                    (Some(t), Some(b)) => {
                        assert!(nodes.contains(&id));
                        for (x, y) in t.iter().zip(b) {
                            assert!(close(*x, *y, 1e-9), "player {player} node {id} floor {floor}: {x} {y}");
                            if x.abs() > 1e-6 {
                                nonzero += 1;
                            }
                        }
                    }
                    _ => panic!("player {player} node {id}: {t:?} {b:?}"),
                }
            }
            assert_eq!(table.iter().filter(|t| t.is_some()).count(), nodes.len());
            assert!(nonzero > 0, "player {player} floor {floor}: every gift is 0");
            // A player who follows the strategy gives nothing on average, at every floor.
            for &id in &nodes {
                let gifts = table[id].as_ref().unwrap();
                let probs = pair_probs(&game, &solved.strategy, player, id);
                let mean: f64 = gifts.iter().zip(&probs).map(|(g, p)| g * p).sum();
                let scale: f64 = gifts.iter().map(|g| g.abs()).fold(1.0, f64::max);
                assert!(mean.abs() <= 1e-9 * scale, "player {player} node {id} floor {floor}: mean gift {mean}");
            }
        }
        // A hand at weight 0 changes no gift: the same strategy, row for row, in a game that
        // also has the hand (any row for it).
        let mut with = spot.clone();
        with.ranges[player].push((combo("5d3d"), 0.0));
        let game0 = Game::new(with).unwrap();
        assert_eq!(game0.n(player), game.n(player) + 1);
        let probs = (0..game0.tree.nodes.len())
            .map(|id| {
                let Some(p) = game0.tree.nodes[id].player() else {
                    return Vec::new();
                };
                let k = game0.tree.nodes[id].actions().len();
                game0.combos[p]
                    .iter()
                    .flat_map(|c| match game.combos[p].iter().position(|d| d == c) {
                        Some(i) => solved.strategy.probs[id][i * k..(i + 1) * k].to_vec(),
                        None => (0..k).map(|a| if a == 0 { 1.0 } else { 0.0 }).collect(),
                    })
                    .collect()
            })
            .collect();
        let sigma0 = Strategy { probs };
        for floor in [0.0, 0.02] {
            let t = gift_table(&game, &solved.strategy, player, floor);
            let t0 = gift_table(&game0, &sigma0, player, floor);
            for (id, (a, b)) in t.iter().zip(&t0).enumerate() {
                match (a, b) {
                    (Some(a), Some(b)) => {
                        for (x, y) in a.iter().zip(b) {
                            assert!(close(*x, *y, 1e-12), "player {player} node {id}: {x} {y}");
                        }
                    }
                    (None, None) => {}
                    _ => panic!("the tables' shapes differ"),
                }
            }
        }
    }
}

#[test]
fn river_gifts_match_brute_force_and_average_to_zero() {
    check(river_spot, 40);
}

#[test]
fn turn_gifts_match_brute_force_and_average_to_zero() {
    check(turn_spot, 20);
}

#[test]
fn a_best_response_for_the_games_own_range_is_best_response_value() {
    for make in [river_spot as fn([&[(&str, f64)]; 2]) -> Spot, turn_spot] {
        let spot = make([OOP_RANGE, IP_RANGE]);
        let game = Game::new(spot.clone()).unwrap();
        let solved = solve(&game, &fixed(20));
        for player in [OOP, IP] {
            for parallel in [false, true] {
                let own = best_response_value(&game, &solved.strategy, player, parallel);
                let replaced =
                    best_response_value_for(&game, &solved.strategy, player, spot.ranges[player].clone(), parallel)
                        .unwrap();
                assert!(close(own, replaced, 1e-12), "{own} {replaced}");
            }
            // Another range: the per-hand values of `best_response_root_values_for`, weighed
            // by the new range and divided by its deals.
            let range: Vec<(Combo, f64)> =
                spot.ranges[player].iter().map(|&(c, w)| (c, w * 0.5)).chain([(combo("5d3d"), 1.0)]).collect();
            let value = best_response_value_for(&game, &solved.strategy, player, range.clone(), false).unwrap();
            let mut other = spot.clone();
            other.ranges[player] = range.clone();
            let other = Game::new(other).unwrap();
            let roots = best_response_root_values_for(&game, &solved.strategy, player, range, false).unwrap();
            let sum: f64 = roots.iter().zip(&other.weights[player]).map(|(v, w)| v * w).sum();
            assert!(close(value, sum / other.total, 1e-12), "{value} {}", sum / other.total);
        }
    }
}
