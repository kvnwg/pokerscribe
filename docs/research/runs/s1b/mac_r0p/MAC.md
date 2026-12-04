# R0-P against B0 on the Mac (brief and pre-registration)

**Keep the Mac plugged in, with the lid open, from step 2 to the end.** `caffeinate -i` in the
commands stops idle sleep only: it does not stop the Mac sleeping when the lid is closed, and on
battery it can still sleep. On 3 Dec the Mac slept on battery with the lid closed during
LBR6-wide-T, which then had nothing to show after 9.5 hours (`../../s0/mac_mark3/RESULT.md`,
section 4).

4 Dec 2026, worker session S1b - 1 for Manager Fred, at Kevin's request (free, on his Mac). A
brief for Kevin to run by hand in Terminal on his 8 GB M3 MacBook Air (zsh, `~/pokerscribe`),
pasting one command at a time. It plays **R0-P**, S1b's anchor (Mark 3 + N:
`../../roadmap/r0_minus_p.json`, Mark 3's own file read with `never-all-in`, memory-mapped),
against **B0** at the seven training tables and the four held-out tables: `tools/compare.py`,
6,000 hands a table, "replayed 6 times", the same tables and method as the loss split
(`../../s0/mac_mark3/RESULT.md`, section 1), each table on its own fresh seed. No LBR6 and no
spot bank: the tables only. It costs no machine time: nothing in it touches the cloud, and
nothing commits to the repository.

One script runs every step: `tools/s1b_r0p/r0p.py` (`check`, `run`, `progress`, `summary`). It
prints `DONE:` when a step has ended, `STOP:` when it stops on a problem (with what to do), and
`WARNING:` when it goes on but something is worth knowing.

- **Time**: about 1 to 1.5 hours in all. The run itself about 50 minutes, up to 1.5 hours:
  the same agent at the same 11 tables, 6,000 hands each with 4 processes, took 51 minutes on
  this Mac on 3 Dec (the split's "no all-in reads" runs, 128 to 440 s a table, `steps.jsonl`;
  G4's `diag.py`, which plays the same paired match as `compare.py` and also records every
  decision). The bindings' build 5 to 15 minutes, the check 1 to 5 minutes (it reads the 5.9 GB
  file once for its sha256).
- **Disk**: about 10 MB of results (`~/r0p`). The check stops below 2 GB free.
- **Memory**: under half a GiB a process on 3 Dec (0.36 to 0.44 GiB at its largest, 4
  processes); the file is mapped, not loaded.
- **Results**: the summary's text, about 20 lines, which Kevin pastes to the manager. The
  per-hand files stay in `~/r0p` until the manager says otherwise.

## What exists already, and why this run

The loss split of 3 Dec measured exactly this agent against B0: its counterfactual arm, "no
all-in reads", was `blueprint:<Mark 3>?tables=<k200>&read=never-all-in&map=1`, R0-P's definition
string for string. It gave **-19.4 ± 3.3 bb/100 on the training tables pooled and -23.6 ± 4.0
on the held-out ones** (`RESULT.md`, section 1). This run measures it again, as the manager
asked:
- on fresh seeds, each table on its own decks (the split put every table on one seed, 1,300,801,
  so its tables shared decks);
- with `tools/compare.py` and the bindings on main as merged now (the split ran G4's `diag.py`
  with G4's diagnostic build of the bindings);
- as the figure registered below for S1b.0's projection, which the split's was not (the split
  reported it beside its decision, never as a figure of its own).

## The pre-registration (4 Dec 2026, before Kevin runs anything)

| Item | Fixed as |
| --- | --- |
| Agent (the "other") | `blueprint:$HOME/phase8/six-lean-1/strategy-1024000000.bps?tables=$HOME/abstraction/k200&read=never-all-in&map=1`: `r0_minus_p.json`'s agent, memory-mapped (`map=1`) |
| The file | Mark 3, `strategy-1024000000.bps`, 5,881,958,696 bytes, sha256 `0b20bc0bfff93e8ed8d4398bd6ba47b2c8aa19495aac84e30f483fdb75817445`; `check` reads it and stops on any other before a hand is played |
| Base | B0 (`compare.py`'s default, `{}`) in the app's seat |
| Method | `compare.py`, duplicate deals (its default), 6,000 hands a table (1,000 decks of six), `--jobs 4`; the figure is "replayed 6 times", bb/100 with its SE, decks the units |
| Tables and seeds | `s1b0-r0p-b0-mac` (`../../../seeds.json`): table i of the seven training tables then the four held-out ones, in `tools/simulate.py`'s order, on 1,301,546 + i. mixed 1,301,546, stations 547, nits 548, tags 549, lags 550, maniacs 551, fish247 552; heldout 553, regulars 554, switchers 555, wildcards 556. 1,301,557 is the check's one deck at mixed, never read |
| Pooling | `tools/shards.py`'s table merge, each deck of each table one unit, the training and held-out tables apart |
| Read | once, when all 11 tables are done (`summary` refuses before); no repeat (a report, not a gate) |

**What each figure is for.**
- **The training tables, pooled**: R0-P's figure against B0 on the seven training tables,
  ROADMAP 4.1 item 5 (with P off S1b's default, the anchor R0 is R0-P: `../AMENDMENT_P_OFF.md`):
  the start of S1b.0's projection against B0 (ROADMAP 4.2, "Before any paid S1b step"), to
  which the winner's expected gain is added. If the projection is under the edge S1b's table
  condition needs (about +1.5 bb/100), it goes back to Kevin before any money is spent. If this
  run agrees with 3 Dec's -19.4, every candidate projects under that bar unless its expected
  gain is over about 21 bb/100, so S1b.0's result goes to Kevin under that rule. The training
  tables are B0's own tuning tables, so the figure leans pessimistic (the roadmap's hypothesis).
- **The held-out tables, pooled and per table**: reported only, never a choice (`CLAUDE.md`,
  held-out opponents).
- **Per table** (training): reported, with the hands that differ and the agent's decisions.
- **Agreement with 3 Dec**: `summary` prints this run's pooled figure minus 3 Dec's, with its
  SE (the two runs are on other decks, so independent) and z. Both measure one agent with one
  method, so they should agree; if a set's |z| is over 3, `summary` prints a `NOTE:` and the
  figure goes to the manager as a question (a change in the code between the two runs, most
  likely) before it is used.
- Nothing is promoted or rejected on this run, and nothing in it tunes anything.

**Coverage** (safeguard 3): B0 in the app's seat and R0-P in its place, against the simulator's
bots at the seven training tables and the four held-out ones (`tools/simulate.py`). The bots'
sizes off R0-P's menu are read by N's rule, as R0-P plays everywhere.

**Checked at $0 in a cloud container** (4 Dec 2026): `r0p.py`'s tests
(`tools/s1b_r0p/tests`: the agent and seeds against `r0_minus_p.json`, `seeds.json` and the
simulator's tables; the check's refusals; a run that stops and goes on, skipping the tables
done; `progress`; the summary's pooling against the hands' own figures). Then `check`, `run`,
`progress` and `summary` end to end on the lab's 16M file in Mark 3's place (k10 tables in
k200's, the size and sha256 overridden, 120 hands a table): every table exit 0, about 10 s each,
and the summary read all 11 files. That run's figures are not R0-P's and are not reported.

---

## For Kevin: the steps, in Terminal

**How it works** (read this once).

- Paste each command as it is, one at a time, and wait for what its step says before going on.
  Every command starts with `cd ~/pokerscribe && `, so it works from any folder.
- Close other apps first. Keep the Mac plugged in, with the lid open, on a hard surface, until
  the summary is printed.
- The run (step 3) goes in the background (`nohup ... &`): Terminal prints a line like
  `[1] 12345` and gives the prompt back at once. Leave that Terminal window open, and check on it
  with step 3's progress command (every 15 to 30 minutes is plenty).
- `STOP:` means the step has stopped: don't go on; send the manager what it printed and wait.
  `WARNING:` means it goes on; send it with the summary.
- Stopped for any reason (a `STOP:`, a restart, the Mac slept): once it is fixed, paste step 3's
  command again. It skips the tables done and plays the one it was in again from its first hand.
- A first log line `nohup: can't detach from console` is harmless.

**0. Free disk.** Seconds.
```
cd ~/pokerscribe && df -h ~
```
The `Avail` column should show at least 2 GB. Never delete `~/phase8/six-lean-1`,
`~/abstraction`, `~/mark3` or `~/mark3-menu`.

**1. Update and build.** 5 to 15 minutes, in the window.
```
cd ~/pokerscribe && git checkout main && git pull --ff-only && test -z "$(git status --porcelain --untracked-files=no)" && ls tools/s1b_r0p/r0p.py && mkdir -p ~/r0p && echo UPDATE OK
```
It ends with `tools/s1b_r0p/r0p.py` and `UPDATE OK`. Then the Python bindings, on main as it is
now:
```
cd ~/pokerscribe && caffeinate -i .venv/bin/python -m pip install ./engine/crates/py > ~/r0p/build.log 2>&1 && echo BUILD OK || tail -25 ~/r0p/build.log
```
It prints only `BUILD OK` at the end. Anything else (25 lines of the build's log): send the
manager what it printed.

**2. Check.** 1 to 5 minutes, in the window.
```
cd ~/pokerscribe && caffeinate -i .venv/bin/python tools/s1b_r0p/r0p.py check 2>&1 | tee ~/r0p/check.log
```
It checks Mark 3's size and sha256, the k200 tables in `~/abstraction/k200`, the free disk and
when the bindings were built, then plays one deck at one table from the mapped file. Normal
output (times and the commit will differ):
```
strategy file: 5,881,958,696 bytes
sha256: 0b20bc0bfff93e8ed8d4398bd6ba47b2c8aa19495aac84e30f483fdb75817445 (25 s)
tables: river.abs 123,332,276 bytes
tables: turn.abs 14,289,343 bytes
tables: flop.abs 1,449,675 bytes
free disk where /Users/.../r0p is: 11.8 GB
one deck at mixed: exit 0, 9.4 s
bindings built 2026-12-04 21:10
machine: Darwin arm64, 8 cores, commit ...
DONE: check
```
The `STOP:` lines you might see here, and what to do:
- `no strategy file at ...`, `... is N bytes, not 5,881,958,696` or `Mark 3's sha256 should be
  ...`: the file isn't Mark 3's, or is somewhere else. Tell the manager where it is.
- `no river.abs in .../abstraction/k200`: the k200 tables are missing; tell the manager.
- `only N GB free`: step 0, then step 2 again.
- `the one-deck check failed`: send the manager `cd ~/pokerscribe && tail -25 ~/r0p/check-deck.txt`.
- `WARNING: the Python bindings are older than the checked-out commit`: step 1's second command
  didn't build them; run it again, then step 2.

**3. The run.** About 50 minutes, up to 1.5 hours, in the background.
```
cd ~/pokerscribe && nohup caffeinate -i .venv/bin/python tools/s1b_r0p/r0p.py run >> ~/r0p/run.log 2>&1 &
```
Check on it (a line a table: done, running, or not started):
```
cd ~/pokerscribe && caffeinate -i .venv/bin/python tools/s1b_r0p/r0p.py progress && tail -2 ~/r0p/run.log
```
Each table takes 2 to 8 minutes and prints nothing while it plays; the log gets a line as each
starts and one as each ends (`exit 0, 4.3 minutes`). Is it still running?
`pgrep -fl r0p.py` prints a line while it runs and nothing once it has ended. Finished: the
log's last line is `DONE: run` and the progress command says `11 of 11 tables done`. On a
`STOP:`, send the manager `cd ~/pokerscribe && tail -25 ~/r0p/run.log` and the 25 lines its
`STOP:` names.

**4. The summary to paste.** Seconds.
```
cd ~/pokerscribe && caffeinate -i .venv/bin/python tools/s1b_r0p/r0p.py summary 2>&1 | tee ~/r0p/summary.txt
```
Paste everything it printed to the manager: a header, a line a table, the two `pooled` lines
(each beside 3 Dec's figure), the file's sha256 and the machine, and `DONE: summary`. It also
writes `~/r0p/summary.json`. If it says `STOP: not finished: ...`, step 3 hasn't ended: paste
step 3's command again.
