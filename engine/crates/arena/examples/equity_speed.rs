//! Times the all-in equity as a match scores it (`docs/research/runs/speed/`): random hands
//! all in before the flop at tables of 2 to 6 (10,000 sampled boards each, the match's
//! default), split by heads-up, several players with one pot, and side pots; then all in on
//! the flop (every board). Prints one line of JSON; nanoseconds a hand.
//!
//! ```bash
//! cargo run --release -p arena --example equity_speed [-- --hands 3000 --repeat 3]
//! ```

use std::time::Instant;

use arena::{all_in_equity_raked, all_in_runout};
use nlhe::{Action, Config, Rake, Rng, State};

fn random_table(rng: &mut Rng) -> Config {
    let n = 2 + rng.below(5) as usize;
    let stacks: Vec<u32> = (0..n).map(|_| 20 + rng.below(220) as u32).collect();
    Config::new(&stacks, 1, 2, 0, rng.below(n as u64) as usize).unwrap()
}

/// A hand of random actions, all-in raises from `jam_from` board cards up.
fn random_hand(config: &Config, seed: u64, rng: &mut Rng, jam_from: usize) -> State {
    let mut state = State::from_seed(config, seed);
    while state.current_player().is_some() {
        let legal = state.legal_actions();
        let roll = rng.below(100);
        let action = match legal.raise {
            Some(range) if state.board().len() >= jam_from && roll < 40 => {
                Action::RaiseTo(range.max_to)
            }
            Some(range) if roll < 55 => Action::RaiseTo(range.min_to),
            _ if legal.fold && roll >= 85 => Action::Fold,
            _ if legal.check => Action::Check,
            _ => Action::Call,
        };
        state.apply(action).unwrap();
    }
    state
}

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let get = |k: &str, d: usize| {
        args.iter()
            .position(|a| a == k)
            .map_or(d, |i| args[i + 1].parse().unwrap())
    };
    let hands = get("--hands", 3_000);
    let repeat = get("--repeat", 3);
    let mut rng = Rng::new(17);
    // [heads-up, several with one pot, side pots] before the flop, then on the flop.
    let mut groups: [Vec<State>; 4] = Default::default();
    let mut seed = 0;
    while groups.iter().any(|g| g.len() < hands) {
        seed += 1;
        let config = random_table(&mut rng);
        let jam_from = if rng.below(2) == 0 { 0 } else { 3 };
        let state = random_hand(&config, seed, &mut rng, jam_from);
        let Some(known) = all_in_runout(&state) else {
            continue;
        };
        let k = match known {
            0 if state.active_mask().count_ones() == 2 => 0,
            0 if state.pots().as_slice().len() == 1 => 1,
            0 => 2,
            3 => 3,
            _ => continue,
        };
        if groups[k].len() < hands {
            groups[k].push(state);
        }
    }
    let mut out = serde_json::Map::new();
    let mut check = 0f64;
    for (name, group) in ["heads_up", "one_pot", "side_pots", "flop"].iter().zip(&groups) {
        let mut best = f64::MAX;
        for _ in 0..repeat {
            let started = Instant::now();
            for (i, state) in group.iter().enumerate() {
                let e = all_in_equity_raked(state, Some((10_000, i as u64)), &Rake::NONE).unwrap();
                check += e[0];
            }
            best = best.min(started.elapsed().as_secs_f64());
        }
        out.insert(
            name.to_string(),
            serde_json::json!(best / group.len() as f64 * 1e9),
        );
    }
    out.insert("check".into(), serde_json::json!(check));
    println!("{}", serde_json::Value::Object(out));
}
