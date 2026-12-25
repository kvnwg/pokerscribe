//! What does the regret floor cost when many regrets sit at it? On two-player Leduc, where the
//! distance to perfect play can be computed (NashConv, 0 is perfect):
//!
//! ```text
//! cargo run --release -p cfr --example floor -- ROUNDS SEEDS
//! ```
//!
//! Each floor is a share of the largest regret that a training without one ends with. Then the
//! same with a floor for the first third only, as a run that goes on with a lower one. The plan is
//! `going_on.rs`'s, its discounts those of the first third.
//! `docs/research/runs/trainer_hands/full_size/longer/`.

use cfr::{nash_conv, Mccfr, MccfrConfig, Sampling, Solver};
use toygames::{Leduc, Toy};

/// As low as the whole numbers go: no regret gets there.
const NONE: f64 = 2_000_000.0;

/// The distance from perfect play, the largest regret, and the share of regrets at the floor.
/// `then` is the floor after the first third of the rounds.
fn run(seed: u64, rounds: u64, floor: f64, then: f64) -> [f64; 3] {
    let interval = (rounds * 9 / 4_000).max(1);
    let cfg = MccfrConfig::new(Sampling::EveryHand, seed)
        .compact(1_000.0)
        .regret_floor(-floor)
        .hands_per_deal(2)
        .linear(interval, 40 * interval);
    let game = Toy::new(Leduc::new(2));
    let layout = game.layout();
    let mut s = Mccfr::every_hand(game, cfg, layout);
    s.run(rounds / 3);
    if then != floor {
        s.go_on_with(1_000.0, Some(-then), cfg.linear);
    }
    s.run(rounds - rounds / 3);
    let regrets = s.regrets();
    let highest = regrets.iter().cloned().fold(0.0, f64::max);
    let at = regrets.iter().filter(|r| **r <= 0.001 - then).count();
    let share = at as f64 / regrets.len() as f64;
    [nash_conv(s.game(), &s.average_policy()), highest, share]
}

fn main() {
    let mut args = std::env::args().skip(1).map(|x| x.parse::<u64>().unwrap());
    let (rounds, seeds) = (args.next().unwrap(), args.next().unwrap());
    let all = |floor: f64, then: f64| -> Vec<[f64; 3]> {
        std::thread::scope(|scope| {
            let runs: Vec<_> = (1..=seeds)
                .map(|seed| scope.spawn(move || run(seed, rounds, floor, then)))
                .collect();
            runs.into_iter().map(|r| r.join().unwrap()).collect()
        })
    };
    let of = |x: &[f64]| {
        let n = x.len() as f64;
        let mean = x.iter().sum::<f64>() / n;
        let var = x.iter().map(|v| (v - mean).powi(2)).sum::<f64>() / (n - 1.0);
        (mean, (var / n).sqrt())
    };
    let free = all(NONE, NONE);
    let column = |x: &[[f64; 3]], i: usize| x.iter().map(|r| r[i]).collect::<Vec<_>>();
    let (mean, se) = of(&column(&free, 0));
    let highest = of(&column(&free, 1)).0;
    println!("no floor {mean:.5} +- {se:.5}, the largest regret {highest:.0}");
    let against = |x: &[[f64; 3]]| {
        let d: Vec<f64> = x.iter().zip(&free).map(|(a, b)| a[0] - b[0]).collect();
        let (mean, se) = of(&d);
        format!("{mean:+.5} +- {se:.5}")
    };
    println!("the floor, as a share of it, against no floor");
    for share in [10.0, 3.0, 1.0, 0.5, 0.25, 0.1, 0.0] {
        let floor = share * highest;
        let kept = all(floor, floor);
        println!(
            "{share:5}: {}, {:.1}% of the regrets there; for the first third only {}",
            against(&kept),
            of(&column(&kept, 2)).0 * 100.0,
            against(&all(floor, NONE))
        );
    }
}
