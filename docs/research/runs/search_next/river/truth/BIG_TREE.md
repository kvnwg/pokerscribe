# Is search on the river worth anything on our best bot's own file? The truth test with `big-tree` in the seat

The plan, written on 25 December 2026, 17:25 UTC, before any figure with this file and before its practice. $0 here. The counted hands ride along as the last two steps of the council's rented job `council_2`. **It adopts nothing.** The question is the manager's.

**In one sentence:** when our bot reaches the river against one other player, how much more would it win if it worked the hand out anew, and how much of that is out of reach because it can only guess the other's cards?

## Why now

`../../HANDOVER.md` calls this the first open question about search. It was written for R4. The base file has changed since then, so `big-tree` sits in the seat. What is known so far:

| File in the seat | What the truth is worth over the plain file, among strong strangers | At `learned` | Today's search in a match |
| --- | --- | --- | --- |
| Our small lab file | +6.0 ± 0.5 | +1.1 ± 0.3 | wins |
| The outside bot's file B | +1.3 ± 0.3 | +0.2 ± 0.2 | loses among strangers |
| R4 | not measured | not measured | +0.23 ± 0.22 among strangers, +0.28 ± 0.22 at weak tables: no clear win (`../../../exam/outside/RESULTS.md`) |
| **`big-tree`** | **this page** | **this page** | not measured |

## The test

The instrument is `../TRUTH.md`'s, unchanged: hands are played with the plain file in the seat, and each river of two players is worked out over all hands in three ways. `file`: the plain file. `guess`: today's search (`streets=river`, 20% blind guess). `truth`: the same search, but it is told the other's real chances of every hand.

- **`truth` minus `file`: the most any reading of the others could win.** It decides.
- `guess` minus `file`: what today's search wins.
- `truth` minus `guess`: what the wrong guess costs.

| Table: `big-tree` and five of | Table numbers of 30 hands | Rivers, about | Error to expect on `truth` minus `file` | Its part |
| --- | --- | --- | --- | --- |
| `learned` | 1,500 | 2,700 | 0.2 | **decides** |
| `formula` | 2,000 | 3,600 | 0.4 | **decides** |
| B, the outside bot's file | 2,000 | 4,300 | 0.3 | **decides** |
| `amateur` | 750 | 1,200 | 0.7 | explains |
| `big-tree` itself | 750 | 1,900 | 0.4 | explains |
| Our second stranger, `stranger-2048000000.bps` | 750 | 1,400 | 0.4 | explains |

The rivers and errors come from the swings of the old test's rows (`lines/`), not from anything played with this file.

## The rule, read once

Word for word from `RESULTS.md`, "Step 2", with this file in R4's place:

> If `truth` minus `file` isn't at least 2 errors above zero at `learned`, `formula` and among five of B, stop. Search on the river then isn't for R4 either.

So all three must be at least 2 errors above zero.

| Answer | What follows |
| --- | --- |
| **One of the three isn't** | **The search project is parked, with this fact.** No further reading of the others' hands is built for the river, and `HANDOVER.md` says so |
| **All three are, and today's search is above the plain file by 2 errors at each too** | A match may be proposed: `big-tree` with river search against the plain file, strong strangers and weak players, by its own plan |
| **All three are, but today's search isn't** | Only a better guess could win it. Three were tried and failed (`../better/RESULTS.md`). A fourth is worth building only if it uses what is known about *these* players, and it is tried with this instrument first, by the bar of `RESULTS.md`: a third of what the guess costs, won back by 2 errors |
| **One of the three isn't complete** | No answer, and the step may ride along with the next machine. One exception: if another of the three is whole and isn't 2 errors above zero, the answer is no already, because the rule asks for all three |

**Before the rule:** if more than 1 river in 100 can't be worked out at one of these three tables, nothing is concluded.

(The exception and the words "at one of these three tables" were added on 25 December, 17:50 UTC, also before any figure with this file. The reader is `big_tree_read.py`, its tests `tools/exam/tests/test_river_truth_big_tree.py`.)

## What it can't say

- Rivers of two players only, and only search on the river. The flop and turn stay open.
- `truth` knows the others' hands, not their habits.
- No match with this file stands beside it to check the instrument. With B it agreed with all five matches.
- Two errors at three tables is a mild bar for going on, and a fair one for stopping: at `formula` a true gain under 0.7 may be missed.

## On the machine

**Two steps, last in the order: about 6 minutes and $0.15.** `big_tree/play.py` plays, `big_tree_kit/` holds the patch for the job.

| Step | Tables | Expected | Doesn't start with less than | Is ended after |
| --- | --- | --- | --- | --- |
| `river-truth` | `learned`, `formula`, `amateur`, itself, the second stranger | 4 minutes | 5 minutes left | 8 minutes |
| `river-truth-b` | five of B | 2 minutes | 3 minutes left | 5 minutes |

- **They can't hold the council up.** They come last. A step that fails or has no time doesn't fail the job. The $4 cap doesn't move, and the council's own steps still fit under it if every one of them runs into its limit.
- **B isn't on that machine for the council's strong strangers:** those are our own second stranger. So step 2 asks for B. Its 28.3 GB come from the public site with pinned checksums, beside the other steps from the job's start on, so they cost no minutes of their own. The disk has to be 120 GB, not 80: under one cent. If the download breaks, only step 2 fails, and then there are four other tables and an answer only if it is no.
- `big-tree` lies there in its big form. That changes nothing: both forms give the same rows (below).

**Tried here, on the lab file of the same tree** (4 cores, practice seed 1,318,650, 100 table numbers of 30 hands a table; only times were looked at, no average):

| Five of | Core seconds a table number | Longest one | For the plan's numbers, core minutes |
| --- | --- | --- | --- |
| `learned` | 2.5 to 2.9 | 11 s | 72 |
| `formula` | 1.4 to 1.6 | 8 s | 53 |
| `amateur` | 1.8 to 1.9 | 8 s | 24 |
| Itself | 1.0 to 1.2 | 5 s | 15 |
| B (its small form) | 1.3 to 1.8 | 10 s | 60 |
| Another file (60 numbers) | 1.0 | | 13 |

- **It runs on a small-form file.** The small form and the big one gave the same rows to the last digit at all five kinds of table, 1,133 rivers. None failed, no move said nothing.
- **Memory: about 1.0 GB, and about 10 MB more for every thread.** So 64 threads need about 2 GB, plus the strategy files, which are only mapped. The 128 GB are far more than enough.
- **Time on 64 cores: about 4 minutes of play** if a core there is as fast as one here, plus up to 11 seconds at the end of each table while the last ones finish. Nobody has timed it on the full-size files. They are ten times as big, and reading them from the disk may make it slower: the limits leave room for twice the time.
- **Both steps were played in miniature by the rented job's own runner,** with 60 numbers a table: done, all six files whole. With a download that breaks, the first step was kept and the second failed alone. The whole job hasn't been tried with them: that is the dry run of `council_2`.

## Trade-offs

It trains and adopts nothing, so nothing here can make the bot worse. The choice that could cost an answer is the number of hands, above. If the machine has no time left, the steps aren't started and the council's job is whole without them.

## Seeds

New block "river-truth-big-tree", 1,318,641 to 1,318,650: every card and draw 1,318,641, practice 1,318,650, the rest held. The weak players themselves are the exam's tuning people of 1,316,700, because the exam's program makes people only from its own seeds. No held-out table, no sealed people, no judging seed.
