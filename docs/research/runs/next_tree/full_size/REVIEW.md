# What two fresh readers found (25 December 2026)

## The second reader, 15:26 UTC

A session that has not worked on the kit read all of it, the lab's branch and the fourth exam's kit. Its page is `docs/research/runs/next_tree/REVIEW_FULL_SIZE.md` (written on the branch `claude/exam-four-1`). **Its word: fix points 1 and 2 before any money is spent.** Both are fixed.

| Its point | What came of it |
| --- | --- |
| **1. Serious: the last results of a run that is cut off could be lost.** The small results waited behind up to an hour of big uploads, and the machine can be stopped before that | **Done, both ways.** The small results go up at once when the run has finished, beside a big upload. And the last saved state is deleted after a good end, so one that hasn't begun to go up isn't sent at all. A test holds a big upload back until the small results are out |
| **2. Serious but rare: hours of waiting after a Spot stop use up the cap, and the job didn't know** | **Done.** The job asks the cloud program when it stops at the cap, and ends its training 22 minutes before. The kit's test counts what comes after a cut: 20 minutes, with the second start and the second state |
| 3. Merging this branch changes the council's code, and the fourth exam checks that. And the lab's branch doesn't merge by itself | The order is the manager's. For `wide` the lab's folder of pages is enough, and `LAUNCH.md` says so |
| 4. The matches beside the training don't answer the question | **Done:** the page and `result` say that they only show that nothing is broken |
| 5. The exam and BR6 come on top | **Done:** the page names the whole price, about $12 to $13 |
| 6. The speed on 64 cores is a guess. And a file with two thirds of its rounds went to the exam without a word | The first stop is there for the guess (up to about $1.80). `result` asks under 90% of the rounds now, not under 60% |
| 7. `long` or `short` | `short`. `big-tree`'s last 620 million rounds brought nothing |
| 8. A save was never timed on the real disk | `LAUNCH.md` asks for one look at minute 37: under 100 seconds is fine |
| 9. Nothing checks that the trainer has the tree that was asked for | **Done:** its first line must name the right number of places, or it is stopped before it trains |
| 10. The dry run tried another stop than the real one | **Done:** a third dry run with the disk kept, half a save lying on it, and the cut at the cap (`dry_run/README.md`). The log says how much room the disk has. The page's "6 to 60 minutes lost" now names the dearer case |

**What it checked and found right:** the config is the lab's tree and `big-tree`'s training, the memory, the disk, a Spot stop that keeps the disk, and that a run which isn't cut off fits. It also seated a small file of this tree in the exam's program: it plays, and the council works on it.

**One thing isn't as good as its table hopes:** in a run without a cut the last saved state is already going up when the matches end. That upload still finishes, for up to 20 minutes (about $0.65).

## The first reader, 14:48 UTC

This kit was made from the weak seats', which had its own look (`../../trainer_hands/weak_seats_full/REVIEW.md`). So a fresh session read only what is new: the tree, the saves on a smaller disk, the lengths, the second attacker, the launch steps and the page. It ran nothing and changed nothing. **Its word: launch after the fixes, if the lab says yes.**

| Its finding | What came of it |
| --- | --- |
| **1. Every good run would have ended as "failed".** The second attacker, off6, wasn't told how to play before the flop. Then it takes the play of the file that it attacks, so against two files it is two attackers, and the reading rightly refuses that | **Done.** It plays R4's cards before the flop, as fcpa6 does. The stand-in program of the tests now does what the engine does, and a test fails without the fix. The curve is written before this step, and if it fails anyway, the run keeps its result and `result` says so |
| 2. If the time cuts the last training off, more is still to be done than the plan counted: about 20 minutes, not 12.5 | **Done.** The test counts them. `short` ends its training two minutes earlier, and the limit for the machine's price is $1.74 an hour instead of $1.79 |
| 3. The save after Google's notice also waited for the room of a strategy file, which it doesn't need. That could have cost about 17 minutes of training | **Done.** Only a save that can be put off asks for that room |
| 4. The dry run hadn't passed yet, and the launch page didn't ask for it | **Done** (`dry_run/README.md`). The launch page asks for it now |
| 5. `recover` starts nothing any more once the cap is spent, and a slower disk makes every load and save slower too | **On the launch page** (step 7 and the table) |
| 6. A save every 45 minutes comes just before the file that is written after 44.5 | **Done:** every 50 minutes |
| 7. Two figures and one file's name | **Done** |

**What it checked by reading and found right:** the menus are the lab's, and another one is refused; the config is `big-tree`'s but for the tree, the seed, the saves, the lengths and the limits; seeds, money, minutes and sizes; the memory of the trainer and of the matches; the thread that writes the saves, also when it fails; the limits, on the page and in the config; fcpa6's play before the flop.

**What it couldn't check:** the speed on 62 threads with 200 card groups, and how fast the real disk and the real bucket are.
