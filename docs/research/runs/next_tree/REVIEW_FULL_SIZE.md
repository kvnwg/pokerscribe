# A fresh reader's review of the next tree's full-size kit

**Serious: fix points 1 and 2 before any money is spent, and don't merge this branch before the fourth exam has started (point 3).** Both fixes are small. The config, the memory and the disk are fine.

Read on 25 December 2026 by a session that has not worked on the kit, first at `ec85691c9` of `claude/many-cores-1`, then again at **`56b18a715` (15:15 UTC)**. The lab's branch is `claude/next-tree-1`. Nothing there was changed. $0. The kit's own dry run was not there yet.

**What changed between the two:** the kit's own reader (`full_size/REVIEW.md`) found the second start of point 1 too, and half of that point is settled. It also found something that I had missed: off6 wasn't told whose cards to play before the flop, and every good run would have ended as "failed". That is fixed.

File and line are those of `56b18a715`. "Counted" means worked out from the code or a file. "Estimated" means a sum with guesses in it: the minutes come from the kit's own test (`tools/full_size/tests/test_next_tree.py`), with uploads at 75 MB a second.

## In short

| | What can go wrong | How bad | What settles it |
| --- | --- | --- | --- |
| **1** | After a training that runs into its time limit, the last results can stay on a stopped machine | **Serious.** About one run in three gets there (my guess), and not all of those lose something | Two small changes, $0 |
| **2** | Hours of waiting after a Spot stop use up the cap, and the job doesn't know | **Serious, but rare** | The first of the same two changes |
| **3** | Merging this branch stops the fourth exam's launch. And the lab's branch doesn't merge by itself | **Serious for the exam**, not for this run | Start the exam first, or one free check. For `wide`, one text file of the lab is enough |
| 4 | The matches beside the training don't answer the question. The dearest part of the tree is met by nobody | The run can look good or bad for no reason | Read it as a check for breakage only |
| 5 | The exam and BR6 come on top: about $4 and $2.50 | Money that the page doesn't name | Say it before the yes |
| 6 | The speed on 64 cores is a guess | $1.80 to $2 lost if it is wrong | A free look exists only in part |
| 7 | The length is chosen before the answer about longer training is read | $2 | It is played already, it only has to be read |
| 8 | A save was never timed on the real disk | Up to 50 minutes of training at a Spot stop | One look at minute 37 |
| 9 | Nothing checks that the file holds the menu that was asked for | Small | One line in the job |
| 10 | The dry run tries another stop than the real one | Small | One more turn of the dry run |

## 1. The last results of a run that is cut off can be lost

**When a run is cut off.** All training ends at machine minute 229 (`long`) or 168 (`short`) (`tools/full_size/next_tree.py` 37 and 38). A run gets there if it is slower than about 141,000 rounds a second (`short`: 125,000), saves counted in, or if Spot stops cost it more than about 14 minutes (`short`: 20) at the expected 153,000 (estimated).

**What is settled at `56b18a715`.** After the cut come a save, a second start of the trainer, the file, the matches and two attackers: about 20 minutes. The kit's test counts them now, and the dearest machine that may be launched costs $1.74 an hour. So the last looks fit, with 5 minutes to spare for `long` and 3 for `short` at today's price, and with nothing to spare at $1.74.

**What isn't: the uploads after them.** The cut leaves two states of the training (checkpoints) of 137 GB each to send, 30 minutes for one. The test counts one (`test_next_tree.py`, `160e9`). The small results go up only after both (`tools/cloud/supervisor.py` 1595 to 1625, called at 1943). They hold every figure of the last file.

| Machine minute | `long` | `short` |
| --- | --- | --- |
| The job is done | 249 | 189 |
| **The small results are out** | **267 to 297** | **226 to 238** |
| Google stops the machine, at today's price | 294 | 232 |
| The same at $1.74 an hour | 290 | 229 |
| With change 2 below, the small results are out by | 281 | 221 |

I tried 446 mixes of speed and Spot stops that are cut off. At today's price about one in thirteen loses its last results. At $1.74 it is four in ten for `long` and nearly every one for `short` (estimated, my own model of the end).

**What we lose then.** The last file is in the bucket, but not its readings. The machine stands still with its disk: about $5.40 a day, and its 500 GB block every other rented job. `recover` starts nothing any more ("the budget is spent"). `LAUNCH.md` step 7 says so now.

**A second way to lose them, in the same runs:** if uploads run under 51 MB a second, the last state alone takes longer than the 45 minutes allowed (`FINAL_UPLOAD_SECONDS`). Then the small results are skipped, and the machine deletes itself with them on it (supervisor 1612 to 1625 and `_finish`). It says so only in its log. 75 MB a second was measured once.

**What settles it, both together:**

1. **The job asks the supervisor when the cap stops it.** `beat()` (`tools/going_on/job.py` 134 to 141) returns the smaller of its own time left and `PSCLOUD_STOP_AT` minus 22 minutes. The supervisor already hands that number over (1005 to 1011 and 1739), and only the exam uses it so far. At today's price nothing changes. At a dearer price or after a wait (point 2) the training ends a little earlier, by itself.
2. **The small results go up before the last state.** They take seconds. Either in `flush_checkpoints`, or the job deletes its last state when the run has ended well. The second also saves about 28 minutes, $0.90, in every normal run. Its price: nobody can train this file further from that state.

With both, none of over 4,000 mixes loses a result, waits of up to four hours included (estimated).

## 2. Waiting costs money that the job doesn't see

`end_by` counts only the minutes in which a machine is up. The cap also counts the disk while the machine is gone: $0.22 an hour (`supervisor.py` 703 to 722). So each hour of waiting for a Spot machine, or with the Mac asleep and `recover` not running, moves the cap's stop 7 minutes earlier.

| Waited, at today's price, in a run that is cut off (estimated) | `long` | `short` |
| --- | --- | --- |
| 1 hour | The last attacks are lost | The last attacks are lost |
| 2 hours | The last attacks are lost | The last file can be lost |
| 3 hours | The last file is lost | The last file is lost |
| 4 hours | The training itself is stopped | The training itself is stopped |

Then the money has bought only the second file. One paid run in ten so far had a Spot stop, and its machine was back after 2 minutes. So it is rare. **The first change of point 1 settles it.** It also covers a lost `clock.json`: a new machine with an empty disk gets that file from the bucket, and there it can be 30 minutes old, because small files wait behind a big upload.

## 3. This branch, the lab's branch and the fourth exam

`LAUNCH.md` wants this branch and the lab's on main first.

**Merging this branch changes the council's code**, and the fourth exam's kit compares that code with a mark before it launches. I computed it: main has `6fb7f69f4c616221`, main with this branch has `ff1d243684e1d731`. The exam's step 2 would then stop with "THE COUNCIL'S CODE IS ANOTHER ONE".

**Half a proof, and a good one:** the merged code (main and `56b18a715`) plays today's council at 9 of the small whole run's 14 tables, 288 sessions, the same to the last digit (`docs/research/runs/exam/fourth/same_councils.py`, $0). I stopped it there: the exam is held, a new form of the council will change the engine again, and then the proof is needed again. It takes about 15 minutes a council.

**What settles it:** start the fourth exam before this branch is merged. Every later change of the engine makes another mark, so a proof counts only for the code that it was made with.

**The lab's branch doesn't merge by itself.** It conflicts with main in 12 files and with this branch in one more (`table_play.rs`). Four of these thirteen are the engine's seats and readings (`search/src/agents.rs`, `lib.rs`, `bin/search.rs`, `table_play.rs`). Somebody has to do that by hand, with all checks again, between the lab's reading at about 18:10 UTC and a launch.

**For `wide` nobody needs that.** The kit reads one file of the lab: `docs/research/runs/next_tree/trees.txt` (`next_tree.py` 21 and 58 to 70). Bring the lab's folder of pages to main, and leave its engine for later. Only `two` needs the lab's program.

## 4. The matches beside the training don't answer the question

The question is: is it better against people who bet other sizes, without getting worse against weak players?

- **At these tables nobody bets a size that `wide` doesn't know**, but for `big-tree`'s raise of three quarters of the pot. `big-tree` in turn must misread the new sizes. So a file that is no better can look good here. The page says this in part 2.
- **The dearest part of the tree is met by nobody.** The new re-raise of 4.3 times before the flop costs 2.5 of the 3.1 billion added places (the lab's `PLAN.md`, "What each size costs"). R4, `big-tree`, fcpa6 and off6 never make it: both attackers play R4's cards before the flop.
- **off6 isn't a fair look at foreign sizes.** Its half pot is in `wide`'s own menu on every street, and not in `big-tree`'s on the flop. Only its two pots are foreign to both (`engine/crates/lbr6/src/config.rs` 283). So `wide` is favoured there too.
- **The stops catch only something broken.** 1.5 and 0.75 behind, plus 2.5 errors, fire at about -2.0 and -1.25. For `two` every limit is 3 higher, and then nearly nothing is caught.
- **Weak tables aren't played at all.** The page says so. The outside bot, which also knows more sizes, lost 2.14 there.

**What settles it:** only the lab, and then the exam with its strangers. So `result` should say it in its own words: "not broken", never "better".

## 5. What the exam needs for this file

The fourth exam's kit has a switch for one new file (`docs/research/runs/exam/fourth/new_file.json`). **It fits a file with this tree:**

| | |
| --- | --- |
| The file alone in the exam | About 155 minutes, **$3.95**, cap $4.50 (estimated) |
| The file and the council's vote together | About 160 minutes, $4.07 (estimated) |
| Memory at the tables | 74 GB of files today and 23 more: 97 of 134 GB. It fits (counted) |
| Disk | 140 GB gets tight. Put `DISK_SIZE_GB=170` in the exam's settings when this file sits (estimated) |
| **`two`, that is two files that play as one** | **Doesn't fit.** The exam's page takes one file, and the program that plays two is only on the lab's branch |

**Seated already, at small size.** I trained a file with this menu and 10 card groups (4 million rounds, 7 minutes) and let it play in the exam's program, by itself and with today's council, beside such a file with today's tree. Tuning seed 1,316,655.

- **The exam opens it, and it makes no illegal move** at any of the six kinds of table.
- **The council works on this tree as on today's.** Nobody had seated it there before. It adds, in bb/100, ± one error:

| | Formula | Amateur | Learned | Among strong files | Among files like today's best |
| --- | --- | --- | --- | --- | --- |
| On this tree | +17.2 ± 3.4 | +13.1 ± 4.4 | +17.5 ± 3.4 | +0.7 ± 0.4 | 0 |
| On today's tree | +11.6 ± 3.0 | +11.9 ± 3.5 | +17.2 ± 3.6 | +0.9 ± 0.6 | 0 |

- Such small files say nothing about how strong the tree is, and I read nothing of that kind from them.
- fcpa6 can attack the council on this file.
- A session with the council takes about a tenth longer than on today's tree. For the exam that is a few minutes.

**BR6, the check for holes, can't run in this tree on the exam's machine as its rule stands.** It asks for 3 GB and 6.7 times the file, 156 GB, and 134 are there (`tools/exam/job.py` 76 and 804 to 808). It would skip the check and say so. It needs the 256 GB machine and a longer limit: a round takes longer in a bigger tree (1.56 times here, in a tree 1.5 times as big), and it needs 1.38 times the rounds. So 34 minutes of learning become about 60 to 70, and the limit is 60. **About 80 minutes, $2.40 to $2.70 (estimated).**

**So the price of an answer is about $15, not $8:** the file about $8.30, the exam about $4, BR6 about $2.50.

## 6. The speed

The page expects 153,000 rounds a second: 0.77 of `big-tree`'s 198,613, measured on 4 cores with 10 card groups. The lab measured 0.78 with 42 against 60 groups. Nobody knows it on 64 cores with 200 groups. One earlier first start ran at a quarter of its estimate and cost $0.84.

- If it is too slow, the first stop costs about $1.80 to $2. About $0.97 of it uploads a state that nobody needs. The second change of point 1 saves that.
- At the slowest speed that still passes (95,000 and 80,000), the last file has 61 to 67% of its rounds. `result` holds the exam back only under 60% (`tools/full_size/kit.py` 28 and 184), so such a file goes to the exam without a word. The tremble kit asked the manager under 90%. **Take 90% here too,** or say why not: a file with two thirds of its rounds isn't a fair answer about the tree.

## 7. `long` or `short`

The second rented job of today asked exactly this about `big-tree`: did its last 40% of training still help among strangers? It is played and not read yet (`docs/research/runs/exam/after2/RESULTS.md`, part 3, `longer`). **Settled at 15:26 UTC:** the manager has read it, no gain was seen, and the length is `short`. What I had written before: read it before the length is chosen. If the answer is "it didn't help", `short` saves about $2. But this tree has 38% more places, so 818 million rounds here are like 590 million there. Between 409 and 818 million `big-tree` itself still gained 0.36 ± 0.20 beside R4.

## 8. A save at a Spot stop

Google gives two minutes. The save took 64 seconds here, in memory, on 4 cores. On the real disk 137 GB need at least 57 seconds at 2,400 MB a second. So it should fit, but nobody has seen it. With the slower disk of `LAUNCH.md`'s fallback it doesn't fit, and a stop then costs up to 50 minutes. The page says that.

**What settles it:** read `save_seconds` in the log after the first save, at about minute 37. Write into `LAUNCH.md` what is fine: under 100 seconds.

## 9. Checks on the machine

**It can refuse** another config, another engine, other Python files, other card tables, another R4 or `big-tree`, and a trained file that changed after it was written.

**It can't refuse a file with another menu.** The question to the trainer is empty for a menu (`tools/full_size/job.py` 55 to 58), and only the dry run looks. The menu is in the config, which is pinned, so a mistake here is unlikely. One line would close it: `wide` must have 22.76 GB (2 bytes a place, 11.38 billion places), or read the menu out of the file's own first bytes.

## 10. Smaller things

- **The dry run's second machine starts with an empty disk** (`tools/full_size/rehearsal.py` 150). The real one keeps its disk (`TERMINATION_ACTION=STOP`). Try once: stopped, and started again on the same disk, with a half-written save lying there. And once the cut at the time limit (`--room`), because point 1 lives there.
- **A new machine with an empty disk** comes only after 30 failed starts. Then the state in the bucket can be 80 minutes old, and 183 GB have to come down on paid time. The page's "6 to 60 minutes lost" is too kind for that case.
- **`wide` still doesn't know an open to 2 blinds**, which the outside bot makes most of the time. By the lab's page about 0.8 of the 2.24 that is lost before the flop stays lost (estimated there).
- **Print the free room on the disk after the build.** By my count 21 GB are left for the system and the build at the tightest moment, and about 10 are needed.

## What I checked and found right

- **It trains the tree that the lab reads.** The menu is the same text, letter by letter (`next_tree.py` 25 to 28, and step 0 compares it again). The same way of dealing, the same averages, the same lowest regret, the same reading of a size it doesn't know.
- **What differs from the lab, all as in `big-tree`'s own training:** 200 card groups instead of 42, the threads' own copies, and where the discounts end. One thing to keep in mind: the lab trains each place about 12 times less than the real run does. That holds a bigger tree back in the lab. So a narrow no there is weaker than a narrow yes.
- **The new parts of the trainer don't touch a plain training.** Without weak seats and without a trembling hand it takes the old path.
- **Memory:** about 152 of 256 GB, all taken before the first round. The matches need about 100 GB beside the files that are read from the disk.
- **Disk:** three states, both old files and two new ones are 479 of 500.5 GB. A third state fits, so the wait for room should never come.
- **A Spot stop with the disk kept:** the save, the clock and the list of files are read again, and a finished step isn't played twice.
- **A run that isn't cut off** fits. At the expected speed without a Spot stop it is done about 25 minutes before the cap's stop (`short`: 30).
