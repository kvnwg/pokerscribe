# What would the exam see of the next council? ($0)

The question and the plan below were written on 25 December 2026, 10:36 UTC, before the first counted hand. It adopts nothing.

## The answer

**Read once, on 25 December 2026 at 11:35 UTC, when all 1,200 sessions had played. The exam would see the lead, but it might refuse the new council all the same, because of the amateurs.** What each council wins at the table in bb/100, and the new council minus today's on the same cards (the first two columns were labelled "more than the plain file" here until 25 December, 16:32 UTC: the plain file didn't play in this look):

| Weak kind | Today's council | The new one | The new one minus today's |
| --- | --- | --- | --- |
| Formula | +38.5 ± 2.3 | +47.4 ± 2.8 | **+8.8 ± 2.1** |
| Amateur | +18.5 ± 2.9 | +16.4 ± 2.9 | **-2.1 ± 2.1** |
| Learned | +36.2 ± 3.0 | +47.8 ± 3.0 | **+11.6 ± 2.1** |
| **The mean of the three** | | | **+6.1 ± 1.2** |

- **The mean is far above the 2.4** that is seen with a chance of one half. By blocks of 100 sessions a kind it is +5.7, +6.1, +8.7 and +3.9.
- **The exam also asks that no weak kind falls behind by 2 or more, its error included.** At amateurs the new council may well be behind. So the mean alone doesn't tell the chance.
- **The chance of being adopted, with the exam's own reader** (`../../exam/fourth/chances.py`, the figures above with their errors): **about one in four.** It hangs on the true figure at amateurs alone:

| True figure at amateurs, the other two as read | +1 | 0 | -0.5 | -1 | -1.5 | -2 |
| --- | --- | --- | --- | --- | --- | --- |
| Adopted | 0.96 | 0.76 | 0.51 | 0.27 | 0.10 | 0.02 |

- **So rule 4 of `PLAN.md` says no for now:** the exam is bought only with a chance of one half or more, worked out by kind. The rented job plays the same tables on the real file, and its figures decide.
- **One session's difference between the two councils jumps by about 42 bb/100** at each kind. The fourth exam's sizes used 48, 44 and 34.

## The plan

**Why.** The next version of the council is far ahead at tables of single real people (+12.1 ± 2.2 bb/100 more than today's, `../folk/README.md`). At the exam's three weak kinds the lab says only +1.2 ± 1.8 (`../room_safety/README.md`; until 25 December, 15:45 UTC, this line said +3.7 ± 5.3, three times too much). But the lab's figure isn't the exam's question:

- **The lab leaves out the kind of model that knows the players' maker.** That is right when we choose a version, because no real player comes from one of our makers.
- **The exam seats the council as it is, with all four kinds,** as it did three times. A related kind in the vote was worth +27 ± 4 to the average (`../reading/README.md`).

So nobody knows yet what the exam would see.

**The question.** At the exam's formula, amateur and learned tables, both councils with all four kinds of model: how much more does the new form win than today's council?

| | |
| --- | --- |
| Played | `exam play`, the exam's own program: the same seat, players and cards for both, 300 hands a session, all-in equity |
| Who | Today's council (`pays=0.06`) and the average without extra bluffs at its safe price (`agree=off&bluffs=off`, `pays=0.15`), all other options as frozen |
| The file | A lab file with 200 card groups in today's tree (the audit's X25, seed 2), the one of `../folk/README.md` |
| Seed | 1,316,680 of the exam's tuning range. The judging seeds stay shut |
| Size | 400 sessions a kind, 1,200 in all, in blocks of 100 a kind. Expected error 1.6 for the mean of the three |
| Read | Once, when all have played. Practice on 1,316,614, 8 sessions a kind, only for the time (3.4 seconds a session on 4 cores) |

**What it is used for.** Rule 4 at the top of `PLAN.md` buys the exam only with a chance of one half or more to see a clear win. **That chance is counted from tables played as the exam plays them, with all four kinds of model** (changed now, before any figure): from the same tables on the real file, which the council's rented job plays, and until then from this look.
A clear win in the exam is 2.5 errors in each of its two tests. With an error of about 0.75 a test for the mean of the three kinds, a true lead of 2.4 is seen with a chance of about one half, and one of 3.7 almost always.

**What it can't say.** A lead that lives only from the related kind of model would pass the exam and mean little for real people. So the choice of the version, the fresh tables without the related kind, and the sealed people stay as they are in `PLAN.md`. They come first.
