# The council at full size: the result

**It passes. The reader's words: "GO ON. Build: the council."** Run on 23 December 2026, 17:38 to 19:18 UTC,
from commit 3d506558. About $2.50 of the $5 cap. One machine, no restart, nothing left running. `PLAN.md` has the
question and the reading, both fixed before the run.

## In plain words

All figures are bb/100 more than the same file without the council, on the same deals. ± is one standard error.

- **Weaker players: it wins more at all 12 kinds of table**, by 7 to 42. The average is +22.3 ± 0.8. At tables with
  copies of single real people it's +7.3 ± 0.6 and +9.3 ± 0.5.
- **Strong opponents: it stays out of the way.** It changed at most 7 moves in 1,000, for -0.5 ± 0.4 to +0.6 ± 0.7.
- **Players who start weak and then play our own file:** it still gains, and after the change it loses nothing that
  can be measured (-0.4 ± 1.0 at worst).
- Nothing is adopted by this. It opens step 5.1 of the audit's plan: the council in the real code.

## Which version

Both versions pass. The rule fixed before the run picks the council **with** its notes on each player and its gate,
because it was ahead of the simpler one by more than 2 standard errors at single real people (+0.4 ± 0.1, priced) and
in both halves at two tables (doubles-small, mixed).

That lead is real but small, and the simpler version has things going for it that the rule didn't weigh:

| | With notes and gate | Without |
| --- | --- | --- |
| The 12 weaker tables, average, played | +22.3 ± 0.8 | +21.6 ± 0.9 |
| Copies of real people who change after 150 hands, two tables, played | +4.5 ± 0.8, +3.8 ± 0.8 | +8.4 ± 1.3, +8.5 ± 1.3 |
| Strong opponents in sessions of 300, average of the three | +0.0 ± 0.2 | +3.5 ± 0.8 |
| Five copies of its own file | 0.0, no move changed | +4.1 ± 2.5 |
| An attacker (LBR6) can play it as it is | No, it remembers | Yes |

- **The +3.5 is not proof of strength.** Two of those three opponents sort cards into the same groups as our file.
  Against the one real stranger it is +1.3 ± 1.3. The project's rule: a win among relatives never counts as strength.
- **What follows.** The version with notes contains the other one, so both get built, as two switches. Which one goes
  to the exam is settled on tuning seeds, by a rule written down before those results are seen.

## How far to trust it

- All 46 parts are there, each table has over 20,000 hands a version, and the two halves agree everywhere.
- The manager recomputed every "played" and "priced" figure from the raw lines with other formulas (errors from the
  spread between the 16 processes). They match the reader's.
- **Sessions were shorter than planned at the slow tables**, as the plan warned. The clock ended them. Hands a session
  on average: 295 at the doubles, 170 to 272 at the other weaker tables, 193 at change-real-average and
  change-stations (so only about 43 hands after the change there), and 2,032 to 2,532 in the long sessions.
- **What it can't show.** The copies of real people come from hands of 2009. Only the "change" tables ever adapt, and
  only in one way. The stranger is a small file trained for 4 minutes. No attacker has tried the council yet.
- **The raw results** are in `results.tar.xz` here (50 small files, sha256
  `65d5964df7c1163db1376a627721de49c32956fcaf41de09e98390284d3d485e`). Unpack it and run
  `prepare.py result FOLDER/council`: it gives the print below, word for word.

## The reader's print, whole

"council" is the version with notes and gate, "without" the one without.

```
bb/100 over the file, one standard error after the ±. Played: the session is the unit. Priced: blocks of sessions.

The 13 tables
table                version      hands sessions the file itself         played         priced   played, halves   priced, halves  changed
doubles-small        council     876833     2969     +24.1 ± 0.9     +9.3 ± 0.5    +10.7 ± 0.2      +8.7 / +9.8    +10.7 / +10.7     5.7%
                     without     876833     2969     +24.1 ± 0.9     +9.5 ± 0.6    +10.0 ± 0.2      +9.9 / +9.2     +10.2 / +9.8     5.6%
doubles-big          council     836836     2833     +24.3 ± 1.1     +7.3 ± 0.6     +7.7 ± 0.2      +7.9 / +6.7      +7.7 / +7.8     4.4%
                     without     836836     2833     +24.3 ± 1.1     +6.6 ± 0.7     +7.5 ± 0.2      +7.7 / +5.6      +7.6 / +7.3     5.1%
real-average         council     101590      384     +12.4 ± 4.0    +22.4 ± 2.7    +19.5 ± 1.1    +21.7 / +23.0    +20.1 / +18.9     5.4%
                     without     101590      384     +12.4 ± 4.0    +23.6 ± 2.8    +19.8 ± 1.1    +29.5 / +17.7    +21.1 / +18.5     5.3%
stations             council      84829      383     +17.3 ± 6.2    +38.1 ± 3.8    +38.0 ± 2.3    +41.1 / +35.2    +34.5 / +41.5     7.3%
                     without      84829      383     +17.3 ± 6.2    +33.9 ± 3.6    +35.7 ± 1.8    +40.1 / +27.7    +32.6 / +38.8     6.8%
real-five            council      49181      256     +12.7 ± 5.4    +21.9 ± 3.6    +16.8 ± 1.7    +23.4 / +20.5    +16.6 / +17.0     5.8%
                     without      49181      256     +12.7 ± 5.4    +23.2 ± 3.3    +17.9 ± 2.1    +23.0 / +23.5    +18.5 / +17.3     5.7%
recs                 council      43603      256     +13.8 ± 9.8    +42.2 ± 6.3    +41.7 ± 3.2    +44.3 / +40.0    +41.1 / +42.3     5.5%
                     without      43603      256     +13.8 ± 9.8    +43.8 ± 6.0    +43.4 ± 3.3    +39.6 / +48.1    +45.1 / +41.7     5.8%
recmix               council      32190      128     +18.8 ± 9.4    +24.2 ± 5.7    +27.1 ± 3.0    +26.6 / +21.7    +29.7 / +24.5     5.6%
                     without      32190      128     +18.8 ± 9.4    +23.0 ± 5.8    +26.8 ± 3.1    +22.7 / +23.3    +27.4 / +26.2     6.2%
mixed                council      54067      256     +31.0 ± 5.0    +34.3 ± 3.3    +29.3 ± 1.4    +34.0 / +34.7    +28.9 / +29.7     5.7%
                     without      54067      256     +31.0 ± 5.0    +31.1 ± 3.4    +23.8 ± 1.4    +25.1 / +37.0    +23.4 / +24.3     5.7%
nits                 council      64316      256     +41.2 ± 1.7    +18.9 ± 1.2    +19.1 ± 0.8    +20.1 / +17.8    +18.3 / +19.8     8.5%
                     without      64316      256     +41.2 ± 1.7    +15.9 ± 1.3    +17.9 ± 0.7    +15.6 / +16.1    +17.3 / +18.5     6.7%
types-small          council      61709      256     +31.3 ± 4.9    +21.9 ± 3.0    +19.5 ± 1.4    +21.6 / +22.2    +19.7 / +19.2     4.8%
                     without      61709      256     +31.3 ± 4.9    +21.1 ± 2.9    +19.5 ± 1.0    +23.0 / +19.2    +18.6 / +20.4     4.7%
types-big            council      64473      256     +30.6 ± 4.7    +17.1 ± 2.8    +17.8 ± 1.0    +14.8 / +19.5    +17.2 / +18.4     4.4%
                     without      64473      256     +30.6 ± 4.7    +17.8 ± 3.1    +18.3 ± 1.0    +16.3 / +19.3    +18.2 / +18.4     4.3%
sensible-tag         council      69687      256     +13.7 ± 3.1    +10.4 ± 1.4     not priced    +10.5 / +10.4                      6.1%
                     without      69687      256     +13.7 ± 3.1     +9.1 ± 1.3     not priced     +10.3 / +7.9                      4.2%
copies               council      35203      131      +2.5 ± 5.2     +0.0 ± 0.0     +0.0 ± 0.0      +0.0 / +0.0      +0.0 / +0.0     0.0%
                     without      35203      131      +2.5 ± 5.2     +4.1 ± 2.5     +3.9 ± 0.8      +5.0 / +3.2      +4.9 / +2.8     3.1%

Strong opponents
table                version      hands sessions the file itself         played         priced   played, halves   priced, halves  changed
stranger-300         council     123751      511      +9.1 ± 3.0     -0.5 ± 0.4     not priced      -1.0 / -0.0                      0.3%
                     without     123751      511      +9.1 ± 3.0     +1.3 ± 1.3     not priced      +1.4 / +1.3                      3.0%
stranger-3000        council     324050      128     +11.4 ± 1.8     -0.0 ± 0.1     not priced      -0.0 / -0.1                      0.1%
route-l-300          council      99784      384      +1.7 ± 3.2     +0.6 ± 0.7     not priced      +0.7 / +0.6                      0.7%
                     without      99784      384      +1.7 ± 3.2     +4.7 ± 1.6     not priced      +8.5 / +0.8                      3.3%
route-l-3000         council     260157      128      +2.3 ± 1.9     +0.6 ± 0.3     not priced      +0.6 / +0.7                      0.3%
likeliest-300        council     118393      488      +3.1 ± 2.8     +0.0 ± 0.0     not priced      +0.0 / +0.0                      0.0%
                     without     118393      488      +3.1 ± 2.8     +4.5 ± 1.4     not priced      +3.3 / +5.7                      3.3%
likeliest-3000       council     309326      128      +1.6 ± 1.7     +0.0 ± 0.0     not priced      +0.0 / +0.0                      0.0%

Players who change after 150 hands
table                version      hands sessions the file itself         played         priced   played, halves   priced, halves  changed
change-doubles-small council     214630      768     +15.1 ± 2.1     +4.5 ± 0.8     +4.9 ± 0.2      +4.7 / +4.3      +4.9 / +4.9     3.0%
    before the change +7.3 ± 1.2, after it +1.2 ± 1.1
                     without     214630      768     +15.1 ± 2.1     +8.4 ± 1.3     +7.5 ± 0.4     +6.1 / +10.6      +7.8 / +7.3     5.5%
    before the change +11.2 ± 1.7, after it +5.1 ± 2.2
change-doubles-big   council     210196      768     +11.6 ± 2.2     +3.8 ± 0.8     +3.5 ± 0.2      +3.8 / +3.9      +3.1 / +3.9     2.5%
    before the change +7.4 ± 1.3, after it -0.4 ± 1.0
                     without     210196      768     +11.6 ± 2.2     +8.5 ± 1.3     +6.7 ± 0.3     +6.9 / +10.1      +6.8 / +6.6     5.3%
    before the change +11.4 ± 1.9, after it +5.1 ± 1.9
change-real-average  council      49408      256      +6.8 ± 5.4    +17.9 ± 3.5    +12.7 ± 1.6    +20.8 / +15.0    +14.2 / +11.3     5.3%
    before the change +23.9 ± 4.7, after it +8.4 ± 5.0
                     without      49408      256      +6.8 ± 5.4    +15.6 ± 3.3    +14.3 ± 1.8    +14.8 / +16.5    +15.1 / +13.6     5.3%
    before the change +20.6 ± 4.6, after it +7.7 ± 4.6
change-stations      council      49323      256     +18.8 ± 7.1    +23.6 ± 4.2    +25.4 ± 1.9    +18.7 / +28.4    +24.7 / +26.1     6.4%
    before the change +32.5 ± 6.3, after it +9.5 ± 3.9
                     without      49323      256     +18.8 ± 7.1    +29.5 ± 4.1    +21.8 ± 1.7    +26.6 / +32.4    +20.6 / +23.1     6.1%
    before the change +40.4 ± 6.1, after it +12.3 ± 3.8

The council: passes
  single real people, priced: +9.2 ± 0.1 (must be above +4)
  the halves agree everywhere

Without memory and gate: passes
  single real people, priced: +8.8 ± 0.1 (must be above +4)
  the halves agree everywhere

The council minus the other at single real people, priced: +0.4 ± 0.1
  the council is ahead by over 2 errors in both halves at: doubles-small, mixed

GO ON. Build: the council.
```
