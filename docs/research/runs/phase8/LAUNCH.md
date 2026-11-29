# Phase 8 calibration launch brief

A brief for a local Claude Code session on Kevin's Mac, in `~/pokerscribe`. Kevin pastes
everything below the line as one message. It launches and watches the calibration (about 9
hours on a rented machine; Kevin sets the $20 cap at launch), then writes its report.

The plan is `README.md` in this folder, section 5; the job is `tools/calibration/job.py` (its
docstring has every step); where they differ from this brief, the brief wins (it never raises a
cap). The full run after it is not in this brief: it needs Kevin's cap for it ($55 proposed)
and a brief of its own, written once the manager session has read this report (README,
"The calibration as built").

---

You are launching and watching the Phase 8 calibration (cloud, about 9 hours, capped at $20),
then reporting its result. A rented 64-core machine trains the six-max `six-lean` blueprint
for up to 6 hours, then measures a resume, huge pages, two arena matches and BR6, and writes a
summary. It plays only against itself: nothing talks to any poker site. The plan is
`docs/research/runs/phase8/README.md`, section 5; read only what a step below needs.

**Rules, for the whole session**
- Never write a project, bucket, service account or billing account name in a reply, a file you
  write or the repo. Tool output will show them; write `<project>`, `<bucket>`, `<account>`.
- The cap is $20 and only Kevin sets it (step 2). Never raise `BUDGET_USD`. Never `resume` or
  relaunch after the cap stops the run.
- On anything unexpected, stop and ask Kevin. Don't stop, resume or delete anything he hasn't
  asked for here. Never touch another run's machine (the Phase 7 runs may be live in the same
  project: theirs are named `ps-hu-phase7-...`).
- Don't commit or push. Don't start the full run: that needs Kevin's cap for it and its own
  brief. Rule 4 holds: no automated play on live sites, nothing on a platform that hasn't
  allowed it.

**1. Pull.** Nothing is built on the Mac: `tools/cloud` and the job are standard-library
Python, and the rented machine builds the Rust engine from this checkout's `engine/`, so the
tree must be main as it is.
```
cd ~/pokerscribe && git checkout main && git pull --ff-only
git status --short                                     # must print nothing
ls tools/calibration/job.py docs/research/runs/phase8/calibration.json docs/research/runs/phase8/trainer.json
grep -c '"table-match"' engine/crates/blueprint/src/bin/blueprint.rs     # 1 or more
```
A missing file or a 0: stop and ask Kevin (the calibration PR isn't on main yet).

**2. Checks before launch.** Every command after this uses
`S=$HOME/.config/pokerscribe/cloud-phase8-calibration.env` and `--settings "$S"`. Write the
`--settings` flag out each time: zsh doesn't split `P="--settings ..."; cmd $P` into two words,
so that form fails. Shell variables don't carry over between your commands, so set `S` in each
one.
- If `~/.config/pokerscribe/cloud-phase8-calibration.env` is missing: copy
  `docs/research/runs/phase8/cloud-calibration.env.example` there, then fill only its empty
  `PROJECT`, `BUCKET` and `SERVICE_ACCOUNT` from `~/.config/pokerscribe/cloud.env` (Phase 6's)
  with a small script that never prints the values and never edits `cloud.env`. If it exists,
  don't overwrite it.
- Ask Kevin: "Do you approve a cap of $20 for the Phase 8 calibration (README section 5: about
  9 hours, about $14 at $1.54 an hour)?" Only on his yes, set `BUDGET_USD=20` in the file. No
  yes: stop here.
- Ask Kevin for today's Spot price of c4a-highcpu-64 in us-central1 and put it in
  `SPOT_PRICE_PER_HOUR` (the file has $1.445888 from 27 Nov 2026; keep it if he has none).
- Then, without printing values:
  ```
  F=~/.config/pokerscribe/cloud-phase8-calibration.env
  grep -cE '^(PROJECT|BUCKET|SERVICE_ACCOUNT)=.+' $F     # 3
  grep -x 'BUDGET_USD=20' $F                              # one line
  K='^(PROJECT|BUCKET|SERVICE_ACCOUNT|SPOT_PRICE_PER_HOUR|BUDGET_USD)='
  diff <(grep -vE "$K" $F) <(grep -vE "$K" docs/research/runs/phase8/cloud-calibration.env.example) && echo same
  ```
  Anything else: stop and ask Kevin.
- The bucket tables the run trains with (Phase 6's, 138 MB): `ls -l ~/abstraction/k200`. If the
  folder is missing or empty, stop and ask Kevin.
- The run's folder in the bucket must be empty: this is the run's first machine, and anything
  there would be resumed from (names not printed):
  ```
  F=~/.config/pokerscribe/cloud-phase8-calibration.env; B=$(sed -n 's/^BUCKET=//p' $F)
  gcloud storage ls "gs://$B/runs/six-lean-1/" 2>/dev/null | wc -l       # 0
  ```
  Not 0: stop and ask Kevin.
- `python -m tools.cloud --settings "$S" leftovers`: only these may be listed: the bucket, and
  the live Phase 7 runs' machines and their disks, each disk named as its machine:
  `ps-hu-phase7-checks` (a c4a-highcpu-64, the checks run, which may well be live) and
  `ps-hu-phase7-slumbot` (a c4a-highmem-8). `(this run)` marks every machine these tools made,
  so a Phase 7 machine may carry it too: that alone is not a stop. Write down each live Phase 7
  machine and its type for the next check. Anything named `ps-six-lean-1`, or anything else (a
  machine or disk with another name, a static IP, a snapshot, an image): stop and ask Kevin.
- `python -m tools.cloud --settings "$S" check` must end with "all checks passed". Then read its
  C4A CPU quota line for us-central1. This machine needs 64:
  - "C4A CPU quota in us-central1 has room for 64 vCPUs": the usage was read, live machines
    included, so it is enough.
  - "C4A CPU quota (CPUs per VM family) in us-central1 is N, room for 64 vCPUs if no other C4A
    machine runs (usage not read)": `check` passes on N of 64 or more even with a Phase 7
    machine live. N must be 64 plus the CPUs of every live machine you wrote down (64 for
    `ps-hu-phase7-checks`, 8 for `ps-hu-phase7-slumbot`): 128 with the checks machine, 136
    with both.
  - Less, or the quota not read: stop and tell Kevin the calibration waits until the Phase 7
    run ends (or for a quota increase).
- `python -m tools.cloud --settings "$S" launch --dry-run` must show c4a-highcpu-64, SPOT, a
  350 GB Hyperdisk Balanced at 4,000 IOPS and 1,000 MiB/s, a build-mode bundle with
  `config/calibration.json` and its trainer files (the job's Python files, the k200 tables and
  `trainer.json`), about $1.54 an hour, and `--max-run-duration` of about 46,700 s (12 h 58 min,
  the $20 cap at that price).

**3. Launch.**
```
mkdir -p ~/phase8
python -m tools.cloud --settings "$S" launch
```
Then ask Kevin to open a second Terminal window, keep the Mac on power and awake, and run there
(the recovery loop restarts the machine after a Spot preemption; it must outlive this session):
```
cd ~/pokerscribe && caffeinate -i python -m tools.cloud --settings $HOME/.config/pokerscribe/cloud-phase8-calibration.env recover 2>&1 | tee -a ~/phase8/calibration-recover.log
```

**4. Watch** every 30 to 60 minutes, not more often: one
`python -m tools.cloud --settings "$S" watch` (no `--every`),
`python -m tools.cloud --settings "$S" logs -n 5`, and `tail -5 ~/phase8/calibration-recover.log`.
Write down the time each step starts. Healthy:
- machine RUNNING; trainer running, crashes 0;
- the first 20 minutes or so: boot, the Rust build, copying the bucket tables;
- **training**, up to 6 hours: iterations rising, a progress line about every 45 minutes (the
  saves), and a stage file at 16M, 32M, 64M and each doubling to 4,096M (`watch`'s artifacts
  line). Expected speed 180,000 to 370,000 iterations a second; slower is not a stop (the 6
  hours end training anyway), but write it down. Training ends at the 4,096M stage or at 6
  hours, whichever is first;
- **then** `watch`'s progress stops moving (that is expected: the job's other steps print no
  progress), and `logs` shows the job's step lines, in this order: `resume`, `abba-1-off`,
  `abba-2-on`, `abba-3-on`, `abba-4-off` (about 15 minutes each), `arena-identical`,
  `arena-sizing` (minutes), `br6` (about 15 minutes), then `"event":"done"`. About 2 hours in
  all;
- memory: `watch`'s trainer figure is the job's own small process, not the engine; read the
  machine's figure on the same line instead: about 90 GB used of about 135 in training, under
  120 (the plan's line);
- artifacts growing (the stage files, `stages.jsonl`, `log.jsonl`, `calibration-*.json`), no
  failed uploads;
- cost rising about $1.54 an hour, near $14 at the end;
- a restart after a preemption is normal (at most 10). In training the trainer resumes from the
  last uploaded save (up to 45 minutes are trained again); in a later step that step runs again.

Stop and ask Kevin if:
- `recover` exits before the run is done (restarts used up, a stop not by a preemption, setup
  stuck), or the cap stops the run;
- in training, no progress line for 75 minutes; after training, no new step line for 45
  minutes;
- a crash, a repeated failed upload, an error, "refused" or a WARNING appears;
- the machine's memory passes 120 GB.

**5. On finish** (`calibration-recover.log` ends with "finished: the run is done", or the cap
stopped the run, and `recover` has exited):
```
python -m tools.cloud --settings "$S" artifacts --download ~/phase8/calibration --only 'calibration-*'
python -m tools.cloud --settings "$S" artifacts --download ~/phase8/calibration --only '*.jsonl'
python -m tools.cloud --settings "$S" watch                 # the final cost line
python -m tools.cloud --settings "$S" cleanup --yes         # deletes the machine and its disk, keeps the bucket
python -m tools.cloud --settings "$S" leftovers             # the bucket (and the Phase 7 runs' if live)
```
Don't download the strategy files (5.9 GB each). Keep the bucket as it is: the full run carries
on from this run's checkpoint and stage files there.

**6. Report.** Write `~/phase8/calibration-report.md` with:
- `~/phase8/calibration/calibration-summary.md`, verbatim;
- from `calibration-train.json`: `stopped_by`, `iterations` and `train_seconds`; from
  `calibration-abba.json`: `kept`;
- the final cost line;
- the leftovers after cleanup, as kind and dollars a month, names replaced as above;
- every incident with its UTC time (preemptions, restarts, warnings, what Kevin decided), and
  the time each step started;
- the launch and end times, and `git rev-parse --short HEAD`.

Check the file for any project, bucket or account name, then tell Kevin it is ready to send to
the manager session (or to paste its text back there), with the folder `~/phase8/calibration`.
Don't start the full run.

---
