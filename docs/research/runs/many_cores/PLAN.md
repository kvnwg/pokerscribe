# The trainer on 64 cores: a speed test (cap $1.50)

**Done, 25 December 2026: train as planned (`RESULTS.md`). It ran twice, the second time with one number changed: the last section. Nothing is trained for use, and nothing here adopts a version.** What was changed in the trainer and why: `README.md`.

## Goal

The full-size training stopped itself after 12 minutes on 25 December 2026: 37,329 rounds a second, where 155,000 were planned and 40,000 were the least. Does the new way for threads to share the busiest rows cure
that on the real machine, how many threads should the training use, and does it lose no update there? A free machine has 4 cores and can't answer.

## Method

One c4a-highcpu-64, Spot, the machine of that training. One program (`blueprint speeds`) builds the full-size game once: `six-mwi`, 200 card groups, 128 hands a deal, 99 GB of numbers. It then trains it for seconds at a
time. Each *start* has new, untouched memory. The legs of a start run one after the other on the same numbers.

| Start | Memory | Legs (threads, seconds) | Question |
| --- | --- | --- | --- |
| `as-it-was` | As it comes | Today's way (64, 35), **with a profile**; the new way (64, 20); today's way again (64, 10) | Is tonight's jam there again, and does the new way end it on the same memory? |
| `new` | As it comes | The new way (64, 35) | The new way from nothing |
| `new-written` | Written first | The new way (64, 35), 60 more to warm up; then both ways on 64, 62, 48 and 32 (15 each); the locks alone (64, 15); merging every 16 and every 8 rounds (64, 15 each); the new way again (64, 15), **with a profile** | What written-first memory brings; how many threads; which part of the new way does the work; how often the threads can merge |
| `count` | Written first | The new way (64, 15 and 48, 5), every update counted | Is every update there? |
| `today-written` | Written first | Today's way (64, 35) | Would the memory alone have been enough? |

Every leg writes rounds and nodes a second, waits a round, memory in use and in huge pages, page faults, and how often a thread was taken off its core. A profile is 10 seconds of `perf`, cut down to a small table of
functions. If `perf` can't be installed within two minutes, the job goes on without it.

**Today's way** is the trainer as launched, bit for bit the same on one thread. **The new way** is patient locks, and copies of the busiest rows in each thread, merged every 64 rounds unless a leg says otherwise.

## What each result means, fixed beforehand

The job reads its own lines by these rules (`tools/many_cores/job.py`, `reading`), and `prepare.py result` prints the answer.

| Result | Then |
| --- | --- |
| **One update lost** (the regrets are compared as whole numbers) | Don't train, whatever the speed |
| The new way's best warm leg has **150,000 rounds a second or more** | **Train as planned**: 30, 60, 90 and 120 minutes |
| 78,000 to 150,000 | The lengths follow the clock, but the file would have half to nearly all of the training planned. The plan's sums first (`../trainer_hands/full_size/length.py`), then the owner |
| Under 78,000 | Don't train. The profile says where the time goes |
| Threads | The fewest within 3% of the best warm leg |
| Rounds between two merges | The fewest of 64, 16 and 8 within 3% of the best of these three legs, which run one after the other. Merging more often makes the copies less old, so speed is the only reason not to (`README.md`, "What a lag costs") |
| Memory written first | On, if a fresh start is at least 3% faster with it. Otherwise off: it takes its 99 GB at once |

The other legs explain, and decide nothing. Three guesses are tested with them:

1. **A jam at the busiest locks that keeps itself going.** Then `today-64` is near 37,000 again with most of the profile in `Locks::wait` (the new way waits in `Locks::wait_patiently`), and today's way on 32 threads is as fast as on 64 or faster.
2. **No huge pages.** Then `today-written` alone is much faster than `as-it-was`.
3. **A thread is taken off its core while it holds a busy lock.** Then today's way is much faster on 62 threads than on 64, and `involuntary_switches` is high.

## The run

| | |
| --- | --- |
| Time | About 26 minutes: 15 for the machine and the build (as in tonight's run), 1 for `perf` and the game, 7 of legs, 2 to 3 for the memory and the count. The job stops the plan after 25 minutes of its own |
| **Price** | **About $0.65. Cap $1.50** |
| Memory | 99 GB of numbers and about 2 GB of game and tables. The machine has 134.8 GB |
| Disk | 50 GB: nothing is saved but small text files |
| A Spot stop | Deletes the machine. `recover` makes another, which takes the lines back from the bucket and does only the starts that aren't done. Room for one such stop at its worst |
| Seeds | 1,317,801, one for every start. No strength is read here |

**Trade-offs:** none that play could show: no file is made. The legs are short, so a slowdown that takes 20 minutes to build up would not be seen here; the training's own two stops (after 12 minutes and after the second
file) stay for that. The discounts, 40 passes over all the numbers in two hours, are left out.

**Checked before paying:** `dry_run/README.md`: this job from start to end under tools/cloud's supervisor on 4 cores, with a stop in the middle, at $0.

## The first run, and why it runs again (25 December 2026)

The first run (`many-cores-1`, 15 minutes, $0.27) had the new way at 224,000 to 266,000 rounds a second, where 150,000 were needed. By the rules above its answer was still **don't train**: 82,847,814,805 of
208,570,348,657,488 regret units weren't in the rows. Of 2,207,523,575 strategies not one was missing.

**The count was at fault, not the sharing.** It takes the regrets' floor away, but a stored regret is a 32-bit number and ends at -2^31 units all the same. At the training's 100 units a big blind that is 21.5 million big blinds
below zero, and 5 million rounds take the worst moves there. What goes past the end is cut, whoever adds it. Shown on 4 cores at $0, with a scale that brings the end near (`count/`; the lean tree, 20 card groups):

| Threads, way | Units a big blind | Rounds | Regret units missing | Strategies missing |
| --- | --- | --- | --- | --- |
| **One, today's way: nobody to clash with** | 10,000 | 148,352 | 58,454,189,489,555 of 438,771,584,974,054 | 0 |
| One, today's way | 1 | 160,704 | **0** | 0 |
| Four, the new way | 10,000 | 264,397 | 154,797,317,015,785 of 782,397,704,194,015 | 0 |
| Four, the new way | 1 | 254,891 | **0** | 0 |

A second reader went through the code for any other way to lose regrets and no strategies, and found none: both are merged under the same lock.

**So the same test runs once more with 1 unit a big blind in place of 100** (`compact_scale`), and nothing else changed. There is room now: had everything that was cut come off one single number, that number would stand 850 million
big blinds below zero, and the end is at 2,147 million. **The rules above stay as they are: one missing update, and nothing is trained.** The scale changes no step of the work, so the speeds should come out as before;
they are measured again and compared. The training itself keeps its 100 units and its floor, at 3.1 million big blinds below zero, which it reaches on purpose.

Price about $0.27, inside the same $1.50 for both runs (`BUDGET_USD` 1.20).
