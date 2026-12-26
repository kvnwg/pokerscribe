# One tree, trained once at full size: the proposal ($0 so far, nothing launched)

**For the owner, in plain words (06:55 UTC, 26 December 2026). Draft: two readings are still to come, each marked below. It is due at 11:00 UTC.**

**Like you're five.** Our best bot knows only a few bet sizes. Whoever bets something else takes its money. Since yesterday we know: a bigger book of bets plays better, and we know which bets are missing. For the small foreign bets there is a free trick. For the big raises there isn't, so the bot has to learn them. So: write one book with the big raises in it, once.

**What I propose:** one training at full size, of one of two trees. The same free test decides which.

| | **`six`, if it holds in the last free test** | **`wide`, if it doesn't** |
| --- | --- | --- |
| This training | **about $5, cap $6.50** | about $6.35, cap $7.50 |
| With the exam and the check for holes | about $11 to $12 | about $12.50 to $13 |
| What speaks for it | It knows the big raises, on today's machine | **It has passed its lab test:** 1.26 ± 0.11 ahead of today's tree among strangers |
| What speaks against it | **No tree of its kind has passed a test yet.** Its smaller sister was 0.30 ± 0.14 ahead, and the rule asked for 0.35 | It doesn't know a first raise above 2.5 blinds, where half of the learner's winnings begin |

**It needs your yes, and the free test first.** If you want none of it, nothing is lost: everything up to here cost $0.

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
| **After the flop it closes for free:** the file folds less to small bets, by their price. Foreign sizes there brought the learner +257, now -19 (`../../adapting/README.md` on `claude/people-kind-1`) | Two learners |
| **Before the flop nothing free helps:** +372 instead of +488 is left with any size, all of it from the big raises | Two learners |
| **`wide` closes a part:** the learner wins 369 from it instead of 526 from today's lab file (`../learners/README.md`) | One pair of files, two learners each |

## What each more size costs

At 200 card groups, all shared, 12 bytes a number. A bet of a size is a branch in the tree, and everything after it has to be stored too.

| More size | Billion places | Memory | Which free lab run shows whether it pays | Where it stands |
| --- | --- | --- | --- | --- |
| **`rich`: re-raise of 1.25 pots, fourth bet of 1.1, five flop bets** | **5.44** | 65 GB | `rich` against today's tree, 40 minutes, four machines | **Read at 06:47 UTC: a near miss.** Strangers +0.30 ± 0.14 (0.35 asked), weak tables +0.84 ± 0.17, the attacker with many sizes wins 39 ± 5 less |
| **First raise to 6 blinds, re-raise of 2 pots** | **+0.57** | +7 GB | `six` against `wide`, 160 minutes, the same deals | **The deciding test, not read yet.** The one doubtful piece: understanding large first raises cost the outside bot's file 1.38 ± 0.09 at weak tables |
| **Together: `six`** | **6.01** | **72 GB** | | |
| A second first raise, to 2 (`six2`) | +3.68 | +44 GB, the 256 GB machine | `rich2` against `rich`, the first test | **Read: worse.** Strangers -0.49 ± 0.15, weak tables -1.59 ± 0.17 against today's tree. Dropped, for trainings of this length |
| Bet of one blind after the flop, two players | +1.79 | +21 GB | A learner against the file with the free rule | **Not needed:** the free rule closes that hole. Dropped |
| First raise to 4 instead of 6 | about twice what 6 costs | +13 GB | None planned | Left out: it leaves the raise to 6 unknown |
| One more fourth bet, 3.5 times | +0.13 | +1.6 GB | None planned | Left out |
| 1,000 card groups on the flop instead of 200 | +0.58 | +7 GB | `card-groups-again` on the waiting list | Fits. Nobody has shown that it pays |

**A large raise is cheap, a small one is dear.** After a raise to 6 the pot is big, the money is soon in, and little tree is left. After a raise to 2 a lot of play follows.

## What decides, and in which order

| | Reading | What it said, or what follows |
| --- | --- | --- |
| 1 | **Does sharing cost strength?** | **Nothing that we can see among strangers:** +0.10 ± 0.13 with the same sizes. The attacker with many sizes wins 10 ± 5 more |
| 2 | **Is `six` as good as `wide` at equal time?** 160 minutes each, on the same deals. The rule is in `../../shared_tree/DECIDE.md`: not worse among strangers, at the weak tables and against two attackers | **Yes: `six`. No: `wide`.** The test has to be of `six` itself. The plan there still says `rich6`, which has the one-blind bet on top |
| 3 | **Does the lead last when the cards get finer?** 60 card groups for `wide` and today's tree (`../longer/PLAN.md`) | At equal memory about 3 hours after its start, the whole answer after 7. **Under 0.5: I would not pay yet** |

**What I would say today:** a good bet, not a sure one. If I had to choose without reading 2, I would take `wide`: it is the only one that has passed a test. No file of any new tree has ever been trained at full size. The lab's trainings are short, and that may flatter a shared tree: its lead over today's shrank from 0.24 to 0.10 between 20 and 40 minutes, which may also be chance.

## What the whole answer costs

| | `six` | `wide` |
| --- | --- | --- |
| **This training,** estimated | about $5 | about $6.35 |
| **Its cap** | **$6.50** | **$7.50** |
| The exam, with its own cap. Only it can say whether the file is better | about $4 | about $4 |
| BR6, the check for holes, if the exam says yes, with its own cap | about $2 to $2.70 | about $2 to $2.70 |
| **Together** | **about $11 to $12** | **about $12.50 to $13** |

Spent so far of the audit's $170: about $23. Of the $30 in it for the faster trainer, the tree and one full-size training: about $6.20.

# The kit

**One word in `form.json` chooses the tree,** `six`, `six2` or `wide`, and everything that hangs on it: the menu as text, whether lines share their copies, the number of places, the machine, its memory and disk, the limits and the cap (`FORMS` in `tools/full_size/one_tree.py`). Everything else is as in the next tree's kit, which has had its dry run and two reviews (`../full_size/README.md`). With `wide` it is that kit again (tested).

**The dry run found a real fault, on its first try (06:41 UTC).** A saved state of a shared tree is worth nothing without a small file beside it, `groups.json`, and that file didn't go to the bucket. If Google had taken the machine away for good, the training would have been lost. It goes up now. **The second dry run is under way; it hasn't passed yet** (`dry_run/README.md`).

## 1. Does it fit?

| | `big-tree`, measured | `six` | `six2` | `wide` |
| --- | --- | --- | --- | --- |
| Places | 8,250,834,215 | 6,012,835,315 | 9,692,556,931 | 11,379,723,991 |
| Numbers | 99.0 GB | 72.2 GB | 116.3 GB | 136.6 GB |
| Everything, at the most (estimated) | 110.8 GB | about 86 GB | about 132 GB | about 152 GB |
| **The machine** | 128 GB | **128 GB** | **256 GB.** The smaller one has 134.8 GB: too tight | **256 GB** |
| A strategy file | 16.5 GB | 12.0 GB | 19.4 GB | 22.8 GB |
| Disk needed, of what is ordered | | 236 of 350 GB | 346 of 500 GB | 395 of 500 GB |

- **All of the memory is taken and written before the first round,** so it can't run out in the middle.
- **A trainer with another tree is stopped at its first line,** before it trains: the job knows the right number of places and compares. Tested for each form with the other forms' numbers, with `big-tree`'s, and with the same menu without sharing (13.2 billion for `six`).
- **The numbers come from the engine's own count** (`counts.txt`), and the dry run checks the same count with 5 card groups against the real trainer.
- **`six2` would need one more check before a launch:** it is the first shared tree with over 2^33 places. `wide` had that check (`../full_size/dry_run/README.md`, "The real size").

## 2. Time and price

| Minutes, estimated | `six` | `six2` | `wide` |
| --- | --- | --- | --- |
| Building, two files to fetch | 19 | 19 | 19 |
| Training: 817.75 million rounds | 100 | 125 | 98 |
| Four starts of the trainer, three files | 17 | 26 | 27 |
| Three times four matches, and the two attackers | 32 | 34 | 26 |
| The last uploads | 19 | 30 | 26 |
| **Together** | **187** | **234** | **196** |
| An hour costs, machine and disk | $1.61 | $1.94 | $1.94 |
| **Price** | **about $5.00** | about $7.60 | about $6.35 |
| **Cap** | **$6.50** | $9.00 | $7.50 |

- **Speeds against `big-tree`'s 198,613 rounds a second:** `wide` 0.70, the mean of the longer look's four pairs (0.61, 0.75, 0.74, 0.69). `rich` made 0.75, 0.75, 0.76 and 0.71 in the shared tree's test. `six` does about 7% more work a round than `rich` (measured here, 100 seconds each): 0.69. `six2` 0.55, from `rich2`'s 0.57: estimated.
- **`six`'s cap leaves 19 minutes more than it needs,** for a slow hour or a Spot stop (`wide` 7, `six2` 12). The machine's speed differs by up to 15% from hour to hour.
- **817.75 million rounds** are where `big-tree` had stopped getting better (`../../exam/after2/RESULTS.md`, part 3).

## 3. What is measured in the first minutes, and how it stops

| When | What | It ends the run if |
| --- | --- | --- |
| First line of every start | The number of places and the memory written | it isn't the form's number (99% of it, whole memory pages only) |
| Minute 12 of the training | Rounds a second | under 85,000 (`six2` 71,000, `wide` 91,000). `big-tree` made 227,144 there. Cost up to there about $1.20 (`six2` and `wide`: $1.50) |
| After 204 million rounds | Against `big-tree` in both seatings, and fcpa6 | over 3 behind, or fcpa6 wins over 8 more, errors included |
| After 409 million | The same | over 1.5 behind, or over 8 more |
| After the last file | The same, and off6 | nothing: `result` says `NO EXAM before the manager has seen this` |
| Minute 182 of the machine (`six2` 208, `wide` 168), or 22 minutes before the cap's margin | | the training ends there and the last file is written where it stands |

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
- **The independent review:** the job stays under $10. The next tree's kit had two fresh readers, and what they found is in here. A fresh reader for what is new (sharing, one word for three trees, the numbers above) is the manager's to order.

## 6. What has to happen before a launch

1. Reading 2, and the form chosen by its rule.
2. The shared tree's engine on main (`claude/shared-tree-1`): without it the trainer refuses `six`, because it has limps. `wide` doesn't need it.
3. The dry run (`dry_run/README.md`).
4. `six` on the lab's page `trees.txt` with exactly this kit's menu: step 0 compares them.
5. The owner's yes to the cap, and to the whole price above.

`LAUNCH.md` has the steps.

## Files

| | |
| --- | --- |
| `tools/full_size/one_tree.py`, `tests/test_one_tree.py` | The config: the trees as text, the limits, the seeds |
| `form.json`, `one-tree-full.json` | The choice (empty until step 0), and the plan |
| `counts.txt` | The engine's count of the places |
| `prepare.py`, `cloud-one-tree-1.env.example`, `LAUNCH.md` | The launch steps |
| `dry_run/` | The dry run and its report |

Seeds: 1,319,721 to 1,319,727 (training, four matches, fcpa6, off6), 1,319,728 the dry run, from the block `next-tree-learners` in `docs/research/seeds.json`. No judging or held-out seed is used.
