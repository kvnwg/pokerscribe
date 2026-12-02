# Mark 3 on the Mac: the loss split, the spot bank and LBR6 (brief)

A brief for a local Claude Code session on Kevin's 8 GB M3 MacBook Air, in `~/pokerscribe` (zsh).
Kevin pastes everything below the line as one message. Written by worker session S0 - 2 for
Manager Fred (2 Dec 2026). It runs three of S0's measurements (ROADMAP 4.0) on Mark 3's own file,
the six-max 1,024M blueprint (`strategy-1024000000.bps`, 5.9 GB), memory-mapped:

- **S0-min item 7, G4's loss split and its counterfactual**: G4's diagnosis
  (`runs/phase8/g4_diagnosis/`) as built and with no raise read as all in, at the seven training
  tables (the decision: if the strategy's share of the loss is over half, L3 goes to Kevin) and
  the four held-out tables (reported beside G4's 6M figure, never a choice);
- **the spot bank on Mark 3's play** (`spot_bank.md`, "On Mark 3"): the harvest against the
  training set's bots, the build with `data/spot_bank`'s quotas, and `bank check` of the file on
  its own bank and on the repository's lab bank;
- **LBR6 fcpa6**, and **LBR6-wide-T** last (the longest; optional).

One script runs every step and records its time and memory: `mac_mark3/mark3.py` (its
docstring lists the steps). It needs the PR that adds this brief merged into main, and the file
on the Mac (Kevin is downloading it to `~/phase8/six-lean-1/`). It costs no machine time: it
launches nothing and never touches the cloud. It needs about 15 GB of free disk (the harvest's
files, up to a few GB, are the largest) and about 7 to 9 hours in all (about 7 here), in steps
that can stop and run again; the longest are the loss split (about 3 hours) and the bank's build
(2 to 4 hours, the one step whose time on Mark 3 is not known: flagged at 12 hours). The results come back as `~/mark3/results.zip`
(tens of MB), which Kevin sends to the manager; a cloud session writes them up.

Every step ran here first, end to end, on A4's stand-in for Mark 3 (`runs/a4/`: the same game,
header and size, made-up probabilities) under an 8 GiB memory cap: "What the container
measured", at the end. Seeds are registered (`docs/research/seeds.json`): `mark3-g4-split`
(1,300,801), `mark3-bank-harvest` (1,300,811 to 1,300,815), `mark3-lbr6` (1,300,821 and
1,300,822).

---

You are running three measurements on this Mac, on Mark 3's file (the six-max 1,024M blueprint,
5.9 GB) memory-mapped in 8 GB: G4's loss split and its counterfactual (S0-min item 7 in
`docs/research/ROADMAP.md`), the spot bank on Mark 3's own play, and LBR6. One script runs each
step and records its seconds and memory: `docs/research/runs/s0/mac_mark3/mark3.py` (read its
docstring; read other files only if a step needs it). At the end you report to Kevin.

**Rules, for the whole session**
- Never write a project, bucket, service account or billing account name in a reply, a file
  you write or the repo. Tool output may show them; write `<project>`, `<bucket>`.
- Nothing in the cloud: no `tools.cloud` command at all (the file is on this Mac already).
  Never launch, resume, recover or clean up a machine.
- Don't commit, push or edit the repo's files. The `bindings` step patches `engine/` for a few
  minutes and restores it itself; only if it stops halfway (`git status` then shows two files
  under `engine/`), run `git checkout engine` and run the step again.
- Write only under `~/mark3`; delete nothing outside it.
- Close other apps first (a browser holds gigabytes). Keep the Mac on power, lid open, on a
  hard surface (it has no fan: heat slows it). The commands below start with `caffeinate -i`, so
  the Mac stays awake while they run.
- Any command that can take over five minutes (the builds of step 1 included) runs in the
  background: start it with your Bash tool's background mode, then check `tail -3` of its log
  every 15 to 30 minutes. Don't wait on it in one call. A step stopped for any reason runs again
  from where it was with the same command (a table's run, a lineup, at a time; the bank's build
  from its start).
- Stop and ask Kevin on anything unexpected: a line starting `STOP:`, an exit other than the
  ones named below, swap growing by more than 2 GB during a command or free memory under 5%
  (the script prints both after each command), or a step past twice its time below.

Every command is whole: run each as it stands, from `~/pokerscribe` (shell variables don't carry
over between your commands). The script's defaults are this Mac's paths: `--file
~/phase8/six-lean-1/strategy-1024000000.bps --tables ~/abstraction/k200 --work ~/mark3`.

**1. Pull and build.** About 15 minutes.
```
cd ~/pokerscribe && git fetch origin && git checkout main && git pull --ff-only
git status --short                                    # must print nothing
ls docs/research/runs/s0/mac_mark3/mark3.py           # this brief's script is in
command -v cargo || echo 'NO RUST'
df -h ~ | tail -1                                     # at least 15 GB available
cargo build --release --manifest-path engine/Cargo.toml -p bank -p lbr6 --bins
cargo build --release --manifest-path engine/Cargo.toml -p blueprint --example play_bench
.venv/bin/python -c "import treys, numpy; print('python ok')"
mkdir -p ~/mark3
```
Anything from `git status`, a missing file, `NO RUST`, less than 15 GB, a failed build or no
`python ok`: stop and ask Kevin.

**2. The file and the tables.**
```
ls -l ~/phase8/six-lean-1/strategy-1024000000.bps     # 5881958696 bytes
ls -l ~/abstraction/k200                              # river.abs 123332276, turn.abs 14289343, flop.abs 1449675 bytes
```
The file missing or another size (the download may still be running): stop and tell Kevin. The
tables missing: ask Kevin; with his yes, build them (under half an hour, about 3 GB of memory;
the file's checksums must match theirs, which step 3 checks):
```
cargo build --release --manifest-path engine/Cargo.toml -p abstraction --bin abstraction-build
engine/target/release/abstraction-build build --out ~/abstraction/k200 --buckets 200
```

**3. Check and the bindings.** 5 to 15 minutes (the first build of the bindings compiles the
engine; here, with it already built, 1.5 minutes).
```
caffeinate -i .venv/bin/python docs/research/runs/s0/mac_mark3/mark3.py check bindings > ~/mark3/check.log 2>&1
```
In the background; when it ends, `tail -20 ~/mark3/check.log`.
`check` reads the file's size, the tables, the disk, that `engine/` is clean, and plays 200
hands from the mapped file (which checks that the tables are the file's own: their checksums
must match). `bindings` builds the Python bindings twice into `~/mark3` with G4's diagnostic
patches (the reading, and the reading with no raise read as all in), then restores `engine/`.
It ends with `bindings noallin: built in ...`.

**4. The loss split (item 7).** About 3 hours (22 runs of about 8 minutes here); in the
background.
```
caffeinate -i .venv/bin/python docs/research/runs/s0/mac_mark3/mark3.py split-training split-heldout split-report > ~/mark3/split.log 2>&1
```
G4's comparison (`tools/compare.py`'s paired run: B0 against the blueprint in the app's seat,
duplicate deals, 6 replays, 100 big blinds) at each of the seven training tables and the four
held-out ones, 6,000 hands a table, twice: as built and with no raise read as all in. Then
`~/mark3/split/split.txt`: each table and the two sets pooled (bb/100 as built, in the
counterfactual, the gain, and the reading's share of the loss with its 95% interval), and the
decision line, from the training tables only. Done when the log's last lines show that table.

**5. LBR6 fcpa6.** About 2 minutes.
```
caffeinate -i .venv/bin/python docs/research/runs/s0/mac_mark3/mark3.py lbr6 > ~/mark3/lbr6.log 2>&1
```
20,000 deals, each played from every seat (120,000 hands), 4 threads: `~/mark3/lbr6/fcpa6.json`.

**6. The spot bank.** The harvest about 15 minutes, the build 2 to 4 hours (it can take longer:
Mark 3's spots are not the lab's), the checks seconds; in the background.
```
caffeinate -i .venv/bin/python docs/research/runs/s0/mac_mark3/mark3.py bank-harvest bank-build bank-check > ~/mark3/bank.log 2>&1
```
The harvest plays 200,000 hands against each of five lineups of the training set's bots and
keeps the turn and river decisions where G4's mistakes show (a raise read as all in, a call off
the tree, a limp read as an open); the build solves them with a reference solver until each
stratum's quota is met; the check scores the file on the new bank and on the repository's lab
bank. Both checks exit 1, and that is expected: the spots were found as the file's mistakes, so
each should be over its tolerance. The build saves nothing until it ends: stopped, it starts
again from its beginning. If it passes 12 hours, stop it (`pkill -f 'bank build'`; the script
then prints a `STOP:` line for the build, the one expected `STOP:`), say so, run
`caffeinate -i .venv/bin/python docs/research/runs/s0/mac_mark3/mark3.py bank-check > ~/mark3/bank-check.log 2>&1`
(the lab bank only, then), and go on.

**7. LBR6-wide-T (optional).** About 1 to 1.5 hours; in the background.
```
caffeinate -i .venv/bin/python docs/research/runs/s0/mac_mark3/mark3.py lbr6-wide > ~/mark3/wide.log 2>&1
```
20,000 deals, 4 threads: `~/mark3/lbr6/wide-t.json`. It saves only at its end. Ask Kevin before
starting it if he needs the Mac back sooner than that.

**8. Pack and report.**
```
.venv/bin/python docs/research/runs/s0/mac_mark3/mark3.py pack
ls -l ~/mark3/results.zip
```
Report to Kevin, as one message he can pass to the manager session, and nothing else (don't
paste whole files):
- each line of `~/mark3/steps.jsonl`: the step, its exit, seconds, `peak_footprint_bytes` and
  `max_rss_bytes` (GiB), `swap_used_start_bytes` and `swap_used_max_bytes`,
  `memory_free_min_percent`, `pageins_bytes`;
- `~/mark3/split/split.txt` as printed (the table and the decision line);
- the bank: the last lines of `~/mark3/logs/bank-build.out` (each stratum's candidates, solved
  and kept), and the last line of `~/mark3/bank/check-own.txt` and `check-lab.txt`;
- LBR6: from each JSON in `~/mark3/lbr6/`, `all_in_equity` and `a6` (bb/100 and se), `hands`,
  `seconds` and `hands_per_second_per_thread`;
- the macOS version, anything that didn't go as written, and next to each figure the
  container's below where it is far from it.
Kevin sends `~/mark3/results.zip` back. Keep `~/mark3` (and the file) until he says otherwise.

**What the container measured** (A4's stand-in of the same size with made-up probabilities, 4
Xeon cores at 2.1 GHz, a cgroup cap of 8 GiB standing in for the Mac). Memory is private memory
summed over every process of the step (what the system can't drop), with the cgroup's peak
beside it where file pages make it larger (the strategy file's pages and the files a step reads
or writes, which the system can drop). The stand-in plays as no trained file would (it calls
and raises where Mark 3 wouldn't), so its results mean nothing and its times are a guide only;
an M3's cores are faster than these, and it has no fan. Records:
`docs/research/runs/s0/mac_mark3/dryrun/` (`small_*` every step at small sizes, `full_*` the
full-size ones, `build_probes.jsonl` the two solves).

| Step | Here | Memory here, GiB | On the Mac, expected |
| --- | --- | --- | --- |
| check | 4.7 s | 0.42 | seconds |
| bindings | 47 s and 43 s (the engine built already) | 0.65 (cargo) | 5 to 15 minutes |
| split-training, split-heldout | 470 to 496 s a table run (6,000 hands, 4 workers sharing the file), so 2.9 hours for the 22 | 0.50 in all; cgroup 6.1 at the first run (the file read for its checksum), 0.53 after | 2 to 3 hours |
| split-report | 7 s | 0.10 | seconds |
| lbr6 (fcpa6) | 75 s for 20,000 deals (120,000 hands, 430 a second a thread) | 0.46 | 2 minutes |
| bank-harvest | 662 s for the five lineups, then 104 s to mix them; 6.9 GB of files | 0.43; cgroup up to 3.1 (the files written and read) | 15 minutes, a few GB of files (the lab file's were 3.4 GB) |
| bank-build | not run at full size (the stand-in's candidates come from made-up play, so its time would say little); the lab's build of the same quotas: 55 solves in 6,081 s on 4 threads, the longest 1,084 s. Alone under the cap: its turn spot `off-tree-t2-101-213-12` 876 s on 4 threads, its three-way river `all-in-read-r3-104-45799-17` 991 s on 1 thread | 1.25 (the turn solve; the river 0.01) | 2 to 4 hours, under 1.5 GiB |
| bank-check | 4.7 s each | 0.45 | seconds |
| lbr6-wide (wide-T) | 40 s for 200 deals (8.4 hands a second a thread), so about an hour for 20,000 | 0.46 | 1 to 1.5 hours |
| pack | seconds (4.4 MB at the small sizes) | | a minute, tens of MB |

Every step also ran end to end at small sizes first (60 hands a table, 2,000 a lineup, a bank
of two spots, 20 and 1 deals of LBR6): every command worked, `bank-check` exited 1 as expected,
`bindings` left `engine/` as it was, the counterfactual's runs changed hands where raises were
read as all in (so the patched bindings were the ones used), and `pack` wrote the zip.
