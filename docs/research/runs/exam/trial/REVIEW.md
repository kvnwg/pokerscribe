**Verdict: launch after these fixes.** The machine, the money and the arithmetic are sound. The rule has two holes that let a bad version in, and the trial wouldn't notice either of them.

# Independent review of the exam's trial (23 December 2026)

By a fresh session that didn't build the exam. It read the plan and the code, tried to break the reader, and
replayed small tables. $0. Tuning seeds only: 1,316,666 to 1,316,700.

| Question | Answer |
| --- | --- |
| Can a bad version get through? | **Yes, in two ways** (findings 1 and 2). Both are small fixes in `read.py` and `job.py` |
| Can a good one be refused? | Hardly ever by chance. But the trial doesn't show that the exam can ever say yes (finding 3) |
| Does the trial show that neither happens? | Not yet (findings 3 to 5) |

**Before the launch:** findings 1 to 5, the owner's yes to the trade-offs (7), and 8. **Before the exam decides about a
version:** 6, and two full-size strangers (7). The fixes to the plan add 6 to 9 minutes of machine time, about $0.20.
The cap of $4 still holds.

## Findings, the worst first

### 1. A version that loses to strangers can be adopted

The no-loss limit of -0.75 is read on the **average** of all strong files (`tools/exam/read.py`, `judge`, line 251).
Two of the three are the version's own relatives. A big win from them hides a loss to the stranger. The strangers'
own figure only blocks question 1 (lines 232 to 240). A version that wins question 2 doesn't need question 1.

I gave made-up versions with a known truth to the exam's own reader, 2,000 times each, at the trial's sizes
(`review/break_reader.py`):

| Made-up version | Should be | Adopted |
| --- | --- | --- |
| +33 among its own kind, **-6.4 among strangers**, +1 at the weak tables | refused | **99%** |
| +3 among its own kind, **-4 among strangers**, +1 at the weak tables | refused | **98%** |

This isn't only on paper. **The trial's own bad version wins question 2.** I seated the thinking step at the three weak
tables, on a small file (1,500 sessions a kind, seed 1,316,667):

| Table | Thinking step minus its plain file |
| --- | --- |
| `formula` | +9.67 ± 1.16 |
| `amateur` | +7.18 ± 1.45 |
| `learned` | +8.99 ± 1.46 |
| All three | **+8.61 ± 0.79** (z 10.9) |
| Five copies of its file | +28.00 ± 1.39 |

So only one thing would stop it today: the attackers can't read a thinking agent, so it stays at "not yet". A plain file
with the same fault can be read, and would get "adopt". The trial doesn't show this, because its `thinker` row sits no
weak tables.

The audit's appendix says "above -0.75 among strong files", and the code follows that. But the report that the owner
approved (`REPORT.md`, the table of three questions) puts the 0.75 on the row of the **strangers**.

**Fix:** one more condition in `judge`: the same limit (-0.75, a searcher -3) for the strangers alone, against today's
best and the fixed file. Add a test with the first row above.

- With it, both versions above are adopted 0% of the time.
- It costs the trial's good files nothing if the old readings are right. With the old readings' own errors, `m2048`
  fails a table limit 11% of the time instead of 10%, and `r4` stays at 5%.
- It has one price. A version that is better at the weak tables and exactly equal among strangers is adopted about
  85% of the time instead of 98%, because one stranger gives a rough figure. With two strangers it is 98% again.

### 2. Two words typed by hand can loosen the rule

Each version's row says what kind it is and whether BR6 runs. Nobody checks either (`job.py`, `check_config`).

| What the row says | Made-up version | Adopted |
| --- | --- | --- |
| `br6` holds a sentence instead of `true` | A plain file that BR6 beats by 250 more | **98%** |
| `kind` is `searcher`, but it is a plain file | -2 among strong files, +6 at the weak tables | **100%** |

The version's page then doesn't mention BR6 at all. `l4096` in this trial is a real case: its row says why BR6 isn't
asked, and its page is silent about it.

**Fix:** `check_config` works out the kind from the agent's name (`blueprint:` is a plain file). It takes a sentence for
`br6` only if the file's tree really differs from R+'s. The page always prints a BR6 line, also when it wasn't asked.

### 3. An exam that never says yes would pass this trial

The pass rule asks good files to "fail nothing". "Not settled" isn't a failure, and neither is "no clear win". So an
exam that finds no winner, ever, passes. `r-plus` can't show it: it is compared with itself, and the reader writes down
0 without looking at the hands (`minus`, `attack`).

The trial also never shows three of the refusals: the limit at a single weak kind, fcpa6, and wide-T.

**Fix, in the plan's pass rule, before the run.** No new hands are needed for the first two:

- **`r4` must get "adopt".** It is known to be better: +1.93 ± 0.39 and +1.55 ± 0.39 at the old tables. By the plan's
  own program that happens 100% of the time if the old readings are right, and 93% with their errors. "Fails nothing"
  alone stands at 94%, so this asks almost nothing more.
- **`likeliest` must also fail fcpa6.** The old reading is +30.3 ± 1.3 and the limit is 10. This shows an attacker
  refusing something.
- **R+ under a second name, really played, must read exactly 0.** That shows that the same cards and the same players
  are dealt to every version. A few hundred sessions are enough. It held in my small replays.

**The second look can only help the trial pass.** If `m2048` or `r4` fails the same limit twice, the plan says "the exam
was right" and the trial passes. But a steady fault in the exam also fails twice. **Fix:** a second failure goes to the
owner with the figures. It doesn't pass by itself. The second look also needs its own cap in writing, and the same
strong files: `make_config version` leaves out `l4096`.

### 4. The `thinker` row is too small to say much

- It plays 400 sessions a test. Its error against the stranger is 1.9. So any reading under about +3.8 counts as
  "caught". A thinker that truly wins 2 from strangers would be "caught" about 8 times in 10.
- A real version is read with an error of 0.24 there. The row doesn't test the exam at the size it will be used at.
- It sits no weak tables. See finding 1. The audit also found that a stronger form of this idea loses 112 to 143 at
  average players. On my small file this one wins at all three kinds. Which of the two holds on R+ isn't known.

**Fix:** 3,000 sessions a test, against R+, the stranger and the three weak kinds. The error against the stranger becomes
0.7. I measured 0.001 to 0.0015 core-seconds a hand on a small file. That makes about 3 minutes on 64 cores, or
about 6 if R+ is half as fast. With finding 1's fix, the row must then be refused by the strangers' limit.

### 5. BR6 is only shown a hole of 250, and the next candidate won't sit it

- **Middle-sized holes.** The project has met one: the average of snapshots (`experiments.md`, 2 December). BR6 won about
  +43 from it, against +4 from the full average. fcpa6 saw only 5, and the arena and the tables saw nothing. So BR6 is
  the only guard. The trial runs it at 600M iterations instead of 7,000M and shows only that it finds 250.
- **A short BR6 sees less than half of such a hole.** I cut off the rare moves of a small file (every move under 10%) and
  ran BR6 on it and on the plain file, at two lengths (seed 1,316,666):

  | BR6's training | Plain file | Cut file | The hole |
  | --- | --- | --- | --- |
  | 3M iterations | -38.3 ± 1.1 | -30.6 ± 1.2 | **+7.7 ± 1.6** |
  | 30M iterations | +6.0 ± 1.1 | +25.7 ± 1.3 | **+19.7 ± 1.7** |

  The trial's BR6 trains a twelfth as long as the old readings on R+. So a file with a hole of 10 could read under 5
  and pass. That is a guess for the full files. The plan's table of trade-offs says that small holes are missed, but not
  how large a hole can be missed.
- **A new tree.** BR6 can't be compared when the game changes, and the next project is a better tree. Such a version
  is judged without BR6, and nothing replaces it. The plan doesn't say so.

**Fix:** one more bad row: R+ with its rare moves cut off (`blueprint post-process --how threshold:T`), which must be refused
by BR6. T = 0.1 is a fair start: it gave the +19.7 above. It needs one more BR6 run, about 3 minutes. If the exam doesn't
refuse that file, BR6 trains longer before the exam is used. And one line in the plan: what stands in for BR6 when the
tree changes.

### 6. Approved parts are missing, and the plan doesn't say so

| Approved | Where | In the exam? |
| --- | --- | --- |
| Both seatings: one new among five old, and one old among five new | Appendix, section 5; `MANAGER.md` | Only the first |
| The seven old tables, played and reported for two more cycles | Appendix, section 5, rule 6 | No |
| Beat B0's score at every kind of weak player before claiming to beat weak players | Report, "Three honest warnings" | No |
| Two strangers within 2 of R+ in strength | Appendix, step 2.3 | One weak one. The plan says so |

**Fix:** build them, or list each one under "What the trial does not test" with the owner's yes.

### 7. The trade-offs have no price

Safeguard 1 asks for a cost in bb/100 for each trade-off. An unknown cost counts as over the line and goes to the
owner. The plan's table has none. The largest is the weak stranger: until two full-size ones exist, a win against
strangers means a win against a file with 10 card groups, trained for 4 minutes.

**Fix:** write the costs, or "unknown", and get the owner's yes. Add one line: **no version is adopted before two full-size
strangers are in.** The trial itself can run without them.

Also worth telling the owner now: by this rule the council can never be adopted. An agent that the attackers can't
read stays at "not yet" (`engine/crates/exam/README.md`, line 83). The appendix planned another attacker for that case.

### 8. Launch steps

- **`trial.json` must be written again after the fixes**, because findings 1 and 2 change `read.py` and `job.py`. Step 1 stops the
  launch if somebody forgets. (While I read, the branch took in today's `main` with a new `trial.json`. I checked
  the new one too: `sources match`.)
- **Names on the screen.** Steps 4, 5, 7 and 8 print the project, the bucket or the service account. A dry run with made-up names
  showed the bucket 199 times. Nothing reaches the repo by itself, but a session could copy it. Route L's launch page
  has the rule for this and this page doesn't. **Fix:** copy that rule in: never write those names in a reply, a file
  or the repo.

### 9. Small things

- `big-pot` has no healthy twin. The same small search with the fault repaired should not be refused. Without it, the
  row can't tell the fault from "any search on this small file". It would add about as long as the row takes now, so
  a free container is the better place.
- The stranger is trained for 240 seconds by the clock, so every exam makes another one. Keep the first one's file and
  use it again, or two exams can't be compared.
- An average hides a loss to one strong file too: -4 against copies of R+ and +4 against the two others is adopted.
  The page marks it "behind". That is enough, if somebody looks.

## Checked, and right

- **The rest of the rule** is the approved one: two tests at 2.5 on different seeds, strangers at 2, the limits of -2 and -3,
  the attackers at 10 and 20 against R+, BR6 at 5. Made-up versions with a loss at one weak kind, or with fcpa6 at +14,
  were refused every time. A version that is +1 everywhere was adopted every time.
- **The errors are honest.** 30 seeds (1,316,671 to 1,316,700), 100 sessions each:

| Table | Spread of the 30 readings | Printed error | Ratio |
| --- | --- | --- | --- |
| Strong | 4.39 | 4.35 | 1.01 |
| `formula` | 5.03 | 4.31 | 1.17 |
| `amateur` | 5.42 | 5.07 | 1.07 |
| `learned` | 3.82 | 4.91 | 0.78 |

  With 30 seeds a ratio is good to about ±0.13. Together they give 1.02. A copy of the same file under another name read
  exactly 0 at every table. I found no link between tables or between neighbouring seeds, and the code deals each
  its own cards.
- **The early stops** keep their promise of about 2.5% false passes. A version exactly at the limit passed 2.52% with
  smooth made-up deals. With real deals drawn again it was 1.96 ± 0.28% and 2.72 ± 0.33% (fcpa6), and 2.43 ± 0.28% and
  2.20 ± 0.27% (wide-T).
- **The chances** in the plan come out again: 0.99 and 0.69.
- **Time and cost.** The steps add up to 56 minutes and follow from measured speeds. 119M hands a test is right. The job's
  way of counting a deal is the old run's, so the known reading can repeat.
- **Money.** I found no way to spend past the cap, to launch twice or to leave a machine running. A missing file is refused
  before the first hand. A Spot stop goes on from the bucket. A stuck step is killed, and after 4 tries the machine
  deletes itself.
- **Tests:** all of `tools/exam` pass, also on the branch as it is now. The engine type-checks for the rented machine's
  processor. I didn't run it there.

## Not checked

- Anything on R+, R4 or L4096 themselves. All my hands are on files with 10 card groups.
- Whether the real `thinker` wins at the weak tables on R+.
- The speed of the full files on the rented machine.
- The small hands were played with the engine as it was before today's merge with `main` (#325, faster training).

`review/` has the programs: `break_reader.py` (findings 1, 2 and 9), `replay.py` (the errors) and `stops.py` (the early stops).
