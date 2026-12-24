# Which tree should the next full-size file use? The answer: MWI ($0)

23 December 2026. Four free machines, one training of S, MW and MWI on each, everything played on the same deals.
The plan and the rule are in `PLAN.md`, written before the first training. All numbers are bb/100, ± one standard
error, one tree minus another. **Nothing is adopted: this picks what gets trained at full size, and the full-size
file must pass the new exam.**

| | MWI minus today's tree | MW minus today's tree | MWI minus MW |
| --- | --- | --- | --- |
| Strangers, average of both kinds | **+0.09 ± 0.12** | -0.42 ± 0.11 | **+0.50 ± 0.08** |
| Strangers that know limps (Mb) | +0.68 ± 0.17 | +0.07 ± 0.17 | +0.61 ± 0.11 |
| Strangers that read a limp as a raise (Sb) | -0.51 ± 0.11 | -0.90 ± 0.11 | +0.39 ± 0.11 |
| Ten weaker tables, average | **+3.66 ± 0.33** | +5.32 ± 0.34 | -1.65 ± 0.34 |
| fcpa6 wins more (below zero is better) | -0.42 ± 0.50 | +0.91 ± 0.55 | -1.33 ± 0.52 |
| wide-T wins more (below zero is better) | -13.4 ± 3.4 | -6.4 ± 3.8 | -7.0 ± 3.5 |

**The rule's steps.** Both qualify: each is ahead of today's tree at the weaker tables, neither can be more than 0.75
behind among strangers, neither is clearly behind at any table, and no attacker gains. Between two that qualify, strangers
decide first, and there MWI is ahead by 6 errors. It is also the smaller one (2.81 times today's tree, not 3.46).

## Weaker tables, one by one (MWI minus today's tree)

| Kind | Table: gain | Average |
| --- | --- | --- |
| Invented amateurs | real-average +3.8 ± 0.8, real-five +4.4 ± 1.0, recmix +4.9 ± 1.3, recs +5.0 ± 2.4 | +4.5 ± 1.0 |
| The simulator's bots | stations +12.0 ± 1.6, mixed +0.8 ± 1.0 | +6.4 ± 0.7 |
| **Learned from recorded hands** | types-small +2.9 ± 0.8, types-big +1.3 ± 0.7, doubles-small +0.5 ± 0.5, doubles-big +1.0 ± 0.7 | **+1.4 ± 0.4** |

The split by kind was made after the results were seen, so it is a description, not a test. It says that **the gain against
real people is probably nearer +1.4 than +3.7**: the largest gains come from bots that somebody made up.

## Does more training help the bigger tree?

| Among strangers, MWI minus today's tree | After 13 minutes | After 40 minutes |
| --- | --- | --- |
| Average of both kinds | -0.45 ± 0.15 | +0.09 ± 0.12 |

Yes: with the same time on the clock, MWI got about 70% of the iterations and three times as many situations to fill
(33 million against 11 million visited), and it still caught up. By the plan it will probably gain more at full size.
How much, nobody knows: at full size both trees are trained much further than here.

## What to remember

- **Against strong players this is a draw, not a gain.** MWI wins from strangers that know limps and loses to those that don't.
- The worry in the plan, that a limping tree wins only because others misread a limp, turned out the other way round.
- Matches among relatives read +0.40 ± 0.10 for MWI and +1.13 ± 0.10 for MW. They would have picked MW. They never decide.
- The lab has 10 card groups and 40 minutes on 4 cores. Whether the order holds with 200 groups is step 4.3's question.
- Search's tables grow with the tree too. Whether search can stand on this file must be shown before its training is paid for.

## Checks

Every step on all four machines finished, no match had an illegal move, and each machine's summary equals a fresh reading of its raw
files. One machine's program stopped at a two-hour limit in the middle of two steps; both were started afresh, on their planned seeds.

## Files

`results/machine1.json` to `machine4.json`: each machine's differences. `results/raw.tar.xz`: every raw file (sha256
`2004db23e1f907f44107f6b3d26c080840923288fcea09e2f653bc49aa7e6d28`). The table above comes from:

```
python3 -I docs/research/runs/tree_choice/read.py pool docs/research/runs/tree_choice/results/machine*.json
```
