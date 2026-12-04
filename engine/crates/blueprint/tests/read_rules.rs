//! Read rules for a table blueprint (ROADMAP 4.1 item 2; `blueprint::ReadRules`), play-time
//! settings each off by default:
//!
//! - The default rules are Phase 8's reading: every other test of `TableBlueprint` runs with
//!   them unchanged.
//! - `never_all_in` (item 2a, G4's counterfactual) changes the reading exactly where a raise
//!   that isn't all in was read as the menu's all-in at a node with another raise, and nowhere
//!   else: until the first such raise the two readings are the same, and where they stay the
//!   same play is the same, bit for bit. With it no such raise is ever read as the all-in, a
//!   real all-in still is, and play and the range reading agree.
//! - `last_node` (item 2b) changes play only where the abstract game can't follow the hand:
//!   on the tree play is the default's, bit for bit; off it, a seat that acted on the tree
//!   plays the stored strategy of the last decision point where it did (found here by walking
//!   the reading's line through the tree), for its bucket on that point's street, each action
//!   carried over by kind; a seat that never acted on the tree checks or calls as before. The
//!   range readings are play's own numbers.
//! - Names: `ReadRules::parse`, `name` and `split` (`FILE?read=never-all-in+last-node`), as
//!   the agents' names, `table-match` and `lbr6` write them.

mod common;

use abstract_game::{table_root_with_ante, Bucketer, TableNext};
use blueprint::{ReadRules, TableBlueprint};
use cfr::Rng;
use common::{deal, real_table, table_play, table_trained, Category};
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, State};

#[test]
fn rules_are_named_and_split_from_a_file_name() {
    assert_eq!(
        ReadRules::default(),
        ReadRules {
            never_all_in: false,
            last_node: false,
            limp_hu: false
        }
    );
    let on = ReadRules {
        never_all_in: true,
        ..ReadRules::default()
    };
    let last = ReadRules {
        last_node: true,
        ..ReadRules::default()
    };
    let both = ReadRules {
        never_all_in: true,
        last_node: true,
        ..ReadRules::default()
    };
    assert_eq!(ReadRules::parse("never-all-in").unwrap(), on);
    assert_eq!(ReadRules::parse("last-node").unwrap(), last);
    assert_eq!(ReadRules::parse("last-node+never-all-in").unwrap(), both);
    assert_eq!(ReadRules::parse("none").unwrap(), ReadRules::default());
    for r in [on, last, both, ReadRules::default()] {
        assert_eq!(ReadRules::parse(&r.name()).unwrap(), r);
    }
    assert_eq!(both.name(), "never-all-in+last-node");
    assert_eq!(ReadRules::default().name(), "none");
    let e = ReadRules::parse("all-in").unwrap_err();
    assert!(e.contains("never-all-in") && e.contains("last-node") && e.contains("limp-hu"), "{e}");
    assert!(ReadRules::parse("").is_err());
    assert!(ReadRules::parse("never-all-in+").is_err());
    assert!(ReadRules::parse("never-all-in,last-node").is_err());
    assert_eq!(ReadRules::split("six.bps").unwrap(), ("six.bps", ReadRules::default()));
    assert_eq!(
        ReadRules::split("six.bps?read=never-all-in").unwrap(),
        ("six.bps", on)
    );
    assert_eq!(
        ReadRules::split("six.bps?tables=k200&read=none").unwrap(),
        ("six.bps?tables=k200", ReadRules::default())
    );
    // Other options are left in the name for their own parsers.
    assert_eq!(
        ReadRules::split("six.bps?tables=k200").unwrap(),
        ("six.bps?tables=k200", ReadRules::default())
    );
    assert!(ReadRules::split("six.bps?read=sometimes").is_err());
    assert_eq!(
        ReadRules::split("six.bps?tables=k200&read=never-all-in+last-node").unwrap(),
        ("six.bps?tables=k200", both)
    );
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

fn probs_of(bp: &TableBlueprint<Category>, state: &State, hole: [Card; 2]) -> ActionProbs {
    let mut out = ActionProbs::new();
    bp.action_probs(&PublicState::new(state), hole, &mut out);
    out
}

/// At step `i` of an abstract line, whether its raise is the menu's all-in (the abstract
/// state's largest raise) and how many raises the tree offered there.
fn at_step(bp: &TableBlueprint<Category>, line: &[(usize, Action)], i: usize) -> (bool, usize) {
    let game = bp.game();
    let tree = game.tree();
    let mut abs = table_root_with_ante(game.players(), game.stack_bb(), 0).unwrap();
    let mut node = 0u32;
    for (k, &(_, a)) in line.iter().enumerate() {
        if k == i {
            let all_in = abs.legal_actions().raise.map(|r| r.max_to);
            let raises = tree
                .actions(node)
                .filter(|x| matches!(x, Action::RaiseTo(_)))
                .count();
            return (matches!(a, Action::RaiseTo(x) if Some(x) == all_in), raises);
        }
        let j = tree.actions(node).position(|x| x == a).unwrap();
        abs.apply(a).unwrap();
        match tree.next(node, j) {
            TableNext::Node(next) => node = next,
            TableNext::End(_) => panic!("the line goes on past the hand's end"),
        }
    }
    panic!("no step {i}")
}

#[test]
fn never_all_in_changes_the_reading_only_where_a_raise_was_read_as_all_in() {
    let n = 3;
    let stack_bb = 40;
    let solver = table_trained(n, stack_bb, if cfg!(debug_assertions) { 300 } else { 3_000 });
    let default = table_play(&solver);
    let on = table_play(&solver).with_read_rules(ReadRules {
        never_all_in: true,
        ..ReadRules::default()
    });
    assert_eq!(default.read_rules(), ReadRules::default());
    let mut rng = Rng::new(17);
    let (mut same, mut changed, mut real_all_ins) = (0, 0, 0);
    for hand in 0..400 {
        let cards = deal(&mut rng, 2 * n + 5);
        let hole: Vec<[Card; 2]> = (0..n).map(|k| [cards[2 * k], cards[2 * k + 1]]).collect();
        let board: [Card; 5] = cards[2 * n..].try_into().unwrap();
        let stack = [4_000, 6_000][hand % 2];
        let button = hand % n;
        let mut real = real_table(stack, button, &hole, board);
        // Each real raise's size against its state's all-in, in history order.
        let mut all_in_at: Vec<bool> = Vec::new();
        while let Some(seat) = real.current_player() {
            let public = PublicState::new(&real);
            let (node_a, line_a) = default.reading(&public);
            let (node_b, line_b) = on.reading(&public);
            match line_a.iter().zip(&line_b).position(|(x, y)| x != y) {
                None => {
                    // The same reading: the same line, node and play, bit for bit.
                    assert_eq!(line_a, line_b);
                    assert_eq!(node_a, node_b);
                    let mine = hole[(seat + n - button) % n];
                    let (a, b) = (probs_of(&default, &real, mine), probs_of(&on, &real, mine));
                    assert_eq!(a.as_slice(), b.as_slice());
                    same += 1;
                }
                Some(i) => {
                    // The first difference: a raise that isn't all in, read as the menu's
                    // all-in by default at a node with another raise, and as another raise
                    // with the rule.
                    let real_move = &real.history()[i];
                    assert!(matches!(real_move.action, Action::RaiseTo(_)), "{real_move:?}");
                    let k = real.history()[..i]
                        .iter()
                        .filter(|m| matches!(m.action, Action::RaiseTo(_)))
                        .count();
                    assert!(!all_in_at[k], "a real all-in at step {i}");
                    let (all_in, raises) = at_step(&default, &line_a, i);
                    assert!(all_in && raises > 1, "{line_a:?}");
                    let (all_in, _) = at_step(&on, &line_b, i);
                    assert!(!all_in && matches!(line_b[i].1, Action::RaiseTo(_)));
                    changed += 1;
                }
            }
            // With the rule, no raise that isn't all in is read as the all-in where the node
            // had another raise; a real all-in still is the menu's all-in where it has one.
            let mut k = 0;
            for (i, m) in real.history().iter().enumerate().take(line_b.len()) {
                if let Action::RaiseTo(_) = m.action {
                    let (all_in, raises) = at_step(&on, &line_b, i);
                    if !all_in_at[k] {
                        assert!(!all_in || raises == 1, "step {i} of {line_b:?}");
                    } else if raises > 0 {
                        if i < line_a.len() && line_a[..i] == line_b[..i] {
                            let (default_all_in, _) = at_step(&default, &line_a, i);
                            assert_eq!(all_in, default_all_in, "a real all-in at {i}");
                        }
                        real_all_ins += all_in as usize;
                    }
                    k += 1;
                }
            }
            // Play and the range interface agree with the rule.
            let mine = hole[(seat + n - button) % n];
            let got = probs_of(&on, &real, mine);
            for &(a, p) in got.as_slice() {
                let mut range = [0.0];
                on.action_prob_for_range(&public, a, &[mine], &mut range);
                assert!((range[0] - p).abs() < 1e-12, "{a:?}");
            }
            let action = random_action(&real, &mut rng);
            if let Action::RaiseTo(to) = action {
                all_in_at.push(real.legal_actions().raise.map(|r| r.max_to) == Some(to));
            }
            real.apply(action).unwrap();
        }
    }
    assert!(same > 1_000 && changed > 50, "{same} {changed}");
    assert!(real_all_ins > 50, "{real_all_ins}");
}

/// The last decision point where each abstract seat acted, walking the reading's abstract
/// line through the tree: each step of the line, and where the line stops at a decision
/// point the real hand's next move if its seat is that point's (its action the tree couldn't
/// read).
fn last_nodes(
    bp: &TableBlueprint<Category>,
    line: &[(usize, Action)],
    real: &State,
) -> Vec<Option<u32>> {
    let tree = bp.game().tree();
    let n = bp.game().players();
    let mut last = vec![None; n];
    let mut node = Some(0u32);
    for &(seat, a) in line {
        let at = node.unwrap();
        assert_eq!(tree.node(at).player as usize, seat);
        last[seat] = Some(at);
        let j = tree.actions(at).position(|x| x == a).unwrap();
        node = match tree.next(at, j) {
            TableNext::Node(next) => Some(next),
            TableNext::End(_) => None,
        };
    }
    if let (Some(at), Some(m)) = (node, real.history().get(line.len())) {
        let seat = (m.seat as usize + n - real.button()) % n;
        if tree.node(at).player as usize == seat {
            last[seat] = Some(at);
        }
    }
    last
}

#[test]
fn last_node_plays_the_seats_last_decision_point_off_the_tree_and_nothing_else_changes() {
    let n = 3;
    let stack_bb = 40;
    let solver = table_trained(n, stack_bb, if cfg!(debug_assertions) { 300 } else { 3_000 });
    let default = table_play(&solver);
    let on = table_play(&solver).with_read_rules(ReadRules {
        last_node: true,
        ..ReadRules::default()
    });
    let tree = on.game().tree();
    let mut rng = Rng::new(29);
    let (mut on_tree, mut fallbacks, mut never_acted, mut folds_to_bets) = (0, 0, 0, 0);
    for hand in 0..400 {
        let cards = deal(&mut rng, 2 * n + 5);
        let hole: Vec<[Card; 2]> = (0..n).map(|k| [cards[2 * k], cards[2 * k + 1]]).collect();
        let board: [Card; 5] = cards[2 * n..].try_into().unwrap();
        let stack = [4_000, 6_000][hand % 2];
        let button = hand % n;
        let mut real = real_table(stack, button, &hole, board);
        while let Some(seat) = real.current_player() {
            let public = PublicState::new(&real);
            let mine = hole[(seat + n - button) % n];
            let (a, b) = (probs_of(&default, &real, mine), probs_of(&on, &real, mine));
            let legal = real.legal_actions();
            let (node, line) = default.reading(&public);
            assert_eq!(on.reading(&public), (node, line.clone()));
            let expected = if node.is_some() {
                None
            } else {
                last_nodes(&on, &line, &real)[(seat + n - button) % n]
            };
            assert_eq!(on.fallback_point(&public), expected, "{line:?}");
            match (node, expected) {
                (Some(_), _) => {
                    // On the tree: the default's play, bit for bit.
                    assert_eq!(a.as_slice(), b.as_slice());
                    on_tree += 1;
                }
                (None, None) => {
                    // A seat that never acted on the tree checks or calls, as by default.
                    assert_eq!(a.as_slice(), b.as_slice());
                    never_acted += 1;
                }
                (None, Some(at)) => {
                    // The last decision point's strategy, for the hand's bucket on its
                    // street, carried over by kind.
                    assert_eq!(tree.node(at).player as usize, (seat + n - button) % n);
                    let shown = tree.node(at).street.board_len();
                    let bucket = on.game().bucketer().bucket(mine, &public.board()[..shown]);
                    let sigma = on.strategy(at, bucket);
                    let (mut fold, mut raise) = (0.0, 0.0);
                    for (k, x) in tree.actions(at).enumerate() {
                        match x {
                            Action::Fold if legal.fold => fold += sigma[k],
                            Action::RaiseTo(_) if legal.raise.is_some() => raise += sigma[k],
                            _ => {}
                        }
                    }
                    let (mut got_fold, mut got_raise, mut total) = (0.0, 0.0, 0.0);
                    for &(x, p) in b.as_slice() {
                        let ok = match x {
                            Action::Fold => legal.fold,
                            Action::Check => legal.check,
                            Action::Call => legal.call.is_some(),
                            Action::RaiseTo(to) => {
                                legal.raise.is_some_and(|r| r.min_to <= to && to <= r.max_to)
                            }
                        };
                        assert!(ok, "{x:?}");
                        match x {
                            Action::Fold => got_fold += p,
                            Action::RaiseTo(_) => got_raise += p,
                            _ => {}
                        }
                        total += p;
                    }
                    assert!((total - 1.0).abs() < 1e-9);
                    assert!((got_fold - fold).abs() < 1e-9, "{got_fold} {fold}");
                    assert!((got_raise - raise).abs() < 1e-9, "{got_raise} {raise}");
                    if legal.fold && got_fold > 0.0 {
                        folds_to_bets += 1;
                    }
                    // The range readings are play's numbers.
                    for &(x, p) in b.as_slice() {
                        let mut range = [0.0];
                        on.action_prob_for_range(&public, x, &[mine], &mut range);
                        assert!((range[0] - p).abs() < 1e-12, "{x:?}");
                        on.mapped_action_prob_for_range(&public, x, &[mine], &mut range);
                        assert!((range[0] - p).abs() < 1e-12, "{x:?}");
                    }
                    fallbacks += 1;
                }
            }
            let action = random_action(&real, &mut rng);
            real.apply(action).unwrap();
        }
    }
    assert!(on_tree > 1_000 && fallbacks > 100, "{on_tree} {fallbacks}");
    assert!(folds_to_bets > 20, "{folds_to_bets}");
    eprintln!("on the tree {on_tree}, last node {fallbacks}, never acted {never_acted}");
}
