# A lab on the big machine: one job for every test that has a script

**READY, 25 December 2026, @@TIME@@ UTC. One hour of the 64-core machine costs $1.51 with everything.** About 10 minutes pass before the first step plays, and 3 after the last one, so a test that plays half an hour costs about $1.10.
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

- **The scripts are those of the launched commit,** each with its checksum, and the engine lies beside them as in the repo. A script that names a judging or a sealed seed is refused.
- **Files from the bucket** stand in `files.json` with run, size and sha256. Our full files and both strangers are known already. The script finds each under a plain name, with its card tables.
- **What is kept:** only the files that `keep` names, as they come, and the page. On the Mac `rows` lays them out as the script had them, so any helper can read them again.
- **The cap** is the plan's own. Never above $5.00 and never more than the cap buys in 3 hours, which is $4.53 at today's price. `settings` refuses more, and the launch command asks `ready` first.

## What is new, and what isn't

The supervisor, the Spot stops, the clock, the cap, the uploads and the clean-up are tools/cloud's. The steps are `tools/exam/steps.py`, which has run two rented jobs. It got five small things, all off unless a step names them: a step that ends the job, a step for each machine, one folder for all steps, a list of what is kept,
and the scripts laid out as in the repo. A failed step also leaves its last words now, in every job. `lab.py` only turns the plan into that program's list.

## The dry run ($0, `dry_run/`)

The real supervisor and the real bundle, with a toy script, on 4 cores. `dry_run/report.json` has the pages.

| | What happened |
| --- | --- |
| **Spot stop, the disk is gone** | @@EMPTY@@ rows were played by machine 1 and the rest by machine 2, none twice. The program was built again |
| **Spot stop, the disk is still there** | The same, and nothing was built again |
| **Cut at the cap** | @@CAP@@ of 20 rows were in the bucket. The later steps say why they are missing |
| **A step that everything needs breaks** | The later steps are left out, and the machine deletes itself at once |
| **A step that fails, a step that never ends** | In both Spot cases: the job went on after both, and the page says why |

- The first try found a real fault: after a Spot stop the build was taken for done, because the note that it was done had come back and the program hadn't. Mended, with a test.
- **Not seen yet:** the real machine with this list. New for it are numpy in the scripts' Python (the pinned wheel and tools/cloud's own way, used on a rented machine before) and a build by the script itself.

## The first example, not launched: `two_files/`

@@EXAMPLE@@
