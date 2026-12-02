# Phase 8 checks (more iterations, and A5): launch brief

A brief for a local Claude Code session on Kevin's Mac, in `~/pokerscribe`. Kevin pastes
everything below the line as one message, once Manager Fred has approved a launch. It launches
and watches one check at a time on a rented 8-core machine (Check 1 about 12 hours, Check 2
about 8), then writes its report. Kevin approved the two checks on 1 Dec 2026 (relayed by
Manager Fred): Check 1 under $5, Check 2 under $3; each has its own cap, about 1.5 times its
central estimate, already in its settings example.

The plan is `CHECKS.md` in this folder (the pre-registration); the job is
`tools/phase8_checks/job.py` (its docstring has every step). Where they differ from this brief,
the brief wins (it never raises a cap). Kevin approved both checks on 2 Dec 2026 (relayed by
Manager Fred), after the free small version (`CHECKS.md`). **The gate is the quota check**
(step 1, `check`), and **the binding limit is the global one**: `CPUS_ALL_REGIONS`, 72 vCPUs
(the C4A family's own went to 136 on 2 Dec 2026; the global one did not). A check needs 8.
**The order**, each on Manager Fred's launch message: Check 1 once the Slumbot machine is gone
(about 13:00 UTC, 2 Dec 2026), beside Phase 9 Stage 1 if it still runs (64 + 8 = 72); the
variance run (`../variance/LAUNCH_CLOUD.md`, 64 vCPUs) after Stage 1 ends, never beside it;
Check 2 once Check 1 has launched and the quota check finds room (Check 1 ended, or a 64-vCPU
run ended). (The gate part 2 ended on 1 Dec 2026; its machine and disk are deleted.)

---

You are launching and watching one of Phase 8's two checks of Mark 3 (cloud, capped), then
reporting its result. A rented 8-core machine takes strategy files from the calibration's run in
the bucket and measures, against the 1,024M file (Mark 3's): **Check 1** the calibration's
4,096M and 2,048M files; **Check 2** (A5) the 1,024M file thresholded at 5, 10 or 15% or
purified, written on the machine, one variant chosen on a selection match. Each candidate plays
the 1,024M file in the arena, in the simulator at the four held-out tables (the candidate in the
app's seat, the 1,024M file as the baseline), and against BR6, an exploiter trained on the
machine; each with a repeat. It writes a summary. The programs play only each other and the
simulator's bots: nothing talks to any poker site. Read only what a step below needs from
`docs/research/runs/phase8/CHECKS.md`.

Kevin tells you which check to launch: **1** (`iterations`) or **2** (`a5`). Below, `<kind>` is
`iterations` for Check 1 and `a5` for Check 2.

| | Check 1 | Check 2 |
| --- | --- | --- |
| Settings | `~/.config/pokerscribe/cloud-phase8-checks-iterations.env` | `~/.config/pokerscribe/cloud-phase8-checks-a5.env` |
| Example | `docs/research/runs/phase8/cloud-checks-iterations.env.example` | `docs/research/runs/phase8/cloud-checks-a5.env.example` |
| Run (machine `ps-<run>`) | `six-lean-1-checks-iterations` | `six-lean-1-checks-a5` |
| Cap (`BUDGET_USD`) | 4.40 (Kevin: under $5) | 2.85 (Kevin: under $3) |
| Central estimate | about 12 hours, $2.92 | about 8 hours, $1.91 |
| Files reused from `six-lean-1` | `strategy-1024000000.bps`, `strategy-2048000000.bps`, `strategy-4096000000.bps` | `strategy-1024000000.bps` |
| The job's steps | 57 | 44 |

**Rules, for the whole session**
- Never write a project, bucket, service account or billing account name in a reply, a file you
  write or the repo. Tool output will show them; write `<project>`, `<bucket>`, `<account>`.
- The caps are approved (Kevin, 1 Dec 2026). Never raise `BUDGET_USD`. Never `resume` or
  relaunch after the cap stops the run.
- Nothing in a check is run again: a result that misses is not measured again with more deals,
  hands or other seeds (CHECKS.md, "Fixed once a run starts").
- Check 1 before Check 2: Check 2 only once Check 1 has launched, each on Manager Fred's launch
  message and only when the quota check finds room. The two may run at once only while no
  64-vCPU run is live (the global 72).
- On anything unexpected, stop and ask Kevin. Don't stop, resume or delete anything he hasn't
  asked for here. Never touch another run's machine (Phase 9 Stage 1's `ps-p9-data`, the
  variance run's `ps-six-lean-1-variance`, the Slumbot run's `ps-hu-phase7-slumbot`, the other
  check's, the gate part 2's `ps-six-lean-1-gate2`) or the `six-lean-1`, `six-lean-1-gate1` and
  `six-lean-1-gate2` folders in the bucket.
- A sacrifice (the summary's word for a candidate that is stronger but that BR6 beats by more)
  is never applied: it is reported to Manager Fred for Kevin.
- Don't commit or push. Rule 4 holds: no automated play on live sites, nothing on a platform
  that hasn't allowed it.

**1. Pull.** Nothing is built on the Mac: `tools/cloud` and the job are standard-library
Python, and the rented machine builds the Rust engine (with `blueprint post-process`) and the
bindings from this checkout's `engine/`, and runs the simulator from its `app/` and `tools/`, so
the tree must be main as it is.
```
cd ~/pokerscribe && git checkout main && git pull --ff-only
git status --short                                     # must print nothing
ls tools/phase8_checks/job.py docs/research/runs/phase8/checks-iterations.json docs/research/runs/phase8/checks-a5.json
ls docs/research/runs/phase8/results/gate1/gate-plan.json docs/research/runs/phase8/results/calibration/stages.jsonl
grep -c '"post-process" =>' engine/crates/blueprint/src/bin/blueprint.rs   # 1
```
A missing file or not 1: stop and ask Kevin (the checks' PR isn't on main yet).

**2. Checks before launch.** Every command after this uses
`S=$HOME/.config/pokerscribe/cloud-phase8-checks-<kind>.env` and `--settings "$S"`. Write the
`--settings` flag out each time: zsh doesn't split `P="--settings ..."; cmd $P` into two words,
so that form fails. Shell variables don't carry over between your commands, so set `S` in each
one.
- If the settings file is missing: copy the check's example there, then fill only its empty
  `PROJECT`, `BUCKET` and `SERVICE_ACCOUNT` from `~/.config/pokerscribe/cloud-phase8-calibration.env`
  (the calibration's: the same bucket, where the files are) with a small script that never
  prints the values and never edits that file. If it exists, don't overwrite it.
- Tell Kevin before launching, for Check 1: "Check 1 (4,096M and 2,048M against 1,024M): about
  12 hours, about $2.92 at $0.24 an hour, capped at $4.40 of the $5 you approved." For Check 2:
  "Check 2 (A5): about 8 hours, about $1.91, capped at $2.85 of the $3 you approved."
- Ask Kevin for today's Spot price of c4a-standard-8 in us-central1 and put it in
  `SPOT_PRICE_PER_HOUR` (the file has $0.2138, worked out from other machines' prices; keep it
  if he has none).
- Then, without printing values (`<kind>` and the cap as in the table):
  ```
  F=~/.config/pokerscribe/cloud-phase8-checks-<kind>.env
  grep -cE '^(PROJECT|BUCKET|SERVICE_ACCOUNT)=.+' $F     # 3
  grep -x 'BUDGET_USD=<the cap>' $F                       # one line
  K='^(PROJECT|BUCKET|SERVICE_ACCOUNT|SPOT_PRICE_PER_HOUR)='
  diff <(grep -vE "$K" $F) <(grep -vE "$K" docs/research/runs/phase8/cloud-checks-<kind>.env.example) && echo same
  C=~/.config/pokerscribe/cloud-phase8-calibration.env
  for k in PROJECT BUCKET SERVICE_ACCOUNT; do [ "$(grep "^$k=" $F)" = "$(grep "^$k=" $C)" ] && echo "$k same"; done
  ```
  Anything else (not 3, not one line, not "same", not three "same"): stop and ask Kevin.
- The bucket tables the files were trained with (Phase 6's, 138 MB): `ls -l ~/abstraction/k200`.
  If the folder is missing or empty, stop and ask Kevin.
- This run's folder in the bucket must be empty (this is its first machine), and the
  calibration's must hold the files at their sizes (names not printed):
  ```
  F=~/.config/pokerscribe/cloud-phase8-checks-<kind>.env; B=$(sed -n 's/^BUCKET=//p' $F)
  gcloud storage ls "gs://$B/runs/six-lean-1-checks-<kind>/" 2>/dev/null | wc -l       # 0
  gcloud storage ls -l "gs://$B/runs/six-lean-1/artifacts/strategy-*.bps" | awk '/strategy-(1024|2048|4096)000000\.bps$/ {n = split($NF, p, "/"); print p[n], $1}'
  ```
  The second must show `strategy-1024000000.bps 5881958696`, `strategy-2048000000.bps
  5881958696` and `strategy-4096000000.bps 5881958700` (the sizes in the calibration's
  `stages.jsonl`; the job refuses others, and the 1,024M file must also have part 1's sha256).
  Not 0, or a size not this: stop and ask Kevin.
- `python -m tools.cloud --settings "$S" leftovers`: only these may be listed: the bucket, and the
  machines and disks of runs that may be live: Phase 9 Stage 1's `ps-p9-data` (a c4a-highcpu-64),
  the variance run's `ps-six-lean-1-variance` (a c4a-highcpu-64), the Slumbot run's
  `ps-hu-phase7-slumbot` (a c4a-highmem-8) and, for Check 2, Check 1's
  `ps-six-lean-1-checks-iterations` (a c4a-standard-8), each with its disk of the same name.
  `(this run)` marks every machine these tools made: that alone is not a stop. Write down each
  live machine and its type for the quota check. This check's own machine listed: stop and ask
  Kevin (it was launched already). For Check 1, Check 2's machine listed: stop and ask Kevin (the
  order). The gate part 2's `ps-six-lean-1-gate2` (deleted on 1 Dec) or anything else (a machine
  or disk with another name, a static IP, a snapshot, an image): stop and ask Kevin.
- `python -m tools.cloud --settings "$S" check` must end with "all checks passed". This machine
  needs 8 vCPUs. **The binding line is the global one:** the quota lines must include
  `quota ... CPUS_ALL_REGIONS: U used of 72` (write U down) and "CPUS_ALL_REGIONS has room for 8
  vCPUs" (the live usage is read, every live machine included, so U is at most 64). That line
  missing (the global quota not read), a FIX line on it, or a limit other than 72: stop and tell
  Kevin the check waits (for room: the Slumbot machine gone, Check 1 ended, or a 64-vCPU run
  ended). The C4A family's limit is 136, and one of these must be there as well:
  - "C4A CPU quota in us-central1 has room for 8 vCPUs": the usage was read, so it is enough.
  - "C4A CPU quota (CPUs per VM family) in us-central1 is N, room for 8 vCPUs if no other C4A
    machine runs (usage not read)": N must be at least 8 plus the CPUs of every live C4A machine
    you wrote down (136 is enough under the global 72).
  - Less, a FIX line on it, or the quota not read: stop and tell Kevin the check waits.
- `python -m tools.cloud --settings "$S" launch --dry-run` must show c4a-standard-8, SPOT, a
  100 GB Hyperdisk Balanced at 3,000 IOPS and 400 MiB/s, a build-mode bundle with
  `config/checks-<kind>.json`, the pinned wheels file (one wheel, treys) and its trainer files
  (the Python files of `app` and `tools`, the k200 tables, `stages.jsonl` and the `gate1`
  folder), "price $0.2415/h" (with today's Spot price, a little different), and "cap $4.40 buys
  about 18.2 h" (Check 1) or "cap $2.85 buys about 11.8 h" (Check 2).

**3. Launch.**
```
mkdir -p ~/phase8
python -m tools.cloud --settings "$S" launch
```
Then ask Kevin to open a second Terminal window, keep the Mac on power and awake, and run there
(the recovery loop restarts the machine after a Spot preemption; it must outlive this session):
```
cd ~/pokerscribe && caffeinate -i python -m tools.cloud --settings $HOME/.config/pokerscribe/cloud-phase8-checks-<kind>.env recover 2>&1 | tee -a ~/phase8/checks-<kind>-recover.log
```

**4. Watch** every 30 to 60 minutes, not more often: one
`python -m tools.cloud --settings "$S" watch` (no `--every`),
`python -m tools.cloud --settings "$S" logs -n 5`, and `tail -5 ~/phase8/checks-<kind>-recover.log`.
Write down the time each phase starts. Healthy:
- machine RUNNING; trainer running, crashes 0;
- the first 20 to 40 minutes or so: boot, the Rust build (8 cores: slower than the gate's),
  copying the bucket tables, installing the pinned wheel (treys), then `reusing` each file of
  the table above (5.9 GB each) in the logs;
- then `watch`'s progress counts the job's steps (57 for Check 1, 44 for Check 2; fewer once a
  candidate fails, since its later steps are dropped): `bindings` (`cargo build`, a few
  minutes); Check 2 only: `post-*` (four variants, a few minutes each), `select-*` (four
  matches, about 2 minutes each) and `choice` (a step line with `"chosen"`: write it down;
  `null` means no variant beat the base and the check ends there); then `arena-*` (about 10
  minutes each), `tables-*` (16 or 8 tables, about 8 minutes each), and `br6-*` (36 or 24 seats,
  about 15 minutes each), then `"event":"done"`;
- memory: the machine's figure on `watch`'s line: up to about 27 GB while BR6 trains, about 13
  GB in the arena and the tables;
- artifacts growing (`checks-*.json`, `checks-summary.md`, the bindings
  `checks-pokerscribe_engine.abi3.so`), no failed uploads;
- cost rising about $0.24 an hour;
- a restart after a preemption is normal (at most 10): the job finds its results on the disk,
  checks the files' sha256 against the first start's (Check 2 writes its variants again and
  checks them), and runs again only the step it was in.

Stop and ask Kevin if:
- `recover` exits before the run is done (restarts used up, a stop not by a preemption, setup
  stuck), or the cap stops the run;
- no new step line for 60 minutes once the job has started;
- a crash, a repeated failed upload, an error, "refused" or a WARNING appears (the job refuses,
  exit 2, if a file isn't the one expected, if the machine's memory is under 26 GB, or if the
  bindings can't be built);
- the machine's memory passes 30 GB.

**5. On finish** (`checks-<kind>-recover.log` ends with "finished: the run is done", or the cap
stopped the run, and `recover` has exited):
```
python -m tools.cloud --settings "$S" artifacts --download ~/phase8/checks-<kind> --only 'checks-*'
python -m tools.cloud --settings "$S" watch                 # the final cost line
python -m tools.cloud --settings "$S" cleanup --yes         # deletes the machine and its disk, keeps the bucket
python -m tools.cloud --settings "$S" leftovers             # the bucket, and the other runs' machines named above
```
Keep the bucket as it is.

**6. Report.** Write `~/phase8/checks-<kind>-report.md` with:
- first, in bold, any sacrifice the summary names (`recommendation.sacrifices` in
  `checks-summary.json`): "Sacrifice for Kevin, not applied: ...";
- `~/phase8/checks-<kind>/checks-summary.md`, verbatim (if the cap stopped the run, its last
  version: what was measured, the rest "pending");
- from `checks-summary.json`: each candidate's `verdict`, `recommendation.text`, and for Check
  2 `selection.chosen`;
- from `checks-plan.json`: each file's sha256; the 1,024M one must equal part 1's
  (`0b20bc0bfff93e8ed8d4398bd6ba47b2c8aa19495aac84e30f483fdb75817445`; the job refuses another,
  so a difference means something is wrong: say so first, in bold);
- the final cost line;
- the leftovers after cleanup, as kind and dollars a month, names replaced as above;
- every incident with its UTC time (preemptions, restarts, warnings, what Kevin decided), and
  the time each phase started;
- the launch and end times, and `git rev-parse --short HEAD`.

Check the file for any project, bucket or account name, then tell Kevin it is ready to send to
the manager session (or to paste its text back there), with the folder `~/phase8/checks-<kind>`.
Say that a pass changes nothing by itself: what it would change is Kevin's call (CHECKS.md,
"Question 3").

---
