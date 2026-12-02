# Mark 3 on the Mac: the EV lost to limps at full scale (brief)

A brief for a local Claude Code session on Kevin's 8 GB M3 MacBook Air, in `~/pokerscribe` (zsh).
Kevin pastes everything below the line as one message. Written by the limp alternatives' worker
for Manager Fred (2 Dec 2026). It measures, on Mark 3's own file (the six-max 1,024M blueprint,
`strategy-1024000000.bps`, 5.9 GB, memory-mapped), the quantity the lab measured on small
blueprints (`LIMP_ALTERNATIVES.md`, section 3): how much more Mark 3 gains over a lab blueprint of
the same tree in hands where a bot limped before it acts than in the same deals where that bot
folds instead (G, a paired difference in differences, pre-registered in
`docs/research/experiments.md`, "S1a: limps without the whole tree, pre-registered").

- **Why the Mac**: Mark 3 lives there; nothing else can play it at full scale for $0.
- **What it needs**: the PR that adds this brief merged into main; Mark 3's file and its k200
  tables where MAC_MARK3.md put them (`~/phase8/six-lean-1/`, `~/abstraction/k200`); about 4 GB of
  free disk. No download, no cloud.
- **What it does**: builds the lab's k10 tables (a minute), trains the lab reference S on them
  (64M iterations, the pre-registered spec, MAC_TRAIN_TIME, 1.1 GB), then plays S against Mark 3 at
  the seven training tables, original and twin (every bot's limp a fold), 6,000 hands a table:
  14 runs, MAC_TABLES_TIME. In all MAC_TOTAL_TIME, in steps that can stop and run again.
- **What comes back**: `~/limps/results.zip` (a few MB), which Kevin sends to the manager.
- **Seeds** (`docs/research/seeds.json`, `s1a-limp-alternatives`): the tables 1,301,761 to
  1,301,767; training seed 1.

Every step ran here first, end to end, with a lab file in Mark 3's place under an 8 GiB memory
cap: "What the container measured", at the end.

---

You are running one measurement on this Mac: how much Mark 3 (the six-max 1,024M blueprint,
5.9 GB, memory-mapped) loses in pots where a bot limped, against a small lab blueprint of the
same tree. One script runs each step and records its seconds and memory:
`docs/research/runs/phase8b/s1a/limp_alternatives/mac_limps.py` (read its docstring; read other
files only if a step needs it). At the end you report to Kevin.

**Rules, for the whole session**
- Never write a project, bucket, service account or billing account name in a reply, a file
  you write or the repo. Tool output may show them; write `<project>`, `<bucket>`.
- Nothing in the cloud: no `tools.cloud` command at all. Never launch, resume, recover or clean up
  a machine.
- Don't commit, push or edit the repo's files. Besides step 1's builds, write only under
  `~/limps` and `~/abstraction/k10`; delete nothing outside them.
- Close other apps first (a browser holds gigabytes). Keep the Mac on power, lid open, on a hard
  surface. The long commands start with `caffeinate -i`, so the Mac stays awake.
- Any command that can take over five minutes runs in the background: start it with your Bash
  tool's background mode, then check `tail -3` of its log every 15 to 30 minutes. Don't wait on it
  in one call. A stopped step runs again from where it was with the same command.
- Stop and ask Kevin on anything unexpected: a line starting `STOP:`, an exit other than 0, a
  `WARNING:` about swap or memory, or a step past twice its time below.

Every command is whole: run each as it stands (shell variables don't carry over between your
commands). The script's defaults are this Mac's paths: `--file
~/phase8/six-lean-1/strategy-1024000000.bps --tables-k200 ~/abstraction/k200 --k10
~/abstraction/k10 --work ~/limps`.

**1. Pull and build.** About 10 to 15 minutes.
```
cd ~/pokerscribe && git fetch origin && git checkout main && git pull --ff-only
cd ~/pokerscribe && git status --short
cd ~/pokerscribe && ls docs/research/runs/phase8b/s1a/limp_alternatives/mac_limps.py
cd ~/pokerscribe && df -h ~ | tail -1
cd ~/pokerscribe && cargo build --release --manifest-path engine/Cargo.toml -p blueprint -p abstraction --bins
cd ~/pokerscribe && .venv/bin/python -m pip install --quiet ./engine/crates/py
cd ~/pokerscribe && .venv/bin/python -c "import treys, numpy, pokerscribe_engine; print('python ok')"
cd ~/pokerscribe && mkdir -p ~/limps
```
`git status` must print nothing; the script must be there; at least 4 GB available; both builds
must end without an error and the last check must print `python ok`. Otherwise stop and ask
Kevin. (The bindings install updates the project's own package in `.venv`, as `setup_mac.sh`
does.)

**2. Check.** Seconds.
```
cd ~/pokerscribe && .venv/bin/python docs/research/runs/phase8b/s1a/limp_alternatives/mac_limps.py check > ~/limps/check.log 2>&1; tail -8 ~/limps/check.log
```
It reads Mark 3's size (5,881,958,696 bytes), the k200 tables, the disk, the programs and the
Python packages, and ends with `DONE: check`.

**3. The k10 tables and the lab blueprint S.** MAC_TRAIN_TIME; in the background.
```
cd ~/pokerscribe && caffeinate -i .venv/bin/python docs/research/runs/phase8b/s1a/limp_alternatives/mac_limps.py k10 train > ~/limps/train.log 2>&1
```
`k10` builds the lab's bucket tables in `~/abstraction/k10` (about a minute, 3 GB) and compares
their checksums with the container's (a `WARNING:` if they differ: fine, report it). `train`
trains S to 64M iterations on 4 threads, saving every 10 minutes (stopped, it goes on from the
last save). Done when the log ends with `DONE: k10 train`.

**4. The tables.** MAC_TABLES_TIME; in the background.
```
cd ~/pokerscribe && caffeinate -i .venv/bin/python docs/research/runs/phase8b/s1a/limp_alternatives/mac_limps.py tables report > ~/limps/tables.log 2>&1
```
`limp_tables.py` at each of the seven training tables, S against Mark 3, 6,000 hands, first as
the table is, then the twin table (every limp a fold, the same deals): 14 runs, one file each in
`~/limps/tables/`. Then `report` writes `~/limps/report.txt`: G per table and pooled. Done when
the log shows the table and `DONE: tables report`.

**5. Pack and report.**
```
cd ~/pokerscribe && .venv/bin/python docs/research/runs/phase8b/s1a/limp_alternatives/mac_limps.py pack
cd ~/pokerscribe && ls -l ~/limps/results.zip
```
Tell Kevin: each step's time (from the logs), any `WARNING:` line, the pooled line of
`~/limps/report.txt` and its last line, and that `~/limps/results.zip` is ready to send to the
manager. Don't interpret the numbers; the manager's session writes them up.

## What the container measured

MAC_DRY_RUN
