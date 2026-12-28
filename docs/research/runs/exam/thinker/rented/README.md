# The exam on one rented machine

Written on 28 December 2026 for the exam of the whole new bot (`../FOUR.md`). It plays the same hands as twelve free machines would, by the same program (`../kit/kit.py`), on one machine
with 64 cores. The lab job (`../../../lab_machine/`) rents it, brings the files, stops at the cap and cleans up.

| | The exam | The trial |
| --- | --- | --- |
| Plan | `plan.json` | `trial/plan.json` |
| Plays | Every part of `../kit/settings-FOUR.json`, once | Four practice sessions of every kind of part |
| Seeds | The judging seeds registered for this exam | Practice seeds, never counted |
| Machine | c4a-highcpu-64, Spot | c4a-highcpu-8, Spot |
| Expected | 5.8 hours, $8.71 | 80 minutes, $0.34 |
| Cap | $10.00 | $0.50 |

## How it plays

- **One queue of small pieces.** Every part is cut into pieces of about 12 minutes. 16 workers with 4 cores each take the next piece when they are done, so no core waits for the slowest part.
- **Every finished piece goes to the bucket at once.** A Spot stop costs at most the pieces that were being played, about 12 minutes. The next machine plays only what isn't there.
- **The order: what is hardest to play elsewhere comes first.** If the cap comes before the end, free machines play the rest (`../kit/four.sh`). They hardly ever have the second stranger and the outside
  bot, so those parts come first. The parts that need only the new file come late. The one that decides nothing (`tiny`) comes last. The sessions that are played twice come before the checks: without them there is no verdict, and on another kind of processor they might differ in the last digit.
- **The outside bot's file** (28.3 GB) comes from its public page while the programs are built. If it takes longer than that, all cores wait for it (2.5 cents a minute). One worker makes the small form from it, and the others play on. If it doesn't come, its parts are missing and all
  others are played.
- **The same sessions twice** (`again-...`) go to two different workers.
- **Nothing here looks into a row.** The rows come home as they are, and are read once, when all of them are there.

## What is checked before a hand is counted

- The job holds every script, the engine and every file against its checksum. The kit does it once more for the files and card tables.
- There is no git on the machine. So `lab.py` writes the launched commit and its engine's hash into the job, and the kit puts them beside the rows, as it does at home. Free machines that play a
  leftover part must play from **exactly the launched commit**, or the reader refuses all rows. `play.py missing` prints it.
- `lab.py ready` asks `play.py closed`: while the word G or GO is still open, or if the checkout's engine isn't the one that was tried, nothing is launched.

## This job is an exam, and may do two things that no other lab job may

- **It plays judging seeds.** The plan names them one by one, with the reason. Without that line `lab.py` refuses. Sealed seeds are refused whatever a plan says.
- **It may cost up to $10.00**, not $5.00. The plan quotes the owner's yes. It ends at midnight UTC on 28 December 2026. After that `lab.py` launches nothing above $5.00.

## Commands

The launch is the manager's, by `LAUNCH.md` of the lab job with this plan's names in it:

```bash
python3 docs/research/runs/lab_machine/lab.py --job docs/research/runs/exam/thinker/rented/trial commands
python3 docs/research/runs/lab_machine/lab.py --job docs/research/runs/exam/thinker/rented commands
```

Afterwards the rows are put together, unread, one archive a part:

```bash
python3 docs/research/runs/exam/thinker/rented/play.py gather ~/exam-four/rows/rows docs/research/runs/exam/thinker/kit/rows-FOUR
```

How fast it was: `times.txt` in the results, or `OUT=~/exam-four/rows python3 docs/research/runs/exam/thinker/rented/play.py times`. It holds only seconds and memory, no result.

Tests: `tools/exam/tests/test_thinker_rented.py` and `test_lab_machine.py`.
