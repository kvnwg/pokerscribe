//! The best-response values of combos left out of a solve
//! (`exploit::best_response_root_values_for`), the labels Phase 9's data job gives the
//! combos a turn solve's ranges don't reach (`docs/research/runs/phase9/README.md`,
//! section 2, amendment of 30 Nov 2026). A zero-reach hand's strategy in a solve is
//! arbitrary, so its value there isn't unique; its value at an equilibrium is its best
//! response's against the other player's strategy. On small exact games, a river spot and
//! a turn spot, for every hand left out: the label equals that best response worked out
//! here by brute force, every pure strategy of the hand played out against the other
//! player's solved strategy with payoffs from the rules; and it is at least the hand's
//! value under the solve's own strategy for it, when the hand is in the solve at weight 0.

use std::collections::HashMap;

use eval::Card;
use subgame::exploit::{best_response_root_values, best_response_root_values_for, root_values};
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

/// A river spot with a bet, a raise and all in for both players: every player's pure
/// strategies are few enough to list.
fn river_spot(ranges: [&[(&str, f64)]; 2]) -> Spot {
    spot("river", &["Ks", "7d", "2c", "4h", "9s"], ranges)
}

/// A turn spot: a bet and a raise on the turn, the river checked down, so each hand has as
/// many pure strategies as on one street, and every river card is played out.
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
        "format": "pokerscribe-spot", "version": 1, "id": "best-response", "street": street,
        "board": board, "pot": 100, "stacks": [250, 250], "max_raises": 1,
        "sizes": sizes,
        "ranges": {"oop": range(ranges[OOP]), "ip": range(ranges[IP])}
    });
    if street == "turn" {
        v["river_sizes"] = serde_json::json!({
            "oop": {"bets": [], "raises": [], "allin": false},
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
/// Hands neither range has: strong, middling, weak, and some sharing cards with the other
/// range (card removal).
const LEFT_OUT: &[&str] = &["KcKh", "AcKc", "9c8c", "5d3d", "QcTc", "AdJh", "Th6d", "Jc9h"];

/// The value of `hand` (of `player`) playing the pure strategy `pure` (an action at each of
/// its decision nodes) against the other player's `sigma`, from node `id` on, with `reach`
/// the other player's reach per combo: the payoffs from the rules (a fold, a showdown
/// ranked by `eval::eval`, every river card dealt on a turn spot with weight 1/44), summed
/// over the other player's combos that share no card with the hand.
fn pure_value(
    game: &Game,
    sigma: &Strategy,
    player: usize,
    hand: Combo,
    pure: &HashMap<NodeId, usize>,
    id: NodeId,
    reach: &[f64],
    river: Option<Card>,
) -> f64 {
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
            assert_eq!(cards.len(), 48, "every card left in the deck");
            let mut v = 0.0;
            for (&card, &child) in cards.iter().zip(children) {
                if hand.contains(card) {
                    continue; // this hand is never dealt with that river
                }
                let r: Vec<f64> = theirs
                    .iter()
                    .zip(reach)
                    .map(|(o, r)| if o.contains(card) { 0.0 } else { r / 44.0 })
                    .collect();
                v += pure_value(game, sigma, player, hand, pure, child, &r, Some(card));
            }
            v
        }
        NodeKind::Decision { player: p, actions, children } => {
            if *p == player {
                pure_value(game, sigma, player, hand, pure, children[pure[&id]], reach, river)
            } else {
                let k = actions.len();
                let probs = &sigma.probs[id];
                (0..k)
                    .map(|a| {
                        let r: Vec<f64> = reach.iter().enumerate().map(|(o, r)| r * probs[o * k + a]).collect();
                        pure_value(game, sigma, player, hand, pure, children[a], &r, river)
                    })
                    .sum()
            }
        }
    }
}

/// The best of the hand's pure strategies against `sigma`, every one of them played out.
fn brute_force(game: &Game, sigma: &Strategy, player: usize, hand: Combo) -> (f64, usize) {
    let nodes: Vec<(NodeId, usize)> = game
        .tree
        .nodes
        .iter()
        .enumerate()
        .filter(|(_, n)| n.player() == Some(player))
        .map(|(id, n)| (id, n.actions().len()))
        .collect();
    let count: usize = nodes.iter().map(|&(_, k)| k).product();
    assert!(count <= 20_000, "{count} pure strategies");
    let reach = game.weights[1 - player].clone();
    let mut best = f64::NEG_INFINITY;
    for i in 0..count {
        let mut rest = i;
        let pure: HashMap<NodeId, usize> = nodes
            .iter()
            .map(|&(id, k)| {
                let a = rest % k;
                rest /= k;
                (id, a)
            })
            .collect();
        best = best.max(pure_value(game, sigma, player, hand, &pure, 0, &reach, None));
    }
    (best, count)
}

fn close(a: f64, b: f64) -> bool {
    (a - b).abs() <= 1e-9 * (1.0 + a.abs().max(b.abs()))
}

/// For each player: the hands left out of `spot`'s solve get the brute-force best
/// response against the solve's other player; in a solve that has them at weight 0, the
/// label is the same and at least the hand's value under the solve's own strategy.
fn check(make: fn([&[(&str, f64)]; 2]) -> Spot, iterations: u32) {
    for player in [OOP, IP] {
        let ranges = [OOP_RANGE, IP_RANGE];
        let spot = make(ranges);
        let left: Vec<Combo> = LEFT_OUT
            .iter()
            .map(|t| combo(t))
            .filter(|c| !spot.board.iter().any(|&b| c.contains(b)))
            .collect();
        assert_eq!(left.len(), LEFT_OUT.len());
        // The data job's way: solve without the hands, then ask for them.
        let game = Game::new(spot.clone()).unwrap();
        let solved = solve(&game, &fixed(iterations));
        let n = game.n(player);
        let range: Vec<(Combo, f64)> = spot.ranges[player]
            .iter()
            .copied()
            .chain(left.iter().map(|&c| (c, 0.0)))
            .collect();
        let labels =
            best_response_root_values_for(&game, &solved.strategy, player, range.clone(), false).unwrap();
        assert_eq!(labels.len(), n + left.len());
        // In parallel over the river cards, the same.
        let parallel = best_response_root_values_for(&game, &solved.strategy, player, range.clone(), true).unwrap();
        for (a, b) in labels.iter().zip(&parallel) {
            assert!(close(*a, *b), "{a} {b}");
        }
        // The same hands in the solve at weight 0: the solve gives them a strategy.
        let mut with = spot.clone();
        with.ranges[player] = range;
        let game0 = Game::new(with).unwrap();
        let solved0 = solve(&game0, &fixed(iterations));
        let own = root_values(&game0, &solved0.strategy, player, false);
        let best0 = best_response_root_values(&game0, &solved0.strategy, player, false);
        let mut beaten = 0;
        for (i, &hand) in left.iter().enumerate() {
            let label = labels[n + i];
            let (bf, count) = brute_force(&game0, &solved.strategy, player, hand);
            assert!(count >= 4, "{count}");
            assert!(close(label, bf), "player {player} {}: label {label}, brute force {bf}", hand.text());
            // Against the solve that had the hand at weight 0: its own brute force, and at
            // least what the solve's strategy for the hand wins.
            let (bf0, _) = brute_force(&game0, &solved0.strategy, player, hand);
            let label0 = best0[n + i];
            assert!(close(label0, bf0), "player {player} {}: {label0} {bf0}", hand.text());
            let mine = own[n + i];
            assert!(label0 >= mine - 1e-9 * (1.0 + mine.abs()), "player {player} {}: {label0} < {mine}", hand.text());
            if label0 > mine + 1e-6 * (1.0 + mine.abs()) {
                beaten += 1;
            }
            // A hand at weight 0 changes nothing for the other player: the same label.
            assert!(close(label, label0), "player {player} {}: {label} {label0}", hand.text());
        }
        // Not every hand's strategy in the solve was already its best response.
        assert!(beaten > 0, "player {player}: every zero-weight hand played a best response");
        // The hands in the range get their own best responses too, at least their values.
        let v = root_values(&game, &solved.strategy, player, false);
        for h in 0..n {
            assert!(labels[h] >= v[h] - 1e-9 * (1.0 + v[h].abs()));
        }
    }
}

#[test]
fn a_left_out_river_hand_gets_its_brute_force_best_response() {
    check(river_spot, 40);
}

#[test]
fn a_left_out_turn_hand_gets_its_brute_force_best_response() {
    check(turn_spot, 20);
}

#[test]
fn a_frozen_decision_of_the_player_is_refused() {
    let spot = river_spot([OOP_RANGE, IP_RANGE]);
    let mut game = Game::new(spot.clone()).unwrap();
    let k = game.tree.nodes[0].actions().len();
    let n = game.n(OOP);
    game.freeze(0, vec![1.0 / k as f64; n * k]);
    let solved = solve(&game, &fixed(5));
    let range: Vec<(Combo, f64)> = spot.ranges[OOP].iter().copied().chain([(combo("KcKh"), 0.0)]).collect();
    assert!(best_response_root_values_for(&game, &solved.strategy, OOP, range.clone(), false).is_err());
    // The other player's frozen decisions are part of the game: fine.
    assert!(best_response_root_values_for(&game, &solved.strategy, IP, spot.ranges[IP].clone(), false).is_ok());
}
