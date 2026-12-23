//! The limp alternatives' prototypes (`docs/research/runs/phase8b/s1a/LIMP_ALTERNATIVES.md`),
//! settings off by default like `everyone` (`tests/limps.rs`):
//!
//! - **Restricted limp trees** (`LimpRule::Limited`, `first_in`): only the seats named may
//!   limp, and only while fewer than the count have limped. The tree offers a limp exactly
//!   there; the rule with every seat and room for every limper is `everyone`'s tree, and the
//!   small blind alone is the menu's own.
//! - **Merged limp lines** (`LimpRule::Merged`): every seat may limp, and after the flop the
//!   limp lines (a limp the small-blind rule doesn't allow) share one postflop tree per state
//!   the flop starts in. Lines without such a limp are the menu's own tree; every limp line
//!   reaching a flop start meets the others there; the shared tree is the one `everyone`
//!   builds below that start; the size counter counts the graph; the trainer trains it and
//!   play follows it without leaving it.

mod common;

use std::collections::HashMap;

use abstract_game::{Bucketer, Limp, TableGame, TableNext, TableTree};
use blueprint::{with_limp, LimpRule, StrategyFile, TableBlueprint};
use cfr::{Mccfr, MccfrConfig, Rng, Sampling, Solver};
use common::{deal, real_table, table_menus, Category};
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, Chips, Config, Deal, State, Street};

type Table = TableGame<Category>;

fn game_with(rule: Option<LimpRule>, players: usize, stack_bb: u32) -> Table {
    TableGame::new(
        players,
        stack_bb,
        &with_limp(table_menus(), rule),
        Category,
        1 << 22,
    )
    .unwrap()
}

/// The first state of a hand at `players` equal stacks, button 0, any cards (the betting
/// tree doesn't depend on them).
fn root(players: usize, stack_bb: u32) -> State {
    let config = Config::new(&vec![stack_bb * 100; players], 50, 100, 0, 0).unwrap();
    let cards: Vec<Card> = (0..2 * players as Card + 5).collect();
    let hole: Vec<[Card; 2]> = (0..players)
        .map(|k| [cards[2 * k], cards[2 * k + 1]])
        .collect();
    let board: [Card; 5] = cards[2 * players..].try_into().unwrap();
    State::new(&config, Deal::new(&hole, board).unwrap()).unwrap()
}

/// Players who have called the big blind before any raise, the big blind not counted.
fn limpers(state: &State) -> usize {
    let bb = state.big_blind_seat();
    (0..state.num_players())
        .filter(|&i| i != bb && !state.is_folded(i) && state.bets()[i] == state.max_bet())
        .count()
}

fn unopened(state: &State) -> bool {
    state.street() == Street::Preflop
        && !state
            .history()
            .iter()
            .any(|m| matches!(m.action, Action::RaiseTo(_)))
}

/// Walks `tree` from `node` with the real `state` beside it: at every unopened decision before
/// the flop the call (a limp) is on offer exactly when `allowed` says so. Counts the limps
/// offered and the most limpers seen.
fn check_limps(
    tree: &TableTree,
    node: u32,
    state: &State,
    allowed: &dyn Fn(usize, usize) -> bool,
    seen: &mut (usize, usize),
) {
    let at = tree.node(node);
    assert_eq!(state.current_player(), Some(at.player as usize));
    let acts: Vec<Action> = tree.actions(node).collect();
    let seat = at.player as usize;
    if unopened(state) && seat != state.big_blind_seat() {
        let n = limpers(state);
        assert_eq!(
            acts.contains(&Action::Call),
            allowed(seat, n),
            "seat {seat} with {n} limpers: {acts:?}"
        );
        seen.0 += acts.contains(&Action::Call) as usize;
        seen.1 = seen.1.max(n);
    }
    if state.street() != Street::Preflop {
        return;
    }
    for (i, &a) in acts.iter().enumerate() {
        if let TableNext::Node(next) = tree.next(node, i) {
            let mut s = state.clone();
            s.apply(a).unwrap();
            check_limps(tree, next, &s, allowed, seen);
        }
    }
}

#[test]
fn restricted_limp_trees_offer_a_limp_exactly_where_the_rule_allows_one() {
    let all = 0b11_1111u8;
    for players in [3, 4, 6] {
        for (rule, seats, most) in [
            ("first_in", all, 1u8),
            ("limited:all:2", all, 2),
            ("limited:btn+sb:1", 0b11, 1),
            ("limited:btn+sb:2", 0b11, 2),
            ("limited:sb+co:1", 0b10_0010, 1),
        ] {
            let parsed = LimpRule::parse(rule).unwrap();
            assert_eq!(Limp::from(parsed), Limp::Limited { seats, most });
            let game = game_with(Some(parsed), players, 8);
            let tree = game.tree();
            let mut seen = (0, 0);
            let allowed = |seat: usize, n: usize| seats >> seat & 1 == 1 && n < most as usize;
            check_limps(tree, 0, &root(players, 8), &allowed, &mut seen);
            assert!(seen.0 > 0, "{rule} at {players}: some limp offered");
            assert!(seen.1 <= most as usize, "{rule} at {players}: {seen:?}");
            // The counter counts the tree.
            let points: u128 = game.size().tree.decisions.iter().sum();
            assert_eq!(points as usize, tree.len(), "{rule} at {players}");
        }
        // Every seat with room for every limper is `everyone`'s tree; the small blind alone,
        // first in, is the menu's own.
        let size = |rule: Option<LimpRule>| game_with(rule, players, 8).tree().len();
        let room = format!("limited:all:{}", players - 1);
        assert_eq!(
            size(Some(LimpRule::parse(&room).unwrap())),
            size(Some(LimpRule::Everyone))
        );
        assert_eq!(
            size(Some(LimpRule::parse("limited:sb:1").unwrap())),
            size(None)
        );
    }
}

/// The real state reached along each line of `tree` to the flop, with the line's flop
/// decision point and whether it has a limp the small-blind rule doesn't allow.
fn flop_starts(
    tree: &TableTree,
    node: u32,
    state: &State,
    limp: bool,
    out: &mut Vec<(State, u32, bool)>,
) {
    let acts: Vec<Action> = tree.actions(node).collect();
    for (i, &a) in acts.iter().enumerate() {
        let mut s = state.clone();
        let seat = s.current_player().unwrap();
        let is_limp = unopened(&s) && a == Action::Call && seat != s.small_blind_seat();
        s.apply(a).unwrap();
        if let TableNext::Node(next) = tree.next(node, i) {
            if s.street() == Street::Preflop {
                flop_starts(tree, next, &s, limp || is_limp, out);
            } else {
                out.push((s, next, limp || is_limp));
            }
        }
    }
}

type Start = (u8, [Chips; 6]);

fn start(state: &State) -> Start {
    let mut committed = [0; 6];
    let n = state.num_players();
    committed[..n].copy_from_slice(&state.committed()[..n]);
    let folded = (0..n)
        .filter(|&i| state.is_folded(i))
        .fold(0u8, |m, i| m | 1 << i);
    (folded, committed)
}

/// Walks two trees from `a` and `b` together: the same seat, street, actions and endings.
fn same_below(x: &TableTree, a: u32, y: &TableTree, b: u32) -> usize {
    let (na, nb) = (x.node(a), y.node(b));
    assert_eq!((na.player, na.street), (nb.player, nb.street));
    let acts: Vec<Action> = x.actions(a).collect();
    assert_eq!(acts, y.actions(b).collect::<Vec<_>>());
    let mut count = 1;
    for i in 0..acts.len() {
        match (x.next(a, i), y.next(b, i)) {
            (TableNext::Node(p), TableNext::Node(q)) => count += same_below(x, p, y, q),
            (TableNext::End(p), TableNext::End(q)) => {
                assert_eq!(x.endings()[p as usize], y.endings()[q as usize])
            }
            (p, q) => panic!("{p:?} against {q:?}"),
        }
    }
    count
}

#[test]
fn merged_limp_lines_meet_at_each_flop_start_and_other_lines_are_the_menus_own() {
    for players in [3, 4] {
        let merged = game_with(Some(LimpRule::Merged), players, 6);
        let everyone = game_with(Some(LimpRule::Everyone), players, 6);
        let own = game_with(None, players, 6);
        let (m, e) = (merged.tree(), everyone.tree());
        // The counter counts the graph: every decision point once.
        let points: u128 = merged.size().tree.decisions.iter().sum();
        assert_eq!(points as usize, m.len(), "{players}");
        assert!(m.len() < e.len() && m.len() > own.tree().len(), "{players}");

        let r = root(players, 6);
        let (mut lm, mut le) = (Vec::new(), Vec::new());
        flop_starts(m, 0, &r, false, &mut lm);
        flop_starts(e, 0, &r, false, &mut le);
        // The same lines reach the flop in both (the preflop trees are the same).
        assert_eq!(lm.len(), le.len());
        let mut shared: HashMap<Start, u32> = HashMap::new();
        let mut own_nodes = Vec::new();
        let (mut limp_lines, mut merged_lines) = (0, 0);
        for ((sm, nm, limp), (se, ne, limp_e)) in lm.iter().zip(&le) {
            assert_eq!(start(sm), start(se));
            assert_eq!(limp, limp_e);
            // Below each flop start, the same postflop tree as `everyone` builds there.
            same_below(m, *nm, e, *ne);
            if *limp {
                limp_lines += 1;
                match shared.get(&start(sm)) {
                    Some(&node) => {
                        assert_eq!(node, *nm, "limp lines with one flop start meet");
                        merged_lines += 1;
                    }
                    None => {
                        shared.insert(start(sm), *nm);
                    }
                }
            } else {
                own_nodes.push(*nm);
            }
        }
        // Different starts, different trees; no line of the menu's own tree is shared.
        let mut distinct: Vec<u32> = shared.values().copied().collect();
        distinct.sort_unstable();
        distinct.dedup();
        assert_eq!(distinct.len(), shared.len());
        for n in &own_nodes {
            assert!(!distinct.contains(n));
        }
        own_nodes.sort_unstable();
        let before = own_nodes.len();
        own_nodes.dedup();
        assert_eq!(own_nodes.len(), before, "own lines keep their own trees");
        assert!(
            limp_lines > 0 && merged_lines > 0,
            "{players}: {limp_lines} {merged_lines}"
        );
        // Lines without a limp the small-blind rule forbids: the menu's own tree, node for
        // node (only the limps it lacks added before the flop).
        let mut lo = Vec::new();
        flop_starts(own.tree(), 0, &r, false, &mut lo);
        let mine: Vec<_> = lm.iter().filter(|x| !x.2).collect();
        assert_eq!(mine.len(), lo.len());
        for ((sm, nm, _), (so, no, _)) in mine.iter().zip(&lo) {
            assert_eq!(start(sm), start(so));
            same_below(m, *nm, own.tree(), *no);
        }
    }
}

fn probs_of(bp: &TableBlueprint<Category>, state: &State, hole: [Card; 2]) -> ActionProbs {
    let mut out = ActionProbs::new();
    bp.action_probs(&PublicState::new(state), hole, &mut out);
    out
}

#[test]
fn a_merged_tree_trains_and_play_follows_it() {
    let n = 4;
    let game = || game_with(Some(LimpRule::Merged), n, 8);
    let iterations = if cfg!(debug_assertions) { 300 } else { 3_000 };
    let mut solver = Mccfr::new(game(), MccfrConfig::new(Sampling::External, 7));
    solver.run(iterations);
    let file = StrategyFile::from_table_solver(&solver, None, None, 0.0).file;
    let bp = TableBlueprint::new(game(), file).unwrap();
    let tree = bp.game().tree();
    assert_eq!(bp.game().menus().limp, Limp::Merged);

    // Two limp lines that start the flop alike reach one decision point (button 0, so UTG is
    // seat 3 and acts first): UTG limps, the button raises to 3 big blinds, the small blind
    // folds and the others call; or UTG and the button limp, the big blind raises to 3 and
    // both call. The line without a limp that starts the flop the same way (UTG opens to 3,
    // the button and the big blind call) keeps its own tree.
    let mut rng = Rng::new(3);
    let cards = deal(&mut rng, 2 * n + 5);
    let hole: Vec<[Card; 2]> = (0..n).map(|k| [cards[2 * k], cards[2 * k + 1]]).collect();
    let board: [Card; 5] = cards[2 * n..].try_into().unwrap();
    let flop = |line: &[Action]| {
        let mut real = real_table(800, 0, &hole, board);
        for &a in line {
            real.apply(a).unwrap();
        }
        assert_eq!(real.street(), Street::Flop);
        bp.decision_point(&PublicState::new(&real))
    };
    use Action::{Call, Fold, RaiseTo};
    let a = flop(&[Call, RaiseTo(300), Fold, Call, Call]);
    let b = flop(&[Call, Call, Fold, RaiseTo(300), Call, Call]);
    let own = flop(&[RaiseTo(300), Call, Fold, Call]);
    assert!(a.is_some() && own.is_some());
    assert_eq!(a, b, "one postflop tree for both limp lines");
    assert_ne!(own, a, "the line without a limp keeps its own tree");

    // Random hands with many limps: play gives the stored strategy and never leaves the graph.
    let mut rng = Rng::new(23);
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
            let bucket = bp
                .game()
                .bucketer()
                .bucket(hole[player], &board[..at.street.board_len()]);
            let want = bp.strategy(node, bucket);
            let got = probs_of(&bp, &real, hole[player]);
            for (action, &p) in tree.actions(node).zip(&want) {
                assert!((got.prob(action) - p).abs() < 1e-12, "{node}: {action:?}");
            }
            decisions += 1;
            let acts: Vec<Action> = tree.actions(node).collect();
            let i = match acts.iter().position(|&x| x == Action::Call) {
                Some(c) if unopened(&real) && player != 1 && rng.below(2) == 0 => {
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
