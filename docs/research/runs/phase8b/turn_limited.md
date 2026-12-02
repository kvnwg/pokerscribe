# Multiway turns stopped at the river's card (lever (2), 2 Dec 2026)

Measured at $0, the second lever of `turn_rate.md` ("a leaf at the river's card on three- and
four-way turns"): the same three-way turn, its subgame stopped at the river's card, each leaf
valued by S3c's continuations and rollouts through a table blueprint. In the same 4 vCPU
container (Intel Xeon at 2.1 GHz), `cargo test --release`, on branch
`claude/phase8b-exact-leaves` (the exact walk of a depth-limited game, `exact_limited`, checked
against a brute force and the game's own playouts in `tests/multi_limited.rs`; its PR stacked
on the exact-turn one). A scratch test, reproduced below; nothing in the repository runs it.

Kevin's change of 2 Dec 2026: the hard 10 s limit no longer constrains strategy research, the
research benchmark is 30 s on 28 cores, and strength is to be measured against compute at 1,
5, 10, 30, 60 and 120 s. So the budgets below are 8 s on 16 and 32 threads (the old limit)
and 30 s on 28 threads, beside the same budgets for the turn played to the end of the hand
and the rivers (`turn_rate.md`'s figures).

**What NashConv means here.** Every "limited" NashConv below is NashConv in the
depth-limited game: the turn's decisions, then at each leaf every seat still able to act picks
one of four continuations, then the rollouts play the river. The exact walk takes the
rollouts' expectation exactly (every river card, every action of the strategy). **It is not
NashConv in the game played to the end of the hand**: it doesn't count what valuing the river
by four fixed continuations, rather than solving it, costs. That cost is unmeasured; it would
take bb/100 against the turn solved to the end, or a best response in the full game. In play
the river is searched again when it comes.

**The spot** (`turn_rate.md`'s): three seats of 100 big blinds, the button opens to 3, both
blinds call, checks to the turn; board Kh 8d 5c Qs, pot 900 chips, 9,700 behind each; each
range 200 random combos with weights 0.05 to 1.05 (seed 1). The depth rule
`DepthRule { next_card: true, raises: None }` (leaves at the river's card; the plan's rule for
five and six players on the turn). Menus from the ladder: **T1** (turn bets 0.33, 0.66, 1 of
the pot or all in; raises 0.75 or all in; then all in), 300 decision points and 91 leaves;
**T3** (turn 0.66 or all in, then all in), 42 decision points and 10 leaves. Played to the end
of the hand the same menus have 1,776 and 258 decision points. Batch 1,024, the default prune.

**The leaves** (S3c): at a leaf each seat picks one of four continuations from its own hand
(an information set of the solve): the blueprint as it is, or biased toward folding, toward
checking or calling, or toward betting or raising (that kind's probabilities times 5,
renormalized). A rollout through `StrategyRollout` then plays the river once a visit. An
iteration walks about 106 rollout states on T1 and 68 on T3.

**The stand-in for Mark 3.** Mark 3 isn't trained. The rollouts here play a table blueprint
trained in this container for the purpose: three players, 100bb, the `six-lean` menu, 10
buckets a street (the same kind of bucket tables as Mark 3's 200, so the same lookups), 20M
iterations on 4 threads in 13.4 minutes, 283,902 information sets, a 1.5 MB strategy file.
`TableBlueprint` reads it as it would read Mark 3. How fast a rollout runs through Mark 3
(six seats, 200 buckets, a far bigger file) is unmeasured, and the continuations' values, and
so the depth-limited game itself, depend on the blueprint.

## In short

- In its own game the depth-limited turn learns fast: NashConv is 12.2% of the pot at 1M
  iterations on T1 and 5.4% on T3 (played to the end: 207% and 151%), and falls by about 0.65
  (T1) and 0.67 (T3) a doubling from there.
- An iteration costs more: 6,547 iterations a second on one thread on T1 and 10,017 on T3,
  3.7 and 4.7 times slower than played to the end, for the rollouts. Four threads are 92% and
  89% efficient.
- On 4 threads, 5% of the pot takes 164 s on T1 and 33 s on T3, 2% about 690 s and 166 s
  (played to the end: about 4,900 s and 670 s to 5%, `turn_rate.md`).
- **30 s on 28 threads** (4-thread efficiency assumed): 4.2% of the pot on T1 and 1.7% on T3
  in the depth-limited game, against 33% and 9.8% played to the end (and 0.35% and 0.10% on
  rivers R1 and R3). 5% needs 72% efficiency on T1, 14% on T3.
- **8 s on 16 threads**: 16% on T1 and 5.1% on T3; 32 threads 9.3% and 3.3%.
- Four-way turns aren't measured: the exact walk takes two or three holders, and the stand-in
  plays three seats.

## NashConv in the depth-limited game (share of the pot)

One solve each on 4 threads; the curves ran while the machine was busy, so their timings
aren't used (the speeds below are from a quiet machine). NashConv is the same on any number of
threads: 1M iterations on 1 and on 4 threads gave the curves' figures to the digit.

| Iterations | T3, limited | T1, limited | T3, to the end | T1, to the end |
| ---: | ---: | ---: | ---: | ---: |
| 16,384 | 203.7% | | | |
| 32,768 | 106.8% | | | |
| 65,536 | 54.0% | 147.1% | | |
| 131,072 | 24.5% | 78.7% | | |
| 262,144 | 12.9% | 42.4% | 394.9% | 473.3% |
| 524,288 | 7.69% | 22.2% | | |
| 1,048,576 | 5.42% | 12.2% | 151.4% | 207.2% |
| 2,097,152 | 3.48% | 7.40% | | |
| 4,194,304 | 2.46% | 4.81% | 49.2% | 89.9% |
| 8,388,608 | 1.62% | 2.99% | | |
| 16,777,216 | 1.09% | 1.99% | 17.3% | 35.7% |

Early on each doubling about halves it (T3 to 262,144 iterations, T1 to 1M); then it slows to
a steady rate, about 0.65 a doubling on T1 (0.650, 0.622, 0.666 for the last three) and 0.67
on T3 (0.707, 0.660, 0.672), near the rate of the turn played to the end (0.60 to 0.62) but 17
to 19 times lower at the same iterations on T1 and 16 to 28 times on T3. T1's first run
stopped at 8.4M (a time limit); a second, from 1M to 16.8M, gave the same figures to the digit
and 1.99% at 16.8M. Its last doubling (8.4M to 16.8M, on a quiet machine) ran at 22,701
iterations a second on 4 threads, 6% under the first 1M's speed.

## Speed and threads

Iterations a second over the first 1M on a quiet machine (one solve each; the same answers to
the bit on 1 and 4 threads):

| Spot | One thread | Four threads | Times one | Efficiency |
| --- | ---: | ---: | ---: | ---: |
| T1 turn, limited | 6,547 | 24,029 | 3.67 | 92% |
| T3 turn, limited | 10,017 | 35,636 | 3.56 | 89% |
| T1 turn, to the end | 24,175 | 89,104 | 3.69 | 92% |
| T3 turn, to the end | 47,516 | 173,373 | 3.65 | 91% |
| R1 river | 125,828 | 388,636 | 3.09 | 77% |
| R3 river | 264,726 | 831,477 | 3.14 | 79% |

The limited speeds held roughly flat through the curves from 131,072 iterations on (within
the busy machine's noise), unlike T1 played to the end, which fell from 89,000 to 55,000 a second by 33M to 67M
on 4 threads. The exact walk needs each leaf's river as the rollouts' strategy
plays it (`LeafRest`): 200 MB built in 4.7 s on 4 threads for T1, 66 MB in 1.7 s for T3; a
walk takes 12.6 s and 4.0 s on 4 threads. Both are for measuring only; a solve doesn't use
them.

**16, 28 and 32 threads** are not measured (S7's bench on the cloud machine). Below, each
spot's 4-thread efficiency is assumed to hold, and 50% is shown as the pessimistic case.

## Iterations and seconds to 5% and 2% of the pot

Seconds on 4 threads at the quiet speed. Extrapolated past the last point at the last rate of
fall (marked ~). The rows played to the end are `turn_rate.md`'s (measured to the last point,
then the last measured speed).

| Spot | To 5% | Seconds, 4 threads | To 2% | Seconds, 4 threads |
| --- | ---: | ---: | ---: | ---: |
| T1 turn, limited | 3.9M | 164 | 16.7M | 693 |
| T3 turn, limited | 1.2M | 33 | 5.9M | 166 |
| T1 turn, to the end | ~275M | ~4,900 (82 min) | ~1,005M | ~18,000 (5.0 h) |
| T3 turn, to the end | ~91M | ~670 (11 min) | ~318M | ~2,300 (38 min) |
| R1 river | 1.8M | 5 | 6.4M | 17 |
| R3 river | under 1M | under 1.3 | 1.7M | 2 |

## What each budget buys

NashConv reached in each budget, iterations in brackets (one-thread speed times threads times
efficiency times seconds; past a curve's last point, marked ~):

| Spot | 8 s, 16 threads | 8 s, 32 threads | 30 s, 28 threads | 30 s, 28 threads at 50% |
| --- | ---: | ---: | ---: | ---: |
| T1 turn, limited | 16.0% (0.8M) | 9.3% (1.5M) | 4.2% (5.0M) | 6.3% (2.7M) |
| T3 turn, limited | 5.1% (1.1M) | 3.3% (2.3M) | 1.7% (7.5M) | 2.5% (4.2M) |
| T1 turn, to the end | 117% (2.9M) | 73% (5.7M) | 33% (18.7M) | 49% (10.2M) |
| T3 turn, to the end | 40% (5.5M) | 24% (11.1M) | 9.8% (36.4M) | 15% (20.0M) |
| R1 river | 1.27% (12.4M) | 0.79% (24.9M) | ~0.35% (81.6M) | 0.48% (52.8M) |
| R3 river | 0.33% (26.6M) | 0.21% (53.2M) | ~0.10% (174.6M) | ~0.13% (111.2M) |

At 50% efficiency, 8 s gives 27% and 15% on T1 limited (16 and 32 threads), 7.0% and 4.8% on
T3 limited. T1 played to the end at 30 s uses the first 1M's speed; its speed falls on long runs, so 33%
is optimistic (at 70,000 a second on 4 threads it would be about 39%).

What reaching 5% and 2% would need, as an efficiency (over 100%, the number of such machines
at full efficiency):

| Spot | 5%, 8 s on 16 | 2%, 8 s on 16 | 5%, 30 s on 28 | 2%, 30 s on 28 |
| --- | ---: | ---: | ---: | ---: |
| T1 turn, limited | 4.7 times | 20 times | 72% | 3.0 times |
| T3 turn, limited | 93% | 4.6 times | 14% | 70% |
| T1 turn, to the end | 89 times | 325 times | 14 times | 49 times |
| T3 turn, to the end | 15 times | 52 times | 2.3 times | 8.0 times |
| R1 river | 11% | 40% | 2% | 6% |
| R3 river | under 3% | 5% | under 1% | 1% |

So with the depth limit a three-way turn reaches 5% of the pot in its own game within 30 s
on 28 threads on both menus (T3 also 2%), where played to the end it reaches 33% (T1) and
9.8% (T3). In 8 s on 16 threads only T3 nears 5%. Whether that buys strength in the full game
is the unmeasured part.

## Four-way turns

Not measured. The exact walk takes two or three holders, and the stand-in blueprint plays
three seats, so its rollouts can't play a four-seat hand (a run gives a speed, but not one of
this game). The trees, the same line with a fourth seat calling (pot 1,200): T1 2,240 decision
points and 457 leaves, over the ladder's 2,000 (so the ladder takes a narrower rung there);
T3 184 and 29. A four-way measure needs a four-holder walk and a stand-in of four or more
seats.

## The scratch test

Placed in `engine/crates/search/tests/` on branch `claude/phase8b-exact-leaves` and run with,
for example,
`BP=<strategy file> RUNG=2 THREADS=4 FROM=16384 STEP=2 TOP=16777216 cargo test --release -p search --test zz_limited_nc -- --ignored --nocapture`
(`RUNG` 0 is T1, 2 is T3; the speeds with `FROM=1048576 TOP=1048576`). The stand-in:
`blueprint train --spec spec.json --dir run --until 20000000` with
`{"players": 3, "stack_bb": 100, "menu": "six-lean", "abstraction": "<10-bucket tables>",
"training": {"seed": 1, "threads": 4, "compact_scale": 100.0, "regret_floor": -3100000.0,
"linear": [100000, 20000000], "pruning": null}}`.

```rust
//! Scratch measurement (not committed): lever (2) of the 10 s limit. The same three-way turn
//! as the turn measurement (100bb, a raised pot, ranges of HANDS random combos), stopped at
//! the river's card, each leaf's rest played by rollouts through a table blueprint (a
//! stand-in for Mark 3, from the file BP), four continuations a seat. NashConv is exact in
//! the depth-limited game (`exact_limited`: the rollouts' expectation), not in the game
//! played to the end of the hand.

use std::path::Path;
use std::sync::Arc;
use std::time::Instant;

use blueprint::TableBlueprint;
use cfr::Rng;
use lbr::{card_mask, combo_cards, NUM_COMBOS};
use nlhe::{parse_card, Action, Card, Config, Street};
use search::multi::game::round_start;
use search::multi::ladder::ladder;
use search::multi::{
    exact_limited, DepthRule, ExactHands, Kind, LeafRest, MultiSettings, MultiSolve, MultiSpot,
    Rollout, StrategyRollout,
};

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
fn nash_conv_on_a_depth_limited_three_way_turn() {
    let hands = env("HANDS", 200) as usize;
    let seed = env("SEED", 1);
    let threads = env("THREADS", 4) as usize;
    let top = env("TOP", 1_048_576);
    let players = env("PLAYERS", 3) as usize;
    let bp_path = std::env::var("BP").expect("BP: the stand-in blueprint's strategy file");
    let t = Instant::now();
    let bp = Arc::new(TableBlueprint::load(Path::new(&bp_path), None).unwrap());
    println!("blueprint loaded in {:.1} s", t.elapsed().as_secs_f64());
    // Seats of 100bb, button 0: the button opens to 3bb, the others call; checks to the turn.
    let stacks = vec![10_000; players];
    let config = Config::new(&stacks, 50, 100, 0, 0).unwrap();
    let mut actions = vec![Action::RaiseTo(300)];
    actions.extend(std::iter::repeat_n(Action::Call, players - 1));
    actions.extend(std::iter::repeat_n(Action::Check, players));
    let start = round_start(&config, &actions);
    assert_eq!(start.street(), Street::Turn);
    let board = cards("Kh 8d 5c Qs");
    let ranges: Vec<Vec<f64>> = (0..players as u64)
        .map(|k| random_range(seed * 10 + k, hands, &board))
        .collect();
    let depth = DepthRule {
        next_card: true,
        raises: None,
    };
    let rung = env("RUNG", 0) as usize;
    let rungs = ladder(Street::Turn);
    let (name, menus) = (rungs[rung].name, rungs[rung].menus.clone());
    let rollout: Arc<dyn Rollout> = Arc::new(StrategyRollout::new(bp.clone()));
    let spot = MultiSpot {
        start: &start,
        board: &board,
        ranges: ranges.iter().map(|r| Some(&r[..])).collect(),
        extras: &[],
        depth,
        rollout: Some(rollout),
        frozen: &[],
    };
    let settings = MultiSettings {
        threads,
        batch: env("BATCH", 1024) as usize,
        ..MultiSettings::default()
    };
    let mut solve = MultiSolve::new(&spot, &menus, ExactHands, &settings).unwrap();
    let tree = solve.tree();
    let in_round = (0..tree.len() as u32)
        .filter(|&i| tree.node(i).kind == Kind::Decision && tree.node(i).street == Street::Turn)
        .count();
    println!(
        "{players}-way Turn to the river's card, {name}: {} decision points ({in_round} on the turn), {} leaves, {hands} hands a player, seed {seed}, {threads} threads, batch {}, pot {}",
        tree.decisions(),
        tree.leaves(),
        settings.batch,
        start.pot()
    );
    let t = Instant::now();
    let rest = LeafRest::new(solve.game(), bp.as_ref(), threads);
    let (decisions, probs) = rest.size();
    println!(
        "the rest of the hand: {decisions} river decisions over the leaves and cards, {:.0} MB, built in {:.1} s",
        probs as f64 * 8.0 / 1e6,
        t.elapsed().as_secs_f64()
    );
    let mut target = env("FROM", 4_096);
    let mut total = 0.0;
    while target <= top {
        let t = Instant::now();
        let n = target - solve.iterations();
        let (work0, rolled0) = (solve.work(), solve.game().rollout_states());
        solve.run(n);
        let secs = t.elapsed().as_secs_f64();
        total += secs;
        let work = solve.work() - work0;
        let rolled = solve.game().rollout_states() - rolled0;
        let t = Instant::now();
        let r = exact_limited(solve.game(), &solve.average_policy(), &rest, threads);
        println!(
            "{:>10} iterations: {:>8.2} s so far, {:>8.0} iterations a second, NashConv {:>8.3}% of the pot (exact walk {:.1} s); work {:.0} a iteration, rollout states {:.1} a iteration",
            solve.iterations(),
            total,
            n as f64 / secs,
            100.0 * r.nash_conv_share(),
            t.elapsed().as_secs_f64(),
            work as f64 / n as f64,
            rolled as f64 / n as f64,
        );
        target *= env("STEP", 2);
    }
}
```
