# The exam on one rented machine

## The launch, on the Mac, only after the owner's yes to this exam

**Read this first: the check for holes failed by a hair** (5.06 more, 5 allowed; read on 28 December 2026, 19:43 UTC). So by the exam's own rule its page will say "don't adopt", whatever the tables show. All other figures are still played and shown: whether the whole bot beats today's best is what the $8.71 buys. The owner decides whether that is worth it.

**It was launched on 28 December 2026, 22:26 UTC, after the owner's yes of 22:12 and 22:22 UTC,** and played until its cap at 04:49 UTC ($9.64). It can't be launched again: the yes in the plan ended at midnight UTC, and `lab.py` refuses the $10.00 since then. Three things came out otherwise than planned: a rented core is worth one of ours, not 1.6, so the last amateur table wasn't reached; and the last piece of `check-strong` needs the outside bot's file, so a free machine that plays the rest has to fetch it first (an hour).

The commit is `b0f8a024ffc1346459f0fc3716ec062a0dd381e0`. The run is `exam-four`, its settings are `~/.config/pokerscribe/cloud-exam-four.env`, its folder at home is `~/exam-four`. Stop at anything unexpected.

```bash
# 1. The code. Nothing may be listed after the switch.
cd ~/pokerscribe && git -c gc.auto=0 -c maintenance.auto=false fetch origin claude/exam-thinker-1 && git switch --detach b0f8a024ffc1346459f0fc3716ec062a0dd381e0 && git status --short
# 2. Price, settings, files. It ends with "files are there".
cd ~/pokerscribe && python3 docs/research/runs/lab_machine/lab.py --job docs/research/runs/exam/thinker/rented price && python3 docs/research/runs/lab_machine/lab.py --job docs/research/runs/exam/thinker/rented settings && python3 docs/research/runs/lab_machine/lab.py --job docs/research/runs/exam/thinker/rented files
# 3. The checks. Nothing else is running, "check" passes, and the dry run shows c4a-highcpu-64, Spot, $10.00.
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-exam-four.env leftovers && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-exam-four.env check && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-exam-four.env launch --dry-run
# 4. The launch. This spends the money. In the background, never under a 10-minute limit.
cd ~/pokerscribe && python3 docs/research/runs/lab_machine/lab.py --job docs/research/runs/exam/thinker/rented ready && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-exam-four.env launch
# 5. Watch over Spot stops, in a window of its own, until the run is finished.
cd ~/pokerscribe && mkdir -p ~/exam-four && caffeinate -i python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-exam-four.env recover 2>&1 | tee -a ~/exam-four/recover.log
```

Today's Spot price may go into the settings before step 4, and nothing else. When the yes in the plan has ended, `ready` refuses. Names of the project, bucket and accounts never go into a reply, a file or the repo.

## The first hour: is it playing as it must?

**No trial was played, so this exam is the first time that the two strangers and the outside bot sit in this job.** Therefore the first piece of every part is played first: whatever can't be played shows within about 45 minutes.

Two looks, as often as wanted. The second fetches everything but the rows. Nobody opens an archive.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-exam-four.env logs -n 40
cd ~/pokerscribe && rm -rf ~/exam-four/look && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-exam-four.env artifacts --download ~/exam-four/look --only 'after-*[!z]' && cat ~/exam-four/look/after-lab--steps.txt && OUT=~/exam-four/look python3 docs/research/runs/exam/thinker/rented/play.py look
```

| Minutes after the launch | In the log | In the bucket |
| --- | --- | --- |
| About 10 | `steps: build: starts`, then `steps: build-0: ... s` | `after-job.json`, `after-build.json` |
| About 20 | `steps: the outside bot's file is here after ... s`, then `steps: play: starts, with ... minutes left under the cap` | `after-lab--steps.txt`: `401 pieces of 34 parts, 16 workers with 4 threads each`, `the outside bot's file: making it small`, and 16 lines of the form `second-1: sessions 0 to 51` |
| About 40 | Nothing new | At least 12 archives `after-lab--rows--PART.from-0.tar.xz`, a line in `after-lab--times.txt` for each, and none of the words below |
| About 60 | Nothing new | Archives of all 34 parts but for the last few, `the outside bot's file is small`, and `bot-1`, `bot-2`, `alone-bot-1`, `alone-bot-2`, `check-strong` have begun |

These times are estimates: nothing of this size has been played by this job yet.

**How fast:** `play.py look` prints core seconds a hand. It fits under the cap with these or less: `second-1` 0.23, `alone-second-1` 0.63, `formula-1` 0.32, `amateur-1` 0.35, `learned-1` 0.29, `wide-t` 1.8.

**Stop it for** (`python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-exam-four.env cleanup`; what is in the bucket stays):

- `NOTHING PLAYED` in `steps.txt` or in the log: something is wrong for every part.
- `IT FAILED` at three pieces or more in the first hour, or `IT FAILED TWICE` at any part but the outside bot's.
- No archive at all after 45 minutes, or no new one for 30 minutes.
- `after-play.json` says `failed`, and the reason isn't the outside bot's file.
- Core seconds a hand of twice the figures above or more: then the cap would come before half of it is played.

**Don't stop it for** a Spot stop (`recover` goes on, and nothing in the bucket is played again), a single `IT FAILED` (that piece is played once more at the end), the outside bot's file failing (all other parts are played, and free machines play its own), or cores that are up to a third slower (free machines play what is left).

## What it is

Written on 28 December 2026 for the exam of the whole new bot (`../FOUR.md`). It plays the same hands as twelve free machines would, by the same program (`../kit/kit.py`), on one machine
with 64 cores. The lab job (`../../../lab_machine/`) rents it, brings the files, stops at the cap and cleans up.

| | The exam | The trial |
| --- | --- | --- |
| Plan | `plan.json` | `trial/plan.json` |
| Plays | Every part of `../kit/settings-FOUR.json`, once | Four practice sessions of every kind of part |
| Seeds | The judging seeds registered for this exam | Practice seeds, never counted |
| Machine | c4a-highcpu-64, Spot | c4a-highcpu-8, Spot |
| Expected | 5.8 hours, $8.71 | 80 minutes, $0.34. **It wasn't played** (28 December 2026) |
| Cap | $10.00 | $0.50 |

## How it plays

- **One queue of small pieces.** Every part is cut into pieces of about 12 minutes. 16 workers with 4 cores each take the next piece when they are done, so no core waits for the slowest part.
- **Every finished piece goes to the bucket at once.** A Spot stop costs at most the pieces that were being played, about 12 minutes. The next machine plays only what isn't there.
- **The first piece of every part comes first,** so that a part that can't be played shows early.
- **Then the order: what is hardest to play elsewhere comes first.** If the cap comes before the end, free machines play the rest (`../kit/four.sh`). They hardly ever have the second stranger and the outside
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
- **It may cost up to $10.00**, not $5.00. The plan quotes the owner's yes. It ended at midnight UTC after 28 December 2026. Since then `lab.py` launches nothing above $5.00 until a new one stands there.

## Afterwards

`lab.py --job docs/research/runs/exam/thinker/rented commands`, steps 6 to 8, fetches the results and checks that nothing is left running.

Then the rows are put together, unread, one archive a part:

```bash
python3 docs/research/runs/exam/thinker/rented/play.py gather ~/exam-four/rows/rows docs/research/runs/exam/thinker/kit/rows-FOUR
```

How fast it was: `OUT=~/exam-four/rows python3 docs/research/runs/exam/thinker/rented/play.py times`. It holds only seconds and memory, no result.

Tests: `tools/exam/tests/test_thinker_rented.py` and `test_lab_machine.py`.
