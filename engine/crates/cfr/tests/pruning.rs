//! Pruning on Leduc, on one thread so that every run is the same each time: plain pruning
//! on one seed, importance-weighted pruning on seeds where plain pruning freezes actions the
//! equilibrium plays, and the option exact wherever it boosts nothing (README, "Pruning").

mod common;

use cfr::{Action, Game, InfoKey, Mccfr, MccfrConfig, Node, Sampling, Solver};
use common::{measure, run_state};
use toygames::Leduc;

/// Leduc's value for player 0 (OpenSpiel, CFR+ to 4e-6).
const LEDUC_VALUE: f64 = -0.085606;

/// The bound of the four-thread test (`tests/parallel.rs`).
const BOUND: f64 = 2.5e-2;

/// The four-thread pruning test's settings: linear weighting to 400,000 and pruning from
/// 100,000 at -10,000 with probability 0.95.
fn settings(seed: u64) -> MccfrConfig {
    MccfrConfig::new(Sampling::External, seed)
        .linear(20_000, 400_000)
        .pruning(100_000, -10_000.0, 0.95)
}

/// 4 million iterations of Leduc under `cfg`: under the bound, the value near Leduc's, and
/// pruning at work.
fn converges(name: &str, cfg: MccfrConfig) {
    let game = Leduc::new(2);
    let mut solver = Mccfr::new(game, cfg);
    solver.run(4_000_000);
    let (expl, value) = measure(&game, &solver);
    let stats = solver.stats();
    println!(
        "{name}: exploitability {expl:.4e}, value {value:.6}, pruned actions {}",
        stats.pruned_actions
    );
    assert!(expl < BOUND, "{name}: exploitability {expl}");
    assert!(
        (value - LEDUC_VALUE).abs() < 2.0 * BOUND,
        "{name}: value {value}"
    );
    let share = stats.pruned_traversals as f64 / (2.0 * 3_900_000.0);
    assert!((share - 0.95).abs() < 0.01, "{name}: pruned share {share}");
    assert!(stats.pruned_actions > 0, "{name}: nothing pruned");
}

/// A regression check on plain pruning that cannot flake. It is one seed, not proof that
/// -10,000 is safe: over seeds 1 to 200, plain pruning ends 6 above the bound (seed 53 at
/// 2.50e-2, seed 110 at 3.96e-2). Seed 1 ends at 1.44e-2.
#[test]
#[cfg_attr(
    debug_assertions,
    ignore = "slow in a debug build: cargo test --release"
)]
fn plain_pruning_converges_on_leduc_on_seed_1() {
    converges("plain pruning, seed 1", settings(1));
}

/// Seeds 53 and 110 are two of the six on which plain pruning ends above the bound
/// (2.50e-2 and 3.96e-2).
#[test]
#[cfg_attr(
    debug_assertions,
    ignore = "slow in a debug build: cargo test --release"
)]
fn importance_weighted_pruning_converges_where_plain_pruning_froze() {
    std::thread::scope(|scope| {
        for seed in [53, 110] {
            scope.spawn(move || {
                converges(
                    &format!("importance-weighted pruning, seed {seed}"),
                    settings(seed).importance_weighted(),
                )
            });
        }
    });
}

#[test]
fn importance_weighting_is_off_unless_asked_for() {
    let plain = MccfrConfig::new(Sampling::External, 1).pruning(10, -1.0, 0.5);
    assert!(!plain.pruning.unwrap().importance_weighted);
    assert!(
        plain
            .importance_weighted()
            .pruning
            .unwrap()
            .importance_weighted
    );
}

#[test]
#[should_panic(expected = "set pruning first")]
fn importance_weighting_needs_pruning() {
    let _ = MccfrConfig::new(Sampling::External, 1).importance_weighted();
}

/// Where the option boosts nothing, the run is the plain run bit for bit: before the warm-up,
/// and with a threshold no regret reaches (every update weighted by 1), with float and with
/// integer regrets. After the warm-up at a threshold that is reached, it differs.
#[test]
fn importance_weighting_changes_nothing_where_it_boosts_nothing() {
    let game = Leduc::new(2);
    let es = MccfrConfig::new(Sampling::External, 7).linear(100, 4_000);
    for base in [es, es.compact(1_000.0).regret_floor(-300.0)] {
        let plain = base.pruning(1_500, -20.0, 0.95);
        let mut a = Mccfr::new(game, plain);
        let mut b = Mccfr::new(game, plain.importance_weighted());
        a.run(1_500);
        b.run(1_500);
        assert_eq!(run_state(&a), run_state(&b), "before the warm-up");
        a.run(2_500);
        b.run(2_500);
        assert!(a.stats().pruned_actions > 0);
        assert_ne!(run_state(&a), run_state(&b), "after the warm-up");

        let never = base.pruning(1_500, -1e12, 0.95);
        let mut c = Mccfr::new(game, never);
        let mut d = Mccfr::new(game, never.importance_weighted());
        c.run(4_000);
        d.run(4_000);
        assert_eq!(c.stats().pruned_actions, 0);
        assert_eq!(
            run_state(&c),
            run_state(&d),
            "a threshold no regret reaches"
        );
    }
}

/// Player 0 alone, no chance: three decisions in a row. At the first, "stop" ends the game at
/// 1 and "on" goes to the second; there "stop" ends it at 0 and "on" goes to the third, where
/// both actions end it at -1. Player 1 never acts. Once the strategy stops at once, each
/// unpruned traversal of player 0 lowers both "on" regrets by exactly 1, and every number is
/// exact in binary.
#[derive(Clone, Copy)]
struct Ladder;

/// A decision (0, 1, 2), or `END + d` for the game ended at decision d.
const END: u8 = 10;

impl Game for Ladder {
    type State = u8;

    fn num_players(&self) -> usize {
        2
    }
    fn root(&self) -> u8 {
        0
    }
    fn node(&self, s: &u8) -> Node {
        if *s < END {
            Node::Player(0)
        } else {
            Node::Terminal
        }
    }
    fn chance_outcomes(&self, _: &u8, _: &mut Vec<(Action, f64)>) {
        unreachable!("no chance")
    }
    fn legal_actions(&self, _: &u8, out: &mut Vec<Action>) {
        out.extend([0, 1]);
    }
    fn apply(&self, s: &mut u8, action: Action) {
        *s = if action == 1 && *s < 2 {
            *s + 1
        } else {
            END + *s
        };
    }
    fn info_key(&self, s: &u8) -> InfoKey {
        *s as InfoKey
    }
    fn utility(&self, s: &u8, player: usize) -> f64 {
        let u = 1.0 - (s - END) as f64;
        if player == 0 {
            u
        } else {
            -u
        }
    }
}

/// The regret of "on" at decisions 0 and 1.
fn on_regrets(solver: &Mccfr<Ladder>) -> [f64; 2] {
    let mut r = [f64::NAN; 2];
    solver.for_each_set(|key, regrets, _| {
        if key < 2 {
            r[key as usize] = regrets[1];
        }
    });
    r
}

/// The weight is 1 / (1 - probability) once, also for an action below the threshold under
/// another one: one draw decides the whole traversal, so the second decision is reached in
/// the unpruned traversals only, whatever its own regrets. Both regrets then move by the
/// same amount, on average the unpruned run's -1 an iteration. Plain pruning moves them at
/// half that rate (probability 0.5).
#[test]
fn importance_weighting_counts_each_traversal_once() {
    const WARMUP: u64 = 20;
    const AFTER: u64 = 10_000;
    for base in [
        MccfrConfig::new(Sampling::External, 3),
        MccfrConfig::new(Sampling::External, 3).compact(4.0),
    ] {
        let start = |cfg: MccfrConfig| {
            let mut solver = Mccfr::new(Ladder, cfg);
            solver.run(WARMUP);
            let before = on_regrets(&solver);
            assert!(before[0] < -10.0 && before[1] < -10.0, "{before:?}");
            solver.run(AFTER);
            let after = on_regrets(&solver);
            (after[0] - before[0], after[1] - before[1], solver.stats())
        };
        let (none, _, _) = start(base);
        assert_eq!(none, -(AFTER as f64), "unpruned");

        let pruning = base.pruning(WARMUP, -10.0, 0.5);
        let (first, second, stats) = start(pruning.importance_weighted());
        assert_eq!(first, second, "importance-weighted");
        assert!(stats.pruned_actions > 0);
        // -2 for each unpruned traversal of player 0: on average -1 an iteration, sd 1 on
        // each of the 10,000 (one seed, so this cannot flake).
        assert_eq!(first % 2.0, 0.0);
        let sd = (AFTER as f64).sqrt();
        assert!((first + AFTER as f64).abs() < 4.0 * sd, "{first}");

        let (first, second, _) = start(pruning);
        assert_eq!(first, second, "plain");
        assert!((first + 0.5 * AFTER as f64).abs() < 2.0 * sd, "{first}");
    }
}
