//! LAB: why is B a little worse than A in Leduc? A and B as they are, and both taken in a
//! second walk on fresh cards that teaches no regret (A2, B2). The regrets are the same bit for bit in all four.
//! toy_coupling PLAYERS SEED ROUNDS,ROUNDS,...
use cfr::{nash_conv, Average, Mccfr, MccfrConfig, Sampling, Solver};
use toygames::{Leduc, Toy};

fn main() {
    let a: Vec<String> = std::env::args().skip(1).collect();
    let (players, seed): (usize, u64) = (a[0].parse().unwrap(), a[1].parse().unwrap());
    let range = Average::Range { every: 1, growing: false };
    for (name, average, fresh) in [("A", Average::Dealt, false), ("B", range, false), ("A2", Average::Dealt, true), ("B2", range, true)] {
        let game = Toy::new(Leduc::new(players));
        let layout = game.layout();
        let mut s = Mccfr::every_hand(game, MccfrConfig::new(Sampling::EveryHand, seed).average(average), layout);
        s.set_fresh(fresh);
        for p in a[2].split(',').map(|x| x.parse::<u64>().unwrap()) {
            s.run(p - s.iterations());
            let regrets: f64 = s.regrets().iter().sum();
            println!("{{\"players\":{players},\"seed\":{seed},\"average\":\"{name}\",\"rounds\":{p},\"nash_conv\":{:.6},\"regrets\":{regrets}}}",
                nash_conv(s.game(), &s.average_policy()));
        }
    }
}
