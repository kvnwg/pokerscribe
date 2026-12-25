# Does training well past 3 rounds a situation still pay? ($0, lab)

**Yes, it still pays.** Read on 25 December 2026 by the rule below, which was written before the training. From 3 to 15 rounds a situation the file gains **+1.28 ± 0.06 bb/100** against the two
strangers (21.9 errors above 0; the bar was 0.4 and 2.5 errors). Nothing is adopted.

| Rounds a situation | Edge over the strangers | Gain from the row above | Gain a doubling |
| --- | --- | --- | --- |
| 1.5 | -2.85 ± 0.06 | | |
| 3 | -1.84 ± 0.07 | +1.01 ± 0.05 | **+1.01** ± 0.05 |
| 6 | -1.14 ± 0.06 | +0.70 ± 0.04 | **+0.70** ± 0.04 |
| 15 | -0.56 ± 0.07 | +0.58 ± 0.05 | **+0.44** ± 0.04 |

- **Every doubling brings less**, but the last one still brings 0.44.
- **All four matches agree:** stranger A +1.28 ± 0.09, stranger B (limps) +1.27 ± 0.10, alone among five +1.42 ± 0.06, one stranger among five +1.14 ± 0.07.
- **The file loses to both strangers at every length.** They come from the new trainer. What counts here is the difference between our own files.
- **What the error leaves out: the luck of a training.** All four files come from one training. Two files of one recipe have differed by 0.3 to 0.5. The gain is about three times that. A second
  training, below, came out within 0.1 of the first.
- **What it means for the next big training, an estimate:** if 200 card groups behave the same, going from 3 to 6 rounds brings about 0.7, and from 6 to 15 about 0.6 more. Here that wasn't tested.

## The second training: next to no luck seen (reported only)

The same recipe and the same card groups with another seed, up to 3 rounds. Read on 25 December, on the same deals.

| Rounds a situation | First training | Second training | Second minus first |
| --- | --- | --- | --- |
| 1.5 | -2.85 ± 0.06 | -2.77 ± 0.06 | **+0.08 ± 0.07** |
| 3 | -1.84 ± 0.07 | -1.78 ± 0.08 | **+0.06 ± 0.05** |

- **Neither difference stands out from the cards' luck.** Both are far below the gain of 1.28.
- **It is one pair of trainings, so it is weak proof.** If two trainings typically lay 0.3 apart, a pair as close as 0.06 would still turn up about once in eight. The two rows don't count twice: they come
  from the same two trainings.
- **The gain from 1.5 to 3 rounds repeats:** +1.00 ± 0.06 in the second training, +1.01 ± 0.05 in the first. (Looked at afterwards, not planned.)
- **Not measured:** the luck at 6 and 15 rounds, and the luck of the card groups, which both trainings share.

## The ten weaker tables (reported only)

Gain in bb/100, 800,000 hands a table. The error of the average treats the ten tables as independent.

| Table | 1.5 to 3 rounds | 3 to 6 | 6 to 15 | **3 to 15** |
| --- | --- | --- | --- | --- |
| recs | +13.62 ± 1.49 | +11.58 ± 1.36 | +12.95 ± 1.40 | **+24.53 ± 1.76** |
| recmix | +7.01 ± 1.21 | +6.57 ± 1.13 | +6.38 ± 1.12 | **+12.95 ± 1.41** |
| stations | +7.53 ± 1.45 | +5.65 ± 1.27 | +5.31 ± 1.31 | **+10.96 ± 1.64** |
| real-five | +1.61 ± 0.81 | +1.87 ± 0.75 | +1.20 ± 0.73 | **+3.06 ± 0.94** |
| real-average | +1.88 ± 0.83 | +1.35 ± 0.75 | +0.86 ± 0.73 | **+2.21 ± 0.94** |
| mixed | +0.77 ± 0.81 | +0.87 ± 0.73 | -1.76 ± 0.74 | **-0.89 ± 0.93** |
| types-small | +1.57 ± 2.04 | -0.81 ± 1.97 | -0.19 ± 1.91 | **-1.00 ± 1.95** |
| types-big | +0.74 ± 1.99 | +0.51 ± 1.94 | -0.50 ± 1.88 | **+0.01 ± 1.91** |
| doubles-small | +0.71 ± 1.37 | +0.28 ± 1.37 | +0.05 ± 1.37 | **+0.33 ± 1.37** |
| doubles-big | +0.46 ± 1.53 | -0.47 ± 1.53 | +0.01 ± 1.53 | **-0.46 ± 1.53** |
| **Average** | +3.59 ± 0.45 | +2.74 ± 0.43 | +2.43 ± 0.42 | **+5.17 ± 0.47** |

- **The average says little about real people.** Nearly all of it comes from three tables of made-up weak players: recs, recmix and stations.
- **The two tables of average real people gain 2 to 3**, at 2.4 and 3.3 errors.
- **The learned types and the copies of single people show nothing**, with errors of 1.4 to 2. A gain of 2 could hide there.
- **mixed lost 1.76 ± 0.74 from 6 to 15 rounds.** That is 2.4 errors, the worst of 30 such steps, so chance can explain it.

Everything is in `results/`: `reading.txt` (the answer), `reading-all.txt` (this too) and `rows.tar.xz` (the raw results). The rest of this page is the plan as it was written, with its pauses.

Written on 24 December 2026, before the training. The bigger tree's plan (`../big_tree/PLAN.md` on its own branch) trains about 3 rounds a situation. R4 has 3.0, the
outside bot's file 8.4. What more would bring is only an estimate there. This reads it at lab size. It adopts nothing.

**The training.** One, with today's trainer: today's tree (`six-lean`), 10 card groups, 75.5 million situations, 4 threads. Files at 113, 226, 453 and
1,132 million rounds: **1.5, 3, 6 and 15 rounds a situation**. About 7 hours. (The training stood still from 08:53 to 09:55 UTC, frozen in memory, for
  the outside bot's measurement, and has run slowly since then beside the work on our own reader and what it is used for. That changes nothing in the files.
  It stood still again from 14:03 to 16:32 UTC, for the match of river search on that bot. And from 16:43 to 18:31 and from about
  19:46 to 22:08 UTC, for other free tests of river search. It ended at 00:11 UTC on 25 December. The matches after it shared the machine too.
  The weaker tables waited from 02:27 to 03:34 UTC, the second training from 04:33 to 06:37 UTC.)
- **Discounts** (early rounds count less) end at 19.35 million rounds, 1.7% of the last file, as R4's did. For the earlier files that is 17%, 8.5% and 4.3%.
  So they are cut-offs of one long training, as R+ (6.8%) is of R4's. A training planned to stop at 3 rounds would discount for less time. What that is worth isn't known.
- **No pruning**: the owner's choice for the next file (`ROADMAP.md`, item 30). R4 had it.

**The strangers.** Two files that sort cards differently (10 groups by final strength, each on its own tables), made by the new trainer, 10 million rounds each: A on today's
tree, B with limps from every seat. Nothing with our card groups counts.

**The matches.** Every file against A and against B, in both seatings, on the same deals: 8 million deals for each of the 16 matches, in 16 parts. A file's edge is the mean of its
four. The error comes from how the 16 parts differ (about 0.1 expected on a difference, 0.15 wanted).

## The rule

- **The answer is the gain from 3 to 15 rounds.** "Still pays": at least 0.4 bb/100, and at least 2.5 errors above 0.
- "Doesn't pay enough": the whole 95% range is under 0.4. Anything else: "not shown".
- For `length.py`: the gain a doubling between neighbours (from 6 to 15 rounds is 1.32 doublings).
- **Reported only:** the ten weaker tables of the tree choice, 800,000 hands each. And last, a second training up to 3 rounds (1.5 hours more): how far apart two
  trainings lie. The error above holds only the cards' luck, not the training's. Lab files from one recipe have differed by 0.3 to 0.5.

## What it can't show

- Whether 200 card groups behave the same at the same number of rounds a situation. A check on scale: R+ to R4 (0.74 to 3 rounds) gave +1.23 ± 0.11 at full size.
- The bigger tree, attackers, or real strong players. Both strangers are lab files.

## How

`run.sh` does everything and skips what is done, `read.py` is the reader. Both ran whole in miniature first (seeds 1,316,918 to 1,316,921, never read as a result).
Seeds: training 1,316,923, second training 924, card tables 925 and 926, strangers 927 and 928, matches 929, weaker tables 930.

```
W=/a/folder/outside/the/repo bash docs/research/runs/trainer_length/run.sh all
```
