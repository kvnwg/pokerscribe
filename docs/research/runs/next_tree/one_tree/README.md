# One tree, trained once at full size: the proposal ($0 so far, nothing launched)

**ONE TREE KIT: OPEN AGAIN (07:52 UTC), a fresh reader found nine points in it.** They are being answered in `REVIEW.md`. **The dry run with `six` has passed from start to end** (`dry_run/README.md`). Nothing is launched, nothing rented.

**For the owner, in plain words (07:46 UTC, 26 December 2026). Draft: one free test is still to come, at about 11:00 to 11:20 UTC. The five lines you need for a yes or no:**

1. **What it is:** one training at full size of a new bot that knows more bets, above all the big raises that players who learn use against ours. About three hours on one rented machine.
2. **What it costs:** about $5, **$6.50 at the most** (`wide`: $7.50). Then come two more jobs, each with its own cap and its own question to you: the exam (about $4) and the check for holes (about $3). All of it about $12.
3. **What you get:** a file that is probably better than `big-tree` against strong players, and harder to milk for somebody who learns. In the lab `wide` is 1.26 ± 0.11 bb/100 ahead of today's tree among strong strangers, and a learner wins 369 from it instead of 526. `six` is still being tested. Today's bot stays the best until the exam says otherwise.
4. **What could go wrong:** the lead shrinks at full size, and the exam says no: then the money is gone and nothing else has changed. Or it folds too much against weak players who raise big: the exam looks at that too.
5. **When:** as soon as the last free test is in, you have said yes and a fresh reader has checked the kit. Today, if you like. No launch without your yes.

**Which tree the money buys is decided by that free test, not by me:** `six`, or `wide` if `six` fails.

| | **`six`, if it holds in the last free test** | **`wide`, if it doesn't** |
| --- | --- | --- |
| This training | **about $5, cap $6.50** | about $6.35, cap $7.50 |
| With the exam and the check for holes | about $12 | about $13 |
| What speaks for it | It knows the big raises, on today's machine | **It has passed its lab test:** 1.26 ± 0.11 ahead of today's tree among strangers |
| What speaks against it | **No tree of its kind has passed a test yet.** Its smaller sister was 0.30 ± 0.14 ahead, and the rule asked for 0.35 | It doesn't know a first raise above 2.5 blinds, where half of the learner's winnings begin |

| | `big-tree` today | **`six`** | `wide` |
| --- | --- | --- | --- |
| First raise before the flop | 2.5 blinds | 2.5 and **6** | 2.5 |
| Re-raise | 3 times | 3 times, **1.25 and 2 pots** (about 4.3 and 6 times) | 3 and 4.3 times |
| Fourth bet | 2.25 times | 2.25 times and **1.1 pots** | 2.25 times |
| Flop bets, two players | 0.33, 0.75, 1.5 | those, **0.5 and 1** | those, 0.5 and 1 |
| Raises after the flop, two players | 0.75 | 0.75 | **0.4 and 1** |
| Lines that reach the flop alike | each its own copy | **share one copy** | each its own copy |
| Numbers to train | 8.25 billion | **6.01 billion** | 11.38 billion |
| Memory | 111 GB | **about 86 GB** (estimated) | about 152 GB (estimated) |
| Machine | 128 GB | **128 GB, the same** | 256 GB, a fifth dearer |

All in is in every one. The sharing is the shared tree's session's work (`../../shared_tree/README.md`, on `claude/shared-tree-1`).

## Why a new tree at all

| What we know | How sure |
| --- | --- |
| **A bigger tree plays better at equal card groups:** `wide` is 1.26 ± 0.11 bb/100 ahead of today's among strangers, and level or better at the weak tables (`../longer/PLAN.md`) | Four pairs of trainings, 36 card groups |
| **The hole is real:** somebody who learns only by playing for a million hands wins 488 from five of `big-tree` | Measured |
| **After the flop it closes for free, with the reading rules `small-bets`:** foreign sizes there brought the learner +257, with them -15 (`../../adapting/README.md` on `claude/people-kind-1`) | Two learners |
| **Before the flop nothing free helps:** +372 instead of +488 is left with any size, all of it from the big raises | Two learners |
| **`wide` closes a part:** the learner wins 369 from it instead of 526 from today's lab file (`../learners/README.md`) | One pair of files, two learners each |

## What each more size costs

At 200 card groups, all shared, 12 bytes a number. A bet of a size is a branch in the tree, and everything after it has to be stored too.

| More size | Billion places | Memory | Which free lab run shows whether it pays | Where it stands |
| --- | --- | --- | --- | --- |
| **`rich`: re-raise of 1.25 pots, fourth bet of 1.1, five flop bets** | **5.44** | 65 GB | `rich` against today's tree, 40 minutes, four machines | **Read at 06:47 UTC: a near miss.** Strangers +0.30 ± 0.14 (0.35 asked), weak tables +0.84 ± 0.17, the attacker with many sizes wins 39 ± 5 less |
| **First raise to 6 blinds, re-raise of 2 pots** | **+0.57** (the 6 alone +0.52) | +7 GB | `six` against `wide`, 160 minutes, the same deals. And `six` against the same tree without the 6, 40 minutes, for what the 6 costs | **The deciding test, not read yet.** The one doubtful piece: understanding large first raises cost the outside bot's file 1.38 ± 0.09 at weak tables |
| **Together: `six`** | **6.01** | **72 GB** | | |
| A second first raise, to 2 | +3.68 | +44 GB, the dearer machine | `rich2` against `rich`, the first test | **Read: worse.** Strangers -0.49 ± 0.15, weak tables -1.59 ± 0.17 against today's tree. Dropped, for trainings of this length |
| First raise to 4 instead of 6 | about twice what 6 costs | +13 GB | None planned | Left out: it leaves the raise to 6 unknown |
| One more fourth bet, 3.5 times | +0.13 | +1.6 GB | None planned | Left out |
| 1,000 card groups on the flop instead of 200 | +0.58 | +7 GB | `card-groups-again` on the waiting list | Fits. Nobody has shown that it pays |

**A large raise is cheap, a small one is dear.** After a raise to 6 the pot is big, the money is soon in, and little tree is left. After a raise to 2 a lot of play follows.

## What decides, and in which order

| | Reading | What it said, or what follows |
| --- | --- | --- |
| 1 | **Does sharing cost strength?** | **Nothing that we can see among strangers:** +0.10 ± 0.13 with the same sizes. The attacker with many sizes wins 10 ± 5 more |
| 2 | **Is `six` as good as `wide` at equal time?** 160 minutes each, on the same deals. The rule is in `../../shared_tree/DECIDE.md`: not worse among strangers, at the weak tables and against two attackers | **Yes: `six`. No: `wide`.** It starts at about 07:30 UTC on machines 2, 3 and 4 and is read at about 11:00 |
| 3 | **Does the raise to 6 cost too much at the weak tables?** The quick test, 40 minutes (the same page) | It can only take the 6 out. Then that smaller tree would first have to meet `wide` after a long training, and nothing is launched before |
| 4 | **Does the lead last when the cards get finer?** 60 card groups for `wide` and today's tree (`../longer/PLAN.md`) | Runs since 07:49 UTC. At equal memory at about 11:00, the whole answer at about 14:30. **Under 0.5: I would not pay yet** |

**What I would say today:** a good bet, not a sure one. If I had to choose without reading 2, I would take `wide`: it is the only one that has passed a test. No file of any new tree has ever been trained at full size. The lab's trainings are short, and that may flatter a shared tree: its lead over today's shrank from 0.24 to 0.10 between 20 and 40 minutes, which may also be chance.

## What the whole answer costs

| | `six` | `wide` |
| --- | --- | --- |
| **This training,** estimated | about $5 | about $6.35 |
| **Its cap** | **$6.50** | **$7.50** |
| The exam, with its own cap: the file alone and with today's council, as in the third exam, which cost $2.09. Only it can say whether the file is better | about $2.10 to $4 | about $2.10 to $4 |
| BR6, the check for holes, if the exam says yes, with its own cap (part 6) | about $2.60 to $3.10 | about $2.40 to $2.70 |
| **Together** | **about $12** | **about $13** |

Spent so far of the audit's $170: about $23. Of the $30 in it for the faster trainer, the tree and one full-size training: about $6.20.

# The kit

**One word in `form.json` chooses the tree,** `six` or `wide`, and everything that hangs on it: the menu as text, whether lines share their copies, the number of places, the machine, its memory and disk, the limits and the cap (`FORMS` in `tools/full_size/one_tree.py`). Everything else is as in the next tree's kit, which has had its dry run and two reviews (`../full_size/README.md`). With `wide` it is that kit again (tested).

**What is new against the kit that two readers have checked (`../full_size/`), for the next reader:**

1. **One word chooses all of it:** `FORMS`, `SMALL` and `LARGE` in `tools/full_size/one_tree.py`. Tested form by form.
2. **The menu `six`** as text: `SIX` there. Step 0 compares it with the lab's page (`known`).
3. **Lines share their copies:** `share: spr13` in the trainer's settings (`plan`). The engine for it is `claude/shared-tree-1`'s (limps in a shared tree: `TableTree::build_for_sharing`). It isn't on main yet.
4. **The number of places** comes from the engine's count (`ACTIONS`, `places`, `counts.txt`), and the job stops a trainer that has another one.
5. **`groups.json` goes to the bucket:** `ARTIFACT_PATTERNS` in `cloud-one-tree-1.env.example`. Found by the first dry run.
6. **The settings file is filled by the form:** `env` in `one_tree.py`, and `Steps.settings` in `tools/full_size/kit.py`, which refuses a line that is missing or there twice.
7. **The 128 GB machine again, with a smaller disk** for `six`: 350 GB, 1,800 MB a second.
8. **A match process with four threads for `six`:** `match` in `FORMS`, and `match_threads` in `tools/full_size/job.py`, which now allows 4 beside 1 and 2.
9. **New limits for `six`:** the slowest speeds 85,000 and 75,000, all training over by minute 182, cap $6.50. `wide`'s are the old ones, tested to be the same.
10. **The dry run** starts from the settings' own upload list and checks the count of the places with 5 card groups (`dry_run/rehearse.py`), and a second part tries what comes after the training (`dry_run/after.sh`).

**The dry run found a real fault, on its first try (06:41 UTC).** A saved state of a shared tree is worth nothing without a small file beside it, `groups.json`, and that file didn't go to the bucket. If Google had taken the machine away for good, the training would have been lost. It goes up now, and the second dry run passed: machine 2 started with an empty disk, took everything back and went on (`dry_run/README.md`).

**What a reader can't check from here,** so don't lose time on it:

- Google's prices (Spot and standard, machine and disk). Read on its pages on 24 and 25 December 2026, and `check` and step 4 of `LAUNCH.md` look again before a launch.
- Google's limits for this project: 72 vCPUs at a time, 500 GB of this disk, the disk's highest speed for its size. And whether a machine is free on the day.
- What lies in the bucket: R4's and `big-tree`'s files. Step 3 looks.
- What the owner's Mac holds: the card tables, the account lines and the settings of an earlier run. Step 2 looks.
- Figures measured on earlier rented machines: `big-tree`'s speed and memory, 134.8 GB of memory as the system counts it, 75 MB a second to the bucket. They stand in `../../big_tree/` and `../../trainer_hands/full_size/`.
- **The speed of `six` at full size** is reckoned from the lab's pairs. The job measures it in its first minutes and stops if it is under the limit.
- **Reading 2,** which isn't in yet, and whether the shared tree's engine is on main.

## 1. Does it fit?

| | `big-tree`, measured | `six` | `wide` |
| --- | --- | --- | --- |
| Places | 8,250,834,215 | 6,012,835,315 | 11,379,723,991 |
| Numbers | 99.0 GB | 72.2 GB | 136.6 GB |
| Everything, at the most (estimated) | 110.8 GB | about 86 GB | about 152 GB |
| **The machine** | 128 GB, 134.8 as the system counts | **the same** | **256 GB** |
| A strategy file | 16.5 GB | 12.0 GB | 22.8 GB |
| Disk needed, of what is ordered | | 236 of 350 GB | 395 of 500 GB |

- **All of the memory is taken and written before the first round,** so it can't run out in the middle.
- **A trainer with another tree is stopped at its first line,** before it trains: the job knows the right number of places and compares. Tested for each form with the other forms' numbers, with `big-tree`'s, and with the same menu without sharing (13.2 billion for `six`).
- **The numbers come from the engine's own count** (`counts.txt`), and the dry run checks the same count with 5 card groups against the real trainer.

## 2. Time and price

| Minutes, estimated | `six` | `wide` |
| --- | --- | --- |
| Building, two files to fetch | 19 | 19 |
| Training: 817.75 million rounds | 100 | 98 |
| Four starts of the trainer, three files | 17 | 27 |
| Three times four matches, and the two attackers | 32 | 26 |
| The last uploads | 19 | 26 |
| **Together** | **187** | **196** |
| An hour costs, machine and disk | $1.61 | $1.94 |
| **Price** | **about $5.00** | **about $6.35** |
| **Cap** | **$6.50** | **$7.50** |

- **Speeds against `big-tree`'s 198,613 rounds a second:** `wide` 0.70, the mean of the longer look's four pairs (0.61, 0.75, 0.74, 0.69). `rich` made 0.75, 0.75, 0.76 and 0.71 in the shared tree's test. `six` does about 7% more work a round than `rich` (measured here, 100 seconds each): 0.69.
- **`six`'s cap leaves 19 minutes more than it needs,** for a slow hour or a Spot stop (`wide` 7). The machine's speed differs by up to 15% from hour to hour.
- **817.75 million rounds** are where `big-tree` had stopped getting better (`../../exam/after2/RESULTS.md`, part 3).

## 3. What is measured in the first minutes, and how it stops

| When | What | It ends the run if |
| --- | --- | --- |
| First line of every start | The number of places and the memory written | it isn't the form's number (99% of it, whole memory pages only) |
| Minute 12 of the training | Rounds a second | under 85,000 (`wide` 91,000). `big-tree` made 227,144 there. Cost up to there about $1.20 (`wide`: $1.50) |
| After 204 million rounds | Against `big-tree` in both seatings, and fcpa6 | over 3 behind, or fcpa6 wins over 8 more, errors included |
| After 409 million | The same | over 1.5 behind, or over 8 more |
| After the last file | The same, and off6 | nothing: `result` says `NO EXAM before the manager has seen this` |
| Minute 182 of the machine (`wide` 168), or 22 minutes before the cap's margin | | the training ends there and the last file is written where it stands |

**The matches beside the training only show that nothing is broken.** `big-tree` must misread the new sizes, so a file that is no better can look good there. Only the exam answers.

## 4. The trade-offs (safeguard 1), for `six`

| Choice | Possible cost, bb/100 | What would show it |
| --- | --- | --- |
| Lines that share a copy forget how the pot came about | None seen among strangers: +0.10 ± 0.13 at 40 minutes. At full size not known | Reading 2, then the exam |
| It understands a first raise to 6 | **Up to 1.4 at the weak tables** | Reading 2, points 2 and 3 of its rule. Then the exam, where the council sits on top |
| 200 card groups, as today | None against today | |
| 818 million rounds instead of 1,438 | About 0.1 or less | The exam |
| Raises of 0.75 after the flop, not `wide`'s 0.4 and 1 | **Not known.** After the flop is where `wide` took most from the learner | Reading 2 compares the two, among strangers and attackers |
| No first raise to 2, which the outside bot makes most of the time | About 0.6 among five of that bot (± 0.2) | Known and accepted: the lab's tree with it was worse |
| One training, one seed | About 0.05 | The exam reads the file, not the idea |

**Two of these are unknown, so over the line of 2 until reading 2 is in.** That is why nothing starts before it. For `wide` they stand in `../full_size/README.md`, part 3.

## 5. The other three safeguards

- **The free check before paying:** readings 1 and 2, against strangers with other sizes, four kinds of weak players and two attackers.
- **Coverage:** this job meets only `big-tree`, R4, fcpa6 and off6. Nobody there raises to 6 on purpose, and nobody weak plays. The lab and the exam cover that. **The exam has no learner in it.** So one learns against the lab's file as soon as it exists (`../learners/FILES.md`, $0), and I propose the same against the finished file, before anybody calls the hole closed.
- **The independent review:** the job stays under $10. The next tree's kit had two fresh readers, and what they found is in here. A fresh reader for what is new (sharing, one word for two trees, the numbers above) is the manager's to order.

## 6. After the training: BR6 against a file with shared lines

BR6 is the check for holes: it learns against the finished file. **Against a shared file it learns every line by itself** (`engine/crates/blueprint/src/respond.rs`), so that sharing can't hide a hole from it. That is right, but then it has 14.66 billion places to learn, not the 6.01 of the file and 1.78 times `big-tree`'s (`counts.txt`, `exact_places`; my first figure here, 13.2, was another tree's).

**The exam's program reckoned with the size of the file, 12 GB. Mended** (`br6_bytes` and `own_tree_needs` in `tools/exam/job.py`, tested, on this branch):

| BR6 against `six` | As it was | Now |
| --- | --- | --- |
| Rounds, with 1.8 billion for R+ | 3.68 billion: **too few, so a hole could have passed unseen** | **9.02 billion** |
| Rounds for each place, against `big-tree`'s | 0.41 times | **1.006 times.** Never fewer |
| Memory that it asks for before it starts | 84 GB, on a machine where it then runs out | 201 GB, so the 256 GB machine. Really used: about 140 GB (estimated from `big-tree`'s 78) |
| Stopped after | 60 minutes, before it is done | 147 minutes |

- **The number comes from the file itself.** Its header names all actions of the exact tree (73,708,595), times 200 card groups. That is 0.6% more than the engine counts, because it takes 200 groups before the flop too, where there are 169. So a slip goes to the strong side.
- **For plain files nothing changes,** not a digit: rounds, memory and time are tested against the old formula. The limit of 5 more than from R+ stays too.
- The dry run's BR6 trained exactly these situations: 383,393,056 with 5 card groups, as counted.

**What an exam for `six` costs in all (estimated):**

| | Machine | Time | Price |
| --- | --- | --- | --- |
| The exam: the file alone and with today's council, as the third exam | 128 GB, $1.53 an hour with everything | 82 minutes then | **about $2.10.** With the larger tables of the fourth exam's plan up to $4 |
| BR6 in its own tree, a job of its own | 256 GB, about $1.75 an hour | 71 to 88 minutes, and 17 for the start and the end | **about $2.60 to $3.10** |
| **Together** | | | **about $4.70 to $7,** two caps |

The exam's machine is too small for this BR6. There the exam says so on its page instead of trying, and BR6 runs as a second job, as it did for `big-tree`. **The exam needs the shared tree's engine too:** today's refuses a shared tree with limps.

## 7. What has to happen before a launch

1. Reading 2, and the form chosen by its rule.
2. The shared tree's engine on main (`claude/shared-tree-1`): without it the trainer refuses `six`, because it has limps. `wide` doesn't need it.
3. ~~The dry run~~ Passed with `six` at 07:45 UTC (`dry_run/README.md`). Once more, about an hour and $0, if the engine or the job's code changes before the launch.
4. `six` on the lab's page `trees.txt` with exactly this kit's menu: step 0 compares them.
5. The owner's yes to the cap, and to the whole price above.

`LAUNCH.md` has the steps.

## Files

| | |
| --- | --- |
| `tools/full_size/one_tree.py`, `tests/test_one_tree.py` | The config: the trees as text, the limits, the seeds |
| `form.json`, `one-tree-full.json` | The choice (empty until step 0), and the plan |
| `counts.txt`, `exact_sizes.rs` | The engine's count of the places, and the program for the tree that BR6 trains |
| `prepare.py`, `cloud-one-tree-1.env.example`, `LAUNCH.md` | The launch steps |
| `dry_run/` | The dry run and its report |

Seeds: 1,319,721 to 1,319,727 (training, four matches, fcpa6, off6), 1,319,728 the dry run, from the block `next-tree-learners` in `docs/research/seeds.json`. No judging or held-out seed is used.
