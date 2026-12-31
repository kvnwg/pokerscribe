> One of the five independent readers of the review of 31 December 2026 ([the report](../REPORT.md)). Left as the reader wrote it, but for notes about running programs on the reader's machine and for shorter paths. What the report takes from here was checked again; where the two differ, the report counts.

# Evidence: can the performance claims be believed, and do they mean what they are taken to mean?

Outside review, reviewer `evidence`, 31 December 2026. Read in `the repository` at 026c798b7, nothing changed there, nothing played, no sealed row or sealed people file opened, no engine built. All figures bb/100, ± is one standard error. My programs lie beside this file; "recomputed" means from raw rows by them. Paths are relative to the repository unless they begin with `/tmp`; `council/` is short for `docs/research/runs/council/`, `exam/` for `docs/research/runs/exam/`.

## Short answer

The exams' arithmetic is right and their discipline is good: I reproduce the headline figures and errors to the last digit, repeats agree as they should, and I find no winner's curse on the same crowds. What is wrong is **what the figures are taken to mean**. "At weak tables" stands for three hand-picked makers of players. The council holds a relative of each of the three, the lab's own rule was to leave that relative out when a version is chosen, and since the evening of 29 December the forms were chosen and judged with it in. The steps of 30 and 31 December are worth about half as much, or less, at the project's own models of real people. The ± covers cards and evenings, not kinds of players; with kinds as a sample the "33.3 ± 1.7" is 33.3 ± 7.5.

## 1. The weak tables of the exam overstate the council's newer steps about twofold

### 1a. How much of each step arrives at models of real people (demonstrated, from pages and rows; conditions differ a little between the two columns)

`folk` = players made of single real people (HandHQ, July 2009). The exam's three kinds are `formula`, `amateur`, `learned`.

| Day | Step | The exam's three | Folk | Folk / exam | Source |
| --- | --- | ---: | ---: | ---: | --- |
| 25 Dec | file `big-tree` over R4 | +2.4 ± 0.1 | +7.6 ± 1.8 | 3.1 ± 0.8 | exam/after/RESULTS.md:30,38 |
| 25 Dec | the safer council on `big-tree` | +12.8 ± 0.5 | +17.6 ± 1.2 | 1.38 ± 0.11 | exam/after/RESULTS.md:27,39 |
| 29 Dec | the same council on `five` | +12.8 ± 0.5 | +17.4 ± 1.1 | 1.36 ± 0.10 | council/bold/rented/RESULTS.md |
| 29 Dec | `bold-fitted` over it | +10.2 ± 1.0 | +7.3 ± 1.7 | 0.72 ± 0.18 | the same |
| 30 Dec | **B over it, adopted** | **+21.7 ± 0.8** | **+10.1 ± 2.1** (sealed people) | **0.46 ± 0.10** | exam/braver/RESULTS.md:118, council/sealed/README.md:12 |
| 30 Dec | A over it | +31.7 ± 0.9 | +6.3 ± 2.2 (sealed people) | 0.20 ± 0.07 | exam/braver/RESULTS.md:53, council/sealed/README.md:13 |
| 30 Dec | told form over B, mixed tables, before the lock | +11.5 ± 0.9 | +10.0 ± 1.9 | 0.87 ± 0.18 | recomputed, `told_kinds.py` |
| 30 Dec | the same behind the lock that sits (`fits=10:0.2`) | +14.1 ± 2.0 | +8.5 ± 3.7 | 0.60 ± 0.28 | council/alone/told_cheat/upper/README.md:78 |
| 31 Dec | **the plan inside `next`, adopted** | **+31.6 ± 1.4** | **+14.3 ± 1.6** | **0.45 ± 0.05** | council/rest/MORE_DICE_REAL.md:18 |
| 31 Dec | `margin=0.7` | +7.6 ± 0.6 | -0.1 ± 0.7 | 0.0 ± 0.1 | the same, line 16 |
| 31 Dec | `deals=2&margin=0.7`, the council's piece of the next exam | +12.1 ± 1.1 | +2.9 ± 1.1 | 0.24 ± 0.09 | the same, line 17 |

- The exam ranks A over B by 9.95 ± 0.78; the sealed people rank B over A by 3.8 ± 2.1. So the exam's order of two finalists did not hold among people.
- The part that arrives falls from above one to about a quarter within a week. That is what adapting to an examination looks like. Some of it is honest: `folk` has less to give (next point).
- **The headroom is at the wrong place.** Somebody who knows the players and plans wins +636 ± 16 more than our file at the exam's three (`formula` +1220, `amateur` +457, `learned` +232), +81 ± 12 at the folk (council/rest/PLANNING.md:14,21). The page itself refuses these tables a vote "because they play like no real people we know" (line 8). council/rest/README.md:21: "Whoever takes it away [caution] wins the exam and loses among people."
- `next` as a whole has never sat at folk or at the blind kind `gut`, as far as I can find. The plan alone makes nearly all of the +33.3 at five weak ones (31.6 ± 1.4 by the other page), and the plan is worth 14.3 ± 1.6 at the folk. **Hypothesis:** `next` wins about 14 to 17 more than B at five folk, not 33.
- The two adoptions add up to +55 at the exam's weak tables (21.7 + 33.3) and to about +24 ± 3 at people (10.1 + 14.3; arithmetic over two tests).
- The told door itself **does** generalise: five kinds one by one 13.0, 10.3, 11.1, 10.0 (folk), 14.7 (`gut`).

### 1b. Why: the exam seats a relative of each weak kind inside the council (demonstrated)

| Exam's kind | Relative in the council |
| --- | --- |
| `formula` (engine/crates/exam/src/tables.rs, arena/src/simbots.rs) | G, invented players |
| `amateur` (engine/crates/exam/src/amateur.rs) | R, hand-written amateurs (engine/crates/council/src/amateur.rs) |
| `learned` (12 types a range, HandHQ July 2009) | T, types from the same month of the same data set, and D |

- **The project knows it and had a rule.** council/next_version/EXAM_KINDS.md:31: "The lab leaves out the kind of model that knows the players' maker. That is right when we choose a version, because no real player comes from one of our makers." Line 32: "The exam seats the council as it is, with all four kinds." Line 50: "A lead that lives only from the related kind of model would pass the exam and mean little for real people."
- **For the forms that were adopted the rule was given up on the evening of 29 December.** `council/bold/README.md` has the last look at them without the relative (17:53 UTC) and the first with it (20:21 UTC). Some lab pages of 30 December still leave it out (mixed tables, the notes: council/alone/strong.sh:34, council/same_floor/README.md:32); A, B, the plan and the dice were chosen with it in. The 54 forms of `council/alone/forms.txt` name no kinds, so all four sit (`Options::default`, engine/crates/council/src/agent.rs:97-100); the plan and the dice name `kinds=GTDR` everywhere (council/rest/more_dice_real/play.sh:81, rest/planning_faster/forks.sh:6, rest/daring/day.sh:4).
- **What the relative is worth, measured by the project:** for the average of the four kinds with an account +13 ± 3 (formula +1 ± 6, amateur +18 ± 6, learned +21 ± 5), with the usual caution +27 ± 4 (council/reading/DETAILS.md:167-172).
- **On the same cards:** "the average decides" less "all four must agree", both at price 0.06: +9.4 without the relative, +25.6 ± 2.9 with it (council/bold/README.md, the two looks of 29 December; the first mean is my sum of the page's rows, its error about 3). B and `next` are the first adopted forms in which the average decides (`agree=off`), so they are the first for which the relative counts this much.
- **The told door, from raw rows** (`twin_out.py`; lab file and another stranger without the relative, real file with it): exam's three +5.7 ± 1.4 against +11.5 ± 0.9, 5.8 ± 1.7 less; at folk and `gut`, where no relative was taken out, +13.3 ± 2.6 against +12.3 ± 1.5, level. By kind the loss has the pattern of the table above: formula -1.1 ± 3.3, amateur -10.0 ± 2.9, learned -6.2 ± 2.5.
- **Hypothesis that fits all of it:** about 13 of B's 21.7 come from relatives; the 9 that stay are what the sealed people paid (10.1 ± 2.1).
- A caveat for both sides: leaving the relative out is a diagnosis, not the fair exam. A real person may be partly known to T and D, which are made of real people. The fair judge is a crowd that nobody's model was made for.

### 1c. They even share a mistake (demonstrated in code)

`engine/crates/arena/src/simbots.rs:365` gives the exam's `formula` player a strong draw for three cards of a suit on the flop; the council's label has the same rule (`engine/crates/council/src/cards.rs:161-163`). council/draws/README.md:78: "at that table the wrong picture is right by accident". When the council's draws were mended (`draws=real`) its picture got truer at `amateur`, `learned` and folk and falser at `formula` (line 55), and the mend was refused by the three kinds' mean (+0.80 ± 0.69 where +3 was asked; folk +2.78 ± 1.74). In chips `formula` did not fall clearly (-0.37 ± 1.30), so the harm was not shown, only the coupling.

### 1d. How much like people the three kinds are (demonstrated from pages, one count of mine)

- Foretelling recorded hands, bits a move (docs/research/runs/audit_2026_12_23/APPENDIX.md:213-218): learned types 1.397, 300 invented players 1.527, our own file 1.597, the simulator's formula 1.625, hand-written amateurs 1.692. **The amateurs foretell real hands worse than our strong file does,** and it is `amateur` that holds a veto in every exam. That veto put V2 in the drawer, which won +10.0 ± 3.1 at folk and +31.1 ± 4.7 at `gut` and lost 4.4 ± 1.3 at `amateur` (docs/research/runs/fresh_eyes/README.md:35; a second look on small files gave +1.4 ± 3.4 at folk, MIXED.md:10, so what was lost by it is open).
- `learned`: 12 types, two or three hold most seats. In the open tuning file the shares are 40.6, 16.4, 15.6, 9.9 ...; the effective number is 4.3 (`learned_types.py`; judging and sealed files not opened).
- Surprise of the council's best model over its own expectation, bits a hand: formula 0.01, amateur 0.03, learned 0.04, folk 0.07, `gut` 0.21. The lock shuts the told door in 0, 3 and 2% of open hands at the exam's kinds, 15% at folk, 41% at `gut` (council/alone/told_cheat/upper/README.md:42-43). So the lock's price (99% of the gain kept at the exam's kinds, 57% at folk, line 78) is invisible to the exam. Its own rule asked for 70% at folk; the fallback decided (line 85).
- A caveat against my own case: `folk` comes from the same month of the same data set as the council's T and D (engine/crates/folk/README.md:35, engine/crates/council/data/README.md:17, engine/crates/exam/data/README.md:10). It is the best crowd there is, not an independent one. Its figures may flatter too.

## 2. What the ± covers (Question 2)

Recomputed from rows (commit 74f6a838 and the braver exam's), unit: the evening of 300 hands with new people. All equal to the pages.

| Headline | Page = mine | With kinds of weak players as a sample | 95% (t, 2 df) | One new kind, 95% |
| --- | ---: | ---: | --- | --- |
| told, five weak ones | 33.3 ± 1.7 | **33.3 ± 7.5** | 1 to 66 | -31 to 98 |
| told, mixed tables | 13.7 ± 0.8 | **13.7 ± 1.7** | 6 to 21 | -1 to 29 |
| braver B, five weak ones | 21.7 ± 0.8 | **21.7 ± 8.1** | -13 to 57 | -48 to 92 |
| braver A | 31.7 ± 0.9 | 31.7 ± 12.5 | -22 to 86 | |

- Drawing whole evenings again (bootstrap) gives 1.68, 0.79 and 0.77. The best twentieth of the evenings carries 28 to 33% of the sum; 69 to 79% of the evenings are ahead. No few evenings make the result.
- Covered: cards, evenings, people drawn from three fixed generators. **Not covered:** kinds of players, strong files (at mixed tables they add nothing: spread 1.3, true part 0), the luck of training (docs/research/EVALUATION.md, section 11, rank 4: unmeasured at full size), arrivals, stacks (all 100 blinds: exam/told/PLAN.md:213), rake (none: engine/crates/exam/examples/forks.rs:273), players who learn (exam/after/RESULTS.md:78: "no test of ours has players who learn during a session. That is a gap").
- **More evenings can't help.** Of the true variance of "33.3" the evenings are 5% (`makers.py`). The same machine time over six makers instead of three gives ± 5.4 and a 95% half width of 14 instead of 32, if new makers spread like these three (assumption).

**Are the printed errors honest? Yes** (`honest.py`, `perm.py`). Over 220 tables with two tests on all exam pages, mean z² of test 1 less test 2 is 1.05 (weak 1.12, others 1.02). The newest two run high: told's 24 mixed cells sum z² 41.9 where shuffling gives 25.6, p 0.024, test 1 above test 2 by 3.8, p 0.023; braver B's weak three p 0.049. After looking at several, a mild sign and perhaps luck.

## 3. The tables stand still, a real one doesn't (demonstrated in code, size unmeasured)

- `next`'s told door is shut to everybody who was not there in the first hand of our session: engine/crates/council/src/agent.rs:482 and 490 ("Whoever comes later still has no credit"), 942, 1204, 1723; planning needs 30 hands with each player (`LATE`, 517-524).
- council/alone/told_cheat/upper/README.md:17: "The exam's tables never change within 300 hands, so there it costs nothing. At a real table, where players come and go, it does: the form is then B against everybody new. Not measured."
- FROZEN_NEXT.md's list of what the owner was told does not name it, nor do RESULTS.md, the waiting list or tonight's plan (searched).
- My reckoning (speculation: a mean stay of 100 hands is assumed): an opponent is an original one in (1 - e^-3)/3 = 32% of a 300-hand evening. So a good part of +13.7 may go where seats change hands. The rule itself is sound (a cheat would take a new name); the claim lacks the condition.

## 4. The anchor was lost: B0 (demonstrated, recomputed)

- At 1,000 tables of open folk the best bot of 25 December won +41.8 ± 2.2, the old rule engine B0 +45.7 ± 2.2, difference -3.8 ± 2.3 (exam/after/RESULTS.md:7,19,25; `folk_b0.py` gives the same). At the exam's three kinds the same bot was +12.6 ± 1.7, +6.0 ± 2.1, +5.9 ± 2.0 ahead (exam/next/results/reading.txt:142-147, "ahead of B0 at every kind of weak player").
- The two answers lie 12.0 ± 2.6 apart, 4.7 errors: the exam's three kinds and the folk disagree about whether we beat our own floor.
- B0 sat beside `five` once more at the exam's kinds (27 Dec), then in no exam: not beside B, not beside `next`, never again at folk. `next` is probably ahead of B0 there by now (my guess from +10 and +14 above). Nobody has looked, and CLAUDE.md calls B0 "the floor".

## 5. A moving base hides a loss and counts winning it back (demonstrated, recomputed)

- B less the council before it, at mixed tables, real file, no thinking: exam's three kinds **-2.2 ± 0.5** (formula -1.7 ± 0.9, amateur -2.7 ± 1.1, learned -2.3 ± 0.8), folk -2.6 ± 1.2, `gut` +4.7 ± 2.2 (`told_kinds.py`). The braver exam had no mixed tables. The owner was told "about 1.5 less", with `gut` averaged in.
- The told exam then measured `next` against B: +13.7, of which about 2.2 are the loss won back. Against the bot of 27 December it is about 11.5 (arithmetic).
- Cure: one fixed bot beside every candidate (that of 27 December, or `five` alone) for good.

## 6. The ruler (Question 5)

`forks`, `engine/crates/exam/src/seated_prices.rs`, `apart:` and `more:`.

- **In theory unbiased** where the others don't remember: it prices each changed move by playing on from both branches, by the performance difference lemma. The weights in `priced()` are right.
- **Not exact:** lines rarer than 0.2% in whole rivers (0.02 ± 0.02 chips a river, tiny); moods of the folk aren't carried over into the priced branch; `more:` with different books behind one chair (a third too high once, exam/braver/PLAN.md:56); the new one for planning bots is of first order, with a third bot playing on: the page says about 2 too strict (exam/pieces/PLAN.md:90).
- **Against plain chips on the same evenings** (recomputed): braver A +4.4 ± 2.0 and B +4.6 ± 1.9 too high; told, five weak, -4.4 ± 2.1 too low (chips +37.7 ± 2.0 against 33.3); told mixed +2.2 ± 1.6 (chips +11.6 ± 1.6); strong tables level. B and told together chi² 10.5 on 2, p about 0.005, found after looking. No common direction, so I read it as noise of a few bb/100 beyond the printed error, not as a bias.
- **The guard is loose:** the alarm rings at 3 errors, an error is about 2, so a bias of 4 passes five times in six.
- exam/told/PLAN.md:139 promised chips beside the prices "for each weak kind on the results' page too". RESULTS.md's table of five weak ones has none. They are friendlier than the prices, so nothing is hidden, only missing.
- Verdict: sound for steps above about 10. A step of 2 to 5 at weak tables needs chips beside it.

## 7. Winner's curse and repeats (Question 4)

- Tried: 54 named forms in one night (council/alone/forms.txt), about 181 different council settings in the repository's text files, about 20 entries in exams, 17 passed. Chosen on `formula`, `amateur`, `learned` (tuning seeds), and for the gate on the very strong files that sit in the exam.
- **On the same crowds nothing shrinks:** B +21.8 ± 1.2 to +21.7 ± 0.8, A +31.4 ± 1.5 to +31.7 ± 0.9, plan lab 10.4 ± 2.4 to real 11.0 ± 2.1. With 0.8 errors and 54 correlated forms that is what one expects.
- **Small first looks do shrink:** `bold-fitted` +24.0 ± 5.7 to +14.8 ± 0.9; planning at mixed tables +10.4 ± 3.5 to +5.8 ± 2.6; V2 at folk +10.0 ± 3.1 to +1.4 ± 3.4; told form +10.9 ± 0.8 to +9.0 ± 1.2.
- **The real shrinkage lies between crowds** (section 1) **and between a file and the whole bot** (`four-flopturn` +1.25 ± 0.12 alone, -0.01 ± 0.19 with thinking; the project says so itself since 29 December).

## 8. Strong strangers and attackers (Questions 1 and 3)

- `second` is our own trainer with other card groups, `small` our own small file, `big-tree` our own kin; only `bot` is from an outside trainer, with its search off. Same sha256 in development and exam; the gate's `rise=0.02` was chosen in 1,904 sessions against `small` and `second`. No strong file is held out.
- "Level among strong files" is a statement about the gate: the two bots move differently in 1.9, 0.6 and 0.4 of 100 hands there (exam/told/RESULTS.md, strong table).
- Against five recorded professionals the council of 26 December was open in 7.5 ± 1.1% of hands (docs/research/runs/real_strong/README.md); not measured for `next`.
- An independent bot, written blind in two hours, exists (docs/research/runs/week_bot). The old council met it once (+0.49 ± 0.25 for the council among five of them, line 49). B and `next` never did. It is the natural held-out strong file.
- The attackers fcpa6 and wide-T play without a history, so the council never opens against them (exam/told/PLAN.md:221). "The attackers take less from it" comes from the river guess and `unless=lost`; it says nothing about the told door or the plan, which are the new risk.

## 9. Misleading as worded (Question 6)

| Where | Words | What is wrong | Say |
| --- | --- | --- | --- |
| CLAUDE.md, 31 Dec | "33.3 ± 1.7 more among five weak ones (three kinds alike)" | 44.1, 36.9, 18.9: not alike (formula less learned 25.2 ± 4.1). Relatives sit in the council. The plan is worth 14.3 ± 1.6 at people | "+33 at the exam's three invented kinds (19 to 44); the plan, nearly all of it, +14 at models of real people; the whole bot not played there" |
| CLAUDE.md, 31 Dec | "wins 13.7 ± 0.8 more ... at mixed tables" | Only where nobody sits down for 300 hands | add it |
| CLAUDE.md, 31 Dec | "the attackers take less from it" | they never meet the new parts | "... the council is shut against them" |
| CLAUDE.md, 30 Dec | "wins 21.7 ± 0.8 more at weak tables" | council/sealed/README.md:16 orders: "says about 10, not about 20". Also 2.2 ± 0.5 less at mixed tables | both |
| exam/told/FROZEN_NEXT.md:53 | wide-t wins "22.5 ± 3.1 less than from the fixed file" | RESULTS.md:87: less than from **today's best**; the fixed file is only the limit's base | correct it |
| FROZEN_NEXT.md:57 | "about 33 more per 100 hands at tables full of weak players (from about 63 to about 96)" | told to the owner without people's figure, arrivals or rake (7 to 11 from our bot of 25 December at such tables, docs/research/runs/week_bot/README.md:66-73) | |
| CLAUDE.md, 29 Dec | "clearly ahead of our copy of Pluribus ... +2.26 ± 0.24 face to face" | the copy thinks on `big-tree`, two files older; the books alone make +3.51 ± 0.06. With equal books ours was behind (-1.40 ± 0.57). Equal new books never played (pluribus_yardstick/again/RESULTS.md:9,20) | "ahead by less than its newer file is worth" |
| CLAUDE.md, 29 Dec | "Beside the real one the estimate is about level" | 2.40 ± 1.27 is a sum of four guesses with guessed errors (programs/estimate.py) | "a guess" |

README.md at the top makes no claim of strength.

**Books:** docs/research/exam_ledger.csv ends with the exam `councils` (14 entries). None of thinker C, D, FIVE, FOUR, braver, told is in it, though seeds.json:710 says "Each use is one line of the exam's ledger". So nobody can count the looks at the judging range from it. seeds.json gives the judging people 1,316,742 and 1,316,743 to two exams of 31 December (lines 1837 and 1917).

## 10. How to validate without buying anything (Question 7)

**Rules**

1. Two numbers in every headline: "at the exam's three" and "at people" (folk), and an error over kinds of players beside the one over evenings.
2. The rule of 25 December again: forms are **chosen** without the related kind. The exam plays the bot as it is, and beside it one line without the relative.
3. A crowd is for choosing or for judging, never both. After it has judged about three times it becomes a tuning crowd and a new one takes its place.
4. One fixed old bot and B0 sit beside every candidate at folk.
5. **The next exam (`exam/pieces/PLAN.md`) has no counted hand yet** (its status, 19:50 UTC). Its rule 1 lets a clear win at the three kinds alone adopt; the council's piece is +12.1 there (58% from `formula`) and +2.9 at folk. Give folk a place in rule 1 or 2 before the first hand, or play it beside before the owner is asked.

**Experiments** (cost anchors: council/rest/PLANNING_FASTER.md:28, `next` with thinking and ruler: 346 core seconds an evening at folk, 1,136 at `formula`, about 1,050 mixed)

| | What | Cost | Confirms or kills |
| --- | --- | --- | --- |
| E1 | `next` against B at five open folk (tables 0 to 399 of seed 1,317,844, where rows of B0, R4, `big-tree` and the outside bot lie), and in chips against B0 | 38 core hours, error about 3; with 400 evenings of `gut` 40 to 45 more, error about 5 | "+33 at weak tables" stands for people if the lead's lower 95% end is over 25; it falls if the upper end is under 25. My forecast 14 to 17. B0: ahead by 2 errors or the words "beats weak players" stay out |
| E2 | Arrivals: at mixed tables each opponent leaves with chance 1/100 a hand and a new person of the same kind takes the chair. Small change of the exam's table | 192 evenings, 15 to 55 core hours (without or with thinking), error about 1.6 | The mixed claim stands if the lead over B stays over 6.9 (half) by 2 errors; falls if the upper end is under it |
| E3 | `next` less B at the exam's three with the relative left out (`kinds=TDR`, `GTD`, `GR`), tuning people | 100 evenings a kind, about 50 to 60 core hours (1,136 core seconds an evening at `formula`, the others less), error about 4.5 by the exam's own spread | If the upper 95% end is under half of 33, most of the exam's weak answer hangs on relatives; if the lower end is over it, I am wrong about `next` |
| E4 | Five week bots as a held-out strong table, `next` against its own file | 167 evenings a test, about 8 core hours | Lower bound over -0.75, as for the three strangers |
| E5 | New makers: three weak crowds written by fresh sessions that see neither exam nor council; one of them changes its play in mid-evening, one table mixes kinds | an hour of a session each, then E1's cost | the mean over at least five makers with its own error |
| E6 | Stacks 50 and 200 and rake on the same rows: rake needs only a recount (exam/after used `rake.rs`) | hours, no new idea needed; 50 blinds is already begun (docs/research/runs/stack_sizes) | reported |

Already tried, so not proposed again: a kind's say by its record (council/say, failed in chips), a learned judge over the kinds (council/judge, does not carry over), mending the draws (council/draws).

## 11. What I checked and found sound

- Every headline figure and error of the told and braver exams, from raw rows, to the last digit. The evening is the right unit.
- Repeats: 220 tables, mean z² 1.05. No winner's curse on the same crowds.
- The told door, before the lock, is worth the same at all five kinds, folk and blind kind included.
- The plan wins at all five kinds, and chips agree with the prices in the lab (33.1 ± 2.5 and 34.1 ± 3.6).
- The ruler is unbiased in theory and shows no common direction against chips.
- Rules are written before the hands, one look, two readers, sealed people opened once and logged, wrong turns written down. Much of what I say above stands somewhere in the project's own pages. The fault is that it does not reach the headline.

## Programs

`load.py`, `told1.py`, `told2.py`, `braver1.py` (headlines, ruler against chips), `spread.py`, `boot.py`, `makers.py` (errors), `perm.py`, `honest.py` (repeats), `folk_b0.py`, `learned_types.py`, `told_kinds.py`, `twin_out.py`, `ratio.py`, `tiny.py`.
