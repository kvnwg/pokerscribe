//! What each average wins from A head to head on Leduc, exactly, beside its distance from
//! perfect play. All come from one training (same regrets). Copy to `engine/crates/cfr/examples/`.
//! toy_versus PLAYERS SEED ROUNDS,ROUNDS,...
//! `versus_a`: half the difference between one X among A's and one A among X's, over all
//! seats, in chips a hand: the same reading as the matches of part 2.
use cfr::{expected_values, nash_conv, Average, Mccfr, MccfrConfig, Sampling, Solver, TabularPolicy};
use toygames::{Leduc, Toy};

/// `one` in seat `seat`, `rest` in all others.
fn mixed(one: &TabularPolicy, rest: &TabularPolicy, seat: usize) -> TabularPolicy {
    let mut out = TabularPolicy::new();
    for (from, mine) in [(one, true), (rest, false)] {
        for (set, &key) in from.table().sets().iter().zip(from.table().keys()) {
            if (set.player as usize == seat) == mine {
                out.insert(key, set.player as usize, from.get(key).unwrap());
            }
        }
    }
    out
}

fn main() {
    let a: Vec<String> = std::env::args().skip(1).collect();
    let (players, seed): (usize, u64) = (a[0].parse().unwrap(), a[1].parse().unwrap());
    let points: Vec<u64> = a[2].split(',').map(|x| x.parse().unwrap()).collect();
    let range = |every, growing| Average::Range { every, growing };
    let ways = [Average::Dealt, range(1, false), range(1, true)];
    let mut solvers: Vec<_> = ways
        .into_iter()
        .map(|average| {
            let game = Toy::new(Leduc::new(players));
            let layout = game.layout();
            Mccfr::every_hand(game, MccfrConfig::new(Sampling::EveryHand, seed).average(average), layout)
        })
        .collect();
    for &p in &points {
        for s in &mut solvers {
            s.run(p - s.iterations());
        }
        let game = solvers[0].game();
        let files = [
            ("A", solvers[0].average_policy()),
            ("B", solvers[1].average_policy()),
            ("C", solvers[2].average_policy()),
            ("last", solvers[0].current_policy()),
        ];
        let base = &files[0].1;
        for (name, x) in &files {
            let alone = |one: &TabularPolicy, rest: &TabularPolicy| {
                (0..players)
                    .map(|seat| expected_values(game, &mixed(one, rest, seat))[seat])
                    .sum::<f64>()
                    / players as f64
            };
            let (up, down) = (alone(x, base), alone(base, x));
            println!(
                "{{\"players\":{players},\"seed\":{seed},\"file\":\"{name}\",\"rounds\":{p},\"nash_conv\":{:.6},\"alone\":{up:.6},\"a_alone\":{down:.6},\"versus_a\":{:.6}}}",
                nash_conv(game, x),
                (up - down) / 2.0
            );
        }
    }
}
