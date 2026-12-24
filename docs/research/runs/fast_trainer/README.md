# The faster blueprint trainer

Decision 2 of the engineering audit (approved by the owner on 23 December 2026). Three parts, one
pull request each: the trainer, small speed-ups that change nothing, and the kit for one full-size
run. Seeds 1,316,501 to 1,316,600 (`docs/research/seeds.json`, `fast-trainer`).

## The method

Today's trainer deals every player one hand and updates that one hand of the trained player. The
new one deals the other players' hands and the board, draws the others' actions, and then updates
every hand the trained player could hold, exactly. Everything else is the same: the game, the
rules, the betting tree, the card groups, the regrets (whole numbers, 100 to a big blind), the
average (added at the other players' decisions with weight 1), the checkpoint format and the
strategy file format.

It is a mode of today's program: `"every_hand": true` in a table spec's `training`, beside
`"dense": {}`. Code: `engine/crates/cfr/src/hands.rs` (the traversal),
`engine/crates/abstract_game/src/hands.rs` (hold'em), `engine/crates/blueprint/src/train.rs`.

## Agreement with today's trainer: the tolerances, written before the runs

**The game.** Three players, 10 big blinds, one raise size and all-in, 169 starting hands and 9
kinds of made hand after the flop (`tests/common`, `table(3, 10)`). It is small enough for both
trainers to come close to rest.

**The runs.** Each trainer trains one file. Then:

1. **Play.** One player with file A against two with file B, and the other way round, on the same
   deals. d is half the difference: how much the new file is better (+) or worse (-).
2. **Attack.** A best response is trained against each file, with the same settings and the same
   seed, and its winnings are measured on the same deals. a is what it wins against the new file
   minus what it wins against today's.

| | Slow test (nightly) | Fast test (every pull request) |
|---|---|---|
| Today's trainer, iterations (seed) | 4,000,000 (1,316,501) | 400,000 (1,316,503) |
| New trainer, iterations (seed) | 400,000 (1,316,502) | 40,000 (1,316,504) |
| Hands of play, each way (seed) | 8,000,000 (1,316,507) | 1,000,000 (1,316,508) |
| Best response, iterations (seed) | 4,000,000 (1,316,510) | none |
| Hands of the attack (seed) | 4,000,000 (1,316,511) | none |
| **d must be within** | **1.0 bb/100 of 0** | **3.0 bb/100 of 0** |
| **a must be under** | **+3.0 bb/100** | |

The numbers read are the measured ones, with no allowance added for luck: the standard error of d
must itself be under a third of its tolerance, or the test fails as unable to tell.

**The test must be able to fail.** A file from a hundredth of the new trainer's iterations plays the
same match and must fall outside the tolerance.

A larger edge for the new file (d above the tolerance) also fails: it would mean that today's
trainer wasn't at rest, and the budgets would have to be raised before anything is concluded.

### First readings (23 December 2026)

| Test | Read | Limit | |
|---|---|---|---|
| Slow, d | +0.54 +- 0.11 | within 1.0 | pass |
| Slow, a | -1.44 +- 0.32 (0.15 against the new file, 1.59 against today's) | under +3.0 | pass |
| Slow, a hundredth of the iterations | -3.82 +- 0.12 | outside 1.0 | as it must |
| **Fast, d** | **+3.15 +- 0.34** | within 3.0 | **fail: the new file is better by too much** |

The fast test failed by the last rule above: 400,000 iterations leave today's trainer short of rest
on this game. So its budgets go up and its tolerance stays.

**The change, written before the second run.** Fast test: today's trainer 1,200,000 iterations (seed
1,316,505), the new one 120,000 (seed 1,316,506), play 1,000,000 hands each way (seed 1,316,509).
Tolerance 3.0 as before. In both tests each file is now trained on one thread, the two at the same
time, so that a test gives the same answer every time it runs; the slow test keeps its budgets,
seeds and limits.

### Second reading

| Test | Read | Limit | |
|---|---|---|---|
| Fast, d | +1.71 +- 0.33 | within 3.0 | pass |
| Fast, a hundredth of the iterations | -6.68 +- 0.36 | outside 3.0 | as it must |
| Slow on one thread each, d | +0.51 +- 0.11 | within 1.0 | pass |
| Slow on one thread each, a | -0.57 +- 0.32 (0.23 against the new file, 0.80 against today's) | under +3.0 | pass |

Both tests say the same thing: at these budgets the new file is as good or a little better, and no
easier to attack.

## Exact games

Distance from perfect play after the same number of iterations (lower is better):

| Game | Today's trainer | The new one |
|---|---|---|
| Two-player Leduc, 1M iterations | 0.043 | 0.016 |
| Three-player Leduc, 300,000 iterations | 0.359 | 0.114 |

## Threads: no update is lost

The prototype read, added and wrote back, so two threads on the same row could lose an update. Here
a thread holds a small lock while it adds to a row (4,096 locks, shared out over the decision
points). Reading takes no lock, and one thread alone takes none. Tests add up what many threads
wrote and find nothing missing.

With 4 threads a thread had to wait about once in every 3 iterations. 64 threads squeezed onto this
4-core machine ran at 0.83 of the speed of 4 threads, so the locks don't jam. **How 64 real cores
do is not known.** The first decisions of the game are shared by all threads, and that could slow
them. The full-size run measures it first (1, 8, 32 and 64 cores).

## Speed and memory

The full tree with all 200 card groups, 4-core container, thousands of iterations a second. An
iteration of the new trainer teaches every hand, so it does far more than one of today's.

| | 1 thread | 4 threads |
|---|---|---|
| Today's trainer | 10.6 | 22.9 |
| The audit's prototype | 3.1 | 9.0 |
| The new trainer | 2.4 (3.4 with huge pages) | 8.9 |

With huge pages the whole process took 11.5 GB after 150,000 iterations and will grow towards 36 GB,
the size of the whole tree. Without them it was 2.0 GB.

## Today's programs on the new files

The programs were built from `main`, without any of this work, and run on a file of the new trainer
(10 card groups): `table-match` played it with no illegal and no unexplained action, `respond` and
`respond-value` attacked it, and so did `lbr6` with fcpa6 and wide-T (60 deals, a check that it
runs, not a reading).

## What isn't known yet

- Whether it holds at full size. Part 3 prepares that run.
- How much faster it is at full size. In the lab it needs 22.9 times less processor time for equal strength (three
  training seeds, lowest 22.6, highest 23.5: `../trainer_repeat/RESULTS.md`).
