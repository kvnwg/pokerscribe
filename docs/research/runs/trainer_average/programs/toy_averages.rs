//! The averages on exact games: Leduc with two and three players, distance from perfect play
//! (NashConv, exact) after the same number of rounds. Copy to `engine/crates/cfr/examples/`.
//! toy_averages PLAYERS SEED ROUNDS,ROUNDS,...
//! One line of JSON for each average and point. On one thread the regrets are the same bit for
//! bit whatever the average, so runs with the same seed are one training read in several ways.
use cfr::{expected_values, nash_conv, Average, Mccfr, MccfrConfig, Sampling, Solver};
use toygames::{Leduc, Toy};

fn main() {
    let a: Vec<String> = std::env::args().skip(1).collect();
    let (players, seed): (usize, u64) = (a[0].parse().unwrap(), a[1].parse().unwrap());
    let points: Vec<u64> = a[2].split(',').map(|x| x.parse().unwrap()).collect();
    let range = |every, growing| Average::Range { every, growing };
    let ways = [
        ("A", Average::Dealt),
        ("B", range(1, false)),
        ("C", range(1, true)),
        ("D", range(4, false)),
        ("E", range(4, true)),
    ];
    for (name, average) in ways {
        let game = Toy::new(Leduc::new(players));
        let layout = game.layout();
        let cfg = MccfrConfig::new(Sampling::EveryHand, seed).average(average);
        let mut s = Mccfr::every_hand(game, cfg, layout);
        for &p in &points {
            s.run(p - s.iterations());
            let line = |name: &str, policy: &dyn Fn() -> cfr::TabularPolicy| {
                let policy = policy();
                println!(
                    "{{\"players\":{players},\"seed\":{seed},\"average\":\"{name}\",\"rounds\":{p},\"nash_conv\":{:.6},\"value\":{:.6}}}",
                    nash_conv(s.game(), &policy),
                    expected_values(s.game(), &policy)[0]
                );
            };
            line(name, &|| s.average_policy());
            if name == "A" {
                line("last", &|| s.current_policy());
            }
        }
    }
}
