# Is search on the river worth anything on our best bot's own file? The truth test with `big-tree` in the seat

The plan, written on 25 December 2026, 17:25 UTC, before any figure with this file and before its practice. $0 here. The counted hands ride along as the last step of the council's rented job `council_2`. **It adopts nothing.** The question is the manager's.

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
| **A table isn't complete, or a figure can't be read** | No answer. The step may ride along with the next machine |

**Before the rule:** if more than 1 river in 100 can't be worked out, nothing is concluded.

## What it can't say

- Rivers of two players only, and only search on the river. The flop and turn stay open.
- `truth` knows the others' hands, not their habits.
- No match with this file stands beside it to check the instrument. With B it agreed with all five matches.
- Two errors at three tables is a mild bar for going on, and a fair one for stopping: at `formula` a true gain under 0.7 may be missed.

## Trade-offs

It trains and adopts nothing, so nothing here can make the bot worse. The choice that could cost an answer is the number of hands, above. If the machine has no time left, the step isn't started and the council's job is whole without it.

## Seeds

New block "river-truth-big-tree", 1,318,641 to 1,318,650: every card and draw 1,318,641, practice 1,318,650, the rest held. The weak players themselves are the exam's tuning people of 1,316,700, because the exam's program makes people only from its own seeds. No held-out table, no sealed people, no judging seed.
