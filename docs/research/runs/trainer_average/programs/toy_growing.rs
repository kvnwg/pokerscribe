//! Leduc, exact: distance from perfect play of the averages with a weight that grows (C every
//! hand, F the dealt hand), beside A and beside A with discounts during a part of the run (S, G, H).
//! Needs `side_by_side.patch`. toy_growing PLAYERS SEED ROUNDS
use cfr::{nash_conv, Average, Mccfr, MccfrConfig, Read, Sampling, Solver};
use toygames::{Leduc, Toy};

fn main() {
    let a: Vec<String> = std::env::args().skip(1).collect();
    let (players, seed, rounds): (usize, u64, u64) = (a[0].parse().unwrap(), a[1].parse().unwrap(), a[2].parse().unwrap());
    let make = |cfg: MccfrConfig| {
        let game = Toy::new(Leduc::new(players));
        let layout = game.layout();
        Mccfr::every_hand(game, cfg, layout)
    };
    let base = MccfrConfig::new(Sampling::EveryHand, seed);
    let mut s = make(base.clone());
    s.add_side(Average::Range { every: 1, growing: true });
    s.add_side(Average::Dealt);
    s.run(rounds);
    let line = |name: &str, d: f64| println!("{{\"players\":{players},\"seed\":{seed},\"rounds\":{rounds},\"file\":\"{name}\",\"nash_conv\":{d:.6}}}");
    for (name, read) in [("A", Read::Own), ("C", Read::Side(0)), ("F", Read::Side(1))] {
        s.set_read(read);
        line(name, nash_conv(s.game(), &s.average_policy()));
    }
    // Discounts in 40 steps during so much of the run: S as in the failed run's third file (6.75%), G as in R+ (27%), H all of it.
    for (name, share) in [("S", 0.0675), ("G", 0.27), ("H", 1.0)] {
        let step = ((rounds as f64 * share / 40.0) as u64).max(1);
        let mut g = make(base.clone().linear(step, step * 40));
        g.run(rounds);
        line(name, nash_conv(g.game(), &g.average_policy()));
    }
}
