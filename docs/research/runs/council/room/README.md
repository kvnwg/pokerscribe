# How much is left at weak tables, and what leaves it there

**Not final. Figures as of 25 December 2026, 01:40 UTC; the runs go on.** `PLAN.md` has what was fixed beforehand, and every change on the way. $0.

## The answer so far

**Very much is left.** Somebody who knows how the five weak players play, but never their cards, wins about **259 ± 5 bb/100** more than our plain file. Our safer council wins about 12 more on the same cards.

**Two steps leave most of it:** our models aren't the right people (106 ± 8), and all four kinds of model must agree (64 ± 6).

## Who knows what: bb/100 more than the plain file

Priced, the three weak kinds together. 160 sessions a kind for step 1. The others have 80 at the formula kind and 40 at the two others so far.

| Step | Formula | Amateur | Learned | Together | This step |
| --- | --- | --- | --- | --- | --- |
| 1. The truth: the very players at the table | +456 ± 11 | +203 ± 7 | +118 ± 5 | **+259 ± 5** | |
| 2. The right maker, other people | +399 ± 14 | +115 ± 13 | +108 ± 9 | **+207 ± 7** | -49 ± 7 |
| 3. Our four kinds, their average | +165 ± 9 | +49 ± 11 | +90 ± 8 | **+102 ± 6** | **-106 ± 8** |
| 4. All four must agree | +46 ± 4 | +32 ± 5 | +34 ± 4 | **+37 ± 3** | **-64 ± 6** |
| 5. One standard error off each | +25 ± 3 | +16 ± 4 | +24 ± 4 | **+22 ± 2** | -15 ± 3 |
| 6. The hedge of 0.3 | +23 ± 3 | +12 ± 6 | +17 ± 3 | **+17 ± 2** | -5 ± 2 |
| 7. The gate: the frozen council | +20 ± 3 | +12 ± 6 | +16 ± 3 | **+16 ± 2** | -1 ± 1 |
| 8. The account: the safer council | +15 ± 2 | +10 ± 5 | +10 ± 2 | **+12 ± 2** | -4 ± 1 |

The chips won say the same: +263 ± 6 for step 1.

**Beside the steps:**

| | Together |
| --- | --- |
| The truth, 8 times the deals | +249 ± 7, no more than with the usual deals |
| The truth, with one error off and the hedge | +149 ± 3 |
| One pot for all models, 4 times the deals, with one error off, the hedge and the gate | **+46 ± 4** |

**The one pot** drops the agreement. All models of all kinds are in one list, and each counts as much as it foretold the player.

## Is the pot only good at players it knows?

The doubt: its models come from the same workshops as the test players. The rule was written before (`PLAN.md`): it holds if it beats the frozen council by 2.5 errors in both tests.

| bb/100 more than the plain file | Frozen council | One pot | The pot's lead | Errors |
| --- | --- | --- | --- | --- |
| The three kinds, all models | +16 ± 2 | +46 ± 4 | +30 ± 4 | 7.5 |
| **Test 1:** the three kinds, without the related kind of model | +13 ± 2 | +29 ± 4 | **+16.0 ± 4.5** | **3.6** |
| **Test 2:** the blind kind (`gut`), 80 sessions | +38 ± 3 | +59 ± 7 | **+21.1 ± 7.0** | **3.0** |
| The blind kind, both with the account | +30 ± 3 | +42 ± 7 | +12.5 ± 6.7 | 1.9 |

**It holds.** About half of its lead at the three kinds was knowing the maker. With the account, its lead at the blind kind isn't clear.

## The very loose table

B0, our old rule engine, wins 56.4 ± 2.3 bb/100 more there than our plain file: +71.6 ± 2.3 against +15.2 ± 1.7, 1,600 sessions, the same cards, in chips. The other arms follow.

## To run it again

```bash
cd engine && cargo build --release -p council --example room
bash docs/research/runs/council/room/run.sh LAB ROOM          # the lab folder with the card tables and both files, and the program
python3 docs/research/runs/council/room/room.py steps LAB/rows/1/*.csv
```
