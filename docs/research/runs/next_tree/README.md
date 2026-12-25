# The next tree: where it stands

**16:31 UTC, 25 December 2026. No result yet: the rule is read once, when all four machines are in (about 18:10).** The question, the sizes, the counts, the rule and the full-size estimate are in `PLAN.md`. This page gets the answer.

## The first pair, only a look

**It decides nothing and changes nothing in the rule.** One pair of trainings of four, each form against today's tree, bb/100. The error is the luck of the cards only. How far two trainings of the same tree lie apart isn't in it. Machine 1 is finished, its lines are in `lines/1/`.

| Minus today's tree after 40 minutes | Strong tables | Weak tables | fcpa6 wins more | wide-T wins more |
| --- | --- | --- | --- | --- |
| **`wide`, 40 minutes** | **-0.16 ± 0.22** | **-0.21 ± 0.29** | +1.3 ± 1.9 | -23 ± 12 |
| **`two`, 20 + 20 minutes** | **-0.92 ± 0.17** | **-2.04 ± 0.27** | +0.6 ± 1.5 | -60 ± 11 |
| `two`, 40 + 40 minutes | +0.14 ± 0.12 | -0.77 ± 0.51 | -0.6 ± 0.8 | -33 ± 9 |
| `between` alone, 40 minutes | +0.02 ± 0.25 | -1.92 ± 0.69 | | |
| `nearest`, only another reading | -0.00 ± 0.04 | +0.04 ± 0.15 | | |
| Today's tree, 20 minutes | -0.97 ± 0.14 | -0.98 ± 0.46 | | |
| `wide`, 20 minutes | -1.29 ± 0.23 | -1.43 ± 0.67 | | |

| | Outside bot | `third` | `lean` | Folk | Formula | Amateur | Learned |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `wide`, 40 | -0.07 ± 0.33 | +0.17 ± 0.32 | -0.57 ± 0.32 | 0.0 ± 0.7 | -0.1 ± 0.5 | -2.3 ± 0.6 | +1.6 ± 0.6 |
| `two`, 20 + 20 | -0.40 ± 0.29 | -1.05 ± 0.30 | -1.31 ± 0.22 | -3.3 ± 0.6 | -2.3 ± 0.5 | -3.9 ± 0.5 | +1.4 ± 0.5 |
| `two`, 40 + 40 | **+1.11 ± 0.26** | -0.54 ± 0.25 | -0.15 ± 0.04 | +0.3 ± 1.1 | -2.5 ± 0.9 | -2.1 ± 0.9 | +1.2 ± 1.0 |
| `between` alone | **+1.13 ± 0.36** | -0.21 ± 0.35 | -0.86 ± 0.35 | -3.0 ± 1.6 | -2.5 ± 1.1 | -1.9 ± 1.3 | -0.3 ± 1.3 |
| `nearest` | -0.21 ± 0.10 | +0.21 ± 0.09 | 0.00 | +0.4 ± 0.3 | -0.6 ± 0.3 | +0.2 ± 0.3 | +0.1 ± 0.3 |

- **No form is ahead of today's tree over all strong tables in this pair.** For the rule it would have to be ahead by 2.5 errors.
- **The one gain is where we know the opponent's sizes:** `between` has the outside bot's open and re-raise, and it wins 1.1 more there. At `third`, whose sizes no form knows, it wins nothing.
- **`two` at 20 + 20 loses because both its files are half trained.** It is as far behind as today's tree after 20 minutes. At 40 + 40 it is level, but that costs twice the training. Today's tree gained 0.97 from the same step.
- **`wide` hardly catches up:** 0.33 ± 0.23 behind after 20 minutes, 0.16 ± 0.22 after 40. The two differ by less than their errors.
- **The attacker with many sizes (wide-T) wins less from every new form,** from `wide` 23 of about 335. The attacker with few sizes (fcpa6) sees no difference. So more sizes do make the file harder to attack, even where they don't win more.
- **`nearest` looks like nothing on average.** It takes at the outside bot what it gives at `third`.

## What the manager expects, written down before the reading (17:03 UTC)

From `../outside_bot/FOREIGN_AT_WEAK_TABLES.md` (branch `claude/where-b-leads-2`, soon on main). There the outside bot learns one kind of foreign raise at a time. Knowing **large opens** costs it 1.38 ± 0.09 at the exam's weak kinds (formula 2.41, learned 1.04, amateur 0.68). Knowing small opens or re-raises costs it nothing there.

- **`wide`** knows the re-raise and no second open, so it should not lose at the weak tables for this reason.
- **`two`** has `between` with the open to 3.5. It should lose something at the weak kinds, most at formula, and then this is the likely reason.
- **The open to 2 stays out of a full-size tree:** it pays against the outside bot only, and a second open is the dearest size on the list (+3.4 billion slots on top of the re-raise).

**How blind is this?** My first pair, with `two` 2.3 to 2.5 behind at formula, stood on this page before. So only pairs 2 to 4 can test the second point, and I read them for it on their own.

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
| **`wide` for the full 40 minutes** | Yes, on machine 1: 10.5 GB of memory of 15, today's tree 9.2 |
| `between` for the full 40 minutes | Yes, on machine 1: 9.5 GB after 23 minutes |

The commands are in `PLAN.md`, "What each machine does".

## My machine's times

| What | UTC |
| --- | --- |
| Both strangers trained | 13:10 |
| Today's tree and `wide` trained | 14:33 |
| **`wide` played, the first figures** | **14:51** |
| `between` trained, `two` played | 15:47 |
| Attackers and the extra weak tables, finished | 16:30 |

**The helpers (15:14 UTC): all three run without a failure.** The outside bot's file took them between 70 and 105 minutes, which sets their order.

| Machine | Trained so far | Finished, with the extra weak tables (estimated) |
| --- | --- | --- |
| 3 | Today's tree 14:40, `wide` since then | 17:25 |
| 2 | `wide` 15:00, today's tree since then | 17:45 |
| 4 | `wide` 15:14, today's tree since then | 18:00 |

So the reading by the rule comes about 18:10, not 17:50.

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
- **The complete test suites of the five changed crates pass** (arena, search, blueprint, folk, abstract_game): 713 passed, 0 failed, 34 slow ones are for the nightly run. **So do all other crates of the engine:** 662 passed, 0 failed, 17 slow ones left (17:18 UTC).
