# How many hands a deal? 128 beats all of them (24 December 2026, $0)

**The bigger tree's test on six machines is read too, and it holds** (`pairs/README.md`, part B): with 128 hands it wins +1.85 ± 0.30 more at the exam's weak kinds than today's tree, and loses nothing we can see among strangers. Second trainings at six players were planned and dropped for it, so each six-player figure is one training.

**The question** (`PLAN.md`). Today's trainer deals the trained player one hand and updates that one. The new trainer updates all 666 hands it could hold. Is a handful
of hands on more deals better, with 200 card groups?

**The answer so far: yes, but not a small handful.** 128 or 32 hands a deal beat all 666 at the same processor time, and all of them beat today's trainer by far, in short trainings and in the longest one we could run here. 8 hands
are too few. 128 hands need about half the computing that all hands need for the same strength.

## Six players, 40 minutes on 4 threads each (measured)

Edge over a stranger that sorts cards differently: half of what the file wins alone among five strangers, minus what a stranger wins alone among five of the file. bb/100, ± one standard
error of the cards. 400,000 deals, the same for all.

| Hands a deal | Rounds a second | Rounds in 40 minutes | After 20 minutes | After 40 minutes | Minus all hands, same deals |
| --- | --- | --- | --- | --- | --- |
| 1 (today's trainer) | 35,454 | 70.3M | -3.40 ± 0.05 | +1.27 ± 0.05 | -6.85 ± 0.04 |
| 8 | 20,273 | 50.9M | +6.01 | +7.58 ± 0.04 | -0.54 ± 0.03 |
| 32 | 18,304 | 43.3M | +7.98 | +8.58 ± 0.04 | +0.46 ± 0.03 |
| **128** | 12,957 | 27.6M | +7.96 | **+8.63 ± 0.04** | **+0.51 ± 0.03** |
| All 666 | 7,903 | 14.6M | +6.96 | +8.12 ± 0.04 | |

- **128 hands pass both bars**, the brief's (0.5 ahead of today's trainer) and mine (0.5 ahead of all hands), the second one only just. 32 hands miss mine by 0.04 and are level with 128.
- **The lead over all hands shrinks with time:** 1.00 after 20 minutes, 0.51 after 40.
- **The attacker sees no price.** fcpa6 (100,000 deals, the same cards) wins +0.85 ± 1.28 more from the file of 128 hands than from today's trainer's, and -1.10 ± 1.27 from the one of 32.
- The project's own evaluator reads the same: +8.40 ± 0.18 for 128 hands, where the exact one says +8.63 ± 0.04.

## Four players, 30 minutes on one thread each, two trainings (measured)

| Hands a deal | After 15 minutes | After 30 minutes | Minus all hands at 30 minutes (first training) |
| --- | --- | --- | --- |
| 1 (today's trainer) | -7.78, -8.87 | -0.54, -1.44 | -10.72, -11.61 |
| 32 | +9.87 | +11.15 | +0.98 |
| **128** | +10.22, +10.18 | **+11.47, +11.44** | **+1.30, +1.26** |
| All | +7.60, +7.28 | +10.17, +9.90 | -0.28 (the second) |

Errors of the cards are 0.04 to 0.07. **The luck between two trainings** is 0.03 with 128 hands, 0.3 with all hands and 0.9 with today's trainer. So a gap of 1.3 between 128 and all hands isn't luck.

fcpa6 (100,000 deals, the same cards) wins 4.38 ± 1.82 less from the file of 128 hands than from today's trainer's, and 1.87 ± 1.81 less from the one of all hands. No price here either.

**This table doesn't stand in for a long training.** Each situation that play reaches was trained about 5 times here, as in the six-player runs. R+ had 42, R4 134 (`PLAN.md`, corrected at 14:56 UTC).
I first wrote that it stood where R+ stands. That was wrong.

## Three players, 90 minutes on one thread each: does the lead last? (measured)

A small table (5.4M situations), so that each is trained as often as in a full-size file. One training a setting, 400,000 deals, a stranger of its own.
"Times trained" is today's trainer's traversals for each situation that play reaches. R+ has 42, R4 134.

| After | Times trained | Today's trainer | All hands | 128 hands | **Lead of 128 over today's** | Lead of all over today's |
| --- | --- | --- | --- | --- | --- | --- |
| 22 minutes | 9 | -8.20 | +0.03 | +1.65 | **+9.85 ± 0.07** | +8.24 ± 0.06 |
| 45 minutes | 18 | -3.44 | +1.57 | +2.57 | **+6.01 ± 0.06** | +5.01 ± 0.05 |
| 67 minutes | 26 | -1.65 | +2.17 | +2.92 | **+4.58 ± 0.05** | +3.83 ± 0.05 |
| 90 minutes | 34 | -0.72 | +2.47 | +3.11 | **+3.83 ± 0.05** | +3.18 ± 0.05 |

128 hands stay ahead of all hands to the end: +1.62, +1.00, +0.75, +0.64 (± 0.04).

**The rule written before the first training** (`PLAN.md`, 15:04 UTC):

1. *Ahead by 0.5 and 2.5 errors at the end, and still by 0.5 at R4's stage:* **passed on this table's own scale.** +3.83 at the end. R4's stage is about two doublings further, and each doubling
   leaves 0.61 to 0.64 of the lead, so about +1.6 there (estimated). The rule said "with the fall it showed" and not whether that is a share or an amount. I take the share. The same amount again
   (2.18 a doubling) would end below 0, but the readings rule that out: the first doubling cost 3.84, the second 2.18.
2. *At 0 or below:* no.
3. *In time:* 128 hands are stronger after a quarter of the time (+1.65) than today's trainer after all of it (-0.72). So **more than 4 times less computing** (measured), about 10 times (estimated).

The numbers fit: the highest regret reached 1.3% of the largest that can be stored with 128 hands, 6.7% with all hands. The lower limit was reached by 0.9 to 1.4% of the entries, with all hands by 2.5 to 3.4%.

## Does the three-player table speak for full size? Its fall does, its height doesn't

| Table | Times trained | Lead of 128, first and second reading | Share left after one doubling of the time |
| --- | --- | --- | --- |
| Six players | 3.5, 5.6 | +11.36, +7.36 | 0.65 |
| Four players, two trainings | 3.3, 5.3 | +18.00, +12.01 and +19.05, +12.88 | 0.67, 0.68 |
| Three players, 22 to 45 minutes | 9, 18 | +9.85, +6.01 | 0.61 |
| Three players, 45 to 90 minutes | 18, 34 | +6.01, +3.83 | 0.64 |

- **The fall is the same everywhere:** each doubling of the time leaves 0.61 to 0.68 of the lead, early and late (all hands: 0.61 to 0.70).
- **The height isn't.** Carried on from 40 minutes to the same stage, six players would be at about +1.5, and three players are at +3.8. So they don't lie on one curve in bb/100, and this table's
  +1.6 at R4's stage can't be read as six-player bb/100.
- **So I carry the six-player lead on with that fall** (estimated): +7.36 after 70M rounds of today's trainer gives +1.1 to +1.7 at R+'s length and **+0.4 to +0.8 at R4's, about +0.55 in the middle.**
- **A check against the paid run:** the same sum for all hands says +1.0 to +1.5 at R+'s length. The paid run's own points say about +0.7 to +1.2 (estimated from its trend). Near, and a bit lower.

**So on today's tree the gain over R4 is about +0.5, right at the line of 0.5, not clearly above it.** That is a hair more than the +0.45 I wrote before, and it changes nothing: today's tree isn't worth a paid file for that.

## In money: how many times less computing for the same strength

| Compared | Figure | |
| --- | --- | --- |
| 128 hands against all hands, six players | about 1.8 times less: 128 hands have after 20 minutes nearly what all hands have after 40 | Measured, short trainings |
| 128 hands against all hands, four players | about 2 times less | Measured, short trainings |
| All hands against today's trainer, full size | 2.2 to 2.6 times less as paid, 4 to 7 at the later speed, less the longer it runs | From the paid run (`../fast_trainer/full_size/`), turned into time in `NEXT.md` |
| 128 hands against today's trainer, three players, at nearly R+'s stage | more than 4 times less, about 10 | Measured, and estimated |
| 128 hands against today's trainer at R4's length, six players | 3.5 to 7 times less | **Estimated.** The three-player table fits it but can't narrow it |

## What next

`NEXT.md`: what a full-size file would gain, and the test of the bigger tree. `full_size/`: the job, its settings and its dry run. Nothing is launched.
