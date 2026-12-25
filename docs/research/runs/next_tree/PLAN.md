# How should our next file learn the bet sizes that others use? The plan ($0)

Written on 25 December 2026, 11:44 UTC, before any file of this test was played. **Changed at 12:13 UTC, also before any tree of the test was trained:** after `WHERE.md`'s cut by place (11:57 and 12:06 UTC) both new trees know a second re-raise, and `wide` has no second open any more. The full-size estimate was added. The question and the two forms are the manager's. A lab test: nothing is adopted by it and no gate changes.

## Two things to read first

**1. The finding this builds on holds two costs, but the larger part of it looks sound.** `../outside_bot/WHERE.md` says that our misreading of foreign sizes costs 2.94 ± 0.24. **That figure holds our cost and B's own.**

- It compares two tables: five of B, and five of B that bet only our sizes. Our file gains 3.06 from the change, B in the same seat only 0.12, and the difference is called our misreading.
- But at the second table **B meets sizes that B doesn't know**, and so misreads too. That hides what it wins from five weakened players. So 2.94 = what our misreading costs us + what B's misreading costs B, and it is an upper limit for ours.
- **Where the doubt is, by the new cut:** not in the opens (0.73), because B knows all of ours. Little in the first re-raise: ours is about 0.75 of the pot, which B knows. More in the second (ours 0.57 of the pot, B knows 1; both re-raises together 1.37). And on the flop (0.65): B knows neither our third nor our three quarters of the pot.
- **So most of the 2.03 before the flop looks real, and it is the largest part.** (My first version of this page, 11:44 UTC, called the whole 2.94 "probably too large". That was too hard on it.) The "+0.04, the sizes bring B nothing among players who know them" has the same hole: those five don't know ours.
- **What settles it:** a file that knows both kinds of sizes, at the same tables. This test makes one (`wide`). Its gain among five of B is the direct answer.
- **For the rented job (`../outside_bot/where/step.json`, the same two tables):** its figure holds both costs too, so it is an upper limit for ours. **Under 0.3 is therefore a safe reason to stop. A large figure isn't yet a reason to buy.** Its new version `foreign` (B answers where a foreign size was bet) doesn't separate them either: it also brings B's better play there.

**2. The seeds of the exam's weak kinds, answered (12:15 UTC).** The registry is right: 1,316,601 to 1,316,700 is the tuning range and open, 1,316,701 and up are never played here. The bet sizes below were counted on 1,316,700 and the folk's 1,317,852.
**The files play other people, whom I haven't looked at:** the exam's three kinds of 1,316,659, and the folk's 1,317,844 from the 1,001st table on.

## Step 1: which sizes

Counted with `engine/crates/folk/examples/bet_sizes.rs`, read by `sizes.py`. The folk: 300,000 hands (people 1,317,852). The exam's kinds: 45,000 hands each. Sizes weighted by the pot: a quarter of the pots lie below the first number, half below the second, three quarters below the third.

| Place | Today's tree has | Folk | Learned | Amateur | Formula | B's own |
| --- | --- | --- | --- | --- | --- | --- |
| Opens, big blinds | 2.5 | 3.0, 3.0, 3.5 | 3.0, 3.0, 3.5 | 2.8, 3.5, 4.2 | 3.2, 3.5, 3.7 | 2, 2.5, 3.5, 6 |
| Re-raise, times the open | 3 | 2.4, 3.2, 4.0 | 3.0, 3.4, 4.0 | 3 | 3 | 3.1 and 4.4 (9 of 10 times 4.4) |
| Flop, two players, share of the pot | 0.33, 0.75, 1.5 | 0.50, 0.65, 0.85 | 0.50, 0.65, 0.80 | 0.45, 0.65, 0.80 | 0.55, 0.65, 0.80 | 0.5, 1 |
| Turn, two players | 0.5, 1, 1.5 | 0.40, 0.50, 0.75 | 0.50, 0.60, 0.75 | 0.45, 0.65, 0.80 | 0.55, 0.65, 0.80 | 0.5, 1 |
| River, two players | 0.5, 1, 1.5 | 0.35, 0.50, 0.75 | 0.40, 0.55, 0.80 | 0.40, 0.60, 0.80 | 0.55, 0.65, 0.80 | 0.5, 1 |
| Raises after the flop, two players | 0.75 | 0.30, 0.40, 0.65 | 0.30, 0.45, 0.70 | 0.45, 0.55, 0.55 | hardly any | 1 |
| Flop, three or more | 0.5 | 0.50, 0.55, 0.85 | 0.50, 0.65, 0.80 | 0.45, 0.60, 0.80 | 0.55, 0.65, 0.80 | 0.5, 1 |
| Turn, three or more | 0.66 | 0.35, 0.50, 0.70 | 0.50, 0.65, 0.75 | 0.45, 0.65, 0.80 | 0.55, 0.65, 0.80 | 0.5, 1 |

- **Everybody opens larger than we do.** Half of the opens are to 3 or 3.5, a tenth are over 4. We know 2.5 only, so everything up to 100 is answered like 2.5.
- **Re-raises:** a quarter of the folk's and the learned players' are 4 times the open or more. The amateurs and the formula players always take 3.
- **On the flop people bet half to 0.85 of the pot,** and of our three sizes only 0.75 is near.
- **People raise small.** Half of their raises after the flop add 0.4 of the pot or less. We know 0.75.
- **Today's tree knows 33% to 42% of what weaker players bet** (within 10%, weighted by the pot; all in counts as known).

**What each size costs** (`trees.txt`, `engine/crates/abstract_game/examples/menu_counts.rs`; billions of slots at 200 card groups, today's tree is 8.25):

| Added to today's tree | More slots | What it is worth | Taken? |
| --- | --- | --- | --- |
| Flop of two: half the pot and the pot | **+0.20** | 0.65 against B; most bets of people | Yes, nearly free |
| Raises after the flop in pots of two: 0.4 and 1 in place of 0.75 | +0.45 | Half of people's raises are near 0.4 | Yes |
| **A second re-raise before the flop, 4.3 times** | +2.5 with the two above | Most of 1.37 against B; a quarter of people's | **Yes** |
| A second open to 4 (small blind 5) | +2.5 alone, +3.4 on top of the re-raise | Nothing against B, who opens to 2. People open to 3 and 3.5 | No: today's 2.5 lies between B's and theirs, and it is the dearest size. Untested |
| A second 4-bet, 3 times | +2.4 on top | Rare | No |
| The pot on flops of three or more | +2.3 | Not cut out yet | No |
| A bet of 0.3 on the turn and river in pots of two | +2.4 | 0.10 against B | No |

## The files

| Name | Tree | Slots at 200 groups, billions | Card groups in the lab | Training |
| --- | --- | --- | --- | --- |
| `mwi` | Today's, `six-mwi` | 8.25 | 60 | 40 minutes, a file at 20 |
| **`wide`** (form 1) | All of today's bets but the raise of 0.75, and the three "yes" rows | 11.38 | **42, so that it takes the same memory** | the same |
| `between` | Opens to 2 and 3.5, re-raise 4.3 times, then 3 times; flop of two 0.5 and 1; turn and river 0.3, 0.75, 1.25; raises 0.4 and 1; three or more: 0.85 on the flop, 0.4 later | 11.42 | **42, as `wide`** | the same |
| **`two`** (form 2) | `mwi` and `between`, the nearer one answers | | | |
| `lean` | A stranger: the tree before today's, other card tables | 2.94 | 60 | 15 minutes |
| `third` | A stranger whose sizes neither form knows: opens to 3, flop 0.41, 0.62, 1.22, turn and river 0.4, 0.87, 1.8, raises 0.6; other card tables | 1.33 | 60 | 15 minutes |

- **The rule of `two`** (`nearer:`, `engine/crates/search/src/nearer.rs`): for each file, every bet of this hand so far, our own too, is compared with the nearest one that the file's menu offers at the real situation; the logarithms of the ratios are added up. The smaller sum answers, today's file if they are level.
- **The extra without training:** `mwi` with `read=nearest`: a bet between two known ones is always read as the likelier one, not by lot.
- **`two` needs the whole hand to fit.** A hand that we opened to 2.5 counts against `between` in every later street, so one open size there would hardly ever be asked. That's why it has two, and why it isn't smaller than `wide`.
- **A third form that I don't test:** solving foreign sizes at the table (search). It needs time at every decision and a base file, and that project waits for one. In the first lab checks it cut the attacker's gain without a cost at the weak tables (`experiments.md`, "S1b step 3(a)").

## What a full-size training would need (estimated)

The base is the training of `big-tree` (`../trainer_hands/full_size/RESULTS.md` on main): c4a-highcpu-64, 110.8 GB at the most, 2.0 hours for 1,438 million rounds, 2.7 hours and $4.2 with loading, matches and saving, $1.56 an hour with its disk.
**After 818 million rounds (1.1 hours) no more gain could be seen there.** So each form has two lengths.

| Form | Machine | Memory | As long as `big-tree`, 1,438M rounds | 818M rounds | At the play table |
| --- | --- | --- | --- | --- | --- |
| **`wide`, 200 card groups** | c4a-standard-64 (256 GB) | about 148 GB | 3.2 hours, **about $6** | 2.1 hours, about $4 | 23 GB |
| `wide`, 145 card groups | c4a-highcpu-64 (128 GB) | about 111 GB | 3.2 hours, about $5 | 2.1 hours, about $3.30 | 16.5 GB |
| **`between`, 200 card groups**, beside the `big-tree` we have | c4a-standard-64 | about 148 GB | 3.2 hours, about $6 | 2.1 hours, about $4 | 23 GB more, 39 in all |
| `between`, 145 card groups | c4a-highcpu-64 | about 111 GB | 3.2 hours, about $5 | 2.1 hours, about $3.30 | 16.5 GB more, 33 in all |

- **Hours:** the table assumes that both new trees make 0.8 of today's rounds a second. **Measured in the lab for `wide`, machine 1: 0.78** (19.39 million rounds in 40 minutes against 24.81 million). That adds about 4 minutes to 3.2 hours, so the table stays. There `wide` had 42 card groups against 60. With 200 groups for both trees the bigger memory could slow it a little more, which isn't measured. **`between`: 0.92** (22.91 million rounds), so for it the times are a little too high.
- **Price:** a c4a-standard-64 costs 1.19 times a c4a-highcpu-64, a c4a-highmem-64 1.56 times (Google's Spot prices for a core and a GB, read today, region not named). Multiplied by the $1.56 that we really paid. Nobody needs the highmem machine.
- **The exam isn't in it:** about $2.10 for the last one, a little more for two files or a bigger one.
- **Disk:** the project may have 500 GB. The last state is about 137 GB and lies there twice while it is saved, with four files of 23 GB. That fits, narrowly.
- **No new trainer:** the menus are text (`trees.txt`), and both trees stay far under the 2^30 decision points (26 million each). The training's kit takes a menu as text too (`"menu": "spec:..."`), so a new name isn't needed. 145 groups would need new card tables, 200 none.

## What is an equal comparison?

Memory and training time are the two things we pay for.

- **Equal training, the comparison that decides:** 40 minutes in all, in today's memory. `mwi` at 40, `wide` at 40 with fewer card groups, and `two` made of the two files at 20 minutes.
  **`two` has an advantage there:** it trains in today's memory, one file after the other, but at the table it takes twice as much.
- **Does it catch up?** The same at half of that: `wide` against `mwi` after 20 and after 40 minutes, and `two` after 10 + 10 isn't there, so only its next step: 40 + 40.
- **Equal purchase:** `big-tree` is already ours, so a second file costs one training. In the lab that is `two` at 40 + 40. The same money could train `mwi` twice as long. That isn't trained here. What `mwi` gains from 20 to 40 minutes is taken for it, which is more than the next doubling brings.
- **The lab is unfair to the bigger tree in one way:** a decision point gets far fewer visits than at full size. And kind to it in another: going from 60 to 42 card groups may cost more or less than from 200 to 145. The direction isn't known.

## The rule

Every figure is an arm minus `mwi` at 40 minutes, on the same cards. **Error of a figure over several pairs:** the larger of how far the pairs lie apart, and the cards' luck together with 0.2 for the luck of one pair's trainings (0.2 divided by the root of the number of pairs). At least two pairs.

**A form passes** (`wide` at 40, `two` at 20 + 20) if all five hold:

1. **Among strangers it is ahead by 2.5 errors:** the average of three tables, five of B, five of `third`, five of `lean`, and of both seatings (the arm alone among five, and one of the five alone among five of the arm).
2. **At `third` alone it is ahead by 2 errors.** Else it only learned B's sizes.
3. **At `lean` alone, who bets nothing foreign to today's tree, its gap less 2 errors is above -0.75.**
4. **Weak tables, with the same weight as the strong ones:**
   - on average over the four kinds of table it isn't behind by 2 errors, and at none by 3;
   - **the exam's own floor (added at 14:09 UTC, before any figure): at every single kind, the folk too, its gap less 2 errors is above -2.** Before that my rule had no floor in bb/100, and a real loss could have hidden behind a large error.
5. **Attackers:** neither fcpa6 nor wide-T wins more from it by 2 errors.

**If both pass:** the one that is ahead of the other by 2 errors among strangers. If neither is, `wide`, because the council, BR6 and the exam take one file as they are. **If none passes, this training isn't proposed.** `two` at 40 + 40 can speak for itself only if it is ahead of `mwi` by more than what `mwi` gained from 20 to 40 minutes, by 2 errors.

**Shown, no rule:** each table alone, five of `lean` with all bets resized to 0.4 to 2.3 times, `read=nearest`, how often the second file answers.

**Stopped by the manager** if the rented machine says that foreign sizes cost `big-tree` less than 0.3.

## What each machine does

`run.sh`, one pair a machine, 4 cores, 14 GB of memory, 45 GB of disk, two downloads of 28 GB, about 4 hours (estimated). **For helpers, from a checkout of `claude/next-tree-1`, M = 2, 3 or 4:**

```
echo 1 > /proc/sys/vm/overcommit_memory
M=2 nohup bash docs/research/runs/next_tree/run.sh > ~/next-tree.txt 2>&1 &
```

- Nothing else may run beside it, the trainings go by the clock. The same command goes on after a stop.
- **For the extra weak tables:** once, at any time, `git pull --no-edit origin claude/next-tree-1 && nohup bash docs/research/runs/next_tree/again.sh 2 >> ~/next-tree.txt 2>&1 &` (2 is the machine). It waits until the first run has ended and then plays only what is missing, about 20 minutes (estimated).
- Its lines go to the branch `claude/next-tree-lines-M`.

| Step | Size |
| --- | --- |
| The three strong tables, both seatings | 1,000,000 deals each, every deal six times |
| Resized `lean` | 500,000 deals |
| The folk's open people, and each of the exam's three weak kinds | 2,000 tables of 300 hands, all arms |
| The same again, for the floor (added at 14:09 UTC) | 8,000 other tables a kind, `mwi`, `wide` and `two` |
| fcpa6, wide-T | 50,000 and 3,000 deals |

**The strangers train on 3 threads,** because B's download takes the fourth core at the same time. The trainer's threads wait for each other, so a crowded core stops all of them. Seen here at 12:00 UTC: beside my compiling, `lean` made 6.4 million rounds in its 15 minutes instead of about 17.
That file and a started `third` were thrown away before any hand that counts (`lean` had only played practice hands), and both are trained again. Machine 1 is mine.

## Read

Once, by `read.py read`, when all four started machines are through (M = 1 to 4; the manager's word of 12:48 UTC, before any figure was there. Until then this said: at 16:30 UTC with at least two pairs). Before that I look at my own pair's figures, because the times ask for a first pair. **That look decides nothing and changes no rule.**

**If a machine is late or fails:** at 18:45 UTC I read with the pairs that are complete, at least two, and say so (the manager's word, written here at 17:03 UTC, before pairs 2 to 4 were looked at).

## Seeds

1,318,351 to 1,318,430 (`docs/research/seeds.json`, "next-tree"). Machine M (1 to 6) has S = 1,318,351 + 12 (M - 1): trainings of `lean` S, `third` S+1, `mwi` S+2, `wide` S+3, `between` S+4; deals among strong files S+5; cards at weak tables S+6; fcpa6 S+7; wide-T S+8; S+9 to S+11 held.
Practice, never counted: 1,318,422 to 1,318,430. The strangers' card tables 1,317,477, as in the earlier pairs. No held-out table, no sealed people, no judging seed.

**The block moved by five during the day.** Before that I had used three of the five numbers just below it, which belong to somebody else now: the one ending in 346 for the cards of the size counts, 347 and 348 for two short practice runs. Nothing that counts was played on them.
