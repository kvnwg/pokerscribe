//! A table game of two players is the heads-up game (30 December 2026, docs/research/runs/two_players): the button posts the
//! small blind, acts first before the flop and last after it. The table trainer had only ever been asked for three to six
//! seats in earnest, so this pins it down three ways:
//!
//! 1. the tree of `five`'s menu: who acts where, what each may bet, and what a fold costs;
//! 2. the answer: the all-hands trainer, as it trains our big files, must find the push-or-fold solution that
//!    `app/solver` computes exactly (`abstract_game`'s fixture). With the blinds or the order the other way round it can't;
//! 3. the play: the file is read right whichever real seat has the button.

mod common;

use abstract_game::{class_combos, class_name, table_root, Bucketer, Menus, Street, TableGame, TableMenus, TableNext, TableTree};
use blueprint::spec::table_menus;
use blueprint::{FileGame, StrategyFile, TableBlueprint};
use cfr::{Mccfr, MccfrConfig, Rng, Sampling, Solver};
use common::{deal, real_table, Category};
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::Action;

const BUTTON: usize = 0;
const BIG_BLIND: usize = 1;

/// The menu of today's best file (`docs/research/runs/next_tree/one_tree/one-tree-full.json`), and its `open_sb`: seat 1's
/// own list, which with two players is the big blind's raise over a limp.
const FIVE: &str = "spec:pre_hu=2.5x+1.5l,a/3x,1.25,2,a/2.25x,1.1,a/a pre_mw=2.5x+1.5l,a/3x,1.25,2,a/2.25x,1.1,a/a \
                    open_sb=3x+1.5l,a flop_hu=0.33,0.5,0.75,1,1.5,a/0.75,a/a turn_hu=0.5,1,1.5,a/0.75,a/a \
                    river_hu=0.5,1,1.5,a/0.75,a/a flop_mw=0.5,a/1,a/- turn_mw=0.66,a/1,a/- river_mw=0.66,a/1,a/- limp=merged";

fn step(tree: &TableTree, node: u32, action: Action) -> TableNext {
    let i = tree.actions(node).position(|a| a == action).unwrap_or_else(|| panic!("{action:?} isn't offered at {node}"));
    tree.next(node, i)
}

fn node(next: TableNext) -> u32 {
    match next {
        TableNext::Node(n) => n,
        TableNext::End(_) => panic!("the hand is over"),
    }
}

#[test]
fn the_button_posts_the_small_blind_and_acts_last_after_the_flop() {
    let root = table_root(2, 100).unwrap();
    assert_eq!((root.button(), root.small_blind_seat(), root.big_blind_seat()), (BUTTON, BUTTON, BIG_BLIND));
    assert_eq!(root.bets(), [50, 100]);
    let tree = TableTree::build(&root, &table_menus(FIVE).unwrap());

    // The button first: fold, limp, 2.5 big blinds or all in.
    assert_eq!((tree.node(0).player as usize, tree.node(0).street), (BUTTON, Street::Preflop));
    let first: Vec<Action> = tree.actions(0).collect();
    assert_eq!(first, [Action::Fold, Action::Call, Action::RaiseTo(250), Action::RaiseTo(10_000)]);
    // A fold costs the button its small blind: the big blind's other half is given back.
    let TableNext::End(end) = step(&tree, 0, Action::Fold) else { panic!("a fold ends it") };
    let end = tree.endings()[end as usize];
    assert_eq!((end.committed[BUTTON], end.committed[BIG_BLIND], end.contenders), (50, 50, 1 << BIG_BLIND));

    // After a limp the big blind may check or raise by its own list: to 3 big blinds. The 1.5 more a limper don't come on
    // top: a small blind that only completes counts as no limper (`abstract_game::isolated_limpers`).
    let limped = node(step(&tree, 0, Action::Call));
    assert_eq!(tree.node(limped).player as usize, BIG_BLIND);
    let over: Vec<Action> = tree.actions(limped).collect();
    assert_eq!(over, [Action::Check, Action::RaiseTo(300), Action::RaiseTo(10_000)]);
    // From the flop on the big blind speaks first and the button last, on every street.
    let mut at = node(step(&tree, limped, Action::Check));
    for street in [Street::Flop, Street::Turn, Street::River] {
        assert_eq!((tree.node(at).player as usize, tree.node(at).street), (BIG_BLIND, street));
        let last = node(step(&tree, at, Action::Check));
        assert_eq!((tree.node(last).player as usize, tree.node(last).street), (BUTTON, street));
        match step(&tree, last, Action::Check) {
            TableNext::Node(n) => at = n,
            TableNext::End(e) => {
                assert_eq!(street, Street::River);
                assert_eq!(tree.endings()[e as usize].contenders, 0b11);
            }
        }
    }

    // And everywhere: whoever isn't the button opens each street after the flop.
    let mut stack = vec![(0u32, Street::Preflop)];
    let mut starts = 0;
    while let Some((n, before)) = stack.pop() {
        let here = tree.node(n);
        if here.street != before {
            starts += 1;
            assert_eq!(here.player as usize, BIG_BLIND);
        }
        for i in 0..here.num_actions() {
            if let TableNext::Node(next) = tree.next(n, i) {
                stack.push((next, here.street));
            }
        }
    }
    assert!(starts > 100, "{starts}");
}

/// One line of the fixture: the hand's name, then jam, call, their margins and their weights.
fn fixture() -> Vec<(String, [f64; 6])> {
    let text = include_str!("../../abstract_game/tests/fixtures/push_fold_10bb.txt");
    text.lines()
        .filter(|l| !l.starts_with('#'))
        .map(|line| {
            let mut words = line.split_whitespace();
            let name = words.next().unwrap().to_string();
            (name, std::array::from_fn(|_| words.next().unwrap().parse().unwrap()))
        })
        .collect()
}

#[test]
fn the_all_hands_trainer_finds_push_or_fold_with_two_players() {
    // As our big files are trained: every hand at once, whole-number regrets, 128 hands a deal, old rounds weigh less.
    let rounds = if cfg!(debug_assertions) { 200_000 } else { 6_000_000 };
    let menus = TableMenus::from_menus(&Menus::push_fold());
    let game = || TableGame::new(2, 10, &menus, Category, 1 << 12).unwrap();
    assert_eq!(game().tree().len(), 2);
    let config = MccfrConfig::new(Sampling::EveryHand, 1_321_021)
        .compact(100.0)
        .regret_floor(-3.1e6)
        .linear(rounds / 200, rounds / 2)
        .hands_per_deal(128);
    let layout = game().dense_layout().unwrap();
    let mut solver = Mccfr::every_hand(game(), config, layout);
    solver.run(rounds);
    let file = StrategyFile::from_table_solver(&solver, None, None, 0.0).file;
    let bp = TableBlueprint::new(game(), file).unwrap();
    let played = |node: u32, class: usize| bp.strategy(node, class as u64)[1];

    let answer = fixture();
    assert_eq!(answer.len(), 169);
    let (mut wrong, mut loss, mut shares) = (Vec::new(), [0.0; 2], [[0.0; 2]; 2]);
    for (class, (name, line)) in answer.iter().enumerate() {
        assert_eq!(*name, class_name(class as u8));
        for seat in [BUTTON, BIG_BLIND] {
            let (theirs, margin, weight) = (line[seat], line[2 + seat], line[4 + seat]);
            let ours = played(seat as u32, class);
            let combos = class_combos(class as u8) as f64 / 1_326.0;
            shares[seat][0] += ours * combos;
            shares[seat][1] += theirs * combos;
            let better = if margin > 0.0 { 1.0 } else { 0.0 };
            loss[seat] += weight * margin.abs() * (ours - better).abs();
            if margin.abs() >= 0.05 && (ours >= 0.5) != (theirs >= 0.5) {
                wrong.push(format!("{name}, seat {seat}: {ours:.2}, margin {margin:+.3}"));
            }
        }
    }
    println!("jam {:.4} and {:.4}, call {:.4} and {:.4}, given up {loss:?}", shares[0][0], shares[0][1], shares[1][0], shares[1][1]);
    if cfg!(debug_assertions) {
        return;
    }
    assert!(wrong.is_empty(), "{wrong:?}");
    for (seat, share) in shares.iter().enumerate() {
        assert!((share[0] - share[1]).abs() < 0.015, "seat {seat}: {share:?}");
        assert!(loss[seat] < 0.002, "seat {seat} gives up {} big blinds a hand", loss[seat]);
    }
}

#[test]
fn the_file_is_read_right_whoever_has_the_button() {
    let solver = common::table_trained(2, 8, if cfg!(debug_assertions) { 300 } else { 3_000 });
    let bp = common::table_play(&solver);
    let tree = bp.game().tree();
    let mut rng = Rng::new(22);
    let mut asked = [0; 2];
    for hand in 0..400 {
        let cards = deal(&mut rng, 9);
        let hole = [[cards[0], cards[1]], [cards[2], cards[3]]];
        let board: [nlhe::Card; 5] = cards[4..].try_into().unwrap();
        let button = hand % 2;
        let mut real = real_table(800, button, &hole, board);
        assert_eq!(real.current_player(), Some(button), "the button acts first before the flop");
        let mut at = 0u32;
        loop {
            let here = tree.node(at);
            let player = here.player as usize;
            assert_eq!(real.current_player(), Some((player + button) % 2));
            assert_eq!(bp.decision_point(&PublicState::new(&real)), Some(at));
            let bucket = bp.game().bucketer().bucket(hole[player], &board[..here.street.board_len()]);
            let want = bp.strategy(at, bucket);
            let mut got = ActionProbs::new();
            bp.action_probs(&PublicState::new(&real), hole[player], &mut got);
            for (action, &p) in tree.actions(at).zip(&want) {
                assert!((got.prob(action) - p).abs() < 1e-12, "{action:?}: {p} in the file, {} in play", got.prob(action));
            }
            asked[button] += 1;
            let i = rng.below(here.num_actions());
            real.apply(tree.actions(at).nth(i).unwrap()).unwrap();
            match tree.next(at, i) {
                TableNext::Node(next) => at = next,
                TableNext::End(_) => break,
            }
        }
    }
    assert!(asked.iter().all(|&n| n > 300), "{asked:?}");
    assert_eq!(bp.off_tree_share(), 0.0);
}
