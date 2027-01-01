# How much of `five`'s lead is bets that the others never learned to answer?

**Plan and rule, 1 January 2027, 20:06 UTC, before the first counted hand. $0, one container of four cores. It adopts nothing and changes no exam.**

**Like you're five:** our newest book knows bigger raises than the older ones. At the table it beats the older book. But is that because it plays better, or only because nobody else there has ever seen such a big raise? So we seat both books once among players who don't know these raises, and once among players who do.

## Why

[HELPS.md](HELPS.md) found that `five` wins about as much with its own big re-raises (0.7 to 2.2 bb/100, one decision at a time) as it was ahead of `big-tree` by in [the fourth exam](../../exam/fourth/RESULTS.md) (+1.56 ± 0.13). All four strong files of that exam have trees without these sizes, or sizes of their own. The opponents we want to beat can answer any size.

## What is played

`five` and `big-tree` in the same chair, both plain files as they sat in the fourth exam, among five of one file. Wherever they would move differently both moves are played on over the same deals, and the prices add up to the whole difference (`forks`, the ruler that measured the library; [`gap.sh`](gap.sh)). Nine tables, 2,000 sessions of 300 hands each:

| Table of five | Knows `five`'s big re-raises | |
| --- | --- | --- |
| `small`, `second`, `big-tree` | no | sat in the fourth exam: a check of this ruler too |
| `elder` | no | made like `near`, with the tree of `big-tree` |
| `near` | yes | made like `elder`, with the tree of `five`; about level with `five` in a rough check |
| `coarse` | yes | tree of `five`, 12 card groups |
| `careful`, `caller` | yes | tree of `five`, 5 and 7 bb/100 behind it, each with a habit |
| `quick` | one of them | a look |

**`elder` and `near` are the clean pair:** the same recipe, the same number of card groups, and only the tree is another one.

Seeds 1,323,261 to 1,323,269, one for each table in this order; 1,323,276 and 280 were practice.

## The rule

Read once, when all nine are there ([`gap_read.py`](gap_read.py)). bb/100 that `five` is ahead of `big-tree`; the four tables of a kind count alike; e is one standard error.

1. **`five` is ahead where the sizes are known too** if its lead there is over 2.5 errors. *No* if the lead with 2 errors added is under +0.5.
2. **A part of the lead hangs on the gap** if the lead at the four tables without is larger than at the four with by 2.5 errors. *No* if that difference with 2 errors added is under +0.5.
3. **Most of it does** if the lead where the sizes are known, 2 errors added, is under half of the other one. *No* if it is over half with 2 errors taken off.

By 200 practice sessions at `small` and at `near` (only the errors were looked at) 2,000 sessions give about 0.18 a table, 0.09 for four and 0.13 for the difference.

**What I expect:** +1.5 without, +0.8 with, so yes, yes, and the third not decided.

## What it can't say

- **Who is stronger.** All who know the sizes are relatives of `five`, made by the same trainer. A lead against relatives is never called strength.
- **The price of the gap alone.** Where others make big re-raises, `big-tree` has to answer bets that it never learned itself. That helps `five` at those four tables, is real, and hides a part of the gap. The true share is rather larger than the one found here.
- `five`'s tree has more than big re-raises: a second size for the first raise and other bets after the flop. What is measured is the whole difference of the trees, not one size.
- Plain files only: no council, no thinking.
