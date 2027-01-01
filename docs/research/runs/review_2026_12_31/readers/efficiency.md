> One of the five independent readers of the review of 31 December 2026 ([the report](../REPORT.md)). Left as the reader wrote it, but for notes about running programs on the reader's machine and for shorter paths. What the report takes from here was checked again; where the two differ, the report counts.

# How fast the project learns: full notes of the reviewer `efficiency`

31 December 2026. Read only, $0, no engine built, no sealed seed and no held-out table touched. Checkout: `the repository` at 026c798b7. Paths below are relative to `docs/research/runs/` unless they start with `/`.

Words: **demonstrated** = I checked it against rows or code and say how. **Hypothesis** = fits the evidence, not checked. **Speculation** = my judgement. "Lab" = the small practice file, "real file" = the 750 MB one. "±" = one standard error, bb/100. "Core h" = hours of one virtual core of a free container; 17 machines x 4 x 24 h = 1,632 a day.

My files: `transfer.csv` (question 2, 110 rows, every figure with path:line), `prog/` (all programs and their printed results). The unpacked rows are deleted; `prog/unpack.sh` brings them back into `rows/`.

## 0. The findings in one table

| | Finding | Status | What it is worth |
| --- | --- | --- | --- |
| 1 | A council change measured in whole evenings at weak tables on the lab file foretells the real file (12 of 13 signs, share left 1.19 ± 0.06). At strong tables cheap tests don't: 5 of 12 (lab), 2 of 8 (one decision at a time) | demonstrated | One of two stages can go: a lab evening costs as much as a real one |
| 2 | In the last two exams nearly every question was settled at a quarter of the hands (two limits of told at a half). Read in four looks, told would have needed 308 of 482 core h less, 99 of them by what today's rule already allows | demonstrated by replay | 20% (today's rule) to 64% (with the owner's yes) of an exam like told |
| 3 | 57% of told's hours went into a veto that ended 9 to 13 errors above its limit, with a ruler hardly calmer than plain chips at two of the three kinds | demonstrated | 133 core h, no rule changed |
| 4 | Every form behind one chair asks the same play-outs again. Shared answers and a bank of priced decisions would judge new thin rules in minutes | code: demonstrated; the bank: hypothesis | Half of the judge's time at once |
| 5 | Not a factorial: all forms behind one chair | demonstrated for two dials, else reckoned | 8 dials for the price of about 2 |
| 6 | Forecasts of the noise from a few practice sessions fail by 1.5 to 4 times, and nobody looks at the errors before the end | demonstrated | About 105 core h (three-in) decided nothing |
| 7 | Small savings: `--whole-from` 20 to 8 at strong tables (20%), files kept open (10 to 15%) | first: demonstrated for one pair; second: estimate | 20 to 70 core h an exam |

## 1. Where the core hours went

Sums of `seconds` in the rows (`prog/hours.py`, `prog/split_seconds.py`), **demonstrated**; loading isn't in them.

| Exam | Core h | Where | By work |
| --- | ---: | --- | --- |
| told, 31 Dec | **482** (plan 363, `exam/told/PLAN.md:233-245`) | five weak 275 (57%; plan 161), mixed 132, strong 45, attackers 25, rest 5 | pricing 248, thinking 209, rest 24 |
| braver, 30 Dec (two bots) | **281** (plan 267) | five weak 152 (54%), attackers 53, strong 41, other seating 26 | pricing 132, thinking 105, rest 44 |
| FOUR, 29 Dec | **420** | five weak 166, strong 127, other seating 85, attackers 40 | thinking 214, pricing 118, rest 88 |
| FIVE, 27 Dec | about 590 | `exam/thinker/RESULTS_FIVE.md:3` | rows not in this checkout |
| D, 26 Dec | 390 | `exam/thinker/RESULTS_D.md:3` | rows not in this checkout |
| pieces, planned | 393 | `exam/pieces/PLAN.md`, "How many hands": five weak 176, strong 80, chips beside 58 | |

- **Half of every exam goes to tables with five weak players**, where our leads are 10 to 40 errors large.
- **Loading** 65 to 97 s before every piece of ten minutes (`exam/told/PLAN.md:129`), "about a third" in the panel (`strong_map/panel/README.md:117`): 50 to 70 core h of a told-sized exam. One long-lived process a machine saves most of it (estimate).

**Bigger than they had to be** (demonstrated)
- told's veto at five weak tables: see 3.2 below.
- `council/rest/MORE_DICE_REAL.md`: 336 evenings, about 112 core h, of which 80 "weren't needed" (`:40`), about 27 core h.
- Every council dial played twice, first on the lab file and then on the real one: see 2.

**Too small to decide** (demonstrated)
- Three or more in, whole bot: 315,000 hands, about 105 core h, +0.30 ± 0.22, "BETWEEN" (`three_in/INSIDE.md:5`). The error was planned as 0.06 (`:115`). With 0.22 and a true +0.31 the chance of a yes was about 14%.
- The practices of 4 to 8 sessions: +79 ± 26 became +26, -2 ± 22 became +47.5 (`council/rest/PLANNING_BUILD.md:93,96` against `:11`). They say that a program runs, nothing else.

**Well sized or well stopped:** the 50-blind look, 20 core h, stopped an exam of 190 (`stack_sizes/exam_50/WHY.md`); braver's `learned`; the pieces plan doubles the noise of its practice.

## 2. Can cheap tests foretell expensive ones?

`transfer.csv`: 110 pairs. The headline counts one row an idea (the "counts_in_the_summary" column); the rest are its tables one by one. "Held": same sign and the dear test clear by 2 errors. "Turned": clear the other way.

| Kind of cheap test | Pairs | Held | Nothing left | Turned | Median left | Share left, weighted |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| 1. Council, weak tables, whole evenings: lab file to real file | 13 | 12 | 0 | 0 | 1.05 | **1.19 ± 0.06** (1.16 ± 0.06, chi2 8.6 for 10, without two pairs that weren't like for like) |
| 2. Council, mixed tables: lab to real | 2 | 2 | 0 | 0 | 1.03 | 1.06 ± 0.17 |
| 3. Council, weak tables: real file without thinking to the exam with it | 4 | 4 | 0 | 0 | 1.03 | **1.03 ± 0.04** (chi2 0.6 for 3) |
| 4. Strong tables, thinking or council: lab to real | 12 | 5 | 3 | 3 | 0.16 | 0.51 ± 0.07, but chi2 86 for 11: the size can't be foretold |
| 5. Strong tables: one decision at a time, or on paper, to whole evenings | 8 | 2 | 3 | 3 | 0.00 | 0.19 ± 0.07 (chi2 83 for 7) |
| 6. Files: lab training to the exam of the file alone | 7 | 6 | 0 | 1 | 1.12 | 1.16 ± 0.09 (chi2 45 for 6) |
| 7. Files: alone to the whole bot | 4 | 2 | 1 | 1 | 0.20 | 0.41 ± 0.08 (chi2 34 for 3) |
| 8. Some thousand hands on the real file to the exam | 3 | 3 | 0 | 0 | 1.06 | 1.04 ± 0.07 |

The missing one of each row was undecided both times. **Where the cheap test said yes by 2.5 errors, the dear one said yes too: 17 of 18 for the council at weak and mixed tables, 7 of 14 at strong tables, 6 of 9 for files.** Status: **demonstrated** (the figures stand in the pages; the program prints path:line for each).

**What separates the good ones from the bad ones**
- **The opponent, not the step.** I marked by hand, after seeing the figures, at which strong tables the same opponent sat in both tests: 7 of 9 signs held (median left 0.85). With another opponent in the dear test: 1 of 8, four turned (`soft`: +2.04 ± 0.94 at one stranger, -4.82 ± 0.76 at another, `two_gears/README.md:94`; `leaning=river` `:83`; two files at `small`, `strong_map/kit/RESULTS.md:11`). Pattern demonstrated, cause a hypothesis.
- **By weak kind the split doesn't carry over.** For the small council dials `amateur` keeps 0.40 ± 0.11 of its lab figure, `formula` 1.36 ± 0.21, `learned` 1.52 ± 0.29. Only the mean of the kinds may be forecast.
- **Prices of a strike** from the lab were 1.4 to 1.8 times too low, all three (`council/bold/rented/RESULTS.md:59-61`): never take a safety price from the lab.
- **A better forecast isn't better play:** +0.078 ± 0.002 bits, -2.0 ± 1.4 bb/100 (`council/answers/README.md:3`).
- **BR6's hole of `four-flopturn`:** lab 3.26 ± 0.31 less, full size 0.69 ± 0.61 more.

**Caveats.** The pairs aren't independent (five bold forms on the same cards; deals, margin and both share evenings). A "no" in the lab is hardly ever asked again on the real file, so I can't say how many good ideas the lab killed. The one case, `known=0.01`, was killed wrongly (lab -0.47 ± 0.37, real +0.88 ± 0.10; `strong_guess/README.md:45,74`).

**A lab evening of the council costs as much as a real one.** 360 and 184 ms a move on the lab file (`council/rest/MORE_DICE.md:13-14`), 405 and 205 on the real one (`MORE_DICE_REAL.md:15-16`): the play-outs cost the time, not the file. **Demonstrated.**

**The rules that follow**
1. A change that needs no training goes straight to the real file, or into the next exam's chair. The lab is for trainings and for building.
2. At strong tables only whole evenings against the exam's own three strangers count. A one-decision yes buys a place in such a test, never more.
3. A file is judged with the thinking on (already the manager's rule since 29 Dec, `exam/thinker/RESULTS_FOUR.md`; the table supports it).
4. Risk of rule 2: the same three strangers would steer the work and sit in the exam. A fourth one, trained once and seated only in exams, would show whether that has begun (speculation on its worth).

### A cheap alarm: is the gain alike at all three strangers?

`prog/strangers.py`. Test whether the gains at `small`, `second` and the outside bot are equal (chi2, 2 degrees of freedom).

| Alike | chi2 | Fate | Unlike | chi2 | Fate |
| --- | ---: | --- | --- | ---: | --- |
| thinking D | 5.2 | adopted | four-flopturn's file | 10.3 | gone with the thinking |
| thinking C | 2.4 | adopted | river search on R4 | 41.0 | not adopted |
| thinking D on `five` | 3.2 | adopted | limps | 31.2 | refused |
| big-tree | 1.8 | adopted | two files that agree | 43.4 | NO |
| five | 2.5 | adopted | step by the files' mean, turn | 19.8 | loses about 5 at `small` on the river |
| lean 0.5, river; turn | 4.1; 0.2 | open | | | |

Where gains are unlike, the honest error for a new strong stranger is 4 to 9 times the printed one (`river on R4`: 0.22 becomes 1.98; the alike ones: 1 to 3 times). The pattern is **demonstrated on about ten cases found afterwards; that it foretells is a hypothesis.** Cost of trying it: 0 core h. Write the chi2 beside the strong tables of the panel and of the pieces exam. Accept if gains under 6 last and gains over 6 don't, over the next five; drop it at the second miss.

## 3. Variance

### 3.1 What is in use, and good
Same cards for both bots; pricing by playing on; 24 last cards (4.98 to 0.37 blinds a hand); whole rivers (4.81 to 3.49, `exam/pieces/PLAN.md:112`); 100 deals a price (3.7 to 1.2, `:197`). Pricing noise itself is small: told's session spread 88 would be 84 without it.

### 3.2 told's ruler at five weak tables: at `formula` and `amateur` as loud as chips, at `learned` a third calmer (demonstrated, from the rows)

| | formula | amateur | learned |
| --- | ---: | ---: | ---: |
| Spread of one 300-hand session, priced, bb/100 | 88.0 | 78.9 | 59.1 |
| The same in plain chips | 89.8 | 90.6 | 90.0 |
| braver, all hands asked, bot A | 44.2 | 26.8 | 25.3 |
| Real file, priced evenings of nearly the same pair (MORE_DICE_REAL) | 21.0 | 22.4 | 10.6 |

Reason: `own-parts` 1326 there, so only the dealt hand was asked (`exam/told/PLAN.md:137`), and the two bots differ in many moves. Variance times seconds was 6 to 11 times worse than braver's. How much is the dealt hand alone can't be separated (way 0 is empty in every row). The team has already changed the ruler for the pieces exam. What no page says is that 57% of the hours went to this veto, which ended 13.5, 12.8 and 9.1 errors above its limit.

**A rule for sizes that changes no limit:** size a veto so that it still holds with 99% if the lead is half of the expected one. For told: errors 5.9 (`formula`) and 5.5 (`amateur`) instead of 3.40 and 3.05, 133 core h less, 28% of the exam. `learned` was sized right.

### 3.3 What is left, computed from rows

| Idea | Result | Verdict |
| --- | --- | --- |
| Look at more small pots at strong tables: `--whole-from` 20 to about 8 (`engine/crates/exam/examples/forks.rs:989-991`) | squares x seconds 0.77 to 0.81. Pots of 5 to 10 blinds hold 59 to 68% of the squares because each counts 2 to 4 times | **20% fewer core h at strong tables, one setting** (the pieces exam still has 20 there, `exam/pieces/settings.json:66-72`). Demonstrated on FOUR's thinking; for other pairs a hypothesis |
| The same at weak tables | 0.80 to 0.92 of today's | small; they already use 5 to 10 |
| Mixing the priced count with the same evenings' chips (weights from the other half of the sessions) | variance x0.72 to 0.85 at told's five weak, 0.91 to 1.04 elsewhere | only where the ruler is loud. Not with the new ruler |
| Better split of the hours between tables | x0.95 (told mixed), x0.99 (told five weak, FOUR), x0.89 (strangers), x0.72 to 0.77 (braver's five weak) | worth a second split after a quarter, see 6 |
| Stratifying by people or tables | session spread is what independent hands give (12.3 against 11.8, 17.6 against 17.7) | useless |
| The plain file's chips as a control variate | correlation 0.00 to 0.08 | useless |
| Importance sampling of the moments that matter | that is what `whole-from` does; the largest 1% of sessions hold 66 to 93% of the variance at strong tables | the only lever left there: price twice as many deals in the few largest pots. Hypothesis |

### 3.4 Is the priced count honest? (`prog/ruler_bias.py`, session by session, demonstrated)
Priced less chips: told five weak -4.4 ± 2.1, mixed +2.2 ± 1.6, strong -0.6 ± 0.4; braver A +4.4 ± 2.0, B +4.6 ± 1.9, strong -0.1 ± 0.3; FOUR +0.6 ± 0.6, +1.1 ± 0.8, -0.1 ± 0.7; C +0.1 ± 1.1, +0.8 ± 1.2, +0.2 ± 1.3. **No steady bias. But at the weak tables only ± 4 on a win of 30 is proven,** and the two large ones lean opposite ways (8.9 ± 2.9 apart). A win of 2 to 4 there shouldn't be believed from one ruler alone. The pieces plan plays chips beside its prices, which is right.

## 4. Repeated work, and the bank

**Asked again although it is known (demonstrated in the code).** `margin` acts only after all play-outs are done: `least = mean - margin * se` (`engine/crates/council/src/fixed.rs:907,931,944`). `agree`, `calls`, `bluffs`, `sizes`, `folds`, `keep`, the shares of the kinds and `hedge` are arithmetic on the same results. `rise, fits, shout, door, pays, credit, sure` only open or shut a decision. Yet the program that compares forms asks each form's own judge anew (`council/rest/more_planning/more_price.rs:375`). MORE_DICE_REAL paid 206 + 405 + 205 + 404 = 1,220 ms a move for four forms; two sets of play-outs, 611 ms, hold all four answers.

**What a bank must hold,** for each decision of the base bot, also where its door was shut up to the loosest door that will ever be asked:
1. who and where: table kind, seed, session, hand, decision, street, seat, pot, to call, players in, our cards;
2. the file's mix and the move drawn;
3. the notes on each opponent: log odds of the four kinds and of "one of us", surprise in bits, account, price, hands seen;
4. for each of the four kinds x every legal move x two independent sets of dice: mean and error of the gain over the file's move, by the one-move judge and by the planning judge;
5. the value against copies of ourselves;
6. the price of every candidate move, played on, with its error, in two independent halves;
7. the evening's chips.

**Size (estimate):** about 570 open decisions an evening (31.5 changed moves in 100 hands are 16 to 17 of 100 open decisions). 256 evenings (64 of each of four kinds) are 146,000 decisions. 2.5 candidates x 1.1 s a price = 111 core h, the judge 24: **about 135 core h once, or 68 for half**. MORE_DICE_REAL cost about 112 for two dials. After that any rule of the family is read in minutes, with an error of 0.5 to 0.7 in the mean of the four kinds.

**What it can't judge:** `deals`, `ahead`, `pull`, `hands`, `trust` (other play-outs or other models), thinking at strong tables, attackers, `gut`.

**Its bias:** (a) spots and notes are the base bot's: 2.0 to 2.4 bb/100 of a win of 12 were missed that way (`council/rest/THE_EXAMS_RULER.md:19-22`); (b) a council without a plan plays on; (c) whoever picks the best of many rules on it is flattered: choose on half of the evenings, judge on the other half, and let the exam on fresh evenings decide.

**Other things done again:** card groups `k200` about 20 minutes a machine, the outside bot's file about 50 (`exam/thinker/kit/kit.py:296`).

**Rows that can't be used again from here (demonstrated):** no file of D's or FIVE's exam is in this checkout (`git ls-files | grep -c 'rows-FIVE\|rows-D/'` gives 0), though `RESULTS_FIVE.md:57` names `kit/rows-FIVE/` and the re-reading command in `RESULTS_FOUR.md:54` needs it; `RESULTS_FOUR.md:49` says they are on a branch. Of C's exam the tables `small` and `second` are missing. Two best bots were crowned on rows that main can't show. Mend: merge them, minutes.

## 5. Several questions in one run

**A factorial is the wrong tool here.** Its strength is that every hand serves every dial. In our ruler every dial brings its own noise (it is measured on the decisions it changes), so a chair with eight dials turned at once is as loud as the eight together. From MORE_DICE_REAL's printed errors: variance of both dials over the sum of the two = 0.80, 0.87, 1.01, 0.85.

| Eight dials, each as loud as `margin=0.7`; error of one dial's effect | 32 rounds | 64 | 128 |
| --- | ---: | ---: | ---: |
| One at a time | 2.03 | 1.44 | 1.01 |
| 2^(8-4) factorial | 2.70 | 1.91 | 1.35 |
| **All forms behind one chair, the base bot leading** | **0.72** | **0.51** | **0.36** |

(One round = one evening of each of four weak kinds. `prog/design.py`; reckoned with normal theory from printed errors.)

**Interplay is real, so a few crosses are worth having:** the whole was 0.81, 0.80 and 0.81 of the sum of its parts (deals and margin 14.9 to 12.1; the fifth plan and planning 43.0 to 34.6, `council/rest/PLANNING_BUILD.md:70-72`; told and planning 17 to 13.7, `exam/told/PLAN.md:362` against `RESULTS.md:41`). Forecast 0.8 of the sum at weak tables. For a file plus thinking there is no such rule: `five` added in full, `four-flopturn` nothing.

**The design:** 16 forms behind one chair, the judge shared: `margin` 1, 0.7, 0.5, 0.35; `door`, `fits`, `rise` each with one other value; and the 2^3 crosses of the three best thin dials. 64 rounds, about 85 core h, error 0.51.

| True gain | +1 | +2 | +3 |
| --- | ---: | ---: | ---: |
| Seen with 2.5 errors | 30% | 93% | 100% |
| Seen with 3.0 errors (sixteen forms are asked) | 15% | 83% | 100% |
| 32 rounds, 43 core h, 2.5 errors | 13% | 61% | 95% |

For the thinking the same holds: each further arm that leans costs about a tenth of a run (`strong_map/panel/README.md:114`), so `lean`, `blind`, `known` and `stop` belong behind one chair too.

## 6. Early stopping

`tools/sequential.py` is allowed for the win questions of gates since 3 December, if the plan says so before the first hand (`CLAUDE.md`, rule 1 in `docs/research/README.md`). **No exam program uses it** (grep: only its own test, its own studies, and the bars of `shared_tree/finer_five.py`). told, braver and pieces say "One look" (`exam/told/PLAN.md:71`, `exam/braver/PLAN.md:36`, `exam/pieces/PLAN.md:78`).

**Replay from the raw rows,** sessions in the order of their numbers, looks at 25, 50, 75 and 100%, bars 5.35, 3.70, 2.96, 2.53 for a win, 4.33, 2.96, 2.36, 2.01 for a limit at 2.5% (`prog/looks.py`, printed in `prog/looks_told.txt`, `prog/looks_braver.txt`). The last look repeats the pages' figures. **Demonstrated.**

| Exam | Question | z at a quarter | Ends at | Saved, core h |
| --- | --- | --- | --- | ---: |
| told | win, mixed tables, both tests | 7.5; 6.3 | look 1 | **99 of 132, by today's rule** |
| told | limit at `formula`, `amateur`, `learned` | 6.8; 7.2; 4.1 | 1, 1, 2 | 187 of 275 |
| told | limit at the strangers | 3.0 | 2 | 22 of 45 |
| braver | A and B: win and limits at the weak tables | 10.5 to 15.7; 5.0 to 13.9 | 1 | 114 of 152 |
| braver | limit at the strangers | 5.8; 6.9 | 1 | 22 of 30 |
| C | win among strong files (only two of four tables have rows here) | 1.3; 3.6 | 3, 2 | 2.6 of 6.6 |
| C | win at the weak tables | 1.6; -0.6 | never | 0 of 25 |

Others from their final z (share of the largest size needed on average: z 3.5: 0.84, 5: 0.66, 7: 0.52, 8: 0.48, 10: 0.41; no lead with the futility stop: 0.73): FIVE strong 6.2 and 3.5, so about 0.6 and 0.84; D 11.1 and 7.8, so about 0.36 and 0.49. FOUR had no lead anywhere (z between -1.2 and +1.1): the futility stop would probably have ended it at half or three quarters (hypothesis; half of its rows are missing here).

**Do the bars stay honest on our loud rows?** I took the lead out of every table's sessions and drew them again 10,000 to 100,000 times (`prog/bars_hold.py`, `bars_hold.txt`). False passes of one look and of four looks: told's win 0.36 and 0.35%, 0.60 and 0.59%; braver's 0.43 and 0.43% and so on; the limits 2.40 and 2.33%, 2.42 and 2.33%, 2.59 and 2.50%. **In all eighteen tests four looks let through at most 0.1 point more than one look, mostly less. Demonstrated.**

**Why the limits may be read this way too.** The rule of 3 December reads "no-loss conditions" once, because then such a check passed *by not failing* (`sequential/README.md:104`). The exam's limits since 23 December are another thing: they have to be *shown*, error included, so they have a false-pass rate and proper bars. It is still the owner's rule, so it needs the owner's yes. Not for the attackers: their rare huge hands made an early look too friendly before (`exam/thinker/REVIEW.md:501,597`), and BR6 stays as it is.

**For an exam like tonight's** (`exam/pieces/PLAN.md`, `prog/tonight.py`; its plan said at 19:50 UTC that no counted hand was played; only its owners can change it, and only before the first one): if the pieces win what they won before, the win at weak tables needs 0.29 of its hands, the limits at `formula` and `learned` 0.25, at `amateur` 0.59: about 105 of 176 core h less. If the lead is only +4, the chance to pass stays 0.94 and 0.77 of the hands are needed.

**What it costs in practice:** all tables have to be played a quarter at a time, and machines go on while the look is read. The rule for stopping is a program's, nobody sees a figure.

**Noise forecasts fail (demonstrated).** Planned and found error: three-in 0.06 and 0.22 (`three_in/INSIDE.md:115`); council's guess 0.045 and 0.08 (`council_guess/README.md:64`); told's five weak tables 6.5, 7.2, 9.0 blinds a hand planned (`exam/told/PLAN.md:371`), 15.2, 13.7, 10.2 found; mixed 6.5 planned, 2.5 to 5.2 found. Reason: a few sessions hold most of the variance, so a practice of a few sessions usually underrates it. **Mend, costs nothing:** after a quarter a program that prints only errors and seconds, never a mean, splits the remaining hours anew. The errors don't tell who is ahead, so no rule is touched. MORE_DICE_REAL and `council/rest/CARE.md:38` already work like that.

## 7. The three open questions that teach most per core hour

Gain x chance / core h. **Costs from pages, chances and sizes are my judgement: speculation.**

| Question (`waiting.json`) | Chance x gain | Core h | bb/100 for 100 core h |
| --- | --- | ---: | ---: |
| Lean on the file that the player resembles (`strong_map/WHOM.md`; its paper test is running) | 0.3 x 3 at strong tables | about 35 | 2.6 |
| The council's thin dials, all behind one chair with a shared judge (answers `raising-care` and `brave-behind-the-lock` beside it) | 0.5 x 2 at weak tables | 43 to 85 | 1.2 to 2.3 |
| `lean=0.5` in whole evenings at the three real strangers (panel arms f and k, or the strong part of the pieces exam) | 0.6 x 1 at strong tables | 80 | 0.75, but four other ideas hang on it |

- The third comes first in time: strong-map, lean-by-whom, library-of-strong-files and strong-guess all rest on one-decision gains, and only 2 of 8 such gains lasted. `lean` passes the alarm of section 2 (+1.06, +1.33, +1.04).
- For lean-by-whom: the running test is one river decision at a time. By the table its yes should buy whole evenings, nothing more.
- Runner-up: `rest-on-the-flop-only`, about 1.0 for 100 core h.
- Poor value: `raising-care` alone as planned, 105 core h for a form that its own page doubts, about 0.2; three-in again, 98 to 420 core h for +0.3; the small-bets mend, 1.4 to 9 million hands.

## 8. Checked and found sound

- told's and braver's printed figures: recomputed from the raw rows, all the same to the last digit (told mixed +15.60 ± 1.14 and +11.81 ± 1.15; five weak +44.06 ± 3.40, +36.94 ± 3.05, +18.87 ± 2.29; strangers +0.03 ± 0.10; braver A +31.68, B +21.73).
- "The same bot under a second name reads 0": true in every row I saw.
- `tools/sequential.py`: its bars recomputed, as documented.
- "Fewer questions" keeps the mean; only its noise forecast failed.
- The priced count against chips over four exams: no steady bias (3.4).
- The habit of writing the rule before the hands, reading by errors alone, stopping an exam by a 20 core h look, many arms behind one chair in the panel: good, and worth making the default.
- The manager's rule of 29 December (no full-size training on a plain file's lead alone): the table supports it.

## 9. Experiments, cheapest first

| | Core h | Accept | Reject |
| --- | ---: | --- | --- |
| Merge the rows of D, FIVE and C's two strangers into main | 0 | the commands of `RESULTS_FOUR.md:54` run | |
| Equality alarm printed beside the next five strong readings | 0 | under 6 lasts, over 6 doesn't | two misses |
| Looks and a blind error count in the next exam's plan | 0 (saves) | false passes on its practice rows, lead removed, at most those of one look | more than 0.2 point above |
| `--whole-from` 20 against 8 on practice cards, D's thinking against the council at one stranger | 4 | squares x seconds at least 10% lower | less |
| 16 forms behind one chair with a shared judge, 32 then 64 rounds | 43 to 85 | `margin=0.7` repeats +7.6 ± 0.6 within 2.5 errors, and a new form chosen on odd evenings wins by 2.5 errors on even ones | either fails |
| The bank | 68 to 135 | the bank's own forecast of MORE_DICE_REAL's `margin=0.7` within 2.5 errors of +7.6 | outside |
