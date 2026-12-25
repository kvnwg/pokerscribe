# After the third exam: one rented machine, a short list of steps

**Written on 25 December 2026, before anything was launched. Nothing here adopts or drops a version.** The owner says yes to a price first, and to all steps or to some.

Our best bot since this morning is `big-tree` with the safer council. Two questions about it are open, and both need a machine that holds its 16.5 GB file.

| Step | The question | Switch | Minutes | Price |
| --- | --- | --- | --- | --- |
| 1. `folk` | At tables of single real people: is our best bot ahead of the old rule engine B0 there too? And of the outside bot's file with the same council? | **on** | 9 | $0.23 |
| 2. `br6` | Does the attacker that learns, BR6, find a hole in `big-tree` in its own betting tree? The exam left this open | **on** | 50 | $1.27 |
| `longer`, `where`, `small` | Longer training, the outside bot's lead, the file in a small form | in the second job, `../after2/` | | |
| The machine | Its start, the files, the build, the clean-up | | 17 | $0.43 |
| **Steps 1 and 2 together** | | | **about 76** | **$1.94, cap $5** |

`prepare.py price` prints this table from the switches.

**The cap is $5 because of BR6.** It can't go on from half: if Google stops the machine in its last minute, it starts over, and that costs about $1.70 more. With $5 that can happen once and both steps still end.

## Step 1: tables of single real people

Weak players made of one real person each, from recorded hands without names (`../../council/folk/`). 1,000 tables of 300 hands, seed 1,317,844, tables 0 to 999. Everybody gets the same seat, cards and people.

| Who | bb/100 | From where |
| --- | --- | --- |
| `big-tree` with today's safer council, **our best bot** | played here | The frozen page `../outside/council-pays-first.json`, option for option as in the exam |
| `big-tree` alone | played here | |
| `big-tree` with the average at 0.24. **Not chosen, and not safe-tested on this file** | played here | The same council with `agree=off` and its own safe price |
| R4 alone | played here | It costs seconds, so it stays |
| B0, the old rule engine | +45.7 ± 2.2, tables 0 to 999 | Played at $0, `b0-rows.jsonl`. Over tables 0 to 599 it is +45.3 ± 3.0, as measured before |
| The outside bot's file, alone and with both councils | +20.3 ± 2.7, +37.1 ± 2.7 and +40.5 ± 2.9, tables 0 to 599 | `../../council/folk/ON_B.md`, $0. Its last 400 tables are still being played |

**The answer is read once, over all 1,000 tables** (`read_folk.py`, written before the first of them). None of the four seats above has ever sat at one of these tables with this file, so no table was looked at before.
Two main questions, each with one of three sentences, by two errors of the difference table by table:

| Our best bot minus | Clearly ahead | Clearly behind | Else |
| --- | --- | --- | --- |
| **B0** | It is ahead of B0 at every kind of weak player we have | B0 is still ahead there. "It beats weak players" may be said of the exam's three kinds only | Can't be told apart |
| The outside bot's file with the same council | That speaks for the choice that was made | That speaks against it, and the owner hears it | These tables speak for neither |

- **What it can see:** the error of such a difference is about 2.5 over 1,000 tables. A true difference of 5 comes out clear in half of the cases, one of 7.5 in 84%, one of 10 in 98%.
- **What I expect, so that nobody is surprised:** B0 stays ahead. The council on the outside bot's file was 8.2 ± 3.3 behind it on the first 600 tables.
- **Everything else in the reader's tables is beside the question,** also the average at 0.24. It would need its own safety tests on this file first.

## Step 2: BR6 in `big-tree`'s own tree

Exactly as the third exam would have done it: 5,049,849,407 rounds, `linear` and rounds scaled by the size of the file, seed and values 1,316,715, 6 million hands to value it, nothing else running.
**One thing is other than there:** it is ended after 75 minutes and not after 60. 49 are expected. The rounds are the same, so the answer is too, and a slow machine doesn't cost it.
A test holds the command against the exam's own code. **It needs the repair of `blueprint respond` that came with the exam's result.**

**The bar was written before the exam:** BR6 may win at most 5 bb/100 more from `big-tree` in its tree than from R+ in R+'s, +1.18 ± 0.46. So up to +6.18 there is no hole. The figures count as they are, as in every exam.
**If it wins more, the owner hears it at once and the switch is up for decision again.** The other steps still run.

It comes right after step 1, so neither a late step nor the cap can take its hour. It can't run beside step 1: it may use 109 GB of the machine's 134, and it starts only if 114 are free.

## How the job works

`tools/exam/steps.py`, tested in `tools/exam/tests/test_steps.py` and `test_after.py`.

- **A step that fails, or is switched off, never stops the next one.** Each leaves a line that says why.
- **A step starts only if its time still fits under the cap,** and it is ended at its own limit.
- **Every result file goes to storage as soon as it is whole.** A new machine takes them back and goes on. Only small files come down to the laptop.
- **First two known readings,** each played before on another machine: two simple bots at 20 of the tables, and four seats of the outside bot's file at the same 20. If one differs in the last digit, step 1 ends there and plays nothing more,
  because then nothing could be set beside B0's and the outside bot's tables. BR6 doesn't lean on them, so it goes on.
- **The sealed people (seeds 1,317,861 to 1,317,880), the exam's sealed seeds and LBR6-wide-H are refused,** on the laptop and again on the machine.

**Does the rented machine's processor count the same?** Yes, as far as it can be tried for free: the note under "The dry run" says how.

### How another session adds a job of its own

1. **A folder** with two files: `steps.json` (copy `../after2/steps.json` and write your steps; every key is explained in `tools/exam/steps.py`) and `cloud-NAME.env.example` (copy it from there, change `RUN_NAME` to NAME, the cap and the comment).
2. **Only if you need them:** `known.json` ({reading: {"rows": [...]}}), `readers.py` with `READERS = {"step": function(results folder) -> list of paragraphs}`, and in `steps.json` your own `files` and `agents`, such as a council's options.
3. **Look at it:** `python3 docs/research/runs/exam/after/prepare.py --job FOLDER price`. The launch is `../after2/LAUNCH.md` with your folder and NAME in place of its own.
4. **Rehearse it at $0:** `dry_run.py --job FOLDER ...` (its first lines say how). Put your step's small sizes into `SMALLER` there.
5. **Sealed seeds and people are refused** by itself. A test like `tools/exam/tests/test_after2.py` holds the rest.

**One thing is other than asked: no `lab.diff` on the machine.** The outside bot's tables were played by a program patched with it. A small program of our own (`engine/crates/folk/examples/seats.rs`) seats the same council and prints the same
rows, so no source is patched on a paid machine. "The dry run" has the comparison.

## What could cost play, and what isn't covered

- **Nothing here trains or adopts a bot,** so no choice here can cost it a single bb/100.
- **No rake, and the people don't adapt.** They are copies of real ones and never notice who sits there.
- **BR6 knows only sizes of the tree it learns in.** Bets of other sizes were the exam's `off6`: 54.88 from `big-tree`, 55.87 from R4.
- **BR6 sees the file, not the council.** The council's own attacker was tested on a lab file (+0.8 ± 0.5, 5 allowed).

## The dry run ($0, 25 December 2026, 10:32 to 11:35 UTC)

**The job passed three times.** The whole of it ran under the real cloud supervisor, on a free container with 4 threads, with a local folder in place of the storage (`dry_run.py`). `dry-run.json` and `dry-run-small-file.json` have the figures.
Nothing in them says how strong or how fast anything is.

**The stand-in for `big-tree` was made like the real file this time:** the same trainer, the same tree with merged limps, 128 hands a deal, lean storage. Only the card groups are 10 for 200, and it trained for 4 minutes.
BR6 trained against it and valued its answer. That is where the third exam's job had stopped.

| Step | What happened |
| --- | --- |
| Machine 1 | Built the program, downloaded the outside bot's real file (28.3 GB) with its check, and got **both known readings to the last digit**, the real 20 tables each. It played the first 200 tables, 12 hands each, and was stopped like a Spot machine |
| Machine 2, an empty disk | Took the first 200 tables back from storage and went on with the rest. It didn't download the outside file again, because its reading was made |
| BR6 | Done, its result in storage |
| A step that fails on purpose | Got its line with the reason. The next step went on |
| The end | Every result in storage, the page printed, the machine deleted itself |

**The second time** as the rented machine starts it (Python 3.11, no `HOME`, the system's `PATH`), and with the real programs of `claude/small-own-file-1` for step 5: made, checked, uploaded.

**The third time** with the real programs and scripts of `claude/where-b-leads-1` for step 4 and the outside bot's real file, on that branch's practice seeds: all three of its scripts ran and all three of its readings are on the page.
The job itself passed. **It showed one fault in the page:** a result file that couldn't be read hid every other step's answer, BR6's too. Now the page says so at that step and goes on, with a test.

**The council of `seats` is the council of the outside bot's tables.** The patched program (`lab.diff` on 56a7d61e) and `seats` give the same rows to the last digit: 20 tables, 4 seats, among them today's council and the average at 0.24.

**The processor.** The machine is ARM, and everything before was played on x86. **`seats` built for ARM, in an emulator, gives the same rows to the last digit:** 5 tables, the same 4 seats. All 20 are also the same with and without the
processor's combined multiply-and-add, the one step where the two kinds round differently. The outside bot's own program had passed the same check (`../../outside_bot/PLAN_FULL_SIZE.md`).

**What it doesn't show:** 64 threads, BR6 with 70 GB of memory, the real speed, Google itself. The commands of step 3 weren't there yet: a small script stood in. **It needs a dry run of its own before its switch goes on.**

## After the dry run

- **Two small changes by the manager, 25 December 2026, 11:20 UTC, before the launch:** BR6's 75 minutes, and a known reading that ends only its own step (both above, both held by a test). They weren't in the dry runs.
- **B's tables 600 to 999** and `ON_B.md` should be on main before the answer is read. Without them the second question is answered over 600 tables, and the page says so.
- **Steps 3 to 5 are switched on in the second rented job, `../after2/`,** with their programs. Here they stay off.
- **Found on the way:** `tools/big_tree/tests/test_free_check.py` failed on main since `BEST` became `big-tree` (#392), and GitHub didn't run that folder. Both are repaired in the pull request that brings this page.
