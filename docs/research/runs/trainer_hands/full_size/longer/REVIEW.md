# The independent review of the longer training (25 December 2026)

By a fresh session with only the plan and the code, before the lab was read (commit `ee901b0e`). It read the code and ran the Python tests of the kit, no engine tests. **Its word: launch after fixes, not as it is.** It found no way for the switch of units to happen twice, be skipped, or start the training from
nothing. All twelve findings are answered, eleven by a change.

| | What it found | What was done |
| --- | --- | --- |
| 1 | The first run's papers let its checkpoint be deleted once the exam is read, which is when the owner is asked | `../LAUNCH.md`, this kit's `LAUNCH.md` and `../LONGER.md` now say: keep it until the owner has answered |
| 2 | The stop at the second file (under 0.15 ahead) would end about 1 good run in 6 | The line is 0.05 now: 0.11 at the low end of what is expected, 0.02 in the middle. The page gives the odds |
| 3 | The last stretch wasn't fitted to the money left: two Spot stops could end it without a file | The job counts the machine's time over all its starts and ends all training by minute 318. A stop costs rounds, not the file |
| 4 | A higher Spot price had no limit | No launch above $1.52 an hour for the machine |
| 5 | The bucket step didn't look for the two strategy files that the machine fetches | It does, by name and size |
| 6 | The last hours cost far more for their gain than the table showed | A column for what the last hour adds, and two hours are named as the best value |
| 7 | The chances of adoption were shown for the middle gain only | Ranges, and what they take for granted |
| 8 | The matches against the starting file map two files of the bigger tree, 33 GB, and the reserve was 30 | 40 GB. Not measured at full size |
| 9 | The branch was to go to main once the next exam has started; if that exam had to be launched again, it couldn't | Once it has ended and been read |
| 10 | Repeating the bucket step after the launch could put the first run's log over this run's longer one | It refuses once this run has files of its own |
| 11 | Two gaps in the table of what can go wrong | Filled: "failed", and what happens near the cap |
| 12 | Two upper ends against R4 and the outside bot had no source | The printed ones now |

**On the floor** (it was told of the change, but its code wasn't written yet): it saw no reason against 80 million, and asked for a training in which the low floor starts only at the switch (`lowered` in the lab) and for a value in between. The toy game has both: floors at 3 and 10 times the largest regret are level with none, all the
way or for the last two thirds. 80 million is more than 20 times what is expected now.
