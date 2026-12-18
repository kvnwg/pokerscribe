//! Faster matches (docs/research/runs/speed/): the all-in equity (`all_in_equity_raked`, the
//! main figure's scorer) gives the same numbers to the bit as before the work on random
//! all-in hands of 2 to 6 players, with and without side pots, folded hands, antes and a rake,
//! all in before the flop (sampled boards, as matches score them), on the flop and on the
//! turn (every board). The hash below was printed by this test on the commit before the work
//! (a2d6f5e, 18 Dec 2026).

use arena::{all_in_equity_raked, all_in_runout};
use nlhe::{Action, Config, Rake, Rng, State};

fn random_table(rng: &mut Rng) -> Config {
    let n = 2 + rng.below(5) as usize;
    let stacks: Vec<u32> = (0..n).map(|_| 1 + rng.below(240) as u32).collect();
    let ante = if rng.below(4) == 0 { 1 } else { 0 };
    Config::new(&stacks, 1, 2, ante, rng.below(n as u64) as usize).unwrap()
}

/// A hand of random actions: all-in raises from `jam_from` board cards, `jam` in 100.
fn random_hand(config: &Config, seed: u64, rng: &mut Rng, jam: u64, jam_from: usize) -> State {
    let mut state = State::from_seed(config, seed);
    while state.current_player().is_some() {
        let legal = state.legal_actions();
        let roll = rng.below(100);
        let may_jam = state.board().len() >= jam_from;
        let action = match legal.raise {
            Some(range) if may_jam && roll < jam => Action::RaiseTo(range.max_to),
            Some(range) if roll < jam + 15 => Action::RaiseTo(range.min_to),
            _ if legal.fold && roll >= 85 => Action::Fold,
            _ if legal.check => Action::Check,
            _ => Action::Call,
        };
        state.apply(action).unwrap();
    }
    state
}

const BEFORE: u64 = 0xe880_fbd8_1d09_0385;

#[test]
fn all_in_equity_is_unchanged_to_the_bit() {
    let k1: Rake = format::Rake::parse("5,3,nfnd").unwrap().at(2).unwrap();
    let mut rng = Rng::new(2_026_12_18);
    let mut h: u64 = 0xcbf2_9ce4_8422_2325;
    let mut add = |x: u64| {
        for b in x.to_le_bytes() {
            h ^= b as u64;
            h = h.wrapping_mul(0x0100_0000_01b3);
        }
    };
    let mut counts = [0u32; 5];
    let mut seed = 0;
    while counts[0] < 400 || counts[3] < 60 || counts[4] < 200 {
        seed += 1;
        let config = random_table(&mut rng);
        let jam_from = [0, 0, 3, 4][rng.below(4) as usize];
        let state = random_hand(&config, seed, &mut rng, 40, jam_from);
        let Some(known) = all_in_runout(&state) else {
            continue;
        };
        if counts[known] >= [400, 0, 0, 60, 200][known] {
            continue;
        }
        counts[known] += 1;
        let rake = if rng.below(3) == 0 { k1 } else { Rake::NONE };
        // As a match samples (10,000 boards, AIVAT's 2,000), and before the flop exactly
        // now and then (every board, 1.7M heads-up).
        let mut samples = vec![
            Some((10_000, rng.next_u64())),
            Some((2_000, rng.next_u64())),
        ];
        if known > 0 || counts[0] % 50 == 0 {
            samples.push(None);
        }
        for sample in samples {
            let e = all_in_equity_raked(&state, sample, &rake).unwrap();
            add(known as u64);
            for x in &e[..state.num_players()] {
                add(x.to_bits());
            }
        }
    }
    println!("hash: {h:#x}");
    assert_eq!(h, BEFORE);
}
