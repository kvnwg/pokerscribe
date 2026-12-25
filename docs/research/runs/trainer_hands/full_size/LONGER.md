# Going on: four more hours of the same training (for the owner's decision; nothing is launched)

**In plain words: don't buy it.** Our best bot's file, `big-tree`, practised for two hours. This would let the same file practise for four hours more, from exactly where it stopped. **It costs about $8.70, never more than $9.95, and then an exam ($2 to $4).** But the file's own test games say that it stopped getting visibly better after its
first hour. My best guess for four more hours is **+0.15 bb/100, somewhere between 0 and +0.3**. Our exam can't see that little.

> **Don't buy. The longer file would pass its exam with a chance of about 3 in 100. For an even chance it would have to be +0.44 better among strong files, three times my best guess.** The money is better kept for a training on another menu.

**Only one thing would change that:** if the second hour did help after all, and we just couldn't see it. Four files that we already have can tell, in about 12 minutes, for about $0.45 as a step of a rented job that runs anyway. **If the file of the second hour is at least 0.20 ahead of the first hour's among strangers, or at least 0.5 at
the weak tables, ask again** (the whole rule is below). That step is worth its price in any case: it says whether the next training, on whatever menu, needs two hours or one. An hour costs $1.56.

**What can go wrong if we buy anyway:** the gain is about nothing, or too small to prove. And it won't bring us level with the outside bot: there we are 1.3 behind, and the bigger tree with its training brought us only 0.24 ± 0.15 closer.

**What is ready:** the job, its config, the launch steps and their tests; the dry run on the real engine under the real cloud supervisor, passed three ways (`longer/dry_run/`); the nine tables as one program; and the lab's word that going on loses nothing (part 3). The lab's attacker finds no more in a file that went on (part 7). **What is missing:**
one more fresh look at the last changes before any launch. Everything on this page that says "expected" is an estimate.

**Keep until the owner has answered:** the first run's last checkpoint (99 GB, about $2 a month), its `log.jsonl` and all four of its strategy files. Without the checkpoint the first two hours would have to be paid again.

## Could the exam see it? Hardly

`big-tree` is today's best since 25 December (the owner's choice, pull request 392), so a longer file is compared with it and no longer with R4. The exam asks for 2.5 errors in each of two tests, and its error for such a lead among strong files is 0.143 a test. Made-up exams, judged by the exam's own reader (`python3 longer/chances.py`):

| The longer file's true lead over `big-tree`, among strong files | Adopted at today's size (15,000 sessions a table) | With four times the sessions there |
| --- | --- | --- |
| +0.10 | 0.00 | 0.02 |
| **+0.15, my best guess** | **0.01** | **0.12** |
| +0.20 | 0.02 | 0.38 |
| +0.30, the top of my range | 0.12 | 0.90 |
| +0.40 | 0.38 | 0.98 |
| **+0.44** | **0.51** | 0.98 |
| +0.50 | 0.70 | 0.98 |
| Anything from 0 to +0.3, all equally likely | 0.03 | 0.29 |

- **At the weak tables** it would need about +0.5 for an even chance (0.47 at +0.5, 0.73 at +0.6). Nothing says that more training brings that (part 6).
- **What these chances assume:** two files of one training differ as much from deal to deal as `big-tree` and R4 do. If they differ a third less, the chance is 0.03 at +0.15 and 0.54 at +0.3. That changes nothing in the advice. The attackers are taken to find no more than in `big-tree`.
- **A trap: the longer file with the council on top would pass, and it would mean nothing.** New files are compared with the plain `big-tree`. The council alone brings +12.8 at the weak tables, so any file with it "clearly wins" there. Whether longer training helps can only be read on the plain file.

## Before any money: did the second hour still help? (one step of another rented job, about $0.45)

**The four files of the first run sit in the same seat, on the same cards, at nine tables of the exam.** No R4: the files are compared with each other. Nothing is adopted by it.

### The rule, written before anybody plays

"Last", "third" and "second" are the files after 1,438, 1,128 and 818 million rounds. Among strangers a difference is the mean of both seatings at the three strangers. Errors are the figure's own.

| Read in this order | Then |
| --- | --- |
| 1. The last file is behind the third among strangers, by two errors or more | **Don't buy.** It has turned, and going on would start from a worse file |
| 2. Last over second among strangers is **+0.20 or more**, and at least two errors | **Buy the four hours** |
| 3. Last over second at the three weak kinds is **+0.5 or more**, and at least two errors, and among strangers the last isn't two errors behind the second | **Buy the four hours** |
| 4. Last over second among strangers, plus two errors, is still under +0.20 | **Don't buy** |
| 5. Anything else: about +0.13 to +0.20 | **Can't tell.** No money on that. Play the nine tables once more on the second seed and read both together, or leave it |

- **Why +0.20.** Four more hours bring about 1.2 times what the step from the second file to the last one brought (0.9 to 2.0 times, by how fast the gain fades). So +0.20 means about +0.24. **An exam with four times today's sessions among strong files then passes it with chance 0.64.** So "buy" always means: with that bigger exam, about 5 minutes
  longer, its size fixed before the new file is played. With today's size the chance would be 0.04, and the line would have to be +0.37.
- **Why +0.5 at the weak tables.** It means about +0.6 from the four hours, and today's exam passes that with chance 0.73. Nothing says that it is likely: R4 over R+, four times the training, was +0.4, +2.4 and -0.5 at the three kinds, and in the small lab more training gave +5.2 ± 0.5, nearly all from made-up players.
- **Why the third file only has a veto.** From the third to the last is a third of a doubling. Training alone would bring about +0.1 there, too little to decide anything.

| If the truth, last over second among strangers, is | It says "buy" | "don't" | "can't tell" |
| --- | --- | --- | --- |
| 0: flat | under 0.01 | 0.99 | under 0.01 |
| +0.10 | under 0.01 | 0.80 | 0.20 |
| +0.20 | 0.50 | 0.02 | 0.48 |
| +0.30, what training alone should bring | 0.99 | under 0.01 | under 0.01 |

(The error is about 0.035, from the exam's own spread of a session. Case 3 isn't counted here.)

### The nine matches

`longer/four_files.py` plays them, keeps what is done, and prints the table and the rule's word. It uses the exam's own program, `exam play`, 300 hands a session.

| Tables | Which | Sessions a table | `--stream` |
| --- | --- | --- | --- |
| Each file alone among five strangers, `strong:` | small stranger, second stranger, outside bot | 240,000 | 0, 1, 2 |
| One stranger alone among five of each file, `lone:` | the same three | 240,000 | 3, 4, 5 |
| Each file at the weak tables | `formula`, `amateur`, `learned` | 120,000 | 6, 7, 8 |

```
python3 docs/research/runs/trainer_hands/full_size/longer/four_files.py commands EXAM AGENTS.json 64        # shows the nine commands
python3 docs/research/runs/trainer_hands/full_size/longer/four_files.py play     EXAM AGENTS.json OUT 64    # plays what isn't in OUT yet, five at a time
python3 docs/research/runs/trainer_hands/full_size/longer/four_files.py answer   OUT                        # the figures and the word
SECOND=1 python3 .../four_files.py play EXAM AGENTS.json OUT2 64                                            # only after a "can't tell"
python3 .../four_files.py answer OUT OUT2
```

`EXAM` is the built program (`cargo build --release -p exam`). `AGENTS.json`, with the machine's own paths:

```
{"files": ["blueprint:/data/hands-file-408750000.bps?tables=/data/k200&read=never-all-in+near-all-in&map=1",
           "blueprint:/data/hands-file-817750000.bps?tables=...", "blueprint:/data/hands-file-1128250000.bps?tables=...", "blueprint:/data/hands-file-1438500000.bps?tables=..."],
 "strangers": {"small": "blueprint:/data/exam-small.bps?tables=...", "second": "blueprint:/data/second.bps?tables=/data/k200-second&read=...&map=1", "bot": "plcp:/data/b-small.plcp?tables=/data/buckets-200"}}
```

| | |
| --- | --- |
| How each file is seated | Exactly as in the exam that ran today: same reading rules, same card tables. Copy its agent strings and change only the path |
| Seeds | **1,316,658.** For a repeat 1,316,680. Both are from the exam's tuning range, because the program takes no others, and nobody else uses them |
| Memory | The four files 66 GB, the two strangers 12, the outside bot 28 in its own form or **4.2 in the small one** (`../../outside_bot/SMALL.md`, the same answers). So **82 GB, or 106 in the worst case, of 134.** `map=1` lets the five programs share them |
| Time on 64 cores | 7.2 million sessions at the exam's 10,000 to 13,000 a second: **10 to 12 minutes.** Fetching the files 5 or so |
| Price | **About $0.45** as a step of a job that runs anyway. As a run of its own about $0.90 |
| Another job calls it | `from ... import play, load, answer`, or the three commands. A Spot stop loses at most the five tables that were being played |
| What it needs from this branch | Only `longer/four_files.py` and `tools/going_on/tests/test_four_files.py`. No engine change: main's `exam` program does it |

**What has been tried:** the whole path on the exam's stand-in program: all the rule's words, a stop in the middle, a repeat read together with the first. And all nine tables with the real program and four small six-player files of one training, 60 and 30 sessions a table: 13 seconds, no illegal move, and the spread of a session is the one assumed above. **Not tried:** the outside bot in its small form at these tables, and the full-size files.

## Flat, or only blind? What is known at $0

**What the first run says about itself** (measured, 25 December). Half of the difference between the new file alone among five R4 and R4 alone among five of it, bb/100. Fresh deals for each file, so nothing cancels between them:

| Rounds | Beside R4 | Since the file before |
| --- | --- | --- |
| 409 million | +0.40 ± 0.14 | |
| **818 million** | **+0.76 ± 0.14** | +0.36 ± 0.20 |
| 1,128 million | +0.57 ± 0.14 | -0.19 ± 0.20 |
| 1,438 million, the last | +0.64 ± 0.14 | +0.07 ± 0.20 |

**From the second file on the curve is flat: -0.12 ± 0.20 to the end.** By training alone that stretch should have brought +0.23 to +0.38 (`longer/length.py`). So it is 1.8 to 2.5 errors short. That is a warning and no proof. Two readings are left: it is flat for everybody, or it is only flat beside R4, which has our card groups and so
misreads the same hands.

**What the exam says** (the last file over R4 on the same cards, bb/100, both tests together; the plain file without the council; `../../exam/next/RESULTS.md`, pull request 392):

| Table | Ours alone among five | One of them among five of ours (less is better) | Both seatings together |
| --- | --- | --- | --- |
| R4 | +0.87 ± 0.20 | -0.51 ± 0.21 | **+0.69 ± 0.15** |
| Small stranger | +0.28 ± 0.20 | -0.26 ± 0.21 | +0.27 ± 0.15 |
| Second stranger | +0.61 ± 0.20 | -0.42 ± 0.21 | +0.52 ± 0.15 |
| Outside bot | +0.28 ± 0.21 | -0.19 ± 0.21 | +0.24 ± 0.15 |
| **The three strangers** | | | **+0.34 ± 0.08** |

- **The exam agrees with the run's own match:** +0.69 ± 0.15 beside R4 there, +0.64 ± 0.14 here.
- **Among strangers the gain is half as big.** So a match beside R4 doesn't show too little. If anything it shows too much. **That speaks against "blind".** R4 over R+ was the same: +1.42 ± 0.20 beside R+ itself and +1.00 ± 0.12 among three strangers.
- **It doesn't settle it.** This is the whole way from R4 to the last file, a bigger tree and another trainer in one. The second hour alone could still be different. Only the four files at one table can say that.
- The lab asks the same with real cards (question 6 in `longer/README.md`). Not read yet, and no longer needed for the advice.

## The other way to spend it: a new training on another menu

| | **Four more hours of this file** | **A new two-hour training on another menu** |
| --- | --- | --- |
| Price | $8.66, cap $9.95, and an exam ($3.30) | About $4.20 to $6.15, as this file's own training, and an exam ($3.30) |
| What it brings among strangers | +0.15, 0 to +0.3 | **Nobody knows yet.** At best what the menu costs us against the outside bot, up to 1.3 at its table. It can be nothing, or less than nothing |
| Luck of one training | None: it keeps this file's | Two trainings of one recipe differ by 0.3 to 0.5. So one training can't prove a small gain |
| Can it close the gap to the outside bot? Head to head we are 1.28 ± 0.22 behind (1.29 ± 0.32 and 1.27 ± 0.31, by seating) | **No.** That would take eight times the best guess | Only if the menu is the reason. Another session looks for that at $0 (`../../outside_bot/WHERE.md`, on `claude/where-b-leads-1`) |
| Ready? | Yes, after one more fresh look at the last changes | No: a menu, its tree in 128 GB, a lab check at $0, a config, a dry run |

**What that session's answer would mean here** (written before there is one; nothing of it is read yet):

| If the outside bot's lead comes from | Then |
| --- | --- |
| Bets of a size that our menu doesn't have, theirs or ours | The menu. More training of this file can't mend it |
| Before the flop | Probably the menu there (which raises and limps exist): no reason for more training. Those are the decisions that a training has seen most often |
| The turn and the river, in pots with bets of our own sizes | The one answer that speaks for more training: those decisions are seen most rarely. It would fit card groups that are too coarse just as well |
| Everywhere a little | No answer. Then the nine tables decide alone |

**My advice, in this order:**

1. **Wait for the answer about the outside bot's lead ($0),** and play the nine tables as a step of the next rented job ($0.45).
2. **If the menu is the reason: the new menu first.** More training of this file would be more training of the wrong tree. This kit isn't lost then: it goes on from any checkpoint of the new trainer, so the longer training is better bought for the tree that stays. (Its checkpoint must be kept, as now.)
3. **If the menu isn't the reason, and the nine tables say "buy": the four hours, with the bigger exam.**
4. **If neither: neither.**

## 1. Is there room for the numbers? Yes

Regrets are whole numbers with a largest value. At today's 100 units a big blind that is 21.5 million big blinds. **The first run's largest regret ended at 7.5% of that, and nothing was cut off** (measured, after 1,438 million rounds). It was 2.5% after 409 million. From there (estimated, `longer/length.py`):

| If it grows | At the end of this run, in the old unit | In the new unit |
| --- | --- | --- |
| 1.5 times a doubling, as in `../../fast_trainer/full_size/ceiling/` | 14% | **4%** |
| 1.7 times, as in the lab once the discounts had ended | 17% | **4%** |
| 1.8 times, as in this very run from 409 million on | 20% | **5%** |
| In a straight line, the worst case | 25% | **6%** |

**So the old unit would do. The run still goes on at 25 units a big blind, which leaves four times the room**, because that makes room for a lower floor (part 2). The lab says what it costs (part 3).

- **How it is done:** the engine reads the first run's checkpoint only if it stands at exactly the round and the settings that the config names. Then it turns every regret into the new unit once, rounded to the nearest. Later starts find the new unit and
  change nothing (`goes_on_from`, `engine/crates/blueprint/README.md`).
- **Nothing else changes but the floor:** the same seed, tree, 200 card groups, 128 hands a deal, 62 threads. The strategy's own sums are floating-point numbers and have room anyway.
- **If the first run did cut numbers off at the top**, `prepare.py numbers` says `ASK THE OWNER FIRST`: going on doesn't mend those.

## 2. The floor: harmless in the first run, lowered for the longer one

**No regret may fall below 3.1 million big blinds under zero. All our trainers have had this floor.** It lets a bad action come back sooner than it should. That costs nothing while the floor is well past the largest regret, and it costs strength once it isn't:

- **In the toy game** (measured, `longer/README.md`): a floor three times as far down as the largest regret costs nothing. One just as far makes play 10% worse, one at half of it 19%, one at a quarter 28%, about what 0.7 of a doubling of the training is worth. It doesn't fade with length. Lowering it after a third of the
  training mends most of that.
- **With real cards, three players** (measured): a training whose floor sat at half of its largest regret came out **0.33 ± 0.03 bb/100 weaker** than the same training with the floor out of reach, 0.34 and 0.32 in the two trainings. There that is worth about a third of a doubling. It doesn't fade: after three times the training the loss is still 0.33 ± 0.02. **Lowering the floor after the first third wins 0.22 ± 0.02 of it back** and leaves 0.10 ± 0.02. What a floor as near as expected here costs isn't read yet.
- **In the first run it did little or no harm:** at its end the floor was 1.9 times as far down as the largest regret, and further down before that. **An earlier version of this page said that its file probably loses 0.05 to 0.1 to it. That was wrong:** it rested on the old guess for the largest regret.
- **After four more hours it would be at 0.6 to 1.0 times the largest regret**, where it does cost. **So this run lowers it to 80 million**, which the new unit has room for: 15 to 26 times the largest regret expected. It costs nothing.
- `prepare.py numbers` and every file's line of `result` say how many numbers sit at the floor.

## 3. Is going on as good as planning it that long?

**In the toy game, yes** (measured, 16 seeds a way): a training that went on after a third of its length ended as close to perfect play as one planned for all of it (0.0003 ± 0.0002 closer), at a quarter of the units too. Discounts that start again for a while change nothing, and
discounts that run on for long make it worse. So they stay off.

**With real cards, yes** (measured, three players, all 200 card groups, two trainings a way, 400,000 deals a file on the same cards, among strangers; the rule was written first, `longer/README.md`):

| After 27 million rounds, which stand for this run's end | bb/100 |
| --- | --- |
| Went on at 25 units, less planned that long from the start | **-0.03 ± 0.02**: no loss seen, at most about 0.07 |
| Went on at 25 units, less went on at 100 | **+0.01 ± 0.02**: the unit costs nothing |
| For scale, the last doubling of the training | +0.61 ± 0.02 |

What the lab can't show: six players, 62 threads, the bigger tree.

## 4. Copies or patient locks? Copies

**My word: the copies stay, merged every 64 rounds.**

- **Speed is what the money buys, and the copies are steady.** On the 64 cores they did 224,000 to 230,000 rounds a second in every warm stretch. Patient locks alone did 192,000 once and 264,000 once, and nobody knows why. Over four hours that
  gap is worth 0.1 bb/100 either way, and a jam like the first start's (37,000) would cost the run.
- **The lag fades with length.** A thread's copies lack up to 4,000 rounds of the others' work. What that costs falls with the number of times the busiest rows have changed (`../../many_cores/README.md`): this run adds about 800,000 changes to the first
  one's 400,000. Expected cost: under 0.01.
- **Patient locks have never been timed from a start on a loaded checkpoint.** The kit would be testing them with the owner's money.

**The rule for a run that merely gets slower: it loses rounds, never money.** Each file's length is fixed from the clock of the stretch before it, so 80 minutes stay 80 minutes. A stretch that takes a quarter more than its time is told to save, and its file is
written right there. Under **110,000 rounds a second**, half of the first run's speed, at the start or over a whole stretch, the run ends by itself. Why half: at half the speed the four hours still bring two thirds of the gain, below that the price of the rest
isn't worth it.

## 5. Length and price

**240 minutes of training, three files after 80, 160 and 240 minutes, about 333 minutes in all, $8.66. Cap $9.95.** (`python3 longer/length.py`, estimated.)

| Hours of training | Rounds in all | Gain over the first run's file, by training alone | By that run's own curve beside R4 | The whole run | Price |
| --- | --- | --- | --- | --- | --- |
| 2 | 2.9 billion | +0.17 to +0.34 | +0.07 ± 0.05 | 213 min | $5.54 |
| 3 | 3.6 billion | +0.21 to +0.42 | +0.08 ± 0.07 | 273 min | $7.10 |
| **4** | **4.3 billion** | **+0.23 to +0.47** | **+0.10 ± 0.08** | **333 min** | **$8.66** |
| 5 | 5.0 billion | +0.25 to +0.52 | +0.11 ± 0.08 | 393 min | $10.22 |

- **The first two hours bring about three quarters of the gain.** Each hour after them costs $1.56 for 0.01 to 0.07. Two hours are the best value, four are the strongest file under $10. The kit does four, because a second launch for the rest would cost its $2.40 of fixed time again. **Two or three hours are
  a small change, if the owner prefers them.**
- **The rounds are counted at 200,000 a second**, what the first run did with its saves and exports. Warm it did 227,000.
- **Under $10 is honest, but only just.** The four hours leave 37 minutes to lose before the training is stopped, 30 minutes before the cap. A Spot stop costs 6 to 40. If the bucket is as slow downwards as it is upwards (75 MB/s), 25 minutes are left.
- **Time lost to stops shortens the last stretch, so its file isn't lost.** All training ends by the machine's 318th minute. 40 minutes lost cost about 0.02 bb/100. If not even ten minutes of training fit any more, the run ends with the files it has.
- **Above $1.52 an hour for the machine there is no launch** (it is $1.45 on the price page): the plan wouldn't fit under its cap.
- **Where the other 93 minutes go:** 15 to start and build, 16 to fetch the checkpoint and two files (122 GB, not measured at this size), 10 to read the checkpoint again at four starts, 10 to write and check three files, 25 of matches, 17 for the last uploads.
- **A file every hour doesn't fit.** Google allows this project 500 GB of disk. Four checkpoints' room, three new files, the first run's file and R4 need 498. So three files, not four.

**What each file is asked.** It plays R4 (2 million deals in both seatings) and the file that this run started from (4 million in both). All three files play the same deals.

| When | The run ends if | Spent by then |
| --- | --- | --- |
| 12 minutes in | Under 110,000 rounds a second | $1.74 |
| The first file, 80 minutes | It is clearly behind the file it started from (2.5 errors): something is broken. Or the stretch was under 110,000 | $3.76 |
| The second file, 160 minutes | It is less than 0.05 ahead of the file it started from. Or under 110,000 | $6.21 |

**Why not "stop if an hour brings nothing":** matches that cost 8 minutes have an error of about 0.1, and no hour is expected to bring much more than that. After two files it works, roughly: a run that has brought nothing is stopped with chance 0.68, one that has truly brought 0.1 with 0.3, 0.2 with 0.08 and 0.3 with 0.01.
A wrong stop saves $2.45 and loses 0.02 to 0.07. A stop keeps the files. Whether one of them sits an exam is then the owner's word.

## 6. What it should bring, and how sure that is

**Two estimates that disagree, both for four more hours:**

| | Bb/100 over the first run's last file |
| --- | --- |
| **By training alone:** the curve from R+ to R4 at full size | +0.23 to +0.37 |
| By training alone: the lab's table (`../../trainer_length/README.md`), cut to the 0.46 of it that the step from R+ to R4 brought at full size | +0.35 to +0.47 |
| **By the first run's own four files beside R4**, if each doubling is worth 0.65 of the one before, as in the lab | **+0.10 ± 0.08** |
| The same, if a doubling is always worth as much as the last (the best case) | +0.19 ± 0.16 |
| **Both together, my best guess** | **+0.15, 0 to +0.3** |

- **From which file on is it flat? From the second one, 818 million rounds, one hour in.** But four files with ± 0.14 each can't say it sharply: a curve that still rises fits them as well as a flat one (misfit 1.9 to 2.1, where 2 is usual).
- **The first hour did more than planned.** The plan expected 0.0 to +0.2 over R4 at the end, and the second file already stood at +0.76 ± 0.14. So a round of the new trainer teaches more than we had assumed, or the bigger tree itself is worth something beside R4. If the file is that far along, there is less left to learn, which fits a curve
  that goes flat.
- **Both estimates are for a match beside a file with our own card groups, or lean on one.** Among strangers the last file's lead over R4 was half as big (above). So the true gain there may be nearer the lower end.

**What this leaves out, and it is more than the gain:**

- **The limps cost less than feared.** I had expected this file to be about 1 behind R4 at the outside bot's table, as L4096 was. The exam says +0.24 ± 0.15 ahead. So that is no reason to train longer any more.
- **The luck of one training**, 0.3 to 0.5. Going on keeps the first run's luck, good or bad. It doesn't draw again.
- **The weak tables:** the last file is +2.44 ± 0.13 over R4 there. Most of that is probably the tree with its limps, and nothing says how much more training adds. The nine tables ask it.

**How sure:** that four more hours help at all, about 9 in 10. That they bring at least 0.2: about 1 in 4 today, and about 2 in 3 after a "buy" from the nine tables. These are my judgement, not sums.

## 7. Does a file that went on give an attacker more?

**Why it's asked:** another session found that fcpa6 wins far more from a file that was trained on, +18.0 ± 1.2 after 1.5 million further rounds and +9.6 ± 1.2 after 4.5 million, while the file got stronger among strangers (`../train_on/README.md`). The exam reads the attackers against R+ and refuses a file from
which fcpa6 wins 10 more, error included. **That way of going on isn't ours:** it scaled old numbers by 14 and let the old average count a thousandth. Ours keeps the whole checkpoint, and the average counts in full. That is a reason, not a test.

**The test ($0, three players, real cards):** fcpa6 against the file before, the files that went on and one planned that long from the start, on the same deals. The rule was written first (rule 5 in `longer/README.md`). **Read on 25 December, 11:13 UTC: no price.** It wins 0.89 ± 0.74 *less* from the files that went on than from the file before them, 2.40 ± 0.73 less than from one planned that long, and as much as before soon after going on (+0.03 ± 0.66).

**What is known at full size:** four times the training brought no price. fcpa6 won 2.58 ± 2.50 less from R4 than from R+ (`../../exam/first/RESULTS.md`).

## The four safeguards

**1. Trade-offs.** None is expected to cost more than 0.5 bb/100. One cost is unknown, so it is the owner's to accept.

| Choice | Possible cost, bb/100 | Who would see it |
| --- | --- | --- |
| 25 units a big blind, not 100 | None seen: +0.01 ± 0.02 in the lab | The lab, then the first file's match against its start |
| Discounts that were made for two hours | None seen: -0.03 ± 0.02 in the lab, at most about 0.07 | The lab only |
| A floor of 80 million, not 3.1 | None, a gain: +0.22 ± 0.02 in the lab where the old floor was near | The lab, then the first file's match against its start |
| Going on from a file, not planning it that long: the attacker | None seen: fcpa6 -0.89 ± 0.74 against the file before | The lab, then the exam's attackers |
| Four hours, not six | 0.01 to 0.09 (estimated) | Nobody. Six hours cost $11.80 |
| Three files, not one an hour | No strength. A run that brings nothing ends up to 80 minutes later, about $2 | The bill |
| The stop at the second file | 0.02 to 0.07 if it is wrong, with chance 0.01 to 0.3 | Nobody |
| Less time in the last stretch after Spot stops | About 0.02 for 40 minutes lost | The clock in the results |
| Copies, not patient locks | Under 0.01 (estimated), 0.1 if the lab's rest of 0.10 ± 0.06 stays for good | `../../many_cores/README.md` |
| **One training, not two** | **Unknown which way:** two files of one recipe differ by 0.3 to 0.5 | Nobody. A second training costs as much again |
| Those of the first run's plan (tree, 200 groups, one raise size in the attacker) | As written there (`PLAN.md`) | The exam |

**2. The free check:** the lab at three players and 200 card groups (`longer/README.md`), the toy game, and the first file itself, which has sat a full exam: against R4 on the same cards +0.51 ± 0.10 at the strong tables, +2.44 ± 0.13 at the weak ones, no attacker's limit broken.

**3. Coverage:** the job meets only R4 and its own first file, both with our card groups. So its figures say "more of the same training helps" and never "stronger". Strangers, weak players, attackers and bets off the menu are met in the exam, not here.

**4. The independent review:** the run alone stays under $10. With its exam (about $3.30, cap $4) it comes to about $14 in caps. A fresh session was given only the plan and the code: "launch after fixes, not as it is". Its twelve findings and the answers are in `longer/REVIEW.md`. It didn't see the floor's change in code, only heard of
it, and it ran no engine tests. **So the changes since then (the floor, the clock that ends the training in time, the nine tables) need one more fresh look before any launch.**

**The audit's money:** the trainer has used about $6.20 of its $30 (about $2 before, $4.20 for the first two hours). With the nine tables ($0.45) and this run at most $16.60.

## If it ever ends with "buy": where the new file is written down

The exam's kit knows one new file by name, `../../exam/next/file.json`, and that is `big-tree` for good: today's best is found there (`BEST` in `tools/exam/make_config.py`). `prepare.py file` refuses to write over it, which is right. So the longer file gets **a folder of its own beside it, for example `../../exam/longer/`**, with its own
`file.json`, plan, judging seeds and run name, and with a copy of `prepare.py` whose lines at the top name the new file (`NAME`), the run that trained it (`TRAININGS`: `longer-1`) and the seed. `tools/exam/make_config.py` then reads both `file.json` (`NEXT` becomes a list, and `our_files` goes through it), so that `big-tree` stays as
today's best and the new one is the version. The size of the exam among strong files (`FULL`) is set there for that exam alone. That is a small change with a test, on a branch, before any launch. None of it is written.

## Launch

`longer/LAUNCH.md`. Not before the next exam has ended and been read: this kit changes the engine, and that exam refuses a checkout with another one. And not beside an exam: both need the 64 cores.

Seeds: the training goes on with the first run's own (1,317,451). The nine tables have two of the exam's tuning seeds, 1,316,658 and, for a repeat, 1,316,680. Matches 1,317,833 to 1,317,836, the lab's attacker 1,317,831, tests and dry runs 1,317,837 to 1,317,840 (`docs/research/seeds.json`, "many-cores"). The held-out tables and judging seeds are never used.
