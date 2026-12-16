//! N0's interface to the toy games (`toygames::rl`): every information set listed once with a
//! tensor that tells them apart, the batched environment plays the game the exact evaluation
//! scores, and a seed gives the same deals.

use std::collections::{HashMap, HashSet};

use cfr::{expected_values, Cfr, Solver, UniformPolicy, Variant};
use toygames::rl::{info_sets, policy_from_columns, score, InfoTensor, VecEnv};
use toygames::{Kuhn, Leduc};

fn games_check<G: InfoTensor + Copy + Sync + 'static>(game: G) {
    let rows = info_sets(&game);
    // The walk finds the information sets full-width CFR does.
    assert_eq!(rows.len(), Cfr::new(game, Variant::Vanilla).info_sets());
    // The tensor tells every pair apart.
    let distinct: HashSet<Vec<u32>> = rows
        .iter()
        .map(|r| r.tensor.iter().map(|x| x.to_bits()).collect())
        .collect();
    assert_eq!(
        distinct.len(),
        rows.len(),
        "two information sets share a tensor"
    );
    // Every row says whose it is, and the tensor's one-hot seat agrees.
    for r in &rows {
        assert_eq!(r.tensor[r.player], 1.0);
        assert!(!r.legal.is_empty());
        assert!(r.legal.iter().all(|&a| (a as usize) < game.num_actions()));
    }
}

#[test]
fn every_information_set_once_with_its_own_tensor() {
    games_check(Kuhn::new(2));
    games_check(Kuhn::new(3));
    games_check(Leduc::new(2));
    games_check(Leduc::new(3));
    assert_eq!(info_sets(&Kuhn::new(2)).len(), 12);
    assert_eq!(info_sets(&Kuhn::new(3)).len(), 48);
    assert_eq!(info_sets(&Leduc::new(2)).len(), 936);
}

/// Plays `episodes` episodes in batches with uniformly random legal actions; checks that each
/// observation is its information set's tensor and mask, and returns player 0's mean payoff.
fn random_play<G: InfoTensor + Copy>(
    game: G,
    envs: usize,
    batches: usize,
    seed: u64,
) -> (f64, usize) {
    let rows: HashMap<u64, _> = info_sets(&game).into_iter().map(|r| (r.key, r)).collect();
    let width = game.num_actions();
    let len = game.tensor_len();
    let mut env = VecEnv::new(game, envs, seed);
    let mut pick = cfr::Rng::new(seed ^ 0x5eed);
    let (mut total, mut episodes) = (0.0, 0usize);
    for _ in 0..batches {
        env.reset();
        while !env.waiting().is_empty() {
            let (mut players, mut tensors, mut masks) = (Vec::new(), Vec::new(), Vec::new());
            env.observe(&mut players, &mut tensors, &mut masks);
            let keys = env.keys();
            let mut actions = Vec::new();
            for (k, key) in keys.iter().enumerate() {
                let row = &rows[key];
                assert_eq!(players[k] as usize, row.player);
                assert_eq!(&tensors[k * len..(k + 1) * len], &row.tensor[..]);
                let legal: Vec<u32> = (0..width as u32)
                    .filter(|&a| masks[k * width + a as usize] == 1)
                    .collect();
                assert_eq!(legal, row.legal);
                actions.push(legal[pick.below(legal.len())]);
            }
            for e in env.step(&actions).unwrap() {
                assert!(e.payoffs.iter().sum::<f64>().abs() < 1e-9, "zero-sum");
                total += e.payoffs[0];
                episodes += 1;
            }
        }
    }
    (total / episodes as f64, episodes)
}

#[test]
fn random_play_matches_the_exact_value() {
    // Uniform play's mean payoff over many episodes against the exact value: the environment
    // deals and pays as the game does. 4 standard errors.
    for (name, mean, episodes, exact, sd) in [
        {
            let g = Kuhn::new(3);
            let (m, n) = random_play(g, 1000, 200, 7);
            ("kuhn3", m, n, expected_values(&g, &UniformPolicy)[0], 2.0)
        },
        {
            let g = Leduc::new(2);
            let (m, n) = random_play(g, 1000, 200, 8);
            ("leduc2", m, n, expected_values(&g, &UniformPolicy)[0], 6.0)
        },
        {
            let g = Leduc::new(3);
            let (m, n) = random_play(g, 1000, 100, 9);
            ("leduc3", m, n, expected_values(&g, &UniformPolicy)[0], 8.0)
        },
    ] {
        let se = sd / (episodes as f64).sqrt();
        assert!(
            (mean - exact).abs() < 4.0 * se,
            "{name}: {mean} against {exact} (bound {})",
            4.0 * se
        );
    }
}

#[test]
fn a_seed_gives_the_same_deals_and_the_state_restores() {
    let g = Leduc::new(3);
    let mut a = VecEnv::new(g, 64, 11);
    let mut b = VecEnv::new(g, 64, 11);
    a.reset();
    b.reset();
    assert_eq!(a.keys(), b.keys());
    let saved = a.rng_state();
    a.reset();
    let next = a.keys();
    b.set_rng_state(saved);
    b.reset();
    assert_eq!(b.keys(), next);
    let mut c = VecEnv::new(g, 64, 12);
    c.reset();
    assert_ne!(c.keys(), next);
}

#[test]
fn illegal_actions_are_refused_and_change_nothing() {
    let g = Leduc::new(2);
    let mut env = VecEnv::new(g, 4, 3);
    env.reset();
    let before = env.keys();
    // Fold is never legal at the first decision (nothing to call).
    assert!(env.step(&[0, 1, 1, 1]).is_err());
    assert!(env.step(&[1, 1]).is_err());
    assert_eq!(env.keys(), before);
    assert!(env.step(&[1, 1, 2, 1]).unwrap().is_empty());
}

#[test]
fn a_known_equilibrium_scores_near_zero() {
    // Kuhn 2p: player 0's equilibrium family with alpha = 0 (never bets jack first, checks
    // queen and calls a bet with it 1/3 of the time, bets king... ) is easiest to get from
    // CFR+; the table read back through policy_from_columns scores what cfr scores.
    let g = Kuhn::new(2);
    let mut solver = Cfr::new(g, Variant::CfrPlus);
    solver.run(2000);
    let avg = solver.average_policy();
    let rows = info_sets(&g);
    let mut cols = vec![0f32; rows.len() * 2];
    for (i, r) in rows.iter().enumerate() {
        let mut p = [0f64; 2];
        cfr::Policy::action_probs(&avg, r.key, &mut p);
        cols[i * 2] = p[0] as f32;
        cols[i * 2 + 1] = p[1] as f32;
    }
    let s = score(&g, &policy_from_columns(&rows, 2, &cols).unwrap());
    assert!(s.exploitability < 1e-4, "{}", s.exploitability);
    assert!((s.values[0] + 1.0 / 18.0).abs() < 1e-3);
    assert!((s.nash_conv - s.gains.iter().sum::<f64>()).abs() < 1e-12);
}
