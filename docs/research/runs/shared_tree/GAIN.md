# What do the new sizes before the flop bring? A learner against `six` and `five` ($0)

**Written on 26 December 2026 at 07:03 UTC, before a learner or one of the two files existed. Changed at 07:38, before a learner existed:** the free rule is now `tiny-check` alone. The other one of the pair `small-bets` costs 3.03 ± 0.29 with ordinary people (`../adapting/README.md`, branch `claude/people-kind-1`), so no bot of ours will play with it. A lab look: it adopts nothing, launches nothing, and changes no rule of `DECIDE.md`. That page asks only whether `six` loses anything. This one asks what it wins.

**ANSWER (read once, 26 December 2026, 09:23 UTC): no gain shown. With the free rule for tiny bets the learner wins 126 ± 6 bb/100 from five of `five` and 94 ± 7 from five of `six`: 31.5 ± 13.5 less, 2.3 errors, and the rule asked for 2.5.** By the words below the 6 then "has no reason to be in the tree". The quick test had already taken it out (`DECIDE.md`).

| What the learner wins, bb/100, 300,000 hands | From five of `five` | From five of `six` | Difference |
| --- | --- | --- | --- |
| Training 1 | +132 ± 5 | +87 ± 3 | +45 ± 5 |
| Training 2 | +120 ± 5 | +102 ± 3 | +18 ± 5 |
| **Both** | **+126 ± 6** | **+94 ± 7** | **+31.5 ± 13.5** |
| Of it: hands that are over before the flop | +99 ± 2 | +106 ± 1 | **-6.6 ± 1.4** |
| Betting on the flop, turn and river, less what checking down loses | +27 | -11 | +38 |

- **Before the flop, where the 6 should have helped, it doesn't.** He wins as much there from `six`, even a little more. Whatever it brings comes after the flop.
- **He wins far less than I expected** (200 to 300 from `five`). The hole before the flop is about 100 bb/100 here, and it is what remains: with `tiny-check` only about 27 come from after the flop.
- **Not to be put beside the 207 from `wide` or the 360 from `big-tree`:** those learners met `tiny-check` as it was first written, and other files.

**As the files stand, without the free rule** (shown, the rule above doesn't read it):

| | From five of `five` | From five of `six` | Difference |
| --- | --- | --- | --- |
| Training 1 | +302 ± 4 | +224 ± 3 | +79 ± 4 |
| Training 2 | +294 ± 4 | +229 ± 3 | +66 ± 4 |
| **Both** | **+298 ± 4** | **+226 ± 3** | **+72 ± 7** |
| Of it: over before the flop | +113 ± 2 | +115 ± 1 | -2 ± 1 |

- **Here the 6 does close a part,** a quarter, and again none of it before the flop. I don't know why it helps after the flop. The free rule brings much more (298 to 126), so this is no argument for the 6.
- The rows: [`lines/gain/`](lines/gain/). Read with `gain.py`.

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
