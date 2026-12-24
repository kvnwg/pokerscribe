# The river match, read: search on the river passes, on our lab files

**Added at 18:23 UTC:** our searcher gains among five of the outside bot as well (`AMONG_B.md`). So of the two reasons below, the second, how much a file's river leaves to repair, now carries more weight than the first.

24 December 2026, $0, six free machines. **Read once, at 17:13 UTC, when all six had finished, by the rule of `PLAN.md`.** 12,000 sessions of 300 hands, none played twice, no illegal move.

**Both versions pass, and by the rule the one that searches big pots too goes to the exam.** Lab files only. Nothing is adopted here.

| Table | Sessions | River search minus the file | Big pots too, minus that | Big pots too, minus the file |
| --- | --- | --- | --- | --- |
| **strangers** | 7,200 | **+1.8 ± 0.3** | +0.1 ± 0.0 | **+1.9 ± 0.3** |
| stations | 1,200 | +2.4 ± 0.6 | +19.7 ± 1.4 | +22.1 ± 1.5 |
| formula | 1,200 | +0.7 ± 0.6 | +1.0 ± 0.3 | +1.6 ± 0.6 |
| amateur | 1,200 | +0.8 ± 0.7 | +1.5 ± 0.4 | +2.3 ± 0.8 |
| learned | 1,200 | +2.4 ± 0.7 | +0.1 ± 0.2 | +2.5 ± 0.7 |
| All five, each counting the same | 12,000 | +1.6 ± 0.3 | +4.5 ± 0.3 | +6.1 ± 0.4 |

± is one standard error, bb/100.

## The rule, point by point

| Asked for | River search | Big pots too |
| --- | --- | --- |
| Ahead among strangers by 2.5 errors | 6.3 errors | 6.5 errors |
| At every weaker table, minus 2 errors, above -1 | Yes. The nearest is `amateur`, -0.6 | Yes. The nearest is `formula`, +0.4 |
| Big pots ahead of pots of two by 2 errors over all five tables | | +4.5 ± 0.3: yes |

- **All six bases say the same.** Each machine trained a base and a stranger of its own. Among strangers the six figures are +1.4, +2.0, +1.8, +2.4, +2.5 and +0.4, each ± 0.7: no more apart than luck
  makes them. The same holds for the other tables.
- **Big pots matter only against weak players.** Among strangers a river of three comes up once in 230 hands and brings 0.1. Leave the stations out, and big pots still add at `formula` and `amateur`.
- **About half of the paper gain reached the chips**, as before: +3.6 on paper among copies, +1.8 here.

## What it doesn't say, and that matters today

**On the outside bot's own file the same search failed, the same afternoon** (`claude/outside-river-1`, `runs/outside_bot/river/RESULTS.md`): +3.6 ± 0.6 among copies of it, but -1.3 ± 0.6 among five of our lab file and
-1.6 ± 0.4 at `learned`. How do the two fit together?

- **Our strangers are close relatives in how they play.** They sort the cards differently, but they have the same tree, the same bet sizes and the same trainer. Search guesses the others' hands by
  asking what our own file would have done. With them that guess is nearly right. The outside bot and our files really play differently, and there the guess is off.
- **A lab file has a coarse river to repair.** It has 10 card groups. The outside file has 200 and far more training. There is less to win there, and a wrong guess costs as much as ever.
- **R4 stands between the two:** our tree, but 200 groups. So this match doesn't promise that R4 gains. Two free looks can say more before anything is paid:
  1. The job's own look at R4's river, with its bar of 1.0 on paper. It is planned already.
  2. **The lab's searcher among five of the outside bot.** That is the one table where the others play really differently, and it was missing in this match. **Played and read since: +2.2 ± 0.5, the gain holds** (`AMONG_B.md`).

Raw lines: `lines/`. Again: `python3 read.py lines/lines-*.jsonl` (`results/reading.md`).
