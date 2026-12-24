# Is the new trainer held back by a thin average? No (24 December 2026, $0)

**Answer: don't build either repair.** The thin average is not the reason. Feeding the average from every hand changes nothing at 200 card groups. Letting late rounds weigh more wins head to
head, but makes a file that is easier to exploit. The engine stays as it was. (`PLAN.md`; everything below is measured unless it says estimated.)

## The question

The new trainer (`every_hand`) missed its mark at full size: 1.6 bb/100 behind R+ with 6.8 times less computing. The suspected reason was its average, which only gets the one hand that each
other player was dealt: one card group in 200. 54% of the situations it had visited had no average at all.

## What was compared

One training of today's tree with 200 groups, 18M rounds, collected several averages from the same regrets. So the luck of the training cancels. It visited 89.1M situations, 54% of them without an average, exactly like the paid run.

| Edge over today's average A, bb/100, 400,000 deals | 4.5M rounds | 9M | 18M | Situations without an average (18M) |
|---|---|---|---|---|
| A: the hand dealt | | | | 54% |
| **B: every hand** | -0.06 ± 0.01 | -0.02 ± 0.01 | **-0.03 ± 0.01** | 33% |
| D: every hand, one round in four | 0.00 ± 0.01 | +0.03 ± 0.01 | 0.00 ± 0.01 | 49% |
| **C: every hand, round t weighs t** | +2.29 ± 0.02 | +2.26 ± 0.02 | **+1.82 ± 0.02** | 33% |
| Last strategy, no average | +9.64 ± 0.03 | +7.47 ± 0.03 | +5.56 ± 0.03 | 100% |

**The price** of every hand: a round takes 2.40 times as long (3,285 rounds a second against 7,899 on 4 threads, after 2M rounds), and 0.4 GB more memory after 2M rounds.

**The rule fixed beforehand** (edge - 1.07 x log2(price), at least 0.5): B -1.39 ± 0.05, C +0.47 ± 0.05. **Neither passes.**

## Why C isn't a cheaper-to-build winner

All of C's gain comes from the weight, not from the extra hands, because B gains nothing. A weight on the one dealt hand would cost next to no time, so the price alone doesn't settle it. These checks do:

| 18M files | A | C | Last |
|---|---|---|---|
| Against a stranger (today's trainer, another seed, 64M iterations) | +8.46 ± 0.04 | +9.47 ± 0.04 | +9.88 ± 0.04 |
| fcpa6 wins from it, 100,000 deals | 37.5 ± 1.1 | 43.2 ± 1.1 | 74.2 ± 1.1 |
| The same, more than from A | | **+5.71 ± 0.83** | +36.6 ± 1.2 |
| wide-T, more than from A, 6,000 deals | | +2.4 ± 4.2 | +33.0 ± 7.4 |

The current strategy is what did best against how the others played so far. So it, and in part C, beats A and files like it, and pays for that when somebody attacks it. Leduc shows the same exactly: after 100,000 rounds with two
players C and Last win from A, and are 3 and 36 times further from perfect play.

The evaluator behind all the matches was checked with the project's own `table-match` (800,000 deals): A alone among five of C reads -1.62 ± 0.33 there and -1.75 ± 0.12 here.

**Worth remembering: a win over close relatives was wrong here.** Judged by matches alone, C would have looked 1.8 better, and the last strategy 5.6.

## What the thin-average idea missed

- **Most situations without an average are hardly ever played.** B gives a fifth of all visited situations an average that A lacks, and the matches don't notice.
- **Where play goes often, the average isn't thin.** The one dealt hand feeds it enough.
- **A's average has a link B lacks.** It is made of the same hands that the regrets learned from, so part of their errors cancel. In two-player Leduc this makes B 4% worse, my "not worse" condition failed there, and it stays on record.

## What else looks like the bottleneck

**1. Old rounds are discounted for too short a time: true, but small.** The failed run stopped discounting after 1.2M rounds, 7% of p3. R+ did it during 27% of its training. Two new trainings of 18M rounds change only that setting:

| 18M rounds | Discounts during | Against the stranger, more than A | Against A | fcpa6 wins, more than from A | wide-T, more than from A |
|---|---|---|---|---|---|
| G | 27% of the run | +0.27 ± 0.06 | +0.48 ± 0.02 | -0.87 ± 1.16 | +5.1 ± 6.2 |
| H | all of it | +0.25 ± 0.06 | +0.77 ± 0.02 | +0.07 ± 1.15 | +1.3 ± 6.2 |

Neither has a visible price, and neither reaches the 0.5 against the stranger that was asked for beforehand. So this isn't the main bottleneck. The setting is free, so 27% of the whole run is a sensible default the next time this trainer runs at full size, but no
claim of strength. H wins more than G from A and not from the stranger: once more, a win over a close relative says little. These errors cover the luck of the cards only. G and A are two separate trainings, and the luck between trainings wasn't measured.

**2. An idea, not tested: all hands learn from the same few cards.** In one traversal all of the trained player's groups learn from the same board and the same five opposing hands. If those are unusual, all 200 groups err in the same
direction at once. In today's trainer each group learns from deals of its own, so such errors partly cancel over the range that an opponent faces. More groups then help today's trainer and not the new one, which would fit a gain that shrinks from 22.9
times with 10 groups to about 4 with 200 (estimated). Counting samples doesn't explain it: per group the new trainer's regrets had 3.5 times more rounds than R+'s and still lost. A free test: several boards or opposing hands for each round at the same total cost, in the lab with 10, 50 and 200 groups.

**3. The slow first minutes on 64 threads, an idea, not tested.** Each of the 40 discounts reads the whole table, also the parts nobody has used. That probably leaves them in small memory pages, so that every first write costs more and large pages can't be used later
(0.6 of 6.5 GB were large). It ends at 1.2M rounds, so it can't explain the slower stretch up to 18M. Skipping unused parts would be a small change, worth it for short trainings only.

## What was changed on the way, and why

- **Leduc's "not worse" failed** for two players. The reason was found (the lost link) and the plan went on, written down before part 2.
- **E and F were registered and not trained.** F is C with more luck in it, and C had failed the attackers by 6.9 standard errors.
- **The checks against the stranger and the attackers were added** after 4.5M rounds were read, before 9M. The reading rule never changed.

## Limits

- One training, 4 threads, up to 18M rounds.
- The stranger shares the tree and the card groups, and it is a weak file. R+ itself wasn't available here.
- wide-T with 6,000 deals sees only large differences.

## Files

`programs/`: what ran, in order `auto.sh`, `after.sh`, `after2.sh`. `every_hand_average.patch` and `growing_average.patch` are the two repairs with their tests, each applies to main's engine as of f3badd4; `side_by_side.patch` goes
on top of the first. `results/`: every raw reading. The strategy files (5.9 GB each) weren't kept: the specs and seeds make them again, up to the order of the threads.
