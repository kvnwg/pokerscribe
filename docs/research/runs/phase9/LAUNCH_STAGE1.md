# Phase 9, Stage 1 (p9-data): launch brief

A brief for a local Claude Code session on Kevin's Mac, in `~/pokerscribe`. Kevin pastes
everything below the line as one message. It launches and watches Stage 1 of Phase 9 (about 8
to 15 hours on a rented machine), then writes its report. Kevin approved Stage 1's cap, $30, on
30 Nov 2026 (`README.md` in this folder, section 7, "Decided"); it is already in the settings
example.

The plan is `README.md` in this folder: sections 1, 2, 5 and 6 (the `p9-data` row), and section
11 (as built). The job is `tools/valuenet/job.py`, which runs `tools/valuenet/stage1.py` (their
docstrings have every step). Where they differ from this brief, the brief wins (it never raises
a cap). Stage 1 trains the value networks and reads O1; what comes next (Stage 2, Stage 1+ or
stopping the line) is decided by the plan's rules and then by Kevin, not by this session.

**When.** The project's CPU quota is 72. This machine takes 64. The Slumbot match holds 8 until
about 8 AM EST on 2 Dec, and the Phase 8 gate's relaunch holds 64 while it runs. So Stage 1
launches only once the gate's machine and disk are deleted (its `cleanup`); the Slumbot
machine may still be running then (64 + 8 = 72).

---

You are launching and watching Phase 9's Stage 1 (cloud, about 8 to 15 hours, capped at $30),
then reporting its result. A rented 64-core machine takes the heads-up blueprint it512M and
Phase 7's leaf tables, has the search (S) play the blueprint to collect flop positions, solves
42,000 turn positions for training examples, trains the turn network T and the flop-end network
F in two sizes each, and checks F against the leaf tables (O1). It writes a report. The programs
play only each other: nothing talks to any poker site. The plan is
`docs/research/runs/phase9/README.md`; read only what a step below needs.

**Rules, for the whole session**
- Never write a project, bucket, service account or billing account name in a reply, a file you
  write or the repo. Tool output will show them; write `<project>`, `<bucket>`, `<account>`.
- Stage 1's cap is $30, approved by Kevin on 30 Nov 2026. `BUDGET_USD` is 30; never raise it.
  Never `resume` or relaunch after the cap stops the run.
- Nothing in it is run again: a result that misses is not measured again with other seeds or
  more data (README, section 10).
- On anything unexpected, stop and ask Kevin. Don't stop, resume or delete anything he hasn't
  asked for here. Never touch another run's machine (the Slumbot run's `ps-hu-phase7-slumbot`
  may still be live, until about 8 AM EST on 2 Dec) or another run's folder in the bucket
  (`hu-phase7-512m` holds the leaf table parts this run reuses: it is read, never changed).
- Don't commit or push. Rule 4 holds: no automated play on live sites, nothing on a platform
  that hasn't allowed it.

**1. Pull.** Nothing is built on the Mac: `tools/cloud` is standard-library Python, and the
rented machine builds the Rust engine from this checkout's `engine/` and installs PyTorch there,
so the tree must be main as it is.
```
cd ~/pokerscribe && git checkout main && git pull --ff-only
git status --short                                     # must print nothing
ls tools/valuenet/job.py tools/valuenet/requirements-cloud.txt docs/research/runs/phase9/phase9.json docs/research/runs/phase9/cloud-stage1.env.example
```
A missing file: stop and ask Kevin (the Stage 1 launch PR isn't on main yet).

**2. Checks before launch.** Every `tools.cloud` command after this takes
`--settings $HOME/.config/pokerscribe/cloud-phase9-stage1.env`, written out in full as below:
zsh doesn't split `P="--settings ..."; cmd $P` into two words, so that form fails, and shell
variables don't carry over between your commands.
- If `~/.config/pokerscribe/cloud-phase9-stage1.env` is missing: copy
  `docs/research/runs/phase9/cloud-stage1.env.example` there, then fill only its empty
  `PROJECT`, `BUCKET` and `SERVICE_ACCOUNT` from `~/.config/pokerscribe/cloud-phase7.env`
  (Phase 7's: the bucket that holds the leaf table parts) with a small script that never prints
  the values and never edits that file. If it exists, don't overwrite it.
- The cap is approved (Kevin, 30 Nov 2026: $30; `BUDGET_USD=30` is in the example). Tell Kevin
  before launching: "Phase 9 Stage 1 (p9-data): about 8 to 15 hours, about $12 to $23 at $1.48
  an hour, capped at the $30 you approved."
- Ask Kevin for today's Spot price of c4a-highcpu-64 in us-central1 and put it in
  `SPOT_PRICE_PER_HOUR` (the file has $1.445888 from 27 Nov 2026; keep it if he has none).
- Then, without printing values:
  ```
  F=~/.config/pokerscribe/cloud-phase9-stage1.env
  grep -cE '^(PROJECT|BUCKET|SERVICE_ACCOUNT)=.+' $F     # 3
  grep -x 'BUDGET_USD=30' $F                              # one line
  K='^(PROJECT|BUCKET|SERVICE_ACCOUNT|SPOT_PRICE_PER_HOUR)='
  diff <(grep -vE "$K" $F) <(grep -vE "$K" docs/research/runs/phase9/cloud-stage1.env.example) && echo same
  C=~/.config/pokerscribe/cloud-phase7.env
  for k in PROJECT BUCKET SERVICE_ACCOUNT; do [ "$(grep "^$k=" $F)" = "$(grep "^$k=" $C)" ] && echo "$k same"; done
  ```
  Anything else (not 3, not one line, not "same", not three "same"): stop and ask Kevin.
- The files the job takes from the Mac: the blueprint (about 0.5 GB) and the bucket tables:
  ```
  ls -l ~/phase6/run1/strategy-512000000.bps
  ls ~/abstraction/k200
  ```
  If either is missing, stop and ask Kevin.
- This run's folder in the bucket must be empty (this is its first machine), and Phase 7's must
  hold its 34 leaf table parts (names not printed):
  ```
  F=~/.config/pokerscribe/cloud-phase9-stage1.env; B=$(sed -n 's/^BUCKET=//p' $F)
  gcloud storage ls "gs://$B/runs/p9-data/" 2>/dev/null | wc -l                                 # 0
  gcloud storage ls "gs://$B/runs/hu-phase7-512m/artifacts/" | grep -cE '/part-[0-9]+\.leafpart$'  # 34
  ```
  Not 0, or not 34: stop and ask Kevin (without the parts the job would build them, hours of
  the cap).
- `python -m tools.cloud --settings $HOME/.config/pokerscribe/cloud-phase9-stage1.env leftovers`: only these may be listed: the bucket, and
  the Slumbot run's machine `ps-hu-phase7-slumbot` (a c4a-highmem-8) and its disk of the same
  name, which may still be live. `(this run)` marks every machine these tools made, so that
  machine carries it too: that alone is not a stop. Write down each live machine and its type
  for the next check. The Phase 8 gate's machine `ps-six-lean-1-gate2` or its disk listed: stop
  and tell Kevin Stage 1 waits until the gate is done and cleaned up (the quota holds one
  64-core machine). Anything named `ps-p9-data`, or anything else (a machine or disk with
  another name, a static IP, a snapshot, an image): stop and ask Kevin.
- `python -m tools.cloud --settings $HOME/.config/pokerscribe/cloud-phase9-stage1.env check` must end with "all checks passed". It reads the
  project's CPU quota: this machine needs 64 vCPUs, and the limit is 72, with the Slumbot
  machine's 8 in use until about 8 AM EST on 2 Dec. Its quota lines must include
  "CPUS_ALL_REGIONS has room for 64 vCPUs" and one of:
  - "C4A CPU quota in us-central1 has room for 64 vCPUs": the usage was read, live machines
    included, so it is enough.
  - "C4A CPU quota (CPUs per VM family) in us-central1 is N, room for 64 vCPUs if no other C4A
    machine runs (usage not read)": N must be 64 plus the CPUs of every live C4A machine you
    wrote down: 72 with the Slumbot machine, 64 without it.
  - Less, a FIX line on a quota, or the quota not read: stop and tell Kevin Stage 1 waits for
    the quota (another machine is still running).
- `python -m tools.cloud --settings $HOME/.config/pokerscribe/cloud-phase9-stage1.env launch --dry-run` must show c4a-highcpu-64, SPOT, a
  200 GB Hyperdisk Balanced at 400 MiB/s, a build-mode bundle with `config/phase9.json`, the
  pinned wheels file (11 wheels: PyTorch's CPU build, numpy and PyTorch's dependencies) and its
  trainer files (the Python files of `tools/valuenet`, `strategy-512000000.bps` and `k200`),
  "price $1.4846/h" (with today's Spot price, a little different) and "cap $30.00 buys about
  20.2 h", and `--max-run-duration` of about 72,700 s (20 h 12 min).

**3. Launch.**
```
mkdir -p ~/phase9
python -m tools.cloud --settings $HOME/.config/pokerscribe/cloud-phase9-stage1.env launch
```
Then ask Kevin to open a second Terminal window, keep the Mac on power and awake, and run there
(the recovery loop restarts the machine after a Spot preemption; it must outlive this session):
```
cd ~/pokerscribe && caffeinate -i python -m tools.cloud --settings $HOME/.config/pokerscribe/cloud-phase9-stage1.env recover 2>&1 | tee -a ~/phase9/stage1-recover.log
```

**4. Watch** every 30 to 60 minutes, not more often: one
`python -m tools.cloud --settings $HOME/.config/pokerscribe/cloud-phase9-stage1.env watch` (no `--every`),
`python -m tools.cloud --settings $HOME/.config/pokerscribe/cloud-phase9-stage1.env logs -n 5`, and `tail -5 ~/phase9/stage1-recover.log`.
Write down the time each step starts. Healthy:
- machine RUNNING; trainer running, crashes 0;
- the first 20 to 30 minutes or so: boot, the Rust build, copying the blueprint and the bucket
  tables, installing the pinned wheels (PyTorch), then `reusing part-NNNNN.leafpart` 34 times
  (22.2 GB) in the logs;
- then the job's first lines. **Check this one at once**: a log line with
  `"event": "leaf build started"` must show `"parts": 34, "parts_done": 34`, and the next
  `"leaf tables built"` within about half an hour (the table put together from the parts, none
  built). If `parts_done` is less than 34, the job would build parts for hours: run
  `python -m tools.cloud --settings $HOME/.config/pokerscribe/cloud-phase9-stage1.env stop` at once and tell Kevin;
- `watch`'s progress counts the job's ten steps, 0 to 10. Step 0, `data`, is most of the run;
  its engine lines in the logs (`"engine": {...}`) go: the harvest (`"step": "harvest"`, 24
  chunks of 250 deals, about 0.8 h in all), the states (`"step": "pbs"`, then 90 files of
  random states), `"step": "tables"`, the solves (`"step": "solve"`, `"shard"` 0 to about 82,
  about 5 minutes each, 7.3 h in all, 5.5 to 10.9), `"step": "noise"`, then `"event": "done"`.
  Then `arrays` (minutes), `t` (T in two sizes; a `"valuenet"` line each epoch), `curve`,
  `t_test`, `noise`, `f_labels` (F's labels for about 1M states), `f` (F in two sizes, epoch
  lines again), `o1`, `report`, then a line with `"done"`;
- memory: under 70 GB of 128 in the data job (the 22.2 GB tables and the blueprint), about
  45 GB or more in `f_labels`;
- artifacts growing (the data job's files, about 13 GB in all, then the networks and reports),
  no failed uploads;
- cost rising about $1.48 an hour;
- a restart after a preemption is normal (at most 10): the parts and every finished file come
  back, the table is put together again, and the job goes on with the unit or step it was in
  (after the data job, it makes the arrays again first: F's labels again if it was past them).

Stop and ask Kevin if:
- `recover` exits before the run is done (restarts used up, a stop not by a preemption, setup
  stuck), or the cap stops the run;
- no new log line for 45 minutes once the job has started;
- a crash, a repeated failed upload, an error, `"refused"`, `"failed"` or a WARNING appears (the
  job refuses, exit 2, if its folder holds another plan's data job or the engine is missing);
- the machine's memory passes 115 GB;
- the cost passes $25 before the data job's `"event": "done"` (the training, about 2 hours,
  might not fit in the cap).

**5. On finish** (`stage1-recover.log` ends with "finished: the run is done", or the cap stopped
the run, and `recover` has exited): download the results (not the data job's 13 GB), read them
again with `gate.py`, then clean up.
```
for g in 'stage1.*' 't.json' 't-*' 'f-*' 'noise.json' 'o1.*' 'manifest.json' 'data.json'; do python -m tools.cloud --settings $HOME/.config/pokerscribe/cloud-phase9-stage1.env artifacts --download ~/phase9/stage1 --only "$g"; done
python3 docs/research/runs/phase9/gate.py 1 ~/phase9/stage1
python -m tools.cloud --settings $HOME/.config/pokerscribe/cloud-phase9-stage1.env watch
python -m tools.cloud --settings $HOME/.config/pokerscribe/cloud-phase9-stage1.env cleanup --yes
python -m tools.cloud --settings $HOME/.config/pokerscribe/cloud-phase9-stage1.env leftovers
```
`watch` gives the final cost line; `cleanup --yes` deletes the machine and its disk and keeps
the bucket; `leftovers` should then list only the bucket (and the Slumbot run's machine if it is
still live). `gate.py` writes `~/phase9/stage1/summary.md` and `summary.json`, and exits 1 if one of the
job's decisions doesn't follow the plan's rules (its `"differences"`): not a stop for the
cleanup, but say so first in the report. Keep the bucket as it is (the data job's files stay
for Stage 1+ and Stage 2, about $0.30 a month).

**6. Report.** Write `~/phase9/stage1-report.md` with:
- `~/phase9/stage1/stage1.md`, verbatim (if the cap stopped the run before `report`: say which
  step it reached and which results are there);
- `~/phase9/stage1/summary.md`, verbatim, and `gate.py`'s exit code; if its `"differences"`
  aren't empty, say so first, in bold;
- from `stage1.json`: the T and F sizes kept, O1's `z` and `passes`, and `next`;
- the final cost line;
- the leftovers after cleanup, as kind and dollars a month, names replaced as above;
- every incident with its UTC time (preemptions, restarts, warnings, what Kevin decided), and
  the time each step started;
- the launch and end times, and `git rev-parse --short HEAD`.

Check the file for any project, bucket or account name, then tell Kevin it is ready to send to
the manager session (or to paste its text back there), with the folder `~/phase9/stage1`. Say
that what comes next follows the plan's rules and is his decision with the manager: this
session launches nothing else.

---
