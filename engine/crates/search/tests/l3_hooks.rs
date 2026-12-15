//! L3's hooks in a street solve (`docs/research/runs/l3/DESIGN.md`, 5.3 and 5.4;
//! `search::solve::Extras`): restrictions asked node by node, combos kept whatever the prune,
//! a best response's value for a given range, and a player's gift table. On a pot of two at a
//! six-max table, on the flop (leaves checked down), the turn and the river: left at their
//! defaults, or restricted at p = 0, the solve is the plain one bit for bit; at p = 1 the
//! restricted rows are the fixed ones; kept combos join the solve at their weights; the two
//! best responses give the solve's own measure; the restricted solve against the same range
//! with the model equal to that range is the reference; one that plays a far-off model at
//! p = 1 is more exploitable than the reference; and the gift table has a row at each of the
//! player's decisions. Misfits are errors, never panics.

use abstract_game::Menus;
use lbr::PublicState;
use nlhe::{parse_card, Action, Card, Config, Deal, State, Street};
use search::cards::{blocked, combo_cards, NUM_COMBOS};
use search::solve::{
    live_combos, live_combos_keeping, solve_street_with, Extras, Inputs, LeafBlueprint, Restrict, Settings,
    StreetSolve,
};
use search::street::{Kind, StreetTree};

use Action::{Call, Check, Fold, RaiseTo};

fn cards(s: &str) -> Vec<Card> {
    s.split_whitespace().map(|c| parse_card(c).unwrap()).collect()
}

fn hand(stacks: &[u32], button: usize, holes: &str, board: &str) -> State {
    let config = Config::new(stacks, 50, 100, 0, button).unwrap();
    let h = cards(holes);
    let hole: Vec<[Card; 2]> = h.chunks(2).map(|p| [p[0], p[1]]).collect();
    let board: [Card; 5] = cards(board).try_into().unwrap();
    State::new(&config, Deal::new(&hole, board).unwrap()).unwrap()
}

fn play(state: &mut State, actions: &[Action]) {
    for &a in actions {
        state.apply(a).unwrap();
    }
}

const SIX: &str = "2c 3c 4d 5d 6h 7h 8s 9s Tc Jc Qd Kd";
const BOARD: &str = "Ah Kh 7d 2s 9h";

struct NoLeaves;

impl LeafBlueprint for NoLeaves {
    fn leaf_bucket(&self, hole: [Card; 2], _: &[Card]) -> u64 {
        (hole[0] % 9) as u64
    }
    fn leaf_node(&self, _: &PublicState<'_>) -> Option<u32> {
        None
    }
}

/// Two ranges over the 1,326 combos, made up but fixed; a few combos of each at a weight
/// below the prune.
fn ranges() -> [Vec<f64>; 2] {
    [0u64, 1].map(|p| {
        (0..NUM_COMBOS)
            .map(|c| {
                let [a, b] = combo_cards(c);
                let h = (a as u64 * 53 + b as u64 + 7 * p) % 11;
                match h {
                    0 => 1e-6,
                    1 | 2 => 0.0,
                    _ => h as f64 / 10.0,
                }
            })
            .collect()
    })
}

/// A model's range for the player in position: the same combos, reweighted (some to nearly
/// nothing, some to nothing at all, a few more than before).
fn model_range(r: &[f64]) -> Vec<f64> {
    r.iter()
        .enumerate()
        .map(|(c, &w)| match c % 5 {
            0 => 0.0,
            1 => w * 1e-5,
            2 => (w * 3.0).min(1.0),
            _ => w,
        })
        .collect()
}

fn settings() -> Settings {
    Settings {
        flop_iterations: 60,
        turn_iterations: 40,
        river_iterations: 200,
        flop_target: 0.0,
        turn_target: 0.0,
        river_target: 0.0,
        flop_parallel: false,
        ..Settings::default()
    }
}

/// Seat 3's open called by the button, both blinds folded: the flop, the turn and the river
/// after checks.
fn streets() -> Vec<State> {
    let mut t = hand(&[10_000; 6], 0, SIX, BOARD);
    play(&mut t, &[RaiseTo(250), Fold, Fold, Call, Fold, Fold]);
    let mut out = Vec::new();
    for street in [Street::Flop, Street::Turn, Street::River] {
        assert_eq!(t.street(), street);
        out.push(t.clone());
        play(&mut t, &[Check, Check]);
    }
    out
}

fn solve(state: &State, weights: [&[f64]; 2], extras: &Extras<'_>) -> Result<StreetSolve, search::solve::SolveError> {
    let inputs = Inputs {
        start: state,
        board: state.board(),
        weights,
        extras: Vec::new(),
        frozen: Vec::new(),
        searcher: 0,
    };
    solve_street_with(&NoLeaves, None, extras, &Menus::standard(), &settings(), &inputs, None)
}

fn same(a: &StreetSolve, b: &StreetSolve) {
    assert_eq!(a.combos, b.combos);
    assert_eq!(a.strategy, b.strategy, "the strategies, bit for bit");
    assert_eq!(a.iterations, b.iterations);
    assert_eq!(a.exploitability.to_bits(), b.exploitability.to_bits());
}

/// The model's rows at a node: uneven, some entries 0, a function of the combo and node.
fn model_rows(tree: &StreetTree, id: usize, combos: &[usize]) -> Vec<f64> {
    let Kind::Decision { actions, .. } = &tree.nodes[id].kind else {
        panic!("a decision")
    };
    let k = actions.len();
    let mut rows = Vec::with_capacity(combos.len() * k);
    for &c in combos {
        let z = (c as u64).wrapping_mul(0x9E37_79B9_7F4A_7C15) ^ (id as u64).wrapping_mul(0xBF58_476D_1CE4_E5B9);
        let row: Vec<f64> = (0..k).map(|a| ((z >> (5 * a + 3)) & 7) as f64).collect();
        let total: f64 = row.iter().sum();
        if total > 0.0 {
            rows.extend(row.iter().map(|x| x / total));
        } else {
            rows.extend(std::iter::repeat_n(1.0 / k as f64, k));
        }
    }
    rows
}

/// Restricts every decision of the player in position (1) to the model at `p`.
fn restrict_ip(p: f64) -> impl Fn(&StreetTree, usize, &[usize]) -> Option<(f64, Vec<f64>)> + Sync {
    move |tree: &StreetTree, id: usize, combos: &[usize]| match &tree.nodes[id].kind {
        Kind::Decision { player: 1, .. } => Some((p, model_rows(tree, id, combos))),
        _ => None,
    }
}

#[test]
fn defaults_and_p_zero_are_the_plain_solve_bit_for_bit() {
    let r = ranges();
    let zero = restrict_ip(0.0);
    let none = |_: &StreetTree, _: usize, _: &[usize]| None;
    for state in streets() {
        let plain = solve(&state, [&r[0], &r[1]], &Extras::default()).unwrap();
        assert!(plain.best_response_value.is_none() && plain.gifts.is_none());
        let a = solve(&state, [&r[0], &r[1]], &Extras { restrict: Some(&zero as &Restrict<'_>), ..Extras::default() })
            .unwrap();
        same(&plain, &a);
        let b = solve(&state, [&r[0], &r[1]], &Extras { restrict: Some(&none as &Restrict<'_>), ..Extras::default() })
            .unwrap();
        same(&plain, &b);
        // Kept combos the range has live already change nothing.
        let (live, _) = live_combos(&r[1], lbr::card_mask(state.board()), settings().prune);
        let c = solve(&state, [&r[0], &r[1]], &Extras { keep: [None, Some(&live)], ..Extras::default() }).unwrap();
        same(&plain, &c);
        // Asking for the measures changes nothing else.
        let d = solve(
            &state,
            [&r[0], &r[1]],
            &Extras { best_response_for: Some((1, &r[1])), gifts: Some((1, 0.02)), ..Extras::default() },
        )
        .unwrap();
        same(&plain, &d);
    }
}

#[test]
fn at_p_one_the_restricted_rows_are_the_fixed_ones() {
    let r = ranges();
    let one = restrict_ip(1.0);
    let half = restrict_ip(0.5);
    for state in streets() {
        let s = solve(&state, [&r[0], &r[1]], &Extras { restrict: Some(&one as &Restrict<'_>), ..Extras::default() })
            .unwrap();
        let h = solve(&state, [&r[0], &r[1]], &Extras { restrict: Some(&half as &Restrict<'_>), ..Extras::default() })
            .unwrap();
        let mut checked = 0;
        for (id, node) in s.tree.nodes.iter().enumerate() {
            if let Kind::Decision { player: 1, .. } = node.kind {
                let fixed = model_rows(&s.tree, id, &s.combos[1]);
                for (x, f) in s.strategy[id].iter().zip(&fixed) {
                    assert!((*x as f64 - f).abs() < 1e-6, "{:?} node {id}: {x} {f}", state.street());
                }
                // At p = 0.5, at least half the fixed rows.
                for (x, f) in h.strategy[id].iter().zip(&fixed) {
                    assert!(*x as f64 >= 0.5 * f - 1e-6);
                }
                checked += 1;
            }
        }
        assert!(checked >= 2, "{checked}");
    }
}

#[test]
fn kept_combos_join_the_solve_at_their_weights() {
    let r = ranges();
    for state in streets() {
        let mask = lbr::card_mask(state.board());
        let prune = settings().prune;
        let (live, w) = live_combos(&r[1], mask, prune);
        // Combos below the prune, at 0, and on the board.
        let below: Vec<usize> = (0..NUM_COMBOS).filter(|&c| r[1][c] == 1e-6 && !blocked(c, mask)).take(5).collect();
        let nothing: Vec<usize> = (0..NUM_COMBOS).filter(|&c| r[1][c] == 0.0 && !blocked(c, mask)).take(3).collect();
        let board: Vec<usize> = (0..NUM_COMBOS).filter(|&c| blocked(c, mask)).take(2).collect();
        assert_eq!((below.len(), nothing.len(), board.len()), (5, 3, 2));
        let keep: Vec<usize> = below.iter().chain(&nothing).chain(&board).copied().collect();
        let (kc, kw) = live_combos_keeping(&r[1], mask, prune, Some(&keep));
        assert_eq!(kc.len(), live.len() + 8);
        let max = live.iter().zip(&w).find(|(_, &x)| x == 1.0).map(|(&c, _)| r[1][c]).unwrap();
        for (c, x) in kc.iter().zip(&kw) {
            assert!(!blocked(*c, mask));
            assert_eq!(*x, r[1][*c] / max);
            if let Ok(i) = live.binary_search(c) {
                assert_eq!(w[i], *x);
            } else {
                assert!(below.contains(c) || nothing.contains(c));
            }
        }
        let s = solve(&state, [&r[0], &r[1]], &Extras { keep: [None, Some(&keep)], ..Extras::default() }).unwrap();
        assert_eq!(s.combos[1], kc);
    }
}

#[test]
fn the_two_best_responses_give_the_solve_s_measure() {
    let r = ranges();
    for state in streets() {
        let b = [0, 1].map(|j| {
            solve(&state, [&r[0], &r[1]], &Extras { best_response_for: Some((j, &r[j])), ..Extras::default() })
                .unwrap()
        });
        same(&b[0], &b[1]);
        let pot = state.pot() as f64;
        let v = [0, 1].map(|j| b[j].best_response_value.unwrap());
        let measure = (v[0] + v[1] - pot) / 2.0 / pot;
        assert!(
            (measure - b[0].exploitability).abs() < 1e-9,
            "{:?}: {measure} {}",
            state.street(),
            b[0].exploitability
        );
    }
}

#[test]
fn a_restricted_solve_is_measured_against_the_reference_range() {
    let r = ranges();
    for state in streets() {
        let mask = lbr::card_mask(state.board());
        let (s_live, _) = live_combos(&r[1], mask, settings().prune);
        let ask = Extras { best_response_for: Some((1, &r[1])), gifts: Some((1, 0.02)), ..Extras::default() };
        let reference = solve(&state, [&r[0], &r[1]], &ask).unwrap();
        let d_ref = reference.best_response_value.unwrap();
        // The gift table: a row at each of IP's decisions, one entry per action, finite.
        let gifts = reference.gifts.as_ref().unwrap();
        assert_eq!(gifts.len(), reference.tree.nodes.len());
        let mut nonzero = 0;
        for (id, node) in reference.tree.nodes.iter().enumerate() {
            match (&node.kind, &gifts[id]) {
                (Kind::Decision { player: 1, actions, .. }, Some(g)) => {
                    assert_eq!(g.len(), actions.len());
                    assert!(g.iter().all(|x| x.is_finite()));
                    nonzero += g.iter().filter(|x| x.abs() > 1e-9).count();
                }
                (Kind::Decision { player: 1, .. }, None) => panic!("no gifts at IP's node {id}"),
                (_, None) => {}
                (_, Some(_)) => panic!("gifts at node {id}, not IP's"),
            }
        }
        assert!(nonzero > 0);
        // The model is the range itself, unrestricted: the reference to the bit.
        let same_model = solve(
            &state,
            [&r[0], &r[1]],
            &Extras { keep: [None, Some(&s_live)], best_response_for: Some((1, &r[1])), ..Extras::default() },
        )
        .unwrap();
        assert_eq!(same_model.best_response_value.unwrap().to_bits(), d_ref.to_bits());
        // A far-off model played at p = 1 on IP's decisions, with the model's range: OOP
        // answers the model, and IP holding the reference range takes more from it.
        let model = model_range(&r[1]);
        let one = restrict_ip(1.0);
        let x = solve(
            &state,
            [&r[0], &model],
            &Extras {
                restrict: Some(&one as &Restrict<'_>),
                keep: [None, Some(&s_live)],
                best_response_for: Some((1, &r[1])),
                ..Extras::default()
            },
        )
        .unwrap();
        // Every combo of the reference range is in the restricted solve, and more.
        for c in &s_live {
            assert!(x.combos[1].binary_search(c).is_ok());
        }
        let d = x.best_response_value.unwrap() - d_ref;
        assert!(d > 0.0, "{:?}: D = {d}", state.street());
        // Without the kept combos, the measure is refused.
        let err = solve(
            &state,
            [&r[0], &model],
            &Extras { best_response_for: Some((1, &r[1])), ..Extras::default() },
        )
        .unwrap_err();
        assert!(err.0.contains("left out"), "{}", err.0);
    }
}

#[test]
fn a_restriction_that_does_not_fit_is_an_error() {
    let r = ranges();
    let short = |tree: &StreetTree, id: usize, combos: &[usize]| match &tree.nodes[id].kind {
        Kind::Decision { player: 1, .. } => {
            let mut rows = model_rows(tree, id, combos);
            rows.pop();
            Some((0.5, rows))
        }
        _ => None,
    };
    let unnormed = |tree: &StreetTree, id: usize, combos: &[usize]| match &tree.nodes[id].kind {
        Kind::Decision { player: 1, .. } => Some((0.5, model_rows(tree, id, combos).iter().map(|x| x * 2.0).collect())),
        _ => None,
    };
    let big_p = |tree: &StreetTree, id: usize, combos: &[usize]| match &tree.nodes[id].kind {
        Kind::Decision { player: 1, .. } => Some((1.5, model_rows(tree, id, combos))),
        _ => None,
    };
    for state in streets() {
        for f in [&short as &Restrict<'_>, &unnormed, &big_p] {
            let err = solve(&state, [&r[0], &r[1]], &Extras { restrict: Some(f), ..Extras::default() }).unwrap_err();
            assert!(err.0.contains("does not fit"), "{}", err.0);
        }
    }
}
