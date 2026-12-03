# Mark 3 on the Mac: the EV lost to limps at full scale (brief)

Steps for Kevin to run in Terminal on his 8 GB M3 MacBook Air (no Claude Code there), in
`~/pokerscribe`. Written by the limp alternatives' worker for Manager Fred (2 Dec 2026). It
measures, on Mark 3's own file (the six-max 1,024M blueprint, `strategy-1024000000.bps`, 5.9 GB,
memory-mapped), the quantity the lab measured on small blueprints (`LIMP_ALTERNATIVES.md`,
section 3): how much more Mark 3 gains over a lab blueprint of the same tree in hands where a
bot limped before it acts than in the same deals where that bot folds instead (G, a paired
difference in differences, pre-registered in `docs/research/experiments.md`, "S1a: limps
without the whole tree, pre-registered").

- **Why the Mac**: Mark 3 lives there; nothing else can play it at full scale for $0.
- **What it needs**: the PR that adds this brief merged into main; Mark 3's file and its k200
  tables where the A4 brief put them (`runs/a4/MAC.md`: `~/phase8/six-lean-1/`,
  `~/abstraction/k200`); about 2 GB of free disk (18 GB are free). No download, no cloud.
- **What it does**: builds the lab's k10 tables (a minute), trains the lab reference S on them
  (45 to 80 minutes, 0.9 GB of disk, under 2 GB of memory), then plays S against Mark 3 at the
  seven training tables, original and twin (every bot's limp a fold), 6,000 hands a table: 14
  runs, 20 to 65 minutes. **In all about 2 hours of the Mac (1.5 to 3)**: step 1 in the window
  (10 to 15 minutes), then one background command (1 to 2.5 hours) that can stop and run again.
- **What comes back**: `~/limps/results.zip` (a few MB), which Kevin sends to the manager.
- **Seeds** (`docs/research/seeds.json`, `s1a-limp-alternatives`): the tables 1,301,761 to
  1,301,767; training seed 1.
- **Why the Mac trains S rather than receiving it**: S's file (0.32 GB) is too large for the
  repository, and training on 4 threads is not reproducible bit for bit (two runs here to 1M
  iterations differ in 24.7M of their 321M bytes; on 1 thread the file is the same but for the
  time in its header, but that would take 3 to 4 hours on the Mac). So the Mac's S is a fresh
  sample of the same training (same spec, seed and iterations), not the lab's file. That keeps
  the measurement sound: the same S plays at the original and twin tables, so G stays paired;
  only the comparison with the lab's figures carries the difference between two samples of S.

Every step ran here first, end to end, on a full-size Mark 3 stand-in under an 8 GiB memory
cap: "What the container measured", at the end.

---

**Before you start.** Close other apps (a browser holds gigabytes). Keep the Mac on power, lid
open, on a hard surface (it has no fan: heat slows it). Nothing here touches the cloud or your
accounts, and it writes only under `~/limps` and `~/abstraction/k10` (besides step 1's builds).
Copy each command whole; each starts with `cd ~/pokerscribe && `.

**1. Update and build** (10 to 15 minutes).
```
cd ~/pokerscribe && git fetch origin && git checkout main && git pull --ff-only
cd ~/pokerscribe && git status --short
cd ~/pokerscribe && cargo build --release --manifest-path engine/Cargo.toml -p blueprint -p abstraction --bins
cd ~/pokerscribe && .venv/bin/python -m pip install --quiet ./engine/crates/py
cd ~/pokerscribe && mkdir -p ~/limps && .venv/bin/python docs/research/runs/phase8b/s1a/limp_alternatives/mac_limps.py check
```
The second command must print nothing. The builds must end without `error`. The last must end
with `DONE: check`; if it prints a `STOP:` line, send that line to the manager and stop here.
(If it says the k200 tables are missing, build them first: `cd ~/pokerscribe &&
engine/target/release/abstraction-build build --out ~/abstraction/k200 --buckets 200`, under
half an hour.)

**2. Start the run** (1 to 2.5 hours, in the background).
```
cd ~/pokerscribe && nohup caffeinate -i .venv/bin/python docs/research/runs/phase8b/s1a/limp_alternatives/mac_limps.py k10 train tables report pack > ~/limps/run.log 2>&1 &
```
You can close Terminal; the Mac must stay awake and on power (`caffeinate` keeps it awake while
the run lasts, as long as the lid is open).

**3. Check on it** whenever you like:
```
cd ~/pokerscribe && tail -5 ~/limps/run.log
```
It prints a line as each part starts and ends (the training, then 14 table runs). It is done
when the last line starts with `DONE:`.

- **If the Mac slept, restarted or the run stopped**: run step 2's command again. It goes on
  from where it was (the training from its last save, the tables one run at a time).
- **If a line starts with `STOP:` or `WARNING:`**: send `~/limps/run.log` to the manager.
- **If you need the Mac back**: `cd ~/pokerscribe && pkill -f mac_limps.py; pkill -f 'blueprint train'; pkill -f limp_tables.py`,
  then step 2 later.

**4. Send** `~/limps/results.zip` to the manager (`cd ~/pokerscribe && ls -l ~/limps/results.zip`
shows it is there).

## What the container measured

Every step of step 2 ran here end to end, alone on this container's 4 Xeon cores at 2.1 GHz,
under a cgroup cap of 8 GiB standing in for the Mac (`limp_alternatives/mac_limps.py ... --cap-gb
8`), on a Mark 3 stand-in: `examples/standin_strategy` on Phase 8's spec, Mark 3's game, layout and
size (5,881,958,724 bytes) with made-up probabilities, and k200 tables built here. The stand-in
plays as no trained file would, so its G means nothing; its times and memory are the guide. To
keep the dry run short, S trained to 4M iterations and each table played 2,004 hands; the full
run's times below scale those (and S's 64M from the lab's own run). Records:
`limp_alternatives/dryrun/` (`steps.jsonl`, `machine.json`, `report.txt`).

| Step | Here | Memory here (private; cgroup peak with file pages) | The full run, here | On the Mac, expected |
| --- | --- | --- | --- | --- |
| check | seconds | | seconds | seconds |
| k10 | 58 s, the checksums the lab's | 2.64 GiB; 2.88 | 1 minute | 1 to 2 minutes |
| train | 177 s to 4M iterations | 1.38 GiB; 1.96 (the lab's S at 64M: 1.72 GB resident) | 62 minutes (the lab's S: 3,734 s to 64M, alone) | 45 to 80 minutes |
| tables | 14 runs of 2,004 hands: 1,220 s in all; the first 298 s (the 5.9 GB file read in, cold), the rest 34 to 117 s | 0.88 GiB; 6.55 at the first run (the file's pages), 0.94 after | 25 to 50 minutes (scaled to 6,000 hands; the stand-in plays differently from S in 67 to 75% of hands, each replayed 6 times, where two trained files differ in 15 to 21%, so the high end) | 20 to 65 minutes |
| report, pack | under a second; `results.zip` 0.4 MB | 0.02 GiB | seconds | seconds |

No Mac speed has been measured for this project yet. "On the Mac" assumes 0.7 to 1.3 times this
container's time: an M3's cores are faster than these Xeon threads, but the Air has no fan, and
macOS needs part of the 8 GB, so Mark 3's pages may be read from the disk more than once.
`steps.jsonl` on the Mac records each step's seconds, peak memory and swap, which will calibrate
the next brief.

