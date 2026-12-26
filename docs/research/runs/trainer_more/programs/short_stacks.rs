//! LAB, not production code: how much a training of the ten-blind all-in-or-fold game still gives away, with more boards for each all-in.
//! Goes to the end of engine/crates/abstract_game/tests/hands.rs once run_outs.patch is in:
//!   cargo test --release -p abstract_game --test hands -- --ignored lab_short_stacks --nocapture
//! Prints what both players together give away (1e-5 bb a hand) after 50,000, 100,000, 200,000 and 400,000 rounds, 12 trainings each.
#[test]
#[ignore]
fn lab_short_stacks() {
    let text = include_str!("fixtures/push_fold_10bb.txt");
    let exact: Vec<(u8, Vec<f64>)> = text.lines().filter(|l| !l.starts_with('#') && !l.trim().is_empty()).map(|l| {
        let f: Vec<&str> = l.split_whitespace().collect();
        (class_from_name(f[0]).unwrap(), f[1..].iter().map(|x| x.parse().unwrap()).collect())
    }).collect();
    for boards in [0usize, 1, 2, 4, 6] {
        let mut all = vec![vec![]; 4];
        let mut took = 0.0;
        for seed in 0..12 {
            let game = jam_game();
            let groups = jam_layout(&game);
            let mut cfg = MccfrConfig::new(Sampling::EveryHand, 1319740 + seed);
            cfg.hands_per_deal = Some(128);
            let mut s = Mccfr::every_hand(game, cfg, groups);
            s.set_run_outs(boards);
            for (i, n) in [50_000u64, 50_000, 100_000, 200_000].into_iter().enumerate() {
                let t = std::time::Instant::now();
                s.run(n);
                took += t.elapsed().as_secs_f64();
                let mut chance = [[0.0; PREFLOP_CLASSES]; 2];
                s.for_each_set(|key, _, sums| chance[(key % 2) as usize][(key / 2) as usize] = sums[1] / (sums[0] + sums[1]));
                let loss: f64 = exact.iter().map(|(id, x)| (0..2).map(|seat| {
                    let better = (x[2 + seat] > 0.0) as u8 as f64;
                    x[4 + seat] * x[2 + seat].abs() * (chance[seat][*id as usize] - better).abs()
                }).sum::<f64>()).sum();
                all[i].push(loss * 1e5);
            }
        }
        let line: Vec<String> = all.iter().map(|v| {
            let m = v.iter().sum::<f64>() / v.len() as f64;
            let e = (v.iter().map(|x| (x - m) * (x - m)).sum::<f64>() / 11.0 / 12.0).sqrt();
            format!("{m:.1} ± {e:.1}")
        }).collect();
        println!("boards {boards}: {}   {:.1} s", line.join(", "), took);
    }
}
