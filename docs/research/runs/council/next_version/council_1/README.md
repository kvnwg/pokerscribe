# council-1: the next council on the real file, one rented machine

**Written on 25 December 2026, before anything was launched. Cap $4, about $1.38. It adopts nothing.** `../PLAN.md` is the plan and has the rules; this page says how its steps 1 to 3 are played on `big-tree`, our best bot's file. The sealed people aren't in this job.

**The pull request:** the branch `claude/outside-base-1` is ready for it, but none is open. This session opens pull requests only on the owner's own word, so please open "Rented job: the next council on the real file" from this branch.

**Nothing is open.** The form of V1 is fixed (`../PLAN.md`, 11:09 UTC): "no extra bluffs". The dry run has passed. The second round in `../../room_safety/` plays on for the version after this one.

**The question.** Is the average without extra bluffs, at a price that keeps it safe, better than today's council on the same file, in the same seat, on the same cards?

| | |
| --- | --- |
| **V0** | Today's council, word for word as frozen: `pays=0.06` |
| **V1** | The same with `agree=off&bluffs=off`, at the price that step 1 works out |
| V2 | Only if the sixth kind passes its own rule before the launch. It is one more name in `steps.json` |

## The steps, and my table of minutes

| Step | What is played | Seeds | Minutes | Limit | Price |
| --- | --- | --- | --- | --- | --- |
| The machine | Start, two files (16.5 and 5.9 GB), the build | | 14 | | $0.36 |
| 1. `price` | First two known readings. Then 16 sessions of acting weak, and what `fcpa6` and `trap6` win from five open councils of V0 and of V1: the same notes, 300 deals a session. The plain file on 12,000 deals | 1,318,256 and 257 | 8 | 30 | $0.20 |
| 2. `trick` | What acting weak truly costs, 4,000 sessions of four cheap ways; what the accounts hold after 60 sessions of each; 400 sessions of calling everything | 1,318,256, 258, 266 | 6 | 20 | $0.15 |
| 3. `exam-kinds` | Formula, amateur and learned players **as the exam seats them**, all four kinds of model in both councils, 600 sessions a kind | 1,316,679 | 7 | 20 | $0.18 |
| 4. `fresh` | V0, V1 and the plain file: 160 sessions at each of formula, amateur, learned and gut, without the kind of model that is related to the players; 600 tables of single real people with all kinds | 1,318,262 to 265, players 1,316,698; people 1,317,850 | 9 | 30 | $0.23 |
| 5. `strong` | V0, V1 and the plain file among five strong strangers, 2,000 sessions of 300 hands | 1,318,259 | 7 | 20 | $0.18 |
| The end | The last files, the clean-up | | 3 | | $0.08 |
| **Together** | | | **54** | | **$1.38** |

- The minutes are reckoned from the same programs on a lab file with 4 cores here, times 4/64. The real file is ten times as big, so they may be too low. Even if every step ran into its limit, the job would end under the cap.
- **If the trick puts V1 out, nothing after it is played,** and the job ends after about 30 minutes. Today's council needs no new tables then.
- The machine works out V1's price by itself (`kit/sums.py`) and writes it down in `price.json`. Every later step reads it there. V0 keeps 0.06, and gets the same reading: does 0.06 hold on this file?

## How it is read

`python3 prepare.py result DIR`, written before the first counted hand (`read.py`). Its first line says GO ON, STOP, or what is missing. In this order:

1. **The price:** the loss a hand to the worse attacker plus two errors, divided by five, rounded up to the next 0.01.
2. **The best trick on paper** at that price: its upper 95% bound has to be below +5 bb/100 over a session.
3. **The figure that chooses:** half the plain mean of the four kinds (priced), half the real people (chips). V2 is chosen only if it is ahead of V1 by one error or more.
4. **The chosen one goes on only if** that figure is ahead of today's council by 2.5 errors, and it is behind today's council by 2.5 errors at none of the five places.
5. **Among strong strangers** the council minus the plain file, less two errors, has to be above -1 bb/100, in chips and priced.
6. **Would the exam see it?** From `exam-kinds`: the chance of a clear win (2.5 errors) in both tests, with an error of 0.75 for the mean of the three kinds in each. Under one half the exam isn't bought. This decides nothing about points 1 to 5.

If a program counted an illegal move, that stands above everything else.

## Four things that are other than asked, or that you should know

- **An error of 0.75 a test costs more sessions than a council had.** `../EXAM_KINDS.md` expects 1.6 from 400 sessions a kind. So 0.75 takes about 1,800 sessions a kind and test, and a council that sat its own exam had 1,000 (error about 1.0). A true lead of 2.4 is seen with a chance of about 0.6 at 0.75, and of about 0.2 at 1.0. The reader prints both, and how many sessions 0.75 takes.
- **Strong strangers: 2,000 sessions instead of 200.** On practice cards (150 sessions, seed 1,318,270) a session's difference jumps by 7.8 bb/100 in chips. 200 sessions would give an error of 0.55, so a V1 that loses nothing would miss the bar of -1 more often than not. With 2,000 the error is 0.17. It costs about 6 minutes, $0.16.
  **This is where V1 may fail:** on those practice cards it was behind the plain file, -1.3 ± 0.6 in chips and -0.8 ± 0.4 priced (V0 -0.4 ± 0.4 and -0.5 ± 0.3). The five strangers there were a tiny lab file with 10 card groups, which plays oddly, so it says little about `second`. It isn't counted.
- **Only our own second stranger sits there** (`second`, other card tables). The outside bot's file would need 28 GB more disk and its own start. Today's council was tested among five of it already (+0.22 ± 0.24).
- **One seed more:** 1,318,266, for the 4,000 sessions of what acting weak costs. It is in `seeds.json`.

## Trade-offs

| Choice | What it may cost | What catches it |
| --- | --- | --- |
| No attacker plans a whole session ahead | Unknown, so it counts as more than 2 bb/100 | **Nothing.** `fcpa6` and `trap6` look one hand ahead. The owner hears it before an exam |
| 60 sessions tell what the accounts hold | The trick's figure moves by a few tenths | Its error is in the bound |
| The people don't adapt, and there is no rake | Unknown | As in every test of ours |
| Names that change | A faker who comes back under a new name wins more | Reported in `../../room_safety/`, without a bar |

This job trains nothing and adopts nothing, so no choice here can make the bot worse by itself.

## The known readings

Both play on the rented machine before the first counted hand.

- **people:** two simple bots at 20 tables of real people, the rows of the job after the third exam. **If one number differs in the last digit, the job ends there** and nothing is counted.
- **councils:** the plain file, V0 and V1 at 10 sessions of formula players and 10 of the blind kind, in chips and priced, with a small file by formula. In all 20 V1 plays something else than V0, so it sees the new words. **Up to 2 of the 20 may differ:** the rented machine's processor is another kind, a last digit can turn one close decision, and everything here is compared inside the job.
  The first lines of the result name the sessions that differ. With 3 or more the job ends there.

## The dry run

**Passed on 25 December 2026, 11:45 UTC** (`dry-run.json`, commit `7c82127f`), on a free container with 4 threads, under the real cloud supervisor, with a local folder in place of the storage. Small files stood in for the two big ones, and the sizes were tiny.
Nothing in it says how strong or how fast anything is.

| | What happened |
| --- | --- |
| Machine 1 | Built the programs, got both known readings to the last digit, worked out V1's price, played the trick and the exam's kinds. It was stopped like a Spot machine while the fresh tables played, with one of them finished |
| Machine 2, an empty disk | Took the finished files back from storage, played the rest and the strong strangers, and deleted itself. No finished file was made again |
| The end | 53 files in storage, and the reader's page with every part |

**The first try had failed at the last step,** because the stand-in for the second stranger was a cut file that can't sit at a table. The job itself had no fault: the other steps went on, and the page said what was missing.

**A third run plays now** (from 11:48 UTC), started as the rented machine starts the job: Python 3.11, no `HOME`, the system's `PATH`, and with the two sessions of tolerance in the runner.

**What it doesn't show:** 64 threads, the real files, the real speed, Google itself, and the other kind of processor (the job after the third exam tried `seats` built for it: the same rows, `../../../exam/after/PLAN.md`).

## Another form

`steps.json`, "forms", then play the councils' known reading again and let the tests check it (one minute each):

```
(cd engine && cargo build --release -p council --example room)
python3 docs/research/runs/council/next_version/council_1/prepare.py known engine/target/release
python3 -m pytest tools/council/tests/test_council_1.py
```

The words a form may hold: `engine/crates/council/README.md`, "The next version's words".
