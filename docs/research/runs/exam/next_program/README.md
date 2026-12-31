# The next exam's program: the same answers for fewer hours

## Like you're five

Our exam plays every table to the last hand, even when the answer has been clear for hours. The new program looks four times along the way. It doesn't tell anybody a number. It says one word for each question: settled yes, settled no, or go on. When a table has nothing left to
answer, it stops. The danger is that somebody who looks four times gets lucky four times, so the first looks ask for much more than the last. And before we use it, it has to read two old exams again and say exactly what they said.

**Status: PLAN, 31 December 2026. Nothing is read with it yet.** It is for the exam after tonight's ([`../pieces/`](https://github.com/kvnwg/pokerscribe/tree/claude/shared-tree-lines-4/docs/research/runs/exam/pieces)), which it doesn't touch. $0, no game is played. **No line, limit or bar of the exam's rules
is changed.** Where the idea comes from: the review of 31 December, `runs/review_2026_12_31/readers/efficiency.md`, sections 3 and 6.

## 1. What is built

Everything stands in new files and is off unless a plan names it. No program of an old exam is touched.

| Piece | Where | What it does |
| --- | --- | --- |
| **The bars** | `tools/exam/bars.py` | The bars of `tools/sequential.py` for looks at any times, without numpy, because the free machines don't have it. A test holds the two together |
| **The looks** | `tools/exam/looks.py` | Who plays what in which round, the four looks, what can stop, the last reading |
| **The sizes** | `tools/exam/sizing.py` | Hands and core hours for each table, from its noise and an expected lead; the look at the noise after the first round |
| **The proof** | `replay.py` here | Old exams through the new program |

### The looks

- **Rounds.** Every counted table is cut into four rounds, and no table starts a round before all have finished the one before, so each round has every kind and every table alike.
- **The win questions are looked at after each round.** Each test has looks of its own, so the repeat on fresh cards stays. The bars are 5.35, 3.70, 2.96 and 2.53 errors at equal looks. The error is the one of the hands so far. The largest size is 1.02 times the size that one look would need.
- **A look prints one of three words** for each question and test, and which tables can stop. No mean, no error, no number of errors. The program has no switch that prints more before the end.
- **The limits are read once,** at the end of the hands that the plan gives them. So are the attackers, BR6 and every exam's look at itself. A win that is settled early doesn't free a table whose limit still needs hands.
- **A condition of a win that isn't "2.5 errors"** (tonight's: the three strangers alone, 2 errors in each test) is read once too, at the end of hands of its own. The owner's rule of 3 December names the 2.5-error conditions only, and I don't stretch it.
- **The futility stop** (settled no at look 2 or 3 if the bot is behind) is the rule's own option. The plan says whether it takes it.

### `limits-in-looks`, built and locked

The limits could be read in four looks as well, with bars that let through what one look at 1.96 errors lets through (4.33, 2.96, 2.36, 2.01). **That is the owner's rule and he hasn't decided it.** So the option refuses to run unless a file with his yes is named, and a test makes sure that no plan in this repository
names it.

### The sizes

- **A limit** gets the hands with which it holds with 99% if the true lead is half of the expected one.
- **A win** gets the hands with which the question passes, both tests, with 90% if the true lead is half of the expected one. With four looks a large size is cheap: if the bot really has its lead, the table stops after a round or two.
- **Between tables** of one question the hands are split so that the hours buy the smallest error (noise over the root of the seconds).
- It prints the core hours of each table: at most, and to be expected if the lead is there, half there or not there.

### The look at the noise, after the first round

It prints errors and seconds and never a mean. Then the sizes are worked out again by the same rule, with the noise and the seconds measured in the first round:

1. The noise of a kind of table is its measured one, one error up (a few sessions hold most of the noise, so a quarter usually underrates it).
2. The sizes follow by the rule above. No table gets less than it has already played.
3. If that is more than the hours which the plan fixed for these tables, every wanted error is made larger by one and the same factor until it fits. If it is less, less is played.
4. The looks then lie at other shares of the largest size than a quarter, a half and three quarters. The bars for these shares come from the same rule.

The split is made before the first look at a win, so nobody can have seen who is ahead.

## 2. The proof, written before it runs

Old rows only: [`../told/`](../told/) and [`../braver/`](../braver/) (its two bots each by itself), and FOUR ([`../thinker/`](../thinker/)) if the disk allows.

1. **The same verdicts.** Every win question (test by test), every limit and the exam's verdict must come out as on the old page. Three ways, each building on the one before: the looks alone with the old sizes; with the new sizes; with the look at the noise. The sizes use only what each plan knew before its first hand: its
   noise, its seconds, its hours and its expected leads.
2. **No more luck than before.** The lead is taken out of every table, the sessions are drawn again at random at least 100,000 times, and the whole program runs on them, the look at the noise too. A win may pass at most 0.1 point more often than with one look.
3. **What it saves,** in core hours of the rows' own seconds.

**If one verdict turns, that is the headline, and I stop there.**

## 3. Trade-offs

- **The largest size is 2% larger,** and the last bar is 2.53 and not 2.5 errors.
- **A lead read at an early stop looks larger than it is.** The last page says so and gives the corrected figure beside it (`tools/sequential.py`, median-unbiased).
- **Smaller limits hold a little less often if a bot is really worse than expected.** By the rule above: 1 time in 100 at half of the lead. A bot that is really over the limit isn't let through more often, because the error still counts against it.
- **The tables that only stand on the page** (one kind, one stranger) end with larger errors, because the hands stop when the question is settled.
- **Machines wait or play ahead at each round's end.** Hands that were played ahead stay on the page and change no word of an earlier look.
