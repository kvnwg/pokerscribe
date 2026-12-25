# council-1: the next council on the real file, one rented machine

**Written on 25 December 2026, before anything was launched. Cap $4, about $1.68. It adopts nothing.** `../PLAN.md` is the plan and has the rules; this page says how its steps 1 to 3 are played on `big-tree`, our best bot's file. The sealed people aren't in this job.

**READY FOR THE PR, 13:15 UTC: branch `claude/outside-base-1`, code at commit `5903579d`,** with main up to #394 merged in after it, which changed no file. Title: "Rented job: the next council on the real file". This session opens pull requests only on the owner's own word, so none is open yet.

**Nothing is open.** The form of V1 is fixed (`../PLAN.md`, 11:09 UTC), and V1b came in at 12:20 UTC, on the manager's word of 11:59 (its weighing at 13:10, on the word of 12:46). The second round in `../../room_safety/` rests since then, for the version after this one.

**Held since 25 December 2026, 15:40 UTC, never launched.** A better version ("V2") is being put together, and a copy of this kit will test it (`MANAGER.md`, "Order of jobs").

**A mistake in this kit's reader, found and repaired on 25 December, 16:19 UTC, before any launch.** `room` writes the big blinds of a whole session of 300 hands, and the reader took them for bb/100. So the four kinds of weak player would have counted three times as much as planned beside the real people, in the figure that chooses and in "does it go on?".
The tests didn't see it, because their stand-in programs wrote bb/100. They now write the columns and the unit that the real programs write, taken from the programs' own source. No result was read with the mistake. `../../room_safety/README.md` had the same one in a page of its own, corrected there.

**The question.** Is the average with fewer bluffs, at a price that keeps it safe, better than today's council on the same file, in the same seat, on the same cards?

| | | Its price |
| --- | --- | --- |
| **V0** | Today's council, word for word as frozen | 0.06 |
| **V1** | The average of the four kinds, `agree=off`, that never adds a bluff: `bluffs=off` | Its own, from step 1 |
| **V1b** | The same, but it adds a bluff where **every** kind of model sees the gain, as today's council asks it: `bluffs=agree` | Its own, from step 1 |

**Why V1b.** V1 also gives up the bluffs that today's council makes. The manager made V1b after looking at V1's moves on a lab file, and then played it at 320 fresh sessions there, every changed move priced (bb/100, one standard error):

| | Amateur (160) | Formula (80) | Learned (80) | Mean |
| --- | --- | --- | --- | --- |
| V1 - V0 | +0.4 ± 2.9 | +13.6 ± 4.2 | +11.5 ± 2.6 | +8.5 ± 1.9 |
| **V1b - V1** | **+3.6 ± 1.2** | +2.5 ± 1.8 | +1.6 ± 1.0 | **+2.5 ± 0.8** |

The amateurs are also the kind that could stop V1 in an exam (`../EXAM_KINDS.md`: -2.1 ± 2.1 there). These figures use a price of 0.15 for both. **V1b's own safe price isn't known yet;** step 1 measures it on the real file, and it may be higher, because more bluffs give an attacker more to take. The figures decide nothing: this job's fresh cards do.
**How V1b weighs such a bluff (13:10 UTC):** by the kind that sees the least, as today's council does, and not by the average. The manager found the difference by playing both programs on the same 40 sessions, and this is the form that the figures above belong to. So where a call or another size competes, the bluff wins less often.
The word is in the engine with a test: on 40 hands of a toy file, every bluff of V1b is also the very move that the frozen way of asking chooses, and at every decision without such a bluff it plays exactly as V1.

## The steps, and my table of minutes

| Step | What is played | Seeds | Minutes | Limit | Price |
| --- | --- | --- | --- | --- | --- |
| The machine | Start, two files (16.5 and 5.9 GB), the build | | 14 | | $0.36 |
| 1. `price` | First two known readings. Then 16 sessions of acting weak, and what `fcpa6` and `trap6` win from five open councils of V0, of V1 and of V1b: the same notes, 300 deals a session. The plain file on 12,000 deals | 1,318,256 and 257 | 11 | 32 | $0.28 |
| 2. `trick` | What acting weak truly costs, 4,000 sessions of four cheap ways; what the accounts hold after 60 sessions of each; 400 sessions of calling everything | 1,318,256, 258, 266 | 8 | 20 | $0.20 |
| 3. `exam-kinds` | Formula, amateur and learned players **as the exam seats them**, all four kinds of model in every council, 600 sessions a kind | 1,316,679 | 9 | 22 | $0.23 |
| 4. `fresh` | V0, V1, V1b and the plain file: 160 sessions at each of formula, amateur, learned and gut, without the kind of model that is related to the players; 600 tables of single real people with all kinds | 1,318,262 to 265, players 1,316,698; people 1,317,850 | 12 | 28 | $0.31 |
| 5. `strong` | V0, V1, V1b and the plain file among five strong strangers, 2,000 sessions of 300 hands | 1,318,259 | 9 | 20 | $0.23 |
| The end | The last files, the clean-up | | 3 | | $0.08 |
| **Together** | | | **66** | | **$1.68** |

- The minutes are reckoned from the same programs on a lab file with 4 cores here, times 4/64. The real file is ten times as big, so they may be too low. Even if every step ran into its limit, the job would end under the cap.
- **A form that the trick puts out isn't played any further,** and the other one goes on alone. If both are out, the job ends after about 35 minutes. Today's council needs no new tables then.
- The machine works out V1's and V1b's prices by itself (`kit/sums.py`) and writes it down in `price.json`. Every later step reads it there. V0 keeps 0.06, and gets the same reading: does 0.06 hold on this file?

## How it is read

`python3 prepare.py result DIR`, written before the first counted hand (`read.py`). Its first line says GO ON, STOP, or what is missing. In this order:

1. **The price:** the loss a hand to the worse attacker plus two errors, divided by five, rounded up to the next 0.01.
2. **The best trick on paper** at that price: its upper 95% bound has to be below +5 bb/100 over a session.
3. **The figure that chooses:** half the plain mean of the four kinds (priced), half the real people (chips).
4. **V1b is chosen only if** it is ahead of V1 by one error or more in that figure, **or** if V1 fails point 7, V1b meets it, and V1b's figure isn't below V1's. Else V1. (Written down before any figure of this job.)
5. **The chosen one goes on only if** that figure is ahead of today's council by 2.5 errors, and it is behind today's council by 2.5 errors at none of the five places.
6. **Among strong strangers** the council minus the plain file, less two errors, has to be above -1 bb/100, in chips and priced.
7. **Would the exam adopt it?** From `exam-kinds`, **counted by kind:** a clear win in both tests (2.5 errors), and no weak kind that may be behind by 2 or more, at the fourth exam's 1,800 sessions a kind and test. One half or more buys the exam. The chance comes from the fourth exam's own program (`../../../exam/fourth/chances.py by-kind`) if this
   checkout has it, else from the same sum in `read.py`. The two agree within 0.02 at seven made-up results (0.25 and 0.26 for the manager's lab figures).

If a program counted an illegal move, that stands above everything else.

## Four things that are other than asked, or that you should know

- **Strong strangers: 2,000 sessions instead of 200.** On practice cards (150 sessions, seed 1,318,270) a session's difference jumps by 7.8 bb/100 in chips. 200 sessions would give an error of 0.55, so a V1 that loses nothing would miss the bar of -1 more often than not. With 2,000 the error is 0.17. It costs about 8 minutes, $0.20.
  **This is where V1 may fail:** on those practice cards it was behind the plain file, -1.3 ± 0.6 in chips and -0.8 ± 0.4 priced (V0 -0.4 ± 0.4 and -0.5 ± 0.3). The five strangers there were a tiny lab file with 10 card groups, which plays oddly, so it says little about `second`. It isn't counted.
- **Only our own second stranger sits there** (`second`, other card tables). The outside bot's file would need 28 GB more disk and its own start. Today's council was tested among five of it already (+0.22 ± 0.24).
- **An agent's name may now ask for `agree=off`, `bluffs=`, `folds=`, `calls=` and `weak=`,** so such a council can sit in an exam. Until today a test refused `agree=off` in a name on purpose, because it was only a trial. That line of the test is changed (`engine/crates/council/tests/table.rs`); every other trial word is still refused, now also beside the new ones.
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
- **councils:** the plain file, V0, V1 and V1b at 10 sessions of formula players and 10 of the blind kind, in chips and priced, with a small file by formula. V1 and V1b play something else than V0 in all 20, and V1b something else than V1 in 13, so it sees every new word. **Up to 2 of the 20 may differ:** the rented machine's processor is another kind, a last digit can turn one close decision, and everything here is compared inside the job.
  The first lines of the result name the sessions that differ. With 3 or more the job ends there.

## The dry run

**Passed on 25 December 2026, 13:03 UTC** (`dry-run.json`, commit `da2bebf1`), with V1b and with main and the second rented job merged in. It ran on a free container with 4 threads, under the real cloud supervisor, with a local folder in place of the storage. It was started as the rented machine starts the job (Python 3.11, no `HOME`, the system's `PATH`).
Small files stood in for the two big ones, and the sizes were tiny, so **nothing in it says how strong or how fast anything is.**

| | What happened |
| --- | --- |
| Machine 1 | Built the programs, got both known readings to the last digit, worked out V1's and V1b's prices, played the trick and the exam's kinds. It was stopped like a Spot machine while the fresh tables played, with one of them finished |
| Machine 2, an empty disk | Took the finished files back from storage, played the rest and the strong strangers, and deleted itself. No finished file was made again |
| The end | 65 files in storage, and the reader's page with every part and all three forms |

**After it only V1b's weighing changed** (above). The programs' own tests pass on that. The councils' known reading was played again: the plain file, V0 and V1 are the same to the last digit, V1b is other in 3 of the 20 sessions. The same dry run plays once more on commit `5903579d`, and its result will stand here at about 13:40.

**Four earlier ones:** the first failed at the last step, because a stand-in file can't sit at a table; the second (11:45) and the third (12:12) passed without V1b; the fourth was stopped when main was merged in.

**What it doesn't show:** 64 threads, the real files, the real speed, Google itself, and the other kind of processor (the job after the third exam tried `seats` built for it: the same rows, `../../../exam/after/PLAN.md`).

## Another form

`steps.json`, "forms", then play the councils' known reading again and let the tests check it (one minute each):

```
(cd engine && cargo build --release -p council --example room)
python3 docs/research/runs/council/next_version/council_1/prepare.py known engine/target/release
python3 -m pytest tools/council/tests/test_council_1.py
```

The words a form may hold: `engine/crates/council/README.md`, "The next version's words".
