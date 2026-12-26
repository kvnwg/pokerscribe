# Can a training round do more for nearly nothing at 200 card groups? No (26 December 2026, $0)

**Answer: nothing on the list is worth it at 200 card groups. The trainer stays as it is, and no machine is needed.** I built the one that looked best and tried it small first. It is worth about 10% more training and costs 12% more time.

**It does belong somewhere else: in games with short stacks.** With 10 blinds, all in or fold, less than a third of the errors is left after the same number of rounds. If we ever train a tournament file, take it out of the drawer (`run_outs.patch`).

**Like you're five.** When somebody puts in all their chips, the last cards decide who gets the whole pile. That is a coin toss for the biggest pile, and the file learns from the toss. I let the trainer deal those last cards five times and take the average, so the toss is quieter.
It works, but with big stacks people so seldom put everything in that the quieter toss hardly matters.

## 1. What a round could do more

"Measured" is from this page or the page named. Everything else is my estimate.

| | Idea | What I expect | What it could break |
| --- | --- | --- | --- |
| **1** | **Several boards for who is all in.** The one I built | Before: the best of the list, because one board decides two whole stacks. **Now, measured: a little at 100 blinds, eaten up by its price; much at 10** (part 2) | 12% more time a round (three players, measured). The average stays exact |
| 2 | Weigh the others' last answer (fold or call) instead of drawing it | Less than idea 1: with their cards given, most answers are nearly always the same, so there is little luck in the draw | Their average must still get the drawn hand once |
| 3 | Several whole boards for one deal, played through | Nothing, or worse. After the flop each board costs what a new deal costs, and walking the tree is 61% of the time (measured, `../many_cores/`) | All of them share the same hands of the others. Shared luck is why all 666 hands are worse than 128 (measured, `../trainer_hands/RESULTS.md`) |
| 4 | Several sets of the others' hands on one board | Nothing. It saves looking up card groups, and that is cheap already | The same: everything learns from one board |
| 5 | Fewer passes over the whole table | At most 13%: the paid training made 198,613 rounds a second with its saves and matches and 227,144 without (measured, `../trainer_hands/full_size/`). The next job already writes its files faster, and it needs no new code | Fewer files on the way, and the stop rules need those |
| 6 | Start with 10 card groups, go on with 200 | A lead that melts: each doubling of the time leaves 0.61 to 0.68 of a lead (measured). After five doublings a tenth is left | The start's mistakes stay in the average. Much code |
| 7 | Skip what is hopeless (pruning) | Nothing: 128 hands share a row, and all of them would have to be hopeless | What is skipped learns late |
| 8 | Keep a guess of every choice's worth and learn only the difference | Less luck everywhere, the only one here with a chance of more | Half as much memory again for a table of 99 GB, so a bigger machine. Not "nearly nothing" |

## 2. The one I built, and what it does

`"run_outs": 4` in a job's `training`: whoever is all in before the last card is paid the mean over the deal's own board and 4 more. A hand skips a board that holds one of its cards. Left out: the old run, bit for bit.

**At 200 card groups** (three players, 100 blinds, 128 hands a deal, one thread; the table that gets as far as a full-size file does). Edge over a stranger who sorts the cards differently, 200,000 deals, the same for all, ± the cards. Measured:

| Rounds | Without | With 4 boards more | The boards' lead | A round's processor time |
| --- | --- | --- | --- | --- |
| 1.65 million | -4.05 ± 0.09 | -3.58 ± 0.09 | **+0.48 ± 0.07** | 120 and 134 millionths of a second, 12% more |
| 6.6 million | +1.43 ± 0.08 | +1.63 ± 0.08 | **+0.20 ± 0.05** | 123 and 138, 12% more |
| 2.0 million, for comparison | -3.04 ± 0.09 | | | |

- **I wrote down how I would judge it before the last pair was played:** gain a round minus what 12% fewer rounds cost, and it had to be above 0 by 2.5 errors. **It is 0.24 ± 0.11 below, so no.** (12% are 0.16 of
  a doubling, a doubling was worth 2.74 between the two rows, 0.20 - 0.44 = -0.24. A doubling is worth less late in a training: with the 0.92 of the longer training of 24 December it is +0.05 ± 0.11. Still no.)
- **In training time:** the lead is worth 10 to 11% more rounds in both rows (estimated: 0.48 against 3.6 a doubling at that point, 0.20 against about 1.3). So it breaks even at best, early and late, and I see no reason why that should change at full size.
- **I first read it too harshly.** The first pair (2.0 and 1.65 million rounds) was meant as equal time, and the boards were 0.54 ± 0.07 behind. I had overrated their price and given them 8% less time. That is why the pair at equal rounds was played.
- **Why so little, when the all-in is the loudest luck there is?** That luck matters only where going all in is a close call. With 100 blinds it seldom is: where it is a bad idea, the file knows so after a few tries, however loud they are. What holds the file back at 200 groups is
  how seldom each group meets each situation, and only more deals help there. (The reason is my reading. The figures are measured.)

**With 10 blinds, all in or fold**, where the exact answer is known. What both players together give away, bb/100, 12 trainings each, measured:

| Boards more | 50,000 rounds | 100,000 | 200,000 | 400,000 | Time |
| --- | --- | --- | --- | --- | --- |
| none | 0.632 ± 0.024 | 0.365 ± 0.015 | 0.209 ± 0.010 | 0.118 ± 0.007 | 1 |
| 1 | 0.390 ± 0.017 | 0.223 ± 0.012 | 0.125 ± 0.008 | 0.069 ± 0.005 | 1.13 |
| 2 | 0.294 ± 0.007 | 0.170 ± 0.006 | 0.096 ± 0.004 | 0.053 ± 0.002 | 1.25 |
| 4 | 0.203 ± 0.010 | 0.116 ± 0.005 | 0.064 ± 0.003 | **0.034 ± 0.002** | 1.38 |
| 6 | 0.164 ± 0.007 | 0.092 ± 0.004 | 0.052 ± 0.002 | 0.028 ± 0.001 | 1.46 |

One board more is worth nearly twice the training for 13% more time. Four are worth about four times the training for 38%.

**What was checked (measured):**

- **The sum of all updates is exact.** Against a slow program that plays every hand by itself and pays every board by the game's own rules: six cases with 2, 3 and 6 players, 1 to 6 boards more, rake and antes. And what four threads add up is what the table holds, difference 0.
- **The average is the same.** 6 million deals: the new boards are worth the same as the first within 0.004 bb, each player with 20 bb in, before the flop, on it and on the turn, for six kinds of hands. (My first version of this check showed a difference of 0.2 bb. The check was
  wrong, not the code: it took the mean over a deal's hands of one kind, and how many there are depends on the deal's own board. The sum over the hands has no such fault.)
- **The luck does fall:** the mean square of what an all-in pays falls by 72% before the flop, 53% on it and 37% on the turn.
- **Off means off:** files of old settings have the same fingerprints. A run keeps its setting through a stop, and a restart that says something else is refused.

**The engine stays as it was.** `run_outs.patch` holds the code and its tests; it applies to this commit's engine (`git apply docs/research/runs/trainer_more/run_outs.patch`). All tests of `cfr` and `toygames` and those of `abstract_game`'s and `blueprint`'s
every-hand trainer passed with it, also those on built tables. `programs/`: the two small labs.

## 3. What this says about the full-size training

- **Don't wait for a better trainer.** The proposed training of the bigger tree can run with the one its checks were made with.
- **The levers that are left cost money, not code:** more rounds, or more memory (idea 8).
- **The test on a free 4-core machine isn't written,** because its answer is here: the same game, the same 200 groups, the same stranger. It would only make a small number more exact.

## Limits

- One training of each kind at 200 groups, three players, up to 6.6 million rounds. That is about where the training of 24 December stood after 20 minutes, a quarter of what R+ got. The luck between two trainings was 0.03 at four players (`../trainer_hands/RESULTS.md`);
  I count 0.1.
- Only 4 boards were tried here. One board costs less and gives less, so I expect the same answer.
- Our own lab files and one stranger. Nothing here is about strength.
- Six players weren't tried. I expect the same.

Seeds: 1,319,740 for everything at 200 groups; the ten-blind game used 1,319,740 to 1,319,751. **The last eleven lie outside my block, a slip of mine.** They only dealt that small game, and nobody had them on a list. 1,319,731 to 1,319,739 stay unused (`docs/research/seeds.json`,
"trainer-more-per-round").
