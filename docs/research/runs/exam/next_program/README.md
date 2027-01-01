# The next exam's program: the same answers for fewer hours

## Like you're five

Our exam plays every table to the last hand, even when the answer has been clear for hours. The new program looks four times along the way. It doesn't tell anybody a number. It says one word for each question: settled yes, settled no, or go on. When a table has nothing left to
answer, it stops. The danger is that somebody who looks four times gets lucky four times, so the first looks ask for much more than the last. And before we use it, it has to read three old exams again and say exactly what they said.

**Status, 1 January 2027: built, tested and proven on old rows. It says what three old exams said, word for word (section 3), and looking four times lets through no more lucky bots than looking once (section 4). The last two exams would have taken 417 instead of 645 core hours.** It is for the exam after tonight's ([`../pieces/`](https://github.com/kvnwg/pokerscribe/tree/claude/shared-tree-lines-4/docs/research/runs/exam/pieces)), which it doesn't touch. $0, no game is played. **No line, limit or bar
of the exam's rules is changed.** Where the idea comes from: the review of 31 December, `runs/review_2026_12_31/readers/efficiency.md`, sections 3 and 6.

## 1. What is built

Everything stands in new files and is off unless a plan names it. No program of an old exam is touched.

| Piece | Where | What it does |
| --- | --- | --- |
| **The bars** | `tools/exam/bars.py` | The bars of `tools/sequential.py` for looks at any times, without numpy, because the free machines don't have it. A test holds the two together |
| **The looks** | `tools/exam/looks.py` | Who plays what in which round, the four looks, what can stop, the last reading |
| **The sizes** | `tools/exam/sizing.py` | Hands and core hours for each table, from its noise and an expected lead; the look at the noise after the first round |
| **The proof** | `replay.py` here, printed in `results/` | Old exams through the new program |
| **An example** | `example.json` here | Tonight's plan as a design of this program (section 5). Its rows weren't opened |
| **The tests** | `tools/exam/tests/test_looks.py` | 43 of them. 17 faults put into a copy of the programs on purpose were all noticed |

### The looks

- **Rounds.** Every counted table is cut into four rounds. No look is held before every table that is still needed has finished the round, so each look has every kind and every table alike. Whoever has nothing to do may go on already with what is needed whatever the look says; the program names it.
- **The win questions are looked at after each round.** Each test has looks of its own, so the repeat on fresh cards stays. The bars are 5.35, 3.70, 2.96 and 2.53 errors at equal looks. The error is the one of the hands so far. The largest size is 1.02 times the size that one look would need.
- **A look prints one of three words** for each question and test, and which tables can stop. No mean, no error, no number of errors. The program has no switch that prints more before the end.
- **The limits are read once,** at the end of the hands that the plan gives them. So are the attackers, BR6 and every exam's look at itself.
- **A condition of a win that isn't "2.5 errors"** (tonight's: the three strangers alone, 2 errors in each test) is read once too, at the end of hands of its own. The owner's rule of 3 December names the 2.5-error conditions only, and I don't stretch it.
- **Not on a handful:** a look that rests on fewer than 20 sessions (beyond one a table) isn't held. The later bars move with it, by the same rule.
- **Two options that a plan may name** before its first hand: the futility stop (settled no at look 2 or 3 if the bot is behind, the owner's rule 1), and "one win is enough" (once one question is settled yes, the others stop asking for hands).

### How early wins and limits that are read once fit together

A win that is settled early frees only the hands that nobody else needs. The limits keep theirs. **So the early looks alone save little: 96 of 452 core hours in told, nothing in braver.** Most of what this program saves comes from giving each limit the hands it needs and not more.

### `limits-in-looks`, built and locked

The limits could be read in four looks as well, with bars that let through what one look at 1.96 errors lets through (4.33, 2.96, 2.36, 2.01). **That is the owner's rule and he hasn't decided it.** So the option refuses to run unless a file with his yes is named, in these words and with a date:

`THE OWNER'S YES, [date]: the exam's limits may be read in four looks.`

A test makes sure that no plan in this repository names the option. Attackers are read once even then.

### The sizes

- **A limit** gets the hands with which it holds with 99% if the true lead is half of the expected one.
- **A win question** gets the hands with which it passes, all its tests and conditions together, with 90% if the true lead is half of the expected one.
- **Something without an expected lead** keeps the hands that the plan gives it.
- **Between tables** of one question the hands are split so that the hours buy the smallest error (noise over the root of the seconds).
- **If the hours don't reach for all of it:** one win is enough to pass, so the limits and the win question that costs least beside them come first. The other questions get what is left. If even the first group is too dear, its wanted errors are made larger by one factor until it fits. The page says so.
- `sizing.py sizes DESIGN` prints each table's hands and core hours, and the chance of a pass and the hours to be expected if the lead is all there, half, a quarter or not at all.

### The look at the noise, after the first round

It prints errors and seconds and never a mean. Then the sizes are worked out again by the same rule, within the hours that the plan fixed:

1. The noise of a kind of table is its measured one, one error up (a few sessions hold most of the noise, so a quarter usually underrates it), and never less than half of the plan's (rare huge pots may not have come yet).
2. No table gets less than it has already played. The attackers and whatever else the plan calls fixed don't change.
3. The looks then lie at other shares of the largest size than a quarter, a half and three quarters. The bars for these shares come from the same rule.

The split is made before the first look at a win, so nobody can have seen who is ahead. It is made once.

## 2. What the plan said about the proof, and what changed

The plan was pushed before anything was read (commit `d66bc755a`). Its three points: the same verdicts, three ways; no more luck than before, 100,000 draws, at most 0.1 point more false passes than one look; what it saves. **If one verdict turns, that is the headline, and I stop there.**

**Changed after the first replay of told and braver, and before the draws were read:**

| What | Why |
| --- | --- |
| A condition without a lead keeps its hands | In braver the look at the noise had taken hands away from "the strangers alone", which was then settled after one round. The word was the same, but on hands that the plan never meant |
| Short hours are taken from the dearest question first, not from all alike | On `example.json` the old way passed a bot with half of the expected lead 61 times in 100, tonight's plan and the new way do 98 times (made-up exams). In the three old exams no word depends on it |
| A limit asks for at least 12 sessions in the first round, not 24 | 24 cost 25 core hours more in the example (without its strong question) and bought nothing: 97 passes in 100 with either |

The draws were started once before these changes and stopped unread. Then all of told, braver and FOUR was read again with the program as it stands now.

## 3. The same verdicts: yes, all of them

Old rows only: [`../told/`](../told/), [`../braver/`](../braver/) (two bots) and the exam of the whole new bot ([`../thinker/RESULTS_FOUR.md`](../thinker/RESULTS_FOUR.md)). The sizes use only what each plan knew before its first hand: its noise, its seconds, its hours and its expected leads (`replay.py`, `KNEW`, says from which page). The
program's figures on all hands are the old readers' figures, to the last digit in told and braver and to the page's two decimals in FOUR.

**Every win question, every limit and every verdict came out as on the old page, in every row of this table.** Core hours are measured, out of the rows, for the tables that the program may resize; checks, attackers and tables that are only shown aren't in it.

| Exam | As it was played | The looks alone | With the new sizes | With the look at the noise too |
| --- | ---: | ---: | ---: | ---: |
| told | 452 | 356 | 154 | **326** (274 on the rows, 52 more that the rule asked for and the rows don't have: estimated) |
| braver, both bots in one run | 193 | 193 | 113 | **91** |
| ... with "one win is enough" | 193 | 193 | 105 | **83** |
| FOUR, the whole bot | 378 | 378; **188** with the futility stop | not resized | |

- **told** took more with the look at the noise than without. Its plan had put the noise of five `formula` at 6.5 blinds a hand, and it was 16; and the seconds were more than twice the plan's. The look sees both after a quarter and gives these limits the hands they really need. The 154 would have been a gamble.
- **When the wins were settled:** told's in both tests after round 1. Braver's weak tables after round 1 in both tests for both bots. FOUR's thinking by itself after round 1 among strong players, after rounds 2 and 3 at the weak tables.
- **FOUR had no lead anywhere.** With the futility stop both of its questions are settled no after half of the hands. Without it nothing stops early. Its lead is a sum with older rows, whose errors no new hand makes smaller, so the rule for the sizes doesn't fit it and only the looks were tried.

**The last two exams together: 417 instead of 645 core hours, a third less.** That is less than half, which was hoped for. The review's larger figure for told (308 of 482 core hours saved) needs the limits in looks, and by today's rules it counted 99.

## 4. No more luck than before: holds everywhere

The leads were taken out of every table, its sessions were drawn again at random 100,000 times, and the program read every draw, the look at the noise too. One look read the same draws at the plan's sizes. A question may pass at most 0.1 point more often than with one look. Measured, one
standard error after the ±:

| A question with nothing to find passes | One look | Four looks, new sizes | With the look at the noise too |
| --- | ---: | ---: | ---: |
| told, mixed tables, test 1 | 0.37% ± 0.02 | 0.32% | 0.32% |
| told, mixed tables, test 2 | 0.62% ± 0.03 | 0.55% | 0.60% |
| braver A, weak tables, tests 1 and 2 | 0.52%, 0.49% | 0.40%, 0.40% | 0.41%, 0.43% |
| braver A, strong tables, tests 1 and 2 | 0.46%, 0.06% | 0.45%, 0.05% | 0.45%, 0.05% |
| braver B, weak tables, tests 1 and 2 | 0.47%, 0.37% | 0.39%, 0.25% | 0.34%, 0.26% |
| braver B, strong tables, tests 1 and 2 | 0.20%, 0.49% | 0.20%, 0.49% | 0.20%, 0.49% |

**At most 0.003 points more than one look (within the noise), elsewhere less. 0.1 was allowed.** The strangers alone at 2 errors are read once either way, so nothing changes there (1.1% and 1.8%).

**The limits with their new sizes:** a bot that stands exactly on a limit's line should get through 2.5 times in 100 or less. Read once, it does 0 to 2.6 times.

### For the owner's decision on `limits-in-looks`, which stays locked

- **What it would save** (the same old rows, `replay.py locked`): told 126 core hours instead of 326, braver 61 instead of 91. **Together 187 of 645, instead of 417.** No word and no verdict turned there either.
- **What it would risk:** in the draws above, four looks at the limits let a bot that stands exactly on the line through 0 to 2.7 times in 100. In 82 of 84 pairs that is at most 0.1 point more than one reading. In the other two it is 0.11 and 0.38 points more (the larger one: braver B, all strong files, 2.48 instead of 2.10).

The whole tables: [`results/`](results/).

## 5. An example: what the program would have made of tonight's plan

`example.json` holds the noise, the seconds and the leads that tonight's plan wrote down before its first hand (`formula` +21, `learned` +11, `amateur` +4, +1 at each strong table). Only the tables that can be resized; mixed tables, attackers and checks stay as they are. All figures are estimates, out of made-up exams.

| | Core hours at most | On average, if the lead is there | Passes with the whole lead | With half of it | With a quarter |
| --- | ---: | ---: | ---: | ---: | ---: |
| Tonight's plan, one look | 268 | 268 | 100% | 98% | 35% |
| The new program, the same hours | 270 | 241 | 100% | 98% | 22% |
| The new program, 230 hours | 230 | 207 | 100% | 98% | 22% |
| The new program, 200 hours | 200 | 183 | 100% | 94% | 18% |

**One limit takes 106 of these hours: five of `amateur`.** The lead expected there is small (+4), the limit stands at -2 with the error included, and nobody may read it early. Tonight's plan had seen that rightly. No clever split gets round it. Only three things would: a calmer ruler at that table, a larger lead, or the limits in looks.

## 6. How the next exam uses it

1. The plan writes a design like `example.json`: kinds with noise and seconds, tables, win questions with leads, limits, the hours. `looks.py` explains every field at its top.
2. `python3.11 tools/exam/sizing.py sizes design.json sized.json`. The page of chances goes into the plan, `sized.json` into the commit that the hands are played from.
3. The kit writes one file of rows, `{table: [[bb/100, core seconds, hands] of session 0, of session 1, ...]}`, out of its own rows and without printing them.
4. `python3.11 tools/exam/looks.py look sized.json rows.json` says what round 1 plays and what is missing.
5. `python3.11 tools/exam/sizing.py noise sized.json rows.json split.json`, once, when round 1 is whole. `split.json` is committed before the first look.
6. `python3.11 tools/exam/looks.py look split.json rows.json` after each round: the words, the tables that can stop, and what the next round plays. The same rows always say the same, so any machine may run it.
7. `python3.11 tools/exam/looks.py last split.json rows.json`, once, when the look says that the exam is over. It refuses before.

What the kit still has to do itself: play the pieces of a round, send the rows without reading them, stop the tables that can stop, and hold its checks, attackers and BR6 as before. **It isn't joined to a kit yet,** because the next exam's kit doesn't exist.

## 7. Trade-offs

- **The largest size is 2% larger,** and the last bar is 2.53 and not 2.5 errors.
- **A lead read at an early stop looks larger than it is.** The last page says so and gives the corrected figure beside it (median-unbiased, as in `tools/sequential.py`).
- **Limits with just enough hands refuse a bot more often if it is much worse than expected.** At half of the lead each holds 99 times in 100. At a quarter of it the example passes 22 instead of 35 times in 100. A bot that is really over the line isn't let through more often, because the error still counts against it. This costs a good bot its place at worst, never the other way round.
- **It stands on the expected leads.** Whoever writes them too large gets too few hands. They belong into the plan with the page they come from.
- **The tables that only stand on the page** (one kind, one stranger) end with larger errors, because the hands stop when the question is settled.
- **Machines wait or play ahead at each round's end.** Hands that were played ahead stay on the page and change no word of an earlier look.

## Again

```text
python3.11 docs/research/runs/exam/next_program/replay.py                      # told and braver, a minute
git archive 0d6220fc7 docs/research/runs/exam/thinker/kit/rows-FIVE | tar -x -C SOMEWHERE       # branch claude/exam-thinker-1
python3.11 docs/research/runs/exam/next_program/replay.py four SOMEWHERE/docs/research/runs/exam/thinker/kit/rows-FIVE
python3 docs/research/runs/exam/next_program/replay.py luck told 100000        # needs numpy; also braver-A, braver-B. About 25 minutes of one core each
python3.11 docs/research/runs/exam/next_program/replay.py locked               # what the locked option would save
python3.11 tools/exam/sizing.py sizes docs/research/runs/exam/next_program/example.json
```
