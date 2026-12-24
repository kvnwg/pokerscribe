# The truth test, read: how much a wrong guess of the others' hands costs river search

24 December 2026, $0, lab only. **Read once, at 19:17 UTC, when all ten tables were complete, by the bars of `../TRUTH.md`.** 17,894 rivers of two. Every one could be worked out, and no move was without an explanation. It adopts
nothing.

## The answer

- **The guess does cost something at every table:** 0.6 to 5.2 bb/100.
- **On the outside bot's file B, little can be won back.** Even with the others' real hands known, search on the river beats B's plain file by only +0.2 ± 0.2 at `learned` and +1.3 ± 0.3 among five of our lab file.
- **On our lab file much more is there.** With the hands known it beats the plain file by 1.1 to 6.0, and today's guess already gets 0.5 to 2.3 of that.

| Table | Rivers | What the wrong guess costs (`truth` minus `guess`) | The most a reading can win (`truth` minus `file`) | Today's gain (`guess` minus `file`) | Today's gain in the match |
| --- | --- | --- | --- | --- | --- |
| **B at `learned`** | 2,823 | **+1.6 ± 0.2** | **+0.2 ± 0.2** | -1.4 ± 0.3 | -1.6 ± 0.4 |
| **B among five of our lab file** | 3,545 | **+3.1 ± 0.2** | **+1.3 ± 0.3** | -1.8 ± 0.3 | -1.3 ± 0.6 |
| B among five of itself | 2,165 | +1.1 ± 0.1 | +4.0 ± 0.4 | +2.9 ± 0.4 | +3.6 ± 0.6 |
| B at `formula` | 1,429 | +3.7 ± 0.5 | +4.0 ± 0.6 | +0.3 ± 0.5 | -0.2 ± 0.5 |
| B at `amateur` | 1,328 | +5.2 ± 0.5 | +4.4 ± 0.7 | -0.8 ± 0.6 | +0.1 ± 0.6 |
| Lab file at `learned` | 1,276 | +0.6 ± 0.1 | +1.1 ± 0.3 | +0.5 ± 0.3 | |
| Lab file among five strangers | 1,378 | +2.0 ± 0.2 | +4.3 ± 0.5 | +2.3 ± 0.4 | |
| Lab file at `formula` | 1,294 | +3.7 ± 0.6 | +4.6 ± 0.6 | +0.8 ± 0.5 | |
| Lab file at `amateur` | 1,110 | +4.2 ± 0.4 | +5.8 ± 0.7 | +1.6 ± 0.5 | |
| Lab file among five of B | 1,546 | +3.9 ± 0.3 | +6.0 ± 0.5 | +2.1 ± 0.4 | |

± is one standard error, bb/100. The first two tables decide, the others explain.

## The bars

| Asked for | Weak players (B at `learned`) | Strong strangers (B among five of our lab file) |
| --- | --- | --- |
| The instrument agrees with the match, within 2.5 joint errors | yes, 0.6 errors apart | yes, 0.8 errors apart |
| 1. The guess costs at least 1, and is 2 errors above zero | yes, +1.57 ± 0.17 | yes, +3.09 ± 0.21 |
| 2. The truth beats the plain file by 2 errors | **no**, +0.21 ± 0.22 | yes, +1.30 ± 0.28 |
| **So** | **This half stops here** | **Step 2 may be proposed** |

**The rule on bet sizes also applies:** among our lab file's players 58% of the cost sits after bets of an unknown size, and only 42% of the rivers have one. By the rule the reading of sizes comes first, before any weights.

**But I doubt that sizes are the reason.** Odd bets come in bigger pots. In % of the pot the guess costs the same with them and without (this table wasn't in the plan, I added it after the reading):

| B among five of our lab file | Mean pot at the river's start | What the guess costs, in % of that pot |
| --- | --- | --- |
| Only known sizes before it | 17 bb | 1.7 ± 0.1 |
| An odd size before it | 32 bb | 1.9 ± 0.2 |

So a better reading of odd sizes would probably win back little. The guess is wrong about these players in general.

## What it means

1. **B: leave search on the river off.** Among our lab file's players a better reading must win back 58% of what the guess costs only to break even with the plain file (1.8 of 3.1). A perfect one ends at +1.3.
   Half of the cost won back would still lose.
2. **Our own files: the room is real.** A better reading could add up to 2 among strangers and 3.7 to 4.2 at `formula` and `amateur`, on top of what search wins today. That is for a lab file. Its
   river is coarse (10 card groups), and that is what search repairs.
3. **R4 is the open question, and this test can answer it for $0.** R4 has our tree and 200 groups, like B. The same program with R4 in the seat says what search would win there and what a better reading could add, with
   errors near 0.3. It takes about an hour on 4 free cores (estimated) on a machine that has R4's file.
4. **A part of the cost is our own choice.** Among five copies of B the guess is nearly right, and still costs 1.1. There it is mostly the 20% blind guess, the price of not trusting it.

## How far to trust it

- The instrument came within 1.2 joint errors of all five matches with B. Our lab file has no match at the same tables. The river match had other bases and other players. Against it four of its five tables agree within 1 joint
  error (counting `../AMONG_B.md`). At `learned` it is +0.5 ± 0.3 here and +2.4 ± 0.7 there: 2.5 errors apart. So take the lab file at `learned` with care.
- B's table at `learned` was played twice by accident, in part, on two machines: 1,350 of 1,350 numbers are the same.
- One lab file, one seed, rivers of two only. `truth` knows the others' hands, not their habits. What knowing the habits is worth at the weak tables is not in these figures.

## Step 2, as a proposal

**Later the same day: the three readings are built and tried, and all fail by far (`../better/RESULTS.md`).** R4 in the seat is still open.

**First R4 in the seat** (point 3 above, no new code). It decides whether any reading is worth building:

```bash
# On a machine with R4's file and B's. The same command goes on after a stop. The seed is new and must be registered first
OUT=$HOME/truth-r4 SEED=... TABLES="lab-learned lab-formula lab-amateur lab-outside lab-same" LAB="R4.bps?tables=DIR&read=never-all-in+near-all-in&map=1" B="FILE.plcp?tables=DIR" bash run.sh
```

- If `truth` minus `file` isn't at least 2 errors above zero at `learned`, `formula` and among five of B, stop. Search on the river then isn't for R4 either.
- If it is, **test readings with this same instrument, not with matches.** It needs 20 to 80 times fewer hands. Three candidates, one at a time, each against today's guess on the same rivers:
  1. After an odd raise, read only that it was a raise, not how big (the rule's "sizes first", and the cheapest to build).
  2. More blind guess after an odd size, less after known ones. Among copies the 20% costs 1.1.
  3. The safeguard of `../READING.md`: a wrong guess can't make us easier to beat than the plain file is.
- **The bar for each**, written now: it wins back at least a third of what the guess costs among strong strangers, by 2 errors, and loses no more than 0.5 among copies. Fresh seeds, and the winner is confirmed once more on fresh rivers.

Raw lines: `lines/`. Again: `python3 read.py lines/*.gz` (`reading.md`).
