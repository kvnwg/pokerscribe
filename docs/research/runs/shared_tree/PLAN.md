# The lab test of the shared tree: the plan and its rule

**READ on 26 December 2026 at 06:47 UTC, once, over all four pairs: no richer tree passes** (`README.md`, on top). `rich` fails points 1 and 2 narrowly, `rich2` points 1 to 4.

**Written on 26 December 2026 before any file of this test was trained or played.** (The time is this page's first commit.) $0. A lab test: nothing is adopted by it, no gate changes, and nothing is bought.

**The question:** does a file that knows more bet sizes before the flop, with one shared tree after it, beat today's tree at equal training time? Among strong strangers with foreign sizes, without losing at the weak tables, and without giving attackers more.

## What is trained

Every file with the new trainer, 128 hands a deal, 60 card groups, on 4 cores, by the clock. The menus as text: `trees.txt`.

| File | What it is | Places at 200 card groups | Time |
| --- | --- | --- | --- |
| **`mwi`** | **Today's tree** (`big-tree`'s), every line its own copy | 8.25 billion | 40 minutes |
| `mwi-s` | The same sizes, shared | 5.20 | 40 minutes |
| **`rich`** | Shared, and it also knows a re-raise of 1.25 pots, a fourth bet of 1.1 pots, and flop bets of 0.5 and 1 pot | 5.44 | 40 minutes |
| **`rich2`** | `rich` and a second open, to 2 (after limps one more for each limp) | 9.15 | 40 minutes |
| `lean` | A stranger: the tree before today's, other card tables | 2.94 | 15 minutes, 3 cores |
| `third` | A stranger whose sizes **nobody here knows**: opens to 3 and 4, re-raises of 3.75 times, flop 0.41, 0.62, 1.22; other card tables | 1.33 | 15 minutes, 3 cores |

- **Why these two.** `rich` holds everything that is nearly free once the tree is shared. `rich2` adds the one dear size that the outside bot really uses, and it still has about today's memory.
- **All sizes of today's tree are in both,** so `lean` bets nothing that they don't know.
- **`mwi-s` tells apart the two things that change:** `mwi-s` minus `mwi` is the price (or the gain) of sharing, `rich` minus `mwi-s` what the sizes bring.
- **Same card groups for all,** unlike the last test, where the bigger tree had 42 against 60. So memory isn't equal here: the shared trees may use less. That is the design's advantage and I report it.
- Each file is also written after 20 minutes. Those show who is still catching up. No rule reads them.
- **The order of the four trainings changes from machine to machine,** so no tree always gets the quiet hours.

## Who they play, and what each can see

| Opponents | Size a pair | It can see | It can't see |
| --- | --- | --- | --- |
| **Five of the outside bot's small file, and one of it among five of ours** | 1,000,000 deals each, every deal six times | Whether knowing its sizes pays: opens to 2 and 2.5, re-raises of 1.25 pots, flop 0.5 and 1 | Foreign sizes in general: `rich` and `rich2` were chosen with its sizes in mind. **So a win here alone isn't enough** |
| **`third`, both ways** | The same | How a file does against sizes that nobody here learned | Sizes far from its own few |
| **`lean`, both ways** | The same | The price of a bigger or shared tree when nothing foreign is bet | Anything about foreign sizes. It is a relative of ours |
| `lean` with every bet resized to 0.4 to 2.3 times | 500,000 deals | Bets anywhere between the known ones | A strong player's reasons for a size: its cards meant another bet. Shown, no rule |
| **Weak tables:** the folk's open people (1,317,844, from the 1,001st table on) and the exam's three kinds on its open tuning seed 1,316,659 | 10,000 tables of 300 hands a kind | Whether more sizes cost against weak players, as large opens did | The exam's own sealed people. The weak players here are open ones, played before |
| **fcpa6** | 50,000 deals | What an attacker with few sizes takes | Attackers with other sizes |
| **wide-T** | 3,000 deals | What an attacker with many sizes takes | Small differences: its error was 5 to 9 over four pairs, from 327 |

Never used: the held-out tables, the folk's sealed people.

## The rule

Every figure is an arm minus `mwi`, on the same cards. **Error over several pairs of trainings:** the larger of how far the pairs lie apart, and the cards' luck together with 0.2 for the luck of one pair's trainings (0.2 divided by the root of the number of pairs). At least two pairs. It is the last test's rule, point by point (`../next_tree/PLAN.md`).

**`rich` or `rich2` passes if all of this holds:**

1. **Among strangers it is ahead by 2.5 errors:** the average of the three tables (outside bot, `third`, `lean`) and of both ways of sitting.
2. **At `third` alone it is ahead by 2 errors.** Else it only learned the outside bot's sizes.
3. **At `lean` alone its gap less 2 errors is above -0.75.**
4. **Weak tables:** (a) on average over the four kinds it isn't behind by 2 errors, and at none by 3; (b) at every kind its gap less 2 errors is above -2.
5. **Attackers:** neither fcpa6 nor wide-T wins more from it by 2 errors.

**If both pass:** `rich2` only if it is ahead of `rich` by 2 errors among strangers, else `rich`, because it is smaller. **If none passes, no full-size training is proposed.**

- **`mwi-s` has no rule.** If it turns out level with `mwi`, that is a hint for a smaller file, not a claim. A saving has its own bar (CLAUDE.md, the no-worse test).
- Two trees may pass, so chance has two tries at 2.5 errors: at most 1.2% instead of 0.6% on point 1 alone. The other four points come on top, and a pass only leads to a proposal. The exam decides about any file.

## When it is read

**Changed on 26 December at 01:39 UTC, before any row was opened:** three other machines started at 01:20, so four pairs come sooner than two of mine would have.

- **Once, by `read.py read`, over pairs 1 to 4, as soon as all four are complete** (about 06:30 to 07:30 UTC, estimated). Pair 1 is mine.
- **Pair 1's `mwi-s` is trained twice** (04:25 UTC, before any row was opened). A fault in `run.sh`: `mwi`'s training first cleared away `mwi-*`, and that took the finished `mwi-s` files too. Only pair 1 trains the two in that order, so no other pair can lose anything. The second training has the same seed, time and machine, and runs alone. The first one's file never played a hand.
- **If a machine fails or is late:** at 10:00 UTC with the pairs that are complete, at least two.
- I may look at pair 1 before that. That look decides nothing and changes no rule.
- **There is no pair 5 in the rule any more.** ~~My machine does the long pair instead.~~ **Changed at 06:20 UTC, before any row was opened: the long pair isn't played.** The bigger tree's look with four times the training (`../next_tree/longer/`) has answered what it was for, and its seeds go to `DECIDE.md`: which tree a full-size training would take. The old text stays:

**The long pair (shown, no rule).** The weak spot of this lab is its length: a short training may flatter a shared tree. So after pair 1 my machine trains `mwi` and one richer tree for **120 minutes** each, on the seeds that were pair 5's, and plays them against pair 1's strangers and the weak tables (`long.sh`, no attackers). The richer tree is the one of the two that stands higher among strangers in pair 1. If its lead over `mwi` is smaller after 120 minutes than after 40, a full-size proposal has to answer that. One pair has an error of about 0.25, so only a large change can show.

## What each machine does

`run.sh`: one pair, 4 cores, 15 GB of memory, 45 GB of disk, two downloads of 28 GB, about 4 and a half hours (estimated). For helpers, from a checkout of `claude/shared-tree-1`, M = 2, 3 or 4:

```
echo 1 > /proc/sys/vm/overcommit_memory
M=2 nohup bash docs/research/runs/shared_tree/run.sh > ~/shared-tree.txt 2>&1 &
```

- **Mended at 01:37 UTC.** Machines that started before take this one command (2 is the machine's number). It keeps everything that is finished (the build, the card tables, the download, trained strangers):

```
git pull --no-rebase --no-edit origin claude/shared-tree-1 && bash docs/research/runs/shared_tree/again.sh 2
```

  The download goes on by itself meanwhile. Don't stop it.
- **It was tried in full on 26 December, 01:13 to 01:34 UTC,** with trainings of a minute and few hands (seeds 1,319,111 to 1,319,120, never counted): every step ran, no illegal move. One fault came out: a training that starts while the last file is still being written to the disk gets its memory three times slower at first. Now each one waits until the disk is quiet.
- Nothing else may run beside it, the trainings go by the clock. The same command goes on after a stop.
- Its lines go to the branch `claude/shared-tree-lines-M`. Pair 1 is mine.

## What this lab can't say

- **It is short.** 40 minutes on 4 cores. Shared trees get more visits a place, so a short training may flatter them: today's tree has 1.7 times as many places to fill, and at full size it fills them. **The files at 20 minutes and the long pair show the direction:** if a shared tree's lead shrinks from 20 to 40 minutes, I say so beside any pass, and the full-size proposal has to answer it.
- Its strangers are small files, and one of them has the sizes that were added.
- 60 card groups, not 200.

## Trade-offs (safeguard 1)

| Choice | Possible cost | How it is seen |
| --- | --- | --- |
| Sharing by 13 bands of money against the pot forgets how the pot came about | L1 saw none by 12 readings, in another tree without limps | `mwi-s` minus `mwi` |
| No opens above 2.5 (3 from the small blind) | None known: knowing them brought +0.09 among strong files and cost 1.38 at weak tables | Not tested |
| No smallest re-raise | Not known. The tree would double | Not tested |

## Seeds

Machine M has S = 1,319,041 + 12 (M - 1). M = 5 is the long pair. Trainings: `lean` S, `third` S+1, `mwi` S+2, `mwi-s` S+3, `rich` S+4, `rich2` S+5. Deals among strong files S+6, cards at weak tables S+7, fcpa6 S+8, wide-T S+9. S+10 and S+11 held. Trial and speed, never counted: 1,319,111 to 1,319,120. The strangers' card tables: 1,317,477, as in the last test.
