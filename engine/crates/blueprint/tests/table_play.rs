//! A table blueprint in the real game (Phase 8): on the menu it plays exactly the stored
//! strategy, whatever seat the real button is in; off the menu every answer is legal and the
//! same however it is asked; a limp the tree has no room for is read as the smallest open;
//! raises between two menu sizes are read with the pseudo-harmonic mapping's probabilities;
//! every reading of a line, each with its probability over the mapping's draws
//! (`decision_points_mapped`), is what the draws give.

mod common;

use abstract_game::{pot_fraction, pseudo_harmonic, Bucketer, TableNext};
use blueprint::{ReadRules, TableBlueprint};
use cfr::Rng;
use common::{deal, real_table, table_play, table_trained, Category};
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, State};

fn probs_of(bp: &TableBlueprint<Category>, state: &State, hole: [Card; 2]) -> ActionProbs {
    let mut out = ActionProbs::new();
    bp.action_probs(&PublicState::new(state), hole, &mut out);
    out
}

fn holes(cards: &[Card], n: usize) -> Vec<[Card; 2]> {
    (0..n).map(|k| [cards[2 * k], cards[2 * k + 1]]).collect()
}

#[test]
fn on_the_menu_it_plays_the_stored_strategy_from_any_button() {
    let n = 4;
    let solver = table_trained(n, 8, if cfg!(debug_assertions) { 300 } else { 3_000 });
    let bp = table_play(&solver);
    let game = bp.game();
    let tree = game.tree();
    let mut rng = Rng::new(21);
    let mut decisions = 0;
    for hand in 0..300 {
        let cards = deal(&mut rng, 2 * n + 5);
        let hole = holes(&cards, n);
        let board: [Card; 5] = cards[2 * n..].try_into().unwrap();
        let button = hand % n;
        let mut real = real_table(800, button, &hole, board);
        let mut node = 0u32;
        loop {
            let at = tree.node(node);
            let player = at.player as usize;
            assert_eq!(real.current_player(), Some((player + button) % n));
            assert_eq!(bp.decision_point(&PublicState::new(&real)), Some(node));
            let bucket = game
                .bucketer()
                .bucket(hole[player], &board[..at.street.board_len()]);
            let want = bp.strategy(node, bucket);
            let got = probs_of(&bp, &real, hole[player]);
            assert!((got.total() - 1.0).abs() < 1e-9);
            // The menu in chips is the node's actions, each once.
            let mut menu: Vec<Action> = Vec::new();
            for a in tree.actions(node) {
                if !menu.contains(&a) {
                    menu.push(a);
                }
            }
            assert_eq!(bp.menu_at(&PublicState::new(&real)), Some(menu));
            for (action, &p) in tree.actions(node).zip(&want) {
                assert!(
                    (got.prob(action) - p).abs() < 1e-12,
                    "node {node}: {action:?} has {p} in the file, {} in play",
                    got.prob(action)
                );
            }
            // The range interface gives the same numbers.
            let mut range = [0.0];
            for (action, &p) in tree.actions(node).zip(&want) {
                bp.action_prob_for_range(
                    &PublicState::new(&real),
                    action,
                    &[hole[player]],
                    &mut range,
                );
                assert!((range[0] - p).abs() < 1e-12);
            }
            decisions += 1;
            let i = rng.below(at.num_actions());
            let action = tree.actions(node).nth(i).unwrap();
            real.apply(action).unwrap();
            match tree.next(node, i) {
                TableNext::Node(next) => node = next,
                TableNext::End(_) => break,
            }
        }
    }
    assert!(decisions > 1_000, "{decisions}");
    assert_eq!(bp.off_tree_share(), 0.0);
}

/// A random legal action, with raises of any size: the minimum, all in, or anything between.
fn random_action(state: &State, rng: &mut Rng) -> Action {
    let legal = state.legal_actions();
    loop {
        match rng.below(4) {
            0 if legal.fold => return Action::Fold,
            1 if legal.check => return Action::Check,
            1 if legal.call.is_some() => return Action::Call,
            2 | 3 => {
                if let Some(r) = legal.raise {
                    let to = match rng.below(3) {
                        0 => r.min_to,
                        1 => r.max_to,
                        _ => r.min_to + rng.below((r.max_to - r.min_to + 1) as usize) as u32,
                    };
                    return Action::RaiseTo(to);
                }
            }
            _ => {}
        }
    }
}

#[test]
fn off_the_menu_every_answer_is_legal_and_the_same_both_ways() {
    let n = 6;
    let solver = table_trained(n, 8, if cfg!(debug_assertions) { 200 } else { 2_000 });
    let bp = table_play(&solver);
    let mut rng = Rng::new(5);
    let mut answered = 0;
    for hand in 0..300 {
        let cards = deal(&mut rng, 2 * n + 5);
        let hole = holes(&cards, n);
        let board: [Card; 5] = cards[2 * n..].try_into().unwrap();
        // Deeper real stacks than the abstract game's, the button anywhere.
        let stack = [800, 1_000, 2_500][hand % 3];
        let button = hand % n;
        let mut real = real_table(stack, button, &hole, board);
        while let Some(seat) = real.current_player() {
            let mine = hole[(seat + n - button) % n];
            let got = probs_of(&bp, &real, mine);
            assert!((got.total() - 1.0).abs() < 1e-9, "{got:?}");
            let legal = real.legal_actions();
            // On its tree it plays its menu; off it there is no menu.
            let menu = bp.menu_at(&PublicState::new(&real));
            assert_eq!(
                menu.is_some(),
                bp.decision_point(&PublicState::new(&real)).is_some()
            );
            for &(a, p) in got.as_slice() {
                assert!(p > 0.0);
                assert!(legal.allows(a), "{a:?} is not legal in {real:?}");
                if let Some(menu) = &menu {
                    assert!(menu.contains(&a), "{a:?} is not in the menu {menu:?}");
                }
                let mut range = [0.0];
                bp.action_prob_for_range(&PublicState::new(&real), a, &[mine], &mut range);
                assert!(
                    (range[0] - p).abs() < 1e-12,
                    "{a:?}: {} against {p}",
                    range[0]
                );
            }
            answered += 1;
            real.apply(random_action(&real, &mut rng)).unwrap();
        }
    }
    assert!(answered > 2_000, "{answered}");
    assert!(bp.off_tree_share() > 0.0 && bp.off_tree_share() < 1.0);
}

#[test]
fn a_limp_where_the_tree_has_none_is_the_smallest_open() {
    let n = 4;
    let bp = table_play(&table_trained(n, 8, 50));
    let tree = bp.game().tree();
    // The first to act (the seat after the big blind) may raise or fold, not limp.
    let first: Vec<Action> = tree.actions(0).collect();
    assert!(!first.contains(&Action::Call), "{first:?}");
    let smallest = first
        .iter()
        .position(|a| matches!(a, Action::RaiseTo(_)))
        .unwrap();
    let TableNext::Node(after_open) = tree.next(0, smallest) else {
        panic!("an open ends the hand")
    };
    let mut rng = Rng::new(2);
    let cards = deal(&mut rng, 2 * n + 5);
    let board: [Card; 5] = cards[2 * n..].try_into().unwrap();
    let mut real = real_table(800, 1, &holes(&cards, n), board);
    real.apply(Action::Call).unwrap();
    assert_eq!(
        bp.decision_point(&PublicState::new(&real)),
        Some(after_open)
    );
}

#[test]
fn raises_between_two_sizes_follow_the_mapping() {
    let n = 3;
    let solver = table_trained(n, 40, if cfg!(debug_assertions) { 50 } else { 500 });
    let tree = solver.game().tree();
    // The flop of three players (an open, two calls): the small blind bets 0.75 of the pot
    // or all in.
    let mut real = real_table(4_000, 0, &[[0, 1], [2, 3], [4, 5]], [6, 7, 8, 9, 10]);
    let mut node = 0u32;
    for step in 0..3 {
        let i = tree
            .actions(node)
            .position(|a| match step {
                0 => matches!(a, Action::RaiseTo(_)),
                _ => a == Action::Call,
            })
            .unwrap();
        real.apply(tree.actions(node).nth(i).unwrap()).unwrap();
        let TableNext::Node(next) = tree.next(node, i) else {
            panic!("the hand ended")
        };
        node = next;
    }
    assert_eq!(real.street(), nlhe::Street::Flop);
    let menu: Vec<(usize, u32)> = tree
        .actions(node)
        .enumerate()
        .filter_map(|(i, a)| match a {
            Action::RaiseTo(x) => Some((i, x)),
            _ => None,
        })
        .collect();
    assert_eq!(menu.len(), 2, "{menu:?}");
    // Half the way from the bet to all in, in chips.
    let to = (menu[0].1 + menu[1].1) / 2;
    let (a, b, x) = (
        pot_fraction(&real, menu[0].1),
        pot_fraction(&real, menu[1].1),
        pot_fraction(&real, to),
    );
    let p_lower = pseudo_harmonic(a, b, x);
    assert!(p_lower > 0.05 && p_lower < 0.95, "{p_lower}");
    let mut bet = real.clone();
    bet.apply(Action::RaiseTo(to)).unwrap();
    let after = |i: usize| match tree.next(node, i) {
        TableNext::Node(next) => next,
        TableNext::End(_) => panic!("a bet ends the hand"),
    };
    let (lower, upper) = (after(menu[0].0), after(menu[1].0));
    let seeds = 2_000;
    let mut low = 0;
    for seed in 0..seeds {
        let bp = table_play(&solver).with_translation_seed(seed);
        let at = bp.decision_point(&PublicState::new(&bet));
        if at == Some(lower) {
            low += 1;
        } else {
            assert_eq!(at, Some(upper), "read as all in otherwise");
        }
    }
    let share = low as f64 / seeds as f64;
    let se = (p_lower * (1.0 - p_lower) / seeds as f64).sqrt();
    assert!(
        (share - p_lower).abs() < 4.0 * se + 1e-9,
        "{share} read as the lower size, the mapping says {p_lower}"
    );
}

#[test]
fn the_reading_gives_the_abstract_move_taken_for_each_real_one() {
    let n = 4;
    let bp = table_play(&table_trained(n, 8, 50));
    let tree = bp.game().tree();
    let open = tree
        .actions(0)
        .find(|a| matches!(a, Action::RaiseTo(_)))
        .unwrap();
    let mut rng = Rng::new(2);
    let cards = deal(&mut rng, 2 * n + 5);
    let board: [Card; 5] = cards[2 * n..].try_into().unwrap();
    let button = 1;
    let mut real = real_table(800, button, &holes(&cards, n), board);
    let limper = real.current_player().unwrap();
    // A limp, read as the smallest open: the line holds the open, in the abstract game's seats
    // (counted from the button).
    real.apply(Action::Call).unwrap();
    let (node, line) = bp.reading(&PublicState::new(&real));
    assert_eq!(node, bp.decision_point(&PublicState::new(&real)));
    assert!(node.is_some());
    assert_eq!(line, vec![((limper + n - button) % n, open)]);
}

/// The range updates' reading of a real action (Phase 8b): on the menu exactly the
/// probability play gives it; a raise between two menu sizes the mapping's average of the
/// two; a limp where the tree has none the smallest open; off the tree, check or call.
#[test]
fn the_range_reading_is_exact_on_the_menu_and_the_mapping_average_off_it() {
    // On and off the menu, at random: where play would choose the action, the same number.
    let n = 6;
    let solver = table_trained(n, 8, if cfg!(debug_assertions) { 200 } else { 2_000 });
    let bp = table_play(&solver);
    let mut rng = Rng::new(17);
    let (mut exact, mut off_tree) = (0, 0);
    for hand in 0..200 {
        let cards = deal(&mut rng, 2 * n + 5);
        let hole = holes(&cards, n);
        let board: [Card; 5] = cards[2 * n..].try_into().unwrap();
        let button = hand % n;
        let mut real = real_table([800, 1_000][hand % 2], button, &hole, board);
        while let Some(seat) = real.current_player() {
            let mine = hole[(seat + n - button) % n];
            let public = PublicState::new(&real);
            let got = probs_of(&bp, &real, mine);
            for &(a, p) in got.as_slice() {
                let mut range = [0.0];
                bp.mapped_action_prob_for_range(&public, a, &[mine], &mut range);
                assert!(
                    (range[0] - p).abs() < 1e-12,
                    "{a:?}: {} against {p}",
                    range[0]
                );
                exact += 1;
            }
            if bp.decision_point(&public).is_none() {
                off_tree += 1;
                let legal = real.legal_actions();
                let passive = if legal.check {
                    Action::Check
                } else {
                    Action::Call
                };
                let mut range = [0.0];
                bp.mapped_action_prob_for_range(&public, passive, &[mine], &mut range);
                assert_eq!(range[0], 1.0);
                if let Some(r) = legal.raise {
                    bp.mapped_action_prob_for_range(
                        &public,
                        Action::RaiseTo(r.max_to),
                        &[mine],
                        &mut range,
                    );
                    assert_eq!(range[0], 0.0);
                }
            }
            real.apply(random_action(&real, &mut rng)).unwrap();
        }
    }
    assert!(exact > 1_000 && off_tree > 0, "{exact} {off_tree}");

    // A raise between two sizes: f σ(lower) + (1 - f) σ(upper).
    let n = 3;
    let solver = table_trained(n, 40, if cfg!(debug_assertions) { 50 } else { 500 });
    let bp = table_play(&solver);
    let tree = bp.game().tree();
    let mut real = real_table(4_000, 0, &[[0, 1], [2, 3], [4, 5]], [6, 7, 8, 9, 10]);
    let mut node = 0u32;
    for step in 0..3 {
        let i = tree
            .actions(node)
            .position(|a| match step {
                0 => matches!(a, Action::RaiseTo(_)),
                _ => a == Action::Call,
            })
            .unwrap();
        real.apply(tree.actions(node).nth(i).unwrap()).unwrap();
        let TableNext::Node(next) = tree.next(node, i) else {
            panic!("the hand ended")
        };
        node = next;
    }
    let menu: Vec<(usize, u32)> = tree
        .actions(node)
        .enumerate()
        .filter_map(|(i, a)| match a {
            Action::RaiseTo(x) => Some((i, x)),
            _ => None,
        })
        .collect();
    assert_eq!(menu.len(), 2, "{menu:?}");
    let to = (menu[0].1 + menu[1].1) / 2;
    let f = pseudo_harmonic(
        pot_fraction(&real, menu[0].1),
        pot_fraction(&real, menu[1].1),
        pot_fraction(&real, to),
    );
    assert!(f > 0.05 && f < 0.95, "{f}");
    let board = &real.board().to_vec();
    let public = PublicState::new(&real);
    let mut checked = 0;
    for a in 0..52u8 {
        for b in a + 1..52 {
            let hand = [a, b];
            if hand.iter().any(|c| board.contains(c)) || (a + b) % 7 != 0 {
                continue;
            }
            let sigma = bp.strategy(node, bp.game().bucketer().bucket(hand, board));
            let total: f64 = sigma.iter().sum();
            let want = (f * sigma[menu[0].0] + (1.0 - f) * sigma[menu[1].0]) / total;
            let mut got = [0.0];
            bp.mapped_action_prob_for_range(&public, Action::RaiseTo(to), &[hand], &mut got);
            assert!(
                (got[0] - want).abs() < 1e-9,
                "{hand:?}: {} against {want}",
                got[0]
            );
            checked += 1;
        }
    }
    assert!(checked > 100, "{checked}");

    // A limp where the tree has none: the smallest open's probability.
    let n = 4;
    let bp = table_play(&table_trained(n, 8, 50));
    let tree = bp.game().tree();
    let smallest = tree
        .actions(0)
        .position(|a| matches!(a, Action::RaiseTo(_)))
        .unwrap();
    let real = real_table(
        800,
        1,
        &[[0, 1], [2, 3], [4, 5], [6, 7]],
        [8, 9, 10, 11, 12],
    );
    let hand = [20, 30];
    let sigma = bp.strategy(0, bp.game().bucketer().bucket(hand, &[]));
    let total: f64 = sigma.iter().sum();
    let mut got = [0.0];
    bp.mapped_action_prob_for_range(&PublicState::new(&real), Action::Call, &[hand], &mut got);
    assert!(
        (got[0] - sigma[smallest] / total).abs() < 1e-9,
        "{} against {}",
        got[0],
        sigma[smallest] / total
    );
}

#[test]
fn every_reading_of_a_line_comes_with_the_draws_probability() {
    let n = 3;
    let solver = table_trained(n, 40, if cfg!(debug_assertions) { 50 } else { 500 });
    let bp = table_play(&solver);
    let tree = bp.game().tree();
    // Decisions of hands where each action is the blueprint's or a random one (raises of any
    // size), so lines hold raises between two menu sizes.
    let mut rng = Rng::new(17);
    let mut states = Vec::new();
    for hand in 0..240 {
        let cards = deal(&mut rng, 2 * n + 5);
        let hole = holes(&cards, n);
        let board: [Card; 5] = cards[2 * n..].try_into().unwrap();
        let button = hand % n;
        let mut real = real_table(4_000, button, &hole, board);
        while let Some(seat) = real.current_player() {
            states.push(real.clone());
            let a = if rng.below(2) == 0 {
                random_action(&real, &mut rng)
            } else {
                let mine = hole[(seat + n - button) % n];
                let p = probs_of(&bp, &real, mine);
                p.sample(rng.below(1 << 30) as f64 / (1u64 << 30) as f64)
                    .unwrap()
            };
            real.apply(a).unwrap();
        }
    }
    let seeds = 300u64;
    let never = ReadRules {
        never_all_in: true,
        ..ReadRules::default()
    };
    for rules in [ReadRules::default(), never] {
        let bp = table_play(&solver).with_read_rules(rules);
        let mapped: Vec<Vec<(u32, f64)>> = states
            .iter()
            .map(|s| bp.decision_points_mapped(&PublicState::new(s)))
            .collect();
        let mut branching = 0;
        for (s, m) in states.iter().zip(&mapped) {
            let public = PublicState::new(s);
            let to_act = (s.current_player().unwrap() + n - public.button()) % n;
            let total: f64 = m.iter().map(|r| r.1).sum();
            assert!(total <= 1.0 + 1e-9, "{m:?}");
            assert!(m.windows(2).all(|w| w[0].0 < w[1].0), "{m:?}");
            for &(at, p) in m {
                assert!(p > 0.0, "{m:?}");
                let node = tree.node(at);
                assert_eq!(node.street, s.street());
                assert_eq!(node.player as usize, to_act);
            }
            if m.len() > 1 {
                branching += 1;
            }
        }
        if rules == ReadRules::default() {
            assert!(
                branching > 40,
                "{branching} of {} lines read two ways",
                states.len()
            );
        } else {
            // This menu has one size besides all in at every node: with the all-in out of
            // the mapping, no raise is between two sizes.
            assert_eq!(branching, 0);
        }
        // Over the draws (one translation seed each) every decision point reached is one of
        // the readings, each as often as its probability says (within 5 standard errors), and
        // none is reached as often as the readings' probabilities fall short of 1.
        let mut counts: Vec<Vec<u64>> = mapped.iter().map(|m| vec![0; m.len() + 1]).collect();
        for seed in 0..seeds {
            let drawn = table_play(&solver)
                .with_read_rules(rules)
                .with_translation_seed(seed);
            for ((s, m), c) in states.iter().zip(&mapped).zip(counts.iter_mut()) {
                match drawn.decision_point(&PublicState::new(s)) {
                    None => c[m.len()] += 1,
                    Some(at) => {
                        let i = m
                            .iter()
                            .position(|r| r.0 == at)
                            .unwrap_or_else(|| panic!("{at} is not a reading of {m:?}"));
                        c[i] += 1;
                    }
                }
            }
        }
        let mut checked = 0;
        for (m, c) in mapped.iter().zip(&counts) {
            let none = 1.0 - m.iter().map(|r| r.1).sum::<f64>();
            let expected = m.iter().map(|r| r.1).chain(std::iter::once(none.max(0.0)));
            for (p, &k) in expected.zip(c) {
                let share = k as f64 / seeds as f64;
                let se = (p * (1.0 - p) / seeds as f64).sqrt();
                assert!(
                    (share - p).abs() <= 5.0 * se + 1e-9,
                    "{rules:?}: {share} drawn against {p} ({m:?})"
                );
                checked += 1;
            }
        }
        assert!(checked > states.len(), "{checked}");
    }
}
