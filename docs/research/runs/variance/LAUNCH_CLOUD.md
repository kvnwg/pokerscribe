# Variance validation, cloud part: launch brief

A brief for a local Claude Code session on Kevin's Mac, in `~/pokerscribe`. Kevin pastes
everything below the line as one message. It launches and watches the validation's cloud part
(about 50 minutes on a rented machine), then writes its report.

**Approved** by Kevin on 2 Dec 2026, capped at $3 (an estimate of about $1.30, and room for a
restart), relayed by Manager Fred. It launches when the quota check in step 2 shows room for
its 64 vCPUs: that check decides, nothing else. The binding limit is CPUS_ALL_REGIONS, still 72
(an increase was denied on 2 Dec 2026; Kevin asks again on Thursday evening, 3 Dec), and all 72
are in use while Phase 9 Stage 1 (64) and the Phase 7 Slumbot run (8) are live. The C4A
per-family quota is 136 (raised on 2 Dec 2026). So the run most likely waits until Stage 1 ends
(about 12:35 UTC, 2 Dec 2026), and then fits beside one 8-CPU machine (the Slumbot run's or a
Phase 8 checks machine), not two. If the check finds less than 64 free, the launch stops there.

The plan is `README.md` in this folder, section 3, "The validation (pre-registered)" (its rules
committed in 3fe7626, before any match was played); the job is `tools/variance_cloud/job.py`
(its docstring has every step), the plan's data `cloud.json`, the settings
`cloud-validation.env.example`. Where they differ from this brief, the brief wins (it never
raises a cap). The run needs PR #93 merged: its engine reports AIVAT minus the real chips, and
the job refuses an engine that doesn't.

**What the result looks like** (in `variance-result.md`, and `validation` in
`variance-summary.json`):
- **"The validation passes."** Every rule of every check passed: C1 to C4 and their repeats C1r
  to C4r (identical: AIVAT and AIVAT minus main within 3 SE of 0; agreement: AIVAT minus main
  and AIVAT minus the real chips within 3 SE; no unexplained or unknown decision), the SE rule
  (the 80 matches' z of AIVAT minus main have a mean square between 0.58 and 1.56) and the bias
  bound (AIVAT minus main over C2 to C4 and repeats, 36M deals: |d| + 3 SE at most 0.3 bb/100).
  With the local part (passed), six-max gates on blueprint files of this trainer may then take
  their SE from AIVAT, the plain figure beside it, as the 28 Nov 2026 decision allows. That is
  Kevin's to adopt through the manager: no gate text changes by itself.
- **"The validation fails."** The failing rule is named beside its check. AIVAT stays reported
  only for six-max, the cause is looked for, and nothing is changed and run again on these seeds.
  An unbiased AIVAT fails somewhere about 1 time in 20 (README, section 3).
- **"... is not decided yet"** (`complete` false): the cap or a stop ended the run before its
  end. Nothing is relaunched without Kevin.

The result decides no gate and no promotion, and changes no past result.

---

You are launching and watching the cloud part of the variance validation (cloud, about 50
minutes, capped at $3), then reporting its result. A rented 64-core machine takes three strategy
files the Phase 8 run trained (64M, 256M and 1,024M iterations, from its run in the bucket),
plays them against each other in the arena (80 matches, 42 million deals, about 25 minutes),
and writes a summary. The programs play only each other: nothing talks to any poker site. The
plan is `docs/research/runs/variance/README.md`, section 3; read only what a step below needs.

**Rules, for the whole session**
- Never write a project, bucket, service account or billing account name in a reply, a file you
  write or the repo. Tool output will show them; write `<project>`, `<bucket>`, `<account>`.
- The cap is $3, approved by Kevin on 2 Dec 2026 (relayed by Manager Fred). `BUDGET_USD` is 3;
  never raise it. Never `resume` or relaunch after the cap stops the run.
- Nothing is run again: a match that misses is not played again with more deals or other seeds
  (the rules were fixed before any match was played).
- On anything unexpected, stop and ask Kevin. Don't stop, resume or delete anything he hasn't
  asked for here. Never touch another run's machine (Phase 9 Stage 1's `ps-p9-data`, the Phase 7
  Slumbot run's `ps-hu-phase7-slumbot`, the Phase 8 checks' `ps-six-lean-1-checks-iterations` and
  `ps-six-lean-1-checks-a5`, or any other) or another run's folder in the bucket (the
  `six-lean-1` run's stage files stay as they are).
- Don't commit or push. Rule 4 holds: no automated play on live sites, nothing on a platform that
  hasn't allowed it.

**1. Pull.** Nothing is built on the Mac: `tools/cloud` and the job are standard-library
Python, and the rented machine builds the Rust engine from this checkout's `engine/`, so the
tree must be main as it is, with PR #93 in it.
```
cd ~/pokerscribe && git checkout main && git pull --ff-only
git status --short                                     # must print nothing
ls tools/variance_cloud/job.py tools/calibration/job.py docs/research/runs/variance/cloud.json
grep -c minus_actual engine/crates/arena/src/report.rs # more than 0
```
A missing file, or 0: stop and ask Kevin (PR #93 isn't on main yet).

**2. Checks before launch.** Every command after this uses
`S=$HOME/.config/pokerscribe/cloud-variance.env` and `--settings "$S"`. Write the `--settings`
flag out each time: zsh doesn't split `P="--settings ..."; cmd $P` into two words, so that form
fails. Shell variables don't carry over between your commands, so set `S` in each one.
- If `~/.config/pokerscribe/cloud-variance.env` is missing: copy
  `docs/research/runs/variance/cloud-validation.env.example` there, then fill only its empty
  `PROJECT`, `BUCKET` and `SERVICE_ACCOUNT` from `~/.config/pokerscribe/cloud-phase8-gate1.env`
  (the Phase 8 gate's: the same bucket, where the stage files are) with a small script that
  never prints the values and never edits that file. If it exists, don't overwrite it.
- Tell Kevin before launching: "The variance validation's cloud part: about 50 minutes, about
  $1.30 at $1.51 an hour, capped at $3. It decides whether six-max gates may read AIVAT; it
  changes no gate by itself."
- Ask Kevin for today's Spot price of c4a-highcpu-64 in us-central1 and put it in
  `SPOT_PRICE_PER_HOUR` (the file has $1.445888 from 27 Nov 2026; keep it if he has none).
- Then, without printing values:
  ```
  F=~/.config/pokerscribe/cloud-variance.env
  grep -cE '^(PROJECT|BUCKET|SERVICE_ACCOUNT)=.+' $F     # 3
  grep -x 'BUDGET_USD=3' $F                               # one line
  K='^(PROJECT|BUCKET|SERVICE_ACCOUNT|SPOT_PRICE_PER_HOUR|BUDGET_USD)='
  diff <(grep -vE "$K" $F) <(grep -vE "$K" docs/research/runs/variance/cloud-validation.env.example) && echo same
  G=~/.config/pokerscribe/cloud-phase8-gate1.env
  for k in PROJECT BUCKET SERVICE_ACCOUNT; do [ "$(grep "^$k=" $F)" = "$(grep "^$k=" $G)" ] && echo "$k same"; done
  ```
  Anything else (not 3, not one line, not "same", not three "same"): stop and ask Kevin.
- The bucket tables the stage files were trained with (Phase 6's, 138 MB): `ls -l
  ~/abstraction/k200`. If the folder is missing or empty, stop and ask Kevin.
- This run's folder in the bucket must be empty (this is its first machine), and the six-lean-1
  run's must hold the three files at these sizes (names not printed):
  ```
  F=~/.config/pokerscribe/cloud-variance.env; B=$(sed -n 's/^BUCKET=//p' $F)
  gcloud storage ls "gs://$B/runs/six-lean-1-variance/" 2>/dev/null | wc -l    # 0
  gcloud storage ls -l "gs://$B/runs/six-lean-1/artifacts/strategy-*.bps" | awk '/strategy-(64|256|1024)000000\.bps$/ {n = split($NF, p, "/"); print p[n], $1}'
  ```
  The second must show exactly three files, `strategy-64000000.bps` 5881958692 bytes,
  `strategy-256000000.bps` 5881958695 and `strategy-1024000000.bps` 5881958696 (the Phase 8
  gate's; the job checks them again by sha256 and refuses other ones). Not 0, or not these
  three: stop and ask Kevin.
- `python -m tools.cloud --settings "$S" leftovers`: only these may be listed: the bucket, and
  machines and disks of runs that may be live: Phase 9 Stage 1's `ps-p9-data` (a c4a-highcpu-64),
  the Phase 7 Slumbot run's `ps-hu-phase7-slumbot` (a c4a-highmem-8) and the Phase 8 checks'
  `ps-six-lean-1-checks-iterations` and `ps-six-lean-1-checks-a5` (each a c4a-standard-8), each
  with its disk of the same name. `(this run)` marks every machine these tools made: that alone is
  not a stop. Write down each live machine and its type for the next check. Anything named
  `ps-six-lean-1-variance`, or anything else (a machine or disk with another name, a static IP, a
  snapshot, an image): stop and ask Kevin.
- `python -m tools.cloud --settings "$S" check` must end with "all checks passed". It reads the
  project's CPU quota: this machine needs 64 vCPUs free under two limits, CPUS_ALL_REGIONS (72,
  the binding one: it leaves room for one other 8-CPU machine at most, none while Phase 9's is
  live) and the C4A per-family quota (136 since 2 Dec 2026). Its quota lines must include
  "CPUS_ALL_REGIONS has room for 64 vCPUs" (its usage is read, live machines included) and one of:
  - "C4A CPU quota in us-central1 has room for 64 vCPUs": the usage was read, live machines
    included, so it is enough.
  - "C4A CPU quota (CPUs per VM family) in us-central1 is N, room for 64 vCPUs if no other C4A
    machine runs (usage not read)": N must be at least 64 plus the CPUs of every live C4A
    machine you wrote down (64 for Phase 9's, 8 for the Slumbot machine and for each Phase 8
    checks machine).
  - Less, a FIX line on a quota, or the quota not read: stop and tell Kevin the run waits until
    64 vCPUs are free under both limits (most likely once Phase 9 Stage 1 has ended, or a higher
    CPUS_ALL_REGIONS limit is granted).
- `python -m tools.cloud --settings "$S" launch --dry-run` must show c4a-highcpu-64, SPOT, a
  100 GB Hyperdisk Balanced at 4,000 IOPS and 1,000 MiB/s, a build-mode bundle with
  `config/cloud.json` and its trainer files (the job's Python files from `tools/variance_cloud`
  and `tools/calibration`, and the k200 tables), "price $1.5133/h" (with today's Spot price, a
  little different) and "cap $3.00 buys about 2.0 h", and `--max-run-duration` of about
  7,100 s (1 h 59 min).

**3. Launch.**
```
mkdir -p ~/variance
python -m tools.cloud --settings "$S" launch
```
Then ask Kevin to open a second Terminal window, keep the Mac on power and awake, and run there
(the recovery loop restarts the machine after a Spot preemption; it must outlive this session):
```
cd ~/pokerscribe && caffeinate -i python -m tools.cloud --settings $HOME/.config/pokerscribe/cloud-variance.env recover 2>&1 | tee -a ~/variance/recover.log
```

**4. Watch** every 10 to 15 minutes, not more often: one
`python -m tools.cloud --settings "$S" watch` (no `--every`),
`python -m tools.cloud --settings "$S" logs -n 5`, and `tail -5 ~/variance/recover.log`. Write
down the time each phase starts. Healthy:
- machine RUNNING; trainer running, crashes 0;
- the first 15 to 25 minutes or so: boot, the Rust build, copying the bucket tables, then
  `reusing strategy-...bps` for the three files (17.6 GB) in the logs;
- then the job: a `"event":"checking"` line for each file (its sha256, under a minute in all),
  `"event":"started"`, and `watch`'s progress counting the matches, 0 to 80: C1's ten (300,000
  deals, about 11 s each), then C2, C3 and C4 (600,000 deals, about 22 s each), then the repeats
  C1r to C4r; about 25 minutes, then `"event":"done"`;
- memory: `watch`'s trainer figure is the job's own small process; the machine's figure on the
  same line is the one to read: under 20 GB used (table-match with two files measured 12.7 GB);
- artifacts growing (`variance-*.json`, `variance-result.md`), no failed uploads;
- cost rising about $1.51 an hour, near $1.30 at the end;
- a restart after a preemption is normal (at most 10): the job checks the three files again and
  plays only the matches left.

Stop and ask Kevin if:
- `recover` exits before the run is done (restarts used up, a stop not by a preemption, setup
  stuck), or the cap stops the run;
- no new match for 10 minutes once the job has started;
- a crash, a repeated failed upload, an error, "refused" or a WARNING appears (the job refuses,
  exit 2, if a file isn't the pre-registered one, or if the engine plays something else or
  reports no AIVAT minus the real chips);
- the machine's memory passes 60 GB.

**5. On finish** (`recover.log` ends with "finished: the run is done", or the cap stopped the
run, and `recover` has exited):
```
python -m tools.cloud --settings "$S" artifacts --download ~/variance/cloud --only 'variance-*'
python -m tools.cloud --settings "$S" watch                 # the final cost line
python -m tools.cloud --settings "$S" cleanup --yes         # deletes the machine and its disk, keeps the bucket
python -m tools.cloud --settings "$S" leftovers             # the bucket (and the other runs' if live)
```
Keep the bucket as it is: other runs read the six-lean-1 stage files from it.

**6. Report.** Write `~/variance/cloud-report.md` with:
- `~/variance/cloud/variance-result.md`, verbatim (if the cap stopped the run, its last version:
  what was measured, the rest "pending");
- from `variance-summary.json`: `validation`, each check's `state`, and the `state` of
  `mean_square` and `bias_bound` with their values;
- the final cost line;
- the leftovers after cleanup, as kind and dollars a month, names replaced as above;
- every incident with its UTC time (preemptions, restarts, warnings, what Kevin decided), and
  the time each phase started;
- the launch and end times, and `git rev-parse --short HEAD`.

Check the file for any project, bucket or account name, then tell Kevin it is ready to send to
the manager session (or to paste its text back there), with the folder `~/variance/cloud`. Say
that the result decides only whether six-max gates may read AIVAT, and that no gate changes
until Kevin decides.

---
