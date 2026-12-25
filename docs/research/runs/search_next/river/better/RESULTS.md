# A better guess of the others' hands: three tries, and none comes near

24 December 2026, $0, lab only. Plan and bar: `PLAN.md`, written before the code. **Nothing is adopted, and the winner's round is off, because there is no winner.**

- **All three fail, by far.** A candidate had to win back a third of what the wrong guess costs among strong strangers. That is 0.9 to 1.6 bb/100. The best of the seven settings won back 0.13 ± 0.08 at any of these tables.
- **I stopped after the choosing step.** Every setting is 8 to 15 errors below the bar at every strong table. The long test, five more hours, could only have said "fails" again.
- **On the outside bot's file B, search on the river stays off.** It loses 2.2 to the plain file among strong strangers, and 2.1 to 2.3 with each candidate.

## The figures

bb/100, on the same rivers. 8,571 rivers of two, 22,500 hands a table, seed 1,316,692. "Lab" is our lab file of 452.8 million deals.

**What each candidate wins over today's guess:**

| The seat, among | The wrong guess costs | The bar: a third | Sizes | Safeguard 0.3 | 0.6 | 0.9 | Blind 0.1/0.3 | 0.1/0.5 | 0.05/0.5 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| B, five of our lab file | 2.79 ± 0.19 | 0.93 | +0.08 ± 0.05 | -0.11 ± 0.08 | -0.12 ± 0.11 | -0.17 ± 0.14 | -0.03 ± 0.06 | -0.05 ± 0.08 | -0.10 ± 0.09 |
| Lab, five of B | 4.89 ± 0.38 | 1.63 | -0.02 ± 0.02 | +0.13 ± 0.08 | +0.06 ± 0.11 | -0.06 ± 0.14 | -0.12 ± 0.06 | -0.44 ± 0.10 | -0.43 ± 0.11 |
| Lab, five of a stranger lab file | 3.56 ± 0.23 | 1.19 | 0.00 | +0.01 ± 0.08 | -0.09 ± 0.12 | -0.27 ± 0.15 | +0.12 ± 0.06 | +0.12 ± 0.06 | +0.10 ± 0.09 |
| B, five copies | 0.91 ± 0.10 | loses at most 0.5 | 0.00 | +0.18 ± 0.08 | -0.39 ± 0.13 | -0.86 ± 0.16 | +0.49 ± 0.05 | +0.49 ± 0.05 | +0.71 ± 0.07 |
| Lab, five copies | 0.70 ± 0.06 | loses at most 0.5 | 0.00 | +0.13 ± 0.06 | -0.17 ± 0.12 | -0.62 ± 0.13 | +0.40 ± 0.04 | +0.40 ± 0.04 | +0.55 ± 0.05 |

**Against the plain file:**

| The seat, among | Today's guess | Sizes | Safeguard 0.3 | Blind 0.1/0.3 | The truth |
| --- | --- | --- | --- | --- | --- |
| B, five of our lab file | -2.16 ± 0.36 | -2.08 ± 0.35 | -2.27 ± 0.35 | -2.18 ± 0.37 | +0.64 ± 0.36 |
| Lab, five of B | +2.33 ± 0.44 | +2.31 ± 0.44 | +2.46 ± 0.42 | +2.22 ± 0.44 | +7.22 ± 0.57 |
| Lab, five of a stranger lab file | +1.21 ± 0.29 | +1.21 ± 0.29 | +1.22 ± 0.26 | +1.33 ± 0.29 | +4.77 ± 0.36 |
| B, five copies | +3.13 ± 0.37 | +3.13 ± 0.37 | +3.31 ± 0.40 | +3.62 ± 0.39 | +4.04 ± 0.42 |
| Lab, five copies | +3.15 ± 0.29 | +3.15 ± 0.29 | +3.29 ± 0.27 | +3.55 ± 0.30 | +3.85 ± 0.31 |

By the plan's rule the settings for the test would have been safeguard 0.3 and blind 0.1/0.3. The looser reading of the bar fails every setting too.

## What each one taught

- **Sizes.** It hardly matters. Our lab file never meets an odd size among players with its own tree, and few after B's raises.
- **The safeguard.** The most was expected from it. It works as built: it limits what the best possible opponent could win. These opponents aren't that. The stricter it is, the more of the gain
  among copies goes, and nothing comes back among strangers.
- **Less blind guess.** It wins 0.4 to 0.7 among copies, where the guess is nearly right anyway. Among strangers it is between +0.1 and -0.4. **A win among copies isn't strength**, so it isn't proposed.

All three only change how far the guess is trusted. Strangers hold other hands than our file would, and none of the three knows which. What would help is knowing how *these* players play. That is what the council's notes are for, and so far
they only know weak players.

## The stop wasn't in the plan

The plan had no rule for stopping after step 1. I added it after seeing the figures, so it is said here. It can't have made a candidate pass: it only takes away the chance of a pass, and to pass the best one would have had to
come out at least 10 errors higher on fresh rivers. Seeds 1,316,693 and 1,316,694 were never used. **Not measured:** the three weak kinds. They were in the test "only to explain" and had no bar.

## What is left to ask

**Would search do better on B with B's own bets?** Found while building (`PLAN.md`, last part but one): over a bet B raises by the pot, and the solve only offers half the pot or all in. In a small pilot 22 to 34% of B's raises
were a size the solve doesn't have. Even the truth wins only 0.6 on B, against 4.8 and 7.2 on our lab file, so something other than the guess holds search back there too. It may be this, or B's river may simply be good already. Not
tested. The same instrument could answer it for $0.

R4 in the seat is still the first question about search (`../truth/RESULTS.md`, step 2). This machine doesn't have R4's file.

## How far to trust it

- One seed, one lab file with 10 card groups, one outside file, rivers of two only.
- With the options off, 20 tables of the truth test (44 rivers) came out as before, digit for digit. The tests of the three options are in `engine/crates/search/src/over.rs` and `engine/crates/subgame/src/door.rs`.
- No river failed to be worked out, and no move said nothing.
- The new code stays in the repo, off unless named. Without it nothing changes.

Raw lines: `lines/`. Again: `python3 -I read.py lines/*.gz`.
