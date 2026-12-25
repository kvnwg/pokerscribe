# The second rented job of 25 December: three steps on one machine

**Written on 25 December 2026, before anything was launched. Nothing here adopts, drops or trains a bot.** It asks what the next training should look like, and it makes a file that fits on the owner's laptop.

| Step | The question | Minutes | Price |
| --- | --- | --- | --- |
| 1. `small` | Can our best bot's file (16.5 GB) be stored in about 1.3 GB, with not one number changed? | 5 | $0.13 |
| 2. `where` | The outside bot's file B is about 1.3 bb/100 ahead of ours head to head. In which part of the game? The lab says: three quarters of it are bet sizes that our file doesn't know | 40 | $1.02 |
| 3. `longer` | Did the second hour of our last training still help, among strangers? | 12 | $0.31 |
| The machine | Its start, the files, the build, the clean-up | 20 | $0.51 |
| **Together** | | **about 77** | **$1.96, cap $4** |

`python3 docs/research/runs/exam/after/prepare.py --job docs/research/runs/exam/after2 price` prints these figures from the switches in `steps.json`. The minutes are estimates. The runner is the first job's (`../after/PLAN.md`, "How the job works").

**Why a cap of $4:** every step may then run into its own limit and the next one still starts. Step 2 is the unsure one: 27 minutes if the big files cost no speed, 55 if they halve it, 75 at most. If Google stops the machine, the next one takes back
what is finished. Only step 1 starts over, and that costs about $0.13.

**Memory:** step 3 needs the most: seven files that all programs share, 101 GB of the machine's 134. If it gets tight, it gets slower, it doesn't break. **Disk:** about 115 GB of 200.

## How each step is read: written before the launch

### 1. `small`

**The rule is that branch's own** (`../../small_own_file/ON_THE_MACHINE.md`): the check asks every number of the old file in the new one. **One difference, and nothing is kept.** It should count 8,250,834,215 numbers.
If all are the same, the small file goes to storage as `after-big-tree-small.bps`. It is another way to store the file, not another bot, and no strength is claimed. More than 4 GB would be a surprise: then the owner decides whether he wants it.

### 2. `where`

**The step is its author's own** (`../../outside_bot/where/step.json`, nothing changed; a test holds that). The page `../../outside_bot/WHERE.md` has the kinds of decisions, the sizes, the seeds and the rules, all written before. Its three scripts each print their reading.

| What it says | When |
| --- | --- |
| A part of the game holds a **clear** share of the lead | Over 2.5 errors away from 0 at both tables together, and the same sign at each. Else "not seen" |
| **Misreading B's sizes costs us** | What we lose less when B bets only our sizes, minus what B itself wins there, is over 2.5 errors |
| A bot that borrows B's play at some places **is out** | The attacker fcpa6 wins more from it than from ours and also more than from B, each by over 2.5 errors on the same deals |

| What it would mean, from that page | Then |
| --- | --- |
| The misreading is most of the 1.3 | The next tree gets more sizes to answer, first at the place that the second reading names |
| It isn't | The streets' shares say where, and more sizes aren't the next thing to buy |
| A borrowing version is ahead among strong files, not behind at the weak tables, and not out | The council on a borrowing file is worth building |
| None is | That idea is closed |

**Nothing is adopted.** A borrowing bot would need an exam of its own.

### 3. `longer`

Our last training kept its file after 409, 818, 1,128 and 1,438 million rounds. The four sit in the same seat, on the same cards, at nine tables of the exam. The program and the rule come from `claude/many-cores-1` (`../../trainer_hands/full_size/longer/four_files.py`;
its page `LONGER.md` comes to main with that branch). The rule, read from top to bottom:

| "Last", "third" and "second" are the files after 1,438, 1,128 and 818 million rounds | Then |
| --- | --- |
| 1. The last file is behind the third among strangers, by two errors or more | **Don't buy** longer training. It has turned |
| 2. Last over second among strangers is +0.20 or more, and at least two errors | **Buy** the four hours |
| 3. Last over second at the three weak kinds is +0.5 or more, and at least two errors, and among strangers the last isn't two errors behind | **Buy** the four hours |
| 4. Last over second among strangers, plus two errors, is still under +0.20 | **Don't buy** |
| 5. Anything else | **Can't tell.** No money on that |

- **"Buy" only means that it may go to the owner.** Four more hours cost about $8.70 and an exam, and need his yes.
- **It is also the measure for the next training,** on whatever menu: one hour or two.
- The error is about 0.035 among strangers. A true gain of +0.30 is seen in 99 of 100 cases, one of +0.10 hardly ever says "buy".

## What could go wrong, and what isn't covered

- **No rake, six players, 100 big blinds.** Strangers are three files, one of them not ours.
- **Step 2 is about one opponent.** What beats B needn't beat people. That's why its second half also plays the weak kinds and the open recorded people.
- **Seeds:** step 2 has its own (1,318,170, 1,318,172, 1,318,176 to 1,318,178, and the open weak players 1,316,700 and 1,317,851), step 3 has 1,316,658 from the exam's tuning range. No judging seed, no sealed people, no held-out table.

## The dry run ($0, 25 December 2026, 11:57 to 12:17 UTC)

**The whole job passed,** under the real cloud supervisor on a free container with 4 threads, with a local folder in place of the storage and Python 3.11 as on the rented machine (`../after/dry_run.py --job`, commit 6031344d). `dry-run.json` has the figures.
Nothing in them says how strong or how fast anything is.

| What | How it went |
| --- | --- |
| Machine 1 | Made the small file, checked it and stored it. Then it was stopped in the middle of step 2, as Google stops a Spot machine |
| Machine 2, an empty disk | Didn't make the small file again. Took the finished part of step 2 back and went on. All its three readings came out |
| Step 3 | The nine tables with the real program, the real checks and the real rule |
| The end | Every result in storage, the page printed, the machine deleted itself |

- **Real:** the outside bot's file (28.3 GB), the small stranger's card tables, every program and script, the order of the steps.
- **Stand-ins:** `big-tree` is 4 minutes of the same trainer in the same tree. The three shorter trainings, R4 and the strangers are small files of an old lab. The tables are far fewer.
- **A first run a quarter of an hour earlier,** with step 2 in its smaller form, passed too. Both gave the same figures at the weak tables, to the last digit, though the machine was stopped at different moments.
- **What it doesn't show:** 64 threads, seven big files in memory at once, the real speed, Google itself. And the training's record on the Mac: the checksums of the three shorter trainings come from there at the launch, and a wrong or missing record is refused (tested).
