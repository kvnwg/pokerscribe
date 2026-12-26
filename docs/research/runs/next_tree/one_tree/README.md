# One tree, trained once at full size: the proposal ($0 so far, nothing launched)

**For the owner, in plain words (06:25 UTC, 26 December 2026). Draft: three readings are still to come, each marked below. It is due at 11:00 UTC.**

**Like you're five.** Our best bot knows only a few bet sizes. Whoever bets something else takes its money. Tonight we learned three things: a bigger book of bets plays better, a smart way of writing it down makes it small again, and we know which bets are missing. So: write one book with all of that, once.

**What I propose:** one training of the tree **`rich6`**, on the same machine that `big-tree` was trained on. About $5, cap $6. With the exam and the check for holes about $11 to $12 in all. **It needs your yes, and two free tests have to come out right first.** If they don't, there is a second choice, or none.

| | `big-tree` today | **`rich6`** | `wide`, the second choice |
| --- | --- | --- | --- |
| First raise before the flop | 2.5 blinds | 2.5 and **6** | 2.5 |
| Re-raise | 3 times | 3 times, **1.25 and 2 pots** (about 4.3 and 6 times) | 3 and 4.3 times |
| Fourth bet | 2.25 times | 2.25 times and **1.1 pots** | 2.25 times |
| Smallest bet after the flop, two players | a third of the pot | **one big blind** | a third of the pot |
| Flop bets, two players | 0.33, 0.75, 1.5 | those, **0.5 and 1** | those, 0.5 and 1 |
| Raises after the flop, two players | 0.75 | 0.75 | **0.4 and 1** |
| Lines that reach the flop alike | each its own copy | **share one copy** | each its own copy |
| Numbers to train | 8.25 billion | **7.80 billion** | 11.38 billion |
| Memory | 111 GB | **about 107 GB** (estimated) | about 152 GB (estimated) |
| Machine | 128 GB | **128 GB, the same** | 256 GB, a fifth dearer |

All in is in every one. `rich6` is the shared tree's session's design (`../../shared_tree/README.md`, part 5, on `claude/shared-tree-1`). I counted it again: 7,798,495,715 places, the same.

## Why a new tree at all

| What we know | How sure |
| --- | --- |
| **A bigger tree plays better at equal card groups:** `wide` is 1.26 ± 0.11 bb/100 ahead of today's among strangers, and level or better at the weak tables (`../longer/PLAN.md`) | Four pairs of trainings, 36 card groups |
| **The hole is real:** somebody who learns only by playing wins 526 from five of today's tree (lab file), 488 from five of `big-tree` | Measured |
| **More sizes close a part of it:** 369 from five of `wide`, and 207 with the free reading rule `tiny-check` on top (`../learners/README.md`) | One pair of files, two learners each |
| **What is left is before the flop:** no tree so far knows a first raise above 2.5 blinds | The same |

## What each more size costs

At 200 card groups, all shared. 12 bytes a number. A bet of a size is a branch in the tree, and everything after it has to be stored too.

| More size | Billion places | Memory | Which free lab run shows whether it pays | Where it stands |
| --- | --- | --- | --- | --- |
| **`rich` as it is** | **5.44** | 65 GB | `rich` against today's tree, the shared tree's first test | Read at about 07:00 to 07:30 UTC. **Not read yet** |
| Re-raise of 2 pots | +0.06 | +0.7 GB | `rich6` against `wide`, the second test (`DECIDE.md` there) | Read at about 12:00 to 14:00 UTC |
| **First raise to 6 blinds** | **+0.50** | +6 GB | The same. **The one doubtful piece:** understanding large first raises cost the outside bot's file 1.38 ± 0.09 at weak tables | The same |
| Bet of one blind, two players, on the flop only | +0.05 | +0.6 GB | None planned | |
| **The same on all three streets** | **+1.65** | +20 GB | The second test, for what it costs. For what it brings: a learner against `rich6` with and without the reading rule | The learner has no date |
| **`rich6`: all of the above** | **7.80** | 94 GB | | |
| A second first raise, to 2 | +3.7 to +4.7 | +45 to +57 GB | `rich2` against `rich`, the first test | At about 07:00 to 07:30 UTC. **Doesn't fit the 128 GB machine beside the rest** |
| First raise to 4 instead of 6 | about twice what 6 costs | +11 GB | None planned | Left out: it leaves the raise to 6 unknown |
| One more fourth bet, 3.5 times | +0.13 | +1.6 GB | None planned | Left out |
| 1,000 card groups on the flop instead of 200 | +0.58 | +7 GB | `card-groups-again` on the waiting list | Fits. Nobody has shown that it pays |
| Bet of one blind with three players and more | can't be built | | The reading rule does it for free | |

- **A large raise is cheap, a small one is dear.** After a raise to 6 the pot is big, the money is soon in, and little tree is left. After a raise to 2 a lot of play follows.
- **The bet of one blind is the piece I would question.** It is a quarter of the whole tree. The reading rule already takes back four fifths of what the trick costs, with any tree, and it is free. But `rich6` fits as it is, and the two go together: two players know the bet, and with more players the rule reads it. So I leave it in, if the second test says that it costs nothing.

## What decides, and in which order

| | Reading | If it says yes | If it says no |
| --- | --- | --- | --- |
| 1 | **Does sharing cost strength?** `mwi-s` against `mwi`, and `rich` against `mwi` | Go on | `wide`, or nothing |
| 2 | **Is `rich6` as good as `wide` at equal time?** The rule is in `../../shared_tree/DECIDE.md` | **Train `rich6`** | `rich` if only that passes, else `wide` with the kit in `../full_size/` (about $6, cap $7.50) |
| 3 | **Does the lead last when the cards get finer?** 60 card groups for both (`../longer/PLAN.md`) | More trust in all of this | Under 0.5: I would not pay yet |

**What I would say today, before these three:** a good bet, not a sure one. No file of any new tree has ever been trained at full size, and the lab's trainings are short, which may flatter a shared tree.

## What the whole answer costs

| | Estimated | Cap |
| --- | --- | --- |
| **This training** | about $5 | **$6.00** |
| The exam. Only it can say whether the file is better | about $4 | its own |
| BR6, the check for holes, if the exam says yes | about $2 to $2.70 | its own |
| **Together** | **about $11 to $12** | |

Spent so far of the audit's $170: about $23. Of the $30 in it for the faster trainer, the tree and one full-size training: about $6.20.

# The kit

Everything but the tree is as in the next tree's kit, which has had its dry run and two reviews (`../full_size/README.md`). New are the sharing, the tree, a smaller disk, and today's cheaper machine.

## 1. Does it fit?

| | `big-tree`, measured | `rich6` | `rich` |
| --- | --- | --- | --- |
| Numbers | 99.0 GB | 93.6 GB | 65.3 GB |
| Everything, at the most | 110.8 GB | about 107 GB | about 78 GB |
| The machine has | 134.8 GB | the same | the same |
| A strategy file | 16.5 GB | 15.6 GB | 10.9 GB |
| Disk needed, of 350 GB | | 288 GB | less |

- **All of the memory is taken and written before the first round,** so it can't run out in the middle.
- **A match process needs 4.7 GB** (measured in the dry run; `big-tree`'s needed about half), so only 16 fit beside the three mapped files. Each gets four threads, and all 64 cores work.
- **A trainer that forgot the sharing is stopped at its first line.** The same menu without sharing has 22.8 billion places, 274 GB. The job knows the right number and compares it (tested).

## 2. Time and price

| Minutes, `rich6`, estimated | |
| --- | --- |
| Building, two files to fetch | 19 |
| Training: 817.75 million rounds at 0.72 of `big-tree`'s speed | 95 |
| Four starts of the trainer, three files | 19 |
| Three times four matches, and the two attackers | 32 |
| The last uploads | 21 |
| **Together** | **186, about $5.00** |

$1.61 an hour: machine $1.45, disk $0.16. **817.75 million rounds** are where `big-tree` had stopped getting better (`../../exam/after2/RESULTS.md`, part 3), and here they fall on 5% fewer places.

## 3. What is measured in the first minutes, and how it stops

| When | What | It ends the run if |
| --- | --- | --- |
| First line of every start | The number of places and the memory written | it isn't 7,798,495,715 places (99% of them, whole memory pages only) |
| Minute 12 of the training | Rounds a second | under 91,000 (`big-tree`: 227,144). Cost up to there about $1.20 |
| After 204 million rounds | Against `big-tree` in both seatings, and fcpa6 | over 3 behind, or fcpa6 wins over 8 more, errors included |
| After 409 million | The same | over 1.5 behind, or over 8 more |
| After the last file | The same, and off6 | nothing: `result` says `NO EXAM before the manager has seen this` |
| Minute 164 of the machine, or 22 minutes before the cap's margin | | the training ends there and the last file is written where it stands |

**The matches beside the training only show that nothing is broken.** `big-tree` must misread the new sizes, so a file that is no better can look good there. Only the exam answers.

## 4. The trade-offs (safeguard 1)

| Choice | Possible cost, bb/100 | What would show it |
| --- | --- | --- |
| Lines that share a copy forget how the pot came about | Not known at this size. L1 saw none by 12 readings | Reading 1, then the exam |
| It understands a first raise to 6 | **Up to 1.4 at the weak tables** | Reading 2, points 2 and 3 of its rule. Then the exam, where the council sits on top |
| 200 card groups, as today | None against today | |
| 818 million rounds instead of 1,438 | About 0.1 or less | The exam |
| Raises of 0.75 after the flop, not `wide`'s 0.4 and 1 | **Not known.** After the flop is where `wide` took most from the learner | Reading 2 compares the two, among strangers and attackers |
| No first raise to 2, which the outside bot makes most of the time | About 0.6 among five of that bot (± 0.2) | Known and accepted: it doesn't fit |
| One training, one seed | About 0.05 | The exam reads the file, not the idea |

**Two of these are unknown, so over the line of 2 until reading 2 is in.** That is why nothing starts before it.

## 5. The other three safeguards

- **The free check before paying:** readings 1 and 2, against strangers with other sizes, four kinds of weak players and two attackers.
- **Coverage:** this job meets only `big-tree`, R4, fcpa6 and off6. Nobody there raises to 6 or bets one blind, and nobody weak plays. The lab and the exam cover that. **The exam has no learner in it.** I propose to let one learn against the finished file, at $0, before anybody calls the hole closed.
- **The independent review:** the job stays under $10. The next tree's kit had two fresh readers, and what they found is in here. A fresh reader for what is new (sharing, the smaller disk, the numbers above) is the manager's to order.

## 6. What has to happen before a launch

1. Readings 1 and 2, and the form chosen by reading 2's rule.
2. The shared tree's engine on main (`claude/shared-tree-1`): without it the trainer refuses this tree, because it has limps.
3. The dry run (`dry_run/README.md`).
4. The owner's yes to the cap, and to the whole price above.

`LAUNCH.md` has the steps.

## Files

| | |
| --- | --- |
| `tools/full_size/one_tree.py`, `tests/test_one_tree.py` | The config: the trees as text, the limits, the seeds |
| `form.json`, `one-tree-full.json` | The choice (empty until step 0), and the plan |
| `prepare.py`, `cloud-one-tree-1.env.example`, `LAUNCH.md` | The launch steps |
| `dry_run/` | The dry run and its report |

Seeds: 1,319,721 to 1,319,727 (training, four matches, fcpa6, off6), 1,319,728 the dry run, from the block `next-tree-learners` in `docs/research/seeds.json`. No judging or held-out seed is used.
