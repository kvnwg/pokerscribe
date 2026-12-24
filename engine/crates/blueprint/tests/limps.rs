//! Limps in the tree (ROADMAP 4.1 item 1; `TableSpec::limp`, `blueprint::with_limp`): a
//! setting, off by default. `src/spec.rs` tests that a spec without it reads, writes and
//! builds as before; here the setting on (`everyone`):
//!
//! - Every seat may limp first in and limp behind. Every hand without a limp by a seat
//!   other than the small blind is the menu's own tree, node for node and ending for ending:
//!   the setting only adds the limps and what follows them.
//! - The trainer trains it, and the dense layout keeps every regret and every strategy sum
//!   of the index's run bit for bit (as `tests/dense.rs` shows too).
//! - Play reads a real limp as the tree's limp, not as the smallest open (the reading without
//!   the setting, `tests/table_play.rs`), and plays the stored strategy at every decision.
//!
//! The ignored test runs the trainer itself (`TableRun`) on built tables (`BLUEPRINT_TABLES`,
//! as `tests/tables.rs`): the file records the rule, and a run directory refuses a spec with
//! another rule.

mod common;

use std::collections::HashMap;
use std::path::PathBuf;
use std::sync::Arc;

use abstract_game::{Bucketer, Limp, TableGame, TableNext, TableTree};
use blueprint::{
    with_limp, Buckets, FileGame, LimpRule, StrategyFile, TableBlueprint, TableRun, TableSpec,
    Training,
};
use cfr::{Mccfr, MccfrConfig, Rng, Sampling, Solver};
use common::{deal, real_table, table_menus, Category};
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, State};

type Table = TableGame<Category>;

/// The tests' table game with every seat allowed to limp.
fn limp_game(players: usize, stack_bb: u32) -> Table {
    let menus = with_limp(table_menus(), Some(LimpRule::Everyone));
    TableGame::new(players, stack_bb, &menus, Category, 1 << 22).unwrap()
}

/// The same game with the menu's own rule (only the small blind may limp).
fn own_game(players: usize, stack_bb: u32) -> Table {
    assert_eq!(table_menus().limp, Limp::SmallBlind);
    TableGame::new(players, stack_bb, &table_menus(), Category, 1 << 22).unwrap()
}

/// Walks `own` from `b` and `limps` from `a` together: the same seat and street, the same
/// actions but for a limp `limps` adds, and the same endings. Returns the decision points
/// walked and the limps added.
fn walk(limps: &TableTree, a: u32, own: &TableTree, b: u32, count: &mut (usize, usize)) {
    let (na, nb) = (limps.node(a), own.node(b));
    assert_eq!((na.player, na.street), (nb.player, nb.street), "{a} {b}");
    let with: Vec<Action> = limps.actions(a).collect();
    let without: Vec<Action> = own.actions(b).collect();
    if with != without {
        // Only a limp added: a call where the menu's own tree has none.
        assert!(!without.contains(&Action::Call), "{without:?} {with:?}");
        let rest: Vec<Action> = with
            .iter()
            .copied()
            .filter(|&x| x != Action::Call)
            .collect();
        assert_eq!(rest, without);
        assert_eq!(with.len(), without.len() + 1);
        count.1 += 1;
    }
    count.0 += 1;
    for (i, action) in without.iter().enumerate() {
        let j = with.iter().position(|x| x == action).unwrap();
        match (limps.next(a, j), own.next(b, i)) {
            (TableNext::Node(x), TableNext::Node(y)) => walk(limps, x, own, y, count),
            (TableNext::End(x), TableNext::End(y)) => assert_eq!(
                limps.endings()[x as usize],
                own.endings()[y as usize],
                "{action:?} at {a}"
            ),
            (x, y) => panic!("{action:?} at {a}: {x:?} against {y:?}"),
        }
    }
}

#[test]
fn every_seat_may_limp_and_hands_without_a_limp_are_the_menus_own_tree() {
    for players in [2, 3, 4, 6] {
        let (limps, own) = (limp_game(players, 8), own_game(players, 8));
        let (a, b) = (limps.tree(), own.tree());
        let mut count = (0, 0);
        walk(a, 0, b, 0, &mut count);
        assert_eq!(
            count.0,
            b.len(),
            "{players}: every decision point of the menu's own tree"
        );
        // Heads-up the first to act is the small blind, who may limp in both; the limps
        // added are the other seats' first in and behind a limp, along hands of the own tree.
        if players == 2 {
            assert_eq!((a.len(), count.1), (b.len(), 0));
            continue;
        }
        assert!(count.1 > 0 && a.len() > b.len(), "{players}: {count:?}");
        // The first to act may limp, and the next may limp behind; with everyone in, the big
        // blind may check (its option) or raise.
        let first: Vec<Action> = a.actions(0).collect();
        let call = first.iter().position(|&x| x == Action::Call).unwrap();
        assert!(!b.actions(0).any(|x| x == Action::Call));
        let mut node = 0u32;
        let mut limpers = 0;
        loop {
            let at = a.node(node);
            let acts: Vec<Action> = a.actions(node).collect();
            if at.player as usize == 2 % players {
                // The big blind, everyone limped in.
                assert_eq!(limpers, players - 1, "{players}");
                assert!(acts.contains(&Action::Check), "{acts:?}");
                assert!(acts.iter().any(|x| matches!(x, Action::RaiseTo(_))));
                assert!(!acts.contains(&Action::Fold), "{acts:?}");
                break;
            }
            let i = acts.iter().position(|&x| x == Action::Call).unwrap();
            if node == 0 {
                assert_eq!(i, call);
            }
            limpers += 1;
            let TableNext::Node(next) = a.next(node, i) else {
                panic!("a limp ends the hand")
            };
            node = next;
        }
        // The game's size counter counts the larger tree (the 7 to 8 times of six-lean at
        // six players come from it, `runs/phase8/README.md`).
        let (sa, sb) = (limps.size(), own.size());
        let decisions = |s: &abstract_game::TableSize| s.tree.decisions.iter().sum::<u128>();
        assert_eq!(decisions(sa) as usize, a.len(), "{players}");
        assert_eq!(decisions(sb) as usize, b.len(), "{players}");
    }
}

/// The bits of each information set's regrets and strategy sums, by key.
type Numbers = HashMap<u64, (Vec<u64>, Vec<u64>)>;

fn numbers(solver: &Mccfr<Table>) -> Numbers {
    let mut out = HashMap::new();
    for part in 0..solver.set_parts() {
        solver.for_each_set_in(part, |key, regrets, sums| {
            let bits = |x: &[f64]| x.iter().map(|v| v.to_bits()).collect::<Vec<_>>();
            assert!(out.insert(key, (bits(regrets), bits(sums))).is_none());
        });
    }
    out
}

#[test]
fn the_dense_layout_trains_it_as_the_index_does_where_the_algorithm_is_the_same() {
    let (players, stack) = (3, 10);
    let game = || limp_game(players, stack);
    // The cloud trainer's settings scaled down: integer regrets with Pluribus's floor, linear
    // weighting, pruning that fires.
    let cfg = MccfrConfig::new(Sampling::External, 13)
        .compact(100.0)
        .regret_floor(-3.1e6)
        .linear(250, 4_000)
        .pruning(1_500, -2.0, 0.95);
    let iterations = if cfg!(debug_assertions) { 2_000 } else { 6_000 };
    let mut indexed = Mccfr::new(game(), cfg);
    indexed.run(iterations);
    let layout = game().dense_layout().expect("a table game has one");
    let mut dense = Mccfr::dense(game(), cfg, layout);
    dense.run(iterations);
    assert_eq!(indexed.stats(), dense.stats(), "the same traversals");
    let file = game().layout();
    let tree = indexed.game().tree();
    // The decision point after the button's limp (first to act three-handed, not a blind).
    let call = tree.actions(0).position(|x| x == Action::Call).unwrap();
    let TableNext::Node(after_limp) = tree.next(0, call) else {
        panic!("a limp ends the hand")
    };
    let (a, b) = (numbers(&indexed), numbers(&dense));
    let (mut preflop, mut later, mut behind) = (0, 0, 0);
    for (key, (regrets, sums)) in &a {
        let node = (key % file.len() as u64) as u32;
        let first = file.block_street(node) == 0;
        match b.get(key) {
            Some((r, s)) => {
                assert_eq!(r, regrets, "regrets of {key}");
                assert_eq!(s, sums, "strategy sums of {key}");
                if first {
                    preflop += 1;
                    behind += (node == after_limp) as usize;
                } else {
                    later += 1;
                }
            }
            None => {
                // The dense layout can't tell a set whose numbers are all zero from one never
                // reached.
                let zero = |x: &[u64]| x.iter().all(|&v| f64::from_bits(v) == 0.0);
                assert!(zero(regrets) && zero(sums), "{key}");
            }
        }
    }
    assert!(preflop > 100 && later > 1_000, "{preflop} {later}");
    assert!(
        behind > 50,
        "the small blind's hands behind a limp: {behind}"
    );
    // The limp is played: the average strategy limps some hands first in.
    let export = StrategyFile::from_table_solver(&indexed, None, None, 0.0).file;
    let bp = TableBlueprint::new(game(), export).unwrap();
    let limped = (0..169)
        .filter(|&bucket| bp.strategy(0, bucket)[call] > 0.0)
        .count();
    assert!(limped > 100, "{limped}");
}

fn probs_of(bp: &TableBlueprint<Category>, state: &State, hole: [Card; 2]) -> ActionProbs {
    let mut out = ActionProbs::new();
    bp.action_probs(&PublicState::new(state), hole, &mut out);
    out
}

#[test]
fn play_reads_a_limp_as_the_limp_and_plays_the_stored_strategy() {
    let n = 4;
    let iterations = if cfg!(debug_assertions) { 300 } else { 3_000 };
    let mut solver = Mccfr::new(limp_game(n, 8), MccfrConfig::new(Sampling::External, 5));
    solver.run(iterations);
    let file = StrategyFile::from_table_solver(&solver, None, None, 0.0).file;
    let bp = TableBlueprint::new(limp_game(n, 8), file).unwrap();
    let game = bp.game();
    let tree = game.tree();

    // UTG limps: read as the limp, its line the call, and the range reading the limp's share.
    let call = tree.actions(0).position(|x| x == Action::Call).unwrap();
    let TableNext::Node(after_limp) = tree.next(0, call) else {
        panic!("a limp ends the hand")
    };
    let mut rng = Rng::new(2);
    let cards = deal(&mut rng, 2 * n + 5);
    let hole: Vec<[Card; 2]> = (0..n).map(|k| [cards[2 * k], cards[2 * k + 1]]).collect();
    let board: [Card; 5] = cards[2 * n..].try_into().unwrap();
    let button = 1;
    let mut real = real_table(800, button, &hole, board);
    let limper = real.current_player().unwrap();
    let hand = [20, 30];
    let sigma = bp.strategy(0, game.bucketer().bucket(hand, &[]));
    let mut got = [0.0];
    bp.mapped_action_prob_for_range(&PublicState::new(&real), Action::Call, &[hand], &mut got);
    let total: f64 = sigma.iter().sum();
    assert!(
        (got[0] - sigma[call] / total).abs() < 1e-12,
        "{got:?} {sigma:?}"
    );
    real.apply(Action::Call).unwrap();
    assert_eq!(
        bp.decision_point(&PublicState::new(&real)),
        Some(after_limp)
    );
    let (node, line) = bp.reading(&PublicState::new(&real));
    assert_eq!(node, Some(after_limp));
    assert_eq!(line, vec![((limper + n - button) % n, Action::Call)]);

    // Random hands along the tree, limps included: the stored strategy at every decision.
    let mut rng = Rng::new(21);
    let (mut decisions, mut limps) = (0, 0);
    for h in 0..300 {
        let cards = deal(&mut rng, 2 * n + 5);
        let hole: Vec<[Card; 2]> = (0..n).map(|k| [cards[2 * k], cards[2 * k + 1]]).collect();
        let board: [Card; 5] = cards[2 * n..].try_into().unwrap();
        let button = h % n;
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
            for (action, &p) in tree.actions(node).zip(&want) {
                assert!((got.prob(action) - p).abs() < 1e-12, "{node}: {action:?}");
            }
            decisions += 1;
            // Limp whenever the tree offers it to anyone but the small blind, half the time.
            let acts: Vec<Action> = tree.actions(node).collect();
            let unopened = real.street() == nlhe::Street::Preflop
                && !real
                    .history()
                    .iter()
                    .any(|m| matches!(m.action, Action::RaiseTo(_)));
            let i = match acts.iter().position(|&x| x == Action::Call) {
                Some(c) if unopened && player != 1 && rng.below(2) == 0 => {
                    limps += 1;
                    c
                }
                _ => rng.below(at.num_actions()),
            };
            real.apply(acts[i]).unwrap();
            match tree.next(node, i) {
                TableNext::Node(next) => node = next,
                TableNext::End(_) => break,
            }
        }
    }
    assert!(decisions > 1_000 && limps > 200, "{decisions} {limps}");
    assert_eq!(bp.off_tree_share(), 0.0);
}

#[test]
#[ignore = "needs built tables: set BLUEPRINT_TABLES to their directory"]
fn a_table_run_with_limps_trains_saves_and_plays_them() {
    let Some(dir) = std::env::var_os("BLUEPRINT_TABLES") else {
        eprintln!("BLUEPRINT_TABLES is not set: nothing to check");
        return;
    };
    let tables = PathBuf::from(dir);
    let buckets = Arc::new(Buckets::load(&tables).unwrap());
    let base = std::env::temp_dir().join(format!("blueprint-limps-{}", std::process::id()));
    let _ = std::fs::remove_dir_all(&base);
    let spec = TableSpec {
        players: 3,
        stack_bb: 10,
        menu: "minimal".into(),
        abstraction: tables.clone(),
        training: Training {
            threads: 1,
            ..Training::default()
        },
        ante: 0,
        rake: Default::default(),
        limp: Some(LimpRule::Everyone),
        share: None,
    };
    let mut run = TableRun::open_with(spec.clone(), &base.join("a"), buckets.clone()).unwrap();
    assert_eq!(run.solver.game().menus().limp, Limp::Everyone);
    run.train(4_000, None).unwrap();
    let path = base.join("limps.bps");
    run.export().unwrap().file.save(&path).unwrap();
    drop(run);
    // The same directory refuses the menu's own rule, and the other way round.
    let own = TableSpec {
        limp: None,
        ..spec.clone()
    };
    let err = TableRun::open_with(own.clone(), &base.join("a"), buckets.clone())
        .err()
        .expect("refused");
    assert!(err.to_string().contains("another run"), "{err}");
    drop(TableRun::open_with(own, &base.join("b"), buckets.clone()).unwrap());
    assert!(TableRun::open_with(spec.clone(), &base.join("b"), buckets.clone()).is_err());
    // The file records the rule and plays it: a real limp is the tree's limp.
    assert_eq!(TableBlueprint::spec_of(&path).unwrap(), Some(spec));
    let bp = TableBlueprint::load(&path, None).unwrap();
    assert_eq!(bp.game().menus().limp, Limp::Everyone);
    let tree = bp.game().tree();
    let call = tree.actions(0).position(|x| x == Action::Call).unwrap();
    let TableNext::Node(after_limp) = tree.next(0, call) else {
        panic!("a limp ends the hand")
    };
    let mut real = real_table(1_000, 0, &[[0, 1], [2, 3], [4, 5]], [8, 9, 10, 11, 12]);
    real.apply(Action::Call).unwrap();
    assert_eq!(
        bp.decision_point(&PublicState::new(&real)),
        Some(after_limp)
    );
    std::fs::remove_dir_all(&base).unwrap();
}
