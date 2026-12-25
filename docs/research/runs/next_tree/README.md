# The next tree: where it stands

**14:09 UTC, 25 December 2026. No result yet. Four machines run (M = 1 to 4, the helpers since 12:46).** The question, the sizes, the counts, the rule and the full-size estimate are in `PLAN.md`. This page gets the answer.

## HELPERS: ONE MORE COMMAND, NO NEW START

The floor needs more weak tables than planned: with 2,000 a kind, a form that is truly level would fail it by bad luck in about 4 of 10 cases (estimated). **On each helper once, while it runs** (here for machine 2):

```
git pull --no-edit origin claude/next-tree-1 && nohup bash docs/research/runs/next_tree/again.sh 2 >> ~/next-tree.txt 2>&1 &
```

It waits for the end of the running script, then plays 8,000 more tables a kind, about 20 minutes (estimated). Nothing is trained again.

## READY FOR HELPERS

The trees are final. **What was tried, 12:16 to 12:38 UTC:** the whole script in miniature (40 seconds a training) on my machine.

| Part | Tried? |
| --- | --- |
| The build, as the script does it | Yes |
| All five trainings, both files of each | Yes |
| All tables but B's, both groups of arms | Yes |
| fcpa6 and wide-T, against today's tree, `wide` and `two` | Yes (wide-T against `two` was cut short) |
| The reading of one machine's figures | Yes |
| B's two tables | Yes, at 12:56 UTC with `lean`: 48,000 hands, no illegal move |
| **`wide` and `between` for the full 40 minutes** | Not yet. Memory is the risk: today's tree took 9.5 GB in earlier pairs, for these two I expect 10 to 12 of 15 |

I think starting now is right: a stop would come out on my machine first, at about 14:00, and the script goes on where it stopped. The commands are in `PLAN.md`, "What each machine does".

## My machine's times (estimated)

| What | UTC |
| --- | --- |
| Both strangers trained (from 12:39) | 13:12 |
| Today's tree and `wide` trained | 14:36 |
| **`wide` played, the first figures** | **15:10** |
| `between` trained, `two` played | 16:10 |
| Attackers, finished | 16:55 |

**That is about 40 minutes later than asked** for the first pair. Two reasons: the strangers had to be trained again (`PLAN.md`), and the trial came first. The helpers also build the programs, the card tables and B's file, so they finish about 17:15. With the extra weak tables the reading by the rule comes about 17:50, when all four are in.

## Full size says: go on (the rented job, 13:58 UTC)

The manager's figures for `big-tree` itself, 8,000,000 deals each: foreign sizes cost it +3.14 ± 0.12 among five of B. The limit for stopping was 0.3. Before the flop 2.24 ± 0.08 of it, on the flop 0.71 ± 0.03, later 0.12 ± 0.01. Where B bets only our sizes, ours wins 1.95 ± 0.11 and B 0.20 ± 0.08.

- **It is still an upper limit for our own cost** (`PLAN.md`, point 1), and how far below it we are is open again. In the lab a second way of measuring said nearly the same: +3.16 among five of B if B answers after every foreign size (`foreign` in `../outside_bot/WHERE.md`). **For `big-tree` that way says only +1.19 ± 0.23** (the manager, 14:10 UTC).
  So a player who knows the sizes gains 1.2 there, if it plays as B does. (At 14:00 UTC this page said that I doubt the 3.14 less than before. For `big-tree` that no longer holds.)
- **The same version loses at the weak tables:** -2.14 ± 0.16 at the three kinds, -4.9 ± 1.0 at the folk's. A gain among strong files can be paid for at the weak ones.
- **The rule had no floor for the weak kinds. Now it has the exam's** (14:09 UTC, before any figure): at every kind the gap less 2 errors is above -2. The rest stays as written. The results will show strong and weak tables beside each other in the first lines.

**1. How does `big-tree` read a foreign size, and is there a repair in the reading alone?**

- **Between two of our sizes** it draws one of the two, the nearer one more often. **Beyond our smallest or largest size** it always takes that end size. All in is never taken for a bet that isn't.
- **B's sizes before the flop lie beyond our ends:** an open to 2 is read as 2.5, a re-raise of 1.25 pots as our three times. There is no second size to mix with, so **no reading rule can repair the 2.24.** The file has no other answer stored.
- **On the flop there is a choice:** half the pot lies between our third and our three quarters. `nearest` in this test always takes the likelier one. It costs nothing, and at best it wins back part of the 0.71.
- **The one repair without training that is known to work** is `foreign`: B answers after a size we don't know. It needs B's file at the table.

**2. How much of the 2.24 is the re-raise, how much the small opens?** In the lab's cut the opens were 35% and all later raises 65%. If the shares hold at full size, that is about **0.8 for the opens and 1.45 for the later raises** (estimated). The re-raise and the third raise weren't separated.
This test will say more: `wide` knows the re-raise of 4.3 times but not the open to 2, `between` knows both.

## What the trial brought

- **Every table opened its files anew, more than a minute each time.** Now they are opened once for all tables. Same figures to the last digit, about 20 minutes less for every machine.
- **194 tests of the changed code pass**, none fail, 9 slow ones are for the nightly run. The complete suites of the five changed crates come when the machine is free, before anybody merges this.
