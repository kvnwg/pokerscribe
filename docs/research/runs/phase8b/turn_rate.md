# Multiway turn convergence, for the 10 s limit (2 Dec 2026)

Measured at $0 on S3's solver (`search::multi`, the S3 stack: PRs #95, #98, #100, #105, #112
and S3f's branch) with the exact walk extended to the turn for this (`search::multi::exact`,
branch `claude/phase8b-exact-turn`, its PR stacked on S3f's; checked there against the game
deal by deal and a brute force, `tests/multi_turn.rs`), in a 4 vCPU container (Intel Xeon at
2.1 GHz), `cargo test --release`. A scratch test, reproduced below; nothing in the repository
runs it. The river numbers come from the same build and test, for comparison (`river_rate.md`
has the older ones).

**The spot**: three seats of 100 big blinds, the button opens to 3, both blinds call, checks to
the turn; board Kh 8d 5c Qs, pot 900 chips, 9,700 behind each. Each player's range is `HANDS`
random combos with weights 0.05 to 1.05 (seeded). The subgame runs to the end of the hand (the
plan's depth rule for three players on the turn), the river by exact hands. Menus from the
ladder: **T1** (turn bets 0.33, 0.66, 1 of the pot or all in; raises 0.75 or all in; then all
in; river 0.75 or all in; then all in), 1,776 decision points (300 on the turn); **T3** (turn
0.66 or all in, then all in; the same river), 258 (42 on the turn). The rivers: board
Kh 8d 5c Qs 2h after checks on the turn, menus **R1** (300 decision points) and **R3** (42).
Batch 1,024, 4 threads, the default prune. NashConv is the exact walk's (each player's exact
best response) over the average strategy, as a share of the pot; NashConv is the same on any
number of threads (the solve is).

## In short

- A three-way turn learns far slower than a river: on T1, NashConv is 207% of the pot at 1M
  iterations, 36% at 16.8M and 13.6% at 67M, where a river on R1 is at 7.4%, 1.0% and 0.41%.
  Each river card has information sets of its own (the solver's key holds the card, as with
  the blueprint's buckets), so each is met about 1/42 as often as on a river.
- From 4M on, each doubling of the iterations multiplies a turn's NashConv by 0.60 to 0.62
  (both menus, both seeds, both range sizes). Extrapolated at that rate, T1 needs about 275M
  iterations for 5% of the pot and 1.0B for 2%; T3 about 91M and 318M.
- In 8 s the turn is nowhere near: 16 threads reach about 117% of the pot on T1 and 40% on T3
  (32 threads: 73% and 24%), against 1.3% on an R1 river and 0.33% on R3. 5% on a turn would
  take about 89 times (T1) or 15 times (T3) what 16 threads can do at full efficiency.

## NashConv (share of the pot), 4 threads

| Spot, hands a player, seed | 262,144 | 1,048,576 | 4,194,304 | 16,777,216 | 67,108,864 |
| --- | ---: | ---: | ---: | ---: | ---: |
| T1 turn, 200, 1 | 473.3% | 207.2% | 89.9% | 35.7% | 13.6% |
| T1 turn, 200, 2 | 465.0% | 201.2% | 88.9% | 33.3% | |
| T1 turn, 400, 1 | 622.4% | 304.2% | 137.7% | 51.6% | |
| T3 turn, 200, 1 | 394.9% | 151.4% | 49.2% | 17.3% | 6.27% |
| R1 river, 200, 1 | | 7.38% | 2.66% | 1.03% | 0.406% |
| R3 river, 200, 1 | | 2.81% | 1.08% | 0.439% | 0.181% |

T1, seed 1, every doubling from 4,096: 756%, 698%, 645%, 620%, 630%, 628%, 473% (262,144),
314%, 207%, 144%, 89.9%, 55.5%, 35.7%, 22.2%, 13.6% (67M). Flat to 131,072 iterations, then a
steady fall: the last four doublings multiply it by 0.617, 0.644, 0.620 and 0.612.

## Iterations and seconds to 5% and 2% of the pot

Past the last point, extrapolated at the last measured rate of fall (marked ~). Seconds on 4
threads: measured to the last point, then the last measured speed.

| Spot, hands a player, seed | To 5% | Seconds, 4 threads | To 2% | Seconds, 4 threads |
| --- | ---: | ---: | ---: | ---: |
| T1 turn, 200, 1 | ~275M | ~4,900 (82 min) | ~1,005M | ~18,000 (5.0 h) |
| T1 turn, 200, 2 | ~244M | ~3,200 (53 min) | ~887M | ~11,700 (3.2 h) |
| T1 turn, 400, 1 | ~452M | ~6,100 (1.7 h) | ~1,650M | ~22,000 (6.2 h) |
| T3 turn, 200, 1 | ~91M | ~670 (11 min) | ~318M | ~2,300 (38 min) |
| R1 river, 200, 1 | 1.8M | 5 | 6.4M | 17 |
| R3 river, 200, 1 | under 1M (2.8% at 1M) | under 1.3 | 1.7M | 2 |

The rate of fall held from 4M to 67M on T1 (0.612 to 0.644 a doubling), so the extrapolation
to 275M (two more doublings) is close to the data; to 1B (four) it is less sure. The rivers'
rate held the same way from 1M to 67M (0.36 to 0.39 a quadrupling on R1).

## Speed and threads

Iterations a second over the first 1M (one solve each, the same answers to the bit):

| Spot | One thread | Four threads | Times one | Efficiency |
| --- | ---: | ---: | ---: | ---: |
| R1 river | 125,828 | 388,636 | 3.09 | 77% |
| R3 river | 264,726 | 831,477 | 3.14 | 79% |
| T1 turn | 24,175 | 89,104 | 3.69 | 92% |
| T3 turn | 47,516 | 173,373 | 3.65 | 91% |

An iteration on the turn walks the turn and one river: more work for each batch, which is
probably why the threads share it better. Over a long T1 run the speed falls (89,000 a second
over the first 1M, 55,000 from 33M to 67M), likely as the tables grow past the caches; T3 and
the rivers hold or rise.

**16 and 32 threads** are not measured (S7's bench on the cloud machine). Below, each spot's
4-thread efficiency is assumed to hold at 16 and 32, and 50% is shown as the pessimistic case.

## What each lever buys in 8 s

NashConv reached in 8 s of solving (iterations in brackets), 200 hands a player:

| Spot | 16 threads | 32 threads | 16 threads at 50% | 32 threads at 50% |
| --- | ---: | ---: | ---: | ---: |
| R1 river | 1.27% (12.4M) | 0.79% (24.9M) | 1.70% (8.1M) | 1.06% (16.1M) |
| R3 river | 0.33% (26.6M) | 0.21% (53.2M) | 0.44% (16.9M) | 0.28% (33.9M) |
| T1 turn | 117% (2.9M) | 73% (5.7M) | 169% (1.5M) | 110% (3.1M) |
| T3 turn | 40% (5.5M) | 24% (11.1M) | 64% (3.0M) | 37% (6.1M) |

What reaching 5% and 2% in 8 s would need, as an efficiency at 16 and 32 threads (over 100%
means more than the machine can do; the multiple is how many such machines at full efficiency):

| Spot | 5%: 16 threads | 5%: 32 threads | 2%: 16 threads | 2%: 32 threads |
| --- | ---: | ---: | ---: | ---: |
| R1 river | 11% | 6% | 40% | 20% |
| R3 river | under 3% | under 2% | 5% | 3% |
| T1 turn | 89 times | 44 times | 325 times | 162 times |
| T3 turn | 15 times | 7.5 times | 52 times | 26 times |

So the river fits 8 s with room (2% of the pot needs 40% efficiency on 16 threads with R1, 5%
with R3), and the three-way turn played to the end of the hand doesn't fit, by one and a half
to two and a half orders of magnitude, on any menu of the ladder. More threads or a narrower
menu don't close that gap.

## What would change it (not measured)

- **Mark 3 in multiway turns** (V1, two-player search only): no multiway search on the turn at
  all.
- **A leaf at the river's card on three- and four-way turns**, the plan's rule for five and six
  (S3c's leaves and rollouts): the turn's subgame is then the turn's decisions and leaves (T1:
  300 decision points and 91 leaves; T3: 42 and 10), near a river's size, and the river is
  searched again when it comes. The cost is the leaves' continuations in place of solving the
  river; its bb/100 is unknown.
- **River information sets shared across the river cards** (the hand's bucket on the five
  cards, without the card in the key): about 42 times fewer of them. A card abstraction inside
  the search, its cost unknown; not built.

## The stop rule

P2's rule (a), the blueprint's stop rule (the change of the average strategy between doublings
at most 0.08), is met on T1 at 131,072 to 262,144 iterations (README, section 8's trade-off on
P2 (a)), where NashConv here is 628% to 473% of the pot. On turns it says nothing about the
quality of play. P2's rule (b), the exact NashConv at most 2% of the pot, is set for river
roots only; were it set for turns too, no budget P2 tries (4,096 x 2^8 = 1,048,576 iterations
at most) would meet it (T1 207%, T3 151% at 1M), and P2 then makes the gate agent V1.

## The scratch test

Placed in `engine/crates/search/tests/` and run with, for example,
`RUNG=0 HANDS=200 SEED=1 THREADS=4 FROM=4096 STEP=2 TOP=67108864 cargo test --release -p search --test zz_turn_nc -- --ignored --nocapture`
(`RIVER=1` for the rivers; `RUNG` 0 is T1 or R1, 2 is T3 or R3). One exact walk takes about
17 s on T1 with 200 hands, 40 s with 400, 3 s on T3.

```rust
//! Scratch measurement (not committed): the multiway solver's NashConv by doubling on a
//! real-size three-way turn (the ladder's rung, 100bb, a raised pot, the river by exact
//! hands), with the exact walk's best responses, for the 10 s limit.

use std::time::Instant;

use cfr::Rng;
use lbr::{card_mask, combo_cards, NUM_COMBOS};
use nlhe::{parse_card, Action, Card, Config, Street};
use search::multi::game::round_start;
use search::multi::ladder::{choose, ladder};
use search::multi::{exact, DepthRule, ExactHands, Kind, MultiSettings, MultiSolve, MultiSpot};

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
fn nash_conv_on_a_real_size_three_way_turn() {
    let hands = env("HANDS", 200) as usize;
    let seed = env("SEED", 1);
    let threads = env("THREADS", 4) as usize;
    let top = env("TOP", 1_048_576);
    let players = env("PLAYERS", 3) as usize;
    // Seats of 100bb, button 0: the button opens to 3bb, the others call; checks to the turn.
    let stacks = vec![10_000; players];
    let config = Config::new(&stacks, 50, 100, 0, 0).unwrap();
    let mut actions = vec![Action::RaiseTo(300)];
    actions.extend(std::iter::repeat_n(Action::Call, players - 1));
    actions.extend(std::iter::repeat_n(Action::Check, players));
    let river = env("RIVER", 0) == 1;
    if river {
        actions.extend(std::iter::repeat_n(Action::Check, players));
    }
    let street = if river { Street::River } else { Street::Turn };
    let start = round_start(&config, &actions);
    assert_eq!(start.street(), street);
    let board = if river {
        cards("Kh 8d 5c Qs 2h")
    } else {
        cards("Kh 8d 5c Qs")
    };
    let ranges: Vec<Vec<f64>> = (0..players as u64)
        .map(|k| random_range(seed * 10 + k, hands, &board))
        .collect();
    let depth = DepthRule::for_round(street, players);
    let rung_env = std::env::var("RUNG").ok().and_then(|v| v.parse::<usize>().ok());
    let rungs = ladder(street);
    let (name, menus) = match rung_env {
        Some(r) => (rungs[r].name, rungs[r].menus.clone()),
        None => {
            let c = choose(&start, &[], depth);
            println!("the rule's rung: {} (fits {})", c.rung.name, c.fits);
            (c.rung.name, c.rung.menus)
        }
    };
    let spot = MultiSpot {
        start: &start,
        board: &board,
        ranges: ranges.iter().map(|r| Some(&r[..])).collect(),
        extras: &[],
        depth,
        rollout: None,
        frozen: &[],
    };
    let settings = MultiSettings {
        threads,
        batch: env("BATCH", 1024) as usize,
        ..MultiSettings::default()
    };
    let mut solve = MultiSolve::new(&spot, &menus, ExactHands, &settings).unwrap();
    let tree = solve.tree();
    let root_decisions = (0..tree.len() as u32)
        .filter(|&i| tree.node(i).kind == Kind::Decision && tree.node(i).street == street)
        .count();
    println!(
        "{players}-way {street:?}, {name}: {} decision points ({root_decisions} in the round), {hands} hands a player, seed {seed}, {threads} threads, batch {}, pot {}",
        tree.decisions(),
        settings.batch,
        start.pot()
    );
    let mut target = env("FROM", 4_096);
    let mut total = 0.0;
    while target <= top {
        let t = Instant::now();
        let n = target - solve.iterations();
        solve.run(n);
        let secs = t.elapsed().as_secs_f64();
        total += secs;
        let t = Instant::now();
        let r = exact(solve.game(), &solve.average_policy());
        println!(
            "{:>10} iterations: {:>8.2} s so far, {:>8.0} iterations a second, NashConv {:>8.3}% of the pot (exact walk {:.1} s)",
            solve.iterations(),
            total,
            n as f64 / secs,
            100.0 * r.nash_conv_share(),
            t.elapsed().as_secs_f64()
        );
        target *= env("STEP", 2);
    }
}
```
