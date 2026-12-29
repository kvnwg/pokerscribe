# What does the council win when only some of the others are weak? ($0, a look, no gate)

**The result, read once on 29 December 2026, 20:09 UTC.** With two weak players of five, today's council keeps about a fifth of what it wins with five; with one, about a tenth. If every weak player were worth the same everywhere, it would be two fifths and one fifth. So about half of what a weak player is worth to us is lost once strong ones sit beside them. On average it cost nothing at any of the three.

| bb/100, in chips | 5 weak, 300 tables | 2 weak, 400 tables | 1 weak, 400 tables |
| --- | ---: | ---: | ---: |
| The plain file | +9.9 ± 4.0 | +9.7 ± 3.2 | +4.9 ± 2.9 |
| Today's council less the plain file | **+20.3 ± 2.3** | **+4.5 ± 1.0** | **+1.9 ± 0.8** |
| V2 less the plain file | +21.6 ± 3.4 | +6.2 ± 1.1 | +4.0 ± 1.1 |
| V2 less today's council | +1.4 ± 3.4 | +1.8 ± 1.2 | +2.2 ± 1.1 |
| Today's council: the share kept | 1 | **0.22 ± 0.05** | **0.09 ± 0.04** |
| V2: the share kept | 1 | 0.29 ± 0.07 | 0.19 ± 0.06 |

- **V2's lead with five weak players is much smaller than in the older tests** (+10.0 ± 3.1 in the lab, +8.3 ± 1.9 for its sibling on `big-tree`). The gap to the first is 1.9 errors: it may be luck, and it is a reason to play the sealed people before believing the 8.
- **Fewer tables than planned.** The container stops every program after two hours, so the play ended after 90 minutes, not 100, with 300, 400 and 400 tables. A block of 200 tables with two weak players was cut off half way and isn't counted. Nobody had looked at a figure before.
- **What it can't say:** the files are small, and the strong seats are copies of one file. The errors of the shares take the three kinds of table as independent. No thinking was on. Why the half is lost wasn't tested: the council being shut is the likely reason, not the only one.
- Rows: `programs/rows_mixed.tar.gz`. Reading: `programs/mixed_read.py FOLDER`, written before any row was looked at.

**The plan, written on 29 December 2026, 18:10 UTC, before any hand.** Every table of our exam seats five of one kind. A real table has a few weak players and some strong ones. The council acts only while everybody still in has paid, so one strong player in the pot shuts it. Nobody has counted what is left of its win.

- **Files:** two lab files of 12 minutes each on 4 cores (tree `six-mwi`, 20 card groups, no weak seats), ours with training seed 1,320,341, the stranger with other card groups and seed 1,320,342. Small files: only the shares below carry over, not the sizes.
- **Tables:** the folk's open people, seed 1,317,859 (never used), tables of 300 hands; 5, 2 and 1 of the five are weak, the others are the stranger. The weak seats move round from table to table.
- **In our seat on the same cards:** the plain file, today's council, V2 at 0.20 (`agree=off&bluffs=agree&credit=5`).
- **Sizes:** 400 tables with five weak players, 800 with two, 800 with one, or what is there after 100 minutes; the page says which. In chips, by table.
- **Read once.** It decides nothing. It tells the size of the gap: what today's council wins with two weak players as a share of what it wins with five.
