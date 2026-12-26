# What do the new sizes before the flop bring? A learner against `six` and `five` ($0)

**Written on 26 December 2026 at 07:03 UTC, before a learner or one of the two files existed. Changed at 07:38, before a learner existed:** the free rule is now `tiny-check` alone. The other one of the pair `small-bets` costs 3.03 ± 0.29 with ordinary people (`../adapting/README.md`, branch `claude/people-kind-1`), so no bot of ours will play with it. A lab look: it adopts nothing, launches nothing, and changes no rule of `DECIDE.md`. That page asks only whether `six` loses anything. This one asks what it wins.

**Like you're five.** Last night somebody who starts with nothing learned to beat our bot by betting sizes that it doesn't know. After the flop a free rule stops most of that. Before the flop he still wins. Our new book has the big raises in it. Does he still win as much?

## What is played

Fresh learners who may bet many sizes (the programs of `../adapting/`, branch `claude/people-kind-1`, as `../next_tree/learners/` used them), each with a million hands, against five of the same file. Then their play is frozen and judged over 300,000 hands, the same cards for all.

| | Against five of `six` | Against five of `five` |
| --- | --- | --- |
| With the free rule for tiny bets (`tiny-check`): as the proposal's file would play | 2 trainings | 2 trainings |
| As the files stand | 2 trainings | 2 trainings |

- **The files** are machine 1's of the quick test: 40 minutes, 60 card groups, trained on 26 December from 06:58 UTC on. The one difference between them is the first raise to 6.
- **The rows also say where he wins it:** in hands that are over before the flop, and on each street after it.

## How it is read

- **The figure:** what the learner wins from five of `five` less what he wins from five of `six`, with the free rule, both trainings together. The error is the larger of the cards' and the trainings'.
- **"The raise to 6 closes a part"** if he wins less from `six` by 2.5 errors, **"most of it"** if he wins less than half.
- **If he doesn't win less by 2.5 errors, the 6 has no reason to be in the tree,** and I say so beside `DECIDE.md`'s answer, because then it only costs places. The manager decides what follows.
- One training stands behind each file, and the luck of one is not in the error. So a difference under 30 bb/100 decides nothing here.

## What I expect, before any figure

- With `tiny-check` as it was first written he won 360 from `big-tree` and 207 from a lab file of `wide` (both unmended). `five` knows two more re-raises than today's tree: I expect 200 to 300. `six`: 120 to 220. He will move to sizes that `six` doesn't know, 3.5 to 5 blinds or a re-raise of 4 times and more.

## Limits

Lab files, and the council isn't at the table. A million hands: with ten million he wins more. A learner is a floor: a better one finds more.

## Seeds

From the block `shared-tree`: learners 1,319,089 and 1,319,090, the hands to judge 1,319,091, practice 1,319,120.
