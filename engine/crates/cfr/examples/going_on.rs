//! Is a training that went on as good as one planned that long from the start? On two-player
//! Leduc, where the distance to perfect play can be computed (NashConv, 0 is perfect):
//!
//! ```text
//! cargo run --release -p cfr --example going_on -- ROUNDS SEEDS
//! ```
//!
//! Every training has 40 discounts in the first 27% of the rounds it was planned for, the floor
//! and the whole numbers of a real run, and 2 of the hands a deal. The ones that go on were
//! planned for a third of `ROUNDS`. `docs/research/runs/trainer_hands/full_size/longer/`.

use cfr::{nash_conv, LinearWeighting, Mccfr, MccfrConfig, Sampling, Solver};
use toygames::{Leduc, Toy};

const SCALE: f64 = 1_000.0;

fn discounts(planned: u64) -> Option<LinearWeighting> {
    let interval = (planned * 27 / 4_000).max(1);
    let until = 40 * interval;
    Some(LinearWeighting { interval, until })
}

/// Leduc's distance from perfect play after `rounds` planned for `planned`; past that it goes on
/// with `(scale, linear)` if given.
fn run(seed: u64, planned: u64, rounds: u64, on: Option<(f64, Option<LinearWeighting>)>) -> f64 {
    let mut cfg = MccfrConfig::new(Sampling::EveryHand, seed)
        .compact(SCALE)
        .regret_floor(-300.0)
        .hands_per_deal(2);
    cfg.linear = discounts(planned);
    let game = Toy::new(Leduc::new(2));
    let layout = game.layout();
    let mut s = Mccfr::every_hand(game, cfg, layout);
    s.run(planned.min(rounds));
    if let Some((scale, linear)) = on {
        s.go_on_with(scale, cfg.regret_floor, linear);
    }
    s.run(rounds - planned.min(rounds));
    nash_conv(s.game(), &s.average_policy())
}

fn main() {
    let mut args = std::env::args().skip(1).map(|x| x.parse::<u64>().unwrap());
    let (last, seeds) = (args.next().unwrap(), args.next().unwrap());
    let short = last / 3;
    // Discounts that start again at the first plan's end and stop at this share of the whole.
    let again = |share: f64| {
        let interval = last / 120;
        let until = (share * last as f64) as u64;
        Some((SCALE / 4.0, Some(LinearWeighting { interval, until })))
    };
    let ways = [
        ("the first third alone", short, short, None),
        ("planned that long", last, last, None),
        ("went on", short, last, None),
        ("went on, a quarter of the units", short, last, Some((SCALE / 4.0, discounts(short)))),
        ("and discounts again to 48.5%", short, last, again(0.485)),
        ("and discounts again to 70%", short, last, again(0.7)),
        ("and discounts again to the end", short, last, again(1.0)),
    ];
    let mut all: Vec<Vec<f64>> = Vec::new();
    for (name, planned, rounds, on) in ways {
        let x: Vec<f64> = std::thread::scope(|scope| {
            let runs: Vec<_> = (1..=seeds)
                .map(|seed| scope.spawn(move || run(seed, planned, rounds, on)))
                .collect();
            runs.into_iter().map(|r| r.join().unwrap()).collect()
        });
        let of = |x: &[f64]| {
            let n = x.len() as f64;
            let mean = x.iter().sum::<f64>() / n;
            let var = x.iter().map(|v| (v - mean).powi(2)).sum::<f64>() / (n - 1.0);
            (mean, (var / n).sqrt())
        };
        let (mean, se) = of(&x);
        print!("{name:32} {mean:.5} +- {se:.5}");
        // Seed by seed against the training planned that long.
        if let Some(planned) = all.get(1) {
            let d: Vec<f64> = x.iter().zip(planned).map(|(a, b)| a - b).collect();
            let (mean, se) = of(&d);
            print!("   against planned {mean:+.5} +- {se:.5}");
        }
        println!();
        all.push(x);
    }
}
