# Mark 3 on the Mac: the loss split, the spot bank and LBR6 (brief)

A brief for Kevin to run by hand in Terminal on his 8 GB M3 MacBook Air (zsh, `~/pokerscribe`),
pasting one command at a time: Claude Code doesn't run on that Mac. Written by worker session
S0 - 2 for Manager Fred (2 Dec 2026). It runs three of S0's measurements (ROADMAP 4.0) on Mark 3's
own file, the six-max 1,024M blueprint (`strategy-1024000000.bps`, 5.9 GB), memory-mapped:

- **S0-min item 7, G4's loss split and its counterfactual**: G4's diagnosis
  (`runs/phase8/g4_diagnosis/`) as built and with no raise read as all in (main's read rule
  `never-all-in` since #139, the same rule G4 patched in), at the seven training
  tables (the decision: if the strategy's share of the loss is over half, L3 goes to Kevin) and
  the four held-out tables (reported beside G4's 6M figure, never a choice);
- **the spot bank on Mark 3's play** (`spot_bank.md`, "On Mark 3"): the harvest against the
  training set's bots, the build with `data/spot_bank`'s quotas, and `bank check` of the file on
  its own bank and on the repository's lab bank;
- **LBR6 fcpa6**, and **LBR6-wide-T** last (the longest; optional).

One script runs every step and records its time and memory: `mac_mark3/mark3.py` (its
docstring lists the steps). It prints `DONE:` when a command's steps have ended, `STOP:` when it
stops on a problem (with what to do), and `WARNING:` when it goes on but something is worth
knowing (the Mac short of memory or disk). It needs the PR that adds this brief merged into main,
and the file on the Mac (in `~/phase8/six-lean-1/`). It costs no machine time: nothing in it
touches the cloud, and nothing commits to the repository.

- **Time**: 7 to 9 hours of the Mac in all, in steps that can stop and run again; the longest
  are the loss split (about 3 hours) and the bank's build (2 to 4 hours, the one step whose time
  on Mark 3 is not known: flagged at 12 hours, when Kevin stops it and goes on).
- **Disk**: 6 GB free after the download is enough, 8 comfortable (Kevin has about 12). The
  harvest's files, 6.9 GB on the stand-in, are trimmed lineup by lineup as they are written (to
  the candidates the build uses, the same file as before byte for byte), so at most one lineup's
  file, about 2.5 GB, is on the disk at a time; the builds and the rest take about 1 GB, and
  macOS's swap lives on the same disk. `check` stops below 6 GB and the harvest below 4 GB
  before each lineup, each saying what to delete.
- **Results**: `~/mark3/results.zip` (tens of MB: every log, the time and memory of every
  command, the split, LBR6, the bank and the machine's details), which Kevin sends to the
  manager; a cloud session writes them up.

Every step ran here first, end to end, on A4's stand-in for Mark 3 (`runs/a4/`: the same game,
header and size, made-up probabilities) under an 8 GiB memory cap: "What the container
measured", at the end. Seeds are registered (`docs/research/seeds.json`): `mark3-g4-split`
(1,300,801), `mark3-bank-harvest` (1,300,811 to 1,300,815), `mark3-lbr6` (1,300,821 and
1,300,822).

---

## For Kevin: the steps, in Terminal

**How it works** (read this once).

- Paste each command as it is, one at a time, and wait for what its step says before going on.
  Every command starts with `cd ~/pokerscribe && `, so it works from any folder.
- Close other apps first (a browser holds gigabytes of memory). Keep the Mac on power with the
  lid open, on a hard surface (it has no fan, and heat slows it). `caffeinate -i` in the
  commands keeps it awake while they run.
- Short steps run in the window, and you watch them end. The long ones run in the background
  (`nohup ... &`): Terminal prints a line like `[1] 12345` and gives the prompt back at once.
  Leave that Terminal window open, and check on the step with the `tail -3` command it gives,
  which prints its log's last three lines (every 15 to 30 minutes is plenty).
- What the logs show:
  - **running normally**: one line as each command starts and one as it ends, like this (the
    numbers will differ):
    ```
    [21:04:12] split-r-mixed: .../.venv/bin/python docs/research/runs/phase8/g4_diagnosis/diag.py ...
        exit 0, 512.3 s, peak footprint 0.48 GiB (its largest process), swap up to 1.20 GiB (1.10 GiB at its start), free memory down to 31%
    ```
  - **finished**: the last line starts with `DONE:`. Go on to the next step.
  - **a problem**: lines that start with `STOP:`. The step has stopped. Don't go on: send the
    manager the log's last 25 lines (the step's `tail -25` command) and wait.
  - **`WARNING:`**: the step goes on. If it is about memory, close any app you opened; if it
    is about disk, see step 0. The warnings reach the manager in the zip.
- Is a background step still running? `pgrep -fl mark3.py` prints a line while it runs and
  nothing once it has ended.
- Stopped for any reason (a `STOP:`, a restart, the Mac slept): once it is fixed, paste the same
  command again. It goes on from where it was (a table, a lineup at a time); only the bank's
  build starts again from its beginning.
- A first log line `nohup: can't detach from console` is harmless.

**0. Free disk.** Seconds.
```
cd ~/pokerscribe && df -h ~
```
The `Avail` column should show at least 8 GB (6 GB is the least it can run with). Less: empty
the Trash and delete what you don't need from `~/Downloads`; `cd ~ && du -sh * | sort -h | tail`
lists your largest folders. If `~/pokerscribe/engine/target/debug` exists, it is only a cache of
test builds and can go: `cd ~/pokerscribe && rm -rf engine/target/debug`. Never delete
`~/phase8/six-lean-1`, `~/abstraction` or `~/mark3`.

**1. Update and build.** About 15 minutes (a minute or two if it was built before), in the
window.
```
cd ~/pokerscribe && git checkout main && git pull --ff-only && test -z "$(git status --porcelain --untracked-files=no)" && ls docs/research/runs/s0/mac_mark3/mark3.py && echo UPDATE OK
```
It ends with `docs/research/runs/s0/mac_mark3/mark3.py` and `UPDATE OK`. Then:
```
cd ~/pokerscribe && caffeinate -i cargo build --release --manifest-path engine/Cargo.toml -p bank -p lbr6 --bins && caffeinate -i cargo build --release --manifest-path engine/Cargo.toml -p blueprint --example play_bench && mkdir -p ~/mark3 && echo BUILD OK
```
Lines that start with `Compiling`, then `Finished` twice and `BUILD OK`. No `UPDATE OK` or no
`BUILD OK` (or `command not found: cargo`): send the manager what it printed.

**2. Check, and the bindings.** 5 to 15 minutes, in the window.
```
cd ~/pokerscribe && caffeinate -i .venv/bin/python docs/research/runs/s0/mac_mark3/mark3.py check bindings 2>&1 | tee ~/mark3/check.log
```
It checks the file's size, the k200 tables in `~/abstraction/k200` (`river.abs`, `turn.abs`,
`flop.abs`), the free disk and the Python packages, plays 200 hands from the mapped file (which
also checks that the tables are the file's own), then builds the Python bindings with G4's
diagnostic patch into `~/mark3` (it patches `engine/` for a few minutes and puts it back). Normal
output:
```
strategy file: 5,881,958,696 bytes
tables: river.abs 123,332,276 bytes
tables: turn.abs 14,289,343 bytes
tables: flop.abs 1,449,675 bytes
free disk where --work is: 11.8 GB
machine: system Darwin, ...
check: done
...
bindings reading: built in /Users/.../mark3/py-reading
DONE: check bindings
```
The `STOP:` lines you might see here, and what to do:
- `no strategy file at ...`, or `... is N bytes, not 5,881,958,696`: the download hasn't
  finished, or the file is somewhere else. Wait for it, or tell the manager where it is.
- `no river.abs in .../abstraction/k200: the k200 tables are missing`: build them (under half
  an hour, about 3 GB of memory), then run step 2 again; the check confirms they are the
  file's own.
  ```
  cd ~/pokerscribe && caffeinate -i cargo build --release --manifest-path engine/Cargo.toml -p abstraction --bin abstraction-build && caffeinate -i engine/target/release/abstraction-build build --out ~/abstraction/k200 --buckets 200
  ```
- `only N GB free`: step 0, then step 2 again.
- `engine/ has changes`: an earlier bindings step stopped halfway. Run
  `cd ~/pokerscribe && git checkout engine`, then step 2 again.
- Anything else: send the manager `cd ~/pokerscribe && tail -25 ~/mark3/check.log`.

**3. The loss split.** About 3 hours, in the background.
```
cd ~/pokerscribe && nohup caffeinate -i .venv/bin/python docs/research/runs/s0/mac_mark3/mark3.py split-training split-heldout split-report > ~/mark3/split.log 2>&1 &
```
Check on it:
```
cd ~/pokerscribe && tail -3 ~/mark3/split.log
```
22 table runs of about 8 minutes each (`split-r-<table>`, then `split-n-<table>`, for the seven
training tables and the four held-out ones; the first takes a minute or two more while the file
is read once to check it), then the report. Finished: the last line is `DONE: split-training
split-heldout split-report`, and above it are a table (a row a table, then the two `pooled`
rows) and the line `training tables: the strategy's share of the loss is ...`. On a `STOP:`,
send the manager:
```
cd ~/pokerscribe && tail -25 ~/mark3/split.log
```

**4. LBR6 fcpa6.** About 2 minutes, in the window.
```
cd ~/pokerscribe && caffeinate -i .venv/bin/python docs/research/runs/s0/mac_mark3/mark3.py lbr6 2>&1 | tee ~/mark3/lbr6.log
```
It ends with a line `lbr6 fcpa6: LBR6 fcpa6 against ... bb/100 ...` and `DONE: lbr6`.

**5. The spot bank.** 2.5 to 4.5 hours, in the background: the harvest about 20 minutes, the
build 2 to 4 hours (it can take longer: Mark 3's spots are not the lab's), the checks seconds.
```
cd ~/pokerscribe && nohup caffeinate -i .venv/bin/python docs/research/runs/s0/mac_mark3/mark3.py bank-harvest bank-build bank-check > ~/mark3/bank.log 2>&1 &
```
Check on it:
```
cd ~/pokerscribe && tail -3 ~/mark3/bank.log
```
First the five lineups, each ending with a line like `harvest L1: 1.52 GB harvested, 13.4 MB
kept, the rest deleted`; then `bank-mix`; then the line `bank-build: ...`, which stays the last
line for hours. The build's own progress, a line a solve:
```
cd ~/pokerscribe && tail -3 ~/mark3/logs/bank-build.err
```
Then the two checks: their `exit 1` is expected (the spots were found as this file's mistakes,
so each should be over its tolerance), each followed by a line `bank check own: ... spots over
their tolerance` (and `lab`). Finished: `DONE: bank-harvest bank-build bank-check`.

If the build is still running 12 hours after it started (the time is on its line): stop it with
`pkill -f 'bank build'`. The log then shows a `STOP:` for the build, the one expected `STOP:`.
Check the file on the lab bank alone (seconds), then go on to step 6:
```
cd ~/pokerscribe && caffeinate -i .venv/bin/python docs/research/runs/s0/mac_mark3/mark3.py bank-check 2>&1 | tee ~/mark3/bank-check.log
```
On any other `STOP:`, send the manager `cd ~/pokerscribe && tail -25 ~/mark3/bank.log`.

**6. LBR6-wide-T (optional). Don't run it as written on the 8 GB Mac.** The container's
estimate was 1 to 1.5 hours; on the Mac (3 Dec 2026) it ran about 9.5 hours without finishing
and was stopped, with about 70 MB resident: the 5.9 GB file's pages did not stay in memory
(`mac_mark3/RESULT.md`, section 4). Skip it, or first time 200 deals (add `--wide-deals 200`
after `lbr6-wide`) and stop it if it isn't done in 30 minutes.
```
cd ~/pokerscribe && nohup caffeinate -i .venv/bin/python docs/research/runs/s0/mac_mark3/mark3.py lbr6-wide > ~/mark3/wide.log 2>&1 &
```
Check on it with `cd ~/pokerscribe && tail -3 ~/mark3/wide.log`: one line while it runs (it
prints nothing more until its end), then `lbr6 wide-t: ...` and `DONE: lbr6-wide`.

**7. The zip.** Seconds, in the window.
```
cd ~/pokerscribe && .venv/bin/python docs/research/runs/s0/mac_mark3/mark3.py pack && ls -l ~/mark3/results.zip
```
It prints `pack: .../mark3/results.zip, 25.3 MB: send this file to the manager` (the size will
differ) and `DONE: pack`. Send `~/mark3/results.zip` to the manager (in Finder: Go, Home,
`mark3`); it holds everything, so there is nothing else to copy. Keep `~/mark3` and the file
until the manager says otherwise.

**Measured on the Mac** (3 Dec 2026, `mac_mark3/RESULT.md`): steps 2 to 5 took 2.9 hours (the
split 1.7, the bank's build 1.1); step 6 did not finish in 9.5 hours (above).

**Steps 3 to 7 in one go, overnight (instead).** After step 2, this one command runs them in
turn (8 to 10 hours was the estimate) and stops at the first problem. On the 8 GB Mac take
`lbr6-wide` out of it (step 6):
```
cd ~/pokerscribe && nohup caffeinate -i .venv/bin/python docs/research/runs/s0/mac_mark3/mark3.py split-training split-heldout split-report lbr6 bank-harvest bank-build bank-check lbr6-wide pack > ~/mark3/all.log 2>&1 &
```
Check on it with `cd ~/pokerscribe && tail -3 ~/mark3/all.log`. Finished: the last line is
`DONE: ...`; send `~/mark3/results.zip`. A `STOP:`: send the manager
`cd ~/pokerscribe && tail -25 ~/mark3/all.log`. If the bank's build is still running 12 hours
after its line's time, stop it as in step 5, then run step 5's `bank-check` command, then steps
6 and 7.

---

**What the container measured** (A4's stand-in of the same size with made-up probabilities, 4
Xeon cores at 2.1 GHz, a cgroup cap of 8 GiB standing in for the Mac). Memory is private memory
summed over every process of the step (what the system can't drop), with the cgroup's peak
beside it where file pages make it larger (the strategy file's pages and the files a step reads
or writes, which the system can drop). The stand-in plays as no trained file would (it calls
and raises where Mark 3 wouldn't), so its results mean nothing and its times are a guide only;
an M3's cores are faster than these, and it has no fan. Records:
`docs/research/runs/s0/mac_mark3/dryrun/` (`small_*` every step at small sizes, `full_*` the
full-size ones, `build_probes.jsonl` the two solves, `harvest_*` the harvest trimmed lineup by
lineup).

| Step | Here | Memory here, GiB | On the Mac, expected |
| --- | --- | --- | --- |
| check | 4.7 s | 0.42 | seconds |
| bindings | 43 to 47 s (one build; the engine built already) | 0.65 (cargo) | 5 to 15 minutes |
| split-training, split-heldout | 470 to 496 s a table run (6,000 hands, 4 workers sharing the file), so 2.9 hours for the 22 | 0.50 in all; cgroup 6.1 at the first run (the file read for its checksum), 0.53 after | 2 to 3 hours |
| split-report | 7 s | 0.10 | seconds |
| lbr6 (fcpa6) | 75 s for 20,000 deals (120,000 hands, 430 a second a thread) | 0.46 | 2 minutes |
| bank-harvest | 689 s for the five lineups (132, 319, 83, 145 and 10 s), each trimmed in 1 to 30 s (99 s in all), the mix 1 s; 6.9 GB harvested, at most 2.24 GB on the disk at a time, 51 MB kept | 0.43; cgroup up to 2.6 (the lineup's file as it is written) | 15 to 20 minutes; at most about 2.5 GB of disk at a time |
| bank-build | not run at full size (the stand-in's candidates come from made-up play, so its time would say little); the lab's build of the same quotas: 55 solves in 6,081 s on 4 threads, the longest 1,084 s. Alone under the cap: its turn spot `off-tree-t2-101-213-12` 876 s on 4 threads, its three-way river `all-in-read-r3-104-45799-17` 991 s on 1 thread | 1.25 (the turn solve; the river 0.01) | 2 to 4 hours, under 1.5 GiB |
| bank-check | 4.7 s each | 0.45 | seconds |
| lbr6-wide (wide-T) | 40 s for 200 deals (8.4 hands a second a thread), so about an hour for 20,000 | 0.46 | 1 to 1.5 hours was the estimate; measured: stopped after about 9.5 hours unfinished (`mac_mark3/RESULT.md`) |
| pack | seconds (4.4 MB at the small sizes) | | seconds, tens of MB |

Every step also ran end to end at small sizes first (60 hands a table, 2,000 a lineup, a bank
of two spots, 20 and 1 deals of LBR6): every command worked, `bank-check` exited 1 as expected,
`bindings` left `engine/` as it was, the counterfactual's runs changed hands where raises were
read as all in (so the patched bindings were the ones used), and `pack` wrote the zip. After
main moved (#137, #138, #139), `check`, `bindings`, a small split and every engine step ran again
on the merged tree. Since #139 the counterfactual is main's read rule (`read=never-all-in`, no
second build): the small split gives the same hands, as built and in the counterfactual, as G4's
patches did before it. The harvest's trimming gives the same `cand.jsonl` byte for byte as mixing the
five full files, on the stand-in's full 6.9 GB harvest and on a small one, and the same `bank
check`.
