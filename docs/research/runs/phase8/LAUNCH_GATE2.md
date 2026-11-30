# Phase 8 gate, part 2 (G4): launch brief

A brief for a local Claude Code session on Kevin's Mac, in `~/pokerscribe`. Kevin pastes
everything below the line as one message. It launches and watches part 2 of the Phase 8 gate
(about 1 to 2 hours on a rented machine), then writes its report. Kevin approved the gate's
cap, $55 for both parts together, on 30 Nov 2026 (relayed by Manager Fred); this part's own cap
is the other $40 of it, already in the settings example.

The plan is `README.md` in this folder: section 4, "B0 six-max", "Held-out tables" and "The
gate" (the G4 row), and section 6; the job is `tools/phase8_gate/g4.py` (its docstring has every
step). Where they differ from this brief, the brief wins (it never raises a cap). **Part 2
alone decides nothing**, as part 1 alone doesn't: the gate passes, and the 1,024M file is
promoted (the file Phase 8b and the app use), only if part 1 and part 2 both pass. Part 2 runs
after part 1's machine is gone: the CPU quota holds one of them at a time.

---

You are launching and watching part 2 of the Phase 8 gate (cloud, about 1 to 2 hours, capped
at $40), then reporting its result. A rented 64-core machine takes the strategy file the
calibration certified (1,024M iterations, from its run in the bucket), builds the engine's
Python bindings, and plays the file against B0, the app's frozen rule engine: in the arena,
the file among five B0 (a sizing match, the gate's match and its repeat), and in the simulator,
the file in the app's seat against B0 in the same seat on the same hands at the four held-out
tables (and their repeat), then two reported runs. It writes a summary. The programs play only
each other and the simulator's bots: nothing talks to any poker site. The plan is
`docs/research/runs/phase8/README.md`, section 4; read only what a step below needs.

**Rules, for the whole session**
- Never write a project, bucket, service account or billing account name in a reply, a file you
  write or the repo. Tool output will show them; write `<project>`, `<bucket>`, `<account>`.
- The gate's cap is $55 for both parts, approved by Kevin on 30 Nov 2026. This part's
  `BUDGET_USD` is 40; never raise it. Never `resume` or relaunch after the cap stops the run.
- Part 2 alone decides nothing, and nothing in it is run again: a result that misses is not
  measured again with more deals or other seeds (README, "Fixed once the run starts").
- On anything unexpected, stop and ask Kevin. Don't stop, resume or delete anything he hasn't
  asked for here. Never touch another run's machine (the Phase 7 Slumbot run's,
  `ps-hu-phase7-slumbot`, may still be live, until about 2 Dec) or the `six-lean-1` and
  `six-lean-1-gate1` folders in the bucket (they stay as they are).
- Don't commit or push. Rule 4 holds: no automated play on live sites, nothing on a platform
  that hasn't allowed it.

**1. Pull.** Nothing is built on the Mac: `tools/cloud` and the job are standard-library
Python, and the rented machine builds the Rust engine and the bindings from this checkout's
`engine/`, and runs B0 from its `app/` and `tools/`, so the tree must be main as it is.
```
cd ~/pokerscribe && git checkout main && git pull --ff-only
git status --short                                     # must print nothing
ls tools/phase8_gate/g4.py tools/phase8_gate/requirements-cloud.txt docs/research/runs/phase8/gate2.json
ls tools/b0_arena.py tools/compare.py docs/research/runs/phase8/results/calibration/stages.jsonl
```
A missing file: stop and ask Kevin (the part 2 PR isn't on main yet).

**2. Checks before launch.** Every command after this uses
`S=$HOME/.config/pokerscribe/cloud-phase8-gate2.env` and `--settings "$S"`. Write the
`--settings` flag out each time: zsh doesn't split `P="--settings ..."; cmd $P` into two words,
so that form fails. Shell variables don't carry over between your commands, so set `S` in each
one.
- If `~/.config/pokerscribe/cloud-phase8-gate2.env` is missing: copy
  `docs/research/runs/phase8/cloud-gate2.env.example` there, then fill only its empty
  `PROJECT`, `BUCKET` and `SERVICE_ACCOUNT` from `~/.config/pokerscribe/cloud-phase8-calibration.env`
  (the calibration's: the same bucket, where the file is) with a small script that never prints
  the values and never edits that file. If it exists, don't overwrite it.
- The cap is approved (Kevin, 30 Nov 2026: $55 for both parts; part 2's `BUDGET_USD=40` is in
  the example). Tell Kevin before launching: "Part 2 of the Phase 8 gate (G4, B0): about 1 to 2
  hours, about $1.50 to $3 at $1.51 an hour, capped at $40 of the $55 you approved. Part 2
  alone decides nothing; the gate needs both parts."
- Ask Kevin for today's Spot price of c4a-highcpu-64 in us-central1 and put it in
  `SPOT_PRICE_PER_HOUR` (the file has $1.445888 from 27 Nov 2026; keep it if he has none).
- Then, without printing values:
  ```
  F=~/.config/pokerscribe/cloud-phase8-gate2.env
  grep -cE '^(PROJECT|BUCKET|SERVICE_ACCOUNT)=.+' $F     # 3
  grep -x 'BUDGET_USD=40' $F                              # one line
  K='^(PROJECT|BUCKET|SERVICE_ACCOUNT|SPOT_PRICE_PER_HOUR|BUDGET_USD)='
  diff <(grep -vE "$K" $F) <(grep -vE "$K" docs/research/runs/phase8/cloud-gate2.env.example) && echo same
  C=~/.config/pokerscribe/cloud-phase8-calibration.env
  for k in PROJECT BUCKET SERVICE_ACCOUNT; do [ "$(grep "^$k=" $F)" = "$(grep "^$k=" $C)" ] && echo "$k same"; done
  ```
  Anything else (not 3, not one line, not "same", not three "same"): stop and ask Kevin.
- The bucket tables the file was trained with (Phase 6's, 138 MB): `ls -l ~/abstraction/k200`.
  If the folder is missing or empty, stop and ask Kevin.
- This run's folder in the bucket must be empty (this is its first machine), and the
  calibration's must hold the certified file at its size (names not printed):
  ```
  F=~/.config/pokerscribe/cloud-phase8-gate2.env; B=$(sed -n 's/^BUCKET=//p' $F)
  gcloud storage ls "gs://$B/runs/six-lean-1-gate2/" 2>/dev/null | wc -l       # 0
  gcloud storage ls -l "gs://$B/runs/six-lean-1/artifacts/strategy-*.bps" | awk '/strategy-1024000000\.bps$/ {n = split($NF, p, "/"); print p[n], $1}'
  ```
  The second must show exactly `strategy-1024000000.bps 5881958696` (the size in the
  calibration's `stages.jsonl`; the job refuses another). Not 0, or not this: stop and ask Kevin.
- `python -m tools.cloud --settings "$S" leftovers`: only these may be listed: the bucket, and
  the Phase 7 Slumbot run's machine `ps-hu-phase7-slumbot` (a c4a-highmem-8) and its disk of
  the same name, which may still be live. `(this run)` marks every machine these tools made, so
  that machine carries it too: that alone is not a stop. Write down each live machine and its
  type for the next check. Part 1's machine `ps-six-lean-1-gate1` or its disk listed: stop and
  tell Kevin part 2 waits until part 1 is done and cleaned up (the quota holds one 64-core
  machine). Anything named `ps-six-lean-1-gate2` or `ps-six-lean-1`, or anything else (a
  machine or disk with another name, a static IP, a snapshot, an image): stop and ask Kevin.
- `python -m tools.cloud --settings "$S" check` must end with "all checks passed". It reads the
  project's CPU quota: this machine needs 64 vCPUs, and the limit is 72 with the Slumbot
  machine's 8 in use, so 64 fit. Its quota lines must include "CPUS_ALL_REGIONS has room for 64
  vCPUs" and one of:
  - "C4A CPU quota in us-central1 has room for 64 vCPUs": the usage was read, live machines
    included, so it is enough.
  - "C4A CPU quota (CPUs per VM family) in us-central1 is N, room for 64 vCPUs if no other C4A
    machine runs (usage not read)": N must be 64 plus the CPUs of every live C4A machine you
    wrote down: 72 with the Slumbot machine.
  - Less, a FIX line on a quota, or the quota not read: stop and tell Kevin part 2 waits until
    the Slumbot run ends (about 2 Dec) or for a quota increase.
- `python -m tools.cloud --settings "$S" launch --dry-run` must show c4a-highcpu-64, SPOT, a
  100 GB Hyperdisk Balanced at 4,000 IOPS and 1,000 MiB/s, a build-mode bundle with
  `config/gate2.json`, the pinned wheels file (one wheel, treys) and its trainer files (the
  Python files of `app` and `tools`, the k200 tables and `stages.jsonl`), "price $1.5133/h"
  (with today's Spot price, a little different) and "cap $40.00 buys about 26.4 h", and
  `--max-run-duration` of about 95,200 s (26 h 26 min).

**3. Launch.**
```
mkdir -p ~/phase8
python -m tools.cloud --settings "$S" launch
```
Then ask Kevin to open a second Terminal window, keep the Mac on power and awake, and run there
(the recovery loop restarts the machine after a Spot preemption; it must outlive this session):
```
cd ~/pokerscribe && caffeinate -i python -m tools.cloud --settings $HOME/.config/pokerscribe/cloud-phase8-gate2.env recover 2>&1 | tee -a ~/phase8/gate2-recover.log
```

**4. Watch** every 20 to 30 minutes, not more often: one
`python -m tools.cloud --settings "$S" watch` (no `--every`),
`python -m tools.cloud --settings "$S" logs -n 5`, and `tail -5 ~/phase8/gate2-recover.log`.
Write down the time each phase starts. Healthy:
- machine RUNNING; trainer running, crashes 0;
- the first 15 to 25 minutes or so: boot, the Rust build, copying the bucket tables, installing
  the pinned wheel (treys), then `reusing strategy-1024000000.bps` (5.9 GB) in the logs;
- then `watch`'s progress counts the job's steps, 0 to 15: `bindings` (the Python bindings,
  `cargo build`, a minute or two), `b0-size` (a few minutes), `b0-gate` and `b0-repeat` (about
  7 minutes each at 10,000 deals, longer if N is bigger), the eight held-out table runs
  (`tables-8501-heldout` to `tables-8551-wildcards`, a minute or two each), `b0-one`,
  `tables-8501-stations` and `tables-8501-mixed`, then `"event":"done"`;
- after the sizing match, a step line `"step":"b0-size"` with `"deals"`: N, at least 10,000.
  Write it down;
- memory: `watch`'s trainer figure is the job's own small process; the machine's figure on the
  same line is the one to read: about 100 GB used while the arena runs (16 processes, each with
  its own copy of the file), well under that during the tables;
- artifacts growing (`g4-*.json`, `g4-summary.md`, the bindings `g4-pokerscribe_engine.abi3.so`),
  no failed uploads;
- cost rising about $1.51 an hour;
- a restart after a preemption is normal (at most 10): the job finds the file and its results
  on the disk, checks the file's sha256 against the first start's, and runs again only the step
  it was in.

Stop and ask Kevin if:
- `recover` exits before the run is done (restarts used up, a stop not by a preemption, setup
  stuck), or the cap stops the run;
- no new step line for 45 minutes once the job has started;
- a crash, a repeated failed upload, an error, "refused" or a WARNING appears (the job refuses,
  exit 2, if the file isn't the certified one, if the machine's memory can't hold the arena's
  16 processes, or if the bindings can't be built);
- the machine's memory passes 118 GB.

**5. On finish** (`gate2-recover.log` ends with "finished: the run is done", or the cap stopped
the run, and `recover` has exited):
```
python -m tools.cloud --settings "$S" artifacts --download ~/phase8/gate2 --only 'g4-*'
python -m tools.cloud --settings "$S" watch                 # the final cost line
python -m tools.cloud --settings "$S" cleanup --yes         # deletes the machine and its disk, keeps the bucket
python -m tools.cloud --settings "$S" leftovers             # the bucket (and the Slumbot run's if live)
```
Keep the bucket as it is.

**6. Report.** Write `~/phase8/gate2-report.md` with:
- `~/phase8/gate2/g4-summary.md`, verbatim (if the cap stopped the run, its last version: what
  was measured, the rest "pending");
- from `g4-summary.json`: `g4`, the arena's and the tables' `state`, and N (`arena.n.deals`);
- the certified file's sha256 from `g4-plan.json` and, if part 1 has run and
  `~/phase8/gate1/gate-plan.json` is there, its `sha256` for `1024000000`, and whether the two
  are the same (not the same: say so first, in bold);
- the final cost line;
- the leftovers after cleanup, as kind and dollars a month, names replaced as above;
- every incident with its UTC time (preemptions, restarts, warnings, what Kevin decided), and
  the time each phase started;
- the launch and end times, and `git rev-parse --short HEAD`.

Check the file for any project, bucket or account name, then tell Kevin it is ready to send to
the manager session (or to paste its text back there), with the folder `~/phase8/gate2`. Say
that part 2 alone decides nothing: the gate needs both parts.

---
