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
  tables where MAC_MARK3.md put them (`~/phase8/six-lean-1/`, `~/abstraction/k200`); about
  2 GB of free disk (18 GB are free). No download, no cloud.
- **What it does**: builds the lab's k10 tables (a minute), trains the lab reference S on them
  (MAC_TRAIN_TIME, 0.9 GB of disk, 1.7 GB of memory at its peak), then plays S against Mark 3 at the seven training
  tables, original and twin (every bot's limp a fold), 6,000 hands a table: 14 runs,
  MAC_TABLES_TIME. **In all about MAC_TOTAL_TIME**, one background command that can stop and run
  again.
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

Every step ran here first, end to end, with a lab file in Mark 3's place under an 8 GiB memory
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

**2. Start the run** (MAC_TOTAL_TIME, in the background).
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

MAC_DRY_RUN
