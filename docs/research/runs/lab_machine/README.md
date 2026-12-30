# A lab on the big machine: one job for every test that has a script

**READY, 25 December 2026, 23:02 UTC. One hour of the 64-core machine costs $1.51 with everything.** About 10 minutes pass before the first step plays, and 3 after the last one, so a test that plays half an hour costs about $1.10.
Nothing is launched by this page. Every use is asked for by itself.

**Like you're five.** Until now every big test needed its own remote control for the rented computer, and building one took hours. This is one remote control for all of them. A new test brings only its own list of games.

## What a new test needs

1. **A shell script in the repo** that plays into the folder `$OUT` with `$T` threads, and never plays again what is there already. Our lab scripts are written that way.
2. **`plan.json`** in a folder of its own: the steps, the files, what is kept, the cap. `lab.py` says each word. `two_files/plan.json` is an example.
3. **A try here, $0,** with small files and few games: the same steps in the same order, by the same program that runs on the machine.
4. **The commands for the launch,** printed with the job's own name in them. They are `LAUNCH.md`.

```bash
L=docs/research/runs/lab_machine/lab.py; J=docs/research/runs/lab_machine/two_files
python3 $L --job $J price            # minutes and money, and what isn't allowed
python3 $L --job $J try ~/try-it     # in miniature, here
python3 $L --job $J commands         # for the manager
```

| A step says | |
| --- | --- |
| `run` | What the script is asked to do |
| `expects`, `limit` | Minutes. It starts only if `expects` still fits under the cap, and is ended at `limit` |
| `if it fails` | `goes on`, or `stops the job`: then the later steps are left out and the machine is gone after a few minutes |
| `each machine` | For a build. After a Spot stop the new machine does it again, if something still has to play |
| `files` | Only these of the plan's files. The outside bot's file (`b`) is some minutes on its way, so only the step that needs it waits |

- **The scripts are those of the launched commit,** each with its checksum, and the engine lies beside them as in the repo. A script or a settings file that names a judging or a sealed seed is refused. Only an exam's own job may name judging seeds, one by one, in its plan (`"may name judging seeds"`). Sealed ones never.
- **Files from the bucket** stand in `files.json` with run, size and sha256. Our full files, both strangers and the outside bot are known already. The script finds each under a plain name, with its card tables.
- **What is kept:** only the files that `keep` names, as they come, and the page. On the Mac `rows` lays them out as the script had them, so any helper can read them again.
- **The machine** is the 64 cores, or since 28 December 2026 one with 8 that fits beside them: `"machine": "c4a-highcpu-8"` (16 GB, about 25 cents an hour), `c4a-standard-8` (32 GB) or `c4a-highmem-8` (64 GB).
- **The cap** is the plan's own. Never above $5.00, and never more than 3 hours of the machine ($4.53 on the 64 cores), unless the plan names its own `"most hours"`, up to 24. The dollars stay as they are. `settings` refuses more, and the launch command asks `ready` first. **One exception:** an exam's own job whose plan quotes the owner's yes (`"the owner's yes"`: dollars, until when, the words) may cost up to $10.00 until that yes ends. The first is `../exam/thinker/rented/`.

**Count a rented core as ONE of ours (measured on 29 December 2026).** With all 64 busy, a session of the exam's amateur table took 117 core seconds there and 125 here, on the same bots. The plans before that took a rented core for 1.6 of ours, and both big jobs of that night ran out of time: the exam left 1,548 of its 2,668 amateur sessions unplayed, and the rematch got through 255 of 800 sessions at its slowest table. And in one step two programs with 64 threads each share the cores by their order, so put the slowest row first or give it a step of its own.

## What is new, and what isn't

The supervisor, the Spot stops, the clock, the cap, the uploads and the clean-up are tools/cloud's. The steps are `tools/exam/steps.py`, which has run two rented jobs. It got five things, all off unless a step names them: a step that ends the job, a step for each machine, one folder for all steps, a list of what is kept,
and the scripts laid out as in the repo. A failed step also leaves its last words now, in every job. `lab.py` only turns the plan into that program's list.

## The dry run ($0, `dry_run/`)

The real supervisor and the real bundle, with a toy script, on 4 cores. `dry_run/report.json` has the pages.

| | What happened |
| --- | --- |
| **Spot stop, the disk is gone** | 13 of the 20 rows were played by machine 1 and 7 by machine 2, none twice. The program was built again |
| **Spot stop, the disk is still there** | The same, and nothing was built again |
| **Cut at the cap** | 9 of 20 rows were in the bucket. The page says that it was the cap, and why the later steps are missing |
| **A step that everything needs breaks** | The later steps are left out, and the machine deletes itself at once |
| **A step that fails, a step that never ends** | In both Spot cases: the job went on after both, and the page says why |

- **It found two faults, both mended, with tests.** After a Spot stop the build was taken for done, because the note that it was done had come back and the program hadn't. And a step that the cap had ended was shown as "stopped, and goes on".
- **Not seen yet:** the real machine with this list. New for it are numpy in the scripts' Python (the pinned wheel and tools/cloud's own way, used on a rented machine before) and a build by the script itself.

**Two more jobs stand in `search/`, not launched:** what full search wins more than `big-tree`'s plain file (`plan.json`), and what two attackers win more from it (`attackers.json`). Free machines can play both.

## The first example, not launched: `two_files/`

The council with a second file (`../council/two_files/`, on the branch `claude/better-reading-1`), on `big-tree`'s small form. Its script stays as it is; the plan only names its steps. **About 76 minutes and $1.92, cap $3.50.**

| Steps | Minutes |
| --- | --- |
| Up, build | 13 |
| What attackers win, the prices | 19 |
| 192 sessions an arm at each honest table, 64 at the related ones, 192 among strangers, 96 a kind in the exam's seating: all that the plan asks for one file | 23 |
| One file alone, our copies, the attackers once more at the finished candidates, the reading, down | 21 |

**Tried here in miniature** (25 December, 21:29 to 22:24 UTC, lab files, practice cards, 4 cores), in two goes, because the script's reader was mended in between and wanted more than two strikes: ten of the eleven steps did all they should, and the reading broke off (point 4).
The minutes above are this run's core seconds, with a rented core 1.6 times as fast as ours (`../exam/council/QUESTIONS.md`), and some room for the slowest session of each call. They are an estimate; each limit is about twice as long or more.

**What is missing before anybody can launch it:**

1. **The second file at full size.** It isn't trained (`../trainer_hands/second_file_full/`, about $4). Its sha256 in the plan is empty, so `settings` refuses. The plan calls it `td-full`. If the lab chooses `GR`, it has to be `gr-full`: the script takes a file's honest tables from the first two letters.
2. **The script on main,** with the council's new words.
3. ~~`big-tree-small`'s sha256.~~ It stands in `files.json` since 26 December.
4. **Two things in that script's reader,** for whoever keeps it:
   - Line d reads what the file loses alone among strangers from a table with `gr10` and `td20` only. For another file the reading breaks off there, and the step still says `done`. The full file needs a figure of its own. The council's next job plays it (`../council/next_version/council_3/`, step 5); this script has no step for it.
   - `known.txt` adds strikes from lab files to those played here. On the full file only its own should count.
5. **The owner's yes to this very job.**

**Where time could still be saved:** the script strikes at one session after the other, and each waits for its slowest cores. Four side by side with 16 cores each and 512 deals instead of 2,048 would save about 15 minutes. The lab takes 300 deals. That is a change in the script, not here.
