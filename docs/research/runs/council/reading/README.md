# Reading weak players better

25 December 2026, $0, everything offline in one free container. `PLAN.md` has what was fixed beforehand and every change on the way, `DETAILS.md` every table.

## The answer

**A session's notes can be used better, but only a little, and it shows only where our models don't know the player's maker. Most of the step is something else: our models aren't the right people, and none of the ways of reading a session that I tried changes that.**

The one candidate that holds is **fitted models** (`pull=1:1:0.03`). Every model we ask gets small corrections, so that it folds, calls and raises as often as this player really did at this kind of spot.

- **Without the kind of model that knows the maker, with today's caution: +11.8 ± 3.0 bb/100 more than the plain average, with the account +7.7 ± 2.5.** 80 sessions a kind that nobody had read, both bars written before.
- **With all four kinds: nothing to be seen.** +0.9 ± 4.0 with the usual caution, +3.7 ± 3.0 with the account. The exam's three kinds have a relative among our models, so the exam would hardly show it.
- **At the blind kind (`gut`), one reading, a hint only: not clear.** +0.9 ± 8.3 with the usual caution, +14.2 ± 7.4 with the account.
- **Without any caution it isn't shown.** The first test said +19.8 ± 6.5, the repeat +7.5 ± 5.3.
- **Most of it is at the formula players** (+24 ± 7 with the usual caution; learned +8 ± 3, amateurs +4 ± 5), and in hands 101 to 300 of a session.
- **Softer weights win no chips.** They foretell a little better, and that is all.
- **A kind of model that knows the maker looks worth more:** +27 ± 4 with the usual caution, +13 ± 3 with the account, for the plain average on the first 40 sessions.

**Nothing is adopted.** The switch is off by default. The frozen councils play the same hands as before to the last digit, and a test shows it.

## Bits: how well a player is foretold

Bits lost for each decision against the player's own strategy, with the cards known and each decision counted by the size of the pot. Fewer is better. Tuning players of the exam's three weak kinds, 40 sessions a kind.

| Bits lost | After 0 hands | 10 | 30 | 100 | 300 | 30 to 300 together |
| --- | --- | --- | --- | --- | --- | --- |
| The truth | 0 | 0 | 0 | 0 | 0 | 0 |
| The right maker, 200 other people | 0.172 | 0.158 | 0.122 | 0.115 | 0.120 | **0.119** |
| G, 300 invented players | 0.583 | 0.504 | 0.456 | 0.429 | 0.450 | 0.445 |
| T, 16 learned types | 0.483 | 0.483 | 0.486 | 0.490 | 0.495 | 0.490 |
| D, 16 doubles | 0.499 | 0.494 | 0.486 | 0.484 | 0.484 | 0.485 |
| R, 200 amateurs | 0.621 | 0.599 | 0.598 | 0.599 | 0.619 | 0.605 |
| **The average of the four** | 0.422 | 0.381 | 0.364 | 0.348 | 0.349 | **0.354** |
| The pot, weighed by fit | 0.424 | 0.398 | 0.371 | 0.358 | 0.373 | 0.367 |

The candidates, on other players of the same makers, less than the average's:

| Bits saved | Without the related kind | With all four kinds |
| --- | --- | --- |
| The average itself loses (in the council's own sessions) | 0.495 (0.495) | 0.356 (0.367) |
| Softer weights (15, 5) | 0.022 ± 0.002 | 0.020 ± 0.002 |
| Fitted models, floor 0.1 (the first try) | 0.071 ± 0.008 | 0.000 ± 0.004 |
| **Fitted models, floor 0.03, in sessions that the council plays** | **0.044 ± 0.011** | **0.011 ± 0.004** |

**Knowing what sort of people exist is worth far more than what a session tells.** The right maker loses 0.172 bits before the first hand is played. Our average still loses 0.349 after 300 hands.

**The order of the known ones comes out in this measure**, better than in the five others I tried: 63 of 69 clear pairs. By the plain count of decisions the pot looks better than the average, and it wins less.

## Chips: what it wins

bb/100 over the plain file, priced against the very players, 300 hands a session.

| | Formula | Amateur | Learned | Together | More than the average |
| --- | --- | --- | --- | --- | --- |
| **The known ones, no caution** (40 sessions a kind) | | | | | |
| The truth | +433 | +208 | +114 | +252 ± 9 | |
| The right maker | +420 | +114 | +111 | +215 ± 10 | |
| The average of our four kinds | +160 | +52 | +86 | +99 ± 6 | |
| The pot, weighed by fit | +124 | +25 | +70 | +73 ± 7 | -26 ± 8 |
| **Without the related kind, fresh sessions** (80 a kind) | | | | | |
| No caution: the average | +163 | -5 | +50 | +69 ± 5 | |
| No caution: fitted models, the repeat | +185 | -9 | +54 | +77 ± 5 | +7.5 ± 5.3 |
| The usual caution: the average | +71 | +17 | +21 | +36 ± 3 | |
| **The usual caution: fitted models** | +95 | +21 | +29 | **+48 ± 3** | **+11.8 ± 3.0** |
| With the account: the average | +46 | +11 | +9 | +22 ± 2 | |
| **With the account: fitted models** | +63 | +12 | +15 | **+30 ± 3** | **+7.7 ± 2.5** |
| **With all four kinds** (40 a kind) | | | | | |
| No caution: the average | +178 | +51 | +81 | +103 ± 6 | |
| No caution: fitted models | +180 | +38 | +108 | +109 ± 6 | +5.2 ± 7.1 |
| The usual caution: the average | +87 | +36 | +51 | +58 ± 4 | |
| The usual caution: fitted models | +90 | +19 | +68 | +59 ± 4 | +0.9 ± 4.0 |
| With the account: the average | +60 | +21 | +31 | +37 ± 4 | |
| With the account: fitted models | +61 | +13 | +50 | +41 ± 4 | +3.7 ± 3.0 |

The blind kind `gut`, all four kinds of model, 80 sessions: with the usual caution the average wins +93 ± 7 and the fitted models +94 ± 8. With the account it is +62 ± 7 and +77 ± 7. `gut` shares no maker with our models, so I would have expected the lead of the middle block there. The errors are too large to say either way.

**How often I tried.** Softer weights: five settings at our own players, none came near its bar, so none was played at the exam's. Fitted models: a first setting (floor 0.1) lost 37 ± 7.5 to the average at the exam's tuning players. The second (floor 0.03) was chosen at our own players and then met only fresh ones.
Its first test passed, its repeat failed, and the question with caution was asked after a look at 40 other sessions, with a bar of its own.

## Why the pot loses to the average

- **Not because of the weights.** With the average's belief in one pot, one plan for all, it wins the same +74 ± 5. The average wins more because each kind plays on by its own plan, and all must like a move on average.
- **One kind can be badly wrong where it matters.** The doubles (D) foretell well, and think that people fold to bets of three pots. Alone they lose 211 ± 14. The three others don't believe it, so the plain average guards against it. Weighing the kinds by fit takes that guard away: up to 286 ± 33 less at our own invented players.
- **The notes can't warn of it.** Such raises hardly come up when the plain file plays. That is also why fewer bits aren't always more chips, and why the last word belongs to chips.

## More kinds, and what a learned reader might be worth

**Neither is built. This is the estimate you asked for first.**

- **What is left:** the best of the candidates still loses about 0.35 bits with all four kinds, the right maker 0.12. So 0.23 bits are open. The candidates closed 0.01 to 0.02 of them.
- **What bits are worth:** the related kind saves the average 0.13 bits and brings +41 ± 7 without caution, +27 ± 4 with the usual one, +13 ± 3 with the account.
- **So a reader that closes half of what is open** might bring 20 to 30 bb/100 with the usual caution and 10 to 15 with the account. That is a guess from two points, and bits have misled me once. It may be nothing.
- **What decides it is whom it learns from, not how well it reads.** The right maker is ahead before the first hand. A network that learns only from our four makers would know their people and not strangers. It needs many more makers, and the recorded hands (never the `IPN` folders).
- **What it would take:** the small network of the doubles (about 9,000 numbers), with the notes of the session in the place of its six style numbers. Sessions of our own makers are cheap to play. A small one should train in a free container, a larger one for perhaps $5 on a rented card. Both are guesses. The hard part is the recorded
  hands: they show cards only at a showdown, so the network must learn with hidden cards.
- **How we would know:** the same table as here. Each maker is left out once in training. It must beat the average in P without the related maker, by a third of the open bits, before any chips are played.

## What somebody could do who fakes weakness

**Fitted models are easier to fool than fixed ones.** Fixed models only shift the choice among people we invented. A fitted one believes what it sees. After five faked folds in a row at one kind of spot, a model that thought "folds half the time" thinks 74%, after ten 79%, after twenty 84%.
It forgets slowly: after as many honest answers it still thinks 69 to 73%.

- **What they would do:** fold a few small pots to our bets, then wait with a good hand for the big bluff. The corrections know the street and whether there is a bet, and not the size of the pot. So cheap folds teach us about dear spots.
- **What stands against it:** the account (they must have paid in shown hands first), the gate, the hedge, one error off. With the account the lead is still +7.7 ± 2.5.
- **Not tested.** It needs the faker's test before any exam (`--example faker` takes the switch as it is). Two cheap cures if it fails: a fold counts by the size of its pot, or corrections may make a player looser and never more timid.

## Thinking time

A move of the council takes 14 to 21 ms on average with the plain average and 28 to 39 ms with fitted models, all four kinds, four tables at once on four cores. At `gut` it is 18 to 27 and 41 to 50. So about twice as long.

## What I would build

1. **More kinds of model of our own, first.** Two or three new makers, each written by somebody who sees neither the exam's kinds nor the fresh blind one. It is free. A kind that fits is worth +27 ± 4 with the usual caution, the best reading of a session +12 ± 3. The test is the table above: does it help players whose own maker is left out?
2. **Fitted models beside it, as a second switch.** They do a part of the work where no kind fits, and nothing that shows where one does. Before any exam: the faker's test.
3. **The learned reader only after that.** It needs the same makers as its teachers, so step 1 is the first half of its work. If new makers don't help at strangers, a network taught by them won't either.

The next version itself stays what the other session proposes: the plain average with the account. Fitted models needn't hold it up.

## How to run it again

The lab files are made as in `../room/PLAN.md`. Then, from the repository's root:

```
cd engine && cargo build --release -p council --example bits --example room && cd ..
bash docs/research/runs/council/reading/run.sh LAB PROGRAMS OUT known order      # its head has every step and what it wants
python3 docs/research/runs/council/reading/bits.py known OUT/known formula amateur learned
python3 docs/research/runs/council/reading/chips.py --beside='agree=off&kinds=TDR' OUT/chips/NAME-*.csv     # --part=3: only hands 101 to 300
```

Tests: `tools/council/tests/test_reading.py` and `engine/crates/council/tests/reading.rs`, both quick and on GitHub. The `.txt` files here are what the two readers printed.
