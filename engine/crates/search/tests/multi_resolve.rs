//! The multiway solver's ladder and re-solving (Phase 8b, S3d): the ladder is the plan's, and
//! the engine counts the plan's subgames (flop, turn to the river's card, river) exactly as
//! the plan's counter does; the widest rung with at most 2,000 decision points is chosen; a
//! tree finds each decision by its path; a frozen decision plays its strategy for every hand
//! and nobody learns there; a frozen pure check is the subgame after it; an off-tree action
//! is added where it was made and the round solved again with the searcher's decision
//! frozen; and the ranges after a round follow the solve.

use abstract_game::Size;
use cfr::{Game, Node, Rng};
use lbr::{card_mask, combo_cards, NUM_COMBOS};
use nlhe::{parse_card, Action, Card, Config, State, Street};
use search::multi::game::round_start;
use search::multi::ladder::lists;
use search::multi::{
    choose, exact, extras_for, ladder, DepthRule, ExactHands, Frozen, Kind, MultiGame,
    MultiSettings, MultiSolve, MultiSpot, MultiTree, MAX_DECISIONS,
};

fn cards(s: &str) -> Vec<Card> {
    s.split_whitespace()
        .map(|c| parse_card(c).unwrap())
        .collect()
}

/// Six seats of 100 big blinds, the button in seat 0 (the small blind 1, the big blind 2,
/// then 3, 4 and 5 before the flop): `actions` from the deal.
fn six_max(actions: &[Action]) -> State {
    let config = Config::new(&[10_000; 6], 50, 100, 0, 0).unwrap();
    round_start(&config, actions)
}

/// The flop of `players` (3 to 6) at a six-max table: the first of them opens to 2.5 big
/// blinds, the others call, the small blind folds unless all six play (pots of 8, 10.5, 13
/// and 15 big blinds, 97.5 behind).
fn flop_of(players: usize) -> Vec<Action> {
    use Action::*;
    assert!((3..=6).contains(&players));
    // Preflop order: seats 3, 4 and 5, the button (0), the small blind (1), the big blind (2).
    // The players are the last `players - 1` of seats 3, 4, 5 and 0, and the big blind.
    let folds = 6 - players.min(5);
    let mut actions = vec![Fold; folds - 1];
    actions.push(RaiseTo(250));
    actions.extend(std::iter::repeat_n(Call, 4 - folds));
    actions.push(if players == 6 { Call } else { Fold });
    actions.push(Call);
    actions
}

/// `flop_of(players)`, then for each of `bets` a bet of that many chips called by everyone
/// (the turn after one, the river after two).
fn round_of(players: usize, bets: &[u32]) -> State {
    let mut actions = flop_of(players);
    for &bet in bets {
        actions.push(Action::RaiseTo(bet));
        actions.extend(std::iter::repeat_n(Action::Call, players - 1));
    }
    let s = six_max(&actions);
    assert_eq!(s.street() as usize, Street::Flop as usize + bets.len());
    assert_eq!(s.active_mask().count_ones() as usize, players);
    s
}

/// The turn and river rounds of the tests: a flop bet of 4 big blinds called, then a turn
/// bet of 7 (pots 20, 26.5 and 33 big blinds on the turn for 3 to 5 players, 41 to 81 on the
/// river).
const TURN: &[u32] = &[400];
const RIVER: &[u32] = &[400, 700];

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

fn ranges_for(start: &State, board: &[Card], seed: u64, n: usize) -> Vec<Option<Vec<f64>>> {
    (0..start.num_players())
        .map(|seat| (!start.is_folded(seat)).then(|| random_range(seed + seat as u64, n, board)))
        .collect()
}

fn refs(r: &[Option<Vec<f64>>]) -> Vec<Option<&[f64]>> {
    r.iter().map(|w| w.as_deref()).collect()
}

#[test]
fn the_ladder_is_the_plans() {
    use Size::*;
    let names = |street| -> Vec<&str> { ladder(street).iter().map(|r| r.name).collect() };
    assert!(ladder(Street::Preflop).is_empty());
    assert_eq!(names(Street::Flop), ["F1"]);
    assert_eq!(names(Street::Turn), ["T1", "T2", "T3", "T4"]);
    assert_eq!(names(Street::River), ["R1", "R2", "R3"]);
    assert_eq!(
        lists("0.33,0.5,1,a/0.75,a"),
        vec![
            vec![Pot(0.33), Pot(0.5), Pot(1.0), AllIn],
            vec![Pot(0.75), AllIn],
            vec![AllIn]
        ]
    );
    assert_eq!(lists("a"), vec![vec![AllIn]]);
    let at = |street: Street, name: &str, on: Street| {
        ladder(street)
            .into_iter()
            .find(|r| r.name == name)
            .unwrap()
            .menus
            .streets[on as usize]
            .clone()
    };
    assert_eq!(
        at(Street::Flop, "F1", Street::Flop),
        lists("0.33,0.5,1,a/0.75,a")
    );
    assert_eq!(
        at(Street::Turn, "T1", Street::Turn),
        lists("0.33,0.66,1,a/0.75,a/a")
    );
    assert_eq!(
        at(Street::Turn, "T2", Street::Turn),
        lists("0.33,0.66,1,a/a")
    );
    assert_eq!(at(Street::Turn, "T3", Street::River), lists("0.75,a/a"));
    assert_eq!(at(Street::Turn, "T4", Street::River), lists("a"));
    assert_eq!(at(Street::River, "R2", Street::River), lists("0.66,1,a/a"));
    assert_eq!(at(Street::River, "R3", Street::River), lists("0.66,a/a"));
    // Every rung holds Mark 3's own multiway sizes (flop 0.5, turn and river 0.66) where
    // the round starts, so its bets stay on the tree; nothing is offered before the round.
    for (street, size) in [
        (Street::Flop, 0.5),
        (Street::Turn, 0.66),
        (Street::River, 0.66),
    ] {
        for r in ladder(street) {
            assert!(
                r.menus.streets[street as usize][0].contains(&Pot(size)),
                "{}",
                r.name
            );
            for earlier in 0..street as usize {
                assert!(r.menus.streets[earlier].is_empty(), "{}", r.name);
            }
        }
    }
}

#[test]
fn the_engine_counts_the_plans_subgames() {
    // `docs/research/runs/phase8b/subgame_sizes.txt`, counted by the plan's own script on
    // pots near these (it takes 97.5 big blinds behind on the flop, 91 on the turn and 84 on
    // the river; these have 97.5, 93.5 and 86.5).
    // The flop, F1, a leaf after the second raise: 39, 116, 305 and 750 decision points for
    // 3 to 6 players (pots 8, 10.5, 13 and 15 big blinds).
    let depth = DepthRule::for_round(Street::Flop, 3);
    let f1 = &ladder(Street::Flop)[0];
    for (players, want) in [(3, 39), (4, 116), (5, 305), (6, 750)] {
        let start = six_max(&flop_of(players));
        assert_eq!(
            start.pot(),
            250 * players as u32 + if players < 6 { 50 } else { 0 }
        );
        let tree = MultiTree::build(&start, &f1.menus, &[], depth);
        assert_eq!(tree.decisions(), want, "{players} players");
        let choice = choose(&start, &[], depth);
        assert_eq!(choice.rung.name, "F1");
        assert!(choice.fits);
    }
    // The turn to the river's card, each rung: (decisions, leaves) for 3 to 5 players (pots
    // 20, 26.5 and 33 big blinds; the plan's 20, 26 and 32).
    let turn_only = DepthRule {
        next_card: true,
        raises: None,
    };
    let want = [
        (3, [(300, 91), (102, 28), (42, 10), (42, 10)]),
        (4, [(1856, 377), (488, 85), (184, 29), (184, 29)]),
        (5, [(6880, 931), (2030, 226), (730, 76), (730, 76)]),
    ];
    for (players, counts) in want {
        let start = round_of(players, TURN);
        for (rung, (decisions, leaves)) in ladder(Street::Turn).iter().zip(counts) {
            let tree = MultiTree::build(&start, &rung.menus, &[], turn_only);
            assert_eq!(
                (tree.decisions(), tree.leaves()),
                (decisions, leaves),
                "{players} players, {}",
                rung.name
            );
        }
    }
    // The river, each rung, for 3 to 6 players (pots 41, 54.5, 68 and 81 big blinds; the
    // plan's 40, 52, 64 and 76).
    let want = [
        (3, [168, 72, 42]),
        (4, [688, 336, 184]),
        (5, [2030, 1380, 730]),
        (6, [7788, 5256, 2724]),
    ];
    for (players, counts) in want {
        let start = round_of(players, RIVER);
        for (rung, decisions) in ladder(Street::River).iter().zip(counts) {
            let tree = MultiTree::build(&start, &rung.menus, &[], DepthRule::END);
            assert_eq!(
                tree.decisions(),
                decisions,
                "{players} players, {}",
                rung.name
            );
        }
    }
}

#[test]
fn the_widest_rung_that_fits_is_chosen() {
    // Rounds near the plan's pots: the turn after a flop bet called by all, the river after
    // a turn bet too. The plan's own guesses for the turn were narrower (T2 for three
    // players, T4 for four): its count to the end gave every river a whole river tree, and
    // on the real tree the rivers after bets and raises have fewer players or chips.
    let spots = [
        (3, Street::Turn, "T1", true),
        (4, Street::Turn, "T3", true),
        (5, Street::Turn, "T3", true),
        (3, Street::River, "R1", true),
        (4, Street::River, "R1", true),
        (5, Street::River, "R2", true),
        (6, Street::River, "R3", false),
    ];
    for (players, street, want, fits) in spots {
        let start = round_of(players, if street == Street::Turn { TURN } else { RIVER });
        let depth = DepthRule::for_round(street, players);
        let choice = choose(&start, &[], depth);
        println!(
            "{players} on the {street:?} (pot {}): {} with {} decision points{}",
            start.pot(),
            choice.rung.name,
            choice.tree.decisions(),
            if choice.fits { "" } else { ", none fits" }
        );
        assert_eq!(choice.rung.name, want, "{players} on the {street:?}");
        assert_eq!(choice.fits, fits);
        let rungs = ladder(street);
        let at = rungs.iter().position(|r| r.name == want).unwrap();
        // Every wider rung is over the cap; the chosen one is under it unless it is the
        // narrowest and nothing fits.
        for wider in &rungs[..at] {
            assert!(
                MultiTree::build(&start, &wider.menus, &[], depth).decisions() > MAX_DECISIONS,
                "{players} on the {street:?}: {} fits",
                wider.name
            );
            assert!(
                MultiTree::build_capped(&start, &wider.menus, &[], depth, MAX_DECISIONS).is_none()
            );
        }
        assert_eq!(choice.fits, choice.tree.decisions() <= MAX_DECISIONS);
        assert!(choice.fits || at == rungs.len() - 1);
        // The capped build is the whole tree.
        let whole = MultiTree::build(&start, &choice.rung.menus, &[], depth);
        assert_eq!(whole.decisions(), choice.tree.decisions());
        assert_eq!(whole.len(), choice.tree.len());
        assert_eq!(whole.leaves(), choice.tree.leaves());
    }
}

#[test]
fn a_tree_finds_each_decision_by_its_path() {
    let start = round_of(3, TURN);
    let rung = &ladder(Street::Turn)[1];
    let tree = MultiTree::build(&start, &rung.menus, &[], DepthRule::END);
    let mut decisions = 0;
    for id in 0..tree.len() as u32 {
        if tree.node(id).kind == Kind::Decision {
            decisions += 1;
            let path = tree.path(id);
            assert_eq!(tree.node_at(&path), Some(id));
            if tree.node(id).street == Street::Turn {
                assert_eq!(tree.walk(&path), Ok(id));
            }
        }
    }
    assert_eq!(decisions, tree.decisions());
    assert_eq!(tree.node_at(&[Action::RaiseTo(1)]), None);
}

/// A three-way river (seats 5, 0 and 2; the big blind, seat 2, acts first), its board, and
/// ranges of `n` hands.
fn river_three(n: usize) -> (State, Vec<Card>, Vec<Option<Vec<f64>>>) {
    let start = round_of(3, RIVER);
    let board = cards("Kh 8d 5c 2s Jh");
    let ranges = ranges_for(&start, &board, 61, n);
    (start, board, ranges)
}

/// The first actor's decision at the root frozen to: bet the smallest size with even combos,
/// check with odd ones.
fn even_bets(tree: &MultiTree) -> Frozen {
    let actions: Vec<Action> = tree.actions(0).collect();
    let check = actions.iter().position(|&a| a == Action::Check).unwrap();
    let bet = actions
        .iter()
        .position(|a| matches!(a, Action::RaiseTo(_)))
        .unwrap();
    let m = actions.len();
    let mut probs = vec![0.0; NUM_COMBOS * m];
    for c in 0..NUM_COMBOS {
        probs[c * m + if c % 2 == 0 { bet } else { check }] = 1.0;
    }
    Frozen {
        path: vec![],
        actions,
        probs,
    }
}

#[test]
fn a_frozen_decision_plays_its_strategy_and_nobody_learns_there() {
    let (start, board, ranges) = river_three(40);
    let rung = &ladder(Street::River)[0];
    let tree = MultiTree::build(&start, &rung.menus, &[], DepthRule::END);
    let frozen = [even_bets(&tree)];
    let spot = MultiSpot {
        start: &start,
        board: &board,
        ranges: refs(&ranges),
        extras: &[],
        depth: DepthRule::END,
        rollout: None,
        frozen: &frozen,
    };
    let settings = MultiSettings {
        iterations: 6_400,
        threads: 2,
        ..MultiSettings::default()
    };
    let s = MultiSolve::solve(&spot, &rung.menus, ExactHands, &settings).unwrap();
    let game = s.game();
    // The root is a chance node now, its action drawn for the actor's own hand.
    assert!(game.frozen(0).is_some());
    let actor = game.tree().node(0).seat as usize;
    let bet = frozen[0]
        .actions
        .iter()
        .position(|a| matches!(a, Action::RaiseTo(_)))
        .unwrap();
    let mut rng = Rng::new(3);
    let mut scratch = Vec::new();
    for _ in 0..2_000 {
        let mut t = game.root();
        let deal = game.sample_chance(&t, &mut rng, &mut scratch);
        game.apply(&mut t, deal);
        assert_eq!(game.node(&t), Node::Chance);
        let a = game.sample_chance(&t, &mut rng, &mut scratch) as usize;
        let even = t.hands[actor].is_multiple_of(2);
        assert_eq!(a == bet, even, "combo {}", t.hands[actor]);
        let mut listed = Vec::new();
        game.chance_outcomes(&t, &mut listed);
        assert_eq!(listed, vec![(a as u32, 1.0)]);
    }
    // No information set at the root; the solve plays the frozen strategy there.
    let table = s.solver().table();
    assert!(!table.keys().is_empty());
    assert!(
        table.keys().iter().all(|&k| k >> 32 != 0),
        "nobody learns at the root"
    );
    let m = frozen[0].actions.len();
    let mut row = vec![0.0; m];
    for c in 0..NUM_COMBOS {
        s.strategy(0, c, &mut row);
        assert_eq!(row, frozen[0].probs[c * m..(c + 1) * m]);
    }
    assert_eq!(s.freeze(0), frozen[0]);
    // The same answer on any number of threads, frozen decision and all.
    let again = MultiSolve::solve(
        &spot,
        &rung.menus,
        ExactHands,
        &MultiSettings {
            threads: 3,
            ..settings
        },
    )
    .unwrap();
    for (j, &k) in table.keys().iter().enumerate() {
        let n = table.sets()[j].num_actions as usize;
        let (mut a, mut b) = (vec![0.0; n], vec![0.0; n]);
        s.solver().average(k, &mut a);
        again.solver().average(k, &mut b);
        assert_eq!(a, b);
    }

    // The ranges after the actor's check: its even combos are out, the odd ones kept.
    let check = frozen[0]
        .actions
        .iter()
        .position(|&a| a == Action::Check)
        .unwrap();
    let after = s
        .ranges_after(&refs(&ranges), &[frozen[0].actions[check]])
        .unwrap();
    let before = ranges[actor].as_ref().unwrap();
    let now = after[actor].as_ref().unwrap();
    for c in 0..NUM_COMBOS {
        let want = if c % 2 == 0 { 0.0 } else { before[c] };
        assert_eq!(now[c], want, "combo {c}");
    }
    for seat in 0..start.num_players() {
        if seat != actor {
            assert_eq!(after[seat], ranges[seat], "only the actor acted");
        }
    }

    // Its actions in any order: each probability goes to its own action.
    let mut reversed = frozen[0].clone();
    reversed.actions.reverse();
    for c in 0..NUM_COMBOS {
        reversed.probs[c * m..(c + 1) * m].reverse();
    }
    let reversed = [reversed];
    let other = MultiSolve::new(
        &MultiSpot {
            ranges: refs(&ranges),
            rollout: None,
            frozen: &reversed,
            ..spot
        },
        &rung.menus,
        ExactHands,
        &settings,
    )
    .unwrap();
    assert_eq!(other.game().frozen(0), game.frozen(0));

    // A frozen decision must be the tree's, give each action a probability for each hand,
    // be frozen once, and play only the decision's actions (an action the decision doesn't
    // have may be listed with probability 0).
    let bad_path = Frozen {
        path: vec![Action::RaiseTo(1)],
        ..frozen[0].clone()
    };
    let mut short = frozen[0].clone();
    short.probs.pop();
    let mut gone = frozen[0].clone();
    gone.actions[bet] = Action::RaiseTo(start.stacks()[actor] - 1);
    let mut unplayed = frozen[0].clone();
    unplayed
        .actions
        .push(Action::RaiseTo(start.stacks()[actor] - 1));
    unplayed.probs = (0..NUM_COMBOS)
        .flat_map(|c| {
            let mut row = frozen[0].probs[c * m..(c + 1) * m].to_vec();
            row.push(0.0);
            row
        })
        .collect();
    for (bad, ok) in [
        (vec![bad_path], false),
        (vec![short], false),
        (vec![gone], false),
        (vec![frozen[0].clone(), frozen[0].clone()], false),
        (vec![unplayed], true),
    ] {
        let spot = MultiSpot {
            ranges: refs(&ranges),
            rollout: None,
            frozen: &bad,
            ..spot
        };
        let made = MultiSolve::new(&spot, &rung.menus, ExactHands, &settings);
        assert_eq!(made.is_ok(), ok, "{:?}", bad[0].actions);
        if let Ok(made) = made {
            assert_eq!(made.game().frozen(0), game.frozen(0));
        }
    }
}

#[test]
fn a_range_with_no_weight_left_is_kept() {
    let (start, board, ranges) = river_three(30);
    let rung = &ladder(Street::River)[0];
    let tree = MultiTree::build(&start, &rung.menus, &[], DepthRule::END);
    // Frozen to check with every hand: after a bet, the actor's range would have no weight.
    let mut always_check = even_bets(&tree);
    let m = always_check.actions.len();
    let check = always_check
        .actions
        .iter()
        .position(|&a| a == Action::Check)
        .unwrap();
    for c in 0..NUM_COMBOS {
        for i in 0..m {
            always_check.probs[c * m + i] = if i == check { 1.0 } else { 0.0 };
        }
    }
    let frozen = [always_check.clone()];
    let spot = MultiSpot {
        start: &start,
        board: &board,
        ranges: refs(&ranges),
        extras: &[],
        depth: DepthRule::END,
        rollout: None,
        frozen: &frozen,
    };
    let settings = MultiSettings {
        iterations: 640,
        ..MultiSettings::default()
    };
    let s = MultiSolve::solve(&spot, &rung.menus, ExactHands, &settings).unwrap();
    let actor = s.tree().node(0).seat as usize;
    let bet = always_check
        .actions
        .iter()
        .find(|a| matches!(a, Action::RaiseTo(_)))
        .copied()
        .unwrap();
    let after = s.ranges_after(&refs(&ranges), &[bet]).unwrap();
    assert_eq!(after[actor], ranges[actor]);
    // An action not in the round's tree.
    assert_eq!(
        s.ranges_after(&refs(&ranges), &[Action::Check, Action::RaiseTo(1_234)]),
        Err(1)
    );
}

#[test]
#[cfg_attr(
    debug_assertions,
    ignore = "slow in a debug build: cargo test --release"
)]
fn a_frozen_check_is_the_subgame_after_it() {
    // Two players on the river. The first actor's check frozen for every hand is the same
    // game as the subgame that starts after the check, so both solve to the same values.
    let config = Config::new(&[10_000, 10_000], 50, 100, 0, 0).unwrap();
    let mut line = vec![Action::RaiseTo(300), Action::Call];
    line.extend(std::iter::repeat_n(Action::Check, 4));
    let start = round_start(&config, &line);
    assert_eq!(start.street(), Street::River);
    let board = cards("Kh 8d 5c 2s Jh");
    let ranges = ranges_for(&start, &board, 71, 60);
    let rung = &ladder(Street::River)[1];
    let tree = MultiTree::build(&start, &rung.menus, &[], DepthRule::END);
    let mut checks = even_bets(&tree);
    let m = checks.actions.len();
    let check = checks
        .actions
        .iter()
        .position(|&a| a == Action::Check)
        .unwrap();
    for c in 0..NUM_COMBOS {
        for i in 0..m {
            checks.probs[c * m + i] = if i == check { 1.0 } else { 0.0 };
        }
    }
    let frozen = [checks];
    let settings = MultiSettings {
        iterations: 1_024_000,
        threads: 4,
        ..MultiSettings::default()
    };
    let spot = MultiSpot {
        start: &start,
        board: &board,
        ranges: refs(&ranges),
        extras: &[],
        depth: DepthRule::END,
        rollout: None,
        frozen: &frozen,
    };
    let a = MultiSolve::solve(&spot, &rung.menus, ExactHands, &settings).unwrap();
    let mut after = start.clone();
    after.apply(Action::Check).unwrap();
    let spot_after = MultiSpot {
        start: &after,
        frozen: &[],
        ..spot
    };
    let b = MultiSolve::solve(&spot_after, &rung.menus, ExactHands, &settings).unwrap();
    let ra = exact(a.game(), &a.average_policy());
    let rb = exact(b.game(), &b.average_policy());
    let pot = start.pot() as f64;
    println!(
        "frozen check: values {:?}, NashConv {:.4} of the pot; after it: values {:?}, {:.4}",
        ra.values,
        ra.nash_conv_share(),
        rb.values,
        rb.nash_conv_share()
    );
    // Both near equilibrium (about 1.6% of the pot at this many iterations, either way).
    assert!(ra.nash_conv_share() < 0.03, "{}", ra.nash_conv_share());
    assert!(rb.nash_conv_share() < 0.03, "{}", rb.nash_conv_share());
    assert_eq!(ra.seats, rb.seats);
    for (x, y) in ra.values.iter().zip(&rb.values) {
        assert!((x - y).abs() < 0.01 * pot, "{x} against {y}");
    }
    // The frozen seat's best response can't bet at the root: it is its best response after
    // the check.
    let actor = a.tree().node(0).seat as usize;
    let k = ra.seats.iter().position(|&s| s == actor).unwrap();
    assert!(
        (ra.best[k] - rb.best[k]).abs() < 0.01 * pot,
        "{} against {}",
        ra.best[k],
        rb.best[k]
    );
}

#[test]
fn an_off_tree_bet_is_added_and_the_round_solved_again() {
    // A three-way river: the first actor (the searcher) checks, the next seat bets half the
    // pot, which R1 doesn't offer (0.33 and 0.66 are its neighbours).
    let (start, board, ranges) = river_three(30);
    let depth = DepthRule::END;
    let choice = choose(&start, &[], depth);
    assert_eq!(choice.rung.name, "R1");
    let menus = &choice.rung.menus;
    let settings = MultiSettings {
        iterations: 3_200,
        threads: 2,
        ..MultiSettings::default()
    };
    let spot = MultiSpot {
        start: &start,
        board: &board,
        ranges: refs(&ranges),
        extras: &[],
        depth,
        rollout: None,
        frozen: &[],
    };
    let first = MultiSolve::solve(&spot, menus, ExactHands, &settings).unwrap();
    let mut s = start.clone();
    s.apply(Action::Check).unwrap();
    let half = s.max_bet() + s.pot() / 2;
    let line = [Action::Check, Action::RaiseTo(half)];
    assert_eq!(first.tree().walk(&line), Err(1), "off the tree");
    let extras = extras_for(&start, menus, depth, vec![], &line).unwrap();
    assert_eq!(extras.len(), 1);
    assert_eq!(extras[0].path, vec![Action::Check]);
    assert_eq!(extras[0].action, Action::RaiseTo(half));
    // Solved again from the root: the searcher's check frozen as it was played.
    let frozen = [first.freeze(0)];
    let again = MultiSolve::solve(
        &MultiSpot {
            extras: &extras,
            frozen: &frozen,
            ..spot
        },
        menus,
        ExactHands,
        &settings,
    )
    .unwrap();
    let at = again.tree().walk(&line).unwrap();
    assert!(again.tree().node(at).kind == Kind::Decision);
    let m = again.tree().num_actions(0);
    let (mut was, mut now) = (vec![0.0; m], vec![0.0; m]);
    for c in 0..NUM_COMBOS {
        first.strategy(0, c, &mut was);
        again.strategy(0, c, &mut now);
        assert_eq!(was, now, "combo {c}");
    }
    // The ranges after the two actions: the searcher's by what it played, the bettor's by
    // the new solve's strategy for the real bet.
    let after = again.ranges_after(&refs(&ranges), &line).unwrap();
    let searcher = again.tree().node(0).seat as usize;
    let bettor_node = again.tree().walk(&line[..1]).unwrap();
    let bettor = again.tree().node(bettor_node).seat as usize;
    let here: Vec<Action> = again.tree().actions(bettor_node).collect();
    let i = here
        .iter()
        .position(|&a| a == Action::RaiseTo(half))
        .unwrap();
    let check = again
        .tree()
        .actions(0)
        .position(|a| a == Action::Check)
        .unwrap();
    let mut p = vec![0.0; here.len()];
    for c in 0..NUM_COMBOS {
        let w = ranges[searcher].as_ref().unwrap()[c];
        if w > 0.0 {
            first.strategy(0, c, &mut was);
            assert_eq!(after[searcher].as_ref().unwrap()[c], w * was[check]);
        }
        let w = ranges[bettor].as_ref().unwrap()[c];
        if w > 0.0 {
            again.strategy(bettor_node, c, &mut p);
            assert_eq!(after[bettor].as_ref().unwrap()[c], w * p[i]);
        }
    }
}

#[test]
fn a_flop_round_s_ranges_follow_its_solve_through_the_leaves() {
    // A three-way flop with leaves (rollouts that chop the pot among those still in, so the
    // solve is quick): the ranges after a check, a bet and two calls.
    use nlhe::MAX_PLAYERS;
    use search::multi::Rollout;
    struct Chop;
    impl Rollout for Chop {
        fn play(&self, state: State, _: &[u8; MAX_PLAYERS], _: &mut Rng) -> [i64; MAX_PLAYERS] {
            let n = state.num_players();
            let pot: i64 = state.committed()[..n].iter().map(|&c| c as i64).sum();
            let ins: Vec<usize> = (0..n).filter(|&s| !state.is_folded(s)).collect();
            let share = pot / ins.len() as i64;
            let mut out = [0i64; MAX_PLAYERS];
            for (o, &c) in out.iter_mut().zip(&state.committed()[..n]) {
                *o = -(c as i64);
            }
            for &s in &ins {
                out[s] += share;
            }
            out[ins[0]] += pot - share * ins.len() as i64;
            out
        }
    }
    let start = six_max(&flop_of(3));
    let board = cards("Kh 8d 5c");
    let ranges = ranges_for(&start, &board, 81, 25);
    let depth = DepthRule::for_round(Street::Flop, 3);
    let choice = choose(&start, &[], depth);
    let spot = MultiSpot {
        start: &start,
        board: &board,
        ranges: refs(&ranges),
        extras: &[],
        depth,
        rollout: Some(std::sync::Arc::new(Chop)),
        frozen: &[],
    };
    let settings = MultiSettings {
        iterations: 1_280,
        ..MultiSettings::default()
    };
    let s = MultiSolve::solve(&spot, &choice.rung.menus, ExactHands, &settings).unwrap();
    let tree = s.tree();
    let bet = tree
        .actions(tree.walk(&[Action::Check]).unwrap())
        .find(|a| matches!(a, Action::RaiseTo(_)))
        .unwrap();
    let line = [Action::Check, bet, Action::Call, Action::Call];
    let leaf = tree.walk(&line).unwrap();
    assert_eq!(tree.node(leaf).kind, Kind::Leaf);
    let after = s.ranges_after(&refs(&ranges), &line).unwrap();
    // Each seat's range: its weights times its strategy at each of its decisions.
    let mut want = ranges.clone();
    let mut at = 0u32;
    for &a in &line {
        let here: Vec<Action> = tree.actions(at).collect();
        let i = here.iter().position(|&b| b == a).unwrap();
        let seat = tree.node(at).seat as usize;
        let mut p = vec![0.0; here.len()];
        let w = want[seat].as_mut().unwrap();
        for (c, x) in w.iter_mut().enumerate() {
            if *x > 0.0 {
                s.strategy(at, c, &mut p);
                *x *= p[i];
            }
        }
        at = tree.child(at, i);
    }
    assert_eq!(after, want);
    // Past the leaf there is no decision of the round.
    let mut past = line.to_vec();
    past.push(Action::Check);
    assert_eq!(s.ranges_after(&refs(&ranges), &past), Err(4));
    let _: &MultiGame<ExactHands> = s.game();
}
