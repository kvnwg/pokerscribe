# A fresh reading of the training at 50 big blinds (30 December 2026, 10:35 UTC, $0)

**Like you're five:** we want to buy a second book for players with 50 chips. We print a cheap one ourselves first, to see whether such a book helps. I looked at the shop, the till and the printing press: all three work. But the cheap book can only show that *a* book for 50 chips helps. It can't show that the dear one is better than the cheap one. The last time we bought a finer book of the same kind, it won nothing more once our bot was thinking.

**NOT YET, for one reason: the free check's GO speaks for the free file, not for the paid one (finding 1). The same machine can answer that the same evening, for $0. Everything else is ready:** the programs lie in their places, the tests pass, the dry run has passed twice, the dry launch goes through. After that answer a yes can be carried out within minutes (`LAUNCH.md`).

I read the plan at d0411a1c0 and had no hand in it. One line of `stack-50.json` had to change (finding 2).

## The findings, by weight

### 1. Nobody asks whether the paid file beats the free one *(quality and money)*

- **What the GO compares:** `free50` with `five`, which never practised at 50. If `free50` wins there, we have a good file for 50 blinds, for nothing. That is no reason yet to buy another.
- **What the paid file has more:** the same tree, 200 card groups instead of 90, a quarter more practice. The plan guesses 0.3 to 0.7 bb/100 for it.
- **What we know about exactly that:** `four-flopturn` was `five`'s tree with finer cards and four times the practice. Alone it won +1.25 ± 0.12. With the thinking on, **-0.01 ± 0.19** (`../../exam/thinker/RESULTS_FOUR.md`). The rule made from it asks for a free pair whose lead lasts when both think, before any full-size training. Here that pair is a finer against a coarser file of one tree, not 50 against 100 blinds.
- **What it could cost:** $1.72 and an evening for nothing one can see. No strength, as long as both files are compared before one is used.
- **How to see it before paying:** the free check already has the count, as `think100` (question b): `five` against `five60`, both thinking, at 100 blinds. `five` has more over `five60` (200 groups against 60, four times the practice) than the paid file has over `free50`, so it is about a ceiling, at another depth. Today it "decides nothing". **I would let it decide:** ask the owner only if `five` is ahead of `five60` by at least 0.5 bb/100 with the thinking on, and by 2 errors. Else take `free50` and buy nothing. As planned (240 numbers) its error is about 0.7 by my estimate, too large for that bar. Four times as many bring it to about 0.35. By my guess that takes two to three hours more on the same machine, or none on a second free one.
- **How to see it after paying:** the paid file and `free50` in one chair among `mwi50` and `odd50`, 20,000 sessions each, then with the thinking, on a free machine. If the paid one isn't clearly ahead with the thinking on, `free50` goes on the shelf and into the exam.

### 2. The paid run would have failed after its first file *(money, mended)*

- **What was wrong:** after each file the job plays the chair with the exam's program, and gave it the seed 1,320,782. That program takes only the exam's own seeds, 1,316,601 to 1,316,900, and refuses any other. The 25 tests didn't see it, because their stand-in took any seed.
- **What it would have cost:** the job fails at about minute 32, is started again three times, and ends "failed" with a third of the practice done: about $0.90 to $1, no file, and a second yes to ask for.
- **How it was seen:** by the dry run, which had never been run. The real program said so at the first chair.
- **Mended:** the chair has the tuning seed 1,316,601, as the free check does it, and 1,320,782 is the number of its cards (`--stream`). The job refuses a config with another seed before anything is trained, and the stand-in now refuses what the real program refuses. `stack-50.json` and `stack-200.json` are written anew, in this line only.

### 3. The paid run's own check would let a clearly worse file through *(quality)*

- After each file the new one sits in `five`'s chair among five of `five` at 50 blinds and has to be clearly over 0. `five` is a stranger to that depth: in the lab a file that had practised there won 4.8 more. So a file that lost 1 or 2 bb/100 through some fault still passes, and the job says `DONE`.
- The first two files don't stop a mild fault either. They only stop a broken one. That is what the plan says they are for.
- **What it could cost:** a wrong file in the exam, 3 hours of 18 free machines. The exam would probably see it.
- **How to see it:** the comparison after paying in finding 1. `prepare.py result` says it in its last line, and it is `LAUNCH.md`, D5. A look for free: if the free check's `quarter` (a quarter of the practice) is also clearly ahead of `five`, then a quarter-trained file would have passed the paid run's check.

### 4. A machine that Google stops waits for the owner's Mac *(money)*

- **What ends the machine in every other case** is in the table below. After a Spot stop, or if Google's own time limit comes first, the machine is off and its disk stays: **about $1.72 a day, and no cap ends that.** Only `recover` on the Mac starts it again, and only `leftovers` finds a forgotten disk.
- `recover` is also what ends a setup that hangs, after 30 minutes. Without it that costs the whole cap.
- **How to see it:** `recover` runs in its own window from the first minute, and `leftovers` the same day (`LAUNCH.md`, B and D3).

### 5. What leaves Google's network is billed outside the cap *(money)*

- 18 free machines that each fetch the 3.6 GB file are 64 GB. At about $0.12 a GB (the list price as I remember it, not looked up) that is about $8, more than the training. With the small form, 0.24 GB, it is about $0.50.
- **How to avoid it:** only the small form leaves the bucket (`LAUNCH.md`, D4).

### 6. The memory check was too tight for the dry run *(the path, mended)*

- The dry run stopped at its first line. The job looks whether the trainer took the memory of the right tree, and allowed 1% to be missing. The edges of the arrays aren't counted, about 40 to 63 MB whatever the size. At the dry run's 2 GB that is 2%. **At the paid size it is about 0.3%, so the paid run would have passed.**
- Measured: 40 MB with 5 card groups, 51 MB with 60, 63 MB in `five`'s own training. 1% of the paid tree is 214 MB.
- `tools/full_size/job.py` now allows 100 MB or 1%, whichever is more. For every full-size tree that is the same rule as before.

### 7. Smaller things, none of them a reason to wait

- **One training, no repeat.** The luck of one was 0.1 to 0.4 in the lab. The exam judges this very file.
- **The speed was measured on one core.** A tree a third as large has more threads waiting for the same place. None of their work is lost, it only takes longer. Under 100,000 rounds a second the run ends itself; at 90,000 it would still get all its rounds, for about $2.70.
- **The paid run reads tiny bets without `tiny-first`,** the free check and our best bot with it. Both files in the chair have the same words, so it is fair. The figures can't be laid beside the free check's to the last digit.
- **The plan's page is older than the lab's count at 75 blinds** (08:00 UTC, `claude/stack-sizes-1`): the hole there is 0.7 ± 0.5 among strangers. So a file for 50 helps from about 70 downwards, as planned, and not much above.

## 1. Quality: what I looked at and found right

| | |
| --- | --- |
| **The stack** | It stands in one place, `stack_bb` in the settings, and the job refuses if the tables have another. The trainer's tree has to have exactly 1,784,165,459 numbers, else it is killed before the first round. The dry run read the stack back out of every file's header |
| **Blinds** | 0.5 and 1 everywhere; the stack is counted in big blinds |
| **Shared lines (`spr13`)** | It merges by money left against the pot, so it means the same at 50. **It merges less there than for `five`:** 1.64 lines share a number on average, 2.04 at 100 (`counts/counts.txt`). An ordinary raised pot has 8.6 pots behind, in the band from 8 to 11; at 100 it is 17.7, from 16 to 22 |
| **Bet sizes** | Nothing collapses: open 2.5, re-raise 7.5 to 15.5, fourth bet 17 to 35, all in 50. All in is a choice at every raise before the flop, from the first one on |
| **Short all-ins** | In practice everybody has 50. An all-in for 20 with a deep one behind is misread as with `five` today. The plan says so, and only the mixed table in the exam sees it |
| **Seats that folded** | Nothing hangs on the stack: which seats share a copy is told by who is still in |
| **Averaging and discounts** | The discounts end after the same share of the training, 0.318, in the same 40 steps. The first file comes before they end, as with `five`. Only the last one counts |
| **Numbers and their floor** | At half the stack and half the rounds the sums are smaller than `five`'s, so unit and floor have more room, not less |
| **409 million rounds** | 1.24 times `five`'s practice a place. Twice as many would be worth under 0.1 bb/100 by `five`'s own halves |

**What the free check can't see:** the 200 card groups and the last quarter of practice (finding 1), the council, stacks that differ at one table, a player from outside our own trainer, and BR6. The exam sees the council and the mixed stacks. Nobody sees the last two, and the plan says so of BR6.

## 2. Money

`five`'s rate is the one we paid: 129 minutes at $1.607 an hour, disk and address counted in, are $3.45, and $3.46 was paid. The new machine is the same one. Its disk is smaller, so an hour is $1.520. **Expected $1.72.**

| What happens | What ends it | About |
| --- | --- | ---: |
| All goes well | The machine deletes itself with its disk | $1.72 |
| The wrong tree | The job, minute 20 | $0.55 |
| Too slow at the start | The job, minute 25, and the uploads | $0.85 |
| Just fast enough, 90,000 a second | Nothing, it gets all its rounds | $2.70 |
| An early file is broken | The job, after minute 32 or 43 | $0.95 or $1.25 |
| The trainer hangs | The job after 15 minutes, three new tries at most | under the cap |
| It takes far too long | Training ends at minute 105, the run about 22 minutes later | $3.20 |
| The cap comes near | The supervisor, 20 minutes before it | $3.50, with uploads $4.00 at the most |
| The supervisor itself fails | Google's own limit, given at every start: what is left of $4.00 | $4.00, and then the disk |
| A Spot stop in the middle | `recover` starts the same machine, and it goes on from its last saved state. What was spent counts, and the new limit is what is left | some $0.20 to $0.50 more |

**The cap holds in every case but the disk's (finding 4).** The step that writes the settings refuses a machine over $1.50 an hour. At that price the training's last minute, its own work after it and the margin still fit (147 of 152 minutes).

## 3. The path to a launch

| | |
| --- | --- |
| **The programs** | `tools/full_size/stack_tree.py`, `stack_job.py`, their tests in `tools/full_size/tests/`, the dry run in `dry_run/`. The seeds stood in `docs/research/seeds.json` already |
| **Missing in the draft, now here** | `prepare.py` (`settings`, `sources`, `bucket`, `result`) and `LAUNCH.md`. `one_tree`'s steps don't fit: their settings hang on a form this run doesn't have, and their `result` reads matches this run doesn't play |
| **Tests** | 1,135 pass, none skipped: the kits, the going-on kit, the bigger tree's kit and the exam's. 31 of them are this kit's own. The rest of the repo's tests weren't run here |
| **`launch --dry-run`** | Goes through on this machine with made-up names and empty card files: `cap $4.00 buys about 2.6 h`, `(dry run) would have created` ... `(c4a-highcpu-64, SPOT)`. **Not tried:** the owner's Mac, the real bucket, today's price |
| **The dry run** | **Passed, 5 card groups, on the real engine under the real cloud program, the new code of finding 2 and 6 in it** (`dry_run/report-outage.json`, `report-cap.json`). First: machine 1 stopped as at a Spot stop, machine 2 with an empty disk, the last file kept from the bucket and sent at the next start, trained nothing twice. Second: the same disk with half a save on it, and a cap that comes before the last file; that file was then written at 1,013,000 of 6,000,000 rounds and the run ended whole. Both times all chairs and weak tables with 50 blinds, every sha256, every header's stack, the small form without one other number. Not run: 200 blinds |

**Still open before a launch:** this branch on main with green checks, finding 1's answer, the free check's GO, the owner's yes. From the yes to `created` it is then `LAUNCH.md`, A1 to B: about 20 minutes, half of it the upload.

## 4. What the owner has to hear before the yes

1. It costs at most $4, probably about $1.70, and it is for tables where people have about 50 blinds; at 100 blinds our bot stays exactly as it is.
2. We will have a free book for 50 blinds the same evening, and the paid one may turn out no better than that.
3. It doesn't make the bot better by itself: a free exam at 50 blinds comes after it, and it may say no.
4. Your Mac has to stay awake for about an hour and a half, or a stopped machine's disk costs about $1.70 a day until somebody looks.
