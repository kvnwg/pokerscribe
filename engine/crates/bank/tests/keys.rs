//! The EV-loss tool's own checks (ROADMAP section 3, "S0.3 EV-loss tool"), on the answer
//! keys' 30 river spots (`data/answer_keys`, TexasSolver's answers, run outside the repo as
//! a black box):
//!
//! 1. TexasSolver's answer at each spot's first decision (out of position) loses, against
//!    our reference's action values, less than the reference's own error (its NashConv)
//!    plus 0.2% of the pot.
//! 2. On 20 planted mistakes (the first 20 river keys that aren't trivial; the quarter of
//!    the hands with most at stake play their worst action), the loss measured against a
//!    reference solved as the bank solves (`reference::staged_subgame`, `Settings`) matches
//!    the exact loss within 10%, and within twice the reference's value drift (the error
//!    bar the bank keeps with every reference); exact: against a solve 25 times closer to
//!    equilibrium than the reference. The arithmetic itself matches the strategy's value
//!    walked through the whole tree to 1e-9 of the pot.
//!
//! References are our own solves (`subgame`), with the bank's code (`subgame_hands`).

use std::path::{Path, PathBuf};

use bank::evloss::loss;
use bank::reference::{staged_subgame, subgame_hands, Settings, Staged};
use bank::Reference;
use subgame::exploit::{strategy_value, Policy};
use subgame::result::strategy_from_records;
use subgame::{solve, Game, ResultFile, Solution, SolveConfig, Spot, Strategy, OOP};

fn keys_dir() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join("../../../data/answer_keys")
}

fn river_ids() -> Vec<String> {
    (1..=30).map(|i| format!("r{i:02}")).collect()
}

fn game(id: &str) -> Game {
    let spot = Spot::load(&keys_dir().join("spots").join(format!("{id}.json"))).unwrap();
    Game::new(spot).unwrap()
}

fn solved(game: &Game, target: f64) -> Solution {
    solve(
        game,
        &SolveConfig {
            target_exploitability: target,
            max_iterations: Some(200_000),
            time_ms: None,
            threads: 1,
            method: Default::default(),
            precision: Default::default(),
        },
    )
}

/// The reference at the root, in chips, as the bank keeps it, from a strategy with this
/// exploitability and value drift.
fn reference(
    game: &Game,
    strategy: &Strategy,
    iterations: u32,
    exploitability: f64,
    drift: f64,
) -> Reference {
    let pot = game.spot.pot;
    let teacher = 2.0 * exploitability;
    Reference {
        solver: "subgame".into(),
        menu: "the key's".into(),
        iterations: iterations as u64,
        seconds: 0.0,
        pot_bb: pot,
        nash_conv_bb: teacher * pot,
        teacher_error: teacher,
        tolerance: bank::tolerance(teacher),
        value_drift: drift,
        actions: game.tree.nodes[0]
            .actions()
            .iter()
            .map(|a| a.token())
            .collect(),
        hands: subgame_hands(game, strategy, 0, OOP, 0.0, 1.0, false),
        pruned: 0.0,
    }
}

/// The bank's reference at the root: solved as the bank solves a river.
fn bank_reference(game: &Game) -> (Reference, Staged) {
    let settings = Settings::default();
    let pot = game.spot.pot;
    let staged = staged_subgame(
        game,
        settings.river_target,
        &settings,
        0,
        OOP,
        0.0,
        1.0,
        pot,
        false,
    )
    .unwrap();
    let r = reference(
        game,
        &staged.strategy,
        staged.iterations,
        staged.exploitability,
        staged.drift,
    );
    (r, staged)
}

/// A reference from `subgame::solve` to `target`.
fn solved_reference(game: &Game, target: f64) -> (Reference, Solution) {
    let s = solved(game, target);
    (
        reference(game, &s.strategy, s.iterations, s.exploitability, 0.0),
        s,
    )
}

/// Each hand's row of `strategy` at the root.
fn root_rows(game: &Game, strategy: &Strategy) -> Vec<Vec<f64>> {
    (0..game.combos[OOP].len())
        .map(|i| strategy.row(game, 0, i).to_vec())
        .collect()
}

#[test]
fn texassolvers_answers_lose_under_the_references_error_plus_a_fifth_of_a_percent() {
    let mut worst = (String::new(), f64::NEG_INFINITY);
    for id in river_ids() {
        let game = game(&id);
        let (r, _) = bank_reference(&game);
        let file =
            ResultFile::load(&keys_dir().join("texassolver").join(format!("{id}.jsonl"))).unwrap();
        let (theirs, filled) = strategy_from_records(&game, &file.nodes).unwrap();
        assert_eq!(filled, 0, "{id}: the key answers every node");
        // Every hand of OOP's range meets some hand of IP's on these spots.
        assert_eq!(r.hands.len(), game.combos[OOP].len());
        let lost = loss(&r, &root_rows(&game, &theirs)) / r.pot_bb;
        let bound = r.teacher_error + 0.002;
        assert!(
            lost < bound,
            "{id}: TexasSolver's answer loses {:.4}% of the pot, over {:.4}%",
            100.0 * lost,
            100.0 * bound
        );
        if lost - bound > worst.1 {
            worst = (id.clone(), lost - bound);
        }
    }
    println!(
        "closest to the bound: {} ({:+.4}% of the pot)",
        worst.0,
        100.0 * worst.1
    );
}

/// `base` with the root's rows replaced.
struct RootRows<'a> {
    base: &'a Strategy,
    rows: Vec<f64>,
}

impl Policy for RootRows<'_> {
    fn probs(&self, node: usize, out: &mut [f64]) {
        if node == 0 {
            out.copy_from_slice(&self.rows);
        } else {
            self.base.probs(node, out);
        }
    }
}

#[test]
fn planted_mistakes_are_measured_within_ten_percent_of_their_exact_loss() {
    // The trivial keys (one side always wins) have nothing to lose at the root.
    let planted_on: Vec<String> = river_ids()
        .into_iter()
        .filter(|id| {
            let text = std::fs::read_to_string(keys_dir().join("spots").join(format!("{id}.json")))
                .unwrap();
            let v: serde_json::Value = serde_json::from_str(&text).unwrap();
            !v["tags"].as_array().unwrap().iter().any(|t| t == "trivial")
        })
        .take(20)
        .collect();
    assert_eq!(planted_on.len(), 20);
    for id in planted_on {
        let game = game(&id);
        let (bank_ref, staged) = bank_reference(&game);
        let closer = staged.exploitability / 25.0;
        let (exact_ref, long) = solved_reference(&game, closer);
        assert!(
            long.converged && long.exploitability <= closer,
            "{id}: the long solve"
        );
        // The quarter of the hands with the most to lose (the widest gap between their best
        // and worst actions) play their worst action; the rest play the exact reference's
        // strategy. The worst action is mostly one the hand never plays, often one the
        // whole range never plays, whose value converges much more slowly than the
        // NashConv: the bank's river target is set by this test.
        let k = exact_ref.actions.len();
        let worst = |h: &bank::HandValues| {
            (0..k)
                .min_by(|&a, &b| h.q[a].partial_cmp(&h.q[b]).unwrap())
                .unwrap()
        };
        let gap = |h: &bank::HandValues| {
            let hi = h.q.iter().copied().fold(f64::NEG_INFINITY, f64::max);
            hi - h.q[worst(h)]
        };
        let mut order: Vec<usize> = (0..exact_ref.hands.len()).collect();
        order.sort_by(|&a, &b| {
            gap(&exact_ref.hands[b])
                .partial_cmp(&gap(&exact_ref.hands[a]))
                .unwrap()
                .then(a.cmp(&b))
        });
        let mut wrong = vec![false; order.len()];
        for &i in &order[..order.len() / 4] {
            wrong[i] = true;
        }
        let planted: Vec<Vec<f64>> = exact_ref
            .hands
            .iter()
            .enumerate()
            .map(|(i, h)| {
                if wrong[i] {
                    let w = worst(h);
                    (0..k).map(|a| (a == w) as u8 as f64).collect()
                } else {
                    h.play.clone()
                }
            })
            .collect();
        let exact = loss(&exact_ref, &planted);
        let measured = loss(&bank_ref, &planted);
        let pot = game.spot.pot;
        assert!(exact > 0.01 * pot, "{id}: a real mistake ({exact} chips)");
        assert!(
            (measured - exact).abs() <= 0.10 * exact,
            "{id}: measured {measured:.4} chips against exact {exact:.4}"
        );
        assert!(
            (measured - exact).abs() <= 2.0 * bank_ref.value_drift * pot,
            "{id}: measured {measured:.4} chips against exact {exact:.4}, over twice the drift {}",
            bank_ref.value_drift
        );
        // The arithmetic: the best action at the root against the planted play, each
        // walked through the whole tree with the exact reference everywhere else.
        let flat = |rows: &[Vec<f64>]| rows.iter().flatten().copied().collect::<Vec<f64>>();
        let best: Vec<Vec<f64>> = exact_ref
            .hands
            .iter()
            .map(|h| {
                let top = (0..k)
                    .max_by(|&a, &b| h.q[a].partial_cmp(&h.q[b]).unwrap())
                    .unwrap();
                (0..k).map(|a| (a == top) as u8 as f64).collect()
            })
            .collect();
        let value = |rows: &[Vec<f64>]| {
            strategy_value(
                &game,
                &RootRows {
                    base: &long.strategy,
                    rows: flat(rows),
                },
                OOP,
                false,
            )
        };
        let walked = value(&best) - value(&planted);
        assert!(
            (walked - exact).abs() < 1e-9 * pot,
            "{id}: {walked} walked, {exact} from the values"
        );
        println!(
            "{id}: exact {:.3}% of the pot, measured {:.3}% ({:+.2}%); off by {:.3}% of the pot, twice the drift {:.3}%; {} iterations, exploitability {:.1e}",
            100.0 * exact / pot,
            100.0 * measured / pot,
            100.0 * (measured - exact) / exact,
            100.0 * (measured - exact).abs() / pot,
            200.0 * bank_ref.value_drift,
            staged.iterations,
            staged.exploitability
        );
    }
}
