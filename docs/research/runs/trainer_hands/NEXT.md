# The next full-size file: what would it gain? (paper, 24 December 2026, $0)

Written at 14:58 UTC, before the three-player table and the bigger tree below were run. Nothing here is launched.

## The proposal on the table

One full-size file with the new trainer and 128 hands a deal, on today's tree and card tables, for R4's processor time (about 1.5 hours, $2.30).
Is it worth paying for? The line set before: at least **+0.5 bb/100** over R4 among strangers.

## My expectation: about +0.45, so just under the line (estimated)

| Step | Figure | Where it comes from |
| --- | --- | --- |
| Today's trainer still gains | 256M to 1,024M: +3.45. 1,024M to 4,096M (R4): +1.17, or +1.42 against R+ alone | Measured, the exams |
| So each doubling is worth 0.58 to 0.64 of the one before | The last one before R4: 0.43 to 0.55 | Sum |
| **Everything still to be had past R4, with endless training** | **+0.6 to +1.0** | Sum. The tree and the 200 card groups set this limit, not the trainer |
| All hands against today's trainer, full size | 2.2 to 2.6 times less computing as paid. At its later speed 7 times for 4.5M rounds, 4 times for 36M: it shrinks with length | Measured in the paid run, turned into time by the row above |
| 128 hands against all hands | About 1.75 times less at six players here, 2 at four | Measured here, at short trainings |
| Together, at R4's time | 3.5 to 7 times R4's training | Estimated |
| **Gain over R4** | **+0.4 to +0.5 (first figure), +0.55 to +0.7 (second)** | The same sums |

- **It can't be much more, however good the trainer is.** R4 already has two thirds of what is left past R+ on this tree.
- **The exam would often not see it.** Its error among strong files was 0.11 over both tests together. A gain of 0.45 passes 2.5 errors in both tests about 4 times in 10, one of 0.6 about 8 times (estimated).
- Better: **R4's strength for 3.5 to 7 times less money.** That is worth little on a file that costs $2.30, and a lot on a bigger tree.

**Read at 17:35 UTC: the three-player table hardly changes it.** The lead lasts, and each doubling of the time leaves 0.61 to 0.68 of it at every table. Carried on at six players that gives +0.4 to +0.8
over R4, about +0.55 in the middle; the paid run points a bit lower. So about +0.5: at the line, not above it (`RESULTS.md`).

**After the review:** for two hours on the bigger tree the plan now counts with 2.5 to 4.5 times less computing, not 3.5 to 7 (`full_size/PLAN.md`).

**What could change this** (written before that reading)**:** the three-player table. It is the first run here that passes R4's training per situation (`PLAN.md`, corrected at 14:56 UTC).
If the lead of 128 hands over today's trainer is still well above 0.5 there, I was too low.

## Where the trainer is worth more: the bigger tree

`six-mwi` was stopped this morning because it learns too slowly: with today's trainer it needs 2.8 times R4's iterations, about 7 hours of the rented machine (`../big_tree/PLAN.md`).
What it promises is larger than half a big blind: limps from every seat gave **+3.33 ± 0.15** at the exam's weak tables at full size, and in the lab this tree doesn't have the hole that got Route L's file refused.

**Part of question 6 is answered by files we have.** Both labs gave each tree 160 core minutes, at 10 card groups:

| `six-mwi` minus today's tree, same time | New trainer, all hands (`../tree_choice/`) | Today's trainer (`../big_tree/free_check/`) |
| --- | --- | --- |
| Among strong strangers | **+0.09 ± 0.12** | -1.97 ± 0.15 |
| Ten weaker tables (not the same ten) | **+3.66 ± 0.33** | -2.44 ± 0.13 |

So with the new trainer the bigger tree isn't behind at equal time. But at 10 groups that trainer is 22.9 times better than today's. At 200 it is about 4 to 7. So it has to be shown at 200.

### The test: six pairs on six machines, 60 card groups (18:35 UTC, before any result)

**The design and the rules in force are in `pairs/README.md`.** They replace the four rules below. In short, a paid training of `six-mwi` needs both:

- **A. The older rules of `../big_tree/PLAN.md`, "What could settle it, for $0",** on #302's files at 256 million iterations. They stay in force as written.
- **B. The rules of `pairs/README.md`** over six pairs of trainings, one pair a machine. The luck of a training is in every error. They are the four rules below, and two from the bigger tree's first plan: not behind by 3 errors at any single
  one of the ten tables, and the owner sees first if more than 5% of its decisions at the weak kinds are off its tree. The bots that always raise the pot will probably go to the owner: this tree was 29.6 behind there before.

**Read at 21:42 UTC, once: B holds.** At the exam's three weak kinds the bigger tree is +1.85 ± 0.30 ahead, over ten weaker tables +3.31 ± 0.24, among strangers +0.11 ± 0.07, and fcpa6 wins 2.84 ± 0.50 less from it. **More card groups didn't make it worse:** with
10 groups it was +3.66 ± 0.33 over ten weaker tables (not the same ten) and -0.51 ± 0.11 among strangers that read a limp as a raise, the kind met here. A holds by its rules, with a remark for the owner. C, the same with the safer council on both files, holds too: +3.03 ± 0.45 at the three weak kinds (22:29 UTC, `pairs/COUNCIL.md`).

**What was tried first is below, for the record. None of it left a result that anybody read.** After the start with 60 groups at 18:25 UTC came the better idea of six machines, so that start was stopped too.

### As first planned, at 200 groups (replaced)

One training of `six-mwi` with 128 hands, 40 minutes on 4 threads, as today's tree had (`six-128-2`). By the paid run's points `six-128-2` stands about 1.6 behind R+ (estimated), so the stage is a realistic one.
Then both files, with today's trainer's file beside them, on the same cards: one seat among five of the stranger, the seven old tuning tables, the exam's three weak kinds on tuning seeds,
bets off the menu (resized bets, always the minimum raise, always the pot), and fcpa6 with 100,000 deals. The held-out tables aren't used.

**The bigger tree should be the next full-size file if all of this holds** (the lab's own rule from `../tree_choice/PLAN.md`):

1. ahead of today's tree by 2 errors over the ten tables, and over the exam's three weak kinds;
2. among the strangers it can't be more than 0.75 behind (its gap less 2 errors);
3. fcpa6 doesn't win more from it by 2 errors;
4. behind by 3 errors and more than 2 against any of the bets off the menu: then the owner sees that figure first.

**Also read, but no rule** (added at 15:04 UTC, before it runs): what fcpa6 wins in flops of three or more players, and in limped ones among them, from both files on the same deals
(`programs/lines.py`). Full limps have a hole there that more training doesn't close (#297), and this tree was built to close it. Nobody has looked at 200 groups.

### Changed at 18:11 UTC: 100 card groups, not 200 (replaced too)

- **Why:** with 200 groups this tree needs about 20 to 25 GB of memory, and the container has 14.3. The first start was killed after 4 minutes (17:42). A second one with a swap file on the disk fell from
  9,000 to 1,300 rounds a second within 20 minutes, with the processors waiting 80% of the time. I stopped it at 6.1M rounds. Neither left a file, and nothing was read.
- **What runs now:** both trees with **100 card groups**, built as the project's 200 are, 128 hands a deal, 40 minutes on 4 threads each, a file at half time and at the end. The same stranger (200 groups, other card tables),
  the same tables, seeds and four rules. Before the training a speed test of 3 minutes shows the memory. Over 7.6 GB there, it wouldn't fit after 40 minutes, and then both trees get 60 groups.
- **Read at 18:16 UTC: 8.15 GB after the 3 minutes with 100 groups, so over the limit. Both trees run with 60 card groups,** as written above. Read "60" for "100" below.
- **What this answers:** whether the bigger tree still wins when the trainer has much more to learn than the lab's 10 groups. 100 is closer to 200 than 10 is, but **it isn't 200.** If the rules hold, the last step to 200 stays
  open, and the plan has to say so. The paid job's own early looks at 30 and 60 minutes then meet it first.
- **Is it too kind to the bigger tree?** Not in training: a full-size file gets about 30 times these rounds for twice the groups, so 15 times more for each situation (estimated), and this tree is the one that needs more. It is kind in one way:
  fewer groups suit a short training.
- **Read beside it, no rule:** the same two gaps at 10 groups (+0.09 ± 0.12 among strangers of both kinds, -0.51 ± 0.11 among those that read a limp as a raise, which is the kind here; +3.66 ± 0.33 at ten weaker tables), and whether
  the bigger tree gains on today's between 20 and 40 minutes. If the gap gets clearly worse from 10 to 100 groups, 200 will probably be worse again, and I say so whatever the rules say.

**What it can't show:** the stranger knows no limps and reads one as a raise (this tree lost 0.51 to such a stranger in the lab, and won 0.68 from one that knows limps). One training of each tree. A stage before R+'s, not R4's.
