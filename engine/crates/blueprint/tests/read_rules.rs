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

use abstract_game::{
    pot_fraction, pseudo_harmonic, table_root_with_ante, Bucketer, Menus, Size, TableGame,
    TableMenus, TableNext,
};
use blueprint::{commits, ReadRules, StrategyFile, TableBlueprint, SAME_SIZE};
use cfr::{Mccfr, MccfrConfig, Rng, Sampling, Solver};
use common::{deal, real_table, table_play, table_trained, Category};
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, Config, Deal, State};

#[test]
fn rules_are_named_and_split_from_a_file_name() {
    assert_eq!(
        ReadRules::default(),
        ReadRules {
            never_all_in: false,
            last_node: false,
            limp_hu: false,
            near_all_in: false,
            multiway_raise_all_in: false,
            nearest: false,
            tiny_check: false,
            small_folds: false,
            tiny_folds: false,
            tiny_first_folds: false,
            small_folds_many: false,
            big_between: false,
            small_fifth: false,
            coin: 0,
            book: None,
        }
    );
    let near = ReadRules {
        never_all_in: true,
        near_all_in: true,
        ..ReadRules::default()
    };
    assert_eq!(ReadRules::parse("never-all-in+near-all-in").unwrap(), near);
    assert_eq!(near.name(), "never-all-in+near-all-in");
    assert_eq!(
        ReadRules::split("six.bps?tables=k200&read=never-all-in+near-all-in").unwrap(),
        ("six.bps?tables=k200", near)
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
    assert!(
        e.contains("never-all-in")
            && e.contains("last-node")
            && e.contains("limp-hu")
            && e.contains("near-all-in"),
        "{e}"
    );
    assert!(ReadRules::parse("").is_err());
    assert!(ReadRules::parse("never-all-in+").is_err());
    assert!(ReadRules::parse("never-all-in,last-node").is_err());
    assert_eq!(
        ReadRules::split("six.bps").unwrap(),
        ("six.bps", ReadRules::default())
    );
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
    let solver = table_trained(
        n,
        stack_bb,
        if cfg!(debug_assertions) { 300 } else { 3_000 },
    );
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
                    assert!(
                        matches!(real_move.action, Action::RaiseTo(_)),
                        "{real_move:?}"
                    );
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
    let solver = table_trained(
        n,
        stack_bb,
        if cfg!(debug_assertions) { 300 } else { 3_000 },
    );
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
                            Action::RaiseTo(to) => legal
                                .raise
                                .is_some_and(|r| r.min_to <= to && to <= r.max_to),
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

// ---- The salvage review's check of `never_all_in` and the `near_all_in` rule (4 Dec 2026,
// `docs/research/runs/phase8b/s1a/SALVAGE.md`). ----

/// The default rules, `never_all_in`, and `never_all_in` with `near_all_in`.
fn three_readings(bp: impl Fn() -> TableBlueprint<Category>) -> [TableBlueprint<Category>; 3] {
    [
        bp(),
        bp().with_read_rules(ReadRules {
            never_all_in: true,
            ..ReadRules::default()
        }),
        bp().with_read_rules(ReadRules {
            never_all_in: true,
            near_all_in: true,
            ..ReadRules::default()
        }),
    ]
}

/// A real hand at a table with these stacks, the button at seat 0 (so the real seat k is the
/// abstract seat k), and its hole cards by seat.
fn table_with(stacks: &[u32], rng: &mut Rng) -> (State, Vec<[Card; 2]>) {
    let n = stacks.len();
    let cards = deal(rng, 2 * n + 5);
    let hole: Vec<[Card; 2]> = (0..n).map(|k| [cards[2 * k], cards[2 * k + 1]]).collect();
    let board: [Card; 5] = cards[2 * n..].try_into().unwrap();
    let config = Config::new(stacks, 50, 100, 0, 0).unwrap();
    (
        State::new(&config, Deal::new(&hole, board).unwrap()).unwrap(),
        hole,
    )
}

/// The decision point reached from `at` along the abstract edge `edge`.
fn child(bp: &TableBlueprint<Category>, at: u32, edge: Action) -> u32 {
    let tree = bp.game().tree();
    let i = tree
        .actions(at)
        .position(|a| a == edge)
        .unwrap_or_else(|| panic!("{edge:?} isn't an edge of {at}"));
    match tree.next(at, i) {
        TableNext::Node(next) => next,
        TableNext::End(_) => panic!("{edge:?} ends the hand"),
    }
}

/// A node's raises in the tree's order (the last is the all-in on this table's menu).
fn raises_at(bp: &TableBlueprint<Category>, at: u32) -> Vec<Action> {
    bp.game()
        .tree()
        .actions(at)
        .filter(|a| matches!(a, Action::RaiseTo(_)))
        .collect()
}

#[test]
fn a_real_all_in_of_any_size_is_still_the_menus_all_in() {
    // On the three-seat table at 40 big blinds (menu: a 3 times open or all in, then all in;
    // three quarters of the pot or all in on the flop), a real all-in is the menu's all-in
    // whatever its size, with every rule: the whole stack, a stack deeper than the tree's, a
    // shove of 2.5 big blinds (under the menu's open), one under a full raise, and on the
    // flop 4 big blinds into 6.5 (under the menu's three quarters of the pot). The seat that
    // faces it is answered from the same decision point, with the same play, by every rule.
    let n = 3;
    let solver = table_trained(n, 40, if cfg!(debug_assertions) { 300 } else { 3_000 });
    let bps = three_readings(|| table_play(&solver));
    use Action::*;
    let cases: [(&[u32], &[Action], Action); 6] = [
        (&[4_000, 4_000, 4_000], &[], RaiseTo(4_000)),
        (&[6_000, 4_000, 4_000], &[], RaiseTo(6_000)),
        (&[250, 4_000, 4_000], &[], RaiseTo(250)),
        (&[150, 4_000, 4_000], &[], RaiseTo(150)),
        (
            &[4_000, 4_000, 700],
            &[RaiseTo(300), Fold, Call],
            RaiseTo(400),
        ),
        (&[4_000, 700, 4_000], &[Call, Call, Check], RaiseTo(600)),
    ];
    let mut rng = Rng::new(41);
    for (stacks, before, shove) in cases {
        let (mut real, hole) = table_with(stacks, &mut rng);
        for &a in before {
            real.apply(a).unwrap();
        }
        assert_eq!(
            real.legal_actions().raise.map(|r| RaiseTo(r.max_to)),
            Some(shove),
            "{stacks:?}: the case's shove is all in"
        );
        let i = real.history().len();
        real.apply(shove).unwrap();
        let public = PublicState::new(&real);
        let seat = real.current_player().unwrap();
        let first = bps[0].reading(&public);
        let play = probs_of(&bps[0], &real, hole[seat]);
        assert!(
            first.0.is_some(),
            "{stacks:?}: off the tree after the shove"
        );
        for bp in &bps {
            let (node, line) = bp.reading(&public);
            let (all_in, raises) = at_step(bp, &line, i);
            assert!(
                all_in && raises > 1,
                "{stacks:?}, {:?}: {line:?}",
                bp.read_rules()
            );
            assert_eq!((node, line), first.clone());
            assert_eq!(probs_of(bp, &real, hole[seat]).as_slice(), play.as_slice());
        }
    }
}

#[test]
fn never_all_in_leaves_the_blueprints_own_play_alone() {
    // Every seat plays the blueprint read with `never_all_in` (and with `near_all_in`), so
    // every raise is the blueprint's own: a menu raise turned into chips, or its all-in. The
    // rules only read raises, so at every decision the reading and play are the default's,
    // bit for bit, the blueprint's own shoves included, at the tree's depth and deeper.
    let n = 3;
    let solver = table_trained(n, 40, if cfg!(debug_assertions) { 300 } else { 3_000 });
    let [default, never, near] = three_readings(|| table_play(&solver));
    let mut rng = Rng::new(43);
    let (mut decisions, mut on_tree, mut can_shove, mut shoves) = (0, 0, 0, 0);
    for hand in 0..300 {
        let cards = deal(&mut rng, 2 * n + 5);
        let hole: Vec<[Card; 2]> = (0..n).map(|k| [cards[2 * k], cards[2 * k + 1]]).collect();
        let board: [Card; 5] = cards[2 * n..].try_into().unwrap();
        let stack = [4_000, 6_000][hand % 2];
        let button = hand % n;
        let mut real = real_table(stack, button, &hole, board);
        while let Some(seat) = real.current_player() {
            let public = PublicState::new(&real);
            let mine = hole[(seat + n - button) % n];
            let reading = default.reading(&public);
            let play = probs_of(&default, &real, mine);
            for bp in [&never, &near] {
                assert_eq!(bp.reading(&public), reading, "{:?}", bp.read_rules());
                assert_eq!(probs_of(bp, &real, mine).as_slice(), play.as_slice());
            }
            let all_in = real
                .legal_actions()
                .raise
                .map(|r| Action::RaiseTo(r.max_to));
            if play
                .as_slice()
                .iter()
                .any(|&(a, p)| Some(a) == all_in && p > 0.0)
            {
                can_shove += 1;
            }
            let weights: Vec<f64> = play.as_slice().iter().map(|x| x.1).collect();
            let action = play.as_slice()[rng.sample(&weights)].0;
            shoves += (Some(action) == all_in) as usize;
            on_tree += reading.0.is_some() as usize;
            decisions += 1;
            real.apply(action).unwrap();
        }
    }
    assert!(
        decisions > 1_000 && on_tree > 1_000 && can_shove > 300 && shoves > 30,
        "{decisions} {on_tree} {can_shove} {shoves}"
    );
}

#[test]
fn a_near_all_in_raise_is_the_largest_other_raise_with_never_all_in_and_all_in_with_near_all_in() {
    // What the near-all-in edge maps to. Before the flop, the button raises to 99, 98.75,
    // 90, 75 and 50% of its 40 big blinds, and to 4 big blinds. By default each is read as
    // the 3 times open or the all-in by the pseudo-harmonic mapping (the all-in at least 98%
    // of the time for the first three, and 20% for 4 big blinds, G4's misread). With
    // `never_all_in` each is the open, the near all-ins included: the hand goes on as if the
    // raiser had 37 big blinds behind. With `near_all_in` too, the raises that commit the
    // raiser (at most a quarter of the pot behind once called: 75% and up here) are the
    // all-in, and the small blind facing one answers as it answers a real all-in; the others
    // are the open, as with `never_all_in`.
    let n = 3;
    let solver = table_trained(n, 40, if cfg!(debug_assertions) { 300 } else { 3_000 });
    let [default, never, near] = three_readings(|| table_play(&solver));
    use Action::*;
    let (open, all_in) = (
        child(&default, 0, RaiseTo(300)),
        child(&default, 0, RaiseTo(4_000)),
    );
    let mut rng = Rng::new(47);
    let (start, hole) = table_with(&[4_000; 3], &mut rng);
    let x = |to| pot_fraction(&start, to);
    for (to, committed) in [
        (3_960, true),
        (3_950, true),
        (3_600, true),
        (3_000, true),
        (2_000, false),
        (400, false),
    ] {
        assert_eq!(commits(&start, to), committed, "{to}");
        let mut real = start.clone();
        real.apply(RaiseTo(to)).unwrap();
        let public = PublicState::new(&real);
        let p_open = pseudo_harmonic(x(300), x(4_000), x(to));
        let got = default.decision_points_mapped(&public);
        assert_eq!(got.len(), 2, "{to}: {got:?}");
        assert_eq!((got[0].0, got[1].0), (open, all_in));
        assert!((got[0].1 - p_open).abs() < 1e-12 && (got[1].1 - (1.0 - p_open)).abs() < 1e-12);
        if to >= 3_600 {
            assert!(1.0 - p_open > 0.98, "{to}: {p_open}");
        }
        assert_eq!(
            never.decision_points_mapped(&public),
            vec![(open, 1.0)],
            "{to}"
        );
        let read_as = if committed { all_in } else { open };
        assert_eq!(
            near.decision_points_mapped(&public),
            vec![(read_as, 1.0)],
            "{to}"
        );
        assert_eq!(near.decision_point(&public), Some(read_as));
        // The small blind's answer: the stored strategy of the decision point read, its
        // all-in edge (where it has one) a real all-in.
        let bucket = Category.bucket(hole[1], &[]);
        for (bp, at) in [(&never, open), (&near, read_as)] {
            let stored = bp.strategy(at, bucket);
            let edges: Vec<Action> = bp.game().tree().actions(at).collect();
            let got = probs_of(bp, &real, hole[1]);
            for (edge, p) in edges.iter().zip(&stored) {
                let real_action = match edge {
                    RaiseTo(_) => RaiseTo(4_000),
                    &a => a,
                };
                let played = got.as_slice().iter().find(|x| x.0 == real_action);
                assert_eq!(played.map(|x| x.1).unwrap_or(0.0), *p, "{to}: {edge:?}");
            }
        }
    }

    // On the flop of a raised pot (6.5 big blinds, 37 behind; menu: three quarters of the pot
    // or all in), the button's bet of 35 big blinds commits it and is above the menu's bet:
    // the all-in with `near_all_in`, the three quarters with `never_all_in`. A bet of 20 big
    // blinds doesn't commit it: the three quarters with both. And a bet that commits the
    // raiser but is under the menu's bet (4 big blinds of the 7 a short button has left) is
    // the menu's bet with every rule: the rule only takes the all-in's place where
    // `never_all_in` would read the largest other raise.
    let flop = child(
        &default,
        child(
            &default,
            child(&default, child(&default, 0, RaiseTo(300)), Fold),
            Call,
        ),
        Check,
    );
    let raises = raises_at(&default, flop);
    let (bet, shove) = (raises[raises.len() - 2], raises[raises.len() - 1]);
    let (at_bet, at_shove) = (child(&default, flop, bet), child(&default, flop, shove));
    for (stacks, to, read_as) in [
        ([4_000, 4_000, 4_000], 3_500, (at_bet, at_shove)),
        ([4_000, 4_000, 4_000], 2_000, (at_bet, at_bet)),
        ([1_000, 4_000, 4_000], 400, (at_bet, at_bet)),
    ] {
        let (mut real, _) = table_with(&stacks, &mut rng);
        for a in [RaiseTo(300), Fold, Call, Check] {
            real.apply(a).unwrap();
        }
        assert_eq!(commits(&real, to), to != 2_000, "{stacks:?} {to}");
        real.apply(RaiseTo(to)).unwrap();
        let public = PublicState::new(&real);
        assert_eq!(
            never.decision_points_mapped(&public),
            vec![(read_as.0, 1.0)],
            "{to}"
        );
        assert_eq!(
            near.decision_points_mapped(&public),
            vec![(read_as.1, 1.0)],
            "{to}"
        );
    }
}

#[test]
fn near_all_in_changes_the_reading_only_where_a_raise_commits_the_raiser() {
    // Random hands with raises of any size (as the `never_all_in` test above): against
    // `never_all_in` alone, `near_all_in` changes nothing until the first raise it reads as
    // the menu's all-in; that raise isn't all in, commits the raiser and is above the menu's
    // other raises, and `never_all_in` read it as another raise. With the rule, no raise that
    // doesn't commit its raiser is ever read as the all-in where the menu has another raise,
    // and play and the range reading agree.
    let n = 3;
    let solver = table_trained(n, 40, if cfg!(debug_assertions) { 300 } else { 3_000 });
    let [_, never, near] = three_readings(|| table_play(&solver));
    let mut rng = Rng::new(53);
    let (mut same, mut changed, mut kept) = (0, 0, 0);
    for hand in 0..400 {
        let cards = deal(&mut rng, 2 * n + 5);
        let hole: Vec<[Card; 2]> = (0..n).map(|k| [cards[2 * k], cards[2 * k + 1]]).collect();
        let board: [Card; 5] = cards[2 * n..].try_into().unwrap();
        let stack = [4_000, 6_000][hand % 2];
        let button = hand % n;
        let mut real = real_table(stack, button, &hole, board);
        // The real state before each move, and whether each raise was all in.
        let mut before: Vec<State> = Vec::new();
        while let Some(seat) = real.current_player() {
            let public = PublicState::new(&real);
            let (node_a, line_a) = never.reading(&public);
            let (node_b, line_b) = near.reading(&public);
            let mine = hole[(seat + n - button) % n];
            match line_a.iter().zip(&line_b).position(|(x, y)| x != y) {
                None => {
                    assert_eq!((node_a, &line_a), (node_b, &line_b));
                    let (a, b) = (probs_of(&never, &real, mine), probs_of(&near, &real, mine));
                    assert_eq!(a.as_slice(), b.as_slice());
                    same += 1;
                }
                Some(i) => {
                    let Action::RaiseTo(to) = real.history()[i].action else {
                        panic!(
                            "the first difference isn't a raise: {:?}",
                            real.history()[i]
                        );
                    };
                    let at = &before[i];
                    assert_ne!(at.legal_actions().raise.map(|r| r.max_to), Some(to));
                    assert!(
                        commits(at, to),
                        "step {i}: a raise to {to} that doesn't commit"
                    );
                    let (all_in, raises) = at_step(&never, &line_a, i);
                    assert!(!all_in && raises > 1, "{line_a:?}");
                    let (all_in, _) = at_step(&near, &line_b, i);
                    assert!(all_in, "{line_b:?}");
                    changed += 1;
                }
            }
            // No raise that keeps its raiser uncommitted is read as the all-in where the menu
            // had another raise.
            for (i, m) in real.history().iter().enumerate().take(line_b.len()) {
                if let Action::RaiseTo(to) = m.action {
                    let (all_in, raises) = at_step(&near, &line_b, i);
                    let real_all_in = before[i].legal_actions().raise.map(|r| r.max_to) == Some(to);
                    if all_in && raises > 1 && !real_all_in {
                        assert!(commits(&before[i], to), "step {i} of {line_b:?}");
                        kept += 1;
                    }
                }
            }
            let got = probs_of(&near, &real, mine);
            for &(a, p) in got.as_slice() {
                let mut range = [0.0];
                near.action_prob_for_range(&public, a, &[mine], &mut range);
                assert!((range[0] - p).abs() < 1e-12, "{a:?}");
            }
            let action = random_action(&real, &mut rng);
            before.push(real.clone());
            real.apply(action).unwrap();
        }
    }
    assert!(
        same > 1_000 && changed > 20 && kept > 20,
        "{same} {changed} {kept}"
    );
}

#[test]
fn multiway_raise_all_in_misreads_only_others_raises_of_a_bet_in_pots_of_three() {
    // Three seats at 40 big blinds, a pot-size raise of a bet on the flop's menu. Button opens
    // to 3 big blinds, both blinds call: 900 in the pot, the small blind bets 675.
    use Size::*;
    let menus = TableMenus::from_menus(&Menus {
        streets: [
            vec![vec![Times(3.0), AllIn], vec![AllIn]],
            vec![vec![Pot(0.75), AllIn], vec![Pot(1.0), AllIn], vec![AllIn]],
            vec![vec![AllIn]],
            vec![vec![AllIn]],
        ],
        limp: true,
    });
    let game = || TableGame::new(3, 40, &menus, Category, 1 << 22).unwrap();
    let mut solver = Mccfr::new(game(), MccfrConfig::new(Sampling::External, 5));
    solver.run(50);
    let bp = |multiway_raise_all_in| {
        let file = StrategyFile::from_table_solver(&solver, None, None, 0.0).file;
        TableBlueprint::new(game(), file)
            .unwrap()
            .with_read_rules(ReadRules {
                never_all_in: true,
                near_all_in: true,
                multiway_raise_all_in,
                ..ReadRules::default()
            })
    };
    let (off, on) = (bp(false), bp(true));
    assert_eq!(
        ReadRules::parse(&on.read_rules().name()).unwrap(),
        on.read_rules()
    );
    let mut rng = Rng::new(3);
    let line = |actions: &[Action], rng: &mut Rng| {
        let (mut real, _) = table_with(&[4_000; 3], rng);
        for &a in actions {
            real.apply(a).unwrap();
        }
        real
    };
    let read = |bp: &TableBlueprint<Category>, real: &State, i: usize| {
        let public = PublicState::new(real);
        let mapped = bp.decision_points_mapped(&public);
        let (node, line) = bp.reading(&public);
        assert_eq!(mapped, vec![(node.unwrap(), 1.0)]);
        line[i].1
    };
    use Action::*;
    let flop = [RaiseTo(300), Call, Call, RaiseTo(675)];
    let shove = RaiseTo(3_700);
    // The pot-size raise: 675 to call, 1,575 + 675 more.
    let raise = RaiseTo(2_925);
    let with = |more: &[Action]| [&flop[..], more].concat();

    // The first bet is read alike.
    let real = line(&flop, &mut rng);
    assert_eq!(read(&on, &real, 3), read(&off, &real, 3));
    assert_eq!(read(&on, &real, 3), RaiseTo(675));
    // Another seat's raise: the pot raise without the rule, all in with it.
    let real = line(&with(&[raise]), &mut rng);
    assert_eq!(read(&off, &real, 4), raise);
    assert_eq!(read(&on, &real, 4), shove);
    // Still so for the bettor once the third seat has folded.
    let real = line(&with(&[raise, Fold]), &mut rng);
    assert_eq!(read(&off, &real, 4), raise);
    assert_eq!(read(&on, &real, 4), shove);
    // The raiser itself reads its own raise as it is.
    let real = line(&with(&[raise, Fold, shove]), &mut rng);
    assert_eq!(read(&on, &real, 4), raise);
    assert_eq!(read(&off, &real, 4), raise);
    // With two players left when the raise is made, nothing changes.
    let heads_up = [RaiseTo(300), Fold, Call, RaiseTo(488)];
    let real = line(&heads_up, &mut rng);
    let to = real.legal_actions().raise.unwrap().min_to + 700;
    let real = line(&[&heads_up[..], &[RaiseTo(to)]].concat(), &mut rng);
    assert_eq!(
        off.reading(&PublicState::new(&real)),
        on.reading(&PublicState::new(&real))
    );
}

/// `nearest`: a raise between two of the menu's is always the likelier reading, whatever the draws; the rest of the reading is the
/// default's.
#[test]
fn nearest_reads_a_raise_as_the_likelier_of_the_two_whatever_the_draw() {
    let n = 3;
    let solver = table_trained(n, 40, if cfg!(debug_assertions) { 300 } else { 3_000 });
    let rules = ReadRules { nearest: true, ..ReadRules::default() };
    assert_eq!((ReadRules::parse("nearest").unwrap(), rules.name()), (rules, "nearest".to_string()));
    let default = table_play(&solver);
    let mut rng = Rng::new(29);
    let (mut by_lot, mut exact) = (0, 0);
    for hand in 0..300 {
        let cards = deal(&mut rng, 2 * n + 5);
        let hole: Vec<[Card; 2]> = (0..n).map(|k| [cards[2 * k], cards[2 * k + 1]]).collect();
        let mut real = real_table(4_000, hand % n, &hole, cards[2 * n..].try_into().unwrap());
        // One raise of any size, then what the next player's decision is read as.
        let raise = real.legal_actions().raise.unwrap();
        real.apply(Action::RaiseTo(raise.min_to + rng.below((raise.max_to - raise.min_to + 1) as usize) as u32)).unwrap();
        let public = PublicState::new(&real);
        let readings = default.decision_points_mapped(&public);
        let likelier = readings.iter().copied().reduce(|a, b| if b.1 > a.1 { b } else { a }).unwrap();
        for seed in 0..8 {
            let nearest = table_play(&solver).with_read_rules(rules).with_translation_seed(seed);
            assert_eq!(nearest.decision_point(&public), Some(likelier.0));
            assert_eq!(nearest.decision_points_mapped(&public), vec![(likelier.0, 1.0)]);
        }
        if readings.len() == 2 { by_lot += 1 } else { exact += 1 }
    }
    assert!(by_lot > 100, "{by_lot} raises read by lot, {exact} not");
}

/// `coin-N`: the draw that reads a raise between two of the menu's belongs to whoever knows the number. Without one it is the old public draw to the
/// letter, one number always reads one hand the same way, two numbers read it apart, and over many numbers each reading comes as often as the
/// mapping says. What is told by both readings doesn't change.
#[test]
fn a_private_coin_reads_odd_raises_by_its_own_fair_draws() {
    let n = 3;
    let solver = table_trained(n, 40, if cfg!(debug_assertions) { 300 } else { 3_000 });
    let ours = "never-all-in+near-all-in+tiny-first+coin-907";
    assert_eq!(ReadRules::parse(ours).unwrap().name(), ours);
    assert_eq!(ReadRules::parse("coin-907").unwrap(), ReadRules { coin: 907, ..ReadRules::default() });
    for wrong in ["coin", "coin-", "coin-0", "coin--1", "coin-x", "coin-1.5"] {
        assert!(ReadRules::parse(wrong).is_err_and(|e| e.contains("coin-NUMBER")), "{wrong}");
    }
    let with = |coin| table_play(&solver).with_read_rules(ReadRules { coin, ..ReadRules::default() });
    let (public_coin, old) = (table_play(&solver), table_play(&solver).with_translation_seed(0x5053_5441_424C_4550));
    let (a, again, b) = (with(907), with(907), with(908));
    let many: Vec<_> = (1..=400).map(with).collect();
    let mut rng = Rng::new(37);
    let (mut odd, mut apart, mut from_old) = (0, 0, 0);
    let (mut lower, mut said, mut spread) = (0.0, 0.0, 0.0);
    for hand in 0..300 {
        let cards = deal(&mut rng, 2 * n + 5);
        let hole: Vec<[Card; 2]> = (0..n).map(|k| [cards[2 * k], cards[2 * k + 1]]).collect();
        let mut real = real_table(4_000, hand % n, &hole, cards[2 * n..].try_into().unwrap());
        let raise = real.legal_actions().raise.unwrap();
        real.apply(Action::RaiseTo(raise.min_to + rng.below((raise.max_to - raise.min_to + 1) as usize) as u32)).unwrap();
        let public = PublicState::new(&real);
        let readings = public_coin.decision_points_mapped(&public);
        assert_eq!(public_coin.reading(&public), old.reading(&public));
        assert_eq!(a.reading(&public), again.reading(&public));
        assert_eq!(a.decision_points_mapped(&public), readings);
        let point = a.decision_point(&public);
        if readings.len() == 1 {
            assert_eq!((point, b.decision_point(&public)), (Some(readings[0].0), Some(readings[0].0)));
            continue;
        }
        odd += 1;
        assert!(readings.iter().any(|r| Some(r.0) == point));
        apart += usize::from(point != b.decision_point(&public));
        from_old += usize::from(point != public_coin.decision_point(&public));
        lower += many.iter().filter(|m| m.decision_point(&public) == Some(readings[0].0)).count() as f64;
        said += 400.0 * readings[0].1;
        spread += 400.0 * readings[0].1 * (1.0 - readings[0].1);
    }
    assert!(odd > 100 && apart > odd / 10 && from_old > odd / 10, "{odd} odd raises, {apart} read apart by two coins, {from_old} not as the public one");
    assert!((lower - said).abs() < 4.0 * f64::sqrt(spread), "the lower reading came {lower} times, {said} are its share, ± {}", f64::sqrt(spread));
}

/// `tiny_check`: a tiny first bet after the flop is answered as a check would be, a raise where a bet was, a call where a check was, never a
/// fold; it is the menu's smallest bet as ever where a check would end the street and once somebody has folded to it; and a hand
/// without such a bet is read as without the rule.
#[test]
fn tiny_check_answers_a_tiny_bet_as_a_check() {
    let n = 3;
    let solver = table_trained(n, 40, if cfg!(debug_assertions) { 300 } else { 3_000 });
    let rules = ReadRules { tiny_check: true, ..ReadRules::default() };
    assert_eq!((ReadRules::parse("tiny-check").unwrap(), rules.name()), (rules, "tiny-check".to_string()));
    let (off, on) = (table_play(&solver), table_play(&solver).with_read_rules(rules));
    let mut rng = Rng::new(31);
    let (mut answered, mut raised, mut last_to_act, mut after_a_fold, mut others) = (0, 0, 0, 0, 0);
    for hand in 0..400 {
        let cards = deal(&mut rng, 2 * n + 5);
        let hole: Vec<[Card; 2]> = (0..n).map(|k| [cards[2 * k], cards[2 * k + 1]]).collect();
        let mut flop = real_table(4_000, hand % n, &hole, cards[2 * n..].try_into().unwrap());
        // Everybody in for a raise, so that the least bet is tiny.
        let raise = flop.legal_actions().raise.unwrap();
        for action in [Action::RaiseTo(raise.min_to + 100), Action::Call, Action::Call] {
            flop.apply(action).unwrap();
        }
        let same = |state: &State| {
            let public = PublicState::new(state);
            assert_eq!(off.reading(&public), on.reading(&public));
            assert_eq!(off.decision_points_mapped(&public), on.decision_points_mapped(&public));
        };
        let and = |state: &State, action: Action| {
            let mut then = state.clone();
            then.apply(action).unwrap();
            then
        };
        same(&flop);
        let least = Action::RaiseTo(flop.legal_actions().raise.unwrap().min_to);
        let (checked, bet) = (and(&flop, Action::Check), and(&flop, least));
        let public = PublicState::new(&bet);
        assert_eq!(on.reading(&public), on.reading(&PublicState::new(&checked)));
        assert_ne!(on.reading(&public), off.reading(&public));
        let at = on.decision_point(&public).unwrap();
        assert_eq!(on.decision_points_mapped(&public), vec![(at, 1.0)]);
        let hole = bet.hole_cards(bet.current_player().unwrap());
        let (after_check, after_bet) = (probs_of(&on, &checked, hole), probs_of(&on, &bet, hole));
        assert_eq!(after_bet.prob(Action::Fold), 0.0);
        assert!((after_bet.prob(Action::Call) - after_check.prob(Action::Check)).abs() < 1e-12);
        answered += 1;
        // The next one raises: a bet after a check, for everybody who comes after.
        let bets = |s: &State, share: f64| {
            let to = s.max_bet() as f64 + share * (s.pot() + s.max_bet() - s.bets()[s.current_player().unwrap()]) as f64;
            Action::RaiseTo(to.round() as u32)
        };
        let half = |s: &State| and(s, bets(s, 0.5));
        if half(&bet).current_player() == half(&checked).current_player() {
            let (a, b) = (on.reading(&PublicState::new(&half(&bet))).1, on.reading(&PublicState::new(&half(&checked))).1);
            assert_eq!(a.last().unwrap().0, b.last().unwrap().0);
            assert_eq!(a[..a.len() - 1], b[..b.len() - 1]);
            assert!(on.decision_point(&PublicState::new(&half(&bet))).is_some());
            raised += 1;
        }
        // Checked to the last one: a check would end the street, so their tiny bet is a bet.
        let last = and(&checked, Action::Check);
        same(&and(&last, least));
        last_to_act += 1;
        // Somebody has folded to it.
        same(&and(&bet, Action::Fold));
        after_a_fold += 1;
        // A bet of half the pot isn't tiny.
        same(&half(&flop));
        others += 1;
    }
    assert!([answered, raised, last_to_act, after_a_fold, others].iter().all(|&n| n > 100));
}

/// `tiny_check` never leaves the tree where the hand stays on it without the rule: random hands with tiny bets in every position, checks
/// before them, and calls, folds and raises behind them. A tiny bet that everybody called is a street that was checked, whoever made
/// it. `small_folds` and `tiny_folds` change no reading, and in the answers only folds to small bets, for one hand as for a range.
#[test]
fn the_small_bet_rules_keep_the_hand_on_the_tree_and_change_only_what_they_say() {
    for n in [2, 3] {
        let solver = table_trained(n, 40, if cfg!(debug_assertions) { 300 } else { 3_000 });
        let with = |words: &str| table_play(&solver).with_read_rules(ReadRules::parse(words).unwrap());
        let (off, check, both, folds) = (table_play(&solver), with("tiny-check"), with("small-bets"), with("small-folds"));
        let (tiny, tiny_only, first_only) = (with("tiny-bets"), with("tiny-folds"), with("tiny-first-folds"));
        let mut rng = Rng::new(37 + n as u64);
        let (mut otherwise, mut called_around, mut cut, mut not_tiny) = (0, 0, 0, 0);
        for hand in 0..3_000 {
            let cards = deal(&mut rng, 2 * n + 5);
            let hole: Vec<[Card; 2]> = (0..n).map(|k| [cards[2 * k], cards[2 * k + 1]]).collect();
            let mut real = real_table(4_000, hand % n, &hole, cards[2 * n..].try_into().unwrap());
            // The same hand with every tiny bet of a finished street that was only called played as a check.
            let mut quiet = Some(real.clone());
            let mut street: Vec<Action> = Vec::new();
            while !real.is_terminal() {
                let public = PublicState::new(&real);
                assert_eq!(folds.reading(&public), off.reading(&public));
                assert_eq!(both.reading(&public), check.reading(&public));
                assert_eq!(tiny.reading(&public), check.reading(&public));
                if off.decision_point(&public).is_some() {
                    let at = check.decision_point(&public);
                    assert!(at.is_some(), "left the tree: {:?}", public.history());
                    assert!(check.decision_points_mapped(&public).iter().any(|r| Some(r.0) == at));
                    otherwise += (check.reading(&public) != off.reading(&public)) as usize;
                }
                if let (true, Some(quiet)) = (street.is_empty(), &quiet) {
                    if quiet.history() != real.history() && real.street() != nlhe::Street::Preflop {
                        assert_eq!(check.reading(&public), off.reading(&PublicState::new(quiet)));
                        called_around += 1;
                    }
                }
                // The answers with fewer folds.
                let hole = real.hole_cards(real.current_player().unwrap());
                let left = |rule: &TableBlueprint<Category>| probs_of(rule, &real, hole).prob(Action::Fold);
                // Only tiny ones: the same cut as for all small bets, or none.
                assert!(left(&tiny_only) == left(&folds) || left(&tiny_only) == left(&off));
                not_tiny += (left(&tiny_only) != left(&folds)) as usize;
                // And only a street's first bet: a raise changes nothing.
                let raised = real.history().iter().filter(|m| m.street == real.street() && matches!(m.action, Action::RaiseTo(_))).count() > 1;
                assert_eq!(left(&first_only), if raised { left(&off) } else { left(&tiny_only) });
                for (rule, base) in [(&folds, &off), (&both, &check), (&tiny, &check), (&tiny_only, &off), (&first_only, &off)] {
                    let (a, b) = (probs_of(base, &real, hole), probs_of(rule, &real, hole));
                    let moved = a.prob(Action::Fold) - b.prob(Action::Fold);
                    assert!((-1e-12..).contains(&moved));
                    cut += (moved > 0.0) as usize;
                    for &(action, p) in a.as_slice() {
                        let expected = p + if action == Action::Fold { -moved } else if action == Action::Call { moved } else { 0.0 };
                        assert!((b.prob(action) - expected).abs() < 1e-9, "{action:?}");
                        let (mut one, mut mapped) = ([0.0], [0.0]);
                        rule.action_prob_for_range(&public, action, &[hole], &mut one);
                        rule.mapped_action_prob_for_range(&public, action, &[hole], &mut mapped);
                        assert!((one[0] - b.prob(action)).abs() < 1e-3 && (mapped[0] - one[0]).abs() < 1e-9, "{action:?}: {one:?} {mapped:?} {}", b.prob(action));
                    }
                }
                let legal = real.legal_actions();
                let passive = if legal.check { Action::Check } else { Action::Call };
                let action = match (legal.raise, rng.below(12)) {
                    // Large pots, so that the least bet is tiny.
                    (Some(r), 0..=5) if real.street() == nlhe::Street::Preflop && real.max_bet() == 100 => Action::RaiseTo(r.min_to + 400),
                    (Some(r), 0..=2) if real.street() != nlhe::Street::Preflop => Action::RaiseTo(r.min_to),
                    (Some(r), 3) => Action::RaiseTo((r.min_to + real.pot()).min(r.max_to)),
                    (_, 4) if legal.fold => Action::Fold,
                    _ => passive,
                };
                let before = (real.street(), real.pot());
                real.apply(action).unwrap();
                street.push(action);
                if real.is_terminal() || real.street() != before.0 {
                    let bets = street.iter().filter(|a| matches!(a, Action::RaiseTo(_))).count();
                    let plain = bets == 0 || before.0 == nlhe::Street::Preflop;
                    let first = street.iter().position(|a| matches!(a, Action::RaiseTo(_))).unwrap_or(0);
                    // A tenth of the pot before the bet is surely tiny.
                    let tiny = bets == 1 && !street.contains(&Action::Fold) && matches!(street[first], Action::RaiseTo(to) if to * 10 <= before.1 - to * (street.len() - first - 1) as u32);
                    let moves: Vec<Action> = match (plain, tiny) {
                        (true, _) => street.clone(),
                        (false, true) => vec![Action::Check; first + 1 + street[first + 1..].len() - first],
                        _ => Vec::new(),
                    };
                    quiet = quiet.filter(|_| !moves.is_empty()).and_then(|mut q| moves.iter().all(|&a| q.apply(a).is_ok()).then_some(q));
                    street.clear();
                }
            }
        }
        assert!([otherwise, called_around, cut, not_tiny].iter().all(|&k| k > 300), "{otherwise} {called_around} {cut} {not_tiny}");
    }
}

#[test]
fn the_small_bet_rules_have_names() {
    for words in ["tiny-check", "tiny-folds", "small-folds", "tiny-bets", "small-bets", "tiny-first-folds", "tiny-first", "small-folds+tiny-folds", "small-bets+tiny-folds", "never-all-in+near-all-in+tiny-bets", "tiny-first+small-folds-many", "never-all-in+near-all-in+tiny-first+small-folds-many+big-between", "never-all-in+near-all-in+tiny-first+small-fifth", "tiny-first+small-fifth+coin-7"] {
        assert_eq!(ReadRules::parse(words).unwrap().name(), words);
    }
    assert_eq!(ReadRules::parse("tiny-check+tiny-folds").unwrap().name(), "tiny-bets");
    assert_eq!(ReadRules::parse("tiny-check+small-folds").unwrap().name(), "small-bets");
}

/// How much of the folds is left: what a bettor or raiser needs to break even against the menu's smallest, over what the least bet
/// needs. A raiser risks the call too.
#[test]
fn the_folds_are_cut_to_what_the_price_of_the_bet_deserves() {
    let solver = table_trained(2, 40, if cfg!(debug_assertions) { 300 } else { 3_000 });
    let (off, on) = (table_play(&solver), table_play(&solver).with_read_rules(ReadRules::parse("small-folds").unwrap()));
    let mut rng = Rng::new(41);
    let (mut bets, mut raises) = (0, 0);
    for hand in 0..400 {
        let cards = deal(&mut rng, 9);
        let hole: Vec<[Card; 2]> = (0..2).map(|k| [cards[2 * k], cards[2 * k + 1]]).collect();
        let mut real = real_table(4_000, hand % 2, &hole, cards[4..].try_into().unwrap());
        for action in [Action::RaiseTo(500), Action::Call] {
            real.apply(action).unwrap();
        }
        // The least bet, and over a bet of half the pot the least raise. What the bettor risks, and what lies there before it.
        for (first, risk, there) in [(None, 100.0, 1_000.0), (Some(Action::RaiseTo(500)), 1_000.0, 1_500.0)] {
            let mut before = real.clone();
            first.map(|a| before.apply(a).unwrap());
            let legal = before.legal_actions().raise.unwrap();
            // The menu's smallest as a share of the pot in the tree; it may have none there. In this small tree the only raise is all in.
            let (at, abs, _) = off.walk(&PublicState::new(&before));
            // The hand may be over in the tree: a raise before the flop was read as all in.
            let Some(at) = at else { continue };
            let sizes = off.game().tree().actions(at).filter_map(|a| if let Action::RaiseTo(to) = a { Some(pot_fraction(&abs, to)) } else { None });
            let smallest = sizes.fold(f64::INFINITY, f64::min);
            assert_eq!(legal.min_to as f64, risk);
            let mut then = before.clone();
            then.apply(Action::RaiseTo(legal.min_to)).unwrap();
            let hole = then.hole_cards(then.current_player().unwrap());
            let (a, b) = (probs_of(&off, &then, hole).prob(Action::Fold), probs_of(&on, &then, hole).prob(Action::Fold));
            if a == 0.0 || !smallest.is_finite() {
                continue;
            }
            let even = |risk: f64| risk / (risk + there);
            // What the bettor would risk with the menu's smallest: the call and that share of the pot after it.
            let call = before.max_bet() as f64;
            let left = even(risk) / even(call + smallest * (there + call));
            assert!((b / a - left).abs() < 2e-3, "{first:?}: {} left, not {left}", b / a);
            if first.is_some() { raises += 1 } else { bets += 1 }
        }
    }
    assert!(bets > 50 && raises > 50, "{bets} {raises}");
}

/// `small-fifth`: where the menu has only all-in left to raise to before the flop, a small raise is folded to as its price deserves, and the hand goes on after the call. In this small
/// tree that is so after one raise; in ours after four.
#[test]
fn a_small_raise_is_not_all_in_where_the_menu_has_nothing_else() {
    let solver = table_trained(2, 40, if cfg!(debug_assertions) { 300 } else { 3_000 });
    let (off, on) = (table_play(&solver), table_play(&solver).with_read_rules(ReadRules::parse("small-fifth").unwrap()));
    let tree = off.game().tree();
    let only_all_in = |at: u32, abs: &State| {
        let raises: Vec<u32> = tree.actions(at).filter_map(|a| if let Action::RaiseTo(to) = a { Some(to) } else { None }).collect();
        raises.len() == 1 && abs.legal_actions().raise.map(|r| r.max_to) == Some(raises[0])
    };
    let mut rng = Rng::new(43);
    let (mut small, mut big, mut others, mut after) = (0, 0, 0, 0);
    for hand in 0..3_000 {
        let cards = deal(&mut rng, 9);
        let hole: Vec<[Card; 2]> = (0..2).map(|k| [cards[2 * k], cards[2 * k + 1]]).collect();
        let mut real = real_table(4_000, hand % 2, &hole, cards[4..].try_into().unwrap());
        // Some raises before the flop, then whatever comes.
        let (mut read_small, mut same, mut left) = (false, true, 1.0);
        let mut tried = false;
        while !real.is_terminal() {
            let seat = real.current_player().unwrap();
            let public = PublicState::new(&real);
            let (here, there) = (off.decision_point(&public), on.decision_point(&public));
            if same {
                assert_eq!(here, there, "{:?}", real.history());
                let hole = real.hole_cards(seat);
                let (a, b) = (probs_of(&off, &real, hole), probs_of(&on, &real, hole));
                match real.history().last() {
                    // It stands: what is left of the folds is what the price of this raise deserves over what an all-in deserves. The rest is called.
                    Some(m) if read_small && m.street == real.street() => {
                        assert!((b.prob(Action::Fold) - left * a.prob(Action::Fold)).abs() < 1e-9 && left < 1.0, "{left}: {} and {}", a.prob(Action::Fold), b.prob(Action::Fold));
                        assert!((a.prob(Action::Call) + a.prob(Action::Fold) - b.prob(Action::Call) - b.prob(Action::Fold)).abs() < 1e-9);
                        small += 1;
                    }
                    _ => {
                        assert_eq!(a.as_slice(), b.as_slice(), "{:?}", real.history());
                        others += 1;
                    }
                }
                // After the call the old reading has no more to say, and the new one has both with chips behind.
            } else {
                assert!(here.is_none(), "off the tree for good without the rule");
                let (at, abs, _) = on.walk(&public);
                let at = at.expect("on the tree with it");
                assert!(abs.pot() < real.pot(), "read as the smaller pot of a call");
                // The readings of ranges go the same way. (The menu's own first raise is a rounded one and may be read as the next by a tiny chance, in the old reading too.)
                let mapped = on.decision_points_mapped(&public);
                assert!(tree.node(at).street == real.street() && mapped.iter().any(|m| m.0 == at && m.1 > 0.99), "{mapped:?}");
                assert!(off.decision_points_mapped(&public).is_empty());
                after += 1;
            }
            let walk = off.walk(&public);
            let action = if real.street() == nlhe::Street::Preflop && !tried && walk.0.is_some_and(|at| only_all_in(at, &walk.1)) {
                let raise = real.legal_actions().raise.unwrap();
                let to = [raise.min_to, raise.min_to + rng.below(300) as u32, raise.min_to + rng.below((raise.max_to - raise.min_to + 1) as usize) as u32][rng.below(3)];
                let (x, s) = (pot_fraction(&real, to), pot_fraction(&walk.1, walk.1.legal_actions().raise.unwrap().max_to));
                // The mapping's middle between a call and the all-in.
                read_small = to < raise.max_to && x < 0.5 * s / (1.0 + 0.5 * s);
                tried = true;
                big += !read_small as u32;
                // What the raiser risks to win what lies there, and what he would risk all in: the call, and the share of the pot after it.
                let (there, call) = (real.pot() as f64, (real.max_bet() - real.bets()[seat]) as f64);
                let even = |share: f64| (call + share * (there + call)) / (call + share * (there + call) + there);
                left = even(x) / even(s);
                Action::RaiseTo(to)
            } else if real.street() == nlhe::Street::Preflop && !tried {
                *off.menu_actions(&public).unwrap().iter().find(|a| matches!(a, Action::RaiseTo(_))).expect("a raise on the menu")
            } else if real.street() == nlhe::Street::Preflop {
                if rng.below(4) == 0 { Action::Fold } else { Action::Call }
            } else if same {
                // The hands that are off the tree in both, or were never small: nothing else to see.
                break;
            } else {
                // The menu's own moves, so that the line stays on the tree.
                let menu = on.menu_actions(&public).unwrap();
                menu[rng.below(menu.len())]
            };
            same &= !(read_small && action == Action::Call);
            real.apply(action).unwrap();
        }
    }
    assert!(small > 300 && big > 300 && others > 300 && after > 300, "{small} {big} {others} {after}");
}

/// A random hand for the two tests below: large pots, so that the least bet is tiny, small bets, and bets over the menu.
fn any_size(real: &State, rng: &mut Rng) -> Action {
    let legal = real.legal_actions();
    let passive = if legal.check { Action::Check } else { Action::Call };
    match (legal.raise, rng.below(12)) {
        (Some(r), 0..=4) if real.street() == nlhe::Street::Preflop && real.max_bet() == 100 => Action::RaiseTo(r.min_to + rng.below(400) as u32),
        (Some(r), 0..=4) if real.street() != nlhe::Street::Preflop => {
            let share = [0.1, 0.3, 0.5, 1.3, 1.8, 2.6][rng.below(6)];
            let pot = real.pot() + real.max_bet() - real.bets()[real.current_player().unwrap()];
            Action::RaiseTo((real.max_bet() + (share * pot as f64) as u32).clamp(r.min_to, r.max_to))
        }
        (_, 5) if legal.fold => Action::Fold,
        _ => passive,
    }
}

/// `small_folds_many`: on a street that three began, also when one of them has folded since, the answers are those of `small_folds`, and everywhere else
/// those of the name without it; the hand is read as without it, and a question about many hands gets play's answers.
#[test]
fn small_folds_many_folds_less_only_on_a_street_that_three_began() {
    let n = 3;
    let solver = table_trained(n, 40, if cfg!(debug_assertions) { 300 } else { 3_000 });
    let with = |words: &str| table_play(&solver).with_read_rules(ReadRules::parse(words).unwrap());
    let (first, all, many) = (with("tiny-first"), with("small-bets"), with("tiny-first+small-folds-many"));
    let mut rng = Rng::new(53);
    let (mut three, mut one_left_since, mut two) = (0, 0, 0);
    for hand in 0..6_000 {
        let cards = deal(&mut rng, 2 * n + 5);
        let hole: Vec<[Card; 2]> = (0..n).map(|k| [cards[2 * k], cards[2 * k + 1]]).collect();
        let mut real = real_table(4_000, hand % n, &hole, cards[2 * n..].try_into().unwrap());
        let mut began = n;
        let mut street = real.street();
        while !real.is_terminal() {
            let left = (0..n).filter(|&s| !real.is_folded(s)).count();
            if real.street() != street {
                (began, street) = (left, real.street());
            }
            let public = PublicState::new(&real);
            assert_eq!(many.reading(&public), first.reading(&public));
            let hole = real.hole_cards(real.current_player().unwrap());
            let other = if began > 2 { &all } else { &first };
            assert_eq!(probs_of(&many, &real, hole).as_slice(), probs_of(other, &real, hole).as_slice());
            let folds = |bp: &TableBlueprint<Category>| probs_of(bp, &real, hole).prob(Action::Fold);
            if folds(&all) != folds(&first) {
                match (began, left) {
                    (2, _) => two += 1,
                    (_, 2) => one_left_since += 1,
                    _ => three += 1,
                }
            }
            for action in [Action::Fold, Action::Call] {
                let (mut a, mut b) = ([0.0], [0.0]);
                many.action_prob_for_range(&public, action, &[hole], &mut a);
                other.action_prob_for_range(&public, action, &[hole], &mut b);
                assert_eq!(a, b);
            }
            let action = any_size(&real, &mut rng);
            real.apply(action).unwrap();
        }
    }
    assert!([three, one_left_since, two].iter().all(|&k| k > 100), "{three} {one_left_since} {two}");
}

/// `big_between`: a bet or raise over the menu's largest that isn't all in is answered between what the file says to that largest one and what it says
/// where the same player has gone all in, with the mapping's shares, also by the second one behind it. For a first bet these shares ask for just the folds
/// that its price deserves. Nothing else changes: not the reading, not any other answer, nothing before the flop, and nothing without `never_all_in`.
#[test]
fn big_between_answers_a_bet_over_the_menu_between_the_largest_and_all_in() {
    use Size::*;
    // The small tree of the other tests, and one with a raise after the flop that isn't all in.
    let raises = Menus { streets: [vec![vec![Times(3.0), AllIn], vec![AllIn]], vec![vec![Pot(0.5), AllIn], vec![Pot(0.5), AllIn], vec![AllIn]], vec![vec![Pot(0.5), AllIn], vec![AllIn]], vec![vec![AllIn]]], limp: true };
    for (n, menus) in [(2, common::table_menus()), (3, common::table_menus()), (3, TableMenus::from_menus(&raises))] {
        let game = || TableGame::new(n, 40, &menus, Category, 1 << 24).unwrap();
        let mut solver = Mccfr::new(game(), MccfrConfig::new(Sampling::External, 5));
        solver.run(if cfg!(debug_assertions) { 300 } else { 3_000 });
        let with = |words: &str| TableBlueprint::new(game(), StrategyFile::from_table_solver(&solver, None, None, 0.0).file).unwrap().with_read_rules(ReadRules::parse(words).unwrap());
        let (off, on) = (with("never-all-in+near-all-in"), with("never-all-in+near-all-in+big-between"));
        let (drawn, drawn_too) = (with("near-all-in"), with("near-all-in+big-between"));
        let mut rng = Rng::new(59 + n as u64);
        let (mut bets, mut raises, mut behind, mut same, mut moved) = (0, 0, 0, 0, 0);
        let raise = |bp: &TableBlueprint<Category>| (0..bp.game().tree().len() as u32).any(|at| bp.game().tree().node(at).street != nlhe::Street::Preflop && bp.game().tree().actions(at).any(|a| a == Action::Call) && raises_at(bp, at).len() > 1);
        let may_raise = raise(&off);
        for hand in 0..6_000 {
            let cards = deal(&mut rng, 2 * n + 5);
            let hole: Vec<[Card; 2]> = (0..n).map(|k| [cards[2 * k], cards[2 * k + 1]]).collect();
            let mut real = real_table(4_000, hand % n, &hole, cards[2 * n..].try_into().unwrap());
            // The same hand with the last bet over the menu played as all in, and the share of its answer.
            let mut beside: Option<(State, f64)> = None;
            while !real.is_terminal() {
                let public = PublicState::new(&real);
                assert_eq!(on.reading(&public), off.reading(&public));
                assert_eq!(on.decision_points_mapped(&public), off.decision_points_mapped(&public));
                let seat = real.current_player().unwrap();
                let hole = real.hole_cards(seat);
                assert_eq!(probs_of(&drawn, &real, hole).as_slice(), probs_of(&drawn_too, &real, hole).as_slice());
                let (a, b) = (probs_of(&off, &real, hole), probs_of(&on, &real, hole));
                // Where the hand has left the tree there is no answer to mix.
                let there = beside.as_ref().filter(|_| off.decision_point(&public).is_some());
                match there {
                    None => assert_eq!(a.as_slice(), b.as_slice(), "{:?}", public.history()),
                    Some((all_in, share)) => {
                        assert_eq!(all_in.current_player(), Some(seat));
                        let c = probs_of(&off, all_in, hole);
                        assert!((c.prob(Action::Fold) + c.prob(Action::Call) - 1.0).abs() < 1e-9);
                        for &(action, p) in a.as_slice().iter().chain(c.as_slice()) {
                            let expected = if a.as_slice().iter().any(|x| x.0 == action) { a.prob(action) } else { 0.0 } * (1.0 - share) + share * c.prob(action);
                            assert!((b.prob(action) - expected).abs() < 1e-9, "{action:?} {p}: {} not {expected}", b.prob(action));
                        }
                        moved += ((a.prob(Action::Fold) - b.prob(Action::Fold)).abs() > 0.01) as usize;
                    }
                }
                // A question about many hands, in one go and hand by hand, gets play's answers.
                let rest: Vec<Card> = (0..52).filter(|c| !real.board().contains(c)).collect();
                let hands: Vec<[Card; 2]> = (0..rest.len() - 1).map(|i| [rest[i], rest[i + 1]]).collect();
                for &(action, _) in b.as_slice().iter().take(4) {
                    let (mut all, mut mapped) = (vec![0.0; hands.len()], vec![0.0; hands.len()]);
                    on.action_prob_for_range(&public, action, &hands, &mut all);
                    on.mapped_action_prob_for_range(&public, action, &hands, &mut mapped);
                    for (i, &h) in hands.iter().enumerate() {
                        let mut one = [0.0];
                        on.action_prob_for_range(&public, action, &[h], &mut one);
                        let play = probs_of(&on, &real, h).prob(action);
                        assert!((all[i] - play).abs() < 1e-3 && (one[0] - all[i]).abs() < 1e-12 && (mapped[i] - all[i]).abs() < 1e-9, "{action:?}: {} {} {} {play}", all[i], one[0], mapped[i]);
                    }
                }
                let action = any_size(&real, &mut rng);
                let mut over = None;
                if let (Action::RaiseTo(to), (Some(at), abs, _), false) = (action, off.walk(&public), real.street() == nlhe::Street::Preflop) {
                    let legal = real.legal_actions().raise.unwrap();
                    let menu = raises_at(&off, at);
                    let all_in = abs.legal_actions().raise.map(|r| Action::RaiseTo(r.max_to));
                    if let ([.., Action::RaiseTo(y), top], true) = (&menu[..], to < legal.max_to && !commits(&real, to)) {
                        let (x, y, Action::RaiseTo(top_to)) = (pot_fraction(&real, to), pot_fraction(&abs, *y), *top) else { unreachable!() };
                        let top_share = pot_fraction(&abs, top_to);
                        if all_in == Some(*top) && x > y * (1.0 + SAME_SIZE) {
                            let share = if x >= top_share { 1.0 } else { 1.0 - pseudo_harmonic(y, top_share, x) };
                            if real.max_bet() == 0 && share < 1.0 {
                                let folds = |x: f64| x / (1.0 + x);
                                assert!(((1.0 - share) * folds(y) + share * folds(top_share) - folds(x)).abs() < 1e-12);
                            }
                            let mut all = real.clone();
                            all.apply(Action::RaiseTo(legal.max_to)).unwrap();
                            over = Some((all, share));
                            if real.max_bet() == 0 { bets += 1 } else { raises += 1 }
                        }
                    }
                }
                beside = match (action, beside.take()) {
                    (Action::RaiseTo(_), _) => over,
                    (_, Some((mut all, share))) => {
                        all.apply(action).unwrap();
                        (!all.is_terminal() && all.street() == real.street()).then(|| {
                            behind += 1;
                            (all, share)
                        })
                    }
                    _ => None,
                };
                same += beside.is_none() as usize;
                real.apply(action).unwrap();
                if real.is_terminal() || beside.as_ref().is_some_and(|(all, _)| all.street() != real.street()) {
                    beside = None;
                }
            }
        }
        assert!(bets > 200 && same > 1_000 && moved > 100, "{n}: {bets} {raises} {behind} {same} {moved}");
        assert_eq!(raises > 100, may_raise, "{raises}");
        assert!(n == 2 || behind > 50, "{n}: {bets} {raises} {behind} {same} {moved}");
        eprintln!("{n} players: over the menu {bets} bets and {raises} raises, {behind} times one behind it, {moved} folds changed");
    }
}

/// Against somebody who bets the menu's sizes after the flop, in chips and from other pots than the tree's, because it raises otherwise before the flop,
/// neither of the two new words changes anything, to the last bit.
#[test]
fn the_new_words_say_nothing_to_the_menus_own_bets() {
    use Size::*;
    let menus = |open| {
        let after = |size| vec![vec![Pot(size), AllIn], vec![Pot(1.0), AllIn], vec![AllIn]];
        TableMenus::from_menus(&Menus { streets: [vec![vec![Times(open), AllIn], vec![AllIn]], after(0.5), vec![vec![Pot(0.66), AllIn], vec![AllIn]], vec![vec![AllIn]]], limp: true })
    };
    let trained = |open| {
        let game = move || TableGame::new(3, 40, &menus(open), Category, 1 << 24).unwrap();
        let mut solver = Mccfr::new(game(), MccfrConfig::new(Sampling::External, 5));
        solver.run(if cfg!(debug_assertions) { 300 } else { 2_000 });
        move |words: &str| TableBlueprint::new(game(), StrategyFile::from_table_solver(&solver, None, None, 0.0).file).unwrap().with_read_rules(ReadRules::parse(words).unwrap())
    };
    let (ours, other) = (trained(2.5), trained(3.3));
    let (off, on) = (ours("never-all-in+near-all-in+tiny-first"), ours("never-all-in+near-all-in+tiny-first+small-folds-many+big-between"));
    let stranger = other("never-all-in+near-all-in");
    let mut rng = Rng::new(67);
    let (mut bets, mut off_by_chips) = (0, 0);
    for hand in 0..20_000 {
        let cards = deal(&mut rng, 11);
        let hole: Vec<[Card; 2]> = (0..3).map(|k| [cards[2 * k], cards[2 * k + 1]]).collect();
        let mut real = real_table(4_000, hand % 3, &hole, cards[6..].try_into().unwrap());
        while !real.is_terminal() {
            let public = PublicState::new(&real);
            let hole = real.hole_cards(real.current_player().unwrap());
            assert_eq!(probs_of(&on, &real, hole).as_slice(), probs_of(&off, &real, hole).as_slice(), "{:?}", public.history());
            let Some(menu) = stranger.menu_actions(&public) else { break };
            let action = menu[rng.below(menu.len())];
            // Folds end most hands early.
            let action = if action == Action::Fold && rng.below(3) > 0 { Action::Call } else { action };
            if let (Action::RaiseTo(to), (Some(at), abs, _), true) = (action, off.walk(&public), real.street() != nlhe::Street::Preflop) {
                if let [Action::RaiseTo(y), Action::RaiseTo(_)] = raises_at(&off, at)[..] {
                    bets += 1;
                    let (x, y) = (pot_fraction(&real, to), pot_fraction(&abs, y));
                    off_by_chips += (x != y && (x / y - 1.0).abs() < SAME_SIZE) as usize;
                }
            }
            real.apply(action).unwrap();
        }
    }
    assert!(bets > 1_000 && off_by_chips > 300, "{bets} {off_by_chips}");
}
