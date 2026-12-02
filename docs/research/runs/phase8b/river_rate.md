# Multiway river speed and convergence, for the 10 s limit (2 Dec 2026)

Measured here at $0 on S3's solver (`search::multi`, the S3 stack at e09be56: PRs #95, #98,
#100, #105), in a 4 vCPU container (Intel Xeon at 2.1 GHz), `cargo test --release`. A scratch
test, reproduced below, run on a copy of that branch; nothing in the repository runs it.

**The spot**: three seats of 100 big blinds, the button opens to 3, both blinds call, checks to
the river; board Kh 8d 5c Qs 2h, pot 900 chips, 9,700 behind each. Each player's range is
`HANDS` random combos with weights 0.05 to 1.05 (seeded). Search menu R1 (bets 0.33, 0.66,
1 of the pot or all in; raises 0.75 or all in; then all in): 300 decision points. Exact hands,
linear weighting from the start, prune 0.001, the default batch of 64 unless shown. NashConv is
the exact walk's (each player's exact best response) over the average strategy, as a share of
the pot.

## Convergence (4 threads, batch 64)

| Menu | Hands a player | Seed | 65,536 | 262,144 | 1,048,576 | 4,194,304 | 16,777,216 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| R1 (300) | 200 | 1 | 105.2% | 23.2% | 7.37% | 2.69% | 0.95% |
| R1 (300) | 200 | 2 | | 24.0% | 6.79% | 2.50% | 1.00% |
| R1 (300) | 400 | 1 | 189.0% | 48.7% | 11.66% | 3.53% | 1.35% |
| R2 (72) | 200 | 1 | 51.3% | 11.3% | 3.88% | 1.55% | |
| R3 (42) | 200 | 1 | 27.6% | 8.0% | 2.52% | 1.13% | |
| R3 (42) | 400 | 1 | 62.8% | 12.9% | 3.96% | 1.56% | |

2% of the pot, by interpolation on a log scale between 4.2M and 16.8M: about 6.2M and 5.9M
iterations (R1, 200 hands) and 9.5M (R1, 400 hands).

## Speed (iterations a second, all threads together)

| Menu, hands | Threads | Batch | Iterations a second |
| --- | ---: | ---: | ---: |
| R1, 200 | 1 | 64 | 97,000 |
| R1, 200 | 1 | 1,024 | 93,000 |
| R1, 200 | 2 | 64 | 63,000 |
| R1, 200 | 4 | 64 | 112,000 |
| R1, 200 | 4 | 1,024 | 184,000 |
| R1, 200 | 4 | 4,096 | 173,000 |
| R1, 400 | 4 | 64 | 91,000 |
| R2, 200 | 4 | 64 | 166,000 |
| R3, 200 | 4 | 64 | 186,000 |

The batch size barely changes convergence (R1, 200 hands, at 1M: 7.37% at 64, 7.38% at
1,024, 8.02% at 4,096). It changes speed a lot: threads are started for every batch, and one
thread applies every batch's changes, a hash lookup per change. From the batch of 1,024, about
32% of the work is serial, so 16 threads would be about 2.7 times one. S3e removes that.

## What it means for 10 s on 16 threads

At 80% efficiency, 16 threads are 12.8 times one: about 1.24M iterations a second on this
spot with 200 hands, so 6M iterations in about 5 s (inside the 8 s cap) and 9.5M with 400 hands
in about 12 s (outside it; one thread does about 80,000 a second with 400 hands, estimated from the 4-thread runs). As built, about
23 s and 44 s. Turns and flops are not measured here.

## The scratch test

Placed in `engine/crates/search/tests/` on the S3 branch and run with
`HANDS=200 SEED=1 RUNG=0 THREADS=4 BATCH=64 TOP=16777216 cargo test --release -p search --test zz_rate -- --ignored --nocapture`.

```rust
//! Scratch measurement (not committed): the multiway solver's speed and convergence on a
//! real-size three-way river (R1 menu, 100bb, a raised pot), for the 10 s limit.

use std::time::Instant;

use cfr::Rng;
use lbr::{card_mask, combo_cards, NUM_COMBOS};
use nlhe::{parse_card, Action, Card, Config, Street};
use search::multi::game::round_start;
use search::multi::ladder::ladder;
use search::multi::{exact, DepthRule, ExactHands, MultiSettings, MultiSolve, MultiSpot};

fn cards(s: &str) -> Vec<Card> {
    s.split_whitespace().map(|x| parse_card(x).unwrap()).collect()
}

fn random_range(seed: u64, n: usize, board: &[Card]) -> Vec<f64> {
    let mask = card_mask(board);
    let mut rng = Rng::new(seed);
    let mut w = vec![0.0; NUM_COMBOS];
    let mut placed = 0;
    while placed < n {
        let k = rng.below(NUM_COMBOS);
        let [a, b] = combo_cards(k);
        if mask & ((1 << a) | (1 << b)) != 0 || w[k] > 0.0 {
            continue;
        }
        w[k] = 0.05 + rng.next_f64();
        placed += 1;
    }
    w
}

fn env(name: &str, default: u64) -> u64 {
    std::env::var(name).ok().and_then(|v| v.parse().ok()).unwrap_or(default)
}

#[test]
#[ignore = "a measurement"]
fn rate_and_nash_conv_on_a_real_size_three_way_river() {
    let hands = env("HANDS", 200) as usize;
    let seed = env("SEED", 1);
    let threads = env("THREADS", 4) as usize;
    let top = env("TOP", 4_194_304);
    let rung = env("RUNG", 0) as usize;
    // Three seats of 100bb, button 0: the button opens to 3bb, both blinds call; checks to
    // the river. Pot 900 chips, 9,700 behind each.
    let config = Config::new(&[10_000, 10_000, 10_000], 50, 100, 0, 0).unwrap();
    let mut actions = vec![Action::RaiseTo(300), Action::Call, Action::Call];
    actions.extend(std::iter::repeat_n(Action::Check, 6));
    let start = round_start(&config, &actions);
    assert_eq!(start.street(), Street::River);
    let board = cards("Kh 8d 5c Qs 2h");
    let ranges: Vec<Vec<f64>> = (0..3)
        .map(|k| random_range(seed * 10 + k, hands, &board))
        .collect();
    let rungs = ladder(Street::River);
    let menus = &rungs[rung].menus;
    let spot = MultiSpot {
        start: &start,
        board: &board,
        ranges: ranges.iter().map(|r| Some(&r[..])).collect(),
        extras: &[],
        depth: DepthRule::END,
        rollout: None,
        frozen: &[],
    };
    let settings = MultiSettings {
        threads,
        batch: env("BATCH", 64) as usize,
        ..MultiSettings::default()
    };
    let mut solve = MultiSolve::new(&spot, menus, ExactHands, &settings).unwrap();
    println!(
        "{} ({} decision points), {hands} hands a player, seed {seed}, {threads} threads, batch {}, pot {}",
        rungs[rung].name,
        solve.tree().decisions(),
        settings.batch,
        start.pot()
    );
    let mut target = 65_536u64;
    let mut total = 0.0;
    while target <= top {
        let t = Instant::now();
        let n = target - solve.iterations();
        solve.run(n);
        let secs = t.elapsed().as_secs_f64();
        total += secs;
        let t = Instant::now();
        let nc = exact(solve.game(), &solve.average_policy()).nash_conv_share();
        println!(
            "{:>9} iterations: {:>7.2} s so far, {:>8.0} iterations a second a thread, NashConv {:.2}% of the pot (exact walk {:.1} s)",
            solve.iterations(),
            total,
            n as f64 / secs / threads as f64,
            100.0 * nc,
            t.elapsed().as_secs_f64()
        );
        target *= 4;
    }
}
```
