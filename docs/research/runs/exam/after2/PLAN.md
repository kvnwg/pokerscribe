# The second rented job of 25 December: three steps on one machine

**Written on 25 December 2026, before anything was launched. Nothing here adopts, drops or trains a bot.** It asks what the next training should look like, and it makes a file that fits on the owner's laptop.

| Step | The question | Minutes | Price |
| --- | --- | --- | --- |
| 1. `small` | Can our best bot's file (16.5 GB) be stored in about 1.3 GB, with not one number changed? | 5 | $0.13 |
| 2. `where` | The outside bot's file B is about 1.3 bb/100 ahead of ours head to head. In which part of the game? The lab says: three quarters of it are bet sizes that our file doesn't know | 20 | $0.51 |
| 3. `longer` | Did the second hour of our last training still help, among strangers? | 12 | $0.31 |
| The machine | Its start, the files, the build, the clean-up | 20 | $0.51 |
| **Together** | | **about 57** | **$1.45, cap $4** |

`python3 docs/research/runs/exam/after/prepare.py --job docs/research/runs/exam/after2 price` prints these figures from the switches in `steps.json`. The minutes are estimates. The runner is the first job's (`../after/PLAN.md`, "How the job works").

**Why a cap of $4:** every step may then run into its own limit and the next one still starts. If Google stops the machine, the next one takes back what is finished. Only step 1 starts over, and that costs about $0.13.

**Memory:** step 3 needs the most: seven files that all programs share, 101 GB of the machine's 134. If it gets tight, it gets slower, it doesn't break. **Disk:** about 110 GB of 200.

## How each step is read: written before the launch

### 1. `small`

**The rule is that branch's own** (`../../small_own_file/ON_THE_MACHINE.md`): the check asks every number of the old file in the new one. **One difference, and nothing is kept.** It should count 8,250,834,215 numbers.
If all are the same, the small file goes to storage as `after-big-tree-small.bps`. It is another way to store the file, not another bot, and no strength is claimed. More than 4 GB would be a surprise: then the owner decides whether he wants it.

### 2. `where`

The page, the kinds of decisions, the seeds and the reader are those of `../../outside_bot/WHERE.md`. Its three scripts run as they are, with `big-tree` and B's real file. Each prints its own reading.

| What it says | When |
| --- | --- |
| A part of the game holds a **clear** share of the lead | Over 2.5 errors away from 0 at both tables together, and the same sign at each. Else "not seen" |
| **Misreading B's sizes costs us** | What we lose less when B bets only our sizes, minus what B itself wins there, is over 2.5 errors |
| A bot that borrows B's play at some places **is out** | The attacker fcpa6 wins more from it than from ours and also more than from B, each by over 2.5 errors on the same deals |

- **One size is larger than on that page: 240,000 deals for the attacker, not 60,000.** Its lab reading came close to "out" twice, and the page asks for more deals at full size. That halves the error. The rule stays. It costs about $0.13.
- **My advice for the next tree, for the manager to take or leave:** if the sizes hold a clear share and at least half of the lead again, the next tree should learn to answer more sizes first. If they hold less than a quarter, more sizes aren't the reason, and
  the clearest street says where more card groups would go. In between, both are open.
- **Nothing is adopted.** A borrowing bot would need an exam of its own.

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
- **Seeds:** step 2 has its own (1,318,170, 1,318,172, 1,318,176 to 1,318,178, and the weak players it names on its page), step 3 has 1,316,658 from the exam's tuning range. No judging seed, no sealed people, no held-out table.

## The dry run ($0)

DRYRUN
