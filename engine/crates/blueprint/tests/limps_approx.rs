//! Cheap limp handling (`docs/research/runs/phase8b/s1a/limps_approx/`), each off by default:
//!
//! - `ReadRules::limp_hu` (`read=limp-hu`): on a tree where only the small blind may limp, a
//!   hand that reached the flop with two players after one limp by another seat (nobody
//!   raising, the small blind folded) is read after the flop as the tree's own limped pot, the
//!   small blind's complete and the big blind's check: the real big blind plays the abstract
//!   small blind's seat and the limper the abstract big blind's. Everywhere else play is the
//!   default's, bit for bit, and on a tree with limps the rule changes nothing. Play, the range
//!   interface and the mapped range reading agree.
//! - `LimpRoute` (`route:<base>;<patch>[;<scope>]`): the patch answers exactly at the
//!   decisions of a player who saw a limp (a call of the big blind before any raise by a seat
//!   other than the small blind) before acting, within its scope, and the base everywhere
//!   else, bit for bit, in play and in the range interface.

mod common;

use abstract_game::TableGame;
use blueprint::{
    open_route, with_limp, LimpRoute, LimpRule, Load, ReadRules, RouteScope, StrategyFile,
    TableBlueprint,
};
use cfr::{Mccfr, MccfrConfig, Rng, Sampling, Solver};
use common::{deal, real_table, table_menus, table_play, table_trained, Category};
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, State, Street};

const ITERATIONS: u64 = if cfg!(debug_assertions) { 300 } else { 3_000 };

/// A table blueprint where every seat may limp, trained for `iterations` on one thread.
fn limp_blueprint(players: usize, stack_bb: u32, iterations: u64) -> TableBlueprint<Category> {
    let menus = with_limp(table_menus(), Some(LimpRule::Everyone));
    let game = || TableGame::new(players, stack_bb, &menus, Category, 1 << 22).unwrap();
    let mut solver = Mccfr::new(game(), MccfrConfig::new(Sampling::External, 9));
    solver.run(iterations);
    let file = StrategyFile::from_table_solver(&solver, None, None, 0.0).file;
    TableBlueprint::new(game(), file).unwrap()
}

/// A random legal action that limps often: before anyone raises, a call (or the big blind's
/// check) four times in ten, a fold three in ten; after the flop mostly checks and calls, so
/// that many hands reach it; raises of any size.
fn action(state: &State, rng: &mut Rng) -> Action {
    let legal = state.legal_actions();
    let passive = if legal.check {
        Action::Check
    } else {
        Action::Call
    };
    let unraised = state.street() == Street::Preflop
        && state
            .history()
            .iter()
            .all(|m| !matches!(m.action, Action::RaiseTo(_)));
    let roll = rng.below(10);
    let raise = |rng: &mut Rng| {
        legal.raise.map(|r| match rng.below(3) {
            0 => Action::RaiseTo(r.min_to),
            1 => Action::RaiseTo(r.max_to),
            _ => Action::RaiseTo(r.min_to + rng.below((r.max_to - r.min_to + 1) as usize) as u32),
        })
    };
    let (call_below, fold_below) = if unraised { (4, 7) } else { (6, 8) };
    if roll < call_below {
        passive
    } else if roll < fold_below {
        if legal.fold {
            Action::Fold
        } else {
            passive
        }
    } else {
        raise(rng).unwrap_or(passive)
    }
}

fn probs_of<S: Strategy>(s: &S, state: &State, hole: [Card; 2]) -> ActionProbs {
    let mut out = ActionProbs::new();
    s.action_probs(&PublicState::new(state), hole, &mut out);
    out
}

/// The test's own reading of the rule's hands: the limper's seat when `public` is after the
/// flop of a pot that reached it with two players after one limp by a seat other than the
/// small blind, nobody raising and the small blind folded.
fn heads_up_limp(public: &PublicState<'_>) -> Option<usize> {
    if public.street() == Street::Preflop {
        return None;
    }
    let pre: Vec<_> = public
        .history()
        .iter()
        .filter(|m| m.street == Street::Preflop)
        .collect();
    if pre.iter().any(|m| matches!(m.action, Action::RaiseTo(_))) {
        return None;
    }
    let calls: Vec<usize> = pre
        .iter()
        .filter(|m| m.action == Action::Call)
        .map(|m| m.seat as usize)
        .collect();
    let folds = pre.iter().filter(|m| m.action == Action::Fold).count();
    match calls.as_slice() {
        [x] if *x != public.small_blind_seat() && public.num_players() - folds == 2 => Some(*x),
        _ => None,
    }
}

/// The tree's own limped pot before the flop: everyone folds to the small blind (abstract
/// seat 1), who completes, and the big blind (2) checks. The line and the flop's node.
fn own_limped_pot(bp: &TableBlueprint<Category>) -> (Vec<(usize, Action)>, u32) {
    let tree = bp.game().tree();
    let mut at = 0u32;
    let mut line = Vec::new();
    while tree.node(at).street == Street::Preflop {
        let p = tree.node(at).player as usize;
        let want = match p {
            1 => Action::Call,
            2 => Action::Check,
            _ => Action::Fold,
        };
        let j = tree.actions(at).position(|a| a == want).unwrap();
        line.push((p, want));
        at = match tree.next(at, j) {
            abstract_game::TableNext::Node(next) => next,
            abstract_game::TableNext::End(_) => panic!("the limped pot ends before the flop"),
        };
    }
    (line, at)
}

#[test]
fn the_limp_hu_rule_is_named_and_off_by_default() {
    assert!(!ReadRules::default().limp_hu);
    let on = ReadRules {
        limp_hu: true,
        ..ReadRules::default()
    };
    assert_eq!(ReadRules::parse("limp-hu").unwrap(), on);
    assert_eq!(on.name(), "limp-hu");
    assert_eq!(ReadRules::parse(&on.name()).unwrap(), on);
    assert_eq!(
        ReadRules::split("six.bps?tables=k10&read=never-all-in+limp-hu").unwrap(),
        (
            "six.bps?tables=k10",
            ReadRules {
                never_all_in: true,
                limp_hu: true,
                ..ReadRules::default()
            }
        )
    );
}

#[test]
fn limp_hu_reads_a_heads_up_limped_pot_as_the_trees_own_and_changes_nothing_else() {
    for n in [3, 4, 6] {
        let stack_bb = 40;
        let solver = table_trained(n, stack_bb, ITERATIONS);
        let default = table_play(&solver);
        let hu = table_play(&solver).with_read_rules(ReadRules {
            limp_hu: true,
            ..ReadRules::default()
        });
        let (own_line, own_flop) = own_limped_pot(&hu);
        let mut rng = Rng::new(31 + n as u64);
        let (mut same, mut read, mut first) = (0, 0, 0);
        for hand in 0..1_500 {
            let cards = deal(&mut rng, 2 * n + 5);
            let hole: Vec<[Card; 2]> = (0..n).map(|k| [cards[2 * k], cards[2 * k + 1]]).collect();
            let board: [Card; 5] = cards[2 * n..].try_into().unwrap();
            let button = hand % n;
            let mut real = real_table(stack_bb * 100, button, &hole, board);
            // A third of the hands follow the rule's pattern before the flop: a seat other
            // than the blinds limps, the others fold and the big blind checks.
            let limper = (hand % 3 == 0).then(|| {
                let public = PublicState::new(&real);
                let blinds = [public.small_blind_seat(), public.big_blind_seat()];
                let others: Vec<usize> = (0..n).filter(|s| !blinds.contains(s)).collect();
                others[rng.below(others.len())]
            });
            while let Some(seat) = real.current_player() {
                let public = PublicState::new(&real);
                let mine = hole[(seat + n - button) % n];
                match heads_up_limp(&public) {
                    None => {
                        // Not the rule's hand: the default reading and play, bit for bit.
                        assert_eq!(hu.reading(&public), default.reading(&public));
                        assert_eq!(
                            probs_of(&hu, &real, mine).as_slice(),
                            probs_of(&default, &real, mine).as_slice()
                        );
                        assert_eq!(
                            hu.decision_points_mapped(&public),
                            default.decision_points_mapped(&public)
                        );
                        same += 1;
                    }
                    Some(limper) => {
                        // The tree's own limped pot, then the real moves after the flop with
                        // the big blind as the abstract small blind and the limper as the
                        // abstract big blind.
                        let bb = public.big_blind_seat();
                        let (node, line) = hu.reading(&public);
                        assert_eq!(line[..own_line.len()], own_line[..]);
                        let after: Vec<_> = real
                            .history()
                            .iter()
                            .filter(|m| m.street != Street::Preflop)
                            .collect();
                        for (m, &(abs_seat, _)) in after.iter().zip(&line[own_line.len()..]) {
                            let want = if m.seat as usize == bb {
                                1
                            } else {
                                assert_eq!(m.seat as usize, limper);
                                2
                            };
                            assert_eq!(abs_seat, want);
                        }
                        if after.is_empty() {
                            // The first decision after the flop: the big blind's, at the
                            // tree's own limped flop.
                            assert_eq!(seat, bb);
                            assert_eq!(node, Some(own_flop));
                            assert_eq!(hu.decision_points_mapped(&public), vec![(own_flop, 1.0)]);
                            first += 1;
                        }
                        if let Some(at) = node {
                            let mapped = hu.decision_points_mapped(&public);
                            assert!(mapped.iter().any(|&(x, _)| x == at), "{mapped:?} {at}");
                        }
                        read += 1;
                    }
                }
                // Play and the range interface agree, with the rule or without.
                let got = probs_of(&hu, &real, mine);
                let total: f64 = got.as_slice().iter().map(|&(_, p)| p).sum();
                assert!((total - 1.0).abs() < 1e-9);
                for &(a, p) in got.as_slice() {
                    let mut range = [0.0];
                    hu.action_prob_for_range(&public, a, &[mine], &mut range);
                    assert!((range[0] - p).abs() < 1e-12, "{a:?} {p} {}", range[0]);
                    assert!(real.legal_actions().allows(a), "{a:?}");
                }
                let a = match limper {
                    Some(limper) if real.street() == Street::Preflop => {
                        if seat == limper {
                            Action::Call
                        } else if seat == public.big_blind_seat() {
                            Action::Check
                        } else {
                            Action::Fold
                        }
                    }
                    _ => action(&real, &mut rng),
                };
                real.apply(a).unwrap();
            }
        }
        assert!(
            same > 1_000 && read > 300 && first > 300,
            "{n}: {same} {read} {first}"
        );
    }
}

#[test]
fn limp_hu_changes_nothing_on_a_tree_with_limps() {
    let n = 4;
    let stack_bb = 40;
    let plain = limp_blueprint(n, stack_bb, ITERATIONS);
    let solver_game = || {
        let menus = with_limp(table_menus(), Some(LimpRule::Everyone));
        TableGame::new(n, stack_bb, &menus, Category, 1 << 22).unwrap()
    };
    let mut solver = Mccfr::new(solver_game(), MccfrConfig::new(Sampling::External, 9));
    solver.run(ITERATIONS);
    let file = StrategyFile::from_table_solver(&solver, None, None, 0.0).file;
    let hu = TableBlueprint::new(solver_game(), file)
        .unwrap()
        .with_read_rules(ReadRules {
            limp_hu: true,
            ..ReadRules::default()
        });
    let mut rng = Rng::new(5);
    let mut rules_hands = 0;
    for hand in 0..300 {
        let cards = deal(&mut rng, 2 * n + 5);
        let hole: Vec<[Card; 2]> = (0..n).map(|k| [cards[2 * k], cards[2 * k + 1]]).collect();
        let board: [Card; 5] = cards[2 * n..].try_into().unwrap();
        let button = hand % n;
        let mut real = real_table(stack_bb * 100, button, &hole, board);
        while let Some(seat) = real.current_player() {
            let public = PublicState::new(&real);
            rules_hands += heads_up_limp(&public).is_some() as usize;
            let mine = hole[(seat + n - button) % n];
            assert_eq!(hu.reading(&public), plain.reading(&public));
            assert_eq!(
                probs_of(&hu, &real, mine).as_slice(),
                probs_of(&plain, &real, mine).as_slice()
            );
            let a = action(&real, &mut rng);
            real.apply(a).unwrap();
        }
    }
    assert!(rules_hands > 30, "{rules_hands}");
}

/// The test's own routing: the limps before `seat` first acted, and whether the hand reached
/// the flop with two players, nobody raising before it.
fn limps_before(public: &PublicState<'_>, seat: usize) -> usize {
    let mut limps = 0;
    for m in public.history() {
        if m.street != Street::Preflop || m.seat as usize == seat {
            break;
        }
        if let Action::RaiseTo(_) = m.action {
            break;
        }
        if m.action == Action::Call && m.seat as usize != public.small_blind_seat() {
            limps += 1;
        }
    }
    limps
}

fn unraised_two_at_flop(public: &PublicState<'_>) -> bool {
    let pre: Vec<_> = public
        .history()
        .iter()
        .filter(|m| m.street == Street::Preflop)
        .collect();
    public.street() != Street::Preflop
        && pre.iter().all(|m| !matches!(m.action, Action::RaiseTo(_)))
        && public.num_players() - pre.iter().filter(|m| m.action == Action::Fold).count() == 2
}

#[test]
fn the_router_asks_the_patch_exactly_in_limped_pots_within_its_scope() {
    let n = 4;
    let stack_bb = 40;
    let base = table_play(&table_trained(n, stack_bb, ITERATIONS));
    let patch = limp_blueprint(n, stack_bb, ITERATIONS);
    let scopes = [
        RouteScope::All,
        RouteScope::Pre,
        RouteScope::Post,
        RouteScope::One,
        RouteScope::HuPost,
    ];
    for scope in scopes {
        assert_eq!(RouteScope::parse(scope.name()).unwrap(), scope);
        let route = LimpRoute::new(&base, &patch, scope);
        let mut rng = Rng::new(77);
        let (mut patched, mut based, mut sb_complete_only) = (0, 0, 0);
        for hand in 0..1_000 {
            let cards = deal(&mut rng, 2 * n + 5);
            let hole: Vec<[Card; 2]> = (0..n).map(|k| [cards[2 * k], cards[2 * k + 1]]).collect();
            let board: [Card; 5] = cards[2 * n..].try_into().unwrap();
            let button = hand % n;
            let mut real = real_table(stack_bb * 100, button, &hole, board);
            while let Some(seat) = real.current_player() {
                let public = PublicState::new(&real);
                let limps = limps_before(&public, seat);
                let pre = public.street() == Street::Preflop;
                let want = limps > 0
                    && match scope {
                        RouteScope::All => true,
                        RouteScope::Pre => pre,
                        RouteScope::Post => !pre,
                        RouteScope::One => limps == 1,
                        RouteScope::HuPost => unraised_two_at_flop(&public),
                    };
                assert_eq!(route.routes(&public), want, "{scope:?}");
                let sb_called = public.history().iter().any(|m| {
                    m.street == Street::Preflop
                        && m.action == Action::Call
                        && m.seat as usize == public.small_blind_seat()
                });
                if limps == 0 && sb_called {
                    sb_complete_only += 1;
                }
                let mine = hole[(seat + n - button) % n];
                let got = probs_of(&route, &real, mine);
                let other = hole[(seat + 1 + n - button) % n];
                let hands = [mine, other];
                let mut range = [0.0; 2];
                let mut expected = [0.0; 2];
                let a = got.as_slice()[0].0;
                route.action_prob_for_range(&public, a, &hands, &mut range);
                if want {
                    assert_eq!(got.as_slice(), probs_of(&patch, &real, mine).as_slice());
                    patch.action_prob_for_range(&public, a, &hands, &mut expected);
                    patched += 1;
                } else {
                    assert_eq!(got.as_slice(), probs_of(&base, &real, mine).as_slice());
                    base.action_prob_for_range(&public, a, &hands, &mut expected);
                    based += 1;
                }
                assert_eq!(range, expected);
                let a = action(&real, &mut rng);
                real.apply(a).unwrap();
            }
        }
        // The heads-up limped pots after the flop are the rarest scope.
        let enough = if scope == RouteScope::HuPost { 60 } else { 200 };
        assert!(
            patched > enough && based > 200,
            "{scope:?}: {patched} {based}"
        );
        assert!(sb_complete_only > 10, "{sb_complete_only}");
        assert!(route.routed_share() > 0.0 && route.routed_share() < 1.0);
    }
}

#[test]
fn route_names_are_checked() {
    for bad in ["a.bps", "a.bps;b.bps;sometimes", "a.bps;b.bps;all;x"] {
        assert!(open_route(bad, Load::Read).is_err(), "{bad}");
    }
    let e = RouteScope::parse("both").unwrap_err();
    assert!(e.contains("hupost"), "{e}");
    let e = open_route("/nonexistent/a.bps;/nonexistent/b.bps", Load::Read)
        .err()
        .expect("a missing file");
    assert!(e.contains("/nonexistent/a.bps"), "{e}");
}
