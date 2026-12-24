//! The every-hand traversal (`cfr::hands`): on Kuhn and Leduc, where every number can be
//! checked, it is the sum of today's updates over the hands, reaches the known answers,
//! resumes bit for bit, and loses no update on several threads.

mod common;
#[path = "common/slow_hands.rs"]
mod slow_hands;

use cfr::{
    expected_values, exploitability, nash_conv, Average, Mccfr, MccfrConfig, Sampling, Solver,
};
use common::{run_state, TempDir};
use slow_hands::{Dealt, Slow};
use toygames::{Kuhn, Leduc, Toy, ToyCards, ToyDeal};

fn config(seed: u64) -> MccfrConfig {
    MccfrConfig::new(Sampling::EveryHand, seed)
}

fn solver<G: ToyCards>(inner: G, cfg: MccfrConfig) -> Mccfr<Toy<G>> {
    let game = Toy::new(inner);
    let layout = game.layout();
    Mccfr::every_hand(game, cfg, layout)
}

impl<G: ToyCards> Dealt for Toy<G> {
    fn state(&self, deal: &ToyDeal, player: usize, hand: usize) -> G::State {
        let mut private = deal.others().to_vec();
        private[player] = deal.hands()[hand];
        self.dealt(&private)
    }
    fn public(&self, deal: &ToyDeal) -> u32 {
        deal.public().expect("a public card") as u32
    }
}

/// Every hand the others could hold, by weight and by how often.
const RANGES: [Average; 3] = [range(1, false), range(1, true), range(3, false)];

const fn range(every: u32, growing: bool) -> Average {
    Average::Range { every, growing }
}

fn is_the_sum_over_the_hands<G: ToyCards>(name: &str, inner: G) {
    for average in [Average::Dealt].into_iter().chain(RANGES) {
        is_the_sum_with(name, inner, average);
    }
}

fn is_the_sum_with<G: ToyCards>(name: &str, inner: G, average: Average) {
    let name = &format!("{name}, {average:?}");
    let game = Toy::new(inner);
    let mut slow = Slow::new(&game, game.layout().groups(), 5);
    slow.average = average;
    let mut fast = solver(inner, config(5).average(average));
    for _ in 0..12 {
        for _ in 0..25 {
            slow.iterate();
        }
        fast.run(25);
        // The traversal computes in 32-bit floats.
        slow.check(name, &fast, if average == range(1, true) { 0.2 } else { 2e-3 });
    }
}

#[test]
fn an_update_is_the_sum_of_today_s_over_the_hands() {
    is_the_sum_over_the_hands("Kuhn 2", Kuhn::new(2));
    is_the_sum_over_the_hands("Kuhn 3", Kuhn::new(3));
    is_the_sum_over_the_hands("Leduc 2", Leduc::new(2));
    is_the_sum_over_the_hands("Leduc 3", Leduc::new(3));
}

/// Whatever is averaged, the regrets of a run on one thread are the same bit for bit: the
/// hand dealt draws the actions.
#[test]
fn the_average_never_changes_the_regrets() {
    for cfg in [config(8), real(8)] {
        // The sets with a regret: with whole ranges, more sets have a sum and no regret yet.
        let regrets = |s: &Mccfr<Toy<Leduc>>| {
            let mut all = std::collections::BTreeMap::new();
            s.for_each_set(|key, regrets, _| {
                if regrets.iter().any(|&r| r != 0.0) {
                    let bits: Vec<u64> = regrets.iter().map(|x| x.to_bits()).collect();
                    all.insert(key, bits);
                }
            });
            all
        };
        let mut dealt = solver(Leduc::new(3), cfg);
        dealt.run(6_000);
        let want = regrets(&dealt);
        for average in RANGES {
            let mut s = solver(Leduc::new(3), cfg.average(average));
            s.run(6_000);
            assert!(regrets(&s) == want, "{average:?}: other regrets");
            assert_eq!(s.nodes_touched(), dealt.nodes_touched());
            assert!(s.strategy_sums() != dealt.strategy_sums(), "{average:?}");
        }
    }
}

/// With the regrets held still, the hand dealt and the whole range add the same on average,
/// for every decision point, bucket and action: the range's weights are the right ones.
#[test]
fn the_range_is_what_the_dealt_hand_adds_on_average() {
    let game = Toy::new(Leduc::new(3));
    let mut slow = Slow::new(&game, game.layout().groups(), 21);
    // Strategies that differ between hands, so that how a player played tells something.
    (0..300).for_each(|_| slow.iterate());
    slow.frozen = true;
    // Batches, for the error of the difference.
    let (batches, size) = (40, 1_500);
    let mut diffs: std::collections::HashMap<_, Vec<f64>> = Default::default();
    for batch in 0..batches {
        for (average, sign) in [(Average::Dealt, 1.0), (range(1, false), -1.0)] {
            slow.average = average;
            slow.sums.clear();
            (0..size).for_each(|_| slow.iterate());
            for (&(group, bucket), sums) in &slow.sums {
                for (a, x) in sums.iter().enumerate() {
                    diffs
                        .entry((group, bucket, a))
                        .or_insert_with(|| vec![0.0; batches])[batch] += sign * x;
                }
            }
        }
    }
    let (mut worst, mut squares, mut read) = (0f64, 0.0, 0.0);
    for d in diffs.values() {
        let n = d.len() as f64;
        let mean = d.iter().sum::<f64>() / n;
        let var = d.iter().map(|x| (x - mean).powi(2)).sum::<f64>() / (n - 1.0);
        // Only where there is enough to tell.
        if d.iter().filter(|x| **x != 0.0).count() == d.len() && var > 1.0 {
            let z = mean / (var / n).sqrt();
            worst = worst.max(z.abs());
            squares += z * z;
            read += 1.0;
        }
    }
    println!("{read} slots, mean z^2 {:.2}, largest {worst:.2}", squares / read);
    assert!(read > 500.0, "only {read} slots with enough to read");
    assert!(squares / read < 1.35, "mean z^2 {}", squares / read);
    assert!(worst < 5.5, "a slot is {worst} standard errors off");
}

/// Kuhn's known value for the first player is -1/18 with two players.
#[test]
fn kuhn_reaches_its_known_value() {
    for (seed, average) in [
        (1, Average::Dealt),
        (2, Average::Dealt),
        (3, Average::Dealt),
        (1, range(1, false)),
        (2, range(4, false)),
    ] {
        let mut s = solver(Kuhn::new(2), config(seed).average(average));
        s.run(200_000);
        let policy = s.average_policy();
        let e = exploitability(s.game(), &policy);
        assert!(e < 5e-3, "seed {seed}: exploitability {e}");
        let v = expected_values(s.game(), &policy)[0];
        assert!((v + 1.0 / 18.0).abs() < 5e-3, "seed {seed}: value {v}");
    }
}

/// OpenSpiel's value of two-player Leduc for the first player (`leduc_openspiel.rs`), and a
/// distance from perfect play no larger than today's trainer's after as many iterations.
fn leduc_two(iterations: u64, bar: f64, value_bar: f64, seeds: &[u64]) {
    for &seed in seeds {
        let mut every = solver(Leduc::new(2), config(seed));
        every.run(iterations);
        let policy = every.average_policy();
        let conv = nash_conv(every.game(), &policy);
        let v = expected_values(every.game(), &policy)[0];
        let game = Toy::new(Leduc::new(2));
        let layout = game.layout();
        let mut one = Mccfr::dense(game, MccfrConfig::new(Sampling::External, seed), layout);
        one.run(iterations);
        let today = nash_conv(one.game(), &one.average_policy());
        println!("Leduc 2, {iterations}, seed {seed}: every hand {conv:.4}, one hand {today:.4}, value {v:.4}");
        assert!(conv < bar, "seed {seed}: NashConv {conv}");
        assert!(conv <= today, "seed {seed}: {conv} against today's {today}");
        assert!((v + 0.0856).abs() < value_bar, "seed {seed}: value {v}");
    }
}

#[test]
fn leduc_gets_closer_than_today_s_trainer() {
    leduc_two(20_000, 0.25, 0.03, &[1, 2]);
}

#[test]
#[ignore = "about a minute"]
fn leduc_reaches_its_known_value() {
    leduc_two(1_000_000, 0.03, 5e-3, &[1, 2, 3]);
}

/// Three players have no known answer: the bar is today's trainer after as many iterations.
/// The audit of 23 December 2026 measured 0.109 against today's 0.354 after 300,000.
fn leduc_three(iterations: u64) -> f64 {
    let mut every = solver(Leduc::new(3), config(1));
    every.run(iterations);
    let conv = nash_conv(every.game(), &every.average_policy());
    let game = Toy::new(Leduc::new(3));
    let layout = game.layout();
    let mut one = Mccfr::dense(game, MccfrConfig::new(Sampling::External, 1), layout);
    one.run(iterations);
    let today = nash_conv(one.game(), &one.average_policy());
    println!("Leduc 3, {iterations}: every hand {conv:.4}, one hand {today:.4}");
    assert!(conv <= today, "{conv} against today's {today}");
    conv
}

#[test]
fn leduc_with_three_players_gets_closer_than_today_s_trainer() {
    leduc_three(10_000);
}

#[test]
#[ignore = "about half a minute"]
fn leduc_with_three_players_gets_close() {
    assert!(leduc_three(300_000) < 0.2);
}

/// Integer regrets, the discount and the floor, as a real run has them.
fn real(seed: u64) -> MccfrConfig {
    config(seed)
        .compact(1_000.0)
        .regret_floor(-300.0)
        .linear(500, 5_000)
}

#[test]
fn a_seed_on_one_thread_gives_one_run() {
    for cfg in [
        config(9),
        real(9),
        real(9).average(range(1, false)),
        real(9).average(range(3, true)),
    ] {
        let mut a = solver(Leduc::new(2), cfg);
        let mut b = solver(Leduc::new(2), cfg);
        a.run(8_000);
        (0..8).for_each(|_| b.run(1_000));
        assert_eq!(run_state(&a), run_state(&b));
        let mut c = solver(Leduc::new(2), MccfrConfig { seed: 10, ..cfg });
        c.run(8_000);
        assert_ne!(run_state(&a), run_state(&c));
    }
}

#[test]
fn integer_regrets_play_as_floats_do() {
    let mut a = solver(Leduc::new(2), config(4).linear(500, 5_000));
    let mut b = solver(Leduc::new(2), config(4).linear(500, 5_000).compact(1_000.0));
    a.run(20_000);
    b.run(20_000);
    let a = nash_conv(a.game(), &a.average_policy());
    let b = nash_conv(b.game(), &b.average_policy());
    assert!((a - b).abs() < 0.05, "{a} and {b}");
}

#[test]
fn a_resumed_run_is_the_unbroken_one() {
    let dir = TempDir::new("every-hand");
    let path = dir.file("run.ckpt");
    for cfg in [
        config(6),
        real(6),
        real(6).average(range(1, false)),
        real(6).average(range(3, true)),
    ] {
        let mut whole = solver(Leduc::new(2), cfg);
        whole.run(9_000);
        let mut first = solver(Leduc::new(2), cfg);
        first.run(3_700);
        first.save(&path).unwrap();
        let game = Toy::new(Leduc::new(2));
        let layout = game.layout();
        let mut rest = Mccfr::resume_every_hand(game, layout, &path).unwrap();
        assert_eq!(rest.config(), first.config());
        rest.run(5_300);
        assert_eq!(run_state(&rest), run_state(&whole));
    }
}

#[test]
fn the_two_traversals_refuse_each_other_s_checkpoints() {
    let dir = TempDir::new("every-hand-mixed");
    let path = dir.file("run.ckpt");
    let game = || Toy::new(Leduc::new(2));
    let layout = game().layout();
    solver(Leduc::new(2), config(1)).save(&path).unwrap();
    let error = |r: std::io::Result<Mccfr<Toy<Leduc>>>| r.err().expect("refused").to_string();
    let e = error(Mccfr::resume_dense(game(), layout.clone(), &path));
    assert!(e.contains("every-hand run"), "{e}");
    let one = MccfrConfig::new(Sampling::External, 1);
    Mccfr::dense(game(), one, layout.clone())
        .save(&path)
        .unwrap();
    let e = error(Mccfr::resume_every_hand(game(), layout, &path));
    assert!(e.contains("one hand a traversal"), "{e}");
}

/// Every traversal of another player passes the first decision point and adds a strategy that
/// sums to 1 there, so the sums there count the traversals. A lost update would leave them
/// short by one.
#[test]
fn several_threads_lose_no_update() {
    for threads in [2, 4, 8] {
        let mut s = solver(Kuhn::new(3), config(2).threads(threads));
        let iterations = 100_000;
        s.run(iterations);
        let groups = s.dense_layout().unwrap().groups() as u64;
        let mut total = 0.0;
        s.for_each_set(|key, _, sums| {
            if key % groups == 0 {
                total += sums.iter().sum::<f64>();
            }
        });
        let expected = 2.0 * iterations as f64;
        assert!(
            (total - expected).abs() < 1e-3,
            "{threads} threads: {total} of {expected}, {} waits",
            s.lock_waits()
        );
        let e = nash_conv(s.game(), &s.average_policy());
        assert!(e < 0.1, "{threads} threads: NashConv {e}");
    }
}

#[test]
#[should_panic(expected = "Mccfr::every_hand")]
fn only_its_own_constructor_makes_one() {
    Mccfr::new(Kuhn::new(2), config(1));
}

#[test]
#[should_panic(expected = "pruning is only defined for external sampling")]
fn pruning_is_refused() {
    solver(Kuhn::new(2), config(1).pruning(0, -1.0, 0.95));
}
